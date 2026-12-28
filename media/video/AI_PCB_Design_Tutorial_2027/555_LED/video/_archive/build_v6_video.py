#!/usr/bin/env python3
"""Render 555_LED v6: True 2-Layer Broadcast Overlay Architecture.
  - MAIN LAYER (persistent 1920x1080): Actual work / move card / live OBS / schematic / PCB / 3D / files / JLCPCB.
    NEVER disappears when commentators talk!
  - SUB LAYER (floating transparent standing cutouts): MINA (bottom-left, #F2E700) & HANK (bottom-right, #4DC4FF)
    + sleek lower-third speech bar between them. Active speaker pops up & brightens; partner softly dims.
Reuses QA-verified build_v5 4-voice audio (MINA + HANK + DEV + ECHO, ±0.3 dB).
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
V5_BUILD = VIDEO_DIR / "build_v5"
BUILD_DIR = VIDEO_DIR / "build_v6"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
CHAR_DIR = VIDEO_DIR.parent.parent / "assets" / "characters"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

MINA_CUT = CHAR_DIR / "mina_cutout.png"
HANK_CUT = CHAR_DIR / "hank_cutout.png"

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
ORANGE = (246, 170, 0)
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

# Persistent Main Layer assignment — board NEVER vanishes during commentary!
BOARD_FOR_BEAT = {
    "B0_mina": "hook_3d",
    "B0_hank": "hook_3d",
    "B0_mina2": "hook_3d",
    "M1_dev": "move_plan",
    "M1_mina": "move_plan",
    "M1_hank": "move_plan",
    "M1_art": "plan_spec",
    "M2_echo": "move_err",
    "M2_mina": "move_err",
    "M2_hank": "move_err",
    "M3_work": "work",
    "M3_art": "schematic",
    "M4_dev": "move_pcb",
    "M4_mina": "move_pcb",
    "M4_hank": "move_pcb",
    "M4_work": "work",
    "M4_art2d": "pcb_2d",
    "M4_mina2": "pcb_2d",
    "M4_hank2": "pcb_3d",
    "M5_art": "files",
    "M5_jlc": "jlc",
    "END_hank": "summary",
    "END_mina": "summary",
    "END_sum": "summary",
}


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


def fit_crop(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], crop_top: int = 0, pad: int = 10, bg: tuple = (26, 28, 33)) -> None:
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


def draw_header(img: Image.Image, d: ImageDraw.ImageDraw, progress: float, chapter: str, time_label: str, accent: tuple, eval_sym: str) -> None:
    d.rectangle([0, 0, W, 68], fill=(17, 19, 24, 215))
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))
    d.rectangle([38, 22, 46, 46], fill=accent + (255,))
    ax = draw_badge(d, 58, 17, chapter, PANEL_ALT, WHITE, size=16, pad_x=12, pad_y=4)
    d.text((ax + 16, 24), time_label, font=fnt(F_MONO_R, 18), fill=DIM + (255,))
    if eval_sym in EVAL_META:
        lbl, ebg, efg = EVAL_META[eval_sym]
        et = f"{eval_sym}  {lbl}"
        ef = fnt(F_MONO, 17)
        ew = int(d.textlength(et, font=ef)) + 32
        draw_badge(d, (W - ew) // 2, 17, et, ebg, efg, size=17, pad_x=16, pad_y=5)
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 94
    lh = int(logo.height * lw / logo.width)
    r, g, b, a = logo.split()
    a = a.point(lambda p: int(p * 0.58))
    img.alpha_composite(Image.merge("RGBA", (r, g, b, a)).resize((lw, lh), Image.Resampling.LANCZOS), (W - 38 - lw, 21))


def draw_main_layer(board: str, progress: float, chapter: str, time_label: str, accent: tuple, eval_sym: str) -> Image.Image:
    """MAIN LAYER: persistent full-screen board/work/artifact occupying y=68..888 (leaves clean breathing zone for sub-layer cutouts!)."""
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)

    top_y, bot_y = 86, 868  # Main content strictly sits cleanly above lower-third commentary lane!

    if board == "hook_3d":
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (240, top_y, W - 240, bot_y), crop_top=72, pad=16)
        draw_badge(d, 266, top_y + 22, "555 LED BLINKER  ·  NO EASYEDA UI", YELLOW, BG, size=18)

    elif board in ("move_plan", "move_pcb"):
        text = (
            "Propose a simple 555 blinker plan first:\npower input, key parts, blink rate, and board size."
            if board == "move_plan"
            else "Build the 40 × 25 mm PCB with ground pour and mounting holes.\nExport preview images so I don't open EasyEDA, and pause after DRC."
        )
        bw, bh = 1360, 390
        x0, y0 = (W - bw) // 2, 270
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=PANEL + (255,), outline=YELLOW + (255,), width=4)
        d.rectangle([x0, y0, x0 + bw, y0 + 62], fill=PANEL_ALT + (255,))
        d.text((x0 + 34, y0 + 19), "▸  DEV  ·  POST TO GEMINI  (summarized move)", font=fnt(F_MONO, 21), fill=YELLOW + (255,))
        if eval_sym in EVAL_META:
            _, ebg, efg = EVAL_META[eval_sym]
            draw_badge(d, x0 + bw - 96, y0 + 12, eval_sym, ebg, efg, size=20, pad_x=16, pad_y=4)
        ty = y0 + 122
        for ln in text.split("\n"):
            d.text((x0 + 50, ty), ln, font=fnt(F_MONO, 34 if board == "move_plan" else 29), fill=WHITE + (255,))
            ty += 62
        d.text((x0 + 50, y0 + bh - 56), "Full verbatim prompt in shoot_log.md (GitHub repo)", font=fnt(F_MONO_R, 18), fill=DIM + (255,))

    elif board == "plan_spec":
        rows = [
            ("IC", "NE555P", "DIP-8 Timer · astable mode"),
            ("POWER", "5V DC Header", "J1 2-pin · tolerates up to 9 V"),
            ("BLINK", "~0.99 Hz", "53% duty  ·  0.54 s ON / 0.47 s OFF"),
            ("BOARD", "40 × 25 mm", "2-layer · GND pour · 4× M2.5 holes"),
        ]
        y = 148
        for tag, big, desc in rows:
            d.rectangle([240, y, W - 240, y + 140], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([240, y, 250, y + 140], fill=CYAN + (255,))
            d.text((290, y + 52), tag, font=fnt(F_MONO, 23), fill=CYAN + (255,))
            d.text((480, y + 34), big, font=fnt(F_BOLD, 50), fill=WHITE + (255,))
            d.text((940, y + 55), desc, font=fnt(F_REG, 25), fill=MUTED + (255,))
            y += 164

    elif board == "move_err":
        bw, bh = 1360, 410
        x0, y0 = (W - bw) // 2, 260
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(42, 20, 17, 255), outline=RED + (255,), width=4)
        draw_badge(d, x0 + 54, y0 + 50, "ECONNREFUSED  :3030", RED, WHITE, size=22, pad_x=18, pad_y=8)
        d.text((x0 + 54, y0 + 144), "EasyEDA Pro bridge not running.", font=fnt(F_BOLD, 52), fill=WHITE + (255,))
        d.text((x0 + 54, y0 + 234), "http://127.0.0.1:3030/mcp", font=fnt(F_MONO, 35), fill=ORANGE + (255,))
        d.text((x0 + 54, y0 + 318), "Fix: launch start_easyeda_bridge.bat on Windows & retry.", font=fnt(F_REG, 27), fill=MUTED + (255,))

    elif board == "schematic":
        draw_badge(d, 220, 84, "STRICT ERC: 0 / 0 PASS", GREEN, BG, size=18, pad_x=14, pad_y=5)
        d.text((520, 90), "NE555_LED_Blinker  ·  Schematic1 / P1  ·  9 official LCSC parts", font=fnt(F_MONO_R, 19), fill=MUTED + (255,))
        fit_crop(img, PREVIEW_DIR / "schematic.png", (220, 128, W - 220, bot_y), crop_top=0, pad=10, bg=(255, 255, 255))

    elif board == "pcb_2d":
        d.text((220, 84), "TOP  ·  GTL + Silkscreen (0 vias)", font=fnt(F_MONO, 18), fill=MUTED + (255,))
        d.text((984, 84), "BOTTOM  ·  GND Pour + Mirror-Fixed v1.0 Logo", font=fnt(F_MONO, 18), fill=GREEN + (255,))
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (220, 118, 948, bot_y - 24), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_bottom.png", (972, 118, W - 220, bot_y - 24), crop_top=72, pad=10)

    elif board == "pcb_3d":
        d.text((220, 84), "3D TOP ISOMETRIC  ·  C1 Polarity Fixed", font=fnt(F_MONO, 18), fill=GREEN + (255,))
        d.text((984, 84), "3D BOTTOM ISOMETRIC  ·  THT Leads & Silk", font=fnt(F_MONO, 18), fill=MUTED + (255,))
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (220, 118, 948, bot_y - 24), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_bottom.png", (972, 118, W - 220, bot_y - 24), crop_top=72, pad=10)

    elif board == "files":
        files = [
            ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 files + drills"),
            ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 LCSC parts (UTF-8)"),
            ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coords"),
            ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB ISO-10303-21"),
            ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + render review"),
        ]
        y = 136
        for tag, name, meta in files:
            d.rectangle([240, y, W - 240, y + 120], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([240, y, 250, y + 120], fill=YELLOW + (255,))
            d.text((284, y + 43), tag, font=fnt(F_MONO, 22), fill=YELLOW + (255,))
            d.text((455, y + 42), name, font=fnt(F_MONO, 25), fill=WHITE + (255,))
            d.text((1170, y + 44), meta, font=fnt(F_REG, 22), fill=MUTED + (255,))
            y += 140

    elif board == "jlc":
        bx0, by0, bx1, by1 = 240, 150, W - 240, 810
        d.rectangle([bx0, by0, bx1, by1], fill=(22, 26, 36, 255), outline=YELLOW + (255,), width=4)
        draw_badge(d, bx0 + 78, by0 + 78, "SAMPLE SPONSOR SLOT", YELLOW, BG, size=22, pad_x=20, pad_y=8)
        draw_badge(d, bx0 + 412, by0 + 78, "#PR", PANEL, WHITE, size=22, pad_x=20, pad_y=8)
        d.text((bx0 + 78, by0 + 210), "JLCPCB", font=fnt(F_BOLD, 96), fill=WHITE + (255,))
        d.text((bx0 + 78, by0 + 340), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 44), fill=YELLOW + (255,))
        d.text((bx0 + 78, by0 + 428), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 29), fill=MUTED + (255,))
        d.text((bx0 + 78, by0 + 498), "Placeholder card previewing PR placement for the 2027 series.", font=fnt(F_MONO_R, 20), fill=DIM + (255,))

    elif board == "summary":
        stats = [("MATCH TIME", "26 min", WHITE), ("UI OPENED", "0 times", YELLOW), ("ERC / DRC", "0 / 0 PASS", GREEN)]
        sx = 240
        for lbl, val, vc in stats:
            d.rectangle([sx, 118, sx + 456, 274], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([sx, 118, sx + 456, 124], fill=vc + (255,))
            d.text((sx + 28, 146), lbl, font=fnt(F_MONO, 19), fill=DIM + (255,))
            d.text((sx + 28, 186), val, font=fnt(F_BOLD, 54), fill=vc + (255,))
            sx += 492
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (240, 306, 944, bot_y - 24), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (976, 306, W - 240, bot_y - 24), crop_top=72, pad=10)

    draw_header(img, d, progress, chapter, time_label, accent, eval_sym)
    return img


def load_cutout(path: Path, target_h: int, active: bool, dim_factor: float = 0.45) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    scale = target_h / im.height
    im = im.resize((int(round(im.width * scale)), target_h), Image.Resampling.LANCZOS)
    if not active:
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b))
        rgb = ImageEnhance.Brightness(rgb).enhance(dim_factor)
        rgb = ImageEnhance.Color(rgb).enhance(0.55)
        r2, g2, b2 = rgb.split()
        im = Image.merge("RGBA", (r2, g2, b2, a))
    return im


def draw_sub_layer(canvas: Image.Image, speaker: str, caption: str, is_work: bool = False) -> None:
    """SUB LAYER: Transparent standing cutouts of MINA (left) & HANK (right) + sleek lower-third caption bar between them."""
    d = ImageDraw.Draw(canvas)
    mina_on = (speaker == "MINA")
    hank_on = (speaker == "HANK")
    booth_dim = 0.48 if (mina_on or hank_on) else 0.30

    # Bottom subtle gradient scrim so cutouts + caption pop cleanly even over white schematic/OBS
    scrim = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for yy in range(200):
        alpha = int(195 * (yy / 200.0) ** 1.4)
        sd.line([(0, yy), (W, yy)], fill=(17, 19, 24, alpha))
    canvas.alpha_composite(scrim, (0, H - 200))

    # Draw standing cutouts anchored cleanly at bottom corners (never covering center board!)
    m_h = 286 if mina_on else 258
    h_h = 286 if hank_on else 258
    m_img = load_cutout(MINA_CUT, m_h, mina_on, booth_dim)
    h_img = load_cutout(HANK_CUT, h_h, hank_on, booth_dim)

    canvas.alpha_composite(m_img, (18, H - m_h + 10))
    canvas.alpha_composite(h_img, (W - h_img.width - 18, H - h_h + 10))

    # Active speaker nameplate pill on shoulder edge
    if mina_on:
        draw_badge(d, 26, H - 46, "MINA  ·  HOST", YELLOW, BG, size=14, pad_x=10, pad_y=3)
    elif hank_on:
        hb = d.textbbox((0, 0), "HANK  ·  ANALYST", font=fnt(F_MONO, 14))
        hw = (hb[2] - hb[0]) + 20
        draw_badge(d, W - 26 - hw, H - 46, "HANK  ·  ANALYST", CYAN, BG, size=14, pad_x=10, pad_y=3)

    # Center lower-third caption bar cleanly BETWEEN the two standing figures (x=312..1608)!
    col = YELLOW if speaker in ("MINA", "DEV") else (RED if ("Cannot reach" in caption) else CYAN)
    lbl = "GEMINI" if speaker == "ECHO" else speaker
    bx0, bx1 = 312, W - 312
    wrapped = textwrap.wrap(caption, width=64)
    tf = fnt(F_BOLD if len(wrapped) == 1 else F_REG, 28 if len(wrapped) == 1 else 25)
    lh = 35
    bh = max(84, len(wrapped) * lh + 32)
    by1 = H - 24
    by0 = by1 - bh

    d.rectangle([bx0, by0, bx1, by1], fill=(17, 19, 24, 242), outline=col if (mina_on or hank_on) else BORDER, width=2)
    d.rectangle([bx0, by0, bx0 + 8, by1], fill=col + (255,))
    # Label pill
    lf = fnt(F_MONO, 19)
    lw = int(d.textlength(lbl, font=lf))
    d.text((bx0 + 28, by0 + (bh - 19) // 2 - 2), lbl, font=lf, fill=col + (255,))
    tx = bx0 + 28 + lw + 24
    ty = by0 + (bh - len(wrapped) * lh) // 2
    for ln in wrapped:
        d.text((tx, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def encode_splash(img_path: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
         "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_still(png_path: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},format=yuv420p"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(png_path),
         "-i", str(audio_wav), "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_work(pip_s: float, pip_e: float, ov_png: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    src_len = max(0.5, pip_e - pip_s)
    pts_factor = dur / src_len
    fc = (
        f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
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

    data = json.loads((V5_BUILD / "timeline_v5.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    seg_files: list[Path] = []

    for b in data["beats"]:
        bid, mode = b["id"], b["mode"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<10} ({dur:5.2f}s) [board={BOARD_FOR_BEAT.get(bid, mode)} / spk={b.get('speaker','-')}]")

        if mode == "splash":
            encode_splash(VIDEO_DIR / b["image"], dur, out_mp4)
            seg_files.append(out_mp4)
            continue

        wav = VIDEO_DIR / b["wav"]
        spk = b["speaker"]
        col = YELLOW if spk in ("MINA", "DEV") else (RED if mode == "move_err" else CYAN)
        p = CARDS_DIR / f"{bid}.png"

        if mode == "work":
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_header(ov, ImageDraw.Draw(ov), prog, b["chapter"], b["time_label"], YELLOW, b.get("eval", ""))
            draw_sub_layer(ov, spk, b["caption"], is_work=True)
            ov.save(p)
            encode_work(b["pip"][0], b["pip"][1], p, wav, dur, out_mp4)
        else:
            board = BOARD_FOR_BEAT[bid]
            canvas = draw_main_layer(board, prog, b["chapter"], b["time_label"], col, b.get("eval", ""))
            draw_sub_layer(canvas, spk, b["caption"])
            canvas.save(p)
            encode_still(p, wav, dur, out_mp4)
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v6_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v6_overlay_en.mp4"
    srt_path = V5_BUILD / "subtitles_v5_en.srt"

    print("Concatenating v6 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    print("Muxing soft SRT subtitles...")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text",
         "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English",
         str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v6 2-Layer Broadcast Output: {out_mp4}")


if __name__ == "__main__":
    main()
