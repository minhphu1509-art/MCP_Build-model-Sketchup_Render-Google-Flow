import base64
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Set
from urllib.parse import urlparse

from core.config import CHROME_CDP_URL, FLOW_APP_SHORTCUT_PATH, FLOW_CDP_URL, log_err

_SHORTCUT_CACHE: Dict[str, Dict[str, str]] = {}


def check_cdp_status(cdp_url: Optional[str] = None) -> dict:
    """Kiểm tra nhanh Chrome có đang mở Remote Debugging (CDP) và các tab đang mở."""
    base = (cdp_url or CHROME_CDP_URL).rstrip("/")
    try:
        with urllib.request.urlopen(f"{base}/json/version", timeout=3) as resp:
            version_info = json.loads(resp.read().decode("utf-8"))
        with urllib.request.urlopen(f"{base}/json/list", timeout=3) as resp:
            targets = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "connected": False,
            "cdp_url": base,
            "error": str(exc),
            "hint": (
                "Chưa kết nối được Chrome CDP. Hãy chạy tệp 'start_chrome_debug.bat' "
                "và đăng nhập sẵn gemini.google.com / flow.google.com."
            ),
            "pages": [],
        }

    pages = [
        {"title": t.get("title", ""), "url": t.get("url", "")}
        for t in targets
        if t.get("type") == "page"
    ]
    return {
        "connected": True,
        "cdp_url": base,
        "browser": version_info.get("Browser", "Chrome"),
        "gemini_tab_open": any("gemini.google.com" in p["url"] for p in pages),
        "flow_tab_open": any("flow.google.com" in p["url"] or "labs.google" in p["url"] for p in pages),
        "chatgpt_tab_open": any("chatgpt.com" in p["url"] or "chat.openai.com" in p["url"] for p in pages),
        "page_count": len(pages),
        "pages": pages,
    }


def spawn_visible_gui(
    executable: str,
    args: str = "",
    working_dir: Optional[str] = None,
) -> bool:
    """
    Khởi chạy tiến trình GUI Windows ở trạng thái hiển thị bình thường (SW_SHOWNORMAL),
    không bị kế thừa SW_HIDE / minimized từ tiến trình cha studio_app.py.
    """
    if sys.platform != "win32":
        cmd = [executable] + (shlex.split(args) if args else [])
        subprocess.Popen(cmd, cwd=working_dir or None)
        return True

    try:
        import ctypes
        from ctypes import wintypes

        shell32 = ctypes.windll.shell32
        shell32.ShellExecuteW.argtypes = [
            wintypes.HWND,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
            ctypes.c_int,
        ]
        shell32.ShellExecuteW.restype = ctypes.c_void_p

        SW_SHOWNORMAL = 1
        ret = shell32.ShellExecuteW(
            None,
            "open",
            str(executable),
            args or None,
            str(working_dir) if working_dir else None,
            SW_SHOWNORMAL,
        )
        if int(ret or 0) > 32:
            return True
    except Exception as exc:
        log_err(f"ShellExecuteW warning ({executable}): {exc}")

    try:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 1  # SW_SHOWNORMAL
        flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
        parsed_args = [a.strip('"') for a in shlex.split(args, posix=False)] if args else []
        subprocess.Popen(
            [str(executable), *parsed_args],
            cwd=working_dir or None,
            startupinfo=si,
            creationflags=flags,
        )
        return True
    except Exception as exc:
        log_err(f"spawn_visible_gui fallback error ({executable}): {exc}")
        return False


def get_listening_pids_for_port(port: int, ipv4_only: Optional[bool] = None) -> List[int]:
    """Liệt kê các PID đang lắng nghe (LISTENING) trên một cổng TCP cục bộ."""
    if sys.platform != "win32":
        return []
    try:
        out = subprocess.check_output(
            ["netstat", "-ano", "-p", "TCP"],
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except Exception:
        return []

    pids: List[int] = []
    seen: Set[int] = set()
    suffix = f":{int(port)}"
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 5 or parts[0].upper() != "TCP":
            continue
        local_addr = parts[1]
        state = parts[3].upper()
        if state != "LISTENING" or not local_addr.endswith(suffix):
            continue
        is_ipv6 = local_addr.startswith("[") or local_addr.count(":") > 1
        if ipv4_only is True and is_ipv6:
            continue
        if ipv4_only is False and not is_ipv6:
            continue
        try:
            pid = int(parts[4])
        except ValueError:
            continue
        if pid > 0 and pid not in seen:
            seen.add(pid)
            pids.append(pid)
    return pids


def _get_process_cmdline(pid: int) -> str:
    if sys.platform != "win32" or pid <= 0:
        return ""
    try:
        return subprocess.check_output(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                f"(Get-CimInstance Win32_Process -Filter 'ProcessId={int(pid)}' -ErrorAction SilentlyContinue).CommandLine",
            ],
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).strip()
    except Exception:
        return ""


def _read_windows_shortcut(shortcut_path: Path) -> Optional[Dict[str, str]]:
    """Đọc target, arguments, workingDirectory của tệp .lnk Windows (có cache)."""
    if sys.platform != "win32" or not shortcut_path.is_file():
        return None
    key = str(shortcut_path.resolve()).lower()
    if key in _SHORTCUT_CACHE:
        return _SHORTCUT_CACHE[key]

    escaped = str(shortcut_path).replace("'", "''")
    ps_cmd = (
        f"$s = (New-Object -ComObject WScript.Shell).CreateShortcut('{escaped}'); "
        "[PSCustomObject]@{target=$s.TargetPath; args=$s.Arguments; workdir=$s.WorkingDirectory} | ConvertTo-Json -Compress"
    )
    try:
        out = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).strip()
        if out.startswith("{"):
            data = json.loads(out)
            info = {
                "target": str(data.get("target") or ""),
                "args": str(data.get("args") or ""),
                "workdir": str(data.get("workdir") or ""),
            }
            if info["target"]:
                _SHORTCUT_CACHE[key] = info
                return info
    except Exception as exc:
        log_err(f"Không đọc được shortcut {shortcut_path}: {exc}")
    return None


def resolve_flow_desktop_cdp_url() -> Optional[str]:
    """Tự động định vị cổng CDP thật sự của ứng dụng Google Flow Desktop PWA."""
    # 1. Cổng riêng chuẩn 9224
    if check_cdp_status(FLOW_CDP_URL).get("connected"):
        return FLOW_CDP_URL

    # 2. Trường hợp Flow.lnk đang chạy sẵn và bị đẩy sang IPv6 [::1]:9222
    ipv6_status = check_cdp_status("http://[::1]:9222")
    if ipv6_status.get("connected") and ipv6_status.get("flow_tab_open"):
        return "http://[::1]:9222"

    # 3. Trường hợp Flow.lnk khởi chạy trước Chrome Debug và giữ IPv4 127.0.0.1:9222
    for pid in get_listening_pids_for_port(9222, ipv4_only=True):
        cmd = _get_process_cmdline(pid).lower()
        if "--app-id=" in cmd or "google flow.lnk" in cmd:
            if check_cdp_status(CHROME_CDP_URL).get("connected"):
                return CHROME_CDP_URL
    return None


