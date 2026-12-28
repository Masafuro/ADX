#!/usr/bin/env python3
"""Render 555_LED v10: TRUE UNCUT CONTINUOUS TAPE (00:00 -> 27:42.5, zero seconds dropped!).
Alternates strictly in unbroken chronological order:
  - PLAY / FF : Full-bright sharp live Antigravity video (>> FAST-FORWARD xN  MM:SS -> MM:SS)
  - PAUSE     : Exact frozen frame (Option A: sharp darkened, NO blur) + floating ARLE.cc white-paper card
                (⏸ PAUSED  MM:SS) — then resumes from that EXACT same frame!
Reuses QA-verified build_v9 DEV audio (-19.7..-20.0 dB, 0 warnings).
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

VIDEO_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(VIDEO_DIR))
import build_v9_video as v9

V9_BUILD = VIDEO_DIR / "build_v9"
BUILD_DIR = VIDEO_DIR / "build_v10_uncut"
FRAMES_DIR = BUILD_DIR / "frames"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"

W, H = 1920, 1080
FPS = 30
INK = (18, 21, 28)
YELLOW = (242, 231, 0)
WHITE = (255, 255, 255)
PANEL_ALT = (37, 42, 53)


def mmss(sec: float) -> str:
    s = int(round(max(0.0, sec)))
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"


def extract_freeze_frame(ts: float, out_png: Path) -> Path:
    if not out_png.exists():
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{ts:.3f}", "-i", str(SRC_VIDEO),
            "-frames:v", "1", "-vf", f"scale={W}:{H}",
            str(out_png),
        ])
    return out_png


def make_subtle_ff_audio(out_wav: Path, dur: float) -> None:
    """Very quiet soft transition tick at FF start, clean silence during fast-forward."""
    expr = "0.035*sin(2*PI*660*t)*exp(-26*t)*between(t,0,0.16)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", f"aevalsrc='{expr}':s=48000:c=stereo",
        str(out_wav),
    ])


def draw_chrome(canvas: Image.Image, progress: float, left_badge: str, badge_bg: tuple, badge_fg: tuple, meta_txt: str, caption: str | None) -> None:
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 66], fill=INK + (238,))
    d.rectangle([0, 0, W, 4], fill=PANEL_ALT + (255,))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))

    ax = v9.draw_badge(d, 38, 17, left_badge, badge_bg, badge_fg, size=16, pad_x=13, pad_y=4)
    d.text((ax + 18, 23), meta_txt, font=v9.fnt(v9.F_MONO_R, 18), fill=WHITE + (255,))

    logo = Image.open(v9.LOGO_WHITE).convert("RGBA")
    lw = 100
    lh = int(logo.height * lw / logo.width)
    canvas.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 38 - lw, 20))

    if caption is not None:
        d.rectangle([0, H - 122, W, H], fill=INK + (242,))
        d.rectangle([0, H - 122, W, H - 120], fill=PANEL_ALT + (255,))
        wrapped = textwrap.wrap(caption, width=88)
        fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
        tf = v9.fnt(v9.F_REG, fsize_c)
        lh_t = fsize_c + 9
        ty = H - 120 + (120 - len(wrapped) * lh_t) // 2
        for ln in wrapped:
            tw = int(d.textlength(ln, font=tf))
            d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
            ty += lh_t


def build_pause_card(freeze_png: Path, b: dict, freeze_ts: float, progress: float, out_png: Path) -> None:
    """Option A: sharp darkened exact frozen frame (NO blur!) + floating ARLE.cc white-paper card."""
    bg = Image.open(freeze_png).convert("RGB")
    bg = ImageEnhance.Brightness(bg).enhance(0.58)  # Crisp darkened real frame, zero blur!
    bg = bg.convert("RGBA")
    # Gentle neutral scrim so white paper pops unmistakably
    scrim = Image.new("RGBA", (W, H), (18, 21, 28, 92))
    bg.alpha_composite(scrim)

    plate = b["plate"]
    if plate in ("note", "note_final"):
        full = v9.render_note(progress, b["tag"], b["num"], b["title"], b["sub"], b["caption"], is_final=(plate == "note_final"))
        card_box = (150, 126, W - 150, H - 178)
    elif plate in v9.DOCS:
        full = v9.render_letter(progress, b["tag"], plate, b["highlight"], b["caption"])
        card_box = (150, 126, W - 150, H - 178)
    else:
        full = v9.render_exhibit(progress, b)
        card_box = (150, 114, W - 150, H - 166)

    cropped = full.crop(card_box).convert("RGBA")
    scale = 0.87
    nw, nh = int(round(cropped.width * scale)), int(round(cropped.height * scale))
    card_r = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    px = (W - nw) // 2
    py = 66 + ((H - 122 - 66) - nh) // 2

    d = ImageDraw.Draw(bg)
    d.rectangle([px + 10, py + 12, px + nw + 10, py + nh + 12], fill=(0, 0, 0, 125))
    bg.alpha_composite(card_r, (px, py))
    d.rectangle([px - 1, py - 1, px + nw + 1, py + nh + 1], outline=(255, 255, 255, 50), width=1)

    draw_chrome(bg, progress, f"II  PAUSED  ·  {mmss(freeze_ts)}", PANEL_ALT, YELLOW, b["tag"], b["caption"])
    bg.convert("RGB").save(out_png)


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def encode_splash(img_path: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img_path),
         "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_pause(png_path: Path, audio_wav: Path, dur: float, out_mp4: Path) -> None:
    vf = f"scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.12):.2f}:d=0.12,format=yuv420p"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(png_path),
         "-i", str(audio_wav), "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])


def encode_ff(src_s: float, src_e: float, out_dur: float, progress: float, label: str, audio_wav: Path, caption: str | None, out_mp4: Path) -> None:
    src_len = max(0.5, src_e - src_s)
    speed_x = src_len / out_dur
    pts_factor = out_dur / src_len
    ov_png = CARDS_DIR / f"ff_{int(src_s)}_{int(src_e)}.png"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    badge = f">>  FAST-FORWARD  ×{speed_x:.0f}" if speed_x >= 1.5 else "▸  PLAYING  1×"
    draw_chrome(ov, progress, badge, YELLOW, INK, f"{mmss(src_s)} → {mmss(src_e)}   ·   {label}", caption)
    ov.save(ov_png)

    fc = (
        f"[0:v]setpts={pts_factor:.6f}*PTS,scale={W}:{H},fps={FPS},format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
    )
    run(["ffmpeg", "-y", "-v", "error",
         "-ss", f"{src_s:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
         "-loop", "1", "-t", f"{out_dur:.3f}", "-i", str(ov_png),
         "-i", str(audio_wav),
         "-filter_complex", fc, "-map", "[vout]", "-map", "2:a", "-t", f"{out_dur:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out_mp4)])


def main() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)

    v9_data = json.loads((V9_BUILD / "timeline_v9.json").read_text(encoding="utf-8"))
    bmap = {b["id"]: b for b in v9_data["beats"]}

    # STRICTLY CONTINUOUS UNCUT TIMELINE (0.0 -> 1662.0s, zero gaps, zero cuts!)
    plan = [
        ("splash", "S0"),
        ("ff", 0.0, 22.0, bmap["INTRO_1"]["duration"], "Session start — posting plan prompt", bmap["INTRO_1"]["wav"], bmap["INTRO_1"]["caption"]),
        ("pause", 22.0, "INTRO_2"),
        ("pause", 22.0, "N1_doc"),
        ("pause", 22.0, "N1_note"),
        ("ff", 22.0, 98.0, 2.8, "Gemini generates initial plan", None, None),
        ("pause", 98.0, "N2_doc"),
        ("pause", 98.0, "N2_note"),
        ("pause", 98.0, "N2_note2"),
        ("ff", 98.0, 205.0, 3.0, "Approving plan → hitting bridge error", None, None),
        ("pause", 205.0, "ERR_doc"),
        ("ff", 205.0, 632.0, 4.2, "Bridge launched → 6 min schematic & ERC", None, None),
        ("pause", 632.0, "SCH_img"),
        ("pause", 632.0, "N3_note"),
        ("ff", 632.0, 762.0, 2.6, "Reviewing schematic → posting PCB prompt", None, None),
        ("pause", 762.0, "N4_doc"),
        ("pause", 762.0, "N4_note"),
        ("ff", 762.0, 1332.0, bmap["PCB_work"]["duration"], "9 min PCB layout, DRC & 5 preview renders", bmap["PCB_work"]["wav"], bmap["PCB_work"]["caption"]),
        ("pause", 1332.0, "PCB_2d"),
        ("pause", 1332.0, "N5_note"),
        ("ff", 1332.0, 1562.0, 3.4, "Exporting & verifying manufacturing files", None, None),
        ("pause", 1562.0, "OUT_files"),
        ("pause", 1562.0, "N6_doc"),
        ("pause", 1562.0, "N6_note"),
        ("pause", 1562.0, "JLC_note"),
        ("ff", 1562.0, 1662.0, 3.0, "Final moments of the uncut 27m42s session", None, None),
        ("pause", 1662.0, "N7_note"),
        ("splash", "S9"),
    ]

    # Compute exact output timeline + SRT for continuous progress bar
    total_out = 0.0
    for item in plan:
        if item[0] == "splash":
            total_out += float(bmap[item[1]]["duration"])
        elif item[0] == "pause":
            total_out += float(bmap[item[2]]["duration"])
        else:
            total_out += float(item[3])

    def fmt_srt(s: float) -> str:
        ms = int(round(max(0.0, s) * 1000))
        h, ms = divmod(ms, 3_600_000)
        m, ms = divmod(ms, 60_000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    seg_files: list[Path] = []
    srt_entries = []
    srt_idx = 1
    cursor = 0.0
    qa_points = []

    for idx, item in enumerate(plan):
        kind = item[0]
        if kind == "splash":
            bid = item[1]
            b = bmap[bid]
            dur = float(b["duration"])
            out_mp4 = SEGS_DIR / f"{idx:02d}_{bid}.mp4"
            print(f"[{idx:02d}] SPLASH {bid} ({dur:.2f}s)")
            encode_splash(VIDEO_DIR / b["image"], dur, out_mp4)
            seg_files.append(out_mp4)
            cursor += dur
            continue

        if kind == "pause":
            _, fts, bid = item
            b = bmap[bid]
            dur = float(b["duration"])
            prog = (cursor + dur * 0.5) / total_out
            f_png = extract_freeze_frame(fts, FRAMES_DIR / f"f_{int(fts):04d}.png")
            c_png = CARDS_DIR / f"{idx:02d}_{bid}.png"
            out_mp4 = SEGS_DIR / f"{idx:02d}_{bid}.mp4"
            print(f"[{idx:02d}] PAUSE @{mmss(fts)}  {bid:<10} ({dur:5.2f}s)")
            build_pause_card(f_png, b, fts, prog, c_png)
            encode_pause(c_png, VIDEO_DIR / b["wav"], dur, out_mp4)
            srt_entries.append((srt_idx, cursor + 0.16, cursor + dur - 0.35, b["text"]))
            srt_idx += 1
            qa_points.append((bid, cursor + dur * 0.5))
            seg_files.append(out_mp4)
            cursor += dur
            continue

        # Fast-forward (uncut!)
        _, s, e, dur, lbl, wav_rel, cap = item
        prog = (cursor + dur * 0.5) / total_out
        if wav_rel is None:
            wav_path = BUILD_DIR / f"ff_{idx:02d}.wav"
            make_subtle_ff_audio(wav_path, dur)
        else:
            wav_path = VIDEO_DIR / wav_rel
            b_txt = bmap["INTRO_1"]["text"] if s == 0.0 else bmap["PCB_work"]["text"]
            srt_entries.append((srt_idx, cursor + 0.16, cursor + dur - 0.35, b_txt))
            srt_idx += 1
        out_mp4 = SEGS_DIR / f"{idx:02d}_ff_{int(s)}_{int(e)}.mp4"
        print(f"[{idx:02d}] FF {mmss(s)}->{mmss(e)} ({dur:4.2f}s, x{(e-s)/dur:.0f})  {lbl}")
        encode_ff(s, e, dur, prog, lbl, wav_path, cap, out_mp4)
        qa_points.append((f"ff_{int(s)}", cursor + dur * 0.5))
        seg_files.append(out_mp4)
        cursor += dur

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")
    srt_path = BUILD_DIR / "subtitles_v10_en.srt"
    srt_path.write_text("\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, a, b, t in srt_entries), encoding="utf-8")
    (BUILD_DIR / "qa_points.json").write_text(json.dumps({"total_duration": round(cursor, 3), "points": qa_points}, indent=2), encoding="utf-8")

    raw_cat = BUILD_DIR / "555_LED_v10_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v10_uncut_en.mp4"
    print(f"Concatenating {len(seg_files)} uncut segments ({cursor:.2f}s)...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English", str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v10 Uncut Continuous-Tape Output: {out_mp4}")


if __name__ == "__main__":
    main()
