#!/usr/bin/env python3
"""Render 555_LED v10: DEV Field Note Essay over crisp darkened LIVE Antigravity OBS footage.
Option A: NO blur — sharp darkened real session video synced to exact timestamps underneath
floating ARLE.cc white-paper cards (#FFFFFF / #12151C / #F2E700 fluorescent marker).
Reuses QA-verified build_v9 DEV audio (-19.7..-20.0 dB, 0 warnings).
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(VIDEO_DIR))
import build_v9_video as v9

V9_BUILD = VIDEO_DIR / "build_v9"
BUILD_DIR = VIDEO_DIR / "build_v10"
CARDS_DIR = BUILD_DIR / "overlays"
SEGS_DIR = BUILD_DIR / "segments"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"

W, H = 1920, 1080
FPS = 30

PAPER = (255, 255, 255)
SURFACE = (244, 245, 247)
BORDER = (216, 220, 227)
INK = (18, 21, 28)
INK_SEC = (63, 71, 84)
INK_MUTED = (91, 100, 114)
DIM_TEXT = (178, 185, 196)
YELLOW = (242, 231, 0)
WHITE = (255, 255, 255)

# Exact real MKV timestamp ranges (seconds from 08:11:46 = 0.0) for each beat!
TIME_RANGES = {
    "INTRO_1":   (1545.0, 1565.0),  # 3D render open in IDE
    "INTRO_2":   (5.0, 25.0),       # start of session
    "N1_doc":    (12.0, 35.0),      # 08:12 DEV prompt
    "N1_note":   (30.0, 65.0),      # waiting for plan
    "N2_doc":    (88.0, 120.0),     # 08:13 Gemini plan reply
    "N2_note":   (96.0, 140.0),     # reviewing plan
    "N2_note2":  (135.0, 165.0),    # approving plan
    "ERR_doc":   (190.0, 230.0),    # 08:15 bridge error
    "SCH_img":   (615.0, 665.0),    # 08:22 schematic done
    "N3_note":   (645.0, 700.0),    # reviewing schematic
    "N4_doc":    (748.0, 780.0),    # 08:24 PCB prompt
    "N4_note":   (765.0, 815.0),    # PCB started
    "PCB_work":  (780.0, 1320.0),   # 9 min full un-dimmed live OBS!
    "PCB_2d":    (1320.0, 1365.0),  # 08:33 PCB done
    "N5_note":   (1340.0, 1410.0),  # reviewing PCB
    "OUT_files": (1548.0, 1575.0),  # 08:37 output files
    "N6_doc":    (1555.0, 1595.0),  # self-checks summary
    "N6_note":   (1570.0, 1610.0),  # reflecting on fixes
    "JLC_note":  (1585.0, 1615.0),  # end of export
    "N7_note":   (1640.0, 1660.0),  # closing shot (schematic open in IDE)
}


def transparent_chrome(progress: float, tag: str, caption: str, scrim_alpha: int = 112) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Transparent 1920x1080 overlay with crisp dark scrim (no blur!) + top nameplate + bottom subtitle."""
    img = Image.new("RGBA", (W, H), (18, 21, 28, scrim_alpha))
    d = ImageDraw.Draw(img)

    # Top industrial nameplate bar
    d.rectangle([0, 0, W, 66], fill=INK + (242,))
    d.rectangle([0, 0, W, 4], fill=(37, 42, 53, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))
    d.rectangle([42, 27, 54, 39], fill=YELLOW + (255,))
    d.text((70, 22), tag, font=v9.fnt(v9.F_MONO, 19), fill=WHITE + (255,))
    logo = Image.open(v9.LOGO_WHITE).convert("RGBA")
    lw = 104
    lh = int(logo.height * lw / logo.width)
    img.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 42 - lw, 19))

    # Bottom subtitle bar
    d.rectangle([0, H - 122, W, H], fill=INK + (244,))
    d.rectangle([0, H - 122, W, H - 120], fill=(37, 42, 53, 255))
    wrapped = textwrap.wrap(caption, width=88)
    fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
    tf = v9.fnt(v9.F_REG, fsize_c)
    lh_t = fsize_c + 9
    ty = H - 120 + (120 - len(wrapped) * lh_t) // 2
    for ln in wrapped:
        tw = int(d.textlength(ln, font=tf))
        d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh_t
    return img, d


