#!/usr/bin/env python3
"""Render 555_LED v7: Official 4-Player Separated 8-Beat Loop on 2-Layer Broadcast Canvas.
  - MAIN LAYER (y=76..856): Persistent board/work/artifact. Even OBS fast-forward fits cleanly ABOVE MINA/HANK so LIVE clock is NEVER hidden!
  - SUB LAYER (bottom): Transparent MINA (left, #F2E700) & HANK (right, #4DC4FF) cutouts + lower-third caption bar.
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v7"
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
MAIN_BOX = (220, 82, 1700, 856)  # 1480 x 774 clean main stage above sub layer!

BG = (17, 19, 24)
PANEL = (23, 27, 35)
PANEL_ALT = (30, 35, 46)
GRID = (26, 31, 41)
BORDER = (48, 56, 72)
YELLOW = (242, 231, 0)
CYAN = (77, 196, 255)
GREEN = (0, 176, 107)
ORANGE = (246, 170, 0)
RED = (255, 75, 0)
WHITE = (255, 255, 255)
MUTED = (170, 179, 195)
DIM = (108, 118, 136)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

EVAL_META = {"!": ("GOOD MOVE", YELLOW, BG), "!!": ("BRILLIANT CATCH", GREEN, BG), "?": ("MISTAKE", RED, WHITE)}

LOOP_BEATS = ["DEV POST", "ECHO ACK", "QUESTION", "ANALYSIS", "ACTION", "ECHO DONE"]

MOVE_TEXT = {
    "move_plan": ("DEV  ·  POST TO GEMINI", "Propose a simple 555 blinker plan first:\npower input, key parts, blink rate, and board size.", YELLOW),
    "move_sch": ("DEV  ·  POST TO GEMINI", "Plan approved. Build the schematic first,\nrun strict ERC, and pause before PCB layout.", YELLOW),
    "move_retry": ("DEV  ·  POST TO GEMINI", "Bridge is running and EasyEDA is connected.\nPlease resume the schematic and run ERC.", YELLOW),
    "move_pcb": ("DEV  ·  POST TO GEMINI", "Build the 40 × 25 mm PCB, run DRC, and\nexport preview images — no EasyEDA UI.", YELLOW),
    "move_exp": ("DEV  ·  POST TO GEMINI", "Export Gerber, BOM, CPL, PDF, and 3D STEP.\nVerify all exported files.", YELLOW),
}


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 17, pad_x: int = 13, pad_y: int = 5) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * pad_x
    h = (bb[3] - bb[1]) + 2 * pad_y + 4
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


def draw_header(img: Image.Image, d: ImageDraw.ImageDraw, progress: float, chapter: str, beat_lbl: str, time_label: str, accent: tuple, eval_sym: str) -> None:
    d.rectangle([0, 0, W, 66], fill=(17, 19, 24, 232))
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))
    d.rectangle([34, 21, 42, 45], fill=accent + (255,))
    ax = draw_badge(d, 54, 17, chapter, PANEL_ALT, WHITE, size=15, pad_x=11, pad_y=4)
    if beat_lbl:
        ax = draw_badge(d, ax + 10, 17, beat_lbl, accent, WHITE if accent == RED else BG, size=15, pad_x=11, pad_y=4)
    d.text((ax + 14, 23), time_label, font=fnt(F_MONO_R, 17), fill=DIM + (255,))

    if eval_sym in EVAL_META:
        lbl, ebg, efg = EVAL_META[eval_sym]
        et = f"{eval_sym}  {lbl}"
        ef = fnt(F_MONO, 16)
        ew = int(d.textlength(et, font=ef)) + 28
        draw_badge(d, W - 160 - ew, 17, et, ebg, efg, size=16, pad_x=14, pad_y=4)

    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 92
    lh = int(logo.height * lw / logo.width)
    r, g, b, a = logo.split()
    a = a.point(lambda p: int(p * 0.58))
    img.alpha_composite(Image.merge("RGBA", (r, g, b, a)).resize((lw, lh), Image.Resampling.LANCZOS), (W - 36 - lw, 20))


def load_cutout(path: Path, target_h: int, active: bool, dim_factor: float = 0.45) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    scale = target_h / im.height
    im = im.resize((int(round(im.width * scale)), target_h), Image.Resampling.LANCZOS)
    if not active:
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b))
        rgb = ImageEnhance.Brightness(rgb).enhance(dim_factor)
        rgb = ImageEnhance.Color(rgb).enhance(0.50)
        r2, g2, b2 = rgb.split()
        im = Image.merge("RGBA", (r2, g2, b2, a))
    return im


def draw_sub_layer(canvas: Image.Image, speaker: str, beat_lbl: str, caption: str) -> None:
    d = ImageDraw.Draw(canvas)
    mina_on = (speaker == "MINA")
    hank_on = (speaker == "HANK")
    booth_dim = 0.48 if (mina_on or hank_on) else 0.28

    scrim = Image.new("RGBA", (W, 180), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for yy in range(180):
        sd.line([(0, yy), (W, yy)], fill=(17, 19, 24, int(190 * (yy / 180.0) ** 1.4)))
    canvas.alpha_composite(scrim, (0, H - 180))

    m_h = 282 if mina_on else 248
    h_h = 282 if hank_on else 248
    m_img = load_cutout(MINA_CUT, m_h, mina_on, booth_dim)
    h_img = load_cutout(HANK_CUT, h_h, hank_on, booth_dim)
    canvas.alpha_composite(m_img, (16, H - m_h + 10))
    canvas.alpha_composite(h_img, (W - h_img.width - 16, H - h_h + 10))

    if mina_on:
        draw_badge(d, 22, H - 42, "MINA · HOST", YELLOW, BG, size=13, pad_x=9, pad_y=3)
    elif hank_on:
        hb = d.textbbox((0, 0), "HANK · ANALYST", font=fnt(F_MONO, 13))
        draw_badge(d, W - 22 - ((hb[2] - hb[0]) + 18), H - 42, "HANK · ANALYST", CYAN, BG, size=13, pad_x=9, pad_y=3)

    if speaker in ("MINA", "DEV"):
        col = YELLOW
    elif beat_lbl == "ECHO ERROR":
        col = RED
    elif speaker == "ACTION":
        col = ORANGE
    else:
        col = CYAN
    lbl = "GEMINI" if speaker == "ECHO" else ("LIVE WORK" if speaker == "ACTION" else speaker)

    bx0, bx1 = 308, W - 308
    wrapped = textwrap.wrap(caption, width=64)
    tf = fnt(F_BOLD if len(wrapped) == 1 else F_REG, 27 if len(wrapped) == 1 else 24)
    lh = 33
    bh = max(84, len(wrapped) * lh + 32)
    by1 = H - 22
    by0 = by1 - bh

    d.rectangle([bx0, by0, bx1, by1], fill=(17, 19, 24, 244), outline=col if (mina_on or hank_on) else BORDER, width=2)
    d.rectangle([bx0, by0, bx0 + 8, by1], fill=col + (255,))
    lf = fnt(F_MONO, 18)
    lw = int(d.textlength(lbl, font=lf))
    d.text((bx0 + 26, by0 + (bh - 18) // 2 - 2), lbl, font=lf, fill=col + (255,))
    tx = bx0 + 26 + lw + 22
    ty = by0 + (bh - len(wrapped) * lh) // 2
    for ln in wrapped:
        d.text((tx, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh


def draw_main_bg(transparent_work: bool = False) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    if transparent_work:
        # Clear window inside MAIN_BOX for scaled live OBS (keeps LIVE clock inside main stage, well above MINA!)
        x0, y0, x1, y1 = MAIN_BOX
        d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
        d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=YELLOW + (255,), width=2)
    return img, d


def draw_board_content(img: Image.Image, d: ImageDraw.ImageDraw, board: str, eval_sym: str) -> None:
    x0, y0, x1, y1 = MAIN_BOX
    if board == "hook_3d":
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", MAIN_BOX, crop_top=72, pad=16)
        draw_badge(d, x0 + 24, y0 + 20, "555 LED BLINKER  ·  NO EASYEDA UI", YELLOW, BG, size=18)
    elif board in MOVE_TEXT:
        hdr, txt, col = MOVE_TEXT[board]
        bw, bh = 1340, 386
        mx0, my0 = (W - bw) // 2, 260
        d.rectangle([mx0, my0, mx0 + bw, my0 + bh], fill=PANEL + (255,), outline=col + (255,), width=4)
        d.rectangle([mx0, my0, mx0 + bw, my0 + 60], fill=PANEL_ALT + (255,))
        d.text((mx0 + 34, my0 + 18), f"▸  {hdr}  (summarized move)", font=fnt(F_MONO, 20), fill=col + (255,))
        if eval_sym in EVAL_META:
            _, ebg, efg = EVAL_META[eval_sym]
            draw_badge(d, mx0 + bw - 94, my0 + 12, eval_sym, ebg, efg, size=20, pad_x=15, pad_y=4)
        ty = my0 + 120
        for ln in txt.split("\n"):
            d.text((mx0 + 50, ty), ln, font=fnt(F_MONO, 32), fill=WHITE + (255,))
            ty += 58
        d.text((mx0 + 50, my0 + bh - 52), "Full verbatim prompt in shoot_log.md (GitHub repo)", font=fnt(F_MONO_R, 18), fill=DIM + (255,))
    elif board == "move_err":
        bw, bh = 1340, 404
        mx0, my0 = (W - bw) // 2, 250
        d.rectangle([mx0, my0, mx0 + bw, my0 + bh], fill=(42, 20, 17, 255), outline=RED + (255,), width=4)
        draw_badge(d, mx0 + 52, my0 + 48, "ECONNREFUSED  :3030", RED, WHITE, size=22, pad_x=18, pad_y=8)
        d.text((mx0 + 52, my0 + 142), "EasyEDA Pro bridge not running.", font=fnt(F_BOLD, 50), fill=WHITE + (255,))
        d.text((mx0 + 52, my0 + 230), "http://127.0.0.1:3030/mcp", font=fnt(F_MONO, 34), fill=ORANGE + (255,))
        d.text((mx0 + 52, my0 + 312), "Fix: launch start_easyeda_bridge.bat on Windows & retry.", font=fnt(F_REG, 26), fill=MUTED + (255,))
    elif board == "plan_spec":
        rows = [
            ("IC", "NE555P", "DIP-8 Timer · astable mode"),
            ("POWER", "5V DC Header", "J1 2-pin · tolerates up to 9 V"),
            ("BLINK", "~0.99 Hz", "53% duty  ·  0.54 s ON / 0.47 s OFF"),
            ("BOARD", "40 × 25 mm", "2-layer · GND pour · 4× M2.5 holes"),
        ]
        y = 148
        for tag, big, desc in rows:
            d.rectangle([240, y, W - 240, y + 138], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([240, y, 250, y + 138], fill=CYAN + (255,))
            d.text((290, y + 50), tag, font=fnt(F_MONO, 22), fill=CYAN + (255,))
            d.text((480, y + 32), big, font=fnt(F_BOLD, 50), fill=WHITE + (255,))
            d.text((940, y + 53), desc, font=fnt(F_REG, 25), fill=MUTED + (255,))
            y += 162
    elif board == "schematic":
        draw_badge(d, x0, y0, "STRICT ERC: 0 / 0 PASS", GREEN, BG, size=18, pad_x=14, pad_y=5)
        d.text((x0 + 300, y0 + 6), "NE555_LED_Blinker  ·  Schematic1 / P1  ·  9 official LCSC parts", font=fnt(F_MONO_R, 18), fill=MUTED + (255,))
        fit_crop(img, PREVIEW_DIR / "schematic.png", (x0, y0 + 44, x1, y1), crop_top=0, pad=10, bg=(255, 255, 255))
    elif board == "pcb_2d":
        d.text((x0, y0 + 2), "TOP  ·  GTL + Silkscreen (0 vias)", font=fnt(F_MONO, 18), fill=MUTED + (255,))
        d.text((982, y0 + 2), "BOTTOM  ·  GND Pour + Mirror-Fixed v1.0 Logo", font=fnt(F_MONO, 18), fill=GREEN + (255,))
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (x0, y0 + 36, 948, y1), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_bottom.png", (972, y0 + 36, x1, y1), crop_top=72, pad=10)
    elif board == "pcb_3d":
        d.text((x0, y0 + 2), "3D TOP ISOMETRIC  ·  C1 Polarity Fixed", font=fnt(F_MONO, 18), fill=GREEN + (255,))
        d.text((982, y0 + 2), "3D BOTTOM ISOMETRIC  ·  THT Leads & Silk", font=fnt(F_MONO, 18), fill=MUTED + (255,))
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (x0, y0 + 36, 948, y1), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_bottom.png", (972, y0 + 36, x1, y1), crop_top=72, pad=10)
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
            d.rectangle([240, y, W - 240, y + 118], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([240, y, 250, y + 118], fill=YELLOW + (255,))
            d.text((284, y + 42), tag, font=fnt(F_MONO, 22), fill=YELLOW + (255,))
            d.text((455, y + 40), name, font=fnt(F_MONO, 25), fill=WHITE + (255,))
            d.text((1170, y + 43), meta, font=fnt(F_REG, 22), fill=MUTED + (255,))
            y += 138
    elif board == "jlc":
        bx0, by0, bx1, by1 = 240, 148, W - 240, 804
        d.rectangle([bx0, by0, bx1, by1], fill=(22, 26, 36, 255), outline=YELLOW + (255,), width=4)
        draw_badge(d, bx0 + 78, by0 + 76, "SAMPLE SPONSOR SLOT", YELLOW, BG, size=22, pad_x=20, pad_y=8)
        draw_badge(d, bx0 + 412, by0 + 76, "#PR", PANEL, WHITE, size=22, pad_x=20, pad_y=8)
        d.text((bx0 + 78, by0 + 206), "JLCPCB", font=fnt(F_BOLD, 96), fill=WHITE + (255,))
        d.text((bx0 + 78, by0 + 336), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 44), fill=YELLOW + (255,))
        d.text((bx0 + 78, by0 + 424), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 29), fill=MUTED + (255,))
        d.text((bx0 + 78, by0 + 494), "Placeholder card previewing PR placement for the 2027 series.", font=fnt(F_MONO_R, 20), fill=DIM + (255,))
    elif board == "summary":
        stats = [("MATCH TIME", "26 min", WHITE), ("UI OPENED", "0 times", YELLOW), ("ERC / DRC", "0 / 0 PASS", GREEN)]
        sx = 240
        for lbl, val, vc in stats:
            d.rectangle([sx, 114, sx + 456, 270], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([sx, 114, sx + 456, 120], fill=vc + (255,))
            d.text((sx + 28, 142), lbl, font=fnt(F_MONO, 19), fill=DIM + (255,))
            d.text((sx + 28, 182), val, font=fnt(F_BOLD, 54), fill=vc + (255,))
            sx += 492
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (240, 304, 944, y1 - 12), crop_top=72, pad=10)
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (976, 304, W - 240, y1 - 12), crop_top=72, pad=10)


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
    x0, y0, x1, y1 = MAIN_BOX
    # Fit 16:9 OBS cleanly inside MAIN_BOX (1376x774 centered at x=272, y=82) — LIVE clock sits safely above MINA!
    vw, vh = 1376, 774
    vx = x0 + (x1 - x0 - vw) // 2
    fc = (
        f"color=c=#111318:s={W}x{H}:d={dur:.3f}:r={FPS}[base];"
        f"[0:v]setpts={pts_factor:.6f}*PTS,scale={vw}:{vh},fps={FPS}[obs];"
        f"[base][obs]overlay={vx}:{y0}[withobs];"
        f"[withobs][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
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

    data = json.loads((BUILD_DIR / "timeline_v7.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    seg_files: list[Path] = []

    for b in data["beats"]:
        bid, board = b["id"], b["board"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<11} ({dur:5.2f}s) [{board}/{b.get('beat','')}]")

        if board == "splash":
            encode_splash(VIDEO_DIR / b["image"], dur, out_mp4)
            seg_files.append(out_mp4)
            continue

        wav = VIDEO_DIR / b["wav"]
        spk = b["speaker"]
        blbl = b.get("beat", "")
        if spk in ("MINA", "DEV"):
            accent = YELLOW
        elif blbl == "ECHO ERROR":
            accent = RED
        elif spk == "ACTION":
            accent = ORANGE
        else:
            accent = CYAN

        p = CARDS_DIR / f"{bid}.png"
        if board == "work":
            canvas, d = draw_main_bg(transparent_work=True)
            draw_header(canvas, d, prog, b["chapter"], blbl, b["time_label"], accent, b.get("eval", ""))
            draw_sub_layer(canvas, spk, blbl, b["caption"])
            canvas.save(p)
            encode_work(b["pip"][0], b["pip"][1], p, wav, dur, out_mp4)
        else:
            canvas, d = draw_main_bg(transparent_work=False)
            draw_board_content(canvas, d, board, b.get("eval", ""))
            draw_header(canvas, d, prog, b["chapter"], blbl, b["time_label"], accent, b.get("eval", ""))
            draw_sub_layer(canvas, spk, blbl, b["caption"])
            canvas.save(p)
            encode_still(p, wav, dur, out_mp4)
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v7_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v7_final_en.mp4"
    srt_path = BUILD_DIR / "subtitles_v7_en.srt"

    print("Concatenating v7 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    print("Muxing soft SRT subtitles...")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text",
         "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English",
         str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v7 Final Template: {out_mp4}")


if __name__ == "__main__":
    main()
