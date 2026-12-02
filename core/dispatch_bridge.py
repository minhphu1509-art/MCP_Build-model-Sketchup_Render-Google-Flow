"""
Cầu nối lệnh & ảnh (Dispatch Bridge) giữa phần mềm Arch Studio Control Panel và Google Antigravity.
Lưu gói lệnh chuẩn JSON vào thư mục cục bộ antigravity_queue/ để Antigravity đọc qua MCP tool
`get_studio_dispatch` và thực thi trực tiếp trên Gemini Web hoặc Google Flow.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.config import BASE_DIR, log_err

QUEUE_DIR = BASE_DIR / "antigravity_queue"
LATEST_FILE = QUEUE_DIR / "latest_dispatch.json"


def _ensure_queue_dir() -> None:
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)


def create_dispatch(payload: Dict[str, Any]) -> dict:
    """Tạo và lưu một gói lệnh + đường dẫn ảnh mới gửi sang Google Antigravity."""
    _ensure_queue_dir()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dispatch_id = f"agy_{stamp}_{uuid.uuid4().hex[:4]}"

    record: Dict[str, Any] = {
        "dispatch_id": dispatch_id,
        "status": "pending",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        **payload,
        "result": None,
    }

    target_file = QUEUE_DIR / f"{dispatch_id}.json"
    serialized = json.dumps(record, ensure_ascii=False, indent=2)
    target_file.write_text(serialized, encoding="utf-8")
    LATEST_FILE.write_text(serialized, encoding="utf-8")

    log_err(f"Đã tạo gói lệnh gửi Antigravity: {dispatch_id} (action={record.get('action')}, target={record.get('target')})")
    return record


def get_dispatch(dispatch_id: Optional[str] = None) -> dict:
    """Đọc gói lệnh mới nhất (hoặc theo dispatch_id) để Antigravity thực thi."""
    _ensure_queue_dir()
    if dispatch_id:
        path = QUEUE_DIR / f"{Path(dispatch_id).name}.json"
    else:
        path = LATEST_FILE

    if not path.is_file():
        return {
            "found": False,
            "message": "Chưa có gói lệnh nào được gửi từ Arch Studio Control Panel.",
        }

    data = json.loads(path.read_text(encoding="utf-8"))
    data["found"] = True
    return data


def list_dispatches(limit: int = 15) -> List[dict]:
    """Liệt kê các gói lệnh đã gửi sang Antigravity (mới nhất trước)."""
    _ensure_queue_dir()
    files = [
        p
        for p in QUEUE_DIR.glob("agy_*.json")
        if p.is_file()
    ]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    items: List[dict] = []
    for p in files[:limit]:
        try:
            items.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return items


def update_dispatch_status(
    dispatch_id: str,
    status: str,
    output_paths: Optional[List[str]] = None,
    summary: Optional[str] = None,
) -> dict:
    """Cập nhật kết quả thực thi từ Antigravity trả ngược về phần mềm máy tính."""
    _ensure_queue_dir()
    safe_id = Path(dispatch_id).name
    path = QUEUE_DIR / f"{safe_id}.json"
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy gói lệnh: {dispatch_id}")

    record = json.loads(path.read_text(encoding="utf-8"))
    record["status"] = status
    record["updated_at"] = datetime.now().isoformat(timespec="seconds")
    record["result"] = {
        "output_paths": output_paths or [],
        "summary": summary or "",
    }

    serialized = json.dumps(record, ensure_ascii=False, indent=2)
    path.write_text(serialized, encoding="utf-8")

    # Đồng bộ vào latest_dispatch.json nếu trùng ID
    if LATEST_FILE.is_file():
        try:
            latest = json.loads(LATEST_FILE.read_text(encoding="utf-8"))
            if latest.get("dispatch_id") == safe_id:
                LATEST_FILE.write_text(serialized, encoding="utf-8")
        except Exception:
            pass

    return record