def check_flow_desktop_status(cdp_status: Optional[dict] = None) -> dict:
    """Kiểm tra trạng thái thực của ứng dụng Google Flow Desktop (không nhầm với tab Chrome thường)."""
    shortcut = Path(FLOW_APP_SHORTCUT_PATH)
    cdp = cdp_status if cdp_status is not None else check_cdp_status()
    flow_cdp = resolve_flow_desktop_cdp_url()
    connected = bool(flow_cdp)
    if connected:
        msg = f"Google Flow Desktop đang mở và sẵn sàng trên {flow_cdp}."
    elif shortcut.is_file():
        msg = f"Chưa mở Google Flow Desktop. Bấm 'Mở Flow App' ({shortcut.name}) để khởi chạy."
    else:
        msg = f"Không tìm thấy lối tắt Google Flow Desktop tại: {shortcut}"
    return {
        "connected": connected,
        "cdp_url": flow_cdp or FLOW_CDP_URL,
        "cdp_connected": bool(cdp.get("connected")),
        "flow_web_open": bool(cdp.get("flow_tab_open")),
        "shortcut_exists": shortcut.is_file(),
        "shortcut_path": str(shortcut),
        "message": msg,
    }


def bring_windows_app_to_front(
    title_keywords: Optional[List[str]] = None,
    process_names: Optional[List[str]] = None,
    exclude_titles: Optional[List[str]] = None,
    pids: Optional[List[int]] = None,
) -> bool:
    """
    Đưa cửa sổ Windows khớp PID/tiến trình/tiêu đề lên trên cùng (chuẩn 64-bit ctypes,
    lọc bỏ cửa sổ helper <120px, vượt Foreground Lock của Windows).
    """
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
        user32.EnumWindows.restype = wintypes.BOOL
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL
        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.IsIconic.restype = wintypes.BOOL
        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.ShowWindow.restype = wintypes.BOOL
        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = wintypes.BOOL
        user32.SetWindowPos.argtypes = [
            wintypes.HWND,
            wintypes.HWND,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
        ]
        user32.SetWindowPos.restype = wintypes.BOOL
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int
        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowTextW.restype = ctypes.c_int
        user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetClassNameW.restype = ctypes.c_int
        user32.GetForegroundWindow.argtypes = []
        user32.GetForegroundWindow.restype = wintypes.HWND
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
        user32.AttachThreadInput.restype = wintypes.BOOL
        user32.BringWindowToTop.argtypes = [wintypes.HWND]
        user32.BringWindowToTop.restype = wintypes.BOOL
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.restype = wintypes.BOOL
        user32.AllowSetForegroundWindow.argtypes = [wintypes.DWORD]
        user32.AllowSetForegroundWindow.restype = wintypes.BOOL
        user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
        user32.keybd_event.restype = None

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        kernel32.GetCurrentThreadId.argtypes = []
        kernel32.GetCurrentThreadId.restype = wintypes.DWORD
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.QueryFullProcessImageNameW.argtypes = [
            wintypes.HANDLE,
            wintypes.DWORD,
            wintypes.LPWSTR,
            ctypes.POINTER(wintypes.DWORD),
        ]
        kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        def _get_proc_name(pid: int) -> str:
            h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
            if not h:
                return ""
            try:
                buf = ctypes.create_unicode_buffer(512)
                sz = wintypes.DWORD(512)
                if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(sz)):
                    return buf.value.rsplit("\\", 1)[-1].lower()
            finally:
                kernel32.CloseHandle(h)
            return ""

        keywords = [k.lower() for k in (title_keywords or []) if k]
        procs = {p.lower() for p in (process_names or []) if p}
        excludes = [e.lower() for e in (exclude_titles or ["phudong mcp render"]) if e]
        pid_set = {int(p) for p in (pids or []) if p}
        scored_hwnds: List[tuple[int, int]] = []

        @WNDENUMPROC
        def _enum_cb(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True

            rect = wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                if (rect.right - rect.left) < 120 or (rect.bottom - rect.top) < 120:
                    return True

            cls_buf = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls_buf, 256)
            cls_name = cls_buf.value

            length = user32.GetWindowTextLengthW(hwnd)
            title = ""
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                title = buf.value
            title_low = title.lower()
            if title_low and any(ex in title_low for ex in excludes):
                return True

            pid = wintypes.DWORD(0)
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

            if pid_set:
                if pid.value not in pid_set:
                    return True
                if procs & {"chrome.exe", "chatgpt.exe", "codex.exe"} and cls_name != "Chrome_WidgetWin_1":
                    return True
                score = 10
                if keywords and title_low and any(k in title_low for k in keywords):
                    score += 2
                scored_hwnds.append((score, int(hwnd)))
                return True

            pname = _get_proc_name(pid.value) if procs else ""
            if procs and pname not in procs:
                return True
            if procs and cls_name != "Chrome_WidgetWin_1":
                return True

            score = 0
            if keywords and title_low and any(k in title_low for k in keywords):
                score += 2
            elif not keywords and procs:
                score += 1
            elif procs and title_low:
                score += 1

            if score > 0:
                scored_hwnds.append((score, int(hwnd)))
            return True

        user32.EnumWindows(_enum_cb, 0)
        if not scored_hwnds:
            return False

        scored_hwnds.sort(key=lambda item: item[0], reverse=True)
        hwnd = wintypes.HWND(scored_hwnds[0][1])
        SW_SHOW = 5
        SW_RESTORE = 9
        SWP_NOSIZE = 0x0001
        SWP_NOMOVE = 0x0002
        SWP_SHOWWINDOW = 0x0040
        HWND_TOPMOST = wintypes.HWND(-1)
        HWND_NOTOPMOST = wintypes.HWND(-2)

        try:
            user32.AllowSetForegroundWindow(0xFFFFFFFF)
        except Exception:
            pass

        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, SW_RESTORE)
        else:
            user32.ShowWindow(hwnd, SW_SHOW)

        user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
        user32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)

        fg_hwnd = user32.GetForegroundWindow()
        cur_tid = kernel32.GetCurrentThreadId()
        fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None) if fg_hwnd else 0
        target_tid = user32.GetWindowThreadProcessId(hwnd, None)

        attached_fg = False
        attached_target = False
        if fg_tid and fg_tid != cur_tid:
            attached_fg = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
        if target_tid and target_tid != cur_tid:
            attached_target = bool(user32.AttachThreadInput(cur_tid, target_tid, True))
        try:
            user32.BringWindowToTop(hwnd)
            ok_fg = bool(user32.SetForegroundWindow(hwnd))
            if not ok_fg:
                # Nhấp phím Alt ảo giải phóng Foreground Lock của Windows rồi đưa lên trên cùng
                user32.keybd_event(0x12, 0, 0, 0)
                user32.keybd_event(0x12, 0, 0x0002, 0)
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
        finally:
            if attached_target:
                user32.AttachThreadInput(cur_tid, target_tid, False)
            if attached_fg:
                user32.AttachThreadInput(cur_tid, fg_tid, False)
        return True
    except Exception as exc:
        log_err(f"bring_windows_app_to_front warning: {exc}")
        return False


