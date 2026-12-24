from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().with_name("icons")
SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)]
BASE = 256


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"):
        path = Path("C:/Windows/Fonts") / name
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font_size: int,
    fill: str,
) -> None:
    font = load_font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bx0, by0, bx1, by1 = box
    x = bx0 + (bx1 - bx0 - tw) / 2 - bbox[0]
    y = by0 + (by1 - by0 - th) / 2 - bbox[1]
    draw.text((x, y), text, font=font, fill=fill)


def save_ico(img: Image.Image, filename: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / filename
    img.save(out, format="ICO", sizes=SIZES)
    print(f"Created {out.name}")


def make_parent_icon() -> None:
    img = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Back red PDF document card
    d.rounded_rectangle((18, 22, 168, 214), radius=24, fill="#DC2626", outline="#991B1B", width=6)
    draw_centered_text(d, (26, 62, 160, 148), "PDF", 60, "#FFFFFF")

    # Front image card with mountain & sun
    d.rounded_rectangle((90, 92, 238, 236), radius=24, fill="#FFFFFF", outline="#0F766E", width=10)
    d.rounded_rectangle((106, 108, 222, 220), radius=14, fill="#CCFBF1")
    d.ellipse((172, 124, 204, 156), fill="#F59E0B")
    d.polygon([(108, 216), (148, 158), (186, 216)], fill="#0D9488")
    d.polygon([(148, 216), (184, 174), (220, 216)], fill="#115E59")

    save_ico(img, "pdf_to_img.ico")


def make_direct_icon(filename: str, label: str, accent: str, accent_dark: str) -> None:
    img = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Clean image card
    d.rounded_rectangle((22, 20, 234, 236), radius=28, fill="#FFFFFF", outline=accent_dark, width=10)
    # Mini landscape inside upper half
    d.rounded_rectangle((40, 38, 216, 140), radius=16, fill="#F1F5F9")
    d.ellipse((160, 54, 194, 88), fill="#F59E0B")
    d.polygon([(46, 136), (98, 72), (148, 136)], fill=accent)
    d.polygon([(112, 136), (156, 86), (210, 136)], fill=accent_dark)

    # Bold format pill at bottom
    d.rounded_rectangle((36, 148, 220, 220), radius=18, fill=accent)
    draw_centered_text(d, (36, 148, 220, 220), label, 58, "#FFFFFF")

    save_ico(img, filename)


def make_folder_icon(filename: str, label: str, badge_bg: str, badge_dark: str, font_size: int = 56) -> None:
    img = Image.new("RGBA", (BASE, BASE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Folder back tab
    d.rounded_rectangle((14, 34, 118, 92), radius=18, fill="#D97706")
    # Folder body
    d.rounded_rectangle((14, 58, 242, 208), radius=24, fill="#FBBF24", outline="#B45309", width=8)
    # Slight highlight bar at top of folder front
    d.rounded_rectangle((24, 72, 232, 92), radius=10, fill="#FDE68A")

    # Format badge overlapping bottom-right/center
    d.rounded_rectangle((38, 128, 234, 230), radius=22, fill=badge_bg, outline=badge_dark, width=8)
    draw_centered_text(d, (38, 128, 234, 230), label, font_size, "#FFFFFF")

    save_ico(img, filename)


def main() -> None:
    make_parent_icon()
    make_direct_icon("here_jpg.ico", "JPG", "#EA580C", "#9A3412")
    make_direct_icon("here_png.ico", "PNG", "#0284C7", "#075985")
    make_folder_icon("folder_jpg.ico", "JPG", "#EA580C", "#9A3412", font_size=58)
    make_folder_icon("folder_png.ico", "PNG", "#0284C7", "#075985", font_size=58)
    make_folder_icon("folder_png300.ico", "HD", "#7C3AED", "#4C1D95", font_size=62)


if __name__ == "__main__":
    main()
