#!/usr/bin/env python3
"""Render 555_LED v2 video: DEV × Gemini (ECHO) 6-beat loop with live OBS PiP and dialogue dock."""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v2"
FRAMES_DIR = BUILD_DIR / "overlays"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

W, H = 1920, 1080
FPS = 30

# ARLE.cc + CUD v4 semantic palette
BG = (17, 19, 24)        # #111318
PANEL = (22, 26, 34)     # #161A22
PANEL_ALT = (30, 35, 46) # #1E232E
GRID = (27, 32, 43)
BORDER = (48, 56, 72)
YELLOW = (242, 231, 0)   # #F2E700 DEV
CYAN = (77, 196, 255)    # #4DC4FF Gemini (CUD v4 sky blue)
GREEN = (0, 176, 107)    # #00B06B PASS
ORANGE = (246, 170, 0)   # #F6AA00
RED = (255, 75, 0)       # #FF4B00 ERROR
WHITE = (255, 255, 255)
MUTED = (165, 174, 190)
DIM = (102, 112, 130)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Layout regions
STAGE_BOX = (40, 100, 1310, 846)     # 1270 x 746 main visual stage
PIP_BOX = (1340, 100, 1880, 404)     # 540 x 304 real OBS 16:9 PiP cutout (transparent in overlay!)
TRACKER_BOX = (1340, 424, 1880, 846) # 540 x 422 6-beat loop tracker

LOOP_LABELS = [
    (1, "REQUEST", "DEV asks"),
    (2, "ACK", "Gemini accepts"),
    (3, "WORKING", "Live MCP run"),
    (4, "RESULT", "Gemini reports"),
    (5, "ARTIFACT", "Visual review"),
    (6, "REACTION", "DEV decides next"),
]


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 18, pad_x: int = 14, pad_y: int = 6) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * pad_x, th + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def fit_paste(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], pad: int = 14, bg: tuple = (26, 28, 33), border: tuple = BORDER) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src).convert("RGBA")
    scale = min((bw - 2 * pad) / im.width, (bh - 2 * pad) / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))
    d.rectangle([x0, y0, x1, y1], outline=border + (255,), width=2)


def draw_mini_logo(canvas: Image.Image, x: int, y: int, width: int = 132) -> None:
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    h = int(logo.height * width / logo.width)
    canvas.alpha_composite(logo.resize((width, h), Image.Resampling.LANCZOS), (x, y))