def _restore_cdp_page_window(context: object, page: object) -> None:
    """Dùng CDP Browser.setWindowBounds khôi phục cửa sổ Chrome/ChatGPT nếu đang thu nhỏ."""
    try:
        cdp_sess = context.new_cdp_session(page)
        try:
            win_info = cdp_sess.send("Browser.getWindowForTarget")
            win_id = win_info.get("windowId")
            bounds = win_info.get("bounds") or {}
            if win_id is not None and bounds.get("windowState") == "minimized":
                cdp_sess.send(
                    "Browser.setWindowBounds",
                    {"windowId": win_id, "bounds": {"windowState": "normal"}},
                )
        finally:
            cdp_sess.detach()
    except Exception:
        pass


def _find_chrome_exe() -> Optional[Path]:
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    prog_files = os.environ.get("ProgramFiles") or r"C:\Program Files"
    prog_x86 = os.environ.get("ProgramFiles(x86)") or r"C:\Program Files (x86)"
    chrome_candidates = [
        Path(prog_files) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(prog_x86) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(local_app) / "Google" / "Chrome" / "Application" / "chrome.exe",
    ]
    return next((p for p in chrome_candidates if p.is_file()), None)


def launch_chrome_debug_with_urls(urls: Optional[List[str]] = None) -> bool:
    """Khởi chạy trực tiếp Google Chrome Debug ở chế độ hiển thị bình thường (CDP :9222)."""
    if sys.platform != "win32":
        return False
    chrome_exe = _find_chrome_exe()
    if chrome_exe is None:
        return False

    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    profile_dir = Path(local_app) / "ArchStudioChromeProfile"
    target_urls = urls or [
        "https://gemini.google.com/app",
    ]
    quoted_urls = " ".join(f'"{u}"' for u in target_urls)
    args = (
        f'--remote-debugging-port=9222 --user-data-dir="{profile_dir}" '
        f'--no-first-run --no-default-browser-check {quoted_urls}'
    )
    return spawn_visible_gui(str(chrome_exe), args, working_dir=str(chrome_exe.parent))


def open_or_launch_chrome_web_tab(
    target_url: str,
    match_hosts: List[str],
    initial_urls: Optional[List[str]] = None,
    title_keywords: Optional[List[str]] = None,
    wait_seconds: int = 12,
) -> dict:
    """
    Mở tab web trên Chrome Debug (:9222) và chắc chắn đưa cửa sổ Chrome ra trước mắt người dùng.
    Nếu Chrome chạy ngầm không hiện cửa sổ thì mở cửa sổ mới; nếu chưa chạy thì khởi chạy mới.
    """
    chrome_exe = _find_chrome_exe()
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    profile_dir = Path(local_app) / "ArchStudioChromeProfile"

    if check_cdp_status(CHROME_CDP_URL).get("connected"):
        with open_cdp_page(
            target_url=target_url,
            match_hosts=match_hosts,
            cdp_url=CHROME_CDP_URL,
            navigate_if_found=False,
            require_login=False,
        ):
            pass
        pids = get_listening_pids_for_port(9222, ipv4_only=True)
        brought = bring_windows_app_to_front(
            pids=pids or None,
            title_keywords=title_keywords,
            process_names=["chrome.exe"],
        )
        if not brought and chrome_exe is not None:
            spawn_visible_gui(
                str(chrome_exe),
                f'--user-data-dir="{profile_dir}" --new-window "{target_url}"',
                working_dir=str(chrome_exe.parent),
            )
            time.sleep(1.2)
            brought = bring_windows_app_to_front(
                pids=pids or None,
                title_keywords=title_keywords,
                process_names=["chrome.exe"],
            )
        return {
            "status": "ready",
            "window_focused": brought,
            "cdp": check_cdp_status(CHROME_CDP_URL),
        }

    urls = list(initial_urls) if initial_urls else [target_url]
    if target_url in urls:
        urls = [u for u in urls if u != target_url] + [target_url]
    else:
        urls.append(target_url)

    if not launch_chrome_debug_with_urls(urls):
        raise FileNotFoundError("Không tìm thấy Google Chrome trên máy tính.")

    deadline = time.monotonic() + max(2, int(wait_seconds))
    brought = False
    while time.monotonic() < deadline:
        cdp = check_cdp_status(CHROME_CDP_URL)
        if cdp.get("connected"):
            pids = get_listening_pids_for_port(9222, ipv4_only=True)
            brought = bring_windows_app_to_front(
                pids=pids or None,
                title_keywords=title_keywords,
                process_names=["chrome.exe"],
            )
            return {
                "status": "launched",
                "window_focused": brought,
                "cdp": cdp,
            }
        time.sleep(0.7)

    return {
        "status": "launched",
        "window_focused": brought,
        "cdp": check_cdp_status(CHROME_CDP_URL),
    }


def _flow_pids_for_cdp_url(flow_cdp: Optional[str]) -> List[int]:
    if not flow_cdp:
        return []
    if ":9224" in flow_cdp:
        return get_listening_pids_for_port(9224, ipv4_only=True)
    if "[::1]:9222" in flow_cdp:
        return get_listening_pids_for_port(9222, ipv4_only=False)
    return get_listening_pids_for_port(9222, ipv4_only=True)


