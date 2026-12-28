#!/usr/bin/env python3
"""Render 555_LED v4: Official 6-Step Educational Loop Template
(THINK -> POST -> ACK -> WORK -> RESULT -> ARTIFACT) with strict one-focal-point fullscreen cuts.
Visual distinction:
  - THINK    : Frameless white monologue (no box, no quotes)
  - POST     : Yellow #F2E700 chat-composer frame + "POST TO GEMINI"
  - ACK/RES  : CUD sky-blue #4DC4FF left bar + "GEMINI" (red #FF4B00 on error)
  - WORK     : Fullscreen OBS fast-forward (bottom caption shifted clear of LIVE clock!)
  - ARTIFACT : Fullscreen hero visual (built-in preview header cropped cleanly, badge above frame!)
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v4"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

W, H = 1920, 1080
FPS = 30

BG = (17, 19, 24)        # #111318
PANEL = (23, 27, 35)     # #171B23
PANEL_ALT = (30, 35, 46) # #1E232E
GRID = (26, 31, 41)
BORDER = (48, 56, 72)
YELLOW = (242, 231, 0)   # #F2E700 DEV
CYAN = (77, 196, 255)    # #4DC4FF Gemini
GREEN = (0, 176, 107)    # #00B06B PASS
ORANGE = (246, 170, 0)   # #F6AA00
RED = (255, 75, 0)       # #FF4B00 ERROR
WHITE = (255, 255, 255)
MUTED = (170, 179, 195)
DIM = (108, 118, 136)

STEPS = ["THINK", "POST", "ACK", "WORK", "RESULT", "ARTIFACT"]

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 19, pad_x: int = 14, pad_y: int = 7) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * pad_x, th + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def draw_bg(progress: float, chapter: str, step: str, time_label: str, accent: tuple) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    # Ultra-thin 4px top progress bar
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))

    # Top-left whisper-quiet chapter + timestamp
    d.rectangle([48, 30, 56, 52], fill=accent + (255,))
    d.text((68, 29), f"{chapter}   ·   {time_label}", font=fnt(F_MONO_R, 19), fill=DIM + (255,))

    # Minimal 6-step pill strip centered in header (whisper-quiet orientation!)
    if step in STEPS:
        sf = fnt(F_MONO, 14)
        gaps = 12
        widths = [int(d.textlength(s, font=sf)) + 20 for s in STEPS]
        total_w = sum(widths) + gaps * (len(STEPS) - 1)
        sx = (W - total_w) // 2
        cur_idx = STEPS.index(step)
        for i, (s, sw) in enumerate(zip(STEPS, widths)):
            is_cur = (i == cur_idx)
            is_done = (i < cur_idx)
            if is_cur:
                col = accent
                d.rectangle([sx, 25, sx + sw, 53], fill=col + (255,))
                tc = WHITE if col == RED else BG
            elif is_done:
                d.rectangle([sx, 25, sx + sw, 53], outline=(62, 72, 90, 255), width=1)
                tc = MUTED
            else:
                d.rectangle([sx, 25, sx + sw, 53], outline=(38, 44, 56, 255), width=1)
                tc = (76, 84, 98)
            bb = d.textbbox((0, 0), s, font=sf)
            d.text((sx + (sw - (bb[2] - bb[0])) // 2, 31), s, font=sf, fill=tc + (255,))
            sx += sw + gaps

    # Subtle ARLE.cc watermark top-right
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 96
    lh = int(logo.height * lw / logo.width)
    r, g, b, a = logo.split()
    a = a.point(lambda p: int(p * 0.55))
    logo = Image.merge("RGBA", (r, g, b, a)).resize((lw, lh), Image.Resampling.LANCZOS)
    img.alpha_composite(logo, (W - 48 - lw, 26))
    return img, d


def fit_paste_cropped(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], crop_top_px: int = 0, pad: int = 10, bg: tuple = (26, 28, 33), border: tuple = BORDER) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src).convert("RGBA")
    if crop_top_px > 0 and crop_top_px < im.height // 2:
        im = im.crop((0, crop_top_px, im.width, im.height))
    scale = min((bw - 2 * pad) / im.width, (bh - 2 * pad) / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))
    d.rectangle([x0, y0, x1, y1], outline=border + (255,), width=2)


def draw_bottom_caption(d: ImageDraw.ImageDraw, text: str, accent: tuple = GREEN) -> None:
    tf = fnt(F_REG, 26)
    bb = d.textbbox((0, 0), text, font=tf)
    tw = bb[2] - bb[0]
    bw = tw + 64
    x0 = (W - bw) // 2
    y0, y1 = H - 94, H - 32
    d.rectangle([x0, y0, x0 + bw, y1], fill=(17, 19, 24, 232), outline=BORDER + (255,), width=1)
    d.rectangle([x0, y0, x0 + 6, y1], fill=accent + (255,))
    d.text((x0 + 30, y0 + 16), text, font=tf, fill=WHITE + (255,))


def card_think(progress: float, chapter: str, time_label: str, text: str) -> Image.Image:
    """FRAMELESS white monologue — clearly distinct from boxed POST prompt!"""
    img, d = draw_bg(progress, chapter, "THINK", time_label, MUTED)
    lbl = "DEV  ·  THINKING"
    lf = fnt(F_MONO, 22)
    lbb = d.textbbox((0, 0), lbl, font=lf)
    d.text(((W - (lbb[2] - lbb[0])) // 2, 336), lbl, font=lf, fill=DIM + (255,))
    # Subtle thin horizontal rule (NOT a box!)
    d.rectangle([W // 2 - 42, 380, W // 2 + 42, 382], fill=DIM + (255,))

    wrapped = textwrap.wrap(text, width=44)
    qf = fnt(F_REG, 48)
    lh = 70
    ty = 460 - (len(wrapped) - 1) * (lh // 2)
    for ln in wrapped:
        bb = d.textbbox((0, 0), ln, font=qf)
        d.text(((W - (bb[2] - bb[0])) // 2, ty), ln, font=qf, fill=WHITE + (255,))
        ty += lh
    return img


def card_post(progress: float, chapter: str, time_label: str, text: str) -> Image.Image:
    """Chat-composer style YELLOW boxed prompt — unmistakably a sent prompt!"""
    img, d = draw_bg(progress, chapter, "POST", time_label, YELLOW)
    wrapped = textwrap.wrap(text, width=40)
    qf = fnt(F_MONO, 42)
    lh = 64
    text_h = len(wrapped) * lh
    box_w = 1480
    box_h = text_h + 188
    x0, y0 = (W - box_w) // 2, (H - box_h) // 2 + 12
    x1, y1 = x0 + box_w, y0 + box_h

    # Solid industrial prompt box with bold yellow top & border
    d.rectangle([x0, y0, x1, y1], fill=PANEL + (255,), outline=YELLOW + (255,), width=3)
    d.rectangle([x0, y0, x1, y0 + 62], fill=PANEL_ALT + (255,))
    d.rectangle([x0, y0, x1, y0 + 4], fill=YELLOW + (255,))
    d.text((x0 + 34, y0 + 20), "▸  POST TO GEMINI   (summarized prompt)", font=fnt(F_MONO, 21), fill=YELLOW + (255,))
    draw_badge(d, x1 - 142, y0 + 13, "SENT", YELLOW, BG, size=17, pad_x=16, pad_y=5)

    ty = y0 + 104
    for ln in wrapped:
        d.text((x0 + 54, ty), ln, font=qf, fill=WHITE + (255,))
        ty += lh

    hint = "Full verbatim prompt in shoot_log.md (GitHub repo)"
    hf = fnt(F_MONO_R, 18)
    hb = d.textbbox((0, 0), hint, font=hf)
    d.text(((W - (hb[2] - hb[0])) // 2, y1 + 26), hint, font=hf, fill=DIM + (255,))
    return img


def card_gemini(progress: float, chapter: str, step: str, time_label: str, text: str, is_error: bool = False) -> Image.Image:
    """CUD sky-blue left-bar response from Gemini (or RED on error)."""
    col = RED if is_error else CYAN
    img, d = draw_bg(progress, chapter, step, time_label, col)

    if is_error:
        box_w, box_h = 1480, 440
        x0, y0 = (W - box_w) // 2, 310
        d.rectangle([x0, y0, x0 + box_w, y0 + box_h], fill=(40, 20, 17, 255), outline=RED + (255,), width=4)
        draw_badge(d, x0 + 56, y0 + 48, "ECONNREFUSED  :3030", RED, WHITE, size=22, pad_x=18, pad_y=8)
        d.text((x0 + 56, y0 + 144), "EasyEDA Pro bridge not running.", font=fnt(F_BOLD, 54), fill=WHITE + (255,))
        d.text((x0 + 56, y0 + 236), "http://127.0.0.1:3030/mcp", font=fnt(F_MONO, 36), fill=ORANGE + (255,))
        d.text((x0 + 56, y0 + 324), "GEMINI:  \"Hold on — I can't reach the EasyEDA Pro bridge.\"", font=fnt(F_REG, 28), fill=MUTED + (255,))
        return img

    wrapped = textwrap.wrap(text, width=42)
    qf = fnt(F_BOLD, 48)
    lh = 68
    block_h = len(wrapped) * lh + 88
    x0 = 260
    y0 = (H - block_h) // 2
    d.rectangle([x0, y0, x0 + 10, y0 + block_h], fill=col + (255,))
    lbl = "◂  GEMINI  ·  " + ("ACKNOWLEDGED" if step == "ACK" else "RESULT")
    d.text((x0 + 46, y0 + 4), lbl, font=fnt(F_MONO, 24), fill=col + (255,))
    ty = y0 + 62
    for ln in wrapped:
        d.text((x0 + 46, ty), ln, font=qf, fill=WHITE + (255,))
        ty += lh
    return img


def card_work_overlay(progress: float, chapter: str, time_label: str, title: str, sub: str) -> Image.Image:
    """Fullscreen live OBS fast-forward overlay — bottom caption shifted RIGHT clear of 08:XX LIVE clock!"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 82], fill=(17, 19, 24, 195))
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * progress)), 4], fill=YELLOW + (255,))
    draw_badge(d, 40, 20, "WORK  ·  FAST-FORWARD OBS", YELLOW, BG, size=18, pad_x=14, pad_y=6)
    d.text((385, 26), f"{chapter}   ·   {time_label}", font=fnt(F_MONO, 21), fill=WHITE + (255,))

    # Right-aligned bottom caption box (starts at x=520 so bottom-left LIVE clock x=0..460 is 100% untouched!)
    x0, y0, x1, y1 = 520, H - 126, W - 40, H - 30
    d.rectangle([x0, y0, x1, y1], fill=(17, 19, 24, 236), outline=YELLOW + (255,), width=2)
    d.rectangle([x0, y0, x0 + 8, y1], fill=YELLOW + (255,))
    d.text((x0 + 30, y0 + 16), title, font=fnt(F_BOLD, 30), fill=WHITE + (255,))
    d.text((x0 + 30, y0 + 58), sub, font=fnt(F_MONO_R, 19), fill=MUTED + (255,))
    return img


