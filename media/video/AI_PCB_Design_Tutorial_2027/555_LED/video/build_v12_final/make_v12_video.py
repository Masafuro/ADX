#!/usr/bin/env python3
"""Assemble 555_LED v12 final: v11 (no sponsor) + opening GitHub Gist transcript card
spliced cleanly right after 02_INTRO_2.mp4 with zero re-encoding of existing 27 segments.
Also updates EN & JA SRT subtitles (20 cues each).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

OUT_DIR = Path(__file__).resolve().parent
VIDEO_DIR = OUT_DIR.parent
V10_DIR = VIDEO_DIR / "build_v10_uncut"
V11_DIR = VIDEO_DIR / "build_v11_final"
SEGS_DIR = V10_DIR / "segments"

sys.path.insert(0, str(VIDEO_DIR))
import build_v9_video as v9
import build_v10_uncut as v10

W, H = 1920, 1080
FPS = 30
GIST_URL = "gist.github.com/Masafuro/57bd3bdc8f121280ea738b23f9e343b1"
TAG = "BEFORE WE START  ·  FULL TRANSCRIPT"


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip())


def parse_srt(path: Path) -> list[tuple[int, float, float, str]]:
    def to_sec(ts: str) -> float:
        h, m, rest = ts.split(":")
        s, ms = rest.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

    blocks = [b.strip() for b in path.read_text(encoding="utf-8").strip().split("\n\n") if b.strip()]
    out = []
    for b in blocks:
        lines = b.splitlines()
        idx = int(lines[0].strip())
        a, z = [x.strip() for x in lines[1].split("-->")]
        txt = "\n".join(lines[2:])
        out.append((idx, to_sec(a), to_sec(z), txt))
    return out


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def build_gist_card(freeze_png: Path, caption: str, progress: float, out_png: Path) -> None:
    """Option A sharp darkened frozen frame + floating ARLE.cc white-paper card."""
    bg = Image.open(freeze_png).convert("RGB")
    bg = ImageEnhance.Brightness(bg).enhance(0.58).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (18, 21, 28, 92)))

    # Build ARLE.cc white-paper card matching v9 proportions (scaled 0.87 into active area)
    card_w, card_h = 1620, 776
    card = Image.new("RGBA", (card_w, card_h), v9.PAPER + (255,))
    cd = ImageDraw.Draw(card)
    cd.rectangle([0, 0, card_w - 1, card_h - 1], outline=v9.BORDER_S + (255,), width=2)
    cd.rectangle([0, 0, card_w, 12], fill=v9.INK + (255,))
    cd.rectangle([0, 0, 260, 12], fill=v9.YELLOW + (255,))

    # Top kicker badge
    ax = v9.draw_badge(cd, 96, 84, "TRANSCRIPT NOTE", v9.YELLOW, v9.INK, size=20, pad_x=16, pad_y=6)
    cd.text((ax + 24, 91), "EXCERPTS ON SCREEN  ·  VERBATIM LOG ONLINE", font=v9.fnt(v9.F_MONO, 21), fill=v9.INK_MUTED + (255,))

    # Headline
    cd.text((96, 178), "Full Verbatim Prompts & Replies", font=v9.fnt(v9.F_BOLD, 64), fill=v9.INK + (255,))
    cd.text((96, 266), "Are on GitHub Gist", font=v9.fnt(v9.F_BOLD, 64), fill=v9.INK + (255,))

    # Fluorescent divider
    cd.rectangle([96, 368, 96 + 1428, 372], fill=v9.BORDER + (255,))
    cd.rectangle([96, 368, 96 + 220, 372], fill=v9.YELLOW + (255,))

    # Body bullets
    body_f = v9.fnt(v9.F_REG, 32)
    cd.text((96, 412), "This video pauses only for key excerpts and my 7 field notes.", font=body_f, fill=v9.INK_SEC + (255,))
    cd.text((96, 464), "Every complete prompt and Gemini reply is linked in the description:", font=body_f, fill=v9.INK_SEC + (255,))

    # Highlighted monospace URL strip
    bx0, by0, bx1, by1 = 96, 548, card_w - 96, 650
    cd.rectangle([bx0, by0, bx1, by1], fill=v9.INK + (255,))
    cd.rectangle([bx0, by0, bx0 + 12, by1], fill=v9.YELLOW + (255,))
    url_f = v9.fnt(v9.F_MONO, 30)
    uw = int(cd.textlength(GIST_URL, font=url_f))
    while uw > (bx1 - bx0 - 80) and url_f.size > 20:
        url_f = v9.fnt(v9.F_MONO, url_f.size - 1)
        uw = int(cd.textlength(GIST_URL, font=url_f))
    cd.text((bx0 + 42, by0 + (by1 - by0 - url_f.size) // 2 - 3), GIST_URL, font=url_f, fill=v9.YELLOW + (255,))

    # Footnote inside card
    cd.text((96, 686), "LOCAL WORKSPACE PATHS REDACTED  ·  ALL PROMPT & REPLY TEXT VERBATIM  ·  PUBLIC GIST", font=v9.fnt(v9.F_MONO_R, 18), fill=v9.INK_MUTED + (255,))

    scale = 0.87
    nw, nh = int(round(card_w * scale)), int(round(card_h * scale))
    card_r = card.resize((nw, nh), Image.Resampling.LANCZOS)
    px = (W - nw) // 2
    py = 66 + ((H - 122 - 66) - nh) // 2

    d = ImageDraw.Draw(bg)
    d.rectangle([px + 10, py + 12, px + nw + 10, py + nh + 12], fill=(0, 0, 0, 125))
    bg.alpha_composite(card_r, (px, py))
    d.rectangle([px - 1, py - 1, px + nw + 1, py + nh + 1], outline=(255, 255, 255, 50), width=1)

    v10.draw_chrome(bg, progress, "II  PAUSED  ·  00:22", v10.PANEL_ALT, v10.YELLOW, TAG, caption)
    bg.convert("RGB").save(out_png)


def main() -> None:
    meta = json.loads((OUT_DIR / "gist_intro_meta.json").read_text(encoding="utf-8"))
    wav = OUT_DIR / "gist_intro.wav"
    dur = probe_duration(wav)

    # Opening timeline offset up to end of 02_INTRO_2.mp4
    t_s0 = probe_duration(SEGS_DIR / "00_S0.mp4")
    t_ff0 = probe_duration(SEGS_DIR / "01_ff_0_22.mp4")
    t_intro2 = probe_duration(SEGS_DIR / "02_INTRO_2.mp4")
    insert_at = t_s0 + t_ff0 + t_intro2
    v11_total = probe_duration(V11_DIR / "555_LED_v11_final_en.mp4")
    total_v12 = v11_total + dur
    prog = (insert_at + dur * 0.5) / total_v12

    card_png = OUT_DIR / "02b_GIST_intro.png"
    seg_mp4 = OUT_DIR / "02b_GIST_intro.mp4"
    build_gist_card(V10_DIR / "frames" / "f_0022.png", meta["text_en"], prog, card_png)
    v10.encode_pause(card_png, wav, dur, seg_mp4)
    actual_seg_dur = probe_duration(seg_mp4)
    print(f"[seg] 02b_GIST_intro.mp4 = {actual_seg_dur:.3f}s (insert_at={insert_at:.3f}s, total_v12≈{v11_total + actual_seg_dur:.3f}s)")

    # Build concat list: all 27 v11 segments with 02b_GIST_intro inserted right after 02_INTRO_2
    all_v10 = [ln.strip() for ln in (SEGS_DIR / "concat.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    new_lines = []
    for ln in all_v10:
        if "24_JLC_note.mp4" in ln:
            continue
        new_lines.append(ln)
        if "02_INTRO_2.mp4" in ln:
            new_lines.append(f"file '{seg_mp4.resolve()}'")
    concat_txt = OUT_DIR / "concat_v12.txt"
    concat_txt.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    print(f"[concat] {len(new_lines)} segments")

    # Build EN & JA SRT (insert cue 3, shift old cues 3..19 by actual_seg_dur)
    for lang, src_name, dst_name, new_text in [
        ("en", "subtitles_v11_en.srt", "subtitles_v12_en.srt", meta["text_en"]),
        ("ja", "subtitles_v11_ja.srt", "subtitles_v12_ja.srt", meta["text_ja"]),
    ]:
        cues = parse_srt(V11_DIR / src_name)
        new_cues = []
        idx = 1
        for _, a, z, t in cues:
            if a < insert_at:
                new_cues.append((idx, a, z, t))
                idx += 1
            else:
                if idx == 3:
                    new_cues.append((idx, insert_at + 0.16, insert_at + actual_seg_dur - 0.35, new_text))
                    idx += 1
                new_cues.append((idx, a + actual_seg_dur, z + actual_seg_dur, t))
                idx += 1
        (OUT_DIR / dst_name).write_text(
            "\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(z)}\n{t}\n" for i, a, z, t in new_cues),
            encoding="utf-8",
        )
        print(f"[srt:{lang}] {len(new_cues)} cues -> {dst_name}")

    # Stream-copy concat + mux soft English mov_text subtitles + faststart
    raw_mp4 = OUT_DIR / "_v12_raw.mp4"
    out_mp4 = OUT_DIR / "555_LED_v12_final_en.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(raw_mp4),
    ])
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_mp4),
        "-i", str(OUT_DIR / "subtitles_v12_en.srt"),
        "-c", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng",
        "-metadata:s:s:0", "title=English",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    raw_mp4.unlink(missing_ok=True)
    final_dur = probe_duration(out_mp4)
    print(f"DONE! {out_mp4} ({final_dur:.3f}s)")


if __name__ == "__main__":
    main()