def launch_flow_desktop_app(wait_seconds: int = 12, force_open_window: bool = False) -> dict:
    """
    Khởi chạy hoặc đưa cửa sổ ứng dụng Google Flow Desktop (PWA Google Flow.lnk) lên trước.
    Dùng cổng CDP :9224 riêng cho Flow PWA để không bao giờ xung đột cổng :9222 với Chrome Debug.
    """
    from core.config import FLOW_WEB_URL

    shortcut = Path(FLOW_APP_SHORTCUT_PATH)

    # 1. Nếu Flow Desktop App đang chạy sẵn trên cổng riêng/IPv6/App-mode -> khôi phục & đưa lên trước
    flow_cdp = resolve_flow_desktop_cdp_url()
    if flow_cdp:
        try:
            with open_cdp_page(
                target_url=FLOW_WEB_URL,
                match_hosts=["flow.google.com", "labs.google"],
                cdp_url=flow_cdp,
                navigate_if_found=False,
                require_login=False,
            ):
                pass
        except Exception as exc:
            log_err(f"Khôi phục cửa sổ Flow Desktop trên {flow_cdp}: {exc}")

        flow_pids = _flow_pids_for_cdp_url(flow_cdp)
        brought = bring_windows_app_to_front(
            pids=flow_pids or None,
            title_keywords=["google flow", "flow"],
            process_names=["chrome.exe"],
            exclude_titles=["phudong mcp render", "- google chrome"],
        )
        if brought or not force_open_window:
            st = check_flow_desktop_status()
            st["window_focused"] = brought
            return st

    # 2. Khởi chạy mới ở chế độ hiển thị chuẩn + cổng CDP :9224 (tránh tranh :9222)
    flow_port = FLOW_CDP_URL.rsplit(":", 1)[-1]
    sc = _read_windows_shortcut(shortcut)
    if sc and sc.get("target"):
        raw_args = sc.get("args", "")
        if "--remote-debugging-port=" in raw_args:
            new_args = re.sub(
                r"--remote-debugging-port=\d+",
                f"--remote-debugging-port={flow_port}",
                raw_args,
            )
        else:
            new_args = f"--remote-debugging-port={flow_port} {raw_args}".strip()
        spawn_visible_gui(sc["target"], new_args, working_dir=sc.get("workdir") or None)
    else:
        chrome_exe = _find_chrome_exe()
        if chrome_exe is None:
            raise FileNotFoundError(f"Không tìm thấy shortcut Google Flow Desktop hoặc Chrome: {shortcut}")
        local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        flow_profile = Path(local_app) / "ArchStudioFlowProfile"
        spawn_visible_gui(
            str(chrome_exe),
            f'--remote-debugging-port={flow_port} --user-data-dir="{flow_profile}" --app="{FLOW_WEB_URL}"',
            working_dir=str(chrome_exe.parent),
        )

    deadline = time.monotonic() + max(2, int(wait_seconds))
    while time.monotonic() < deadline:
        time.sleep(0.8)
        cur_cdp = resolve_flow_desktop_cdp_url()
        if cur_cdp:
            flow_pids = _flow_pids_for_cdp_url(cur_cdp)
            brought = bring_windows_app_to_front(
                pids=flow_pids or None,
                title_keywords=["google flow", "flow"],
                process_names=["chrome.exe"],
                exclude_titles=["phudong mcp render", "- google chrome"],
            )
            st = check_flow_desktop_status()
            st["window_focused"] = brought
            return st

    st = check_flow_desktop_status()
    st["window_focused"] = bring_windows_app_to_front(
        title_keywords=["google flow", "flow"],
        process_names=["chrome.exe"],
        exclude_titles=["phudong mcp render", "- google chrome"],
    )
    return st


@contextmanager
def open_cdp_page(
    target_url: str,
    match_hosts: Optional[List[str]] = None,
    cdp_url: Optional[str] = None,
    navigate_if_found: bool = False,
    require_login: bool = True,
) -> Iterator[object]:
    """
    Kết nối tới Chrome đang chạy qua CDP (không tạo browser mới, không dùng API key).
    Tái sử dụng tab khỏe mạnh đã mở sẵn domain mục tiêu hoặc mở tab mới trong cùng profile đã đăng nhập.
    """
    from playwright.sync_api import sync_playwright

    base = (cdp_url or CHROME_CDP_URL).rstrip("/")
    status = check_cdp_status(base)
    if not status["connected"]:
        raise RuntimeError(status["hint"])

    hosts = match_hosts or [urlparse(target_url).netloc]

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(base)
        try:
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = None
            broken_fallback = None
            for existing in context.pages:
                url = existing.url or ""
                if any(h in url for h in hosts):
                    low = url.lower()
                    if "/404" in low or "/app/download" in low:
                        if broken_fallback is None:
                            broken_fallback = existing
                        continue
                    page = existing
                    break

            recovered_broken = False
            if page is None and broken_fallback is not None:
                page = broken_fallback
                recovered_broken = True

            if page is None:
                log_err(f"Mở tab mới tới {target_url}...")
                page = context.new_page()
                page.goto(target_url, wait_until="domcontentloaded", timeout=60000)
                _restore_cdp_page_window(context, page)
                page.bring_to_front()
            else:
                _restore_cdp_page_window(context, page)
                page.bring_to_front()
                if navigate_if_found or recovered_broken:
                    page.goto(target_url, wait_until="domcontentloaded", timeout=60000)

            page.wait_for_timeout(1000)
            if require_login:
                ensure_logged_in(page, target_url)
            yield page
        finally:
            # Không đóng browser của người dùng — chỉ ngắt kết nối CDP
            browser.close()


def ensure_logged_in(page: object, target_url: str) -> None:
    """Dừng ngay nếu trang chuyển hướng sang đăng nhập Google/OpenAI; yêu cầu người dùng tự đăng nhập."""
    current_url = (getattr(page, "url", "") or "").lower()
    if (
        "accounts.google.com" in current_url
        or "/signin" in current_url
        or "auth.openai.com" in current_url
        or "auth0.openai.com" in current_url
        or "/auth/login" in current_url
    ):
        raise RuntimeError(
            f"Trình duyệt chưa đăng nhập tài khoản tại {target_url}. "
            "Vui lòng tự đăng nhập trực tiếp trên cửa sổ Chrome rồi gọi lại lệnh."
        )