def card_artifact(progress: float, chapter: str, time_label: str, stage: str, caption: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, "ARTIFACT", time_label, GREEN)

    if stage == "plan_spec":
        draw_badge(d, 180, 118, "PROPOSED PLAN  ·  MATH OK", GREEN, BG, size=21, pad_x=18, pad_y=8)
        rows = [
            ("IC", "NE555P", "DIP-8 Timer · astable mode"),
            ("POWER", "5V DC Header", "J1 2-pin · tolerates up to 9 V"),
            ("BLINK", "~0.99 Hz", "53% duty  ·  0.54 s ON / 0.47 s OFF"),
            ("PARTS", "9 THT Parts", "Official LCSC catalog components"),
            ("BOARD", "40 × 25 mm", "2-layer · bottom GND pour · 4× M2.5"),
        ]
        y = 200
        for tag, big, desc in rows:
            d.rectangle([180, y, W - 180, y + 124], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([180, y, 190, y + 124], fill=CYAN + (255,))
            d.text((230, y + 44), tag, font=fnt(F_MONO, 22), fill=CYAN + (255,))
            d.text((430, y + 26), big, font=fnt(F_BOLD, 48), fill=WHITE + (255,))
            d.text((920, y + 46), desc, font=fnt(F_REG, 26), fill=MUTED + (255,))
            y += 144

    elif stage == "schematic":
        draw_badge(d, 110, 84, "STRICT ERC: 0 / 0 PASS", GREEN, BG, size=19, pad_x=16, pad_y=6)
        d.text((430, 91), "NE555_LED_Blinker  ·  Schematic1 / P1  ·  9 official LCSC parts", font=fnt(F_MONO_R, 20), fill=MUTED + (255,))
        fit_paste_cropped(img, PREVIEW_DIR / "schematic.png", (110, 134, W - 110, H - 118), crop_top_px=0, pad=10, bg=(255, 255, 255))

    elif stage == "pcb_2d_dual":
        draw_badge(d, 80, 84, "STRICT DRC: 0 / 0 PASS  ·  0 VIAS", GREEN, BG, size=19, pad_x=16, pad_y=6)
        d.text((540, 91), "TOP (GTL + Silkscreen)", font=fnt(F_MONO, 19), fill=MUTED + (255,))
        d.text((1300, 91), "BOTTOM (GND Pour + Mirror-Fixed v1.0)", font=fnt(F_MONO, 19), fill=MUTED + (255,))
        fit_paste_cropped(img, PREVIEW_DIR / "pcb_top.png", (80, 134, 944, H - 120), crop_top_px=72, pad=12, bg=(26, 28, 33))
        fit_paste_cropped(img, PREVIEW_DIR / "pcb_bottom.png", (976, 134, W - 80, H - 120), crop_top_px=72, pad=12, bg=(26, 28, 33))

    elif stage == "pcb_3d_dual":
        draw_badge(d, 80, 84, "IMAGE-ONLY REVIEW OK", GREEN, BG, size=19, pad_x=16, pad_y=6)
        d.text((450, 91), "3D TOP ISOMETRIC (OBJ/MTL)", font=fnt(F_MONO, 19), fill=MUTED + (255,))
        d.text((1300, 91), "3D BOTTOM ISOMETRIC (LEADS & SILK)", font=fnt(F_MONO, 19), fill=MUTED + (255,))
        fit_paste_cropped(img, PREVIEW_DIR / "pcb_3d_top.png", (80, 134, 944, H - 120), crop_top_px=72, pad=10, bg=(26, 28, 33))
        fit_paste_cropped(img, PREVIEW_DIR / "pcb_3d_bottom.png", (976, 134, W - 80, H - 120), crop_top_px=72, pad=10, bg=(26, 28, 33))

    elif stage == "files":
        draw_badge(d, 180, 108, "VERIFIED MANUFACTURING PACKAGE", GREEN, BG, size=21, pad_x=18, pad_y=8)
        files = [
            ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 layers + drills"),
            ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 LCSC parts (UTF-8)"),
            ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coords"),
            ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB ISO-10303-21"),
            ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + render review PDF"),
        ]
        y = 196
        for tag, name, meta in files:
            d.rectangle([180, y, W - 180, y + 118], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([180, y, 190, y + 118], fill=YELLOW + (255,))
            d.text((226, y + 42), tag, font=fnt(F_MONO, 24), fill=YELLOW + (255,))
            d.text((415, y + 40), name, font=fnt(F_MONO, 27), fill=WHITE + (255,))
            d.text((1190, y + 42), meta, font=fnt(F_REG, 24), fill=MUTED + (255,))
            y += 138

    elif stage == "jlc":
        bx0, by0, bx1, by1 = 180, 168, W - 180, 818
        d.rectangle([bx0, by0, bx1, by1], fill=(22, 26, 36, 255), outline=YELLOW + (255,), width=4)
        draw_badge(d, bx0 + 80, by0 + 78, "SAMPLE SPONSOR SLOT", YELLOW, BG, size=24, pad_x=22, pad_y=10)
        draw_badge(d, bx0 + 448, by0 + 78, "#PR", PANEL, WHITE, size=24, pad_x=22, pad_y=10)
        d.text((bx0 + 80, by0 + 210), "JLCPCB", font=fnt(F_BOLD, 100), fill=WHITE + (255,))
        d.text((bx0 + 80, by0 + 346), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 48), fill=YELLOW + (255,))
        d.text((bx0 + 80, by0 + 436), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 31), fill=MUTED + (255,))
        d.text((bx0 + 80, by0 + 510), "Placeholder card previewing PR placement for the 2027 tutorial series.", font=fnt(F_MONO_R, 21), fill=DIM + (255,))

    draw_bottom_caption(d, caption, YELLOW if stage == "jlc" else GREEN)
    return img