def draw_stage_content(img: Image.Image, d: ImageDraw.ImageDraw, stage: str, beat: dict) -> None:
    x0, y0, x1, y1 = STAGE_BOX
    d.rectangle([x0, y0, x1, y1], fill=PANEL + (255,), outline=BORDER + (255,), width=2)

    if stage == "hook":
        fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (x0 + 18, y0 + 18, x1 - 18, y1 - 108), pad=18, bg=(26, 28, 33), border=BORDER)
        draw_badge(d, x0 + 36, y0 + 36, "NO EASYEDA UI", YELLOW, BG, 20)
        d.text((x0 + 36, y1 - 80), "555 Timer LED Blinker PCB  —  DEV × Gemini (ECHO)", font=fnt(F_BOLD, 30), fill=WHITE + (255,))
        d.text((x0 + 36, y1 - 42), "AI PCB Design Tutorial 2027  ·  Summarized Dialogue Experiment", font=fnt(F_MONO_R, 18), fill=MUTED + (255,))
        return

    if stage == "plan_prompt":
        d.rectangle([x0, y0, x1, y0 + 5], fill=YELLOW + (255,))
        draw_badge(d, x0 + 44, y0 + 44, "GOAL", YELLOW, BG, 20)
        d.text((x0 + 44, y0 + 112), "Ask for a simple plan first.", font=fnt(F_BOLD, 50), fill=WHITE + (255,))
        d.text((x0 + 44, y0 + 182), "Don't jump straight into routing — agree on specs first.", font=fnt(F_REG, 26), fill=MUTED + (255,))
        checks = ["Power input (header vs USB-C)", "Key components & package style", "Target blink rate (~1 Hz)", "Board dimensions & layers"]
        cy = y0 + 280
        for item in checks:
            d.rectangle([x0 + 44, cy, x1 - 44, cy + 78], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
            d.rectangle([x0 + 44, cy, x0 + 52, cy + 78], fill=YELLOW + (255,))
            d.text((x0 + 82, cy + 23), item, font=fnt(F_BOLD, 27), fill=WHITE + (255,))
            cy += 98
        return

    if stage == "plan_spec":
        d.rectangle([x0, y0, x1, y0 + 5], fill=GREEN + (255,))
        draw_badge(d, x0 + 44, y0 + 36, "PROPOSED PLAN  ·  MATH OK", GREEN, BG, 20)
        rows = [
            ("IC", "U1  NE555P Timer (DIP-8)", "Through-hole, astable mode"),
            ("POWER", "J1  5V DC 2-Pin Header", "Tolerates up to 9 V"),
            ("BLINK", "~0.99 Hz  (53% duty)", "0.54 s ON  /  0.47 s OFF"),
            ("PARTS", "9 Official Components", "LED + 3 resistors + 3 caps"),
            ("BOARD", "40 × 25 mm  ·  2-Layer", "GND pour + 4× M2.5 holes"),
        ]
        cy = y0 + 108
        for tag, main, sub in rows:
            d.rectangle([x0 + 44, cy, x1 - 44, cy + 102], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
            d.rectangle([x0 + 44, cy, x0 + 52, cy + 102], fill=CYAN + (255,))
            d.text((x0 + 80, cy + 35), tag, font=fnt(F_MONO, 21), fill=CYAN + (255,))
            d.text((x0 + 235, cy + 20), main, font=fnt(F_BOLD, 30), fill=WHITE + (255,))
            d.text((x0 + 235, cy + 60), sub, font=fnt(F_REG, 22), fill=MUTED + (255,))
            cy += 118
        return

    if stage in ("bridge_err", "bridge_fix"):
        is_err = stage == "bridge_err"
        acc = RED if is_err else GREEN
        d.rectangle([x0, y0, x1, y0 + 5], fill=acc + (255,))
        draw_badge(d, x0 + 44, y0 + 42, "ECONNREFUSED :3030" if is_err else "BRIDGE CONNECTED", acc, WHITE if is_err else BG, 21)
        d.text((x0 + 44, y0 + 112), "Oops — EasyEDA Bridge Not Running" if is_err else "Fixed in Seconds — Resuming!", font=fnt(F_BOLD, 44), fill=WHITE + (255,))
        box_bg = (42, 22, 18) if is_err else (18, 38, 30)
        d.rectangle([x0 + 44, y0 + 210, x1 - 44, y0 + 430], fill=box_bg + (255,), outline=acc + (255,), width=3)
        if is_err:
            d.text((x0 + 80, y0 + 258), "Cannot reach EasyEDA Pro bridge at", font=fnt(F_MONO_R, 26), fill=WHITE + (255,))
            d.text((x0 + 80, y0 + 302), "http://127.0.0.1:3030/mcp", font=fnt(F_MONO, 30), fill=ORANGE + (255,))
            d.text((x0 + 80, y0 + 360), "→ Start start_easyeda_bridge.bat on Windows", font=fnt(F_MONO_R, 23), fill=MUTED + (255,))
        else:
            d.text((x0 + 80, y0 + 266), "✓  start_easyeda_bridge.bat running", font=fnt(F_MONO, 28), fill=GREEN + (255,))
            d.text((x0 + 80, y0 + 322), "✓  EasyEDA Pro connected to MCP", font=fnt(F_MONO, 28), fill=GREEN + (255,))
            d.text((x0 + 80, y0 + 378), "→  Resuming schematic creation...", font=fnt(F_MONO_R, 24), fill=WHITE + (255,))
        d.text((x0 + 44, y0 + 492), "REAL-WORLD TIP  ·  Remember to launch the bridge before recording.", font=fnt(F_MONO_R, 20), fill=DIM + (255,))
        return

    if stage == "schematic":
        fit_paste(img, PREVIEW_DIR / "schematic.png", (x0 + 18, y0 + 18, x1 - 18, y1 - 92), pad=10, bg=(255, 255, 255), border=BORDER)
        draw_badge(d, x0 + 26, y1 - 68, "STRICT ERC: 0 / 0 PASS", GREEN, BG, 19)
        d.text((x0 + 324, y1 - 60), "9 Official LCSC THT Parts  ·  Auto-fixed duplicate TIMING label", font=fnt(F_BOLD, 22), fill=WHITE + (255,))
        return

    if stage == "pcb_prompt":
        d.rectangle([x0, y0, x1, y0 + 5], fill=CYAN + (255,))
        draw_badge(d, x0 + 44, y0 + 44, "CHALLENGE RULE", YELLOW, BG, 20)
        d.text((x0 + 44, y0 + 114), "Do not open the EasyEDA UI.", font=fnt(F_BOLD, 50), fill=WHITE + (255,))
        d.text((x0 + 44, y0 + 184), "Gemini builds the PCB and exports 5 review images instead.", font=fnt(F_REG, 25), fill=MUTED + (255,))
        reqs = ["40 × 25 mm, 2-layer board with rounded corners", "4× M2.5 mounting holes + bottom GND copper pour", "Clear English silkscreen labels & polarity marks", "Export 5 preview PNGs (schematic, 2D top/bot, 3D)"]
        cy = y0 + 280
        for item in reqs:
            d.rectangle([x0 + 44, cy, x1 - 44, cy + 78], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
            d.rectangle([x0 + 44, cy, x0 + 52, cy + 78], fill=CYAN + (255,))
            d.text((x0 + 82, cy + 23), item, font=fnt(F_BOLD, 26), fill=WHITE + (255,))
            cy += 98
        return

    if stage == "pcb_top":
        fit_paste(img, PREVIEW_DIR / "pcb_top.png", (x0 + 18, y0 + 18, x0 + 626, y1 - 120), pad=12, bg=(26, 28, 33), border=BORDER)
        fit_paste(img, PREVIEW_DIR / "pcb_bottom.png", (x0 + 644, y0 + 18, x1 - 18, y1 - 120), pad=12, bg=(26, 28, 33), border=BORDER)
        draw_badge(d, x0 + 26, y1 - 92, "STRICT DRC: PASS", GREEN, BG, 19)
        d.text((x0 + 260, y1 - 84), "0 Violations  ·  0 Unrouted  ·  0 Vias  ·  Bottom GND Pour", font=fnt(F_BOLD, 24), fill=WHITE + (255,))
        d.text((x0 + 26, y1 - 38), "AUTO-FIXES:  C1 polarity rotated 270°   ·   Top silkscreen cleaned   ·   Bottom logo mirror fixed", font=fnt(F_MONO_R, 18), fill=YELLOW + (255,))
        return

    if stage == "pcb_3d":
        fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (x0 + 18, y0 + 18, x0 + 626, y1 - 92), pad=10, bg=(26, 28, 33), border=BORDER)
        fit_paste(img, PREVIEW_DIR / "pcb_3d_bottom.png", (x0 + 644, y0 + 18, x1 - 18, y1 - 92), pad=10, bg=(26, 28, 33), border=BORDER)
        draw_badge(d, x0 + 26, y1 - 68, "IMAGE REVIEW OK", GREEN, BG, 19)
        d.text((x0 + 260, y1 - 60), "3D Top & Bottom renders verified — EasyEDA UI opened 0 times", font=fnt(F_BOLD, 23), fill=WHITE + (255,))
        return

    if stage == "export_prompt":
        d.rectangle([x0, y0, x1, y0 + 5], fill=CYAN + (255,))
        draw_badge(d, x0 + 44, y0 + 44, "EXPORTING PACKAGE", CYAN, BG, 20)
        d.text((x0 + 44, y0 + 114), "Manufacturing Deliverables", font=fnt(F_BOLD, 48), fill=WHITE + (255,))
        items = [("GERBER", "Full layers + PTH/NPTH drills (.zip)"), ("BOM", "Official LCSC parts (.xlsx / .csv)"), ("CPL", "Pick-and-place coordinates (.xlsx / .csv)"), ("3D STEP", "ISO-10303-21 full assembly (.step)"), ("PDF", "Schematic + 4-page PCB review PDFs")]
        cy = y0 + 216
        for tag, desc in items:
            d.rectangle([x0 + 44, cy, x1 - 44, cy + 78], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
            d.rectangle([x0 + 44, cy, x0 + 52, cy + 78], fill=YELLOW + (255,))
            d.text((x0 + 80, cy + 25), tag, font=fnt(F_MONO, 21), fill=YELLOW + (255,))
            d.text((x0 + 235, cy + 24), desc, font=fnt(F_BOLD, 25), fill=WHITE + (255,))
            cy += 96
        return

    if stage in ("export_files", "export_jlc"):
        d.rectangle([x0, y0, x1, y0 + 5], fill=GREEN + (255,))
        draw_badge(d, x0 + 44, y0 + 30, "VERIFIED OUTPUT", GREEN, BG, 19)
        files = [
            ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 files"),
            ("BOM", "NE555_LED_Blinker_BOM.xlsx/.csv", "9 LCSC parts (UTF-8)"),
            ("CPL", "NE555_LED_Blinker_CPL.xlsx/.csv", "mm coords (UTF-8)"),
            ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB (chunked)"),
            ("PDF", "Schematic.pdf + PCB.pdf (4p)", "Vector + render PDF"),
        ]
        cy = y0 + 84
        for tag, name, meta in files:
            d.rectangle([x0 + 44, cy, x1 - 44, cy + 68], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
            d.rectangle([x0 + 44, cy, x0 + 50, cy + 68], fill=YELLOW + (255,))
            d.text((x0 + 70, cy + 22), tag, font=fnt(F_MONO, 19), fill=YELLOW + (255,))
            d.text((x0 + 195, cy + 21), name, font=fnt(F_MONO, 20), fill=WHITE + (255,))
            d.text((x0 + 770, cy + 22), meta, font=fnt(F_REG, 19), fill=MUTED + (255,))
            cy += 78
        # Highlight JLCPCB sample banner on export_jlc!
        sy = y0 + 496
        outline_c = YELLOW if stage == "export_jlc" else BORDER
        d.rectangle([x0 + 44, sy, x1 - 44, y1 - 28], fill=(24, 28, 38) + (255,), outline=outline_c + (255,), width=3 if stage == "export_jlc" else 2)
        draw_badge(d, x0 + 74, sy + 24, "SAMPLE SPONSOR SLOT", YELLOW, BG, 19)
        draw_badge(d, x0 + 362, sy + 24, "#PR", PANEL_ALT, WHITE, 19)
        d.text((x0 + 74, sy + 76), "JLCPCB  —  PCB & PCBA Prototyping", font=fnt(F_BOLD, 38), fill=WHITE + (255,))
        d.text((x0 + 74, sy + 132), "Upload Gerber + BOM + CPL directly for fabrication.", font=fnt(F_REG, 23), fill=MUTED + (255,))
        d.text((x0 + 74, sy + 174), "Placeholder banner to preview PR integration in the 2027 series.", font=fnt(F_MONO_R, 17), fill=DIM + (255,))
        return

    if stage == "summary":
        d.rectangle([x0, y0, x1, y0 + 5], fill=YELLOW + (255,))
        draw_badge(d, x0 + 44, y0 + 32, "EXPERIMENT COMPLETE", GREEN, BG, 20)
        stats = [("TIME", "26 min"), ("UI OPENED", "0 times"), ("ERC / DRC", "0 / 0")]
        sx = x0 + 44
        for lbl, val in stats:
            d.rectangle([sx, y0 + 96, sx + 378, y0 + 230], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([sx, y0 + 96, sx + 378, y0 + 101], fill=YELLOW + (255,))
            d.text((sx + 24, y0 + 116), lbl, font=fnt(F_MONO, 19), fill=DIM + (255,))
            d.text((sx + 24, y0 + 148), val, font=fnt(F_BOLD, 48), fill=YELLOW + (255,) if "0" in val else WHITE + (255,))
            sx += 402
        fit_paste(img, PREVIEW_DIR / "pcb_top.png", (x0 + 44, y0 + 260, x0 + 616, y1 - 74), pad=10, bg=(26, 28, 33), border=BORDER)
        fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (x0 + 654, y0 + 260, x1 - 44, y1 - 74), pad=10, bg=(26, 28, 33), border=BORDER)
        d.text((x0 + 44, y1 - 52), "FULL VERBATIM LOGS:  github.com/Masafuro/AI-PCB-Design-Tutorial-2027   ·   NEXT: AT16 UNO", font=fnt(F_MONO, 19), fill=MUTED + (255,))
        return

    # Fallback: work stage base (animated bar drawn by ffmpeg on top!)
    d.rectangle([x0, y0, x1, y0 + 5], fill=CYAN + (255,))
    draw_badge(d, x0 + 44, y0 + 46, "WORKING  ·  LIVE MCP", CYAN, BG, 21)
    d.text((x0 + 44, y0 + 165), beat.get("work_title", "Working..."), font=fnt(F_BOLD, 46), fill=WHITE + (255,))
    d.text((x0 + 44, y0 + 240), beat.get("work_sub", ""), font=fnt(F_REG, 26), fill=MUTED + (255,))
    d.text((x0 + 44, y0 + 360), beat.get("time_label", ""), font=fnt(F_MONO, 44), fill=YELLOW + (255,))
    # Progress track frame (filled bar drawn via ffmpeg drawbox!)
    d.rectangle([x0 + 44, y0 + 468, x1 - 44, y0 + 516], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=2)
    d.text((x0 + 44, y0 + 548), "Watch the real OBS capture in the top-right window →", font=fnt(F_MONO_R, 20), fill=DIM + (255,))


def build_overlay(beat: dict, prev_dev: str, prev_echo: str, out_png: Path) -> None:
    """Build 1920x1080 RGBA overlay with transparent hole over PIP_BOX so live OBS plays inside it!"""
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    # Subtle CAD grid
    for x in range(0, W, 48):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    # Top 4px yellow hairline
    d.rectangle([0, 0, W, 4], fill=YELLOW + (255,))

    # Top header bar
    draw_mini_logo(img, 40, 26, 130)
    d.rectangle([190, 28, 192, 60], fill=BORDER + (255,))
    badge_bg = RED if "ERROR" in beat["chapter"] else (GREEN if beat["chapter"] == "SUMMARY" else YELLOW)
    badge_fg = WHITE if badge_bg == RED else BG
    x_after = draw_badge(d, 212, 26, beat["chapter"], badge_bg, badge_fg, 19)
    # Time pill
    tf = fnt(F_MONO_R, 19)
    tb = d.textbbox((0, 0), beat["time_label"], font=tf)
    tw = tb[2] - tb[0]
    tx = x_after + 18
    d.rectangle([tx, 26, tx + tw + 28, 63], fill=PANEL_ALT + (255,), outline=BORDER + (255,), width=1)
    d.text((tx + 14, 34), beat["time_label"], font=tf, fill=WHITE + (255,))

    # Right disclaimer
    disc = "Summarized dialogue  ·  Full verbatim logs in repo"
    df = fnt(F_MONO_R, 17)
    db = d.textbbox((0, 0), disc, font=df)
    d.text((W - 40 - (db[2] - db[0]), 34), disc, font=df, fill=DIM + (255,))

    # Main stage
    stage = "work" if beat["type"] == "work" else beat["stage"]
    draw_stage_content(img, d, stage, beat)

    # Right column: transparent hole for real OBS PiP + border frame
    px0, py0, px1, py1 = PIP_BOX
    d.rectangle([px0, py0, px1, py1], fill=(0, 0, 0, 0))
    d.rectangle([px0 - 2, py0 - 2, px1 + 2, py1 + 2], outline=YELLOW if beat["type"] == "work" else BORDER, width=2)
    draw_badge(d, px0 + 10, py0 + 10, "LIVE OBS" if beat["type"] != "work" else "FAST-FORWARD OBS", (17, 19, 24), YELLOW, 14, pad_x=10, pad_y=4)

    # Right column bottom: 6-beat loop tracker!
    lx0, ly0, lx1, ly1 = TRACKER_BOX
    d.rectangle([lx0, ly0, lx1, ly1], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
    d.rectangle([lx0, ly0, lx1, ly0 + 4], fill=CYAN + (255,))
    d.text((lx0 + 22, ly0 + 18), "DEV × GEMINI LOOP", font=fnt(F_MONO, 18), fill=MUTED + (255,))
    cur_step = int(beat.get("loop_step", 0))
    sy = ly0 + 58
    for num, name, desc in LOOP_LABELS:
        active = (num == cur_step)
        done = (cur_step > num)
        row_bg = PANEL_ALT if active else PANEL
        accent = YELLOW if (active and num in (1, 6)) else (CYAN if (active and num in (2, 3, 4)) else (GREEN if (active or done) else BORDER))
        d.rectangle([lx0 + 20, sy, lx1 - 20, sy + 50], fill=row_bg + (255,), outline=accent if active else BORDER, width=2 if active else 1)
        d.rectangle([lx0 + 20, sy, lx0 + 27, sy + 50], fill=accent + (255,))
        num_c = accent if (active or done) else DIM
        txt_c = WHITE if active else (MUTED if done else DIM)
        d.text((lx0 + 42, sy + 14), f"{num}. {name}", font=fnt(F_MONO, 18), fill=num_c + (255,))
        d.text((lx0 + 220, sy + 16), desc, font=fnt(F_REG, 17), fill=txt_c + (255,))
        sy += 58

    # Bottom Dialogue Dock (2 persistent crisp lines — DEV + GEMINI!)
    active_spk = beat.get("speaker")
    rows = [
        ("DEV", YELLOW, prev_dev, active_spk == "DEV", 872),
        ("GEMINI", CYAN, prev_echo, active_spk == "ECHO", 964),
    ]
    for label, col, text, is_active, ry in rows:
        rh = 78
        bg_c = (32, 37, 50) if is_active else (19, 22, 29)
        bd_c = col if is_active else (36, 42, 54)
        d.rectangle([40, ry, W - 40, ry + rh], fill=bg_c + (255,), outline=bd_c + (255,), width=2 if is_active else 1)
        d.rectangle([40, ry, 50, ry + rh], fill=(col if is_active else DIM) + (255,))
        d.text((70, ry + 26), label, font=fnt(F_MONO, 22), fill=(col if is_active else DIM) + (255,))
        shown = f"\"{text}\"" if text else "—"
        if len(shown) > 84:
            shown = shown[:81] + '...\"'
        d.text((210, ry + 24), shown, font=fnt(F_BOLD if is_active else F_REG, 27), fill=(WHITE if is_active else DIM) + (255,))

    img.save(out_png)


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


def encode_beat(beat: dict, overlay_png: Path, out_mp4: Path) -> None:
    dur = float(beat["duration"])
    pip_s, pip_e = beat["pip"]
    src_len = max(0.5, pip_e - pip_s)
    pts_factor = dur / src_len
    px0, py0, px1, py1 = PIP_BOX
    pw, ph = px1 - px0, py1 - py0
    audio_wav = VIDEO_DIR / beat["wav"]

    if beat["type"] == "work":
        # Animated yellow progress bar inside STAGE_BOX track: x=84..1266 (width 1182), y=568..616 (height 48)
        bx0, by0, bw, bh = STAGE_BOX[0] + 44, STAGE_BOX[1] + 468, (STAGE_BOX[2] - STAGE_BOX[0]) - 88, 48
        mask_x, mask_w = STAGE_BOX[0] + 3, bx0 - (STAGE_BOX[0] + 3)
        fc = (
            f"color=c=#111318:s={W}x{H}:d={dur:.3f}:r={FPS}[base];"
            f"[0:v]setpts={pts_factor:.6f}*PTS,scale={pw}:{ph},fps={FPS}[pip];"
            f"[base][pip]overlay={px0}:{py0}[withpip];"
            f"[withpip][1:v]overlay=0:0:format=auto[withui];"
            f"color=c=#F2E700:s={bw}x{bh-4}:d={dur:.3f}:r={FPS}[bar];"
            f"[withui][bar]overlay=x='{bx0}-{bw}+{bw}*min(1,t/{max(0.2,dur-0.15):.3f})':y={by0+2}:shortest=1[withbar];"
            f"color=c=#161A22:s={mask_w}x{bh}:d={dur:.3f}:r={FPS}[mask];"
            f"[withbar][mask]overlay={mask_x}:{by0}:shortest=1[m1];"
            f"color=c=#111318:s={STAGE_BOX[0]-1}x{bh}:d={dur:.3f}:r={FPS}[mask2];"
            f"[m1][mask2]overlay=0:{by0}:shortest=1,"
            f"format=yuv420p[vout]"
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
    else:
        fc = (
            f"color=c=#111318:s={W}x{H}:d={dur:.3f}:r={FPS}[base];"
            f"[0:v]setpts={pts_factor:.6f}*PTS,scale={pw}:{ph},fps={FPS}[pip];"
            f"[base][pip]overlay={px0}:{py0}[withpip];"
            f"[withpip][1:v]overlay=0:0:format=auto,"
            f"format=yuv420p[vout]"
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
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads((BUILD_DIR / "timeline_v2.json").read_text(encoding="utf-8"))
    beats = data["beats"]

    prev_dev = ""
    prev_echo = ""
    seg_files: list[Path] = []

    for b in beats:
        bid = b["id"]
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid} ({b['duration']:.2f}s) [{b['type']}]")
        if b["type"] == "splash":
            encode_splash(VIDEO_DIR / b["image"], b["duration"], out_mp4)
        else:
            if b["type"] == "talk":
                if b["speaker"] == "DEV":
                    prev_dev = b["caption"]
                else:
                    prev_echo = b["caption"]
            overlay_png = FRAMES_DIR / f"{bid}.png"
            build_overlay(b, prev_dev, prev_echo, overlay_png)
            encode_beat(b, overlay_png, out_mp4)
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    out_master = BUILD_DIR / "555_LED_v2_en.mp4"
    raw_concat = BUILD_DIR / "555_LED_v2_raw.mp4"
    srt_path = BUILD_DIR / "subtitles_v2_en.srt"

    print("Concatenating v2 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat)])

    print("Muxing soft SRT subtitles...")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_concat),
        "-i", str(srt_path),
        "-c", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng",
        "-metadata:s:s:0", "title=English",
        str(out_master),
    ])
    raw_concat.unlink(missing_ok=True)
    print(f"\nDONE! Output: {out_master}")
    print(f"SRT: {srt_path}")


if __name__ == "__main__":
    main()
