from datetime import datetime
from pathlib import Path
from typing import Optional

from PIL import Image

from core.config import INPUT_DIR, OUTPUT_DIR

ALLOWED_MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov"}
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_VIDEO_EXTS = {".mp4", ".mov"}


def validate_image_file(image_path: str) -> Path:
    """Kiểm tra tệp ảnh tồn tại và đọc được trước khi tải lên trình duyệt."""
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp ảnh: {image_path}")
    if path.suffix.lower() not in ALLOWED_IMAGE_EXTS:
        raise ValueError(
            f"Định dạng ảnh không hỗ trợ ({path.suffix}). Hỗ trợ: {sorted(ALLOWED_IMAGE_EXTS)}"
        )
    with Image.open(path) as img:
        img.verify()
    return path.resolve()


def build_output_path(
    output_filename: Optional[str],
    prefix: str,
    default_ext: str,
    allowed_exts: set[str],
) -> Path:
    """Tạo đường dẫn lưu kết quả an toàn trong OUTPUT_DIR (chặn path traversal)."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if output_filename:
        safe_name = Path(output_filename).name.strip()
        if not safe_name:
            safe_name = f"{prefix}_{stamp}{default_ext}"
    else:
        safe_name = f"{prefix}_{stamp}{default_ext}"

    if Path(safe_name).suffix.lower() not in allowed_exts:
        safe_name += default_ext

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR / safe_name


def list_workspace_files(folder: str = "inputs") -> dict:
    """
    Liệt kê tệp ảnh/video trong thư mục 'inputs' hoặc 'outputs',
    sắp xếp từ mới nhất đến cũ nhất.
    """
    target = INPUT_DIR if folder.lower() == "inputs" else OUTPUT_DIR
    target.mkdir(parents=True, exist_ok=True)

    files = [
        p
        for p in target.iterdir()
        if p.is_file() and p.suffix.lower() in ALLOWED_MEDIA_EXTS
    ]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    return {
        "folder": str(target.resolve()),
        "count": len(files),
        "files": [
            {
                "name": p.name,
                "path": str(p.resolve()),
                "size_kb": round(p.stat().st_size / 1024, 1),
                "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(
                    timespec="seconds"
                ),
            }
            for p in files
        ],
    }
