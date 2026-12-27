"""Generate AutoLearning brand assets (logo / wordmark / favicons) with Pillow.

Overwrites the corresponding files under web/public/brand so every existing
reference in the Next.js app picks up the new brand without code changes.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BRAND_DIR = ROOT / "web" / "public" / "brand"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

PRIMARY = (180, 80, 30, 255)       # #b4501e  (light-theme primary)
PRIMARY_LIGHT = (224, 138, 100, 255)  # #e08a64
ACCENT = (244, 166, 104, 255)      # #f4a668


def _font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT_BOLD, size)
    except OSError:
        return ImageFont.load_default()


def _rounded_mark(size: int, fill_from, fill_to, letter_color=(255, 255, 255, 255)) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    # Diagonal gradient on a rounded square mask.
    grad = Image.new("RGBA", (size, size))
    gd = ImageDraw.Draw(grad)
    for y in range(size):
        t = y / max(1, size - 1)
        color = tuple(
            int(fill_from[i] + (fill_to[i] - fill_from[i]) * t) for i in range(3)
        ) + (255,)
        gd.line([(0, y), (size, y)], fill=color)
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    radius = int(size * 0.22)
    md.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    img.paste(grad, (0, 0), mask)

    draw = ImageDraw.Draw(img)
    font = _font(int(size * 0.58))
    box = draw.textbbox((0, 0), "A", font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x = (size - tw) / 2 - box[0]
    y = (size - th) / 2 - box[1]
    draw.text((x, y), "A", font=font, fill=letter_color)

    # Small accent dot (learning spark) at the top-right.
    r = max(2, int(size * 0.07))
    cx, cy = int(size * 0.77), int(size * 0.23)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
    return img


def _wordmark(width: int, height: int, color) -> Image.Image:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    text = "AutoLearning"
    font_size = int(height * 0.72)
    font = _font(font_size)
    box = draw.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x = (width - tw) / 2 - box[0]
    y = (height - th) / 2 - box[1]
    draw.text((x, y), text, font=font, fill=color)
    return img


def _full_lockup(width: int, height: int, mark: Image.Image, word: Image.Image) -> Image.Image:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mark_size = int(height * 0.82)
    mark_resized = mark.resize((mark_size, mark_size), Image.LANCZOS)
    word_h = int(height * 0.6)
    scale = word_h / word.height
    word_resized = word.resize((int(word.width * scale), word_h), Image.LANCZOS)
    gap = int(height * 0.16)
    total = mark_size + gap + word_resized.width
    x = (width - total) // 2
    y = (height - mark_size) // 2
    img.alpha_composite(mark_resized, (x, y))
    img.alpha_composite(word_resized, (x + mark_size + gap, (height - word_h) // 2))
    return img


def main() -> None:
    BRAND_DIR.mkdir(parents=True, exist_ok=True)

    color_mark = _rounded_mark(512, PRIMARY, PRIMARY_LIGHT)
    black_mark = _rounded_mark(512, (0, 0, 0, 255), (0, 0, 0, 255))
    color_word = _wordmark(1200, 310, PRIMARY)
    black_word = _wordmark(1200, 303, (0, 0, 0, 255))

    outputs = {
        "color-logo.png": color_mark,
        "black-logo.png": black_mark,
        "color-word.png": color_word,
        "black-word.png": black_word,
        "color-full.png": _full_lockup(1600, 313, color_mark, color_word),
        "black-full.png": _full_lockup(1600, 313, black_mark, black_word),
    }
    for name, image in outputs.items():
        image.save(BRAND_DIR / name)

    color_mark.resize((32, 32), Image.LANCZOS).save(BRAND_DIR / "favicon-32x32.png")
    color_mark.resize((16, 16), Image.LANCZOS).save(BRAND_DIR / "favicon-16x16.png")
    color_mark.resize((180, 180), Image.LANCZOS).save(BRAND_DIR / "apple-touch-icon.png")
    for public_name in ("favicon-16x16.png", "favicon-32x32.png", "apple-touch-icon.png"):
        color_mark.resize(
            {"favicon-16x16.png": (16, 16), "favicon-32x32.png": (32, 32), "apple-touch-icon.png": (180, 180)}[public_name],
            Image.LANCZOS,
        ).save(ROOT / "web" / "public" / public_name)
    print("brand assets written to", BRAND_DIR)


if __name__ == "__main__":
    main()