def card_summary(progress: float, chapter: str, time_label: str, caption: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, "ARTIFACT", time_label, GREEN)
    stats = [("TOTAL TIME", "26 min", WHITE), ("EASYEDA UI OPENED", "0 times", YELLOW), ("ERC / DRC", "0 / 0 PASS", GREEN)]
    sx = 120
    for lbl, val, vc in stats:
        d.rectangle([sx, 114, sx + 528, 286], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx, 114, sx + 528, 120], fill=vc + (255,))
        d.text((sx + 34, 146), lbl, font=fnt(F_MONO, 21), fill=DIM + (255,))
        d.text((sx + 34, 190), val, font=fnt(F_BOLD, 60), fill=vc + (255,))
        sx += 576
    fit_paste_cropped(img, PREVIEW_DIR / "pcb_top.png", (120, 326, 936, 868), crop_top_px=72, pad=12, bg=(26, 28, 33))
    fit_paste_cropped(img, PREVIEW_DIR / "pcb_3d_top.png", (984, 326, W - 120, 868), crop_top_px=72, pad=12, bg=(26, 28, 33))
    d.text((126, 886), "THINK → POST → ACK → WORK → RESULT → ARTIFACT   ·   FULL LOGS: github.com/Masafuro/AI-PCB-Design-Tutorial-2027", font=fnt(F_MONO_R, 19), fill=DIM + (255,))
    draw_bottom_caption(d, caption, YELLOW)
    return img


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def encode_splash(img_path: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
        "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ])


def encode_still(png_path: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.12):.2f}:d=0.12,format=yuv420p"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(png_path),
        "-i", str(audio_wav),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ])


