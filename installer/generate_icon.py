"""Generate high-resolution multi-size architectural .ico for PhuDong MCP Render."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def build_icon(out_ico: Path) -> None:
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded architectural charcoal badge (#18181B)
    margin = 24
    radius = 96
    draw.rounded_rectangle(
        [margin, margin, size - margin, size - margin],
        radius=radius,
        fill=(24, 24, 27, 255),
    )

    # Subtle inner architectural frame (#3F3F46)
    inner = 54
    draw.rounded_rectangle(
        [inner, inner, size - inner, size - inner],
        radius=66,
        outline=(82, 82, 91, 255),
        width=6,
    )

    # Small warm-bone architectural accent bar at top-left
    draw.rounded_rectangle([88, 92, 168, 108], radius=8, fill=(247, 246, 243, 220))

    # Crisp geometric "PD" monogram centered
    font = None
    for font_path in [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]:
        if Path(font_path).is_file():
            font = ImageFont.truetype(font_path, 215)
            break
    if font is None:
        font = ImageFont.load_default()

    text = "PD"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (size - tw) / 2 - bbox[0]
    ty = (size - th) / 2 - bbox[1] + 12
    draw.text((tx, ty), text, fill=(247, 246, 243, 255), font=font)

    out_ico.parent.mkdir(parents=True, exist_ok=True)
    img.save(
        out_ico,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    print(f"ICON_OK: {out_ico}")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    build_icon(base / "PhuDongMCPRender.ico")
