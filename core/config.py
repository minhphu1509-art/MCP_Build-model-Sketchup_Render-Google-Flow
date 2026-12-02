import os
import sys
from pathlib import Path
from typing import Dict

BASE_DIR = Path(__file__).resolve().parent.parent


def log_err(msg: str) -> None:
    """Ghi log ra stderr để đảm bảo luồng JSON-RPC trên stdout luôn sạch."""
    print(f"[gemini-arch-studio] {msg}", file=sys.stderr, flush=True)


def _load_local_dotenv() -> Dict[str, str]:
    """Đọc nhẹ tệp .env cục bộ nếu tồn tại (không ghi đè biến môi trường hệ thống)."""
    env_path = BASE_DIR / ".env"
    loaded: Dict[str, str] = {}
    if not env_path.is_file():
        return loaded

    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ and value:
                os.environ[key] = value
                loaded[key] = value
    except OSError as exc:
        log_err(f"Không thể đọc tệp .env: {exc}")
    return loaded


_load_local_dotenv()

INPUT_DIR = Path(os.environ.get("ARCH_INPUT_DIR") or str(BASE_DIR / "inputs"))
OUTPUT_DIR = Path(os.environ.get("ARCH_OUTPUT_DIR") or str(BASE_DIR / "outputs"))
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHROME_CDP_URL = (
    os.environ.get("CHROME_CDP_URL") or "http://127.0.0.1:9222"
).rstrip("/")
FLOW_CDP_URL = (
    os.environ.get("FLOW_CDP_URL") or "http://127.0.0.1:9224"
).rstrip("/")
GEMINI_WEB_URL = (
    os.environ.get("GEMINI_WEB_URL") or "https://gemini.google.com/app"
).strip()
FLOW_WEB_URL = (
    os.environ.get("FLOW_WEB_URL") or "https://flow.google.com"
).strip()
CHATGPT_WEB_URL = (
    os.environ.get("CHATGPT_WEB_URL") or "https://chatgpt.com/"
).strip()

GEMINI_APP_SHORTCUT_PATH = (
    os.environ.get("GEMINI_APP_SHORTCUT_PATH")
    or str(Path.home() / "OneDrive" / "Máy tính" / "Gemini.lnk")
).strip()
FLOW_APP_SHORTCUT_PATH = (
    os.environ.get("FLOW_APP_SHORTCUT_PATH")
    or str(Path.home() / "OneDrive" / "Máy tính" / "Google Flow.lnk")
).strip()
GEMINI_APP_EXE_PATH = (
    os.environ.get("GEMINI_APP_EXE_PATH")
    or str(Path(os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")) / "Google" / "Gemini" / "Gemini.exe")
).strip()
GEMINI_DOWNLOADS_DIR = (
    os.environ.get("GEMINI_DOWNLOADS_DIR")
    or str(Path.home() / "Downloads")
).strip()
CHATGPT_APP_EXE_PATH = (
    os.environ.get("CHATGPT_APP_EXE_PATH") or ""
).strip()
CHATGPT_CDP_URL = (
    os.environ.get("CHATGPT_CDP_URL") or "http://127.0.0.1:9223"
).rstrip("/")
CHATGPT_DOWNLOADS_DIR = (
    os.environ.get("CHATGPT_DOWNLOADS_DIR")
    or str(Path.home() / "Downloads")
).strip()
