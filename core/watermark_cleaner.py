"""
Tự động làm sạch watermark nhỏ ở góc dưới bên phải (như biểu tượng ngôi sao của Gemini Web)
bằng kỹ thuật ghép vá liền mạch (Seamless Gradient Patch + Feathered Mask) dùng Pillow,
giữ nguyên 100% độ phân giải gốc của ảnh.
"""

from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFilter

from core.config import log_err


def _build_feathered_mask(width: int, height: int, feather: int) -> Image.Image:
    """Tạo mặt nạ alpha làm mềm mép trên & mép trái để vá hòa nhập không lộ đường biên."""
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    inset = max(4, feather)
    draw.rectangle((inset, inset, width, height), fill=255)
    return mask.filter(ImageFilter.GaussianBlur(radius=max(3, feather // 2)))


def _build_blended_patch(
    img: Image.Image,
    roi_box: Tuple[int, int, int, int],
) -> Image.Image:
    """
    Tạo mảng vá kết hợp vùng sạch liền kề bên trái và phía trên vùng góc dưới phải,
    pha trộn mượt theo hướng ngang/dọc để giữ đúng texture nền (mặt đường, gạch, cỏ, tường).
    """
    x0, y0, x1, y1 = roi_box
    rw, rh = x1 - x0, y1 - y0

    left_x0 = max(0, x0 - rw)
    left_patch = img.crop((left_x0, y0, left_x0 + rw, y1))

    top_y0 = max(0, y0 - rh)
    top_patch = img.crop((x0, top_y0, x1, top_y0 + rh))

    # Tạo gradient mask chéo để ưu tiên vùng trái gần mép trái và vùng trên gần mép trên
    grad = Image.new("L", (rw, rh), 128)
    px = grad.load()
    denom = max(1, rw + rh)
    for y in range(rh):
        for x in range(rw):
            # Gần cạnh trên -> ưu tiên top_patch; gần cạnh trái -> ưu tiên left_patch
            ratio = (x + (rh - y)) / denom
            px[x, y] = int(max(0, min(255, ratio * 255)))

    blended = Image.composite(top_patch, left_patch, grad)
    return blended


def clean_corner_watermark(
    image_path: str | Path,
    output_path: str | Path | None = None,
    box_ratio: float = 0.085,
) -> Path:
    """
    Xóa watermark góc dưới bên phải của ảnh và lưu đè (hoặc lưu sang output_path).
    - box_ratio: tỷ lệ vùng góc dưới phải so với cạnh ảnh (mặc định 8.5%, vừa khít dấu ngôi sao Gemini).
    """
    src = Path(image_path)
    if not src.is_file():
        raise FileNotFoundError(f"Không tìm thấy ảnh cần xóa watermark: {image_path}")

    dst = Path(output_path) if output_path else src

    with Image.open(src) as raw:
        original_mode = raw.mode
        img = raw.convert("RGB")
        w, h = img.size

        rw = max(56, min(int(w * box_ratio), w // 3))
        rh = max(56, min(int(h * box_ratio), h // 3))
        x0, y0 = w - rw, h - rh
        roi_box = (x0, y0, w, h)

        patch = _build_blended_patch(img, roi_box)
        feather = max(8, min(rw, rh) // 5)
        mask = _build_feathered_mask(rw, rh, feather)

        cleaned = img.copy()
        cleaned.paste(patch, (x0, y0), mask)

        if original_mode == "RGBA":
            cleaned = cleaned.convert("RGBA")

        save_kwargs = {}
        if dst.suffix.lower() in {".jpg", ".jpeg"}:
            save_kwargs["quality"] = 95
        cleaned.save(dst, **save_kwargs)

    log_err(f"Đã tự động xóa watermark góc dưới phải: {dst.name}")
    return dst.resolve()
