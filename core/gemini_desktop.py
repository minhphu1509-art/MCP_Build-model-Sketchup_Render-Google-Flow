"""
Cầu nối điều khiển ứng dụng Google Gemini Desktop (Windows Electron) qua Windows UI Automation.
Cho phép Studio và MCP Server render phối cảnh trực tiếp trên app Gemini cài đặt trên máy tính.
"""

import ctypes
import json
import subprocess
import sys
import tempfile
import uuid
from ctypes import wintypes
from pathlib import Path
from typing import Any, Dict, List

from core.config import (
    BASE_DIR,
    GEMINI_APP_EXE_PATH,
    GEMINI_APP_SHORTCUT_PATH,
    GEMINI_DOWNLOADS_DIR,
)

UIA_SCRIPT_PATH = BASE_DIR / "scripts" / "gemini-uia.ps1"


def _parse_last_json(stdout: str) -> Dict[str, Any]:
    lines = [ln.strip() for ln in (stdout or "").splitlines() if ln.strip()]
    for line in reversed(lines):
        if line.startswith("{") and line.endswith("}"):
            return json.loads(line)
    raise RuntimeError(f"Phản hồi không hợp lệ từ Gemini UIA bridge: {(stdout or '')[:300]}")


def _run_uia(action: str, extra_args: List[str] | None = None, timeout_seconds: int = 30) -> Dict[str, Any]:
    if sys.platform != "win32":
        raise RuntimeError("Cầu nối Gemini Desktop App chỉ hỗ trợ trên Windows.")
    if not UIA_SCRIPT_PATH.is_file():
        raise RuntimeError(f"Không tìm thấy script cầu nối: {UIA_SCRIPT_PATH}")

    cmd = [
        "powershell.exe",
        "-STA",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(UIA_SCRIPT_PATH),
        "-Action",
        action,
        "-ShortcutPath",
        GEMINI_APP_SHORTCUT_PATH,
        "-ExePath",
        GEMINI_APP_EXE_PATH,
        "-DownloadsDir",
        GEMINI_DOWNLOADS_DIR,
    ]
    if extra_args:
        cmd.extend(extra_args)

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    data = _parse_last_json(proc.stdout)
    if proc.returncode != 0 and not data.get("state"):
        raise RuntimeError(data.get("error") or proc.stderr.strip() or f"Gemini UIA exited with code {proc.returncode}")
    return data


def _is_process_running(exe_name: str) -> bool:
    """Kiểm tra nhanh tiến trình theo tên EXE qua Win32 Toolhelp (< 2ms, không spawn PowerShell)."""
    if sys.platform != "win32":
        return False

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", ctypes.c_wchar * 260),
        ]

    TH32CS_SNAPPROCESS = 0x00000002
    INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel32.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32FirstW.restype = wintypes.BOOL
    kernel32.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32NextW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    try:
        snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap == INVALID_HANDLE_VALUE or not snap:
            return True
        try:
            entry = PROCESSENTRY32W()
            entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
            target = exe_name.lower()
            ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
            while ok:
                if (entry.szExeFile or "").lower() == target:
                    return True
                ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
            return False
        finally:
            kernel32.CloseHandle(snap)
    except Exception:
        return True


def check_gemini_desktop_status() -> Dict[str, Any]:
    if not _is_process_running("Gemini.exe"):
        return {
            "connected": False,
            "state": "NOT_RUNNING",
            "shortcut_path": GEMINI_APP_SHORTCUT_PATH,
            "executable_path": GEMINI_APP_EXE_PATH,
            "window_title": None,
            "process_id": None,
            "downloads_dir": GEMINI_DOWNLOADS_DIR,
            "message": 'Gemini Desktop App chưa chạy. Bấm "Mở Gemini App" để khởi chạy.',
        }
    try:
        data = _run_uia("status", timeout_seconds=20)
        state = str(data.get("state") or "DISCONNECTED")
        return {
            "connected": state == "READY",
            "state": state,
            "shortcut_path": data.get("shortcutPath") or GEMINI_APP_SHORTCUT_PATH,
            "executable_path": data.get("executablePath") or GEMINI_APP_EXE_PATH,
            "window_title": data.get("windowTitle"),
            "process_id": data.get("processId"),
            "downloads_dir": data.get("downloadsDir") or GEMINI_DOWNLOADS_DIR,
            "message": data.get("message") or "",
        }
    except Exception as exc:
        return {
            "connected": False,
            "state": "DISCONNECTED",
            "shortcut_path": GEMINI_APP_SHORTCUT_PATH,
            "executable_path": GEMINI_APP_EXE_PATH,
            "downloads_dir": GEMINI_DOWNLOADS_DIR,
            "message": f"Không thể kiểm tra Gemini Desktop App: {exc}",
        }


def launch_gemini_desktop(restart_if_needed: bool = True) -> Dict[str, Any]:
    extra = ["-RestartIfNeeded"] if restart_if_needed else []
    data = _run_uia("launch", extra_args=extra, timeout_seconds=40)
    state = str(data.get("state") or "DISCONNECTED")
    return {
        "connected": state == "READY",
        "state": state,
        "shortcut_path": data.get("shortcutPath") or GEMINI_APP_SHORTCUT_PATH,
        "executable_path": data.get("executablePath") or GEMINI_APP_EXE_PATH,
        "window_title": data.get("windowTitle"),
        "process_id": data.get("processId"),
        "downloads_dir": data.get("downloadsDir") or GEMINI_DOWNLOADS_DIR,
        "message": data.get("message") or "",
    }


def new_gemini_desktop_chat() -> Dict[str, Any]:
    return _run_uia("new_chat", timeout_seconds=30)


def render_via_gemini_desktop(
    prompt: str,
    image_paths: List[Path],
    out_path: Path,
    aspect_ratio: str = "16:9",
    new_chat: bool = False,
    timeout_seconds: int = 180,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload_file = Path(tempfile.gettempdir()) / f"studio_gemini_desktop_{uuid.uuid4().hex[:10]}.json"
    payload = {
        "prompt": prompt,
        "imagePaths": [str(Path(p).resolve()) for p in image_paths],
        "outputPath": str(out_path.resolve()),
        "aspectRatio": aspect_ratio,
        "newChat": bool(new_chat),
        "timeoutMs": int(timeout_seconds) * 1000,
    }
    payload_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    try:
        res = _run_uia(
            "render_image",
            extra_args=["-PayloadFile", str(payload_file)],
            timeout_seconds=int(timeout_seconds) + 45,
        )
        if not res.get("ok") or not res.get("outputPath"):
            raise RuntimeError(res.get("error") or "Gemini Desktop App không trả về ảnh kết quả.")
        saved = Path(res["outputPath"])
        if not saved.is_file():
            raise RuntimeError(f"Không tìm thấy tệp ảnh đã lưu từ Gemini Desktop App: {saved}")
        return saved
    finally:
        payload_file.unlink(missing_ok=True)
