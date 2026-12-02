"""
Cầu nối điều khiển ứng dụng ChatGPT Desktop (Windows Chromium) trực tiếp qua CDP (:9223).
Cho phép Studio và MCP Server gửi ảnh + prompt render trực tiếp trên app ChatGPT cài đặt trên máy tính
mà không phụ thuộc focus bàn phím hay clipboard hệ thống.
"""

import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from core.browser_cdp import (
    _download_browser_resource,
    _restore_cdp_page_window,
    _set_files_on_input,
    bring_windows_app_to_front,
    get_listening_pids_for_port,
    spawn_visible_gui,
)
from core.config import (
    CHATGPT_APP_EXE_PATH,
    CHATGPT_CDP_URL,
    CHATGPT_DOWNLOADS_DIR,
    log_err,
)

_CACHED_CHATGPT_EXE: Optional[str] = None


def _resolve_chatgpt_exe() -> Optional[str]:
    """Tự động định vị tệp ChatGPT.exe đã cài đặt từ Windows Store (OpenAI.ChatGPT / OpenAI.Codex)."""
    global _CACHED_CHATGPT_EXE
    if _CACHED_CHATGPT_EXE and Path(_CACHED_CHATGPT_EXE).is_file():
        return _CACHED_CHATGPT_EXE

    if CHATGPT_APP_EXE_PATH and Path(CHATGPT_APP_EXE_PATH).is_file():
        _CACHED_CHATGPT_EXE = CHATGPT_APP_EXE_PATH
        return _CACHED_CHATGPT_EXE

    if sys.platform != "win32":
        return None

    ps_cmd = (
        "$pkgs = @(Get-AppxPackage -Name '*OpenAI.ChatGPT*' -ErrorAction SilentlyContinue); "
        "if (-not $pkgs -or $pkgs.Count -eq 0) { $pkgs = @(Get-AppxPackage -Name '*OpenAI.Codex*' -ErrorAction SilentlyContinue) }; "
        "foreach ($p in $pkgs) { "
        "  foreach ($rel in @('app\\ChatGPT.exe', 'ChatGPT.exe')) { "
        "    $cand = Join-Path $p.InstallLocation $rel; "
        "    if (Test-Path -LiteralPath $cand) { Write-Output $cand; exit 0 } "
        "  } "
        "}"
    )
    try:
        out = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd],
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).strip()
        for line in out.splitlines():
            p = line.strip()
            if p and Path(p).is_file():
                _CACHED_CHATGPT_EXE = p
                return p
    except Exception:
        pass
    return None


def _fetch_chatgpt_cdp_info(cdp_url: Optional[str] = None) -> Dict[str, Any]:
    base = (cdp_url or CHATGPT_CDP_URL).rstrip("/")
    try:
        with urllib.request.urlopen(f"{base}/json/version", timeout=2) as resp:
            ver = json.loads(resp.read().decode("utf-8"))
        with urllib.request.urlopen(f"{base}/json/list", timeout=2) as resp:
            targets = json.loads(resp.read().decode("utf-8"))
        pages = [t for t in targets if t.get("type") == "page"]
        return {
            "connected": len(pages) > 0,
            "cdp_url": base,
            "browser": ver.get("Browser", ""),
            "pages": pages,
        }
    except (urllib.error.URLError, TimeoutError, OSError):
        return {
            "connected": False,
            "cdp_url": base,
            "browser": "",
            "pages": [],
        }


def check_chatgpt_desktop_status() -> Dict[str, Any]:
    cdp = _fetch_chatgpt_cdp_info()
    exe = _resolve_chatgpt_exe()
    if cdp["connected"]:
        title = (cdp["pages"][0].get("title") or "ChatGPT") if cdp["pages"] else "ChatGPT"
        return {
            "connected": True,
            "state": "READY",
            "cdp_url": cdp["cdp_url"],
            "executable_path": exe or "",
            "window_title": title,
            "downloads_dir": CHATGPT_DOWNLOADS_DIR,
            "message": "ChatGPT Desktop App đã kết nối CDP :9223 và sẵn sàng render!",
        }
    return {
        "connected": False,
        "state": "NOT_RUNNING",
        "cdp_url": cdp["cdp_url"],
        "executable_path": exe or "",
        "window_title": None,
        "downloads_dir": CHATGPT_DOWNLOADS_DIR,
        "message": (
            'ChatGPT Desktop chưa kết nối CDP :9223. Bấm "Mở ChatGPT App" để khởi chạy.'
            if exe
            else "Không tìm thấy ứng dụng ChatGPT Desktop đã cài đặt trên máy."
        ),
    }