def encode_fullscreen_work(pip_s: float, pip_e: float, overlay_png: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    src_len = max(0.5, pip_e - pip_s)
    pts_factor = dur / src_len
    fc = (
        f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,"
        f"fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.14):.2f}:d=0.14,format=yuv420p[vout]"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{pip_s:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png),
        "-i", str(audio_wav),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ])


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads((BUILD_DIR / "timeline_v4.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    beats = data["beats"]
    seg_files: list[Path] = []

    for b in beats:
        bid = b["id"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        ch, step, tl = b["chapter"], b.get("step", ""), b["time_label"]
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<14} ({dur:5.2f}s) [{b['type']}/{step}]")

        if b["type"] == "splash":
            encode_splash(VIDEO_DIR / b["image"], dur, out_mp4)
            seg_files.append(out_mp4)
            continue

        wav = VIDEO_DIR / b["wav"]
        if b["type"] == "work":
            ov = CARDS_DIR / f"{bid}.png"
            card_work_overlay(prog, ch, tl, b["work_title"], b["work_sub"]).save(ov)
            encode_fullscreen_work(b["pip"][0], b["pip"][1], ov, wav, dur, out_mp4)
            seg_files.append(out_mp4)
            continue

        p = CARDS_DIR / f"{bid}.png"
        if b["type"] == "artifact":
            card_artifact(prog, ch, tl, b["stage"], b["caption"]).save(p)
        else:
            role = b.get("role", "think")
            if role == "think":
                card_think(prog, ch, tl, b["caption"]).save(p)
            elif role == "post":
                card_post(prog, ch, tl, b["caption"]).save(p)
            elif role == "summary":
                card_summary(prog, ch, tl, b["caption"]).save(p)
            elif role == "error":
                card_gemini(prog, ch, step, tl, b["caption"], is_error=True).save(p)
            else:
                card_gemini(prog, ch, step, tl, b["caption"], is_error=False).save(p)

        encode_still(p, wav, dur, out_mp4)
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v4_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v4_en.mp4"
    srt_path = BUILD_DIR / "subtitles_v4_en.srt"

    print("Concatenating v4 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    print("Muxing soft SRT subtitles...")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_cat), "-i", str(srt_path),
        "-c", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English",
        str(out_mp4),
    ])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v4 Output: {out_mp4}")


if __name__ == "__main__":
    main()
