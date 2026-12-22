#!/usr/bin/env python3
"""Render 555_LED v5: 4-Person Broadcast VOD Review (MINA × HANK over DEV × Gemini match).
Two clean camera modes (strictly one focus at a time!):
  - BOOTH MODE : MINA (left, #F2E700) & HANK (right, #4DC4FF) studio portraits, active speaker glows!
  - BOARD MODE : Fullscreen move cards / live OBS fast-forward / hero PCB renders + mini speaker avatar pill!
With chess evaluation symbols (!, ?, !!) between them when a move matters!
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v5"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
CHAR_DIR = VIDEO_DIR.parent.parent / "assets" / "characters"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

MINA_IMG = CHAR_DIR / "mina_default.jpg"
HANK_IMG = CHAR_DIR / "hank_default.jpg"

W, H = 1920, 1080
FPS = 30

BG = (17, 19, 24)        # #111318
PANEL = (23, 27, 35)
PANEL_ALT = (30, 35, 46)
GRID = (26, 31, 41)
BORDER = (48, 56, 72)
YELLOW = (242, 231, 0)   # #F2E700 MINA / DEV / !
CYAN = (77, 196, 255)    # #4DC4FF HANK / Gemini
GREEN = (0, 176, 107)    # #00B06B PASS / !!
ORANGE = (246, 170, 0)   # #F6AA00
RED = (255, 75, 0)       # #FF4B00 ERROR / ?
WHITE = (255, 255, 255)
MUTED = (170, 179, 195)
DIM = (108, 118, 136)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

EVAL_META = {
    "!": ("GOOD MOVE", YELLOW, BG),
    "!!": ("BRILLIANT CATCH", GREEN, BG),
    "?": ("MISTAKE", RED, WHITE),
}


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 19, pad_x: int = 15, pad_y: int = 7) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * pad_x, th + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def draw_base(progress: float, chapter: str, time_label: str, accent: tuple, eval_sym: str = "") -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))

    # Header eyebrow
    d.rectangle([48, 28, 56, 52], fill=accent + (255,))
    ax = draw_badge(d, 68, 22, chapter, PANEL_ALT, WHITE, size=16, pad_x=12, pad_y=5)
    d.text((ax + 18, 29), time_label, font=fnt(F_MONO_R, 18), fill=DIM + (255,))

    # Eval badge centered in header when active!
    if eval_sym in EVAL_META:
        lbl, ebg, efg = EVAL_META[eval_sym]
        et = f"{eval_sym}  {lbl}"
        ef = fnt(F_MONO, 17)
        eb = d.textbbox((0, 0), et, font=ef)
        ew = (eb[2] - eb[0]) + 32
        draw_badge(d, (W - ew) // 2, 22, et, ebg, efg, size=17, pad_x=16, pad_y=5)

    # ARLE.cc watermark top-right
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 96
    lh = int(logo.height * lw / logo.width)
    r, g, b, a = logo.split()
    a = a.point(lambda p: int(p * 0.55))
    img.alpha_composite(Image.merge("RGBA", (r, g, b, a)).resize((lw, lh), Image.Resampling.LANCZOS), (W - 48 - lw, 26))
    return img, d


def make_circle_avatar(src: Path, size: int, ring_col: tuple, ring_w: int = 4) -> Image.Image:
    im = Image.open(src).convert("RGB")
    im = ImageOps.fit(im, (size, size), Image.Resampling.LANCZOS, centering=(0.5, 0.35))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size + ring_w * 2, size + ring_w * 2), (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    od.ellipse([0, 0, size + ring_w * 2 - 1, size + ring_w * 2 - 1], fill=ring_col + (255,))
    out.paste(im, (ring_w, ring_w), mask)
    return out


def draw_booth_portrait(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], name: str, role: str, accent: tuple, active: bool) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    im = Image.open(src).convert("RGB")
    if not active:
        im = ImageEnhance.Brightness(im).enhance(0.45)
        im = ImageEnhance.Color(im).enhance(0.55)
    im = ImageOps.fit(im, (bw, bh), Image.Resampling.LANCZOS, centering=(0.5, 0.32))
    canvas.paste(im, (x0, y0))
    border_c = accent if active else (40, 46, 58)
    d.rectangle([x0, y0, x1, y1], outline=border_c + (255,), width=4 if active else 2)
    # Nameplate along bottom inside portrait frame
    d.rectangle([x0, y1 - 74, x1, y1], fill=(17, 19, 24, 224))
    d.rectangle([x0, y1 - 74, x0 + 8, y1], fill=(accent if active else DIM) + (255,))
    d.text((x0 + 26, y1 - 62), name, font=fnt(F_MONO, 26), fill=(WHITE if active else DIM) + (255,))
    d.text((x0 + 26, y1 - 30), role, font=fnt(F_MONO_R, 17), fill=(accent if active else DIM) + (255,))
    if active:
        draw_badge(d, x1 - 122, y0 + 18, "ON AIR", accent, BG, size=15, pad_x=12, pad_y=4)


def draw_speaker_dock(canvas: Image.Image, speaker: str, line: str, max_w: int = 1600) -> None:
    """Clean bottom caption pill with tiny circular avatar for board/artifact shots."""
    d = ImageDraw.Draw(canvas)
    col = YELLOW if speaker in ("MINA", "DEV") else CYAN
    av_src = MINA_IMG if speaker == "MINA" else (HANK_IMG if speaker == "HANK" else None)
    lbl = "GEMINI" if speaker == "ECHO" else speaker

    wrapped = textwrap.wrap(line, width=78)
    tf = fnt(F_BOLD if len(wrapped) == 1 else F_REG, 27 if len(wrapped) == 1 else 25)
    lh = 34
    text_w = max(d.textbbox((0, 0), ln, font=tf)[2] for ln in wrapped)
    av_pad = 86 if av_src else 0
    lf = fnt(F_MONO, 20)
    lb = d.textbbox((0, 0), lbl, font=lf)
    lw = lb[2] - lb[0]
    total_w = min(max_w, av_pad + lw + 26 + text_w + 58)
    bh = max(84, len(wrapped) * lh + 32)
    x0 = (W - total_w) // 2
    y1 = H - 30
    y0 = y1 - bh

    d.rectangle([x0, y0, x0 + total_w, y1], fill=(17, 19, 24, 238), outline=BORDER + (255,), width=2)
    d.rectangle([x0, y0, x0 + 7, y1], fill=col + (255,))

    tx = x0 + 24
    if av_src is not None:
        av = make_circle_avatar(av_src, 56, col, 3)
        canvas.alpha_composite(av, (x0 + 22, y0 + (bh - av.height) // 2))
        tx = x0 + 22 + av.width + 18

    d.text((tx, y0 + (bh - 20) // 2 - 2), lbl, font=lf, fill=col + (255,))
    ty = y0 + (bh - len(wrapped) * lh) // 2
    for ln in wrapped:
        d.text((tx + lw + 22, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh


def card_booth(progress: float, chapter: str, time_label: str, speaker: str, line: str, eval_sym: str) -> Image.Image:
    col = YELLOW if speaker == "MINA" else CYAN
    img, d = draw_base(progress, chapter, time_label, col, eval_sym)

    # Side-by-side broadcast portraits!
    draw_booth_portrait(img, MINA_IMG, (170, 126, 750, 706), "MINA", "HOST  ·  PLAY-BY-PLAY", YELLOW, speaker == "MINA")
    draw_booth_portrait(img, HANK_IMG, (1170, 126, 1750, 706), "HANK", "ANALYST  ·  HARDWARE ENG", CYAN, speaker == "HANK")

    # Center studio emblem / chess eval symbol!
    cx, cy = W // 2, 416
    if eval_sym in EVAL_META:
        elbl, ebg, efg = EVAL_META[eval_sym]
        d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=ebg + (255,))
        ef = fnt(F_BOLD, 88)
        eb = d.textbbox((0, 0), eval_sym, font=ef)
        d.text((cx - (eb[2] - eb[0]) // 2, cy - (eb[3] - eb[1]) // 2 - 14), eval_sym, font=ef, fill=efg + (255,))
        lf = fnt(F_MONO, 18)
        lb = d.textbbox((0, 0), elbl, font=lf)
        d.text((cx - (lb[2] - lb[0]) // 2, cy + 108), elbl, font=lf, fill=ebg + (255,))
    else:
        d.line([(cx, 230), (cx, 602)], fill=(42, 48, 62, 255), width=2)
        d.rectangle([cx - 48, cy - 22, cx + 48, cy + 22], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
        vf = fnt(F_MONO, 16)
        vb = d.textbbox((0, 0), "BOOTH", font=vf)
        d.text((cx - (vb[2] - vb[0]) // 2, cy - 9), "BOOTH", font=vf, fill=MUTED + (255,))

    # Big readable spoken line centered underneath the booth!
    wrapped = textwrap.wrap(f"“{line}”", width=52)
    qf = fnt(F_BOLD, 44 if len(wrapped) <= 2 else 38)
    lh = 58 if len(wrapped) <= 2 else 50
    ty = 770 if len(wrapped) == 1 else (756 if len(wrapped) == 2 else 740)
    # Subtle accent bar under speaker side
    d.rectangle([170, 728, 750, 732], fill=(YELLOW if speaker == "MINA" else (30, 35, 46)) + (255,))
    d.rectangle([1170, 728, 1750, 732], fill=(CYAN if speaker == "HANK" else (30, 35, 46)) + (255,))
    for ln in wrapped:
        bb = d.textbbox((0, 0), ln, font=qf)
        d.text(((W - (bb[2] - bb[0])) // 2, ty), ln, font=qf, fill=WHITE + (255,))
        ty += lh
    return img


def card_move(progress: float, chapter: str, time_label: str, is_err: bool, text: str, eval_sym: str) -> Image.Image:
    col = RED if is_err else YELLOW
    img, d = draw_base(progress, chapter, time_label, col, eval_sym)
    wrapped = textwrap.wrap(text, width=38)
    qf = fnt(F_MONO, 44)
    lh = 66
    bh = len(wrapped) * lh + 190
    bw = 1480
    x0, y0 = (W - bw) // 2, (H - bh) // 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=((42, 20, 17) if is_err else PANEL) + (255,), outline=col + (255,), width=4)
    d.rectangle([x0, y0, x0 + bw, y0 + 66], fill=((62, 26, 20) if is_err else PANEL_ALT) + (255,))
    hdr = "◂  GEMINI  ·  BRIDGE ERROR" if is_err else "▸  DEV  ·  POST TO GEMINI"
    d.text((x0 + 36, y0 + 21), hdr, font=fnt(F_MONO, 22), fill=col + (255,))
    if eval_sym in EVAL_META:
        _, ebg, efg = EVAL_META[eval_sym]
        draw_badge(d, x0 + bw - 110, y0 + 14, eval_sym, ebg, efg, size=22, pad_x=18, pad_y=4)
    ty = y0 + 112
    for ln in wrapped:
        d.text((x0 + 54, ty), ln, font=qf, fill=WHITE + (255,))
        ty += lh
    hint = "Move from shoot_log.md  ·  Full verbatim exchange in repo"
    hf = fnt(F_MONO_R, 18)
    hb = d.textbbox((0, 0), hint, font=hf)
    d.text(((W - (hb[2] - hb[0])) // 2, y0 + bh + 26), hint, font=hf, fill=DIM + (255,))
    return img


def fit_crop(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], crop_top: int = 0, pad: int = 12, bg: tuple = (26, 28, 33)) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src).convert("RGBA")
    if crop_top > 0:
        im = im.crop((0, crop_top, im.width, im.height))
    scale = min((bw - 2 * pad) / im.width, (bh - 2 * pad) / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))
    d.rectangle([x0, y0, x1, y1], outline=BORDER + (255,), width=2)


def card_board_img(progress: float, chapter: str, time_label: str, stage: str, speaker: str, line: str, eval_sym: str) -> Image.Image:
    col = YELLOW if speaker == "MINA" else CYAN
    img, d = draw_base(progress, chapter, time_label, col, eval_sym)

    if stage == "hook_3d":
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (140, 88, W - 140, H - 140), crop_top=72, pad=18)
    elif stage == "plan_spec":
        rows = [
            ("IC", "NE555P", "DIP-8 Timer · astable mode"),
            ("POWER", "5V DC Header", "J1 2-pin · tolerates up to 9 V"),
            ("BLINK", "~0.99 Hz", "53% duty  ·  0.54 s ON / 0.47 s OFF"),
            ("BOARD", "40 × 25 mm", "2-layer · GND pour · 4× M2.5 holes"),
        ]
        y = 148
        for tag, big, desc in rows:
            d.rectangle([180, y, W - 180, y + 144], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([180, y, 190, y + 144], fill=CYAN + (255,))
            d.text((232, y + 52), tag, font=fnt(F_MONO, 24), fill=CYAN + (255,))
            d.text((430, y + 32), big, font=fnt(F_BOLD, 54), fill=WHITE + (255,))
            d.text((925, y + 56), desc, font=fnt(F_REG, 27), fill=MUTED + (255,))
            y += 172
    elif stage == "schematic":
        fit_crop(img, PREVIEW_DIR / "schematic.png", (120, 88, W - 120, H - 138), crop_top=0, pad=12, bg=(255, 255, 255))
        draw_badge(d, 144, 108, "STRICT ERC: 0 / 0 PASS", GREEN, BG, size=18, pad_x=14, pad_y=6)
    elif stage == "pcb_2d":
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (80, 114, 944, H - 142), crop_top=72, pad=12)
        fit_crop(img, PREVIEW_DIR / "pcb_bottom.png", (976, 114, W - 80, H - 142), crop_top=72, pad=12)
        d.text((88, 84), "TOP  ·  GTL + Silkscreen (0 vias)", font=fnt(F_MONO, 18), fill=MUTED + (255,))
        d.text((984, 84), "BOTTOM  ·  GND Pour + Mirror-Fixed v1.0 Logo", font=fnt(F_MONO, 18), fill=GREEN + (255,))
    elif stage == "pcb_3d":
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (80, 114, 944, H - 142), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_bottom.png", (976, 114, W - 80, H - 142), crop_top=72, pad=10)
        d.text((88, 84), "3D TOP ISOMETRIC  ·  C1 Polarity Fixed", font=fnt(F_MONO, 18), fill=GREEN + (255,))
        d.text((984, 84), "3D BOTTOM ISOMETRIC  ·  THT Leads & Silk", font=fnt(F_MONO, 18), fill=MUTED + (255,))
    elif stage == "files":
        files = [
            ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 files + drills"),
            ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 LCSC parts (UTF-8)"),
            ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coords"),
            ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB ISO-10303-21"),
            ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + render review"),
        ]
        y = 148
        for tag, name, meta in files:
            d.rectangle([180, y, W - 180, y + 124], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([180, y, 190, y + 124], fill=YELLOW + (255,))
            d.text((228, y + 44), tag, font=fnt(F_MONO, 24), fill=YELLOW + (255,))
            d.text((415, y + 42), name, font=fnt(F_MONO, 28), fill=WHITE + (255,))
            d.text((1200, y + 45), meta, font=fnt(F_REG, 24), fill=MUTED + (255,))
            y += 144
    elif stage == "jlc":
        bx0, by0, bx1, by1 = 180, 150, W - 180, 810
        d.rectangle([bx0, by0, bx1, by1], fill=(22, 26, 36, 255), outline=YELLOW + (255,), width=4)
        draw_badge(d, bx0 + 80, by0 + 82, "SAMPLE SPONSOR SLOT", YELLOW, BG, size=24, pad_x=22, pad_y=10)
        draw_badge(d, bx0 + 448, by0 + 82, "#PR", PANEL, WHITE, size=24, pad_x=22, pad_y=10)
        d.text((bx0 + 80, by0 + 218), "JLCPCB", font=fnt(F_BOLD, 102), fill=WHITE + (255,))
        d.text((bx0 + 80, by0 + 356), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 48), fill=YELLOW + (255,))
        d.text((bx0 + 80, by0 + 448), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 31), fill=MUTED + (255,))
        d.text((bx0 + 80, by0 + 522), "Placeholder banner previewing PR placement for the 2027 series.", font=fnt(F_MONO_R, 21), fill=DIM + (255,))
    elif stage == "summary":
        stats = [("MATCH TIME", "26 min", WHITE), ("UI OPENED", "0 times", YELLOW), ("ERC / DRC", "0 / 0 PASS", GREEN)]
        sx = 120
        for lbl, val, vc in stats:
            d.rectangle([sx, 106, sx + 528, 276], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([sx, 106, sx + 528, 112], fill=vc + (255,))
            d.text((sx + 34, 138), lbl, font=fnt(F_MONO, 21), fill=DIM + (255,))
            d.text((sx + 34, 182), val, font=fnt(F_BOLD, 60), fill=vc + (255,))
            sx += 576
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (120, 312, 936, 868), crop_top=72, pad=12)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (984, 312, W - 120, 868), crop_top=72, pad=12)

    draw_speaker_dock(img, speaker, line)
    return img


def card_work_overlay(progress: float, chapter: str, time_label: str, title: str, sub: str, speaker: str, line: str) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 80], fill=(17, 19, 24, 195))
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * progress)), 4], fill=YELLOW + (255,))
    draw_badge(d, 40, 20, "FAST-FORWARD OBS", YELLOW, BG, size=18, pad_x=14, pad_y=6)
    d.text((310, 26), f"{chapter}   ·   {time_label}", font=fnt(F_MONO, 21), fill=WHITE + (255,))
    # Right-aligned bottom caption pill clear of 08:XX LIVE clock!
    col = YELLOW if speaker == "MINA" else CYAN
    av_src = MINA_IMG if speaker == "MINA" else HANK_IMG
    x0, y0, x1, y1 = 500, H - 134, W - 36, H - 28
    d.rectangle([x0, y0, x1, y1], fill=(17, 19, 24, 238), outline=col + (255,), width=2)
    d.rectangle([x0, y0, x0 + 8, y1], fill=col + (255,))
    av = make_circle_avatar(av_src, 64, col, 3)
    img.alpha_composite(av, (x0 + 22, y0 + (y1 - y0 - av.height) // 2))
    d.text((x0 + 108, y0 + 16), f"{speaker}  ·  {title}", font=fnt(F_BOLD, 25), fill=WHITE + (255,))
    wrapped = textwrap.wrap(line, width=74)
    d.text((x0 + 108, y0 + 54), wrapped[0] if wrapped else sub, font=fnt(F_REG, 22), fill=MUTED + (255,))
    if len(wrapped) > 1:
        d.text((x0 + 108, y0 + 78), wrapped[1], font=fnt(F_REG, 20), fill=DIM + (255,))
    return img


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def encode_splash(img_path: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
         "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_still(png_path: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.12):.2f}:d=0.12,format=yuv420p"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(png_path),
         "-i", str(audio_wav), "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_work(pip_s: float, pip_e: float, ov_png: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    src_len = max(0.5, pip_e - pip_s)
    pts_factor = dur / src_len
    fc = (
        f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,"
        f"fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.14):.2f}:d=0.14,format=yuv420p[vout]"
    )
    run(["ffmpeg", "-y", "-v", "error",
         "-ss", f"{pip_s:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
         "-loop", "1", "-t", f"{dur:.3f}", "-i", str(ov_png), "-i", str(audio_wav),
         "-filter_complex", fc, "-map", "[vout]", "-map", "2:a", "-t", f"{dur:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out_mp4)])


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads((BUILD_DIR / "timeline_v5.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    seg_files: list[Path] = []

    for b in data["beats"]:
        bid, mode = b["id"], b["mode"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<10} ({dur:5.2f}s) [{mode}]")

        if mode == "splash":
            encode_splash(VIDEO_DIR / b["image"], dur, out_mp4)
            seg_files.append(out_mp4)
            continue

        wav = VIDEO_DIR / b["wav"]
        p = CARDS_DIR / f"{bid}.png"
        if mode == "work":
            card_work_overlay(prog, b["chapter"], b["time_label"], b["work_title"], b["work_sub"], b["speaker"], b["caption"]).save(p)
            encode_work(b["pip"][0], b["pip"][1], p, wav, dur, out_mp4)
        elif mode == "booth":
            card_booth(prog, b["chapter"], b["time_label"], b["speaker"], b["caption"], b.get("eval", "")).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif mode in ("move_dev", "move_err"):
            card_move(prog, b["chapter"], b["time_label"], mode == "move_err", b["caption"], b.get("eval", "")).save(p)
            encode_still(p, wav, dur, out_mp4)
        else:
            card_board_img(prog, b["chapter"], b["time_label"], b["stage"], b["speaker"], b["caption"], b.get("eval", "")).save(p)
            encode_still(p, wav, dur, out_mp4)
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v5_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v5_broadcast_en.mp4"
    srt_path = BUILD_DIR / "subtitles_v5_en.srt"

    print("Concatenating v5 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    print("Muxing soft SRT subtitles...")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text",
         "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English",
         str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v5 Broadcast Pilot: {out_mp4}")


if __name__ == "__main__":
    main()