def _focus_chatgpt_desktop_window() -> bool:
    """Đưa cửa sổ ChatGPT Desktop lên trên cùng (qua cả CDP setWindowBounds lẫn Win32 PID match)."""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(CHATGPT_CDP_URL)
            try:
                ctx = browser.contexts[0]
                if ctx.pages:
                    _restore_cdp_page_window(ctx, ctx.pages[0])
                    ctx.pages[0].bring_to_front()
            finally:
                browser.close()
    except Exception:
        pass
    try:
        port = int(CHATGPT_CDP_URL.rsplit(":", 1)[-1])
    except ValueError:
        port = 9223
    pids = get_listening_pids_for_port(port)
    return bring_windows_app_to_front(
        pids=pids or None,
        process_names=["chatgpt.exe", "codex.exe"],
    )


def launch_chatgpt_desktop(restart_if_needed: bool = True, wait_seconds: int = 20) -> Dict[str, Any]:
    current = check_chatgpt_desktop_status()
    if current["connected"]:
        if _focus_chatgpt_desktop_window():
            return current
        # Đang chạy ngầm ở khay hệ thống (không có cửa sổ hiển thị) -> khởi chạy lại để mở cửa sổ
        log_err("ChatGPT Desktop đang chạy ngầm trong khay hệ thống, khởi chạy lại cửa sổ hiển thị...")

    exe = _resolve_chatgpt_exe()
    if not exe:
        raise RuntimeError("Không tìm thấy tệp ChatGPT.exe của ứng dụng ChatGPT Desktop trên máy.")

    if (restart_if_needed or current["connected"]) and sys.platform == "win32":
        subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -in @('ChatGPT','Codex') } | Stop-Process -Force -ErrorAction SilentlyContinue",
            ],
            capture_output=True,
            timeout=10,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        time.sleep(1.5)

    port = CHATGPT_CDP_URL.rsplit(":", 1)[-1]
    spawn_visible_gui(exe, f"--remote-debugging-port={port}", working_dir=str(Path(exe).parent))

    deadline = time.monotonic() + max(5, int(wait_seconds))
    while time.monotonic() < deadline:
        st = check_chatgpt_desktop_status()
        if st["connected"]:
            if not _focus_chatgpt_desktop_window():
                time.sleep(0.8)
                _focus_chatgpt_desktop_window()
            return st
        time.sleep(0.8)

    return check_chatgpt_desktop_status()


def _snapshot_chatgpt_app_images(page: object) -> Set[str]:
    srcs = page.evaluate(
        """() => Array.from(document.querySelectorAll('img'))
            .filter(img => {
                if (!img.complete || !img.src) return false;
                if (img.naturalWidth < 380 || img.naturalHeight < 280) return false;
                if (img.closest('[data-message-author-role="user"]')) return false;
                if (img.closest('button[aria-label*="mẫu"], [class*="aspect-[4/5]"]')) return false;
                return true;
            })
            .map(img => img.src)"""
    )
    return set(srcs or [])


def _is_chatgpt_app_generating(page: object) -> bool:
    for sel in [
        "button[data-testid='stop-button']",
        "button[aria-label*='Dừng' i]",
        "button[aria-label*='Stop' i]",
    ]:
        loc = page.locator(sel)
        if loc.count() > 0:
            try:
                if loc.first.is_visible():
                    return True
            except Exception:
                pass
    return False


def _find_chatgpt_app_send_button(page: object):
    for sel in [
        "button[aria-label='Gửi']",
        "button[data-testid='send-button']",
        "button[aria-label*='Send prompt' i]",
        "button[aria-label*='Send message' i]",
        "button[aria-label='Send']",
        "button[aria-label*='Gửi' i]",
    ]:
        loc = page.locator(sel)
        for idx in range(loc.count()):
            btn = loc.nth(idx)
            try:
                if not btn.is_visible() or not btn.is_enabled():
                    continue
                if (btn.get_attribute("aria-disabled") or "").lower() == "true":
                    continue
                return btn, sel
            except Exception:
                continue
    return None, None


def _dismiss_chatgpt_overlays(page: object) -> None:
    """Đóng các hộp thoại overlay/thông báo (codex-dialog-overlay) nếu đang che màn hình ChatGPT Desktop."""
    try:
        overlay = page.locator(".codex-dialog-overlay[data-state='open'], [role='dialog']")
        if overlay.count() > 0:
            page.keyboard.press("Escape")
            page.wait_for_timeout(350)
    except Exception:
        pass


