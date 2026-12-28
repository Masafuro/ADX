#!/usr/bin/env python3
"""Build AT16-UNO EP01 chunk: 02_intro (ARLE.cc white-paper slideshow + DEV voice).

Based strictly on:
  - AT16-UNO/video_concept.md (Overview + Points 1-3)
  - show_bible.md Rule 3 (excerpts on screen + full log in Public Gist)
  - production_manual.md §2 (OmniVoice raw QA + retry + fixed-gain norm, no loudnorm)

Outputs (unified chunk contract, relative 00:00:00,000 SRT):
  chunk.mp4         (1920x1080, 30fps, H.264 yuv420p, time_base 1/15360, AAC 48kHz stereo)
  en.srt / ja.srt   (relative timestamps)
  meta.json         (chunk metadata + timeline + voice QA)
  preview_01..05.png
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path

OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
if str(OMNICAST_SRC) not in sys.path:
    sys.path.insert(0, str(OMNICAST_SRC))

from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

HERE = Path(__file__).resolve().parent
EP_ASSETS = HERE.parents[2] / "assets"
UNO_PNG = EP_ASSETS / "uno_silhouette_question_transparent.png"
AUDIO_DIR = HERE / "audio"
OUT_MP4 = HERE / "chunk.mp4"
OUT_SRT_EN = HERE / "en.srt"
OUT_SRT_JA = HERE / "ja.srt"
META_JSON = HERE / "meta.json"

OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/2c8d391e-480d-4654-b31b-f99f66fbc773/scratch/dev_ref")

W, H = 1920, 1080
FPS = 30
SR = 48000
TIMESCALE = 15360

# Audio QA thresholds (production_manual.md §2)
RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3

# ARLE-GUIDELINE-VISUAL-001 (白 82% / 黒 15% / 黄 3%)
PAPER = (255, 255, 255)
SURFACE = (244, 245, 247)
SURFACE_ALT = (234, 236, 239)
BORDER = (214, 219, 227)
BORDER_S = (182, 190, 204)
INK = (18, 21, 28)
INK_SEC = (63, 71, 84)
INK_MUTED = (98, 108, 124)
YELLOW = (242, 231, 0)
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

SLIDES = [
    {
        "id": "s01_title",
        "tag": "AT16-UNO  ·  EP01  ·  INTRODUCTION",
        "tts": "In this course, we're building an original Arduino UNO-compatible board through collaborative development with AI — using EasyEDA Pro and Antigravity IDE.",
        "en": "In this course, we're building an original Arduino UNO-compatible board through collaborative development with AI — using EasyEDA Pro and Antigravity IDE.",
        "ja": "このシリーズでは、EasyEDA Pro と Antigravity IDE を使い、AI との協働開発でオリジナルの Arduino UNO 互換機を作ります。",
    },
    {
        "id": "s02_env",
        "tag": "POINT 01  ·  ENVIRONMENT & PLAN",
        "tts": "I won't cover connecting EasyEDA MCP to Antigravity here — asking Gemini inside the IDE will get you there. One heads-up: the free plan may not be enough. I've been designing so many boards lately that I upgraded from Google AI Pro to Ultra.",
        "en": "I won't cover connecting EasyEDA MCP to Antigravity here — asking Gemini inside the IDE will get you there. One heads-up: the free plan may not be enough. I've been designing so many boards lately that I upgraded from Google AI Pro to Ultra.",
        "ja": "EasyEDA MCP と Antigravity IDE の接続手順は省略します。IDE 内で Gemini に聞けば分かります。注意点として、Free プランでは足りないかもしれません。私は最近設計を続けているので、Google AI Pro から Ultra へ上げました。",
    },
    {
        "id": "s03_scope",
        "tag": "POINT 02  ·  PERSPECTIVE & SCOPE",
        "tts": "A quick note on scope. I'm a generalist engineer, not a dedicated circuit design specialist. This series isn't a lecture on circuit theory or fabrication — it's about the collaborative workflow for turning ideas into PCB design data with AI.",
        "en": "A quick note on scope. I'm a generalist engineer, not a dedicated circuit design specialist. This series isn't a lecture on circuit theory or fabrication — it's about the collaborative workflow for turning ideas into PCB design data with AI.",
        "ja": "前提をひとつ。私はゼネラリスト寄りのエンジニアで、回路設計のプロではありません。この動画は回路理論や製造そのものの講義ではなく、AI と協働して電子回路の設計データを作る工程を紹介します。",
    },
    {
        "id": "s04_intent",
        "tag": "POINT 03  ·  WHY THIS WORKFLOW?",
        "tts": "AI moves fast, so parts of this process may age quickly. Honestly, if you don't care about the details, you can almost hand a board off in one shot now. What I want to show here is how to keep that efficiency — while carrying your own intent into every corner of the design.",
        "en": "AI moves fast, so parts of this process may age quickly. Honestly, if you don't care about the details, you can almost hand a board off in one shot now. What I want to show here is how to keep that efficiency — while carrying your own intent into every corner of the design.",
        "ja": "AI の進化は速く、この手順もすぐに時代遅れになるかもしれません。こだわりがなければ、丸投げでも回路自体はできつつあります。それでも効率を上げながら、設計とデータの隅々に作者の意図を行き渡らせる工程を示せればと思います。",
    },
    {
        "id": "s05_gist",
        "tag": "NOTE  ·  EXCERPTS & FULL LOG",
        "tts": "Finally, what you see on screen is edited excerpts and field notes. Every prompt and reply will be linked in full in the GitHub Gist in the description.",
        "en": "Finally, what you see on screen is edited excerpts and field notes. Every prompt and reply will be linked in full in the GitHub Gist in the description.",
        "ja": "最後に、画面に映るのは抜粋と現場メモです。プロンプトと応答の全文は、概要欄の GitHub Gist に公開します。",
    },
]

LEAD_PAD = 0.25
TAIL_PAD = 0.55
TRANS_DUR = 0.30


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def extract_voice() -> tuple[Path, dict]:
    SCRATCH_REF.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
        zf.extractall(SCRATCH_REF)
    prof = json.loads((SCRATCH_REF / "profile.json").read_text(encoding="utf-8"))
    return SCRATCH_REF / prof.get("ref_audio", "ref_audio.wav"), prof


def probe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
        ).strip()
    )


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, check=False,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def normalize_fixed_gain(raw_wav: Path, out_wav: Path) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.09,"
                "areverse,"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            str(trimmed),
        ])
        am, amx = measure_volume(trimmed)
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - am))
        if amx + gain_db > -1.0:
            gain_db = -1.0 - amx
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(trimmed),
            "-af", (
                f"volume={gain_db:.2f}dB,"
                "alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            str(out_wav),
        ])
        fm, fmx = measure_volume(out_wav)
        return gain_db, fm, fmx
    finally:
        trimmed.unlink(missing_ok=True)


def synthesize_all() -> list[dict]:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ref_audio, prof = extract_voice()
    client = GradioOmniVoiceClient(OMNIVOICE_URL)
    results = []
    for s in SLIDES:
        sid = s["id"]
        raw = AUDIO_DIR / f"{sid}_raw.wav"
        norm = AUDIO_DIR / f"{sid}.wav"
        req = CloneSynthesisRequest(
            text=s["tts"],
            ref_audio_path=ref_audio,
            ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""),
            lang="English",
            speed=0.96,
        )
        best_m, best_stats, best_tmp, tries = -999.0, (-99.0, -99.0), raw.with_suffix(".best.wav"), 0
        for attempt in range(1, MAX_RETRIES + 1):
            tries = attempt
            tmp = raw.with_suffix(f".t{attempt}.wav")
            client.synthesize_clone(req, tmp)
            m, mx = measure_volume(tmp)
            if m > best_m:
                best_m, best_stats = m, (m, mx)
                tmp.replace(best_tmp)
            else:
                tmp.unlink(missing_ok=True)
            if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
                break
            print(f"  [QA RETRY {attempt}/{MAX_RETRIES}] {sid} raw={m:.1f}/{mx:.1f} dB")
        best_tmp.replace(raw)
        gain_db, fm, fmx = normalize_fixed_gain(raw, norm)
        dur = probe_duration(norm)
        ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
        print(f"[{sid:<10}] dur={dur:5.2f}s | tries={tries} | raw={best_stats[0]:5.1f}/{best_stats[1]:5.1f} | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]")
        results.append({
            "id": sid, "duration": round(dur, 4), "tries": tries,
            "raw_mean_db": best_stats[0], "raw_max_db": best_stats[1],
            "final_mean_db": fm, "final_max_db": fmx, "gain_db": round(gain_db, 2), "ok": ok,
        })
    (AUDIO_DIR / "tts_qa.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return results


def fnt(path: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def draw_badge(d, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 19, px: int = 16, py: int = 7) -> int:
    font = fnt(F_MONO_B, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * px
    h = (bb[3] - bb[1]) + 2 * py + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + px, y + py - 2), text, font=font, fill=fg + (255,))
    return x + w


def base_card_frame(idx: int, total: int, tag: str) -> tuple:
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (W, H), SURFACE + (255,))
    d = ImageDraw.Draw(img)

    # Subtle dot matrix on RAL 7035 desk
    for y in range(64, H, 64):
        for x in range(64, W, 64):
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(175, 184, 198, 120))

    # Top industrial nameplate bar (#12151C) + thin yellow progress strip
    d.rectangle([0, 0, W, 64], fill=INK + (255,))
    d.rectangle([0, 0, 12, 64], fill=YELLOW + (255,))
    d.text((38, 19), tag, font=fnt(F_MONO_B, 20), fill=WHITE + (255,))
    idx_txt = f"INTRO  {idx:02d} / {total:02d}"
    iw = d.textbbox((0, 0), idx_txt, font=fnt(F_MONO_B, 18))[2]
    d.text((W - 44 - iw, 21), idx_txt, font=fnt(F_MONO_B, 18), fill=YELLOW + (255,))

    # Overall thin progress bar along bottom edge of top bar
    d.rectangle([0, 64, W, 69], fill=(38, 44, 56, 255))
    d.rectangle([0, 64, int(W * (idx / total)), 69], fill=YELLOW + (255,))

    # Crisp white paper sheet floating cleanly with subtle border & shadow
    sx0, sy0, sx1, sy1 = 88, 118, W - 88, H - 84
    d.rectangle([sx0 + 6, sy0 + 8, sx1 + 6, sy1 + 8], fill=(18, 21, 28, 18))
    d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER_S + (255,), width=2)
    return img, d, (sx0, sy0, sx1, sy1)


def render_slide(idx: int, total: int, slide: dict):
    from PIL import Image, ImageDraw
    img, d, (sx0, sy0, sx1, sy1) = base_card_frame(idx, total, slide["tag"])
    sid = slide["id"]

    if sid == "s01_title":
        # Left text column + right Arduino UNO silhouette (?)
        draw_badge(d, sx0 + 78, sy0 + 138, "AT16-UNO  ·  COURSE INTRO", YELLOW, INK, size=20, px=18, py=8)
        d.text((sx0 + 78, sy0 + 220), "Build Your Own", font=fnt(F_BOLD, 66), fill=INK + (255,))
        d.text((sx0 + 78, sy0 + 302), "Arduino UNO-", font=fnt(F_BOLD, 66), fill=INK + (255,))
        d.text((sx0 + 78, sy0 + 384), "Compatible Board", font=fnt(F_BOLD, 66), fill=INK + (255,))
        d.line([(sx0 + 78, sy0 + 492), (sx0 + 520, sy0 + 492)], fill=YELLOW + (255,), width=6)
        d.text((sx0 + 78, sy0 + 526), "EasyEDA Pro  ×  Antigravity IDE", font=fnt(F_MONO_B, 28), fill=INK_SEC + (255,))
        d.text((sx0 + 78, sy0 + 576), "AI-collaborative PCB development workflow", font=fnt(F_REG, 26), fill=INK_MUTED + (255,))

        # Drop in transparent UNO silhouette with '?' on the right
        uno = Image.open(UNO_PNG).convert("RGBA")
        target_w = 760
        target_h = int(round(target_w * (uno.height / uno.width)))
        uno_r = uno.resize((target_w, target_h), Image.Resampling.LANCZOS)
        ux = sx1 - target_w - 72
        uy = (sy0 + sy1 - target_h) // 2 + 12
        img.alpha_composite(uno_r, (ux, uy))

    elif sid == "s02_env":
        d.text((sx0 + 88, sy0 + 96), "Development Environment", font=fnt(F_BOLD, 54), fill=INK + (255,))
        d.text((sx0 + 88, sy0 + 168), "A few practical notes before we start.", font=fnt(F_REG, 26), fill=INK_MUTED + (255,))

        # Row 1 card
        y1 = sy0 + 258
        d.rectangle([sx0 + 88, y1, sx1 - 88, y1 + 190], fill=SURFACE + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx0 + 88, y1, sx0 + 100, y1 + 190], fill=INK + (255,))
        d.text((sx0 + 136, y1 + 34), "01  ·  EASYEDA MCP SETUP", font=fnt(F_MONO_B, 22), fill=INK_MUTED + (255,))
        d.text((sx0 + 136, y1 + 78), "Not covered in this video.", font=fnt(F_BOLD, 38), fill=INK + (255,))
        d.text((sx0 + 136, y1 + 132), "Ask Gemini inside Antigravity IDE — it will walk you through the setup.", font=fnt(F_REG, 25), fill=INK_SEC + (255,))

        # Row 2 card (with yellow highlight accent)
        y2 = y1 + 228
        d.rectangle([sx0 + 88, y2, sx1 - 88, y2 + 236], fill=SURFACE + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx0 + 88, y2, sx0 + 100, y2 + 236], fill=YELLOW + (255,))
        d.text((sx0 + 136, y2 + 34), "02  ·  AI USAGE PLAN", font=fnt(F_MONO_B, 22), fill=INK_MUTED + (255,))
        d.text((sx0 + 136, y2 + 78), "Free plan may run short for PCB work.", font=fnt(F_BOLD, 38), fill=INK + (255,))

        # Pill progression: Pro -> Ultra
        bx = sx0 + 136
        by = y2 + 150
        x_end = draw_badge(d, bx, by, "GOOGLE AI PRO", SURFACE_ALT, INK_SEC, size=21, px=18, py=8)
        d.text((x_end + 22, by + 6), "→", font=fnt(F_BOLD, 30), fill=INK + (255,))
        x_end2 = draw_badge(d, x_end + 74, by, "GOOGLE AI ULTRA", YELLOW, INK, size=21, px=18, py=8)
        d.text((x_end2 + 28, by + 10), "(I upgraded due to heavy daily PCB design)", font=fnt(F_REG, 23), fill=INK_MUTED + (255,))

    elif sid == "s03_scope":
        d.text((sx0 + 88, sy0 + 96), "What This Course Is — and Isn't", font=fnt(F_BOLD, 54), fill=INK + (255,))
        draw_badge(d, sx0 + 88, sy0 + 178, "PERSPECTIVE: GENERALIST ENGINEER, NOT A DEDICATED EE SPECIALIST", SURFACE_ALT, INK_SEC, size=19, px=16, py=8)

        col_gap = 48
        col_w = (sx1 - sx0 - 176 - col_gap) // 2
        cy0, cy1 = sy0 + 276, sy1 - 110

        # Left column: NOT this
        lx0, lx1 = sx0 + 88, sx0 + 88 + col_w
        d.rectangle([lx0, cy0, lx1, cy1], fill=SURFACE + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([lx0, cy0, lx1, cy0 + 58], fill=SURFACE_ALT + (255,))
        d.text((lx0 + 34, cy0 + 16), "NOT THE FOCUS", font=fnt(F_MONO_B, 22), fill=INK_MUTED + (255,))
        d.text((lx0 + 34, cy0 + 104), "—  Circuit theory lectures", font=fnt(F_REG, 32), fill=INK_MUTED + (255,))
        d.text((lx0 + 34, cy0 + 174), "—  PCB fabrication tutorials", font=fnt(F_REG, 32), fill=INK_MUTED + (255,))
        d.text((lx0 + 34, cy0 + 244), "—  Authoritative EE rules", font=fnt(F_REG, 32), fill=INK_MUTED + (255,))
        d.text((lx0 + 34, cy0 + 344), "Check datasheets and verify your\nown designs carefully.", font=fnt(F_REG, 23), fill=(130, 140, 155, 255))

        # Right column: YES this
        rx0, rx1 = lx1 + col_gap, sx1 - 88
        d.rectangle([rx0, cy0, rx1, cy1], fill=PAPER + (255,), outline=INK + (255,), width=3)
        d.rectangle([rx0, cy0, rx1, cy0 + 58], fill=INK + (255,))
        d.rectangle([rx0, cy0, rx0 + 10, cy0 + 58], fill=YELLOW + (255,))
        d.text((rx0 + 34, cy0 + 16), "WHAT WE ACTUALLY SHOW", font=fnt(F_MONO_B, 22), fill=WHITE + (255,))
        d.text((rx0 + 34, cy0 + 104), "+  AI-collaborative workflow", font=fnt(F_BOLD, 32), fill=INK + (255,))
        d.text((rx0 + 34, cy0 + 174), "+  Building PCB data step by step", font=fnt(F_BOLD, 32), fill=INK + (255,))
        d.text((rx0 + 34, cy0 + 244), "+  Honest field notes & reviews", font=fnt(F_BOLD, 32), fill=INK + (255,))
        d.rectangle([rx0 + 34, cy0 + 332, rx0 + 422, cy0 + 382], fill=YELLOW + (255,))
        d.text((rx0 + 48, cy0 + 344), "Process over perfection.", font=fnt(F_MONO_B, 22), fill=INK + (255,))

    elif sid == "s04_intent":
        draw_badge(d, sx0 + 96, sy0 + 126, "POINT 03  ·  WHY NOT ONE-SHOT IT?", INK, WHITE, size=20, px=18, py=8)

        d.text((sx0 + 96, sy0 + 220), "AI moves fast — parts of this", font=fnt(F_REG, 40), fill=INK_MUTED + (255,))
        d.text((sx0 + 96, sy0 + 276), "workflow may age quickly.", font=fnt(F_REG, 40), fill=INK_MUTED + (255,))
        d.text((sx0 + 96, sy0 + 356), "If you don't care about the details, one-shot", font=fnt(F_REG, 32), fill=INK_SEC + (255,))
        d.text((sx0 + 96, sy0 + 402), "generation is already close to working.", font=fnt(F_REG, 32), fill=INK_SEC + (255,))

        # Highlighted core promise box
        hy0 = sy0 + 492
        d.rectangle([sx0 + 96, hy0, sx1 - 96, hy0 + 206], fill=SURFACE + (255,), outline=BORDER_S + (255,), width=2)
        d.rectangle([sx0 + 96, hy0, sx0 + 110, hy0 + 206], fill=YELLOW + (255,))
        d.text((sx0 + 148, hy0 + 38), "Keep the efficiency of AI — while carrying", font=fnt(F_BOLD, 44), fill=INK + (255,))
        # Fluorescent yellow marker behind "your own intent"
        line2_prefix = " "
        m_font = fnt(F_BOLD, 44)
        p_txt = "your own intent"
        s_txt = " into every corner of the design."
        pw = d.textbbox((0, 0), p_txt, font=m_font)[2]
        d.rectangle([sx0 + 144, hy0 + 106, sx0 + 148 + pw + 10, hy0 + 166], fill=YELLOW + (255,))
        d.text((sx0 + 148, hy0 + 108), p_txt, font=m_font, fill=INK + (255,))
        d.text((sx0 + 148 + pw + 10, hy0 + 108), s_txt, font=m_font, fill=INK + (255,))

    elif sid == "s05_gist":
        # Clean Rule-3 Gist reference plate
        bx0, by0, bx1, by1 = sx0 + 140, sy0 + 160, sx1 - 140, sy1 - 150
        d.rectangle([bx0, by0, bx1, by1], fill=SURFACE + (255,), outline=INK + (255,), width=3)
        d.rectangle([bx0, by0, bx1, by0 + 74], fill=INK + (255,))
        d.rectangle([bx0, by0, bx0 + 12, by0 + 74], fill=YELLOW + (255,))
        d.text((bx0 + 42, by0 + 23), "FULL SESSION LOG  ·  GITHUB GIST", font=fnt(F_MONO_B, 25), fill=WHITE + (255,))

        d.text((bx0 + 68, by0 + 132), "ON SCREEN", font=fnt(F_MONO_B, 22), fill=INK_MUTED + (255,))
        d.text((bx0 + 68, by0 + 170), "Edited excerpts & developer field notes", font=fnt(F_BOLD, 42), fill=INK + (255,))

        d.line([(bx0 + 68, by0 + 266), (bx1 - 68, by0 + 266)], fill=BORDER_S + (255,), width=2)

        d.text((bx0 + 68, by0 + 306), "IN THE DESCRIPTION", font=fnt(F_MONO_B, 22), fill=INK_MUTED + (255,))
        d.rectangle([bx0 + 64, by0 + 344, bx0 + 912, by0 + 408], fill=YELLOW + (255,))
        d.text((bx0 + 76, by0 + 348), "Every prompt & reply — linked in full", font=fnt(F_BOLD, 40), fill=INK + (255,))
        d.text((bx0 + 68, by0 + 448), "GitHub Gist  ·  Sanitized verbatim transcript", font=fnt(F_MONO, 24), fill=INK_SEC + (255,))

    return img.convert("RGB")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tts-only", action="store_true", help="Only synthesize DEV WAVs via OmniVoice")
    parser.add_argument("--rerender-only", action="store_true", help="Reuse existing WAVs to render chunk.mp4")
    args = parser.parse_args()

    if not args.rerender_only:
        print(f"Synthesizing DEV English voice via {OMNIVOICE_URL}...")
        qa = synthesize_all()
        if args.tts_only:
            print("TTS-only finished.")
            return
    else:
        qa_path = AUDIO_DIR / "tts_qa.json"
        qa = json.loads(qa_path.read_text(encoding="utf-8")) if qa_path.exists() else []

    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    globals().update({"np": np, "Image": Image, "ImageDraw": ImageDraw, "ImageFont": ImageFont})

    # Build timeline from actual normalized WAV durations
    timeline = []
    srt_en, srt_ja = [], []
    cursor = 0.0
    total_slides = len(SLIDES)
    slide_imgs = []

    for i, s in enumerate(SLIDES, start=1):
        wav = AUDIO_DIR / f"{s['id']}.wav"
        vdur = probe_duration(wav)
        seg_dur = LEAD_PAD + vdur + TAIL_PAD
        t_start = cursor
        t_voice_start = cursor + LEAD_PAD
        t_voice_end = t_voice_start + vdur
        t_end = cursor + seg_dur

        img = render_slide(i, total_slides, s)
        prev_path = HERE / f"preview_{i:02d}.png"
        img.save(prev_path)
        slide_imgs.append((img, t_start, t_end, wav))

        srt_en.append(f"{i}\n{fmt_srt(t_voice_start)} --> {fmt_srt(t_voice_end + 0.10)}\n{s['en']}\n")
        srt_ja.append(f"{i}\n{fmt_srt(t_voice_start)} --> {fmt_srt(t_voice_end + 0.10)}\n{s['ja']}\n")

        timeline.append({
            "id": s["id"],
            "start": round(t_start, 3),
            "voice_start": round(t_voice_start, 3),
            "voice_end": round(t_voice_end, 3),
            "end": round(t_end, 3),
            "duration": round(seg_dur, 3),
            "preview": prev_path.name,
        })
        cursor = t_end

    total_dur = cursor
    OUT_SRT_EN.write_text("\n".join(srt_en), encoding="utf-8")
    OUT_SRT_JA.write_text("\n".join(srt_ja), encoding="utf-8")

    # Mix voice WAVs onto exact silent stereo timeline
    import wave
    n_total = int(round(total_dur * SR))
    mix = np.zeros((n_total, 2), dtype=np.float32)
    for item, (img, t0, t1, wav) in zip(timeline, slide_imgs):
        with wave.open(str(wav), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            nch = wf.getnchannels()
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if nch == 1:
            arr = np.stack([arr, arr], axis=1)
        else:
            arr = arr.reshape(-1, nch)[:, :2]
        i0 = int(round(item["voice_start"] * SR))
        mix[i0 : i0 + len(arr)] += arr[: max(0, n_total - i0)]

    mix_wav = AUDIO_DIR / "mix_02_intro.wav"
    pcm = (np.clip(mix, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(mix_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    mm, mmx = measure_volume(mix_wav)
    print(f"\nTimeline: {total_dur:.2f}s | Mix: mean={mm:.1f} dB, max={mmx:.1f} dB")

    # Render smooth crossfade video piped to ffmpeg (unified chunk spec)
    n_frames = int(round(total_dur * FPS))
    arr_imgs = [np.array(img, dtype=np.float32) for img, _, _, _ in slide_imgs]
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(mix_wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        "-shortest",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for fi in range(n_frames):
        t = fi / FPS
        # Find active slide
        si = len(timeline) - 1
        for k, it in enumerate(timeline):
            if it["start"] <= t < it["end"]:
                si = k
                break
        it = timeline[si]
        cur = arr_imgs[si]

        # Subtle crossfade from previous slide at the start of each slide
        local_t = t - it["start"]
        if si > 0 and local_t < TRANS_DUR:
            p = ease_in_out_cubic(local_t / TRANS_DUR)
            frame = arr_imgs[si - 1] * (1.0 - p) + cur * p
        else:
            frame = cur

        # Gentle fade-in from white (0.30s) and fade-out to white (0.35s)
        if t < 0.30:
            p = ease_out_cubic(t / 0.30)
            frame = frame * p + 255.0 * (1.0 - p)
        elif t > total_dur - 0.35:
            p = 1.0 - ease_in_out_cubic((t - (total_dur - 0.35)) / 0.35)
            frame = frame * p + 255.0 * (1.0 - p)

        proc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")

    meta = {
        "id": "02_intro",
        "episode": "AT16-UNO_EP01",
        "voice": "DEV",
        "lang": "English",
        "duration_sec": round(total_dur, 3),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "timescale": TIMESCALE,
        "audio": "aac 48kHz stereo 192k",
        "chapter_en": "Intro & Approach",
        "chapter_ja": "はじめに・企画の前提",
        "mix_audio": {"mean_db": mm, "max_db": mmx},
        "voice_qa": qa,
        "slides": timeline,
        "visibility": "public",
    }
    META_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE! {OUT_MP4} ({total_dur:.2f}s, {OUT_MP4.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