def _guess_mime_type(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if ext == ".webp":
        return "image/webp"
    return "image/png"


def _set_files_on_input(file_input: object, str_paths: List[str], page: object) -> None:
    """Đặt 1 hoặc nhiều tệp lên <input type='file'> (tự chia từng tệp nếu không hỗ trợ multiple)."""
    is_multiple = False
    try:
        is_multiple = bool(file_input.evaluate("el => !!el.multiple"))
    except Exception:
        is_multiple = len(str_paths) > 1

    if is_multiple or len(str_paths) == 1:
        file_input.set_input_files(str_paths)
        page.wait_for_timeout(2200)
    else:
        for single in str_paths:
            file_input.set_input_files(single)
            page.wait_for_timeout(1800)


def _upload_via_prosemirror_paste_or_drop(page: object, file_paths: List[Path]) -> bool:
    """Fallback cho Google Flow (ProseMirror): dán/thả trực tiếp đối tượng File ảnh vào ô soạn thảo."""
    payload = [
        {
            "name": p.name,
            "mime": _guess_mime_type(p),
            "b64": base64.b64encode(p.read_bytes()).decode("ascii"),
        }
        for p in file_paths
    ]
    ok = page.evaluate(
        """(files) => {
            const target =
                document.querySelector("div.ProseMirror[contenteditable='true']") ||
                document.querySelector("div[contenteditable='true'][role='textbox']") ||
                document.querySelector("div.ql-editor[contenteditable='true']");
            if (!target) return false;
            target.focus();
            const dt = new DataTransfer();
            for (const f of files) {
                const bin = atob(f.b64);
                const bytes = new Uint8Array(bin.length);
                for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                dt.items.add(new File([bytes], f.name, { type: f.mime }));
            }
            const pasteEvt = new ClipboardEvent('paste', {
                bubbles: true,
                cancelable: true,
                clipboardData: dt,
            });
            target.dispatchEvent(pasteEvt);
            const dropEvt = new DragEvent('drop', {
                bubbles: true,
                cancelable: true,
                dataTransfer: dt,
            });
            target.dispatchEvent(dropEvt);
            return true;
        }""",
        payload,
    )
    if ok:
        page.wait_for_timeout(2800)
    return bool(ok)


def _close_open_popover(page: object) -> None:
    try:
        close_btn = page.locator(".cdk-overlay-container button[aria-label='Close'], button[aria-label='Close']")
        if close_btn.count() > 0 and close_btn.first.is_visible():
            close_btn.first.click()
            page.wait_for_timeout(300)
            return
        if page.locator("[role='dialog'], [role='menu'], .cdk-overlay-container [role='listbox']").count() > 0:
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
    except Exception:
        pass


def _clear_flow_prompt_and_chips(page: object) -> None:
    """Dọn sạch các chip ingredient và text cũ trong thanh prompt Google Flow trước lượt upload mới."""
    url = (getattr(page, "url", "") or "").lower()
    if "flow.google.com" not in url and "labs.google" not in url:
        return
    try:
        # Xóa từng chip thumbnail nằm trong vùng composer (gần div.ProseMirror)
        for _ in range(8):
            removed = page.evaluate(
                """() => {
                    const editor = document.querySelector("div.ProseMirror[contenteditable='true']");
                    if (!editor) return false;
                    const bar = editor.closest("form") || editor.parentElement?.parentElement || document.body;
                    const btns = Array.from(bar.querySelectorAll("button[aria-label*='Remove' i], button[aria-label*='Delete' i], button[aria-label*='Close' i], button[aria-label*='Xóa' i]"));
                    const vis = btns.find(b => b.offsetParent !== null && !b.closest('.cdk-overlay-container'));
                    if (vis) { vis.click(); return true; }
                    return false;
                }"""
            )
            if not removed:
                break
            page.wait_for_timeout(250)
        # Xóa text cũ nếu còn sót trong ProseMirror
        editor = page.locator("div.ProseMirror[contenteditable='true']")
        if editor.count() > 0 and editor.first.is_visible():
            if (editor.first.inner_text() or "").strip():
                editor.first.click()
                page.keyboard.press("Control+A")
                page.keyboard.press("Backspace")
                page.wait_for_timeout(200)
    except Exception:
        pass


def _open_flow_ingredients_drawer(page: object) -> bool:
    """Mở bảng Add ingredients của Google Flow nếu chưa mở."""
    if page.locator(".cdk-overlay-container [role='listbox'], button[aria-label='Upload media']").count() > 0:
        try:
            if page.locator("button[aria-label='Upload media']").first.is_visible():
                return True
        except Exception:
            pass
    for sel in [
        "button[aria-label*='Add ingredients' i]",
        "button[aria-label*='Thêm thành phần' i]",
        "button[aria-label*='Add media' i]",
        "button[aria-label*='Add reference' i]",
    ]:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.first.is_visible():
            loc.first.click()
            page.wait_for_timeout(700)
            return True
    return False


def _attach_flow_assets_by_name(page: object, file_names: List[str], timeout_sec: float = 15.0) -> int:
    """
    Sau khi tải ảnh lên Google Flow (vào Asset list trong .cdk-overlay-container),
    chờ từng tệp xuất hiện trong danh sách rồi bấm chọn để gắn thành chip Ingredient vào ô prompt.
    """
    attached = 0
    listbox_item_sel = (
        ".cdk-overlay-container [role='listbox'] [role='option'], "
        ".cdk-overlay-container [role='listbox'] button, "
        "[role='listbox'][aria-label*='Asset' i] [role='option'], "
        "[role='listbox'][aria-label*='Asset' i] button"
    )
    for fname in file_names:
        # Nếu Flow tự đóng drawer sau khi chọn chip trước đó -> mở lại để chọn ảnh tiếp theo
        if page.locator(".cdk-overlay-container [role='listbox']").count() == 0:
            _open_flow_ingredients_drawer(page)

        # Chờ tiến trình Uploading trong drawer hoàn tất trước khi chọn asset
        try:
            uploading = page.locator(".cdk-overlay-container :text('Uploading')")
            if uploading.count() > 0:
                uploading.first.wait_for(state="hidden", timeout=15000)
        except Exception:
            pass

        deadline = time.monotonic() + timeout_sec
        clicked = False
        while time.monotonic() < deadline:
            candidates = page.locator(listbox_item_sel).filter(has_text=fname)
            if candidates.count() > 0:
                try:
                    target = candidates.first
                    if target.is_visible():
                        target.click(timeout=5000)
                        page.wait_for_timeout(400)
                        # Bấm nút xác nhận "Add to prompt" trong drawer nếu Google Flow yêu cầu xác nhận
                        add_btn = page.locator(
                            ".cdk-overlay-container button:has-text('Add to prompt'), "
                            ".cdk-overlay-container button:has-text('Thêm vào'), "
                            "button:has-text('Add to prompt')"
                        )
                        if add_btn.count() > 0 and add_btn.first.is_visible():
                            add_btn.first.click(timeout=5000)
                            page.wait_for_timeout(600)
                        else:
                            page.wait_for_timeout(400)
                        attached += 1
                        clicked = True
                        log_err(f"Đã gắn ảnh '{fname}' vào thanh prompt Google Flow.")
                        break
                except Exception as exc:
                    log_err(f"Thử chọn '{fname}' trong Asset list: {exc}")
            page.wait_for_timeout(400)

        if not clicked:
            # Fallback: bấm mục đầu tiên mới nhất trong Asset list nếu Flow đổi tên hiển thị
            first_item = page.locator(listbox_item_sel)
            if first_item.count() > 0:
                try:
                    if first_item.first.is_visible():
                        first_item.first.click(timeout=5000)
                        page.wait_for_timeout(800)
                        attached += 1
                        log_err(f"Đã gắn ảnh mới nhất trong Asset list cho '{fname}'.")
                except Exception:
                    pass
    return attached


def upload_files_to_page(page: object, file_paths: List[Path]) -> None:
    """Tải 1 hoặc nhiều tệp ảnh lên giao diện web (hỗ trợ Gemini Web, Google Flow Desktop/Web, file input & file chooser)."""
    if not file_paths:
        return

    _clear_flow_prompt_and_chips(page)
    str_paths = [str(p.resolve()) for p in file_paths]
    log_err(f"Đang tải {len(str_paths)} ảnh lên trình duyệt...")

    # 1. Ưu tiên input[type=file] có sẵn trong DOM (nhanh nhất, ổn định nhất — ưu tiên trong form composer)
    form_file_inputs = page.locator("form input[type='file']")
    file_inputs = form_file_inputs if form_file_inputs.count() > 0 else page.locator("input[type='file']")
    if file_inputs.count() > 0:
        try:
            _set_files_on_input(file_inputs.first, str_paths, page)
            log_err("Đã tải ảnh thành công qua input[type=file]")
            return
        except Exception as exc:
            log_err(f"set_input_files trực tiếp chưa khớp ({exc}), thử nút upload...")

    # 2. Thử nút hidden upload chuẩn của Gemini Web qua JS click (không bị lỗi outside viewport)
    direct_upload_buttons = [
        "button[data-test-id='hidden-local-image-upload-button']",
        "button[data-test-id='hidden-local-file-upload-button']",
    ]
    for sel in direct_upload_buttons:
        loc = page.locator(sel)
        if loc.count() > 0:
            try:
                with page.expect_file_chooser(timeout=8000) as fc_info:
                    loc.first.evaluate("el => el.click()")
                fc_info.value.set_files(str_paths)
                page.wait_for_timeout(2500)
                log_err(f"Đã tải ảnh thành công qua {sel}")
                return
            except Exception as exc:
                log_err(f"Thử {sel} chưa khớp: {exc}")

    # 3. Hỗ trợ nút "Add ingredients to the prompt box" (+) đặc trưng của Google Flow Desktop/Web
    flow_add_selectors = [
        "button[aria-label*='Add ingredients' i]",
        "button[aria-label*='Thêm thành phần' i]",
        "button[aria-label*='Add media' i]",
        "button[aria-label*='Add reference' i]",
    ]
    for sel in flow_add_selectors:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.first.is_visible():
            try:
                # 3a. Thử trường hợp bấm nút mở thẳng file chooser
                with page.expect_file_chooser(timeout=2500) as fc_info:
                    loc.first.click()
                fc_info.value.set_files(str_paths)
                page.wait_for_timeout(2800)
                log_err(f"Đã tải ảnh lên Google Flow qua {sel} (file chooser)")
                return
            except Exception:
                # 3b. Bấm nút đã mở popup/panel chọn Ingredients -> kiểm tra input[type=file] mới xuất hiện
                page.wait_for_timeout(500)
                new_inputs = page.locator("input[type='file']")
                if new_inputs.count() > 0:
                    try:
                        _set_files_on_input(new_inputs.first, str_paths, page)
                        _close_open_popover(page)
                        log_err("Đã tải ảnh lên Google Flow qua input[type=file] trong bảng Ingredients")
                        return
                    except Exception as exc:
                        log_err(f"Lỗi set_input_files trong bảng Ingredients: {exc}")

                # 3c. Tìm nút Upload trong popup/dialog của Google Flow — tải & gắn TUẦN TỰ từng tệp (1 file/lần)
                # để tránh Google Flow từ chối multi-file set_files khi đính kèm Dual-Reference (2 ảnh).
                flow_upload_btns = [
                    ".cdk-overlay-container [role='menuitem']:has-text('Upload')",
                    "[role='menuitem']:has-text('Upload')",
                    ".cdk-overlay-container [role='menuitem']:has-text('Tải')",
                    "[role='menuitem']:has-text('Tải')",
                    ".cdk-overlay-container button[aria-label*='Upload' i]",
                    ".cdk-overlay-container button:has-text('Upload')",
                    "button[aria-label='Upload media']",
                    "button[aria-label*='Upload' i]",
                    "button[aria-label*='Tải lên' i]",
                    "button:has-text('Upload')",
                    "button:has-text('Tải lên')",
                    "button:has-text('Add from device')",
                    "button:has-text('Từ thiết bị')",
                ]
                total_attached = 0
                matched_usel = ""
                for single_path in file_paths:
                    single_str = str(single_path.resolve())
                    if page.locator(".cdk-overlay-container [role='listbox'], .cdk-overlay-container button:has-text('Upload')").count() == 0:
                        _open_flow_ingredients_drawer(page)
                    uploaded_this = False
                    for usel in flow_upload_btns:
                        uloc = page.locator(usel)
                        if uloc.count() > 0 and uloc.first.is_visible():
                            try:
                                with page.expect_file_chooser(timeout=4000) as fc_info:
                                    uloc.first.click(timeout=3000)
                                fc_info.value.set_files([single_str])
                                page.wait_for_timeout(1500)
                                attached = _attach_flow_assets_by_name(
                                    page, [single_path.name], timeout_sec=15.0
                                )
                                total_attached += attached
                                matched_usel = usel
                                uploaded_this = True
                                break
                            except Exception as exc:
                                log_err(f"Thử nút upload Flow {usel} chưa khớp: {exc}")
                                continue
                    if not uploaded_this:
                        log_err(f"Không thể upload tệp '{single_path.name}' lên Google Flow.")
                _close_open_popover(page)
                if total_attached > 0:
                    log_err(
                        f"Đã tải & gắn tuần tự {total_attached}/{len(file_paths)} ảnh lên Google Flow qua nút {matched_usel}"
                    )
                    return

    # 4. Fallback: bấm nút Upload/Add file tổng quát để mở file chooser hoặc menu con (Gemini / ChatGPT)
    upload_selectors = [
        "button[data-testid='composer-plus-btn']",
        "button[aria-label*='Add photos' i]",
        "button[aria-label*='Attach' i]",
        "button[aria-label*='Upload' i]",
        "button[aria-label*='Add files' i]",
        "button[aria-label*='Add image' i]",
        "button[aria-label*='Tải lên' i]",
        "button[aria-label*='Thêm tệp' i]",
        "button[aria-label*='Thêm ảnh' i]",
        "button[mattooltip*='Upload' i]",
    ]
    for sel in upload_selectors:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.first.is_visible():
            try:
                with page.expect_file_chooser(timeout=5000) as fc_info:
                    loc.first.click()
                fc_info.value.set_files(str_paths)
                page.wait_for_timeout(2500)
                return
            except Exception:
                menu_selectors = [
                    "button[data-test-id='local-images-files-uploader-button']",
                    "gem-menu-item:has-text('Files')",
                    "[role='menuitem']:has-text('Upload')",
                    "[role='menuitem']:has-text('Tải')",
                    "button:has-text('Upload files')",
                    "button:has-text('Tải tệp lên')",
                ]
                for msel in menu_selectors:
                    mloc = page.locator(msel)
                    if mloc.count() > 0 and mloc.first.is_visible():
                        try:
                            with page.expect_file_chooser(timeout=6000) as fc_info:
                                mloc.first.click()
                            fc_info.value.set_files(str_paths)
                            page.wait_for_timeout(2500)
                            return
                        except Exception:
                            continue

    # 5. Fallback cuối cùng: dán/thả trực tiếp File ảnh vào ProseMirror / composer
    if _upload_via_prosemirror_paste_or_drop(page, file_paths):
        log_err("Đã tải ảnh qua cơ chế dán/thả trực tiếp vào trình soạn thảo.")
        return

    raise RuntimeError(
        "Không tìm thấy nút tải ảnh lên trên giao diện web hiện tại. "
        "Hãy đảm bảo bạn đang ở đúng màn hình chat Gemini / trình tạo Google Flow."
    )


def _find_enabled_submit_button(page: object):
    """Tìm nút Gửi / Start generation / ChatGPT Send đang hiển thị và sẵn sàng bấm."""
    send_selectors = [
        "button[data-testid='send-button']",
        "button[aria-label*='Start generation' i]",
        "button[aria-label*='Bắt đầu tạo' i]",
        "button[aria-label*='Send prompt' i]",
        "button[aria-label*='Gửi lời nhắc' i]",
        "button[aria-label*='Send' i]",
        "button[aria-label*='Gửi' i]",
        "button[aria-label*='Generate' i]",
        "button[aria-label*='Create' i]",
        "button[aria-label*='Tạo' i]",
        "button.send-button",
        "button:has-text('arrow_forward')",
    ]
    for sel in send_selectors:
        loc = page.locator(sel)
        count = loc.count()
        for idx in range(count):
            btn = loc.nth(idx)
            try:
                if not btn.is_visible():
                    continue
                if not btn.is_enabled():
                    continue
                aria_disabled = (btn.get_attribute("aria-disabled") or "").lower()
                if aria_disabled == "true":
                    continue
                return btn, sel
            except Exception:
                continue
    return None, None


def fill_prompt_and_submit(page: object, prompt: str) -> None:
    """Điền prompt vào ô nhập liệu (ChatGPT / Gemini / Google Flow ProseMirror) và chờ nút gửi sẵn sàng rồi nhấn."""
    input_selectors = [
        "#prompt-textarea",
        "div.ProseMirror[contenteditable='true']",
        "div.ql-editor[contenteditable='true']",
        "rich-textarea div[contenteditable='true']",
        "div[contenteditable='true'][role='textbox']",
        "textarea[placeholder]",
        "textarea",
    ]
    editor = None
    is_prosemirror = False
    is_chatgpt = "chatgpt.com" in (getattr(page, "url", "") or "").lower() or "chat.openai.com" in (getattr(page, "url", "") or "").lower()
    for sel in input_selectors:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.first.is_visible():
            editor = loc.first
            is_prosemirror = ("ProseMirror" in sel) and not is_chatgpt
            break

    if editor is None:
        raise RuntimeError(
            "Không tìm thấy ô nhập prompt trên trang web. Hãy kiểm tra lại cửa sổ Chrome / Google Flow."
        )

    editor.click()
    page.wait_for_timeout(300)
    tag_name = editor.evaluate("el => el.tagName.toLowerCase()")
    if tag_name == "textarea":
        editor.fill(prompt)
    elif is_prosemirror:
        # Trên Google Flow (ProseMirror), không dùng Ctrl+A + Backspace nếu đã có ảnh đính kèm nội tuyến
        existing_text = (editor.inner_text() or "").strip()
        if existing_text:
            page.keyboard.press("End")
            page.keyboard.insert_text(" " + prompt)
        else:
            page.keyboard.insert_text(prompt)
    else:
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.insert_text(prompt)

    page.wait_for_timeout(600)

    # Đợi tối đa 15 giây để ảnh tải xong và nút gửi (Start generation / Send) chuyển sang trạng thái bật
    deadline = time.monotonic() + 15.0
    while time.monotonic() < deadline:
        btn, matched_sel = _find_enabled_submit_button(page)
        if btn is not None:
            btn.click()
            log_err(f"Đã gửi prompt lên giao diện web qua nút ({matched_sel}).")
            return
        page.wait_for_timeout(500)

    editor.click()
    page.wait_for_timeout(200)
    page.keyboard.press("Enter")
    log_err("Đã gửi prompt bằng phím Enter (fallback).")


def snapshot_large_image_srcs(page: object) -> Set[str]:
    """Lấy danh sách src của các ảnh render lớn (phân biệt rõ ảnh do model tạo vs ảnh user upload)."""
    srcs = page.evaluate(
        """() => {
            const host = location.hostname.toLowerCase();
            const isGemini = host.includes('gemini.google.com');
            const isChatGPT = host.includes('chatgpt.com') || host.includes('chat.openai.com');
            const isFlow = host.includes('flow.google.com') || host.includes('labs.google');
            return Array.from(document.querySelectorAll('img'))
                .filter(img => {
                    const maxDim = Math.max(img.naturalWidth || 0, img.naturalHeight || 0);
                    const minDim = Math.min(img.naturalWidth || 0, img.naturalHeight || 0);
                    if (!img.complete || maxDim < 400 || minDim < 220 || !img.src) return false;
                    if (img.src.includes('googleusercontent.com/a/')) return false;
                    if (img.closest('user-query, .user-query-container, .file-preview, .uploader-file-preview, [data-message-author-role="user"]')) return false;
                    if (isGemini) {
                        return !!img.closest('model-response, generated-image, .response-container');
                    }
                    if (isChatGPT) {
                        return !!img.closest('[data-message-author-role="assistant"]');
                    }
                    if (isFlow) {
                        if (img.src.startsWith('blob:') || img.src.startsWith('data:')) return false;
                        if (img.closest('.cdk-overlay-container, [role="listbox"], [role="option"], [role="dialog"], form, .ProseMirror, [contenteditable]')) return false;
                        return true;
                    }
                    return true;
                })
                .map(img => img.src);
        }"""
    )
    return set(srcs or [])


def snapshot_video_srcs(page: object) -> Set[str]:
    """Lấy danh sách src của các thẻ video hiện có trên trang trước khi tạo video mới."""
    srcs = page.evaluate(
        """() => Array.from(document.querySelectorAll('video'))
            .map(v => v.currentSrc || v.src || (v.querySelector('source') ? v.querySelector('source').src : ''))
            .filter(Boolean)"""
    )
    return set(srcs or [])


def _download_browser_resource(page: object, url: str) -> bytes:
    """Tải bytes của ảnh/video từ URL (hỗ trợ https://, data:, blob: và fallback vẽ canvas cho <img>)."""
    if url.startswith("data:"):
        _, b64 = url.split(",", 1)
        return base64.b64decode(b64)

    if url.startswith("blob:"):
        try:
            b64_data = page.evaluate(
                """async (blobUrl) => {
                    const res = await fetch(blobUrl);
                    const buf = await res.arrayBuffer();
                    let binary = '';
                    const bytes = new Uint8Array(buf);
                    const chunk = 0x8000;
                    for (let i = 0; i < bytes.length; i += chunk) {
                        binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
                    }
                    return btoa(binary);
                }""",
                url,
            )
            return base64.b64decode(b64_data)
        except Exception:
            # Fallback cho ảnh blob đã render vào DOM nhưng URL vừa bị revoke
            data_url = page.evaluate(
                """(targetSrc) => {
                    const img = Array.from(document.querySelectorAll('img')).find(i => i.src === targetSrc);
                    if (!img || !img.naturalWidth) return null;
                    const c = document.createElement('canvas');
                    c.width = img.naturalWidth;
                    c.height = img.naturalHeight;
                    c.getContext('2d').drawImage(img, 0, 0);
                    return c.toDataURL('image/png');
                }""",
                url,
            )
            if data_url and "," in data_url:
                return base64.b64decode(data_url.split(",", 1)[1])
            raise

    resp = page.request.get(url, timeout=60000)
    if resp.ok:
        return resp.body()

    # Fallback: tải qua fetch() trong ngữ cảnh trang (giữ nguyên cookie/header phiên ChatGPT/Flow)
    try:
        b64_data = page.evaluate(
            """async (targetUrl) => {
                const res = await fetch(targetUrl, { credentials: 'include' });
                if (!res.ok) return null;
                const buf = await res.arrayBuffer();
                let binary = '';
                const bytes = new Uint8Array(buf);
                const chunk = 0x8000;
                for (let i = 0; i < bytes.length; i += chunk) {
                    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
                }
                return btoa(binary);
            }""",
            url,
        )
        if b64_data:
            return base64.b64decode(b64_data)
    except Exception:
        pass

    raise RuntimeError(f"Không thể tải tài nguyên ({resp.status}): {url}")


def _is_chatgpt_still_generating(page: object) -> bool:
    """Kiểm tra ChatGPT Web có đang trong quá trình tạo ảnh (nút Stop còn hiển thị) để tránh tải ảnh mờ dở dang."""
    url = (getattr(page, "url", "") or "").lower()
    if "chatgpt.com" not in url and "chat.openai.com" not in url:
        return False
    try:
        stop_btn = page.locator("button[data-testid='stop-button']")
        return stop_btn.count() > 0 and stop_btn.first.is_visible()
    except Exception:
        return False


def wait_and_download_new_image(
    page: object,
    before_srcs: Set[str],
    out_path: Path,
    timeout_seconds: int = 180,
) -> Path:
    """Chờ ảnh mới xuất hiện trên giao diện web và lưu về out_path."""
    start = time.monotonic()
    while time.monotonic() - start < timeout_seconds:
        current = snapshot_large_image_srcs(page)
        new_srcs = [s for s in current if s not in before_srcs]
        if new_srcs:
            if _is_chatgpt_still_generating(page):
                elapsed = round(time.monotonic() - start, 1)
                log_err(f"ChatGPT đang hoàn thiện ảnh độ nét cao... ({elapsed}s / {timeout_seconds}s)")
                page.wait_for_timeout(3000)
                continue
            url_now = (getattr(page, "url", "") or "").lower()
            is_flow_page = "flow.google.com" in url_now or "labs.google" in url_now
            # Trên Google Flow grid, ảnh mới sinh ra nằm ở ĐẦU lưới (index 0); trên Gemini/ChatGPT chat nằm ở CUỐI (-1).
            target_src = new_srcs[0] if is_flow_page else new_srcs[-1]
            try:
                data = _download_browser_resource(page, target_src)
                if len(data) > 5000:
                    out_path.write_bytes(data)
                    log_err(f"Đã tải ảnh mới về: {out_path}")
                    return out_path
            except Exception as exc:
                log_err(f"Ảnh mới chưa sẵn sàng để tải ({exc}), chờ thêm...")
        elapsed = round(time.monotonic() - start, 1)
        log_err(f"Đang chờ ảnh render từ trình duyệt... ({elapsed}s / {timeout_seconds}s)")
        page.wait_for_timeout(3000)

    raise TimeoutError(
        f"Quá thời gian chờ ({timeout_seconds}s) nhưng chưa thấy ảnh render mới xuất hiện trên trình duyệt."
    )


def wait_and_download_new_video(
    page: object,
    before_srcs: Set[str],
    out_path: Path,
    poll_interval_seconds: int = 8,
    max_wait_seconds: int = 540,
) -> Path:
    """Chờ video mới xuất hiện trên giao diện web (Flow / Gemini) và lưu .mp4 về out_path."""
    start = time.monotonic()
    poll_ms = max(3000, int(poll_interval_seconds) * 1000)
    while time.monotonic() - start < max_wait_seconds:
        current = snapshot_video_srcs(page)
        new_srcs = [s for s in current if s not in before_srcs]
        if new_srcs:
            url_now = (getattr(page, "url", "") or "").lower()
            is_flow_page = "flow.google.com" in url_now or "labs.google" in url_now
            # Trên Google Flow grid, ảnh mới sinh ra nằm ở ĐẦU lưới (index 0); trên Gemini/ChatGPT chat nằm ở CUỐI (-1).
            target_src = new_srcs[0] if is_flow_page else new_srcs[-1]
            data = _download_browser_resource(page, target_src)
            out_path.write_bytes(data)
            log_err(f"Đã tải video mới về: {out_path}")
            return out_path
        elapsed = round(time.monotonic() - start, 1)
        log_err(f"Đang chờ video từ trình duyệt... ({elapsed}s / {max_wait_seconds}s)")
        page.wait_for_timeout(poll_ms)

    raise TimeoutError(
        f"Quá thời gian chờ ({max_wait_seconds}s) nhưng chưa thấy video mới xuất hiện trên trình duyệt."
    )
