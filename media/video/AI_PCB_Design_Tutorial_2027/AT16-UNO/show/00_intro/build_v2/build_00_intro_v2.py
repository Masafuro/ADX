#!/usr/bin/env python3
"""Build AT16-UNO 00_intro v2 — DEV 1-voice monologue x (THINK -> POST -> WORK -> RESULT -> ARTIFACT).

Strictly follows script_v2.md (zero [[NEED_THINK]], zero ECHO voice) and script_template.md:
  - THINK  : ARLE.cc white-paper card (bold 1-line thesis + 1-line sub) + YELLOW badge
  - POST   : FROM: DEV verbatim excerpt card + #F2E700 fluorescent marker + YELLOW badge
  - WORK   : Full-bright live uncut OBS fast-forward (>> FAST-FORWARD xN) + soft tick
  - RESULT : FROM: GEMINI verbatim excerpt card + #F2E700 fluorescent marker + SKY badge (DEV reports)
  - Option A: sharp darkened exact frozen frame behind every floating white-paper card (NO blur)
  - Privacy: Gaussian blur strictly over file:///home/ubuntu/AgentWorkspace/CLIENT/... (t >= 1340s)

Outputs (unified chunk spec):
  00_intro_v2_en.mp4 / .srt / _ja.srt / meta.json / preview_*.png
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

OUT_MP4 = HERE / "00_intro_v4_en.mp4"
OUT_SRT_EN = HERE / "00_intro_v2_en.srt"
OUT_SRT_JA = HERE / "00_intro_v2_ja.srt"
META_JSON = HERE / "meta_v4.json"

OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/media/voice/DEV.omnicast-voice.zip")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/2c8d391e-480d-4654-b31b-f99f66fbc773/scratch/dev_ref")

W, H = 1920, 1080
FPS = 30
SR = 48000
TIMESCALE = 15360

RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3

PAPER = (255, 255, 255)
BORDER_S = (184, 192, 204)
INK = (18, 21, 28)
INK_SEC = (63, 71, 84)
INK_MUTED = (91, 100, 114)
PANEL_ALT = (37, 42, 53)
YELLOW = (242, 231, 0)     # POST header (#F2E700 JIS Z 9103)
GREEN = (0, 158, 96)       # THINK / TAKEAWAY header (#009E60 crisp contrast w/ white)
BLUE = (30, 126, 255)      # RESULT header (#1E7EFF crisp contrast w/ white)
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_LORA_IT = str(HERE.parents[3] / "assets" / "fonts" / "lora" / "Lora-Italic.ttf")

PRIVACY_BLUR_BOX = (355, 115, 650, 120)
TOTAL_SRC = 1812.67

# Complete chronological sequence: zero seconds dropped (00:00 -> 30:12.67)
STEPS = [
    # --- Loop 1: ANDON cheat sheet ---
    {"kind": "pause", "card": "think", "id": "L1_THINK", "ts": 8.0, "tag": "LOOP 01  ·  G0 START",
     "title": "Start by sharing the workflow.", "sub": "Give the agent our ANDON cheat sheet before designing.",
     "en": "First, I want to give Gemini our workflow guidelines from GitHub Gist, and have it review the rules before we touch anything.",
     "ja": "まず最初に、GitHub Gist に置いた開発指針を Gemini に渡して、設計に入る前にレビューしてもらおうと思います。"},
    {"kind": "pause", "card": "post", "id": "L1_POST", "ts": 15.0, "tag": "LOOP 01  ·  FROM: DEV",
     "lines": [
         "I have our PCB design workflow guidelines in this GitHub Gist:",
         "https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be",
         "Please download and read the English version (ANDON_PCB_CHEATSHEET_EN.md).",
     ], "hl": "download and read the English version",
     "en": "I shared the Gist link and asked it to download and read the English cheat sheet.",
     "ja": "Gist のリンクを渡して、英語版のチートシートを読み込むよう指示しました。"},
    {"kind": "ff", "t0": 0.0, "t1": 120.0, "dur": 2.6, "label": "Downloading & reviewing cheat sheet"},
    {"kind": "pause", "card": "result", "id": "L1_RESULT", "ts": 120.0, "tag": "LOOP 01  ·  FROM: GEMINI",
     "lines": [
         "I've downloaded ANDON_PCB_CHEATSHEET_EN.md into the workspace",
         "and read it thoroughly.",
         "Stop and pull the Andon cord instead of brute-forcing.",
         "Let me know if you want me to check EasyEDA Pro MCP connectivity now.",
     ], "hl": "Stop and pull the Andon cord",
     "en": "Gemini downloaded the sheet, summarized the Golden Rules — including stopping instead of brute-forcing — and offered to check EasyEDA Pro MCP next.",
     "ja": "Gemini はチートシートを読み込み、力技で直さず止まる原則を要約したうえで、次は MCP 接続を確認しようかと返してきました。"},

    # --- Loop 2: EasyEDA Pro MCP check ---
    {"kind": "pause", "card": "think", "id": "L2_THINK", "ts": 120.0, "tag": "LOOP 02  ·  MCP CHECK",
     "title": "Verify the bridge before talking concept.", "sub": "One quick check avoids debugging mid-session.",
     "en": "Before getting into the board idea, let's make sure the EasyEDA Pro MCP bridge is actually alive.",
     "ja": "ボードの構想に入る前に、まず EasyEDA Pro の MCP 接続を確認しておきます。"},
    {"kind": "pause", "card": "post", "id": "L2_POST", "ts": 130.0, "tag": "LOOP 02  ·  FROM: DEV",
     "lines": ["Please check connectivity to the EasyEDA Pro MCP server."], "hl": "check connectivity",
     "en": "I asked it to run a quick connectivity check.",
     "ja": "シンプルに、MCP サーバーの接続確認を頼みました。"},
    {"kind": "ff", "t0": 120.0, "t1": 285.0, "dur": 2.6, "label": "Checking EasyEDA Pro MCP bridge"},
    {"kind": "pause", "card": "result", "id": "L2_RESULT", "ts": 285.0, "tag": "LOOP 02  ·  FROM: GEMINI",
     "lines": [
         "The EasyEDA Pro MCP server is connected and healthy.",
         "connected: true  ·  versionMatch: true  ·  resultChannel: true",
         "title: JLCEDA Pro - V4.1.105 (no project currently open)",
     ], "hl": "connected and healthy",
     "en": "Gemini reported the bridge is connected and healthy, with matching versions and an active session ready to go.",
     "ja": "ブリッジは正常に接続され、バージョンも一致、プロジェクトを開ける状態だと返ってきました。"},

    # --- Loop 3: Push back against yes-man ---
    {"kind": "pause", "card": "think", "id": "L3_THINK", "ts": 285.0, "tag": "LOOP 03  ·  CONCEPT CRITIQUE",
     "title": "Push back against the yes-man default.", "sub": "Invite criticism at the start to stop trouble early.",
     "en": "AIs like Gemini naturally try to follow us — which easily turns them into yes-men. Right at the start, I deliberately ask for pushback. It's a simple habit that prevents real trouble down the road.",
     "ja": "Gemini のような AI は基本的に人の言葉に従うので、放っておくとイエスマンになりやすいです。だから初動でわざと批判的な意見を求めます。これがトラブルを未然に防ぐ一番シンプルな習慣です。"},
    {"kind": "pause", "card": "post", "id": "L3_POST", "ts": 310.0, "tag": "LOOP 03  ·  FROM: DEV",
     "lines": [
         "I want to develop an Arduino UNO-compatible board.",
         "Unlike the official board, I plan to base it on the ATtiny1616-MNR.",
         "First, do you see any concerns, awkward points,",
         "or potential issues with this idea?",
     ], "hl": "concerns, awkward points,",
     "en": "I pitched an ATtiny1616-MNR UNO-compatible board — and asked first for any concerns or awkward points.",
     "ja": "ATtiny1616-MNR ベースの UNO 互換機という構想を伝えて、まず気になる点や違和感がないか聞きました。"},
    {"kind": "ff", "t0": 285.0, "t1": 450.0, "dur": 2.8, "label": "Reviewing concept trade-offs"},
    {"kind": "pause", "card": "result", "id": "L3_RESULT", "ts": 450.0, "tag": "LOOP 03  ·  FROM: GEMINI",
     "lines": [
         "1. Pin Count Deficit: 17 usable GPIOs vs. 22 classic UNO signals.",
         "2. UPDI vs. RESET (PA0 3-way trade-off).",
         "Andon note: conflicting web snippets ->",
         "verify official Microchip ATtiny1616 datasheet PDF.",
     ], "hl": "verify official Microchip ATtiny1616 datasheet PDF",
     "en": "Gemini came back with a sharp list: a pin deficit of 17 usable GPIOs versus 22 UNO signals, the PA0 UPDI-versus-RESET trade-off, and even an Andon flag to verify conflicting web snippets against the official datasheet.",
     "ja": "Gemini からは、ピン数不足（17 本対 22 本）、PA0 の UPDI と RESET のトレードオフ、さらには検索結果の食い違いを公式データシートで確認すべきだというアンドン指摘まで返ってきました。"},

    # --- Loop 4: Personal taste + CH342K ---
    {"kind": "pause", "card": "think", "id": "L4_THINK", "ts": 450.0, "tag": "LOOP 04  ·  DIRECTION & TASTE",
     "title": "This part is taste — and originality.", "sub": "Build around a combo you genuinely enjoy using.",
     "en": "Here is where philosophy and personal taste come in — this is where originality lives. From past builds, I simply like the ATtiny1616 and CH342K combo, so I'm keeping the whole board simple around it. Honestly, that's pure personal taste.",
     "ja": "ここは思想と趣味の世界で、作者のオリジナリティが出る場所です。僕は過去の制作で ATtiny1616 と CH342K の組み合わせが好きなので、それを軸にシンプルに仕立てます。これも完全に僕の趣味です。"},
    {"kind": "pause", "card": "post", "id": "L4_POST", "ts": 500.0, "tag": "LOOP 04  ·  FROM: DEV",
     "lines": [
         "Follow the original UNO pin layout as closely as possible (5 V, N.C.).",
         "Use CH342K for UPDI and USART over a single USB Type-C (5 V / 500 mA).",
         "Assembled via JLCPCB PCBA — no hand-soldering needed.",
         "I think choosing CH342K resolves PA0 — what do you think?",
     ], "hl": "I think choosing CH342K resolves PA0",
     "en": "I answered with our direction: original UNO form factor at 5 volts, CH342K over one USB-C port, and JLCPCB PCBA — and asked if CH342K solves the PA0 issue.",
     "ja": "初代 UNO 外形・5 V・CH342K で USB-C 1 本・JLCPCB PCBA という方針を伝え、これで PA0 問題も解決するか聞いてみました。"},
    {"kind": "ff", "t0": 450.0, "t1": 940.0, "dur": 4.2, "label": "Evaluating CH342K & SerialUPDI"},
    {"kind": "pause", "card": "result", "id": "L4_RESULT", "ts": 940.0, "tag": "LOOP 04  ·  FROM: GEMINI",
     "lines": [
         "Yes — CH342K solves the biggest half cleanly (no Optiboot, no DTR).",
         "What it does not solve: hardware RESET on PA0.",
         "No LEDs on UART1 (UPDI)! LED leakage breaks UPDI signaling.",
     ], "hl": "No LEDs on UART1 (UPDI)!",
     "en": "Gemini confirmed CH342K solves simultaneous UPDI and serial without Optiboot — but noted PA0 still can't act as hardware RESET, and warned not to put LEDs on UART1 because leakage breaks UPDI.",
     "ja": "Gemini は Optiboot 不要で UPDI とシリアルを両立できると評価しつつ、PA0 はハードウェア RESET にならない点と、リークで壊れるため UART1 に LED を付けてはいけない点を警告してきました。"},

    # --- Loop 5: Honest "I don't know" + CONCEPT.md ---
    {"kind": "pause", "card": "think", "id": "L5_THINK", "ts": 940.0, "tag": "LOOP 05  ·  HONEST QUESTION",
     "title": "Say honestly when you don't know.", "sub": "Let the AI compare options instead of guessing.",
     "en": "I knew R3 added extra pins, but honestly I didn't know whether Rev1 or Rev2 was better. Rather than guessing, I just admitted I didn't know and asked for advice.",
     "ja": "R3 でピンが増えたことは分かっていましたが、Rev1 と Rev2 のどちらがいいかは正直分かりませんでした。知ったかぶりをせず、そのまま伝えてアドバイスを求めることにしました。"},
    {"kind": "pause", "card": "post", "id": "L5_POST", "ts": 1000.0, "tag": "LOOP 05  ·  FROM: DEV",
     "lines": [
         "I'm not sure whether Rev1 or Rev2 is better (please advise).",
         "RESET: N.C.  ·  3.3 V rail: include  ·  LED setup: approved.",
         "Please summarize this as AT16-UNO board concept (.md).",
     ], "hl": "not sure whether Rev1 or Rev2 is better",
     "en": "I locked RESET as N.C., kept the 3.3-volt rail, approved the LEDs, asked for advice on Rev1 versus Rev2, and asked it to draft the concept doc.",
     "ja": "RESET は N.C.、3.3 V は搭載、LED 構成は承認し、Rev1 と Rev2 の違いを確認したうえでコンセプト文書にまとめてもらいました。"},
    {"kind": "ff", "t0": 940.0, "t1": 1380.0, "dur": 4.0, "label": "Drafting AT16-UNO_CONCEPT.md"},
    {"kind": "pause", "card": "result", "id": "L5_RESULT", "ts": 1380.0, "tag": "LOOP 05  ·  FROM: GEMINI",
     "lines": [
         "Rev1 vs. Rev2: mechanically and header-pinout identical (6 / 6 / 8 / 8).",
         "Only the ATmega8U2 USB-bridge changed — irrelevant with CH342K.",
         "I've written the board concept summary to AT16-UNO_CONCEPT.md.",
     ], "hl": "mechanically and header-pinout identical",
     "en": "Gemini explained Rev1 and Rev2 are mechanically identical with the same 6-6-8-8 headers — only the old USB bridge changed — and saved our draft concept document.",
     "ja": "機構と 6/6/8/8 ヘッダは Rev1 も Rev2 も同一で、変わったのは旧 USB 回路だけだと教えてくれ、コンセプト文書も作成されました。"},

    # --- Loop 6: Park open details + closing THINK ---
    {"kind": "pause", "card": "think", "id": "L6_THINK", "ts": 1380.0, "tag": "LOOP 06  ·  KEEP MOMENTUM",
     "title": "Park minor decisions — keep moving.", "sub": "Settle VIN, AREF, and N.C. pins alongside the datasheets.",
     "en": "The big shape is solid now. Rather than dragging G0 out on small picks like VIN or AREF, I wanted to park them separately and keep moving.",
     "ja": "大枠が決まったので、VIN や AREF などの細かい未決事項はここでは粘らず、別にまとめて先に進もうと思いました。"},
    {"kind": "pause", "card": "post", "id": "L6_POST", "ts": 1440.0, "tag": "LOOP 06  ·  FROM: DEV",
     "lines": [
         "For the smaller open decisions, it seems better to finalize them",
         "alongside the datasheets and schematic design,",
         "so please park them in discussion.md for now.",
     ], "hl": "park them in discussion.md",
     "en": "I asked Gemini to park the remaining open choices in discussion.md.",
     "ja": "残った細かい未決事項を discussion.md にまとめておくよう依頼しました。"},
    {"kind": "ff", "t0": 1380.0, "t1": 1760.0, "dur": 3.5, "label": "Creating discussion.md"},
    {"kind": "pause", "card": "result", "id": "L6_RESULT", "ts": 1760.0, "tag": "LOOP 06  ·  FROM: GEMINI",
     "lines": [
         "Done — parked all smaller open decisions and datasheet checkpoints",
         "in discussion.md and linked it from AT16-UNO_CONCEPT.md §5.",
         "Next: official ATtiny1616 & CH342 datasheets and G0 parts shelf.",
     ], "hl": "linked it from AT16-UNO_CONCEPT.md §5",
     "en": "Gemini moved every open choice and datasheet check into discussion.md and linked it from the concept doc — ready for datasheets and the parts shelf next.",
     "ja": "未決事項とデータシート確認項目が discussion.md に整理され、コンセプト文書 §5 からリンクされました。次はデータシート検証と部品棚です。"},
    {"kind": "ff", "t0": 1760.0, "t1": 1812.67, "dur": 2.2, "label": "End of G0 concept session"},
    {"kind": "pause", "card": "think_final", "id": "CLOSING_THINK", "ts": 1805.0, "tag": "CLOSING  ·  G0 TAKEAWAY",
     "title": "When AI says 'yes, yes,' reset the context.", "sub": "Honest pushback is a healthy sign.",
     "en": "So far, Gemini isn't holding back on pointing out what I haven't thought through — that's a really good sign. On the flip side, the moment an AI starts saying 'yes, yes' to everything, it's probably time to reset the context. Luckily, we're not there yet.",
     "ja": "今のところ AI も遠慮なく、僕が考えていない点を指摘してきています。これはいい傾向です。逆に、僕の指示に「Yes, Yes」とそのまま従い始めたら、コンテキストをリセットする合図かもしれません。今はまだ大丈夫そうです。"},
]

PREVIEW_IDS = {"L3_THINK", "L3_RESULT", "L4_THINK", "L4_POST", "L5_THINK", "CLOSING_THINK"}


def probe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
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


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.16, tail: float = 0.42) -> tuple[float, float, float]:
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
    for st in STEPS:
        if st["kind"] != "pause":
            continue
        sid = st["id"]
        raw = AUDIO_DIR / f"{sid}_raw.wav"
        norm = AUDIO_DIR / f"{sid}.wav"
        req = CloneSynthesisRequest(
            text=st["en"], ref_audio_path=ref_audio, ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""), lang="English", speed=0.97,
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
        tail = 0.65 if st["card"] == "think_final" else (0.45 if st["card"] == "think" else 0.36)
        gain_db, fm, fmx = normalize_fixed_gain(raw, norm, lead=0.16, tail=tail)
        dur = probe_duration(norm)
        ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
        print(f"[{sid:<14}] dur={dur:5.2f}s | tries={tries} | raw={best_stats[0]:5.1f}/{best_stats[1]:5.1f} | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]")
        qa.append({"id": sid, "card": st["card"], "duration": round(dur, 4), "raw_mean_db": best_stats[0], "raw_max_db": best_stats[1], "final_mean_db": fm, "final_max_db": fmx, "tries": tries, "ok": ok})
    (AUDIO_DIR / "tts_qa.json").write_text(json.dumps(qa, indent=2, ensure_ascii=False), encoding="utf-8")
    return qa


def fnt(path: str, size: int, weight: int | None = None):
    from PIL import ImageFont
    font = ImageFont.truetype(path, size)
    if weight is not None:
        font.set_variation_by_axes([weight])
    return font


def draw_badge(d, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 17, pad_x: int = 13, pad_y: int = 5) -> int:
    font = fnt(F_MONO_B, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * pad_x
    h = (bb[3] - bb[1]) + 2 * py_val(pad_y)
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def py_val(p: int) -> int:
    return 2 * p + 4


def draw_chrome(canvas, progress: float, left_badge: str, badge_bg: tuple, badge_fg: tuple, meta_txt: str, caption: str | None) -> None:
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 66], fill=INK + (240,))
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
        d.rectangle([0, H - 124, W, H], fill=INK + (244,))
        d.rectangle([0, H - 124, W, H - 122], fill=PANEL_ALT + (255,))
        wrapped = textwrap.wrap(caption, width=86)
        fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
        tf = fnt(F_REG, fsize_c)
        lh_t = fsize_c + 9
        ty = H - 122 + (122 - len(wrapped) * lh_t) // 2
        for ln in wrapped:
            tw = int(d.textlength(ln, font=tf))
            d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
            ty += lh_t


def make_ff_overlay(t0: float, t1: float, speed: float, label: str, progress: float, out_png: Path) -> Path:
    from PIL import Image
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_chrome(ov, progress, f">> FAST-FORWARD ×{int(round(speed))}", YELLOW, INK, f"{mmss(t0)}  →  {mmss(t1)}  ·  {label}", None)
    ov.save(out_png)
    return out_png


def make_ff_audio(out_wav: Path, dur: float) -> None:
    expr = "0.030*sin(2*PI*660*t)*exp(-26*t)*between(t,0,0.16)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", f"aevalsrc='{expr}':s={SR}:c=stereo",
        str(out_wav),
    ])


def extract_freeze(ts: float, out_png: Path) -> Path:
    from PIL import Image, ImageFilter
    if out_png.exists():
        return out_png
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


def build_card(freeze_png: Path, st: dict, progress: float, out_png: Path) -> None:
    from PIL import Image, ImageDraw, ImageEnhance
    bg = Image.open(freeze_png).convert("RGB")
    bg = ImageEnhance.Brightness(bg).enhance(0.54).convert("RGBA")
    canvas = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (18, 21, 28, 102)))
    d = ImageDraw.Draw(canvas)

    cx0, cy0, cx1, cy1 = 210, 178, W - 210, H - 196
    d.rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], fill=(0, 0, 0, 118))
    d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=BORDER_S + (255,), width=2)

    card_type = st["card"]
    if card_type in ("think", "think_final"):
        header_bg = GREEN
        header_fg = WHITE
        badge_bg = WHITE
        badge_fg = GREEN
        badge_txt = "TAKEAWAY" if card_type == "think_final" else "THINK"
        # Full color-coded card header + matching thin border accent
        d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=header_bg + (255,), width=4)
        d.rectangle([cx0, cy0, cx1, cy0 + 80], fill=header_bg + (255,))
        bx_end = draw_badge(d, cx0 + 36, cy0 + 22, badge_txt, badge_bg, badge_fg, size=18, pad_x=16, pad_y=4)
        d.text((bx_end + 22, cy0 + 27), st["tag"], font=fnt(F_MONO_B, 21), fill=header_fg + (255,))

        # Editorial quote style: subtle oversized opening mark + Lora SemiBold Italic thesis + upright sans subline
        q_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        qd = ImageDraw.Draw(q_layer)
        f_quote = fnt(F_LORA_IT, 230, weight=700)
        qd.text((cx0 + 50, cy0 + 82), "\u201c", font=f_quote, fill=header_bg + (44,))
        canvas = Image.alpha_composite(canvas, q_layer)
        d = ImageDraw.Draw(canvas)

        f_title = fnt(F_LORA_IT, 62, weight=600)
        wrapped_t = textwrap.wrap(st["title"], width=34)
        ty = cy0 + 216 if len(wrapped_t) == 1 else cy0 + 180
        for ln in wrapped_t:
            d.text((cx0 + 108, ty), ln, font=f_title, fill=INK + (255,))
            ty += 82
        d.line([(cx0 + 108, ty + 20), (cx0 + 448, ty + 20)], fill=header_bg + (255,), width=5)
        d.text((cx0 + 108, ty + 54), st["sub"], font=fnt(F_REG, 31), fill=INK_SEC + (255,))
    else:
        is_post = card_type == "post"
        header_bg = YELLOW if is_post else BLUE
        header_fg = INK if is_post else WHITE
        badge_bg = INK if is_post else WHITE
        badge_fg = YELLOW if is_post else BLUE
        badge_txt = "POST" if is_post else "RESULT"
        d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=header_bg + (255,), width=4)
        d.rectangle([cx0, cy0, cx1, cy0 + 80], fill=header_bg + (255,))
        bx_end = draw_badge(d, cx0 + 36, cy0 + 22, badge_txt, badge_bg, badge_fg, size=18, pad_x=16, pad_y=4)
        d.text((bx_end + 22, cy0 + 27), st["tag"], font=fnt(F_MONO_B, 21), fill=header_fg + (255,))

        # Clean verbatim excerpt monospace body + matching soft marker highlight
        mono_sz = 26
        mf = fnt(F_MONO, mono_sz)
        mfb = fnt(F_MONO_B, mono_sz)
        hl = st.get("hl", "")
        hl_bg = YELLOW if is_post else (214, 232, 255)
        y = cy0 + 165
        for ln in st["lines"]:
            if hl and hl in ln:
                pre, post = ln.split(hl, 1)
                x = cx0 + 68
                d.text((x, y), pre, font=mf, fill=INK_SEC + (255,))
                pw = d.textbbox((0, 0), pre, font=mf)[2]
                hw = d.textbbox((0, 0), hl, font=mfb)[2]
                d.rectangle([x + pw - 3, y - 3, x + pw + hw + 3, y + mono_sz + 9], fill=hl_bg + (255,))
                d.text((x + pw, y), hl, font=mfb, fill=INK + (255,))
                d.text((x + pw + hw + 3, y), post, font=mf, fill=INK_SEC + (255,))
            else:
                d.text((cx0 + 68, y), ln, font=mf, fill=INK_SEC + (255,))
            y += 60

    d.text((cx0 + 68, cy1 - 56), f"SOURCE FRAME  ·  {mmss(st['ts'])} / 30:13", font=fnt(F_MONO, 18), fill=INK_MUTED + (255,))
    # Sync top chrome badge color with card type for instant peripheral recognition
    draw_chrome(canvas, progress, f"II {badge_txt} · {mmss(st['ts'])}", header_bg, header_fg, st["tag"], st["en"])
    canvas.convert("RGB").save(out_png)


def render_ff_segment(idx: int, st: dict, progress: float) -> Path:
    t0, t1, out_dur = st["t0"], st["t1"], st["dur"]
    src_dur = t1 - t0
    speed = src_dur / out_dur
    ov_png = CARDS_DIR / f"ff_{idx:02d}.png"
    wav = AUDIO_DIR / f"ff_{idx:02d}.wav"
    seg = SEGS_DIR / f"{idx:02d}_ff_{int(t0)}_{int(t1)}.mp4"
    make_ff_overlay(t0, t1, speed, st["label"], progress, ov_png)
    make_ff_audio(wav, out_dur)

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


def render_pause_segment(idx: int, sid: str, card_png: Path, wav: Path, dur: float) -> Path:
    seg = SEGS_DIR / f"{idx:02d}_pause_{sid}.mp4"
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
        print(f"Synthesizing DEV English monologue via {OMNIVOICE_URL}...")
        qa = synthesize_all()
        if args.tts_only:
            print("TTS-only finished.")
            return
    else:
        qa = json.loads((AUDIO_DIR / "tts_qa.json").read_text(encoding="utf-8"))

    import PIL  # noqa: F401
    segs: list[Path] = []
    srt_en, srt_ja = [], []
    cursor = 0.0
    srt_idx = 1

    for i, st in enumerate(STEPS):
        if st["kind"] == "ff":
            print(f"[{i+1:02d}/{len(STEPS)}] FF {mmss(st['t0'])}->{mmss(st['t1'])} ({st['dur']:.1f}s)")
            seg = render_ff_segment(i, st, st["t1"] / TOTAL_SRC)
            segs.append(seg)
            cursor += probe_duration(seg)
        else:
            sid = st["id"]
            wav = AUDIO_DIR / f"{sid}.wav"
            dur = probe_duration(wav)
            fr = extract_freeze(st["ts"], FRAMES_DIR / f"f_{int(st['ts'])}.png")
            card = CARDS_DIR / f"{sid}.png"
            build_card(fr, st, st["ts"] / TOTAL_SRC, card)
            if sid in PREVIEW_IDS:
                (HERE / f"preview_v4_{sid}.png").write_bytes(card.read_bytes())
            print(f"[{i+1:02d}/{len(STEPS)}] {st['card'].upper():<11} {sid:<14} @ {mmss(st['ts'])} ({dur:.2f}s)")
            seg = render_pause_segment(i, sid, card, wav, dur)
            segs.append(seg)
            actual = probe_duration(seg)
            srt_en.append(f"{srt_idx}\n{fmt_srt(cursor + 0.14)} --> {fmt_srt(cursor + actual - 0.30)}\n{st['en']}\n")
            srt_ja.append(f"{srt_idx}\n{fmt_srt(cursor + 0.14)} --> {fmt_srt(cursor + actual - 0.30)}\n{st['ja']}\n")
            srt_idx += 1
            cursor += actual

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
        "id": "00_intro",
        "version": "v2",
        "pattern": "DEV 1-voice x (THINK -> POST -> WORK -> RESULT -> ARTIFACT)",
        "source_video": SRC_VIDEO.name,
        "duration_sec": round(total_dur, 3),
        "segments": len(segs),
        "mix_audio": {"mean_db": mm, "max_db": mmx},
        "voice_qa": qa,
    }
    META_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! {OUT_MP4} ({total_dur:.2f}s / {total_dur/60:.2f} min, {OUT_MP4.stat().st_size/1024/1024:.2f} MB) | mean={mm:.1f} dB, max={mmx:.1f} dB")


if __name__ == "__main__":
    main()
