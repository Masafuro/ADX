#!/usr/bin/env python3
"""Reusable ARLE.cc Series Title & Prerequisites Card generator (Card 1 of 2).

Displays:
  - Series title: AI PCB Design Tutorial 2027
  - Subtitle:     PCB Design with EasyEDA Pro & Antigravity
  - 3 crisp prerequisite rows revealed in sync with DEV voiceover line 2:
      01 Google Antigravity IDE
      02 EasyEDA Pro (Desktop)
      03 EasyEDA Pro MCP Setup (Ask Gemini)

Outputs chunk-spec-compliant MP4 (1920x1080, 30fps, H.264 High yuv420p,
time_base 1/15360, AAC 48kHz stereo 192k, +faststart) ready for `-c copy` concat.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
SR = 48000
TIMESCALE = 15360

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

YELLOW = (242, 231, 0)
INK = (18, 21, 28)
WHITE = (255, 255, 255)
PANEL = (27, 32, 44)
PANEL_BORDER = (58, 68, 88)
MUTED = (182, 196, 218)


def ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def draw_tracked(d: ImageDraw.ImageDraw, text: str, font, cx: float, y: float, fill: tuple, tracking: float = 0.0) -> float:
    advs = [font.getlength(ch) for ch in text]
    tw = sum(advs) + tracking * max(0, len(text) - 1)
    x = cx - tw / 2.0
    for ch, adv in zip(text, advs):
        d.text((x, y), ch, font=font, fill=fill)
        x += adv + tracking
    return tw


def probe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def build_bg() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.65)
    ny = (yy - H * 0.48) / (H * 0.70)
    vign = np.exp(-(nx * nx + ny * ny) * 1.1)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 14.0 + 9.0 * vign
    bg[:, :, 1] = 17.0 + 10.0 * vign
    bg[:, :, 2] = 23.0 + 13.0 * vign
    rng = np.random.default_rng(23)
    bg += rng.uniform(-0.6, 0.6, size=bg.shape).astype(np.float32)
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([0, 0, W, 8], fill=YELLOW + (255,))
    step = 64
    for y in range(step, H, step):
        for x in range(step, W, step):
            maj = ((x // step) % 4 == 0) and ((y // step) % 4 == 0)
            r = 2 if maj else 1
            d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 200, 218, 22 if maj else 10))
    m, tl = 50, 24
    tc = (160, 170, 188, 90)
    for cx, cy, sx, sy in [(m, m + 4, 1, 1), (W - m, m + 4, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(cx, cy), (cx + sx * tl, cy)], fill=tc, width=1)
        d.line([(cx, cy), (cx, cy + sy * tl)], fill=tc, width=1)
    return Image.alpha_composite(img, ov)


def load_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        nch = wf.getnchannels()
    va = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return np.stack([va, va], axis=1) if nch == 1 else va.reshape(-1, nch)[:, :2]


def make_audio(duration: float, line1_wav: Path, line2_wav: Path, t1: float, t2: float, out_wav: Path) -> None:
    n = int(round(duration * SR))
    t = np.arange(n, dtype=np.float32) / SR
    l = np.zeros(n, dtype=np.float32)
    r = np.zeros(n, dtype=np.float32)

    def tone(t0: float, freq: float, gain: float, decay: float, pan: float = 0.0) -> None:
        nonlocal l, r
        dt = np.maximum(0.0, t - t0)
        act = (t >= t0).astype(np.float32)
        att = np.clip(dt / 0.008, 0.0, 1.0)
        sig = gain * act * att * np.exp(-decay * dt) * (
            np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt)
        )
        l += sig * (1.0 - max(0.0, pan) * 0.4)
        r += sig * (1.0 + min(0.0, pan) * 0.4)

    # Subtle ducked opening & transition chimes
    tone(0.10, 130.81, 0.036, 4.2, 0.0)
    tone(0.16, 392.00, 0.022, 3.4, -0.2)
    tone(0.24, 523.25, 0.021, 3.0, 0.2)
    tone(max(0.0, t2 - 0.12), 440.00, 0.015, 4.5, 0.0)

    fade_out = np.clip((duration - t) / 0.35, 0.0, 1.0)
    data = np.stack([l * fade_out, r * fade_out], axis=1)

    for wpath, t0 in [(line1_wav, t1), (line2_wav, t2)]:
        va = load_wav(wpath)
        i0 = int(round(t0 * SR))
        data[i0 : i0 + len(va)] += va[: max(0, n - i0)]

    pcm = (np.clip(data, -0.95, 0.95) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def render_layers(series: str, subtitle: str, foot: str) -> tuple[Image.Image, list[Image.Image]]:
    # Layer 0: header (eyebrow + series title + subtitle + divider + footer)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(top)

    eyebrow = "ABOUT THIS SERIES"
    f_badge = ImageFont.truetype(F_MONO_B, 22)
    bb = d.textbbox((0, 0), eyebrow, font=f_badge)
    bw, bh = bb[2] - bb[0] + 40, bb[3] - bb[1] + 18
    bx, by = (W - bw) // 2, 146
    d.rectangle([bx, by, bx + bw, by + bh], fill=YELLOW + (255,))
    d.text((bx + 20, by + 7), eyebrow, font=f_badge, fill=INK + (255,))

    f_ser = ImageFont.truetype(F_BOLD, 60)
    f_sub = ImageFont.truetype(F_REG, 30)
    draw_tracked(d, series, f_ser, W / 2, 234, WHITE + (255,), tracking=1.6)
    draw_tracked(d, subtitle, f_sub, W / 2, 318, MUTED + (240,), tracking=1.1)
    d.line([(W / 2 - 260, 404), (W / 2 + 260, 404)], fill=YELLOW + (255,), width=4)

    f_lbl = ImageFont.truetype(F_MONO_B, 20)
    draw_tracked(d, "BEFORE WE START  ·  REQUIREMENTS", f_lbl, W / 2, 444, YELLOW + (235,), tracking=2.6)

    f_foot = ImageFont.truetype(F_MONO, 21)
    draw_tracked(d, foot, f_foot, W / 2, H - 96, (150, 164, 184, 215), tracking=3.0)

    # Layers 1..3: 3 crisp stacked prerequisite rows
    items = [
        ("01", "Google Antigravity IDE", "AI-collaborative workspace guiding the design flow"),
        ("02", "EasyEDA Pro (Desktop Edition)", "Local desktop client — schematic & PCB layout"),
        ("03", "EasyEDA Pro MCP Setup", "Not covered here — ask Gemini inside Antigravity"),
    ]
    row_w, row_h, gap = 1140, 102, 22
    rx = (W - row_w) // 2
    ry0 = 504
    f_idx = ImageFont.truetype(F_MONO_B, 28)
    f_title = ImageFont.truetype(F_BOLD, 30)
    f_desc = ImageFont.truetype(F_REG, 24)

    rows: list[Image.Image] = []
    for i, (idx, ttl, desc) in enumerate(items):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(layer)
        y = ry0 + i * (row_h + gap)
        rd.rectangle([rx, y, rx + row_w, y + row_h], fill=PANEL + (235,), outline=PANEL_BORDER + (255,), width=2)
        rd.rectangle([rx, y, rx + 8, y + row_h], fill=YELLOW + (255,))
        rd.text((rx + 36, y + 32), idx, font=f_idx, fill=YELLOW + (255,))
        rd.line([(rx + 102, y + 22), (rx + 102, y + row_h - 22)], fill=PANEL_BORDER + (255,), width=2)
        rd.text((rx + 132, y + 17), ttl, font=f_title, fill=WHITE + (255,))
        rd.text((rx + 132, y + 58), desc, font=f_desc, fill=MUTED + (235,))
        rows.append(layer)

    return top, rows


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", required=True)
    p.add_argument("--line1-wav", required=True)
    p.add_argument("--line2-wav", required=True)
    p.add_argument("--series", default="AI PCB Design Tutorial 2027")
    p.add_argument("--subtitle", default="PCB Design with EasyEDA Pro & Antigravity")
    p.add_argument("--foot", default="OPEN HARDWARE  ·  FIELD NOTES  ·  ARLE.CC")
    p.add_argument("--lead", type=float, default=0.45)
    p.add_argument("--gap", type=float, default=0.42)
    p.add_argument("--tail", type=float, default=0.80)
    a = p.parse_args()

    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    l1w, l2w = Path(a.line1_wav), Path(a.line2_wav)
    d1, d2 = probe_dur(l1w), probe_dur(l2w)
    t1 = a.lead
    t2 = t1 + d1 + a.gap
    duration = t2 + d2 + a.tail

    out_mp4 = out_dir / "chunk.mp4"
    wav_tmp = out_dir / "_tmp.wav"
    make_audio(duration, l1w, l2w, t1, t2, wav_tmp)

    bg_arr = np.array(build_bg().convert("RGB"), dtype=np.float32)
    top_layer, row_layers = render_layers(a.series, a.subtitle, a.foot)
    top_arr = np.array(top_layer, dtype=np.float32)
    row_arrs = [np.array(rl, dtype=np.float32) for rl in row_layers]

    def blend_shifted(base: np.ndarray, layer: np.ndarray, rev: float, max_dy: int = 14) -> np.ndarray:
        if rev <= 0.001:
            return base
        dy = int(round((1.0 - rev) * max_dy))
        if dy == 0:
            sh = layer
        elif dy < H:
            sh = np.zeros_like(layer)
            sh[dy:, :, :] = layer[: H - dy, :, :]
        else:
            return base
        alpha = (sh[:, :, 3:4] / 255.0) * rev
        return base * (1.0 - alpha) + sh[:, :, :3] * alpha

    n_frames = int(round(duration * FPS))
    prev1_fi = int(round((t1 + 1.2) * FPS))
    prev2_fi = int(round((t2 + min(d2 - 0.5, 2.8)) * FPS))

    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(wav_tmp),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for fi in range(n_frames):
        t = fi / FPS
        frame = blend_shifted(bg_arr, top_arr, ease_out((t - 0.12) / 0.50), max_dy=12)
        # Reveal prerequisite rows right as line 2 starts (softly staggered)
        for i, rarr in enumerate(row_arrs):
            rt = t2 - 0.10 + i * 0.22
            frame = blend_shifted(frame, rarr, ease_out((t - rt) / 0.45), max_dy=14)
        vis = 1.0
        if t < 0.25:
            vis = ease_out(t / 0.25)
        elif t > duration - 0.35:
            vis = 1.0 - ease_in_out((t - (duration - 0.35)) / 0.35)
        frame_u8 = np.clip(frame * vis, 0, 255).astype(np.uint8)
        if fi == prev1_fi:
            Image.fromarray(frame_u8).save(out_dir / "preview_01_title.png")
        if fi == prev2_fi:
            Image.fromarray(frame_u8).save(out_dir / "preview.png")
        proc.stdin.write(frame_u8.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    wav_tmp.unlink(missing_ok=True)
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with {rc}")

    en_srt = (
        f"1\n{fmt_srt(t1)} --> {fmt_srt(t1 + d1)}\n"
        "AI PCB Design Tutorial 2027. PCB design with EasyEDA Pro and Antigravity.\n\n"
        f"2\n{fmt_srt(t2)} --> {fmt_srt(t2 + d2)}\n"
        "This series uses Google Antigravity and the Desktop edition of EasyEDA Pro. For MCP setup, just ask Gemini inside Antigravity.\n"
    )
    ja_srt = (
        f"1\n{fmt_srt(t1)} --> {fmt_srt(t1 + d1)}\n"
        "AI PCB Design Tutorial 2027。EasyEDA Pro と Antigravity で進める基板設計。\n\n"
        f"2\n{fmt_srt(t2)} --> {fmt_srt(t2 + d2)}\n"
        "このシリーズでは Antigravity と EasyEDA Pro デスクトップ版を使います。MCP の設定は Antigravity 内の Gemini に聞いてみてください。\n"
    )
    (out_dir / "en.srt").write_text(en_srt, encoding="utf-8")
    (out_dir / "ja.srt").write_text(ja_srt, encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps({
        "kind": "series_title",
        "series": a.series,
        "subtitle": a.subtitle,
        "duration_sec": round(duration, 3),
        "t1": round(t1, 3), "d1": round(d1, 3),
        "t2": round(t2, 3), "d2": round(d2, 3),
        "voiced": True,
        "resolution": f"{W}x{H}", "fps": FPS, "timescale": TIMESCALE, "audio": "aac 48kHz stereo 192k",
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE: {out_mp4} ({duration:.2f}s, {out_mp4.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
