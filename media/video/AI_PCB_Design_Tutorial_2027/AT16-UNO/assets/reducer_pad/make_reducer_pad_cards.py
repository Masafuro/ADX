#!/usr/bin/env python3
"""
Generate 3 crisp 1920x1080 ARLE.cc-styled explainer cards for Reducer Pad
(for AT16-UNO Episode 3 / G1: Architecture & Naming).

Uses 2x supersampling (3840x2160 -> LANCZOS 1920x1080) with Pillow only.
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
LORA_ITALIC = pathlib.Path(
    "/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/marketing/AI_PCB_Design_Tutorial_2027/assets/fonts/lora/Lora-Italic.ttf"
)

# ARLE.cc Design Tokens
BG_PAPER = "#FFFFFF"
BG_SURFACE = "#F4F5F7"
BG_ALT = "#EAECEF"
BORDER = "#D8DCE3"
BORDER_STRONG = "#B8C0CC"
INK = "#12151C"
INK_SUB = "#3F4754"
INK_MUTED = "#5B6472"
YELLOW = "#F2E700"
YELLOW_SOFT = "#FAF7B8"
GREEN = "#009E60"
GREEN_SOFT = "#E6F6EF"
RED = "#FF4B00"
RED_TEXT = "#C43800"
RED_SOFT = "#FFF0EA"
BLUE = "#1971FF"
BLUE_SOFT = "#EBF2FF"
PURPLE = "#8800AA"
PURPLE_SOFT = "#F3E5F5"
TEAL = "#00695C"
TEAL_SOFT = "#E0F2F1"

S = 2  # supersample scale
W, H = 1920 * S, 1080 * S


def f_sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size * S)


def f_mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size * S)


def f_lora(size: int) -> ImageFont.FreeTypeFont:
    if LORA_ITALIC.exists():
        f = ImageFont.truetype(str(LORA_ITALIC), size * S)
        try:
            f.set_variation_by_axes([600])
        except Exception:
            pass
        return f
    return f_sans(size, bold=True)


def rrect(draw: ImageDraw.ImageDraw, xy, r, fill=None, outline=None, width=2):
    x1, y1, x2, y2 = [v * S for v in xy]
    draw.rounded_rectangle([x1, y1, x2, y2], radius=r * S, fill=fill, outline=outline, width=width * S)


def line(draw: ImageDraw.ImageDraw, p1, p2, fill=INK, width=2):
    draw.line([p1[0] * S, p1[1] * S, p2[0] * S, p2[1] * S], fill=fill, width=width * S)


def poly(draw: ImageDraw.ImageDraw, pts, fill=None, outline=None, width=2):
    spts = [(x * S, y * S) for x, y in pts]
    draw.polygon(spts, fill=fill)
    if outline:
        draw.line(spts + [spts[0]], fill=outline, width=width * S, joint="curve")


def arrow_h(draw: ImageDraw.ImageDraw, x1, x2, y, fill=INK_SUB, width=2, head=10):
    line(draw, (x1, y), (x2, y), fill=fill, width=width)
    # left arrow
    poly(draw, [(x1, y), (x1 + head, y - head * 0.55), (x1 + head, y + head * 0.55)], fill=fill)
    # right arrow
    poly(draw, [(x2, y), (x2 - head, y - head * 0.55), (x2 - head, y + head * 0.55)], fill=fill)


def arrow_v(draw: ImageDraw.ImageDraw, x, y1, y2, fill=INK_SUB, width=2, head=10):
    line(draw, (x, y1), (x, y2), fill=fill, width=width)
    poly(draw, [(x, y1), (x - head * 0.55, y1 + head), (x + head * 0.55, y1 + head)], fill=fill)
    poly(draw, [(x, y2), (x - head * 0.55, y2 - head), (x + head * 0.55, y2 - head)], fill=fill)


def text_at(draw: ImageDraw.ImageDraw, xy, txt, font, fill=INK, anchor="la"):
    draw.text((xy[0] * S, xy[1] * S), txt, font=font, fill=fill, anchor=anchor)


def base_canvas(badge: str, title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG_PAPER)
    draw = ImageDraw.Draw(img)

    # Top 6px JIS CUD yellow hairline
    draw.rectangle([0, 0, W, 6 * S], fill=YELLOW)

    # Industrial black nameplate header (y=6..108)
    draw.rectangle([0, 6 * S, W, 108 * S], fill=INK)
    # Small yellow square stamp + ARLE.cc
    draw.rectangle([64 * S, 47 * S, 80 * S, 63 * S], fill=YELLOW)
    text_at(draw, (96, 55), "ARLE.cc", f_sans(26, bold=True), fill="#FFFFFF", anchor="lm")
    text_at(draw, (230, 55), "/  EASYEDA REDUCER PAD", f_mono(18, bold=False), fill="#B8C0CC", anchor="lm")
    # Right badge
    rrect(draw, (1620, 34, 1856, 78), 6, fill="#252A35", outline=YELLOW, width=2)
    text_at(draw, (1738, 56), badge, f_mono(17, bold=True), fill=YELLOW, anchor="mm")

    # Subtle engineering dot grid background
    for gx in range(64, 1920, 48):
        for gy in range(132, 1010, 48):
            draw.ellipse([gx * S - 1, gy * S - 1, gx * S + 1, gy * S + 1], fill="#E4E7EC")

    # Title bar with left yellow accent
    draw.rectangle([64 * S, 138 * S, 72 * S, 214 * S], fill=YELLOW)
    text_at(draw, (94, 140), title, f_sans(44, bold=True), fill=INK)
    text_at(draw, (94, 194), subtitle, f_sans(22, bold=False), fill=INK_MUTED)

    # Footer
    draw.rectangle([0, 1020 * S, W, H], fill=BG_SURFACE)
    line(draw, (0, 1020), (1920, 1020), fill=BORDER, width=2)
    text_at(draw, (64, 1050), "github.com/Masafuro/easyeda-reducer-pad", f_mono(17), fill=INK_SUB, anchor="lm")
    text_at(draw, (1856, 1050), "AI PCB Design Tutorial 2027  ·  AT16-UNO", f_mono(17), fill=INK_MUTED, anchor="rm")
    return img, draw


def save_png(img: Image.Image, name: str) -> pathlib.Path:
    out = HERE / name
    img.resize((1920, 1080), Image.Resampling.LANCZOS).save(out, format="PNG", optimize=True)
    return out


# ---------------------------------------------------------------------------
# CARD 01: One Net, One Rule (Before vs After)
# ---------------------------------------------------------------------------
def build_card_01():
    img, draw = base_canvas(
        "REDUCER PAD · 01 / 03",
        "Why Split a Net?  One Net, One Rule.",
        "Keep strict trace-width rules across a 5 V power trunk and a 0.40 mm-pitch VQFN-20 pin.",
    )

    # LEFT PANEL: WITHOUT REDUCER PAD
    rrect(draw, (64, 252, 926, 972), 14, fill=BG_PAPER, outline=BORDER_STRONG, width=2)
    draw.rectangle([64 * S, 252 * S, 926 * S, 314 * S], fill=RED_SOFT)
    line(draw, (64, 314), (926, 314), fill=RED, width=3)
    text_at(draw, (96, 283), "✕  WITHOUT REDUCER PAD", f_mono(22, bold=True), fill=RED_TEXT, anchor="lm")
    text_at(draw, (894, 283), "1 MIXED NET", f_mono(16, bold=True), fill=RED_TEXT, anchor="rm")

    # Diagram box
    rrect(draw, (104, 348, 886, 650), 10, fill=BG_SURFACE, outline=BORDER, width=2)
    # Dashed constraint region
    cx1, cy1, cx2, cy2 = 500, 398, 700, 600
    for xx in range(cx1, cx2, 16):
        line(draw, (xx, cy1), (min(xx + 9, cx2), cy1), fill=RED, width=2)
        line(draw, (xx, cy2), (min(xx + 9, cx2), cy2), fill=RED, width=2)
    for yy in range(cy1, cy2, 16):
        line(draw, (cx1, yy), (cx1, min(yy + 9, cy2)), fill=RED, width=2)
        line(draw, (cx2, yy), (cx2, min(yy + 9, cy2)), fill=RED, width=2)
    text_at(draw, (600, 380), "CONSTRAINT REGION (EXCEPTION)", f_mono(14, bold=True), fill=RED_TEXT, anchor="mm")

    # Thick 5V trace necking down awkwardly
    draw.rectangle([150 * S, 468 * S, 540 * S, 532 * S], fill=RED)
    text_at(draw, (345, 500), "5V (1.50 / 0.40 mm)", f_mono(18, bold=True), fill="#FFFFFF", anchor="mm")
    # Neck-down
    draw.rectangle([540 * S, 488 * S, 680 * S, 512 * S], fill=RED)
    text_at(draw, (578, 558), "forced neck-down", f_mono(14), fill=RED_TEXT, anchor="mm")

    # VQFN-20 chip edge
    rrect(draw, (688, 416, 848, 584), 6, fill=INK, outline=INK, width=2)
    for py in (444, 472, 500, 528, 556):
        draw.rectangle([668 * S, (py - 8) * S, 694 * S, (py + 8) * S], fill="#C9A227")
    text_at(draw, (768, 488), "VQFN-20", f_mono(18, bold=True), fill="#FFFFFF", anchor="mm")
    text_at(draw, (768, 518), "0.40 mm", f_mono(14), fill=YELLOW, anchor="mm")
    text_at(draw, (768, 540), "pitch", f_mono(14), fill="#B8C0CC", anchor="mm")

    # Bullet list left
    bullets_bad = [
        ("Mixed rules in one net", "Thick trunk and thin IC branch share one NetClass."),
        ("Exception sprawl", "Needs Constraint Regions and manual DRC waivers."),
        ("Noisy AI reviews", "Harder to tell real bugs from allowed exceptions."),
    ]
    by = 696
    for h, sub in bullets_bad:
        draw.ellipse([104 * S, (by + 6) * S, 122 * S, (by + 24) * S], fill=RED)
        text_at(draw, (140, by), h, f_sans(23, bold=True), fill=INK)
        text_at(draw, (140, by + 32), sub, f_sans(18), fill=INK_SUB)
        by += 82

    # RIGHT PANEL: WITH REDUCER PAD
    rrect(draw, (994, 252, 1856, 972), 14, fill=BG_PAPER, outline=GREEN, width=3)
    draw.rectangle([994 * S, 252 * S, 1856 * S, 314 * S], fill=GREEN_SOFT)
    line(draw, (994, 314), (1856, 314), fill=GREEN, width=3)
    text_at(draw, (1026, 283), "✓  WITH REDUCER PAD (NT*)", f_mono(22, bold=True), fill=GREEN, anchor="lm")
    text_at(draw, (1824, 283), "2 CLEAN NETS", f_mono(16, bold=True), fill=GREEN, anchor="rm")

    # Diagram box
    rrect(draw, (1034, 348, 1816, 650), 10, fill=BG_SURFACE, outline=BORDER, width=2)
    # Net A rule label
    rrect(draw, (1064, 376, 1344, 412), 5, fill=RED_SOFT, outline=RED, width=2)
    text_at(draw, (1204, 394), "NET_5V_TRUNK (min 0.40)", f_mono(15, bold=True), fill=RED_TEXT, anchor="mm")
    # Net B rule label
    rrect(draw, (1446, 376, 1712, 412), 5, fill=BLUE_SOFT, outline=BLUE, width=2)
    text_at(draw, (1579, 394), "NET_5V_MCU (0.20)", f_mono(15, bold=True), fill=BLUE, anchor="mm")

    # Wide trunk trace
    draw.rectangle([1072 * S, 468 * S, 1338 * S, 532 * S], fill=RED)
    text_at(draw, (1204, 500), "5V TRUNK", f_mono(18, bold=True), fill="#FFFFFF", anchor="mm")

    # Reducer Pad trapezoid right in the middle!
    poly(draw, [(1338, 460), (1374, 460), (1448, 488), (1480, 488), (1480, 512), (1448, 512), (1374, 540), (1338, 540)],
         fill=PURPLE_SOFT, outline=PURPLE, width=3)
    # Pads inside
    draw.rectangle([1344 * S, 466 * S, 1374 * S, 534 * S], fill=RED)
    draw.rectangle([1448 * S, 492 * S, 1474 * S, 508 * S], fill=BLUE)
    # Bridge copper highlight
    poly(draw, [(1374, 466), (1448, 492), (1448, 508), (1374, 534)], fill="#A855F7", outline=PURPLE, width=2)
    text_at(draw, (1409, 574), "NT* (BOM = No)", f_mono(16, bold=True), fill=PURPLE, anchor="mm")
    text_at(draw, (1409, 598), "ADX_RED_040_020", f_mono(14), fill=INK_MUTED, anchor="mm")

    # Thin branch trace
    draw.rectangle([1480 * S, 488 * S, 1614 * S, 512 * S], fill=BLUE)

    # VQFN-20 chip edge
    rrect(draw, (1622, 416, 1782, 584), 6, fill=INK, outline=INK, width=2)
    for py in (444, 472, 500, 528, 556):
        draw.rectangle([1602 * S, (py - 8) * S, 1628 * S, (py + 8) * S], fill="#C9A227")
    text_at(draw, (1702, 488), "VQFN-20", f_mono(18, bold=True), fill="#FFFFFF", anchor="mm")
    text_at(draw, (1702, 518), "0.40 mm", f_mono(14), fill=YELLOW, anchor="mm")
    text_at(draw, (1702, 540), "pitch", f_mono(14), fill="#B8C0CC", anchor="mm")

    # Bullet list right
    bullets_good = [
        ("Pure One Net, One Rule", "Every net keeps one uncompromising width rule."),
        ("Zero Constraint Regions", "DRC catches any width mistake cleanly & instantly."),
        ("Zero physical part cost", "Mask-closed copper only — no resistor, no BOM/CPL."),
    ]
    by = 696
    for h, sub in bullets_good:
        draw.ellipse([1034 * S, (by + 6) * S, 1052 * S, (by + 24) * S], fill=GREEN)
        text_at(draw, (1070, by), h, f_sans(23, bold=True), fill=INK)
        text_at(draw, (1070, by + 32), sub, f_sans(18), fill=INK_SUB)
        by += 82

    # Middle arrow indicator
    rrect(draw, (934, 478, 986, 530), 26, fill=INK, outline=YELLOW, width=3)
    text_at(draw, (960, 504), "→", f_sans(28, bold=True), fill=YELLOW, anchor="mm")

    return save_png(img, "card_01_one_net_one_rule.png")


# ---------------------------------------------------------------------------
# CARD 02: Anatomy of a Reducer Pad + Real EasyEDA Pro Renders
# ---------------------------------------------------------------------------
def build_card_02():
    img, draw = base_canvas(
        "REDUCER PAD · 02 / 03",
        "Anatomy of a Reducer Pad  (ADX_RED_150_020)",
        "Two mask-closed SMD pads joined later by a live tapered bridging-copper FILL.",
    )

    # LEFT: Technical CAD Zoom Box
    rrect(draw, (64, 252, 1216, 972), 14, fill=BG_PAPER, outline=BORDER_STRONG, width=2)
    draw.rectangle([64 * S, 252 * S, 1216 * S, 308 * S], fill=BG_SURFACE)
    line(draw, (64, 308), (1216, 308), fill=BORDER, width=2)
    text_at(draw, (94, 280), "TOP-DOWN GEOMETRY  (SCALE DRAWING · 1.40 mm PITCH)", f_mono(17, bold=True), fill=INK_SUB, anchor="lm")

    # Center coordinates (mm -> px) with generous top & bottom margins
    px_per_mm = 240
    cx, cy = 620, 578
    p1x = cx - 0.70 * px_per_mm
    p2x = cx + 0.70 * px_per_mm
    l1, w1 = 0.50 * px_per_mm, 1.50 * px_per_mm
    l2, w2 = 0.40 * px_per_mm, 0.20 * px_per_mm

    # Assembly outline (Top Assembly Layer 9, teal)
    asm = [
        (p1x - l1 / 2 - 12, cy - w1 / 2 - 12),
        (p1x + 8, cy - w1 / 2 - 12),
        (p2x - 8, cy - w2 / 2 - 12),
        (p2x + l2 / 2 + 12, cy - w2 / 2 - 12),
        (p2x + l2 / 2 + 12, cy + w2 / 2 + 12),
        (p2x - 8, cy + w2 / 2 + 12),
        (p1x + 8, cy + w1 / 2 + 12),
        (p1x - l1 / 2 - 12, cy + w1 / 2 + 12),
    ]
    poly(draw, asm, fill=None, outline="#16A085", width=5)
    # Pin 1 bar on Layer 9
    bar_x = p1x - l1 / 2 - 34
    line(draw, (bar_x, cy - 120), (bar_x, cy + 120), fill="#16A085", width=7)

    # Tapered Bridge Copper FILL (synced post-route)
    bridge = [
        (p1x, cy - w1 / 2),
        (p2x, cy - w2 / 2),
        (p2x, cy + w2 / 2),
        (p1x, cy + w1 / 2),
    ]
    poly(draw, bridge, fill=BLUE_SOFT, outline=BLUE, width=4)
    # Diagonal hatch inside bridge to suggest "generated copper FILL"
    for hx in range(int(p1x) + 20, int(p2x) - 10, 26):
        t = (hx - p1x) / (p2x - p1x)
        half = (w1 / 2) * (1 - t) + (w2 / 2) * t
        line(draw, (hx, cy - half + 3), (hx, cy + half - 3), fill="#93C5FD", width=2)

    # Pad 1 (Wide)
    draw.rectangle([(p1x - l1 / 2) * S, (cy - w1 / 2) * S, (p1x + l1 / 2) * S, (cy + w1 / 2) * S],
                   fill=RED, outline="#7F1D1D", width=3 * S)
    text_at(draw, (p1x, cy - 18), "PAD 1", f_mono(24, bold=True), fill="#FFFFFF", anchor="mm")
    text_at(draw, (p1x, cy + 16), "WIDE (W)", f_mono(16, bold=True), fill=YELLOW, anchor="mm")

    # Pad 2 (Thin)
    draw.rectangle([(p2x - l2 / 2) * S, (cy - w2 / 2) * S, (p2x + l2 / 2) * S, (cy + w2 / 2) * S],
                   fill=RED, outline="#7F1D1D", width=3 * S)
    text_at(draw, (p2x, cy), "PAD 2 (T)", f_mono(15, bold=True), fill="#FFFFFF", anchor="mm")

    # Center dashed ticks for pitch
    line(draw, (p1x, cy + w1 / 2 + 18), (p1x, cy + w1 / 2 + 64), fill=INK_MUTED, width=2)
    line(draw, (p2x, cy + w2 / 2 + 18), (p2x, cy + w1 / 2 + 64), fill=INK_MUTED, width=2)
    arrow_h(draw, p1x, p2x, cy + w1 / 2 + 48, fill=INK, width=2)
    text_at(draw, ((p1x + p2x) / 2, cy + w1 / 2 + 78), "1.40 mm pitch", f_mono(18, bold=True), fill=INK, anchor="mm")

    # Raw pad gap dimension above
    gap_l = p1x + l1 / 2
    gap_r = p2x - l2 / 2
    line(draw, (gap_l, cy - w1 / 2 - 16), (gap_l, cy - w1 / 2 - 58), fill=INK_MUTED, width=2)
    line(draw, (gap_r, cy - w2 / 2 - 16), (gap_r, cy - w1 / 2 - 58), fill=INK_MUTED, width=2)
    arrow_h(draw, gap_l, gap_r, cy - w1 / 2 - 42, fill=BLUE, width=2)
    text_at(draw, ((gap_l + gap_r) / 2, cy - w1 / 2 - 66), "0.95 mm raw gap (pre-sync)", f_mono(16, bold=True), fill=BLUE, anchor="mm")

    # Left height dimension (1.50 mm)
    line(draw, (p1x - l1 / 2 - 48, cy - w1 / 2), (p1x - l1 / 2 - 110, cy - w1 / 2), fill=INK_MUTED, width=2)
    line(draw, (p1x - l1 / 2 - 48, cy + w1 / 2), (p1x - l1 / 2 - 110, cy + w1 / 2), fill=INK_MUTED, width=2)
    arrow_v(draw, p1x - l1 / 2 - 90, cy - w1 / 2, cy + w1 / 2, fill=INK, width=2)
    text_at(draw, (p1x - l1 / 2 - 122, cy), "1.50\nmm", f_mono(18, bold=True), fill=INK, anchor="rm")

    # Right height dimension (0.20 mm)
    line(draw, (p2x + l2 / 2 + 24, cy - w2 / 2), (p2x + l2 / 2 + 95, cy - w2 / 2), fill=INK_MUTED, width=2)
    line(draw, (p2x + l2 / 2 + 24, cy + w2 / 2), (p2x + l2 / 2 + 95, cy + w2 / 2), fill=INK_MUTED, width=2)
    arrow_v(draw, p2x + l2 / 2 + 72, cy - w2 / 2, cy + w2 / 2, fill=INK, width=2)
    text_at(draw, (p2x + l2 / 2 + 106, cy), "0.20 mm", f_mono(18, bold=True), fill=INK, anchor="lm")

    # Bridge fill callout banner
    rrect(draw, (535, 692, 1105, 774), 8, fill=BLUE_SOFT, outline=BLUE, width=2)
    text_at(draw, (558, 712), "SYNCED BRIDGE COPPER FILL (~24.9° taper)", f_mono(16, bold=True), fill=BLUE)
    text_at(draw, (558, 742), "isBridgingCopper: true  ·  networkList: [Net1, Net2]", f_mono(15), fill=INK)
    line(draw, (640, 692), (640, cy + 72), fill=BLUE, width=2)
    draw.ellipse([634 * S, (cy + 66) * S, 646 * S, (cy + 78) * S], fill=BLUE)

    # Bottom mini-legend pills
    pills = [
        ("SOLDER MASK", "CLOSED (-3937 mil)"),
        ("PASTE MASK", "ZERO OPENINGS"),
        ("SILKSCREEN", "ZERO"),
        ("BOM / CPL", "EXCLUDED (NT*)"),
    ]
    px = 96
    for k, v in pills:
        rrect(draw, (px, 900, px + 260, 950), 6, fill=INK)
        text_at(draw, (px + 130, 916), k, f_mono(11, bold=True), fill=YELLOW, anchor="mm")
        text_at(draw, (px + 130, 935), v, f_mono(14, bold=True), fill="#FFFFFF", anchor="mm")
        px += 276

    # RIGHT COLUMN: Real EasyEDA Pro Renders + Schematic Symbol Preview
    rrect(draw, (1248, 252, 1856, 672), 14, fill=BG_PAPER, outline=BORDER_STRONG, width=2)
    draw.rectangle([1248 * S, 252 * S, 1856 * S, 308 * S], fill=BG_SURFACE)
    line(draw, (1248, 308), (1856, 308), fill=BORDER, width=2)
    text_at(draw, (1276, 280), "ACTUAL EASYEDA PRO FOOTPRINTS", f_mono(16, bold=True), fill=INK_SUB, anchor="lm")

    renders = [
        ("easyeda_fp_adx_red_150_020.png", "ADX_RED_150_020", "1.50 → 0.20 mm"),
        ("easyeda_fp_adx_red_040_020.png", "ADX_RED_040_020", "0.40 → 0.20 mm"),
        ("easyeda_fp_adx_star_tie_2p.png", "ADX_STAR_TIE_2P", "Star 0.50 mm"),
    ]
    ry = 330
    for fn, label, dim in renders:
        p = HERE / fn
        rrect(draw, (1276, ry, 1828, ry + 102), 8, fill=BG_SURFACE, outline=BORDER, width=2)
        if p.exists():
            fp_im = Image.open(p).convert("RGB").resize((86 * S, 86 * S), Image.Resampling.NEAREST)
            img.paste(fp_im, (1286 * S, (ry + 8) * S))
            draw.rectangle([1286 * S, (ry + 8) * S, (1286 + 86) * S, (ry + 94) * S], outline=INK, width=2 * S)
        text_at(draw, (1396, ry + 34), label, f_mono(20, bold=True), fill=INK, anchor="lm")
        text_at(draw, (1396, ry + 66), dim, f_mono(16), fill=INK_MUTED, anchor="lm")
        ry += 110

    # Schematic Symbols panel
    rrect(draw, (1248, 700, 1856, 972), 14, fill=BG_PAPER, outline=BORDER_STRONG, width=2)
    draw.rectangle([1248 * S, 700 * S, 1856 * S, 756 * S], fill=BG_SURFACE)
    line(draw, (1248, 756), (1856, 756), fill=BORDER, width=2)
    text_at(draw, (1276, 728), "SCHEMATIC SYMBOLS  (7-DEVICE LIBRARY)", f_mono(16, bold=True), fill=INK_SUB, anchor="lm")

    # Symbol 1: Purple trapezoid
    line(draw, (1302, 845), (1358, 845), fill=PURPLE, width=4)
    line(draw, (1470, 845), (1526, 845), fill=PURPLE, width=4)
    poly(draw, [(1358, 808), (1470, 830), (1470, 860), (1358, 882)], fill=PURPLE_SOFT, outline=PURPLE, width=4)
    text_at(draw, (1414, 790), "NT?", f_mono(16, bold=True), fill=PURPLE, anchor="mm")
    text_at(draw, (1414, 912), "ADX_SYM_REDUCER_2P", f_mono(13, bold=True), fill=INK, anchor="mm")
    text_at(draw, (1414, 936), "6 widths (1.50/0.40 → 0.20..0.70)", f_sans(13), fill=INK_MUTED, anchor="mm")

    # Symbol 2: Teal bow-tie
    line(draw, (1586, 845), (1640, 845), fill=TEAL, width=4)
    line(draw, (1750, 845), (1804, 845), fill=TEAL, width=4)
    poly(draw, [(1640, 814), (1695, 835), (1750, 814), (1750, 876), (1695, 855), (1640, 876)],
         fill=TEAL_SOFT, outline=TEAL, width=4)
    text_at(draw, (1695, 790), "NT?", f_mono(16, bold=True), fill=TEAL, anchor="mm")
    text_at(draw, (1695, 912), "ADX_SYM_STARTIE_2P", f_mono(13, bold=True), fill=INK, anchor="mm")
    text_at(draw, (1695, 936), "AGND ↔ DGND star tie", f_sans(13), fill=INK_MUTED, anchor="mm")

    return save_png(img, "card_02_anatomy.png")


# ---------------------------------------------------------------------------
# CARD 03: EasyEDA Pro Workflow & Bridge Corridor Guard
# ---------------------------------------------------------------------------
def build_card_03():
    img, draw = base_canvas(
        "REDUCER PAD · 03 / 03",
        "EasyEDA Pro Workflow  &  Corridor Guard",
        "Why bridging copper runs post-route — and how we block foreign tracks and VIAs.",
    )

    steps = [
        (
            "STEP 01", "PLACE & ROUTE", INK, BG_SURFACE,
            "Import .elibz once",
            [
                "Two bare SMD pads (no internal FILL —",
                "EasyEDA strips multi-net fills inside .efoo).",
                "Gap stays open during G4 / G5 routing.",
                "Optional: PROHIBIT [TRACK, COPPER]",
                "on that single layer blocks GUI routing.",
            ],
            "adx_reducer_pad.elibz",
        ),
        (
            "STEP 02", "BRIDGE SYNC", BLUE, BLUE_SOFT,
            "Transport-agnostic core JS",
            [
                "Run sync_reducer_pads.core.js via any",
                "easyeda-pro MCP invoke (--emit-script).",
                "Generates tapered isBridgingCopper FILL",
                "matching live coords, rotation & layer.",
                "Scans corridor for foreign TRACK / VIA.",
            ],
            "sync_reducer_pads.core.js",
        ),
        (
            "STEP 03", "FAIL-SAFE AUDIT", GREEN, GREEN_SOFT,
            "Release gate (stdlib Python)",
            [
                "CHK-01..03: Ready, persisted, DRC = 0.",
                "CHK-04..05: BOM clean + CPL filtered.",
                "CHK-06..07: Gerber mask/paste = 0 open,",
                "   continuous copper bridge verified.",
                "CHK-08: Bridge corridor clear of VIA/TRK.",
            ],
            "verify_reducer_pads.py",
        ),
    ]

    xs = [64, 686, 1308]
    cw = 548
    for i, (num, title, accent, soft, sub, lines, foot) in enumerate(steps):
        x = xs[i]
        rrect(draw, (x, 260, x + cw, 742), 14, fill=BG_PAPER, outline=accent, width=3)
        draw.rectangle([x * S, 260 * S, (x + cw) * S, 336 * S], fill=soft)
        line(draw, (x, 336), (x + cw, 336), fill=accent, width=3)
        rrect(draw, (x + 26, 280, x + 138, 316), 5, fill=accent)
        text_at(draw, (x + 82, 298), num, f_mono(15, bold=True), fill="#FFFFFF", anchor="mm")
        text_at(draw, (x + 158, 298), title, f_sans(24, bold=True), fill=INK, anchor="lm")

        text_at(draw, (x + 30, 366), sub, f_sans(23, bold=True), fill=accent)
        ly = 420
        for ln in lines:
            text_at(draw, (x + 30, ly), ln, f_sans(20), fill=INK_SUB)
            ly += 42

        rrect(draw, (x + 26, 666, x + cw - 26, 716), 6, fill=INK)
        text_at(draw, (x + cw / 2, 691), foot, f_mono(17, bold=True), fill=YELLOW, anchor="mm")

        if i < 2:
            ax = x + cw + 37
            rrect(draw, (ax - 18, 476, ax + 18, 524), 18, fill=INK, outline=YELLOW, width=2)
            text_at(draw, (ax, 500), "→", f_sans(24, bold=True), fill=YELLOW, anchor="mm")

    # Bottom Field-Note Strip: Empirical V4.1.105 finding
    rrect(draw, (64, 782, 1856, 976), 14, fill=INK, outline=YELLOW, width=3)
    draw.rectangle([64 * S, 782 * S, 80 * S, 976 * S], fill=YELLOW)
    text_at(draw, (110, 808), "FIELD NOTE  ·  EMPIRICALLY VERIFIED ON JLCEDA PRO V4.1.105", f_mono(17, bold=True), fill=YELLOW)
    text_at(draw, (110, 844), "Why corridorBlockers (CHK-08) matters — even with a PROHIBIT region:", f_lora(28), fill="#FFFFFF")

    cols = [
        ("GUI Drag / Place", "PROHIBIT [TRACK, COPPER]", "Blocks tracks & interactive VIAs\n(never check FILL — blocks bridge!)", GREEN),
        ("Copy-Paste / API VIA", "Slips past PROHIBIT & DRC", "Pre-existing or same-net VIAs\npass Live DRC with 0 errors.", RED),
        ("CHK-08 Geometric Guard", "Always catches it", "Flags any foreign TRACK or any VIA\ninside the pad-to-pad corridor.", YELLOW),
    ]
    bx = 110
    for head, tag, body, col in cols:
        rrect(draw, (bx, 892, bx + 550, 956), 8, fill="#1E232E", outline=col, width=2)
        text_at(draw, (bx + 18, 906), head, f_sans(18, bold=True), fill="#FFFFFF")
        text_at(draw, (bx + 532, 906), tag, f_mono(14, bold=True), fill=col, anchor="ra")
        text_at(draw, (bx + 18, 932), body.replace("\n", "  "), f_sans(14), fill="#CBD5E1")
        bx += 574

    return save_png(img, "card_03_workflow_and_guard.png")


if __name__ == "__main__":
    for fn in (build_card_01, build_card_02, build_card_03):
        p = fn()
        print("Wrote", p, p.stat().st_size, "bytes")