def build_floating_overlay(b: dict, progress: float) -> Image.Image:
    plate = b["plate"]
    # Render v9's spotless card onto a temp canvas, then crop strictly the card rectangle & float it over LIVE OBS!
    if plate in ("note", "note_final"):
        full = v9.render_note(progress, b["tag"], b["num"], b["title"], b["sub"], b["caption"], is_final=(plate == "note_final"))
        card_box = (150, 126, W - 150, H - 178)
    elif plate in v9.DOCS:
        full = v9.render_letter(progress, b["tag"], plate, b["highlight"], b["caption"])
        card_box = (150, 126, W - 150, H - 178)
    else:
        full = v9.render_exhibit(progress, b)
        card_box = (150, 114, W - 150, H - 166)

    # Scale card slightly (88%) so generous crisp Antigravity video margins breathe all around!
    cropped = full.crop(card_box).convert("RGBA")
    scale = 0.88
    nw, nh = int(round(cropped.width * scale)), int(round(cropped.height * scale))
    card_r = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    # Subtle crisp opacity (96%) so card reads effortlessly while feeling grounded on the live screen
    px = (W - nw) // 2
    py = 66 + ((H - 122 - 66) - nh) // 2

    ov, d = transparent_chrome(progress, b["tag"], b["caption"], scrim_alpha=118)
    # Soft elevation shadow
    d.rectangle([px + 10, py + 12, px + nw + 10, py + nh + 12], fill=(0, 0, 0, 120))
    ov.alpha_composite(card_r, (px, py))
    # Tiny crisp 1px outer frame separating floating paper from dark IDE
    d.rectangle([px - 1, py - 1, px + nw + 1, py + nh + 1], outline=(255, 255, 255, 45), width=1)
    return ov


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads((V9_BUILD / "timeline_v9.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    seg_files = []

    for b in data["beats"]:
        bid, plate = b["id"], b["plate"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<10} ({dur:5.2f}s) [{plate}]")

        if plate == "splash":
            vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(VIDEO_DIR / b["image"]),
                 "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])
            seg_files.append(out_mp4)
            continue

        ps, pe = TIME_RANGES[bid]
        src_len = max(1.0, pe - ps)
        pts_factor = dur / src_len
        p = CARDS_DIR / f"{bid}.png"

        if plate == "obs_clip":
            # Full bright LIVE Antigravity proof shot (minimal scrim = 0)!
            ov, _ = transparent_chrome(prog, b["tag"], b["caption"], scrim_alpha=0)
            ov.save(p)
            fc = (
                f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
                f"[bg][1:v]overlay=0:0:format=auto,"
                f"fade=t=in:st=0:d=0.18,fade=t=out:st={max(0.0, dur-0.16):.2f}:d=0.16,format=yuv420p[vout]"
            )
        else:
            # Option A: SHARP darkened real Antigravity video (zero blur!) behind floating white-paper card!
            ov = build_floating_overlay(b, prog)
            ov.save(p)
            fc = (
                f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},eq=brightness=-0.10:contrast=0.96,format=rgba[bg];"
                f"[bg][1:v]overlay=0:0:format=auto,"
                f"fade=t=in:st=0:d=0.18,fade=t=out:st={max(0.0, dur-0.16):.2f}:d=0.16,format=yuv420p[vout]"
            )

        run(["ffmpeg", "-y", "-v", "error",
             "-ss", f"{ps:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
             "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p),
             "-i", str(VIDEO_DIR / b["wav"]),
             "-filter_complex", fc, "-map", "[vout]", "-map", "2:a", "-t", f"{dur:.3f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out_mp4)])
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")
    raw_cat = BUILD_DIR / "555_LED_v10_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v10_livebg_en.mp4"
    srt_path = V9_BUILD / "subtitles_v9_en.srt"

    print("Concatenating v10 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English", str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v10 Live-Background Essay: {out_mp4}")


if __name__ == "__main__":
    main()
