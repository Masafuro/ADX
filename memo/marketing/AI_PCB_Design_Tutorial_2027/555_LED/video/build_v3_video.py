#!/usr/bin/env python3
"""Render 555_LED v3: One-Focal-Point Fullscreen Cutaway Format (Z-axis temporal multiplexing).
Alternates cleanly between:
  1. Fullscreen Center Dialogue (DEV / GEMINI)
  2. Fullscreen Live OBS Fast-Forward
  3. Fullscreen Hero Artifact (schematic / PCB / 3D / files / JLCPCB sample / summary)
Reuses the QA-verified build_v2 audio track (DEV + ECHO, ±0.4 dB leveled).
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
V2_BUILD = VIDEO_DIR / "build_v2"
BUILD_DIR = VIDEO_DIR / "build_v3"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")

W, H = 1920, 1080
FPS = 30

# ARLE.cc + CUD v4 palette
BG = (17, 19, 24)        # #111318
PANEL = (24, 28, 36)     # #181C24
GRID = (26, 31, 41)
BORDER = (48, 56, 72)
YELLOW = (242, 231, 0)   # #F2E700 DEV
CYAN = (77, 196, 255)    # #4DC4FF Gemini
GREEN = (0, 176, 107)    # #00B06B PASS
ORANGE = (246, 170, 0)   # #F6AA00
RED = (255, 75, 0)       # #FF4B00 ERROR
WHITE = (255, 255, 255)
MUTED = (165, 174, 190)
DIM = (110, 120, 138)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_bg(progress: float, chapter: str, time_label: str, accent: tuple = YELLOW) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID + (255,), width=1)
    # Ultra-thin 4px top progress bar (replaces cluttered sidebar!)
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    pw = max(6, int(W * max(0.0, min(1.0, progress))))
    d.rectangle([0, 0, pw, 4], fill=YELLOW + (255,))
    # Minimal corner eyebrow (whisper-quiet!)
    draw_tiny_meta(img, d, chapter, time_label, accent)
    return img, d


def draw_tiny_meta(img: Image.Image, d: ImageDraw.ImageDraw, chapter: str, time_label: str, accent: tuple) -> None:
    d.rectangle([48, 30, 56, 52], fill=accent + (255,))
    d.text((68, 29), f"{chapter}   ·   {time_label}", font=fnt(F_MONO_R, 19), fill=DIM + (255,))
    # Tiny ARLE.cc watermark top-right
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 96
    lh = int(logo.height * lw / logo.width)
    # Soften alpha slightly so it never competes with the focal point
    r, g, b, a = logo.split()
    a = a.point(lambda p: int(p * 0.55))
    logo = Image.merge("RGBA", (r, g, b, a)).resize((lw, lh), Image.Resampling.LANCZOS)
    img.alpha_composite(logo, (W - 48 - lw, 26))


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 20, pad_x: int = 16, pad_y: int = 8) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * pad_x, th + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def fit_paste(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], pad: int = 12, bg: tuple = (26, 28, 33), border: tuple | None = BORDER) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src).convert("RGBA")
    scale = min((bw - 2 * pad) / im.width, (bh - 2 * pad) / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))
    if border is not None:
        d.rectangle([x0, y0, x1, y1], outline=border + (255,), width=2)


def draw_bottom_line(d: ImageDraw.ImageDraw, speaker: str, line: str) -> None:
    """Whisper-clean floating single-line anchor right below a hero artifact (no eye-jump!)."""
    col = YELLOW if speaker == "DEV" else CYAN
    lbl = "DEV" if speaker == "DEV" else "GEMINI"
    text = f"\"{line}\""
    tf = fnt(F_BOLD, 28)
    lf = fnt(F_MONO, 22)
    lbb = d.textbbox((0, 0), lbl, font=lf)
    tbb = d.textbbox((0, 0), text, font=tf)
    lw = lbb[2] - lbb[0]
    tw = tbb[2] - tbb[0]
    total_w = lw + 28 + tw + 68
    x0 = (W - total_w) // 2
    x1 = x0 + total_w
    y0, y1 = H - 102, H - 34
    d.rectangle([x0, y0, x1, y1], fill=(17, 19, 24, 232), outline=BORDER + (255,), width=2)
    d.rectangle([x0, y0, x0 + 8, y1], fill=col + (255,))
    d.text((x0 + 28, y0 + 20), lbl, font=lf, fill=col + (255,))
    d.text((x0 + 28 + lw + 28, y0 + 16), text, font=tf, fill=WHITE + (255,))


def card_dialogue(progress: float, chapter: str, time_label: str, speaker: str, line: str, sub: str = "") -> Image.Image:
    col = YELLOW if speaker == "DEV" else CYAN
    lbl = "DEV" if speaker == "DEV" else "GEMINI"
    img, d = draw_bg(progress, chapter, time_label, col)

    # Dead-center massive focus!
    lf = fnt(F_MONO, 30)
    lbb = d.textbbox((0, 0), lbl, font=lf)
    lw = lbb[2] - lbb[0]
    # Center speaker badge
    bx = (W - (lw + 44)) // 2
    draw_badge(d, bx, 358, lbl, col, BG, size=28, pad_x=22, pad_y=10)

    # Wrapped massive line
    wrapped = textwrap.wrap(f"“{line}”", width=34)
    qf = fnt(F_BOLD, 64)
    line_h = 84
    ty = 468 if len(wrapped) == 1 else (442 if len(wrapped) == 2 else 412)
    for ln in wrapped:
        bb = d.textbbox((0, 0), ln, font=qf)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, ty), ln, font=qf, fill=WHITE + (255,))
        ty += line_h

    if sub:
        sf = fnt(F_MONO_R, 21)
        sbb = d.textbbox((0, 0), sub, font=sf)
        d.text(((W - (sbb[2] - sbb[0])) // 2, ty + 28), sub, font=sf, fill=DIM + (255,))

    return img


def card_work_overlay(progress: float, chapter: str, time_label: str, title: str, sub: str) -> Image.Image:
    """Transparent fullscreen overlay over REAL 1920x1080 fast-forwarded OBS footage."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Very subtle top & bottom scrim so text is razor-sharp while OBS stays huge and visible!
    d.rectangle([0, 0, W, 86], fill=(17, 19, 24, 185))
    d.rectangle([0, 0, W, 4], fill=(32, 37, 48, 255))
    d.rectangle([0, 0, max(6, int(W * progress)), 4], fill=YELLOW + (255,))
    draw_badge(d, 40, 22, "FAST-FORWARD OBS", YELLOW, BG, size=18, pad_x=14, pad_y=6)
    d.text((290, 27), f"{chapter}   ·   {time_label}", font=fnt(F_MONO, 22), fill=WHITE + (255,))

    # Bottom minimal floating label bar (keeps whole IDE clearly visible!)
    bw, bh = 1040, 96
    bx0, by0 = (W - bw) // 2, H - 132
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(17, 19, 24, 232), outline=YELLOW + (255,), width=2)
    tf = fnt(F_BOLD, 30)
    sf = fnt(F_MONO_R, 19)
    tb = d.textbbox((0, 0), title, font=tf)
    sb = d.textbbox((0, 0), sub, font=sf)
    d.text(((W - (tb[2] - tb[0])) // 2, by0 + 16), title, font=tf, fill=WHITE + (255,))
    d.text(((W - (sb[2] - sb[0])) // 2, by0 + 58), sub, font=sf, fill=MUTED + (255,))
    return img


def card_artifact_image(progress: float, chapter: str, time_label: str, img_path: Path, badge_text: str, badge_col: tuple, speaker: str, line: str, bg_mat: tuple = (26, 28, 33), border: tuple = BORDER) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, badge_col)
    fit_paste(img, img_path, (96, 86, W - 96, H - 128), pad=14, bg=bg_mat, border=border)
    if badge_text:
        draw_badge(d, 118, 108, badge_text, badge_col, BG if badge_col != RED else WHITE, size=20, pad_x=16, pad_y=8)
    draw_bottom_line(d, speaker, line)
    return img


def card_spec(progress: float, chapter: str, time_label: str, speaker: str, line: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, GREEN)
    draw_badge(d, 180, 128, "PROPOSED PLAN  ·  MATH OK", GREEN, BG, size=22, pad_x=18, pad_y=8)
    rows = [
        ("IC", "NE555P", "DIP-8 Timer · astable mode"),
        ("POWER", "5V DC Header", "J1 2-pin · tolerates up to 9 V"),
        ("BLINK", "~0.99 Hz", "53% duty  ·  0.54 s ON / 0.47 s OFF"),
        ("BOARD", "40 × 25 mm", "2-layer · bottom GND pour · 4× M2.5"),
    ]
    y = 228
    for tag, big, desc in rows:
        d.rectangle([180, y, W - 180, y + 136], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([180, y, 190, y + 136], fill=CYAN + (255,))
        d.text((230, y + 48), tag, font=fnt(F_MONO, 24), fill=CYAN + (255,))
        d.text((430, y + 26), big, font=fnt(F_BOLD, 54), fill=WHITE + (255,))
        d.text((920, y + 52), desc, font=fnt(F_REG, 27), fill=MUTED + (255,))
        y += 160
    draw_bottom_line(d, speaker, line)
    return img


def card_error(progress: float, chapter: str, time_label: str, speaker: str, line: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, RED)
    bx0, by0, bx1, by1 = 220, 210, W - 220, 770
    d.rectangle([bx0, by0, bx1, by1], fill=(38, 20, 17, 255), outline=RED + (255,), width=4)
    draw_badge(d, bx0 + 64, by0 + 64, "ECONNREFUSED  :3030", RED, WHITE, size=24, pad_x=20, pad_y=10)
    d.text((bx0 + 64, by0 + 168), "EasyEDA Pro bridge not running.", font=fnt(F_BOLD, 58), fill=WHITE + (255,))
    d.text((bx0 + 64, by0 + 276), "http://127.0.0.1:3030/mcp", font=fnt(F_MONO, 40), fill=ORANGE + (255,))
    d.text((bx0 + 64, by0 + 368), "Fix: start start_easyeda_bridge.bat on Windows & retry.", font=fnt(F_REG, 30), fill=MUTED + (255,))
    draw_bottom_line(d, speaker, line)
    return img


def card_files(progress: float, chapter: str, time_label: str, speaker: str, line: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, GREEN)
    draw_badge(d, 180, 120, "MANUFACTURING PACKAGE VERIFIED", GREEN, BG, size=22, pad_x=18, pad_y=8)
    files = [
        ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 files + drills"),
        ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 LCSC parts (UTF-8)"),
        ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coords"),
        ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB ISO-10303-21"),
        ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + Gerber/3D review"),
    ]
    y = 216
    for tag, name, meta in files:
        d.rectangle([180, y, W - 180, y + 114], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([180, y, 190, y + 114], fill=YELLOW + (255,))
        d.text((226, y + 38), tag, font=fnt(F_MONO, 25), fill=YELLOW + (255,))
        d.text((410, y + 36), name, font=fnt(F_MONO, 28), fill=WHITE + (255,))
        d.text((1200, y + 40), meta, font=fnt(F_REG, 24), fill=MUTED + (255,))
        y += 134
    draw_bottom_line(d, speaker, line)
    return img


def card_jlc(progress: float, chapter: str, time_label: str, speaker: str, line: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, YELLOW)
    bx0, by0, bx1, by1 = 180, 175, W - 180, 815
    d.rectangle([bx0, by0, bx1, by1], fill=(22, 26, 36, 255), outline=YELLOW + (255,), width=4)
    draw_badge(d, bx0 + 80, by0 + 78, "SAMPLE SPONSOR SLOT", YELLOW, BG, size=24, pad_x=22, pad_y=10)
    draw_badge(d, bx0 + 448, by0 + 78, "#PR", PANEL, WHITE, size=24, pad_x=22, pad_y=10)
    d.text((bx0 + 80, by0 + 206), "JLCPCB", font=fnt(F_BOLD, 98), fill=WHITE + (255,))
    d.text((bx0 + 80, by0 + 340), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 48), fill=YELLOW + (255,))
    d.text((bx0 + 80, by0 + 432), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 32), fill=MUTED + (255,))
    d.text((bx0 + 80, by0 + 506), "Placeholder card previewing PR placement for the 2027 tutorial series.", font=fnt(F_MONO_R, 22), fill=DIM + (255,))
    draw_bottom_line(d, speaker, line)
    return img


def card_summary(progress: float, chapter: str, time_label: str, speaker: str, line: str) -> Image.Image:
    img, d = draw_bg(progress, chapter, time_label, GREEN)
    stats = [("TOTAL TIME", "26 min", WHITE), ("EASYEDA UI OPENED", "0 times", YELLOW), ("ERC / DRC", "0 / 0 PASS", GREEN)]
    sx = 120
    for lbl, val, vc in stats:
        d.rectangle([sx, 118, sx + 528, 300], fill=PANEL + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx, 118, sx + 528, 124], fill=vc + (255,))
        d.text((sx + 34, 152), lbl, font=fnt(F_MONO, 21), fill=DIM + (255,))
        d.text((sx + 34, 198), val, font=fnt(F_BOLD, 62), fill=vc + (255,))
        sx += 576
    fit_paste(img, PREVIEW_DIR / "pcb_top.png", (120, 342, 936, 868), pad=14, bg=(26, 28, 33), border=BORDER)
    fit_paste(img, PREVIEW_DIR / "pcb_3d_top.png", (984, 342, W - 120, 868), pad=14, bg=(26, 28, 33), border=BORDER)
    d.text((126, 886), "FULL VERBATIM LOGS:  github.com/Masafuro/AI-PCB-Design-Tutorial-2027   ·   NEXT: AT16 UNO", font=fnt(F_MONO_R, 20), fill=DIM + (255,))
    draw_bottom_line(d, speaker, line)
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


def encode_still(png_path: Path, audio_wav: Path, dur: float, out_mp4: Path, ken_burns: bool = False) -> None:
    if ken_burns:
        n_frames = max(1, int(round(dur * FPS)))
        vf = (
            f"scale=2112:1188,"
            f"zoompan=z='min(1.06,1.0+0.06*on/{n_frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s={W}x{H}:fps={FPS},"
            f"fade=t=in:st=0:d=0.18,fade=t=out:st={max(0.0, dur-0.16):.2f}:d=0.16,format=yuv420p"
        )
    else:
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


def encode_dual_still(p1: Path, p2: Path, t_split: float, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    fc = (
        f"[0:v]scale={W}:{H},fps={FPS},format=rgba[a];"
        f"[1:v]scale={W}:{H},fps={FPS},format=rgba[b];"
        f"[a][b]overlay=0:0:enable='gte(t,{t_split:.3f})',"
        f"fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.12):.2f}:d=0.12,format=yuv420p[vout]"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p1),
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p2),
        "-i", str(audio_wav),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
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

    data = json.loads((V2_BUILD / "timeline_v2.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    beats = data["beats"]
    seg_files: list[Path] = []

    for b in beats:
        bid = b["id"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        ch = b["chapter"]
        tl = b["time_label"]
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<12} ({dur:5.2f}s) [{b['type']}]")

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

        spk = b["speaker"]
        cap = b["caption"]

        # One focal point per shot! Alternate cleanly: Dialogue ↔ Work ↔ Hero Artifact
        if bid == "S1_dev":
            p = CARDS_DIR / f"{bid}.png"
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "pcb_3d_top.png", "555 LED BLINKER  ·  NO EASYEDA UI", YELLOW, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4, ken_burns=True)
        elif bid == "L1_4_echo":
            p = CARDS_DIR / f"{bid}.png"
            card_spec(prog, ch, tl, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif bid == "L2_1_echo":
            p = CARDS_DIR / f"{bid}.png"
            card_error(prog, ch, tl, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif bid == "L3_2_echo":
            p = CARDS_DIR / f"{bid}.png"
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "schematic.png", "STRICT ERC: 0 / 0 PASS", GREEN, spk, cap, bg_mat=(255, 255, 255)).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif bid == "L4_3_echo":
            p1 = CARDS_DIR / f"{bid}_top.png"
            p2 = CARDS_DIR / f"{bid}_bot.png"
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "pcb_top.png", "PCB TOP  ·  0 VIAS  ·  DRC PASS", GREEN, spk, cap).save(p1)
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "pcb_bottom.png", "PCB BOTTOM  ·  LOGO MIRROR FIXED", GREEN, spk, cap).save(p2)
            encode_dual_still(p1, p2, dur * 0.54, wav, dur, out_mp4)
        elif bid == "L4_4_dev":
            p1 = CARDS_DIR / f"{bid}_3dt.png"
            p2 = CARDS_DIR / f"{bid}_3db.png"
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "pcb_3d_top.png", "3D TOP  ·  IMAGE REVIEW OK", GREEN, spk, cap).save(p1)
            card_artifact_image(prog, ch, tl, PREVIEW_DIR / "pcb_3d_bottom.png", "3D BOTTOM  ·  NO UI OPENED", GREEN, spk, cap).save(p2)
            encode_dual_still(p1, p2, dur * 0.62, wav, dur, out_mp4)
        elif bid == "L5_4_echo":
            p = CARDS_DIR / f"{bid}.png"
            card_files(prog, ch, tl, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif bid == "L5_5_dev":
            p = CARDS_DIR / f"{bid}.png"
            card_jlc(prog, ch, tl, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4)
        elif bid == "S8_dev":
            p = CARDS_DIR / f"{bid}.png"
            card_summary(prog, ch, tl, spk, cap).save(p)
            encode_still(p, wav, dur, out_mp4)
        else:
            # Pure dead-center dialogue card!
            sub_hint = "Full verbatim logs in repo" if bid == "L1_1_dev" else ""
            p = CARDS_DIR / f"{bid}.png"
            card_dialogue(prog, ch, tl, spk, cap, sub=sub_hint).save(p)
            encode_still(p, wav, dur, out_mp4)

        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v3_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v3_en.mp4"
    srt_path = V2_BUILD / "subtitles_v2_en.srt"

    print("Concatenating v3 segments...")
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
    print(f"\nDONE! v3 Output: {out_mp4}")


if __name__ == "__main__":
    main()
