#!/usr/bin/env python3
"""Build 555_LED tutorial test video with ARLE.cc graphics, OmniVoice DEV audio, and SRT subtitles."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build"
ASSETS_DIR = BUILD_DIR / "assets"
CARDS_DIR = ASSETS_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

W, H = 1920, 1080
FPS = 30

# ARLE.cc official palette (ARLE-GUIDELINE-VISUAL-001)
BG = (17, 19, 24)        # #111318
PANEL = (20, 23, 30)     # #14171E
PANEL_ALT = (28, 32, 42) # #1C202A
GRID = (28, 33, 44)
BORDER = (46, 53, 68)
YELLOW = (242, 231, 0)   # #F2E700 JIS Z 9103
WHITE = (255, 255, 255)
MUTED = (165, 174, 190)
DIM = (115, 124, 140)
GREEN = (0, 176, 107)    # #00B06B JIS green (PASS)
ORANGE = (246, 170, 0)   # #F6AA00 JIS amber (TIP/WARN)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_grid_bg() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 48):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    d.rectangle([0, 0, W, 4], fill=YELLOW + (255,))
    return img, d


def fit_paste(canvas: Image.Image, src_path: Path, box: tuple[int, int, int, int], pad: int = 0, bg: tuple | None = None, border: tuple | None = BORDER) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    if bg is not None:
        d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src_path).convert("RGBA")
    iw, ih = im.size
    avail_w, avail_h = max(1, bw - 2 * pad), max(1, bh - 2 * pad)
    scale = min(avail_w / iw, avail_h / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    canvas.alpha_composite(im_r, (px, py))
    if border is not None:
        d.rectangle([x0, y0, x1, y1], outline=border + (255,), width=2)


def draw_mini_logo(canvas: Image.Image, x: int, y: int, width: int = 128) -> None:
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    h = int(logo.height * width / logo.width)
    canvas.alpha_composite(logo.resize((width, h), Image.Resampling.LANCZOS), (x, y))


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, font_size: int = 20) -> int:
    font = fnt(FONT_MONO, font_size)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 14, 7
    w, h = tw + 2 * pad_x, th + 2 * pad_y + 2
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def left_panel_base(step_badge: str, title: str, time_pill: str, accent: tuple = YELLOW) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Transparent 1920x1080 overlay covering ONLY the left empty IDE pane (x=0..1248), leaving chat panel visible."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Opaque sleek dark panel over the empty left 2/3 of Antigravity IDE (keeps right chat panel 100% live!)
    px1 = 1248
    d.rectangle([0, 0, px1, H], fill=BG + (255,))
    for x in range(0, px1, 48):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 48):
        d.line([(0, y), (px1, y)], fill=GRID + (255,), width=1)
    # Top yellow hairline across full left panel + subtle divider next to chat pane
    d.rectangle([0, 0, px1, 4], fill=YELLOW + (255,))
    d.line([(px1, 0), (px1, H)], fill=BORDER + (255,), width=2)
    # Header bar
    draw_mini_logo(img, 42, 30, 126)
    d.rectangle([188, 34, 190, 62], fill=BORDER + (255,))
    draw_badge(d, 208, 30, step_badge, accent, (17, 19, 24) if accent in (YELLOW, ORANGE, GREEN) else WHITE, 18)
    # Time pill on right of panel header
    tp_f = fnt(FONT_MONO_REG, 18)
    tb = d.textbbox((0, 0), time_pill, font=tp_f)
    tw = tb[2] - tb[0]
    d.rectangle([px1 - tw - 66, 30, px1 - 40, 66], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
    d.text((px1 - tw - 53, 38), time_pill, font=tp_f, fill=MUTED + (255,))
    # Section title with 5px vertical yellow bar
    d.rectangle([42, 96, 48, 146], fill=accent + (255,))
    d.text((64, 98), title, font=fnt(FONT_BOLD, 38), fill=WHITE + (255,))
    return img, d


def build_s1_card() -> Path:
    img, d = draw_grid_bg()
    draw_mini_logo(img, 64, 48, 170)
    draw_badge(d, 260, 50, "TEST RUN  ·  555 LED BLINKER", YELLOW, BG, 20)

    # Big hero headline on left
    d.rectangle([64, 168, 72, 318], fill=YELLOW + (255,))
    d.text((96, 164), "Can Gemini design", font=fnt(FONT_BOLD, 62), fill=WHITE + (255,))
    d.text((96, 238), "a PCB without UI?", font=fnt(FONT_BOLD, 62), fill=YELLOW + (255,))

    d.text((96, 356), "From English prompt to Gerber, BOM, CPL & 3D STEP", font=fnt(FONT_REG, 27), fill=MUTED + (255,))
    d.text((96, 396), "— without opening EasyEDA Pro once.", font=fnt(FONT_REG, 27), fill=MUTED + (255,))

    # Spec chips
    chips = [
        ("MCU / IC", "NE555P (DIP-8)"),
        ("POWER", "5V DC  ·  2-pin Header"),
        ("TARGET", "~1 Hz Blinker  ·  40×25 mm"),
        ("VOICE", "OmniVoice Clone (DEV)"),
    ]
    cy = 486
    for label, val in chips:
        d.rectangle([96, cy, 740, cy + 58], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
        d.rectangle([96, cy, 102, cy + 58], fill=YELLOW + (255,))
        d.text((120, cy + 19), label, font=fnt(FONT_MONO, 19), fill=DIM + (255,))
        d.text((285, cy + 16), val, font=fnt(FONT_BOLD, 23), fill=WHITE + (255,))
        cy += 72

    # Right hero 3D render
    fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (810, 155, 1856, 860), pad=18, bg=(26, 28, 33), border=BORDER)
    d.rectangle([810, 155, 1856, 159], fill=YELLOW + (255,))
    d.text((826, 874), "ACTUAL OUTPUT  —  3D TOP ISOMETRIC RENDER (OBJ/MTL)", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))

    out = CARDS_DIR / "S1.png"
    img.convert("RGB").save(out)
    return out


def build_s2_card() -> Path:
    img, d = left_panel_base("1 / 4  PLAN", "Proposal Before Building", "LOG  08:12 → 08:13")
    d.text((64, 158), "I asked Gemini to propose specs first — before touching EasyEDA.", font=fnt(FONT_REG, 23), fill=MUTED + (255,))

    rows = [
        ("IC", "U1  NE555P Timer IC", "DIP-8, astable mode"),
        ("POWER", "J1  1×2 2.54 mm Header", "5 V DC (tolerates up to 9 V)"),
        ("BLINK", "~0.99 Hz  (53% duty)", "0.54 s ON  /  0.47 s OFF"),
        ("LED", "D1  5 mm Red LED", "R3 = 330 Ω current limit"),
        ("TIMING", "R1 10k · R2 68k · C1 10µF", "C2 10nF CTRL · C3 100nF VCC"),
        ("BOARD", "40 × 25 mm · 2-Layer", "Bottom GND pour · 4× M2.5 holes"),
    ]
    y = 228
    for tag, main, sub in rows:
        d.rectangle([42, y, 1206, y + 86], fill=PANEL + (255,), outline=BORDER + (255,), width=1)
        d.rectangle([42, y, 48, y + 86], fill=YELLOW + (255,))
        d.text((68, y + 30), tag, font=fnt(FONT_MONO, 20), fill=YELLOW + (255,))
        d.text((220, y + 18), main, font=fnt(FONT_BOLD, 27), fill=WHITE + (255,))
        d.text((220, y + 52), sub, font=fnt(FONT_REG, 20), fill=MUTED + (255,))
        y += 100

    # Bottom status callout
    d.rectangle([42, 844, 1206, 916], fill=PANEL_ALT + (255,), outline=GREEN + (255,), width=2)
    draw_badge(d, 64, 862, "MATH CHECK OK", GREEN, BG, 18)
    d.text((255, 867), "f = 1.44 / ((10k + 2×68k) × 10µF) ≈ 0.99 Hz   →   Go to Schematic!", font=fnt(FONT_MONO_REG, 20), fill=WHITE + (255,))

    out = CARDS_DIR / "S2.png"
    img.save(out)
    return out


def build_s3_card() -> Path:
    img, d = left_panel_base("REAL-WORLD TIP", "EasyEDA Bridge Error", "LOG  08:15", accent=ORANGE)
    d.text((64, 158), "A classic demo hiccup — worth remembering for setup.", font=fnt(FONT_REG, 23), fill=MUTED + (255,))

    # Error box
    d.rectangle([42, 250, 1206, 460], fill=(38, 22, 18) + (255,), outline=(255, 75, 0) + (255,), width=2)
    draw_badge(d, 72, 278, "ECONNREFUSED", (255, 75, 0), WHITE, 20)
    d.text((72, 336), "Cannot reach EasyEDA Pro bridge at", font=fnt(FONT_MONO_REG, 24), fill=WHITE + (255,))
    d.text((72, 372), "http://127.0.0.1:3030/mcp", font=fnt(FONT_MONO, 26), fill=ORANGE + (255,))
    d.text((72, 412), "Start start_easyeda_bridge.bat on Windows and retry.", font=fnt(FONT_MONO_REG, 21), fill=MUTED + (255,))

    # Fix checklist
    steps = [
        ("1", "Launch start_easyeda_bridge.bat on Windows"),
        ("2", "Confirm EasyEDA Pro is open and connected"),
        ("3", "Tell Gemini to retry — it resumes immediately"),
    ]
    y = 530
    for num, txt in steps:
        d.rectangle([42, y, 1206, y + 76], fill=PANEL + (255,), outline=BORDER + (255,), width=1)
        d.rectangle([64, y + 18, 104, y + 58], fill=YELLOW + (255,))
        d.text((76, y + 24), num, font=fnt(FONT_MONO, 24), fill=BG + (255,))
        d.text((130, y + 23), txt, font=fnt(FONT_BOLD, 25), fill=WHITE + (255,))
        y += 96

    out = CARDS_DIR / "S3.png"
    img.save(out)
    return out


def build_s4_card() -> Path:
    img, d = left_panel_base("2 / 4  SCHEMATIC", "Schematic & Strict ERC", "LOG  08:16 → 08:22  (~6 min)")
    fit_paste(img, PREVIEW_DIR / "schematic.png", (42, 166, 1206, 804), pad=10, bg=(255, 255, 255), border=BORDER)

    d.rectangle([42, 824, 1206, 916], fill=PANEL_ALT + (255,), outline=GREEN + (255,), width=2)
    draw_badge(d, 64, 850, "STRICT ERC: PASS", GREEN, BG, 19)
    d.text((290, 840), "0 Errors  ·  0 Warnings  ·  9 Official LCSC THT Parts", font=fnt(FONT_BOLD, 23), fill=WHITE + (255,))
    d.text((290, 874), "Auto-fixed: duplicate TIMING label (ONENETNAME warning)", font=fnt(FONT_REG, 20), fill=MUTED + (255,))

    out = CARDS_DIR / "S4.png"
    img.save(out)
    return out


def build_s5_cards() -> tuple[Path, Path]:
    outs = []
    specs = [
        ("S5a.png", "pcb_top.png", "TOP VIEW  —  GTL + Silkscreen (0 vias)"),
        ("S5b.png", "pcb_bottom.png", "BOTTOM VIEW  —  Mirrored GND Pour + TIMING Bus"),
    ]
    for fname, img_name, caption in specs:
        img, d = left_panel_base("3 / 4  PCB LAYOUT", "2-Layer Layout & Strict DRC", "LOG  08:24 → 08:33  (~9 min)")
        fit_paste(img, PREVIEW_DIR / img_name, (42, 166, 1206, 782), pad=14, bg=(26, 28, 33), border=BORDER)
        d.text((48, 792), caption, font=fnt(FONT_MONO_REG, 19), fill=MUTED + (255,))
        d.rectangle([42, 828, 1206, 916], fill=PANEL_ALT + (255,), outline=GREEN + (255,), width=2)
        draw_badge(d, 64, 852, "STRICT DRC: PASS", GREEN, BG, 19)
        d.text((292, 842), "0 Violations  ·  0 Unrouted  ·  0 Vias  ·  40×25 mm", font=fnt(FONT_BOLD, 22), fill=WHITE + (255,))
        d.text((292, 874), "4× M2.5 NPTH holes  ·  Bottom solid GND copper pour", font=fnt(FONT_REG, 20), fill=MUTED + (255,))
        out = CARDS_DIR / fname
        img.save(out)
        outs.append(out)
    return outs[0], outs[1]


def build_s6_card() -> Path:
    img, d = left_panel_base("VISUAL CHECK", "Image-Only Review & Auto-Fixes", "NO EASYEDA UI OPENED")
    fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (42, 166, 616, 626), pad=10, bg=(26, 28, 33), border=BORDER)
    fit_paste(img, PREVIEW_DIR / "pcb_3d_bottom.png", (632, 166, 1206, 626), pad=10, bg=(26, 28, 33), border=BORDER)
    d.text((48, 636), "3D TOP ISOMETRIC", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))
    d.text((638, 636), "3D BOTTOM ISOMETRIC", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))

    fixes = [
        ("FIXED 1", "C1 Electrolytic Polarity", "Rotated to 270° so + faces the TIMING node"),
        ("FIXED 2", "Top Silkscreen Labels", "Repositioned J1, R1, C2, R3 — zero overlaps"),
        ("FIXED 3", "Bottom Silkscreen Mirror", "Fixed double-mirrored v1.0 text (mirror: false)"),
    ]
    y = 678
    for tag, head, desc in fixes:
        d.rectangle([42, y, 1206, y + 70], fill=PANEL + (255,), outline=BORDER + (255,), width=1)
        d.rectangle([42, y, 48, y + 70], fill=GREEN + (255,))
        d.text((66, y + 23), tag, font=fnt(FONT_MONO, 18), fill=GREEN + (255,))
        d.text((178, y + 20), head, font=fnt(FONT_BOLD, 22), fill=WHITE + (255,))
        d.text((545, y + 22), desc, font=fnt(FONT_REG, 20), fill=MUTED + (255,))
        y += 80

    out = CARDS_DIR / "S6.png"
    img.save(out)
    return out


def build_s7_card() -> Path:
    img, d = left_panel_base("4 / 4  OUTPUT", "Manufacturing Package Exported", "LOG  08:35 → 08:37  (~2 min)")
    files = [
        ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB  ·  13 layers + drills"),
        ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 official LCSC parts (UTF-8)"),
        ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coordinates"),
        ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB  ·  ISO-10303-21 chunked"),
        ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + Gerber/3D review PDF"),
    ]
    y = 178
    for tag, name, meta in files:
        d.rectangle([42, y, 1206, y + 78], fill=PANEL + (255,), outline=BORDER + (255,), width=1)
        d.rectangle([42, y, 48, y + 78], fill=YELLOW + (255,))
        d.text((68, y + 26), tag, font=fnt(FONT_MONO, 19), fill=YELLOW + (255,))
        d.text((190, y + 14), name, font=fnt(FONT_MONO, 21), fill=WHITE + (255,))
        d.text((190, y + 46), meta, font=fnt(FONT_REG, 18), fill=MUTED + (255,))
        y += 92

    # Sample JLCPCB Sponsor Slot Banner (per memo.md)
    sy = 668
    d.rectangle([42, sy, 1206, sy + 224], fill=(22, 26, 36) + (255,), outline=YELLOW + (255,), width=3)
    draw_badge(d, 72, sy + 24, "SAMPLE SPONSOR SLOT", YELLOW, BG, 19)
    draw_badge(d, 355, sy + 24, "#PR", PANEL_ALT, WHITE, 19)
    d.text((72, sy + 76), "JLCPCB  —  PCB & PCBA Prototyping", font=fnt(FONT_BOLD, 38), fill=WHITE + (255,))
    d.text((72, sy + 132), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(FONT_REG, 23), fill=MUTED + (255,))
    d.text((72, sy + 174), "Placeholder banner to preview sponsorship layout for the 2027 tutorial series.", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))

    out = CARDS_DIR / "S7.png"
    img.save(out)
    return out


def build_s8_card() -> Path:
    img, d = draw_grid_bg()
    draw_mini_logo(img, 64, 48, 170)
    draw_badge(d, 260, 50, "TEST RUN SUMMARY", GREEN, BG, 20)

    d.rectangle([64, 152, 72, 244], fill=YELLOW + (255,))
    d.text((96, 156), "Experiment Complete.", font=fnt(FONT_BOLD, 56), fill=WHITE + (255,))
    d.text((96, 224), "Next: Full Microcontroller Board (AT16 UNO)", font=fnt(FONT_REG, 26), fill=MUTED + (255,))

    stats = [
        ("TOTAL TIME", "~26 min", "Prompt → verified Gerber/BOM/CPL/STEP"),
        ("EASYEDA UI OPENED", "0 times", "Designed & reviewed via images only"),
        ("ERC / DRC STATUS", "0 / 0 PASS", "Strict checks + auto silkscreen fixes"),
    ]
    sx = 64
    for label, big, sub in stats:
        d.rectangle([sx, 314, sx + 572, 468], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx, 314, sx + 572, 319], fill=YELLOW + (255,))
        d.text((sx + 26, 336), label, font=fnt(FONT_MONO, 19), fill=DIM + (255,))
        d.text((sx + 26, 368), big, font=fnt(FONT_BOLD, 50), fill=YELLOW + (255,) if "0" in big else WHITE + (255,))
        d.text((sx + 26, 430), sub, font=fnt(FONT_REG, 19), fill=MUTED + (255,))
        sx += 608

    # Side-by-side final renders
    fit_paste(img, PREVIEW_DIR / "pcb_top.png", (64, 514, 944, 900), pad=12, bg=(26, 28, 33), border=BORDER)
    fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (976, 514, 1856, 900), pad=12, bg=(26, 28, 33), border=BORDER)
    d.text((70, 912), "2D GERBER RENDER  —  40.0 × 25.0 mm", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))
    d.text((982, 912), "3D ISOMETRIC RENDER  —  READY FOR FAB", font=fnt(FONT_MONO_REG, 17), fill=DIM + (255,))

    out = CARDS_DIR / "S8.png"
    img.convert("RGB").save(out)
    return out


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def encode_splash(img_path: Path, dur: float, fade_in: float, fade_out: float, out_mp4: Path) -> None:
    vf = (
        f"scale={W}:{H},fps={FPS},format=yuv420p,"
        f"fade=t=in:st=0:d={fade_in:.2f},"
        f"fade=t=out:st={max(0.0, dur - fade_out):.2f}:d={fade_out:.2f}"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
        "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ])


def encode_still_with_audio(img_path: Path, audio_wav: Path, dur: float, out_mp4: Path, fade_in: float = 0.3, fade_out: float = 0.3) -> None:
    vf = (
        f"scale={W}:{H},fps={FPS},format=yuv420p,"
        f"fade=t=in:st=0:d={fade_in:.2f},"
        f"fade=t=out:st={max(0.0, dur - fade_out):.2f}:d={fade_out:.2f}"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
        "-i", str(audio_wav),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ])


def encode_video_with_overlay(src_start: float, src_end: float, overlay_png: Path | list[tuple[Path, float, float]], audio_wav: Path, dur: float, out_mp4: Path) -> None:
    src_len = max(1.0, src_end - src_start)
    # Time-warp source segment smoothly to fit exact OmniVoice audio duration
    pts_factor = dur / src_len
    if isinstance(overlay_png, Path):
        fc = (
            f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
            f"[bg][1:v]overlay=0:0:format=auto,"
            f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.0, dur - 0.25):.2f}:d=0.25,"
            f"format=yuv420p[vout]"
        )
        run([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{src_start:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png),
            "-i", str(audio_wav),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "2:a",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_mp4),
        ])
    else:
        # Two overlay cards switching mid-scene (for S5 top -> bottom PCB)
        (p1, _, t_split), (p2, _, _) = overlay_png
        fc = (
            f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
            f"[bg][1:v]overlay=0:0:enable='lt(t,{t_split:.3f})'[v1];"
            f"[v1][2:v]overlay=0:0:enable='gte(t,{t_split:.3f})',"
            f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(0.0, dur - 0.25):.2f}:d=0.25,"
            f"format=yuv420p[vout]"
        )
        run([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{src_start:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p1),
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p2),
            "-i", str(audio_wav),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "3:a",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_mp4),
        ])


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    durations_data = json.loads((BUILD_DIR / "durations.json").read_text(encoding="utf-8"))
    dur_map = {s["id"]: s for s in durations_data["segments"]}
    script_segs = {s["id"]: s for s in json.loads((VIDEO_DIR / "script_segments.json").read_text(encoding="utf-8"))}

    print("Generating ARLE.cc overlay cards...")
    s1 = build_s1_card()
    s2 = build_s2_card()
    s3 = build_s3_card()
    s4 = build_s4_card()
    s5a, s5b = build_s5_cards()
    s6 = build_s6_card()
    s7 = build_s7_card()
    s8 = build_s8_card()

    order = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]
    seg_files: list[Path] = []

    for sid in order:
        meta = dur_map[sid]
        cfg = script_segs[sid]
        dur = float(meta["duration"])
        out_mp4 = SEGS_DIR / f"{sid}.mp4"
        print(f"Rendering {sid} ({dur:.2f}s) -> {out_mp4.name}")

        if sid == "S0":
            encode_splash(ASSETS_DIR / "splash_open.png", dur, cfg["fade_in"], cfg["fade_out"], out_mp4)
        elif sid == "S9":
            encode_splash(ASSETS_DIR / "splash_close.png", dur, cfg["fade_in"], cfg["fade_out"], out_mp4)
        elif sid == "S1":
            encode_still_with_audio(s1, VIDEO_DIR / meta["wav"], dur, out_mp4, 0.35, 0.30)
        elif sid == "S8":
            encode_still_with_audio(s8, VIDEO_DIR / meta["wav"], dur, out_mp4, 0.30, 0.45)
        elif sid == "S5":
            encode_video_with_overlay(
                cfg["src_start"], cfg["src_end"],
                [(s5a, 0.0, dur * 0.56), (s5b, dur * 0.56, dur)],
                VIDEO_DIR / meta["wav"], dur, out_mp4,
            )
        else:
            card_map = {"S2": s2, "S3": s3, "S4": s4, "S6": s6, "S7": s7}
            encode_video_with_overlay(cfg["src_start"], cfg["src_end"], card_map[sid], VIDEO_DIR / meta["wav"], dur, out_mp4)

        seg_files.append(out_mp4)

    concat_list = SEGS_DIR / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    srt_path = BUILD_DIR / "subtitles_en.srt"
    master_no_sub = BUILD_DIR / "555_LED_master_raw.mp4"
    master_soft = BUILD_DIR / "555_LED_test_en.mp4"
    master_burned = BUILD_DIR / "555_LED_test_en_subbed.mp4"

    print("Concatenating segments...")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy", str(master_no_sub),
    ])

    print("Muxing soft SRT subtitles...")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(master_no_sub),
        "-i", str(srt_path),
        "-c", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng",
        "-metadata:s:s:0", "title=English",
        str(master_soft),
    ])

    print("Rendering burned-in English subtitle version (1080p ASS)...")
    import textwrap
    def fmt_ass(t: float) -> str:
        cs = int(round(max(0.0, t) * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        s, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    def split_cue(st: float, en: float, txt: str):
        txt = txt.strip()
        if len(txt) <= 115:
            return [(st, en, r"\N".join(textwrap.wrap(txt, width=72, break_long_words=False)))]
        mid = len(txt) // 2
        best = -1
        for sep in [", ", " — ", "; ", " "]:
            idx = txt.find(sep, mid - 25, mid + 30)
            if idx != -1:
                best = idx + len(sep)
                break
        if best == -1:
            best = mid
        p1, p2 = txt[:best].strip(), txt[best:].strip()
        t_mid = st + (en - st) * (len(p1) / max(1, len(p1) + len(p2)))
        return [
            (st, t_mid, r"\N".join(textwrap.wrap(p1, width=72, break_long_words=False))),
            (t_mid, en, r"\N".join(textwrap.wrap(p2, width=72, break_long_words=False))),
        ]

    ass_header = (
        "[Script Info]\n"
        "Title: 555 LED Blinker - AI PCB Design Tutorial 2027\n"
        "ScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,DejaVu Sans,34,&H00FFFFFF,&H0000E7F2,&H00111318,&HD8111318,1,0,0,0,100,100,0,0,3,10,0,2,110,110,24,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    ass_events = []
    for seg_meta in durations_data["segments"]:
        for cue in seg_meta.get("cues", []):
            for a, b, wtxt in split_cue(cue["abs_start"], cue["abs_end"], cue["text"]):
                ass_events.append(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},Default,,0,0,0,,{wtxt}")
    ass_path = BUILD_DIR / "subtitles_en.ass"
    ass_path.write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")
    ass_escaped = str(ass_path).replace("\\", "\\\\").replace(":", "\\:")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(master_no_sub),
        "-vf", f"ass='{ass_escaped}'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        str(master_burned),
    ])

    master_no_sub.unlink(missing_ok=True)
    print("\nALL DONE!")
    print(f"  Soft-subbed master : {master_soft}")
    print(f"  Burned-in subs MP4 : {master_burned}")
    print(f"  English SRT        : {srt_path}")


if __name__ == "__main__":
    main()
