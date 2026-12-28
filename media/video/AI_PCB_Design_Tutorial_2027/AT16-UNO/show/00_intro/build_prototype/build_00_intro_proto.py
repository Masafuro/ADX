#!/usr/bin/env python3
"""Build AT16-UNO 00_intro uncut continuous-tape prototype (show_bible.md style).

Source: 2026-12-23 18-15-25.mkv (30:12.67, 1920x1080 60fps, silent track)
Pattern:
  - >> FAST-FORWARD xN (MM:SS -> MM:SS) : full-bright live footage (zero seconds dropped)
  - II PAUSED · MM:SS                    : Option A sharp darkened real frame + ARLE.cc white-paper card
Voice: DEV (OmniVoice, lang=English, raw QA + retry + fixed-gain norm, NO single-pass loudnorm)
Privacy: Blurs the exact 3-line local file:/// path area in AT16-UNO_CONCEPT.md / discussion.md
         during frames where those documents are visible (t >= 1340s).

Outputs (unified chunk spec):
  00_intro_proto_v1_en.mp4  (1920x1080, 30fps, H.264 yuv420p, time_base 1/15360, AAC 48kHz stereo, +faststart)
  00_intro_proto_v1_en.srt
  00_intro_proto_v1_ja.srt
  preview_b1..b6.png
  meta.json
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
INTRO_DIR = HERE.parent
SRC_VIDEO = INTRO_DIR / "2026-12-23 18-15-25.mkv"
REPO_ROOT = HERE.parents[6]
LOGO_WHITE = REPO_ROOT / "brand" / "arle-cc" / "logo" / "arle-cc-white-transparent.png"
AUDIO_DIR = HERE / "audio"
FRAMES_DIR = HERE / "frames"
CARDS_DIR = HERE / "cards"
SEGS_DIR = HERE / "segments"
OUT_MP4 = HERE / "00_intro_proto_v1_en.mp4"
OUT_SRT_EN = HERE / "00_intro_proto_v1_en.srt"
OUT_SRT_JA = HERE / "00_intro_proto_v1_ja.srt"
META_JSON = HERE / "meta.json"

OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/media/voice/DEV.omnicast-voice.zip")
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

# ARLE-GUIDELINE-VISUAL-001
PAPER = (255, 255, 255)
SURFACE = (244, 245, 247)
BORDER_S = (184, 192, 204)
INK = (18, 21, 28)
INK_SEC = (63, 71, 84)
INK_MUTED = (91, 100, 114)
PANEL_ALT = (37, 42, 53)
YELLOW = (242, 231, 0)
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Exact privacy blur zone covering file:///home/ubuntu/AgentWorkspace/CLIENT/... in left editor
PRIVACY_BLUR_BOX = (355, 115, 650, 120)  # x, y, w, h

BEATS = [
    {
        "id": "B1_GIST",
        "ts": 120.0,
        "tag": "G0 START  ·  WORKFLOW GIST",
        "badge": "G0",
        "title": "Start from a shared ANDON cheat sheet",
        "lines": [
            "- Loaded `ANDON_PCB_CHEATSHEET_EN.md` directly from Public Gist.",
            "- One gate at a time (G0 -> G9); stop & call human on anomalies.",
            "- Same starting point anyone can copy and reproduce.",
        ],
        "highlight": "stop & call human on anomalies",
        "en": "We start G0 by handing the agent our ANDON cheat sheet from GitHub Gist — one gate at a time, stop and call me on anything awkward instead of brute-forcing.",
        "ja": "G0 の最初に、GitHub Gist の ANDON 開発チートシートを AI に渡します。1 Gate ずつ進め、違和感があれば力技で直さず止まる前提です。",
    },
    {
        "id": "B2_MCP",
        "ts": 285.0,
        "tag": "G0 CHECK  ·  EASYEDA PRO MCP",
        "badge": "MCP",
        "title": "Confirm bridge health before designing",
        "lines": [
            "- connected: true  ·  versionMatch: true  ·  resultChannel: true",
            "- EasyEDA Pro V4.1.105 ready (no project open yet).",
            "- Clean checkpoint before moving into concept brainstorming.",
        ],
        "highlight": "connected: true",
        "en": "Next, a quick connectivity check to EasyEDA Pro over MCP. The bridge is healthy and the version matches — so we're ready to talk concept before opening any schematic.",
        "ja": "続いて EasyEDA Pro との MCP 接続を確認。ブリッジもバージョン一致も正常なので、回路図を開く前に構想を詰められます。",
    },
    {
        "id": "B3_CONCERNS",
        "ts": 450.0,
        "tag": "NOTE 01  ·  SURFACE CONFLICTS EARLY",
        "badge": "NOTE 01",
        "title": "Ask what feels wrong before drawing anything",
        "lines": [
            "- Pin deficit: 17 usable GPIOs vs. 22 classic UNO signals.",
            "- PA0 trade-off: 1-wire UPDI vs. hardware RESET pin.",
            "- Andon note: conflicting web snippets -> verify official datasheet PDF.",
        ],
        "highlight": "verify official datasheet PDF",
        "en": "Instead of jumping straight into a design, I asked what feels wrong with putting an ATtiny1616 in an UNO footprint. It immediately caught the pin deficit, the PA0 UPDI trade-off, and even conflicting web snippets — flagging the official datasheet check before drawing anything.",
        "ja": "いきなり作図させず、ATtiny1616 を UNO 外形に載せる違和感を聞きました。ピン数不足・PA0 の UPDI 問題・検索情報の食い違いまで、描く前に洗い出してくれました。",
    },
    {
        "id": "B4_CH342K",
        "ts": 940.0,
        "tag": "NOTE 02  ·  CH342K & SERIALUPDI",
        "badge": "NOTE 02",
        "title": "Lock core trade-offs and spot hidden traps",
        "lines": [
            "- Single USB-C (5 V / 500 mA) via CH342K: UART0 serial + UART1 UPDI.",
            "- No Optiboot needed — keeps full 16 KB Flash on ATtiny1616.",
            "- Trap caught: NO LEDs on UART1 (leakage breaks SerialUPDI).",
        ],
        "highlight": "NO LEDs on UART1",
        "en": "I proposed CH342K for simultaneous UPDI and serial over USB-C, plus fixed 5-volt power and PCBA assembly. It confirmed the fit — and warned not to put LEDs on the UPDI channel, since leakage breaks signaling.",
        "ja": "USB-C 1 本で UPDI とシリアルを両立する CH342K、5 V 固定電源、PCBA 前提を提示。相性の良さに加え、リークで通信が壊れるため UPDI 側には LED を付けない注意点も拾ってくれました。",
    },
    {
        "id": "B5_HONEST",
        "ts": 1380.0,
        "tag": "NOTE 03  ·  SAY \"I DON'T KNOW\"",
        "badge": "NOTE 03",
        "title": "Honest uncertainty beats guessing",
        "lines": [
            "- DEV note: \"I wasn't sure whether Rev1 or Rev2 mattered — so I asked.\"",
            "- Result: mechanical & 6/6/8/8 header layouts are identical.",
            "- First concept draft saved to AT16-UNO_CONCEPT.md.",
        ],
        "highlight": "so I asked",
        "en": "I wasn't sure whether Rev1 or Rev2 mattered for the header layout, so I just said so honestly. It explained the mechanical layouts are identical — only the old USB bridge changed — and drafted our G0 concept file.",
        "ja": "Rev1 と Rev2 のどちらがいいか分からなかったので、正直に分からないと伝えてアドバイスを求めました。機構・ヘッダは同一で差は旧 USB 回路だけと整理し、コンセプト文書にまとめてくれました。",
    },
    {
        "id": "B6_PARK",
        "ts": 1760.0,
        "tag": "NOTE 04  ·  PARK OPEN DETAILS",
        "badge": "NOTE 04",
        "title": "Keep G0 light — defer small picks to datasheets",
        "lines": [
            "- Parked in discussion.md: VIN, AREF, ICSP, and exact N.C. pins.",
            "- Linked from AT16-UNO_CONCEPT.md §5 — nothing gets forgotten.",
            "- Next: official ATtiny1616 & CH342 datasheets + G0 parts shelf.",
        ],
        "highlight": "Parked in discussion.md",
        "en": "Rather than dragging G0 out with tiny choices like VIN, AREF, or exact N.C. pins, we parked them in discussion.md to decide alongside the official datasheets. That closes concept drafting cleanly — ready for datasheets and the parts shelf.",
        "ja": "VIN や AREF、どのピンを N.C. にするかといった細かい未決事項は discussion.md に退避し、データシートと合わせて決めることにしました。これで G0 構想がすっきり閉じました。",
    },
]

# Fast-forward durations (seconds) keeping the entire 00:00 -> 30:12.67 tape unbroken!
FF_PLAN = [
    (0.0, 120.0, 3.0),
    (120.0, 285.0, 3.5),
    (285.0, 450.0, 3.5),
    (450.0, 940.0, 5.5),
    (940.0, 1380.0, 5.0),
    (1380.0, 1760.0, 4.5),
    (1760.0, 1812.67, 2.5),
]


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


def mmss(sec: float) -> str:
    s = int(round(max(0.0, sec)))
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def extract_voice() -> tuple[Path, dict]:
    SCRATCH_REF.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
        zf.extractall(SCRATCH_REF)
    prof = json.loads((SCRATCH_REF / "profile.json").read_text(encoding="utf-8"))
    return SCRATCH_REF / prof.get("ref_audio", "ref_audio.wav"), prof


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.18, tail: float = 0.45) -> tuple[float, float, float]:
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
                f"adelay={int(lead*1000)}|{int(lead*1000)},"
                f"apad=pad_dur={tail:.3f},"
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
    qa = []
    for b in BEATS:
        bid = b["id"]
        raw = AUDIO_DIR / f"{bid}_raw.wav"
        norm = AUDIO_DIR / f"{bid}.wav"
        req = CloneSynthesisRequest(
            text=b["en"],
            ref_audio_path=ref_audio,
            ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""),
            lang="English",
            speed=0.97,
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
            print(f"  [QA RETRY {attempt}/{MAX_RETRIES}] {bid} raw={m:.1f}/{mx:.1f} dB")
        best_tmp.replace(raw)
        gain_db, fm, fmx = normalize_fixed_gain(raw, norm)
        dur = probe_duration(norm)
        ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
        print(f"[{bid:<12}] dur={dur:5.2f}s | tries={tries} | raw={best_stats[0]:5.1f}/{best_stats[1]:5.1f} | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]")
        qa.append({"id": bid, "duration": round(dur, 4), "raw_mean_db": best_stats[0], "raw_max_db": best_stats[1], "final_mean_db": fm, "final_max_db": fmx, "tries": tries, "ok": ok})
    (AUDIO_DIR / "tts_qa.json").write_text(json.dumps(qa, indent=2, ensure_ascii=False), encoding="utf-8")
    return qa


def fnt(path: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def draw_badge(d, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 17, pad_x: int = 13, pad_y: int = 5) -> int:
    font = fnt(F_MONO_B, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * pad_x
    h = (bb[3] - bb[1]) + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def draw_chrome(canvas, progress: float, left_badge: str, badge_bg: tuple, badge_fg: tuple, meta_txt: str, caption: str | None) -> None:
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 66], fill=INK + (238,))
    d.rectangle([0, 0, W, 4], fill=PANEL_ALT + (255,))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))

    ax = draw_badge(d, 38, 17, left_badge, badge_bg, badge_fg, size=16, pad_x=13, pad_y=4)
    d.text((ax + 18, 22), meta_txt, font=fnt(F_MONO, 18), fill=WHITE + (255,))

    if LOGO_WHITE.exists():
        logo = Image.open(LOGO_WHITE).convert("RGBA")
        lw = 100
        lh = int(logo.height * lw / logo.width)
        canvas.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 38 - lw, 19))

    if caption is not None:
        d.rectangle([0, H - 122, W, H], fill=INK + (244,))
        d.rectangle([0, H - 122, W, H - 120], fill=PANEL_ALT + (255,))
        wrapped = textwrap.wrap(caption, width=88)
        fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
        tf = fnt(F_REG, fsize_c)
        lh_t = fsize_c + 9
        ty = H - 120 + (120 - len(wrapped) * lh_t) // 2
        for ln in wrapped:
            tw = int(d.textlength(ln, font=tf))
            d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
            ty += lh_t


def make_ff_overlay(t0: float, t1: float, speed: float, progress: float, out_png: Path) -> Path:
    from PIL import Image
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_chrome(ov, progress, f">> FAST-FORWARD ×{int(round(speed))}", YELLOW, INK, f"{mmss(t0)}  →  {mmss(t1)}  ·  AT16-UNO G0", None)
    ov.save(out_png)
    return out_png


def make_ff_audio(out_wav: Path, dur: float) -> None:
    expr = "0.032*sin(2*PI*660*t)*exp(-26*t)*between(t,0,0.16)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", f"aevalsrc='{expr}':s={SR}:c=stereo",
        str(out_wav),
    ])


def extract_freeze(ts: float, out_png: Path) -> Path:
    from PIL import Image, ImageFilter
    raw_png = out_png.with_suffix(".raw.png")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{ts:.3f}", "-i", str(SRC_VIDEO),
        "-frames:v", "1", "-vf", f"scale={W}:{H}",
        str(raw_png),
    ])
    im = Image.open(raw_png).convert("RGB")
    if ts >= 1340.0:
        bx, by, bw, bh = PRIVACY_BLUR_BOX
        patch = im.crop((bx, by, bx + bw, by + bh)).filter(ImageFilter.GaussianBlur(radius=18))
        im.paste(patch, (bx, by))
    im.save(out_png)
    raw_png.unlink(missing_ok=True)
    return out_png


def build_pause_card(freeze_png: Path, b: dict, progress: float, out_png: Path) -> None:
    from PIL import Image, ImageDraw, ImageEnhance
    bg = Image.open(freeze_png).convert("RGB")
    bg = ImageEnhance.Brightness(bg).enhance(0.56).convert("RGBA")
    scrim = Image.new("RGBA", (W, H), (18, 21, 28, 96))
    canvas = Image.alpha_composite(bg, scrim)
    d = ImageDraw.Draw(canvas)

    # ARLE.cc crisp floating white-paper card (offset industrial shadow)
    cx0, cy0, cx1, cy1 = 220, 178, W - 220, H - 196
    d.rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], fill=(0, 0, 0, 115))
    d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=BORDER_S + (255,), width=2)
    # Dark header strip on card
    d.rectangle([cx0, cy0, cx1, cy0 + 68], fill=INK + (255,))
    d.rectangle([cx0, cy0, cx0 + 12, cy0 + 68], fill=YELLOW + (255,))
    draw_badge(d, cx0 + 36, cy0 + 17, b["badge"], YELLOW, INK, size=17, pad_x=14, pad_y=4)
    d.text((cx0 + 180, cy0 + 22), b["tag"], font=fnt(F_MONO_B, 21), fill=WHITE + (255,))

    # Card body
    d.text((cx0 + 64, cy0 + 112), b["title"], font=fnt(F_BOLD, 46), fill=INK + (255,))
    d.line([(cx0 + 64, cy0 + 186), (cx1 - 64, cy0 + 186)], fill=BORDER_S + (255,), width=2)

    y = cy0 + 230
    hl = b["highlight"]
    bf = fnt(F_REG, 30)
    for ln in b["lines"]:
        if hl and hl in ln:
            pre, rest = ln.split(hl, 1)
            px = cx0 + 64
            d.text((px, y), pre, font=bf, fill=INK_SEC + (255,))
            pw = d.textbbox((0, 0), pre, font=bf)[2]
            hw = d.textbbox((0, 0), hl, font=fnt(F_BOLD, 30))[2]
            d.rectangle([px + pw - 4, y - 3, px + pw + hw + 6, y + 40], fill=YELLOW + (255,))
            d.text((px + pw, y), hl, font=fnt(F_BOLD, 30), fill=INK + (255,))
            d.text((px + pw + hw + 6, y), rest, font=bf, fill=INK_SEC + (255,))
        else:
            d.text((cx0 + 64, y), ln, font=bf, fill=INK_SEC + (255,))
        y += 72

    # Tiny timestamp footer inside card
    d.text((cx0 + 64, cy1 - 58), f"SOURCE FRAME  ·  {mmss(b['ts'])} / 30:13", font=fnt(F_MONO, 19), fill=INK_MUTED + (255,))

    draw_chrome(canvas, progress, f"II PAUSED · {mmss(b['ts'])}", WHITE, INK, b["tag"], b["en"])
    canvas.convert("RGB").save(out_png)


def render_ff_segment(idx: int, t0: float, t1: float, out_dur: float, progress: float) -> Path:
    src_dur = t1 - t0
    speed = src_dur / out_dur
    ov_png = CARDS_DIR / f"ff_{idx:02d}.png"
    wav = AUDIO_DIR / f"ff_{idx:02d}.wav"
    seg = SEGS_DIR / f"{idx*2:02d}_ff_{int(t0)}_{int(t1)}.mp4"
    make_ff_overlay(t0, t1, speed, progress, ov_png)
    make_ff_audio(wav, out_dur)

    # Apply privacy blur filter only when local file:/// lines may appear in left editor
    if t1 >= 1340.0:
        bx, by, bw, bh = PRIVACY_BLUR_BOX
        blur_chain = (
            f"[0:v]setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H},split=2[main][tmp];"
            f"[tmp]crop={bw}:{bh}:{bx}:{by},boxblur=16:2[bl];"
            f"[main][bl]overlay={bx}:{by}:enable='gte(t,{max(0.0, (1340.0-t0)/speed):.3f})'[vbase];"
        )
    else:
        blur_chain = f"[0:v]setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H}[vbase];"

    fc = f"{blur_chain}[vbase][1:v]overlay=0:0:shortest=1[vout]"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{src_dur:.3f}", "-i", str(SRC_VIDEO),
        "-loop", "1", "-t", f"{out_dur:.3f}", "-i", str(ov_png),
        "-i", str(wav),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-t", f"{out_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        str(seg),
    ])
    return seg


def render_pause_segment(idx: int, card_png: Path, wav: Path, dur: float) -> Path:
    seg = SEGS_DIR / f"{idx*2+1:02d}_pause_{idx+1}.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(card_png),
        "-i", str(wav),
        "-vf", f"fps={FPS},format=yuv420p",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        str(seg),
    ])
    return seg


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tts-only", action="store_true")
    parser.add_argument("--rerender-only", action="store_true")
    args = parser.parse_args()

    for d in (AUDIO_DIR, FRAMES_DIR, CARDS_DIR, SEGS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    if not args.rerender_only:
        print(f"Synthesizing DEV English voice via {OMNIVOICE_URL}...")
        qa = synthesize_all()
        if args.tts_only:
            print("TTS-only finished.")
            return
    else:
        qa = json.loads((AUDIO_DIR / "tts_qa.json").read_text(encoding="utf-8"))

    import PIL  # noqa: F401
    total_src = 1812.67
    segs: list[Path] = []
    srt_en, srt_ja = [], []
    cursor = 0.0
    srt_idx = 1

    for i, (t0, t1, ff_dur) in enumerate(FF_PLAN):
        print(f"[FF {i+1}/{len(FF_PLAN)}] {mmss(t0)}->{mmss(t1)} ({ff_dur:.1f}s)")
        seg_ff = render_ff_segment(i, t0, t1, ff_dur, t1 / total_src)
        segs.append(seg_ff)
        cursor += probe_duration(seg_ff)

        if i < len(BEATS):
            b = BEATS[i]
            wav = AUDIO_DIR / f"{b['id']}.wav"
            dur = probe_duration(wav)
            fr = extract_freeze(b["ts"], FRAMES_DIR / f"f_{int(b['ts'])}.png")
            card = CARDS_DIR / f"pause_{b['id']}.png"
            build_pause_card(fr, b, b["ts"] / total_src, card)
            # Save clean preview copy
            card_copy = HERE / f"preview_{i+1:02d}_{b['id']}.png"
            card_copy.write_bytes(card.read_bytes())
            print(f"[PAUSE {i+1}/{len(BEATS)}] {b['id']} @ {mmss(b['ts'])} ({dur:.2f}s)")
            seg_p = render_pause_segment(i, card, wav, dur)
            segs.append(seg_p)
            actual_p = probe_duration(seg_p)
            srt_en.append(f"{srt_idx}\n{fmt_srt(cursor + 0.16)} --> {fmt_srt(cursor + actual_p - 0.35)}\n{b['en']}\n")
            srt_ja.append(f"{srt_idx}\n{fmt_srt(cursor + 0.16)} --> {fmt_srt(cursor + actual_p - 0.35)}\n{b['ja']}\n")
            srt_idx += 1
            cursor += actual_p

    # Lossless concat
    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in segs) + "\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart",
        str(OUT_MP4),
    ])

    OUT_SRT_EN.write_text("\n".join(srt_en), encoding="utf-8")
    OUT_SRT_JA.write_text("\n".join(srt_ja), encoding="utf-8")

    mm, mmx = measure_volume(OUT_MP4)
    total_dur = probe_duration(OUT_MP4)
    meta = {
        "id": "00_intro_proto",
        "version": "v1",
        "source_video": SRC_VIDEO.name,
        "source_duration_sec": total_src,
        "duration_sec": round(total_dur, 3),
        "segments": len(segs),
        "mix_audio": {"mean_db": mm, "max_db": mmx},
        "voice_qa": qa,
        "privacy_blur_box": PRIVACY_BLUR_BOX,
        "privacy_blur_from_sec": 1340.0,
    }
    META_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! {OUT_MP4} ({total_dur:.2f}s / {total_dur/60:.2f} min, {OUT_MP4.stat().st_size/1024/1024:.2f} MB) | mean={mm:.1f} dB, max={mmx:.1f} dB")


if __name__ == "__main__":
    main()
