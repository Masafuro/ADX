"""Compose the ARLE.cc YouTube channel banner (2560 x 1440 px) from repo assets."""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

BG_PATH = HERE / "background_lowangle_pcb_raw.jpg"
WORDMARK_PATH = REPO_ROOT / "logo" / "arle-cc-white-transparent.png"
OUT_PATH = HERE / "arle_cc_youtube_banner_2560x1440.png"

BW, BH = 2560, 1440
TAGLINE = "OPEN BOARD.  OPEN ENCLOSURE.  OPEN CONTROL."
WM_HEIGHT = 164
GAP = 50
TRACKING = 5
BG_BRIGHTNESS = 0.86
BG_CONTRAST = 1.08
VIGNETTE_ALPHA = 42
FG_COLOR = "#F8FAFC"
TAG_COLOR = "#CBD5E1"


def load_mono(size: int) -> ImageFont.ImageFont:
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def tint_rgba(im: Image.Image, hex_col: str) -> Image.Image:
    r, g, b = tuple(int(hex_col.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    solid = Image.new("RGBA", im.size, (r, g, b, 255))
    solid.putalpha(im.split()[3])
    return solid


def fit_height(im: Image.Image, target_h: int) -> Image.Image:
    w = int(round(im.width * (target_h / im.height)))
    return im.resize((w, target_h), Image.Resampling.LANCZOS)


def draw_d3_mark(mark_h: int, color: str = FG_COLOR) -> Image.Image:
    """Render the D3 monoline corner mark matching d3_bold_flat_dark.svg."""
    ms = mark_h * 4
    img = Image.new("RGBA", (ms, ms), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = ms / 13.71

    def px(x: float, y: float) -> tuple[float, float]:
        return ((x + 6.01) * u, (y + 6.21) * u)

    ox0, oy0 = -4.9, -5.1
    R, t, arm = 4.0, 1.22, 12.1
    hw = t / 2.0

    band = [px(ox0 - hw, oy0 + arm), px(ox0 - hw, oy0 + R)]
    for i in range(81):
        a = math.radians(180.0 + 90.0 * i / 80.0)
        band.append(px(ox0 + R + (R + hw) * math.cos(a), oy0 + R + (R + hw) * math.sin(a)))
    band.extend([px(ox0 + arm, oy0 - hw), px(ox0 + arm, oy0 + hw)])
    for i in range(80, -1, -1):
        a = math.radians(180.0 + 90.0 * i / 80.0)
        band.append(px(ox0 + R + (R - hw) * math.cos(a), oy0 + R + (R - hw) * math.sin(a)))
    band.extend([px(ox0 + hw, oy0 + R), px(ox0 + hw, oy0 + arm)])
    d.polygon(band, fill=color)

    cx, cy = px(1.1, 0.9)
    ro, ri = (3.0 + hw) * u, (3.0 - hw) * u
    d.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=color)
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=(0, 0, 0, 0))
    return img.resize((mark_h, mark_h), Image.Resampling.LANCZOS)


def draw_tracked_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font: ImageFont.ImageFont, fill: str, tracking: int) -> None:
    widths = [draw.textlength(ch, font=font) for ch in text]
    x = cx - (sum(widths) + tracking * (len(text) - 1)) / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def main() -> None:
    bg = Image.open(BG_PATH).convert("RGB").resize((BW, BH), Image.Resampling.LANCZOS)
    bg = ImageEnhance.Brightness(bg).enhance(BG_BRIGHTNESS)
    bg = ImageEnhance.Contrast(bg).enhance(BG_CONTRAST)
    canvas = Image.alpha_composite(
        bg.convert("RGBA"),
        Image.new("RGBA", (BW, BH), (10, 13, 18, VIGNETTE_ALPHA)),
    )

    wm = fit_height(tint_rgba(Image.open(WORDMARK_PATH).convert("RGBA"), FG_COLOR), WM_HEIGHT)
    mark = draw_d3_mark(int(WM_HEIGHT * 1.05), FG_COLOR)
    sx = (BW - (mark.width + GAP + wm.width)) // 2
    sy = (BH - WM_HEIGHT) // 2 - 22
    canvas.paste(mark, (sx, sy + (WM_HEIGHT - mark.height) // 2), mark)
    canvas.paste(wm, (sx + mark.width + GAP, sy), wm)

    draw = ImageDraw.Draw(canvas)
    draw_tracked_text(draw, BW / 2, sy + WM_HEIGHT + 36, TAGLINE, load_mono(22), TAG_COLOR, TRACKING)

    canvas.convert("RGB").save(OUT_PATH)
    print(f"Saved: {OUT_PATH} ({BW}x{BH})")


if __name__ == "__main__":
    main()