def render_via_chatgpt_desktop(
    prompt: str,
    image_paths: List[Path],
    out_path: Path,
    aspect_ratio: str = "16:9",
    new_chat: bool = False,
    timeout_seconds: int = 180,
) -> Path:
    """Gửi ảnh & prompt trực tiếp sang ChatGPT Desktop App qua CDP :9223 và tải ảnh kết quả."""
    from playwright.sync_api import sync_playwright

    out_path.parent.mkdir(parents=True, exist_ok=True)
    st = check_chatgpt_desktop_status()
    if not st["connected"]:
        st = launch_chatgpt_desktop(restart_if_needed=True, wait_seconds=22)
    if not st["connected"]:
        raise RuntimeError(st["message"])

    str_paths = [str(Path(p).resolve()) for p in image_paths]

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CHATGPT_CDP_URL)
        try:
            page = browser.contexts[0].pages[0]
            page.bring_to_front()
            _focus_chatgpt_desktop_window()
            _dismiss_chatgpt_overlays(page)

            if new_chat:
                page.keyboard.press("Control+Shift+O")
                page.wait_for_timeout(1200)

            page.wait_for_selector("div.ProseMirror[contenteditable='true']", timeout=15000)
            _dismiss_chatgpt_overlays(page)
            before_srcs = _snapshot_chatgpt_app_images(page)

            # 1. Tải ảnh trực tiếp qua input[type=file] của ChatGPT Desktop
            if str_paths:
                file_input = None
                for sel in [
                    "input[type='file'][accept='image/*'][multiple]",
                    "input[type='file'][accept*='image'][multiple]",
                    "input[type='file'][multiple]",
                    "input[type='file'][accept*='image']",
                    "input[type='file']",
                ]:
                    loc = page.locator(sel)
                    if loc.count() > 0:
                        file_input = loc.first
                        break

                if file_input is None:
                    raise RuntimeError("Không tìm thấy input[type=file] trên ChatGPT Desktop App.")
                _set_files_on_input(file_input, str_paths, page)
                log_err(f"Đã tải {len(str_paths)} ảnh lên ChatGPT Desktop App (CDP :9223).")

            # 2. Điền prompt vào ProseMirror
            _dismiss_chatgpt_overlays(page)
            editor = page.locator("div.ProseMirror[contenteditable='true']").first
            editor.click(force=True)
            page.wait_for_timeout(300)
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.keyboard.insert_text(prompt)
            page.wait_for_timeout(600)

            # 3. Chờ ảnh tải xong & nút Gửi bật sáng rồi bấm
            deadline_send = time.monotonic() + 20.0
            submitted = False
            while time.monotonic() < deadline_send:
                _dismiss_chatgpt_overlays(page)
                btn, matched = _find_chatgpt_app_send_button(page)
                if btn is not None:
                    try:
                        btn.click(timeout=5000)
                    except Exception:
                        btn.evaluate("el => el.click()")
                    log_err(f"Đã gửi ảnh & prompt lên ChatGPT Desktop App qua nút ({matched}).")
                    submitted = True
                    break
                page.wait_for_timeout(500)

            if not submitted:
                editor.click()
                page.wait_for_timeout(200)
                page.keyboard.press("Enter")
                log_err("Đã gửi prompt lên ChatGPT Desktop App bằng phím Enter.")

            # 4. Chờ ChatGPT hoàn thiện ảnh (nút Stop tắt) và tải ảnh mới về out_path
            deadline = time.monotonic() + timeout_seconds
            while time.monotonic() < deadline:
                page.wait_for_timeout(3000)
                if _is_chatgpt_app_generating(page):
                    elapsed = round(time.monotonic() - (deadline - timeout_seconds), 1)
                    log_err(f"ChatGPT Desktop đang tạo ảnh... ({elapsed}s / {timeout_seconds}s)")
                    continue

                current = _snapshot_chatgpt_app_images(page)
                new_srcs = [s for s in current if s not in before_srcs]
                if new_srcs:
                    target_src = new_srcs[-1]
                    try:
                        data = _download_browser_resource(page, target_src)
                        if len(data) > 5000:
                            out_path.write_bytes(data)
                            log_err(f"Đã lưu ảnh render từ ChatGPT Desktop về: {out_path}")
                            return out_path
                    except Exception as exc:
                        log_err(f"Ảnh mới chưa sẵn sàng để tải ({exc}), thử lại...")

            raise TimeoutError(
                f"Quá thời gian chờ ({timeout_seconds}s) ảnh render từ ChatGPT Desktop App."
            )
        finally:
            browser.close()
