#!/usr/bin/env python3
"""Build 555_LED v8 mini-prototype: Archival Letters Documentary format.
Demonstrates ONE complete verbatim exchange (DEV 08:24 -> GEMINI 08:33 -> pcb_bottom.png exhibit)
using ARLE.cc white-paper archival sheets (#FFFFFF / #12151C / #F2E700 fluorescent highlighter),
smooth highlight dimming, zoomed callouts, and MINA × HANK commentary decoding between the lines.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont
except ImportError:
    Image = ImageDraw = ImageEnhance = ImageFont = None

OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
if str(OMNICAST_SRC) not in sys.path:
    sys.path.insert(0, str(OMNICAST_SRC))

from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v8"
AUDIO_OUT = BUILD_DIR / "audio"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
CHAR_DIR = VIDEO_DIR.parent.parent / "assets" / "characters"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/logo/arle-cc-white-transparent.png")
VOICE_DIR = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v8_refs")

OMNIVOICE_URL = "http://192.168.68.5:8000"
MINA_CUT = CHAR_DIR / "mina_cutout.png"
HANK_CUT = CHAR_DIR / "hank_cutout.png"

W, H = 1920, 1080
FPS = 30

# ARLE.cc official white-paper + industrial nameplate palette (ARLE-GUIDELINE-VISUAL-001!)
INK = (18, 21, 28)          # #12151C
INK_SEC = (63, 71, 84)      # #3F4754
INK_MUTED = (91, 100, 114)  # #5B6472
PAPER = (255, 255, 255)     # #FFFFFF
SURFACE = (244, 245, 247)   # #F4F5F7
BORDER_L = (216, 220, 227)  # #D8DCE3
YELLOW = (242, 231, 0)      # #F2E700 JIS Z 9103
YELLOW_SOFT = (250, 247, 130)
CYAN = (77, 196, 255)       # #4DC4FF
WHITE = (255, 255, 255)
GREEN = (0, 176, 107)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Exact verbatim texts from shoot_log.md (Beat 3)!
LETTER_DEV_LINES = [
    "The schematic looks super clean — great catch fixing the ONENETNAME warning too.",
    "I want to complete this project without looking directly at the EasyEDA UI,",
    "so please also export/generate preview images for me to review!",
    "",
    "First, please move on to the PCB layout:",
    "- 40 mm × 25 mm, 2-layer board with corner mounting holes and bottom GND copper pour.",
    "- Clean English silkscreen labels (VCC/GND on J1, LED polarity, and \"555 LED BLINKER\").",
    "- Place all parts neatly, route everything, run strict DRC, and save.",
    "- Export/render clear preview images (schematic, PCB top/bottom, and 3D view)",
    "  into a preview folder and tell me the file paths.",
    "",
    "Pause with a concise summary and the image paths once DRC passes.",
]

LETTER_GEMINI_LINES = [
    "The 40 mm × 25 mm 2-layer PCB layout is complete, saved in EasyEDA Pro (PCB1),",
    "and passes strict DRC with 0 errors, 0 warnings, and 0 unrouted nets.",
    "",
    "Routing & copper pour:",
    "- Top (GTL): VCC 20 mil; signal nets 12 mil — 0 vias needed.",
    "- Bottom (GBL): solid GND pour with thermal reliefs + short TIMING bus under U1.",
    "",
    "Preview Images (saved in previews/):",
    "- schematic.png  ·  pcb_top.png  ·  pcb_bottom.png  ·  pcb_3d_top.png  ·  pcb_3d_bottom.png",
    "",
    "All 5 images were visually inspected: C1 + stripe faces away from +, D1 cathode faces -,",
    "555 LED BLINKER v1.0 reads forward on the bottom silkscreen, and zero label overlaps.",
    "",
    "Pausing here before generating manufacturing files.",
]

BEATS = [
    {"id": "S0", "type": "splash", "image": "build/assets/splash_open.png", "duration": 2.4},
    {"id": "D1_open", "type": "shot", "doc": "dev_letter", "highlight": None, "zoom": False, "speaker": "MINA",
     "tag": "EXHIBIT 01  ·  08:24 JST  ·  FROM: DEV",
     "caption": "Let's read the actual message DEV sent to Gemini at 8:24.",
     "text": "Let's read the actual message DEV sent to Gemini at 8:24."},
    {"id": "D1_hl", "type": "shot", "doc": "dev_letter", "highlight": [1, 2], "zoom": False, "speaker": "MINA",
     "tag": "EXHIBIT 01  ·  HIGHLIGHT",
     "caption": "Look at line two right here — why add that rule to the prompt?",
     "text": "Look at line two right here — why add that rule to the prompt?"},
    {"id": "D1_zoom", "type": "shot", "doc": "dev_letter", "highlight": [1, 2], "zoom": True, "speaker": "HANK",
     "tag": "EXHIBIT 01  ·  CLOSER LOOK",
     "caption": "It forces a blind handoff. If you won't open EasyEDA, the AI has to prove the board works with rendered images.",
     "text": "It forces a blind handoff. If you won't open EasyEDA, the AI has to prove the board works with rendered images."},

    {"id": "D2_open", "type": "shot", "doc": "gemini_reply", "highlight": None, "zoom": False, "speaker": "MINA",
     "tag": "EXHIBIT 02  ·  08:33 JST  (+9 MIN)  ·  FROM: GEMINI",
     "caption": "Nine minutes later, this reply arrives on the desk.",
     "text": "Nine minutes later, this reply arrives on the desk."},
    {"id": "D2_hl", "type": "shot", "doc": "gemini_reply", "highlight": [10, 11], "zoom": True, "speaker": "HANK",
     "tag": "EXHIBIT 02  ·  BETWEEN THE LINES",
     "caption": "Most people stop at 'DRC passed.' Read the bottom note — it actually inspected the rendered pixels for forward-reading text.",
     "text": "Most people stop at DRC passed. Read the bottom note — it actually inspected the rendered pixels for forward-reading text."},

    {"id": "D3_full", "type": "shot", "doc": "exhibit_bot", "zoom": False, "speaker": "MINA",
     "tag": "ATTACHMENT  ·  pcb_bottom.png",
     "caption": "And here's the actual rendered bottom layer attached to that reply.",
     "text": "And here's the actual rendered bottom layer attached to that reply."},
    {"id": "D3_zoom", "type": "shot", "doc": "exhibit_bot", "zoom": True, "speaker": "HANK",
     "tag": "ATTACHMENT  ·  ZOOM: SILKSCREEN CHECK",
     "caption": "Right there — '555 LED BLINKER v1.0' reads forward from the bottom. Earlier it was double-mirrored. One look caught it before fab.",
     "text": "Right there — 555 LED Blinker version 1.0 reads forward from the bottom. Earlier it was double-mirrored. One look caught it before fab."},

    {"id": "S9", "type": "splash", "image": "build/assets/splash_close.png", "duration": 3.0},
]


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)], text=True).strip())


def extract_voice(spk: str) -> tuple[Path, dict]:
    dest = SCRATCH_REF / spk
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_DIR / f"{spk}.omnicast-voice.zip", "r") as zf:
        zf.extractall(dest)
    prof = json.loads((dest / "profile.json").read_text(encoding="utf-8"))
    return dest / prof.get("ref_audio", "ref_audio.wav"), prof


def synth_audio(beats: list[dict]) -> list[dict]:
    AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    client = GradioOmniVoiceClient(OMNIVOICE_URL)
    voices = {s: extract_voice(s) for s in ("MINA", "HANK")}
    speeds = {"MINA": 0.96, "HANK": 0.98}
    out = []
    cursor = 0.0

    for b in beats:
        if b["type"] == "splash":
            out.append({**b, "start": round(cursor, 3), "end": round(cursor + b["duration"], 3), "wav": None})
            cursor += b["duration"]
            continue

        spk = b["speaker"]
        ref_a, prof = voices[spk]
        raw = AUDIO_OUT / f"{b['id']}_raw.wav"
        norm = AUDIO_OUT / f"{b['id']}.wav"

        best_m, best_tmp = -999.0, raw.with_suffix(".best.wav")
        for attempt in range(1, 4):
            tmp = raw.with_suffix(f".t{attempt}.wav")
            req = CloneSynthesisRequest(text=b["text"], ref_audio_path=ref_a, ref_text="", instruct="", lang="English", speed=speeds[spk])
            client.synthesize_clone(req, tmp)
            m, mx = measure_volume(tmp)
            if m > best_m:
                best_m = m
                tmp.replace(best_tmp)
            else:
                tmp.unlink(missing_ok=True)
            if m >= -30.0 and mx >= -14.0:
                break
            print(f"  [QA retry {attempt}] {b['id']} raw={m:.1f}/{mx:.1f} dB")
        best_tmp.replace(raw)

        trimmed = norm.with_suffix(".trim.wav")
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw),
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,aformat=sample_rates=48000:channel_layouts=stereo",
            str(trimmed),
        ])
        am, amx = measure_volume(trimmed)
        gain = max(-6.0, min(14.0, -19.5 - am))
        if amx + gain > 1.5:
            gain = 1.5 - amx
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(trimmed),
            "-af", f"volume={gain:.2f}dB,alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,adelay=160|160,apad=pad_dur=0.38,aformat=sample_rates=48000:channel_layouts=stereo",
            str(norm),
        ])
        trimmed.unlink(missing_ok=True)
        fm, fmx = measure_volume(norm)
        dur = probe_duration(norm)
        print(f"[{b['id']:<8}] {spk:<4} {dur:5.2f}s | final={fm:5.1f}/{fmx:5.1f} dB")
        out.append({**b, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3), "wav": str(norm)})
        cursor += dur

    print(f"Total v8 duration: {cursor:.2f}s")
    return out


def draw_header(img: Image.Image, d: ImageDraw.ImageDraw, progress: float, tag: str, accent: tuple) -> None:
    d.rectangle([0, 0, W, 68], fill=INK + (255,))
    d.rectangle([0, 0, W, 4], fill=(38, 44, 56, 255))
    d.rectangle([0, 0, max(6, int(W * progress)), 4], fill=YELLOW + (255,))
    # Yellow precision square mark (official ARLE.cc motif!)
    d.rectangle([38, 28, 50, 40], fill=YELLOW + (255,))
    d.text((68, 23), tag, font=fnt(F_MONO, 19), fill=WHITE + (255,))
    # Logo top-right
    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 102
    lh = int(logo.height * lw / logo.width)
    img.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 38 - lw, 20))


def load_cutout(path: Path, h: int, active: bool) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    im = im.resize((int(round(im.width * (h / im.height))), h), Image.Resampling.LANCZOS)
    if not active:
        r, g, b, a = im.split()
        rgb = ImageEnhance.Color(ImageEnhance.Brightness(Image.merge("RGB", (r, g, b))).enhance(0.45)).enhance(0.50)
        r2, g2, b2 = rgb.split()
        im = Image.merge("RGBA", (r2, g2, b2, a))
    return im


def draw_sub_layer(canvas: Image.Image, speaker: str, caption: str) -> None:
    d = ImageDraw.Draw(canvas)
    mina_on = (speaker == "MINA")
    hank_on = (speaker == "HANK")
    # Dark industrial bottom band anchoring the white archival desk
    d.rectangle([0, H - 156, W, H], fill=INK + (248,))
    d.rectangle([0, H - 156, W, H - 154], fill=(42, 48, 62, 255))

    m_h = 264 if mina_on else 228
    h_h = 264 if hank_on else 228
    m_im = load_cutout(MINA_CUT, m_h, mina_on)
    h_im = load_cutout(HANK_CUT, h_h, hank_on)
    canvas.alpha_composite(m_im, (22, H - m_h + 6))
    canvas.alpha_composite(h_im, (W - h_im.width - 22, H - h_h + 6))

    col = YELLOW if mina_on else CYAN
    bx0, bx1 = 304, W - 304
    wrapped = textwrap.wrap(caption, width=70)
    tf = fnt(F_BOLD if len(wrapped) == 1 else F_REG, 27 if len(wrapped) == 1 else 24)
    lh = 32
    bh = max(100, len(wrapped) * lh + 32)
    by1 = H - 24
    by0 = by1 - bh
    d.rectangle([bx0, by0, bx1, by1], fill=(26, 30, 39, 255), outline=col + (255,), width=2)
    d.rectangle([bx0, by0, bx0 + 8, by1], fill=col + (255,))
    lbl = f"{speaker}"
    lf = fnt(F_MONO, 20)
    lw = int(d.textlength(lbl, font=lf))
    d.text((bx0 + 30, by0 + (by1 - by0 - 20) // 2 - 1), lbl, font=lf, fill=col + (255,))
    ty = by0 + (by1 - by0 - len(wrapped) * lh) // 2
    for ln in wrapped:
        d.text((bx0 + 30 + lw + 26, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh


def draw_letter_sheet(canvas: Image.Image, lines: list[str], title: str, meta: str, highlight: list[int] | None, zoom: bool) -> None:
    d = ImageDraw.Draw(canvas)
    # Archival white paper sheet on RAL 7035 industrial light gray desk!
    sx0, sy0, sx1, sy1 = 190, 96, W - 190, H - 182
    # Subtle drop shadow
    d.rectangle([sx0 + 8, sy0 + 8, sx1 + 8, sy1 + 8], fill=(210, 214, 222, 255))
    d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER_L + (255,), width=2)
    # Sheet top header strip
    d.rectangle([sx0, sy0, sx1, sy0 + 58], fill=SURFACE + (255,))
    d.rectangle([sx0, sy0 + 56, sx1, sy0 + 58], fill=INK + (255,))
    d.text((sx0 + 36, sy0 + 18), title, font=fnt(F_MONO, 20), fill=INK + (255,))
    mf = fnt(F_MONO_R, 17)
    d.text((sx1 - 36 - int(d.textlength(meta, font=mf)), sy0 + 20), meta, font=mf, fill=INK_MUTED + (255,))

    if zoom and highlight:
        # Dramatic documentary close-up: blow up ONLY the highlighted lines + 1 line context, auto-fit width!
        lo = max(0, min(highlight) - 1)
        hi = min(len(lines), max(highlight) + 2)
        sub_lines = list(enumerate(lines[lo:hi], start=lo))
        max_len = max((len(t) for _, t in sub_lines), default=40)
        # Scale font cleanly so even long lines fit comfortably inside the white sheet!
        fsize = 34 if max_len <= 64 else (28 if max_len <= 80 else 24)
        font = fnt(F_MONO, fsize)
        lh = fsize + 26
        start_y = sy0 + 58 + ((sy1 - (sy0 + 58)) - len(sub_lines) * lh) // 2
        y = start_y
        for idx, txt in sub_lines:
            is_hl = idx in highlight
            if is_hl and txt.strip():
                tw = int(d.textlength(txt, font=font))
                # Iconic fluorescent JIS yellow highlighter sweep!
                d.rectangle([sx0 + 48, y - 8, min(sx1 - 44, sx0 + 76 + tw), y + fsize + 12], fill=YELLOW + (255,))
                d.rectangle([sx0 + 36, y - 8, sx0 + 44, y + fsize + 12], fill=INK + (255,))
                d.text((sx0 + 62, y), txt, font=font, fill=INK + (255,))
            else:
                d.text((sx0 + 62, y), txt, font=font, fill=(165, 172, 184, 255))
            y += lh
        d.text((sx1 - 290, sy1 - 36), "VERBATIM EXCERPT · ZOOM", font=fnt(F_MONO_R, 15), fill=INK_MUTED + (255,))
        return

    # Full verbatim archival letter!
    font = fnt(F_MONO_R, 22)
    lh = 44
    y = sy0 + 96
    for idx, txt in enumerate(lines):
        if highlight is not None:
            if idx in highlight and txt.strip():
                tw = int(d.textlength(txt, font=font))
                d.rectangle([sx0 + 48, y - 6, min(sx1 - 44, sx0 + 66 + tw), y + 32], fill=YELLOW + (255,))
                d.text((sx0 + 56, y), txt, font=fnt(F_MONO, 22), fill=INK + (255,))
            else:
                # Dim surrounding lines so eye LOCKS onto the yellow highlighter!
                d.text((sx0 + 56, y), txt, font=font, fill=(182, 188, 198, 255))
        else:
            d.text((sx0 + 56, y), txt, font=font, fill=INK + (255,))
        y += lh


def draw_exhibit_bot(canvas: Image.Image, zoom: bool) -> None:
    d = ImageDraw.Draw(canvas)
    sx0, sy0, sx1, sy1 = 190, 96, W - 190, H - 182
    d.rectangle([sx0 + 8, sy0 + 8, sx1 + 8, sy1 + 8], fill=(210, 214, 222, 255))
    d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER_L + (255,), width=2)
    d.rectangle([sx0, sy0, sx1, sy0 + 54], fill=SURFACE + (255,))
    d.rectangle([sx0, sy0 + 52, sx1, sy0 + 54], fill=INK + (255,))
    d.text((sx0 + 32, sy0 + 16), "EXHIBIT:  pcb_bottom.png  (mirrored as viewed from bottom)", font=fnt(F_MONO, 18), fill=INK + (255,))

    im = Image.open(PREVIEW_DIR / "pcb_bottom.png").convert("RGBA")
    # Crop out built-in dark header
    im = im.crop((0, 72, im.width, im.height))
    box = (sx0 + 28, sy0 + 74, sx1 - 28, sy1 - 22)
    bw, bh = box[2] - box[0], box[3] - box[1]

    if zoom:
        # Zoom straight onto the "555 LED BLINKER v1.0" bottom silkscreen region!
        iw, ih = im.size
        crop = im.crop((int(iw * 0.25), int(ih * 0.08), int(iw * 0.75), int(ih * 0.36)))
        scale = min(bw / crop.width, bh / crop.height)
        nw, nh = int(crop.width * scale), int(crop.height * scale)
        px = box[0] + (bw - nw) // 2
        py = box[1] + (bh - nh) // 2
        canvas.alpha_composite(crop.resize((nw, nh), Image.Resampling.LANCZOS), (px, py))
        # Crisp yellow highlighter callout box hugging "555 LED BLINKER v1.0"
        d.rectangle([px + int(nw * 0.19), py + int(nh * 0.15), px + int(nw * 0.81), py + int(nh * 0.34)], outline=YELLOW + (255,), width=7)
        d.rectangle([px + int(nw * 0.19), py + int(nh * 0.36), px + int(nw * 0.59), py + int(nh * 0.49)], fill=INK + (242,))
        d.text((px + int(nw * 0.21), py + int(nh * 0.39)), "READS FORWARD  ·  MIRROR FIX OK", font=fnt(F_MONO, 20), fill=YELLOW + (255,))
    else:
        scale = min(bw / im.width, bh / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (box[0] + (bw - nw) // 2, box[1] + (bh - nh) // 2))


def render_frame(b: dict, progress: float, out_png: Path) -> None:
    # RAL 7035 industrial light gray paper desk (matches ARLE.cc official guideline!)
    canvas = Image.new("RGBA", (W, H), SURFACE + (255,))
    d = ImageDraw.Draw(canvas)
    # Faint blueprint dots on desk
    for x in range(40, W, 60):
        for y in range(88, H - 160, 60):
            d.rectangle([x, y, x + 2, y + 2], fill=(214, 219, 228, 255))

    doc = b["doc"]
    if doc == "dev_letter":
        draw_letter_sheet(canvas, LETTER_DEV_LINES, "MESSAGE 03  ·  FROM: DEV", "2026-12-22  08:24 JST  ·  shoot_log.md", b.get("highlight"), b.get("zoom", False))
    elif doc == "gemini_reply":
        draw_letter_sheet(canvas, LETTER_GEMINI_LINES, "REPLY 03  ·  FROM: GEMINI", "2026-12-22  08:33 JST  (+9 min)", b.get("highlight"), b.get("zoom", False))
    elif doc == "exhibit_bot":
        draw_exhibit_bot(canvas, b.get("zoom", False))

    col = YELLOW if b["speaker"] == "MINA" else CYAN
    draw_header(canvas, d, progress, b["tag"], col)
    draw_sub_layer(canvas, b["speaker"], b["caption"])
    canvas.save(out_png)


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def main() -> None:
    phase = sys.argv[1] if len(sys.argv) > 1 else "all"
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)
    tl_path = BUILD_DIR / "timeline_v8.json"

    if phase in ("all", "audio"):
        timeline = synth_audio(BEATS)
        total_dur = timeline[-1]["end"]
        tl_path.write_text(json.dumps({"total_duration": round(total_dur, 3), "beats": timeline}, indent=2, ensure_ascii=False), encoding="utf-8")
        if phase == "audio":
            return

    data = json.loads(tl_path.read_text(encoding="utf-8"))
    timeline = data["beats"]
    total_dur = float(data["total_duration"])

    seg_files = []
    for b in timeline:
        bid = b["id"]
        dur = float(b["duration"])
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        if b["type"] == "splash":
            vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, dur-0.40):.2f}:d=0.40"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(VIDEO_DIR / b["image"]),
                 "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])
        else:
            prog = (b["start"] + dur * 0.5) / total_dur
            png = CARDS_DIR / f"{bid}.png"
            render_frame(b, prog, png)
            vf = f"scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.14,fade=t=out:st={max(0.0, dur-0.12):.2f}:d=0.12,format=yuv420p"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(png),
                 "-i", b["wav"], "-vf", vf,
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")
    out_final = BUILD_DIR / "555_LED_v8_letters_en.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_final)])
    print(f"\nDONE! v8 Archival Letters Prototype: {out_final}")


if __name__ == "__main__":
    main()
