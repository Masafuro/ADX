#!/usr/bin/env python3
"""Reusable ARLE.cc Episode Title Card & Next Episode Card generator.

Outputs chunk-spec-compliant MP4s (1920x1080, 30fps, H.264 yuv420p,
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


def build_bg() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.65)
    ny = (yy - H * 0.48) / (H * 0.70)
    vign = np.exp(-(nx * nx + ny * ny) * 1.1)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 14.0 + 9.0 * vign
    bg[:, :, 1] = 17.0 + 10.0 * vign
    bg[:, :, 2] = 23.0 + 13.0 * vign
    rng = np.random.default_rng(19)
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


def make_audio(kind: str, duration: float, out_wav: Path, voice_wav: Path | None = None, lead: float = 0.45) -> None:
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
            np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 2.0 * dt)
        )
        l += sig * (1.0 - max(0.0, pan) * 0.4)
        r += sig * (1.0 + min(0.0, pan) * 0.4)

    # Lower chime slightly when DEV voice plays over it
    scale = 0.52 if voice_wav is not None else 1.0
    if kind == "title":
        tone(0.10, 130.81, 0.068 * scale, 4.2, 0.0)
        tone(0.16, 392.00, 0.042 * scale, 3.3, -0.2)
        tone(0.24, 523.25, 0.040 * scale, 3.0, 0.2)
    else:
        tone(0.10, 392.00, 0.040 * scale, 3.2, -0.2)
        tone(0.20, 523.25, 0.042 * scale, 2.8, 0.1)
        tone(0.32, 659.25, 0.034 * scale, 2.6, 0.25)

    fade_out = np.clip((duration - t) / 0.35, 0.0, 1.0)
    data = np.stack([l * fade_out, r * fade_out], axis=1)

    if voice_wav is not None:
        with wave.open(str(voice_wav), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            nch = wf.getnchannels()
        va = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        va = np.stack([va, va], axis=1) if nch == 1 else va.reshape(-1, nch)[:, :2]
        i0 = int(round(lead * SR))
        data[i0 : i0 + len(va)] += va[: max(0, n - i0)]

    pcm = (np.clip(data, -0.95, 0.95) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def render_card(kind: str, eyebrow: str, series: str, subtitle: str, ep_num: str, ep_title: str, sub_foot: str, duration: float, out_dir: Path, ja_sub: str, en_sub: str = "", voice_wav: Path | None = None, lead: float = 0.45) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / "chunk.mp4"
    prev_png = out_dir / "preview.png"
    wav_tmp = out_dir / "_tmp.wav"
    make_audio(kind, duration, wav_tmp, voice_wav=voice_wav, lead=lead)

    bg = build_bg()
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)

    # Top series badge & subtitle
    f_badge = ImageFont.truetype(F_MONO_B, 22)
    bb = d.textbbox((0, 0), eyebrow, font=f_badge)
    bw, bh = bb[2] - bb[0] + 40, bb[3] - bb[1] + 18
    bx = (W - bw) // 2
    by = 232 if (kind == "title" and series) else 285
    d.rectangle([bx, by, bx + bw, by + bh], fill=YELLOW + (255,))
    d.text((bx + 20, by + 7), eyebrow, font=f_badge, fill=INK + (255,))

    if kind == "title":
        if series:
            f_ser = ImageFont.truetype(F_BOLD, 56)
            f_sub = ImageFont.truetype(F_REG, 30)
            f_ep = ImageFont.truetype(F_BOLD, 48)
            draw_tracked(d, series, f_ser, W / 2, 336, WHITE + (255,), tracking=1.6)
            draw_tracked(d, subtitle, f_sub, W / 2, 418, (186, 200, 220, 235), tracking=1.2)
            d.line([(W / 2 - 220, 514), (W / 2 + 220, 514)], fill=YELLOW + (255,), width=4)
            f_num = ImageFont.truetype(F_MONO_B, 42)
            sy = 580
            pill_h = 64
            num_y = sy + 9
            ep_y = sy + 4
        else:
            # Slimmed episode-only title card (Card 2 of 2)
            f_num = ImageFont.truetype(F_MONO_B, 52)
            f_ep = ImageFont.truetype(F_BOLD, 58)
            sy = 434
            pill_h = 78
            num_y = sy + 11
            ep_y = sy + 6

        # Episode pill + title on one crisp centered row
        nw = d.textbbox((0, 0), ep_num, font=f_num)[2]
        tw = d.textbbox((0, 0), ep_title, font=f_ep)[2]
        gap = 30 if not series else 28
        total_w = nw + 38 + gap + tw
        sx = (W - total_w) / 2
        d.rectangle([sx, sy, sx + nw + 38, sy + pill_h], outline=YELLOW + (255,), width=3)
        d.text((sx + 19, num_y), ep_num, font=f_num, fill=YELLOW + (255,))
        d.text((sx + nw + 38 + gap, ep_y), ep_title, font=f_ep, fill=WHITE + (255,))
        if not series:
            d.line([(W / 2 - 240, 558), (W / 2 + 240, 558)], fill=YELLOW + (255,), width=4)
    else:
        f_ep = ImageFont.truetype(F_BOLD, 64)
        f_num = ImageFont.truetype(F_MONO_B, 40)
        f_foot = ImageFont.truetype(F_MONO, 25)
        draw_tracked(d, f"{ep_num}  {ep_title}", f_ep, W / 2, 420, WHITE + (255,), tracking=0.8)
        d.line([(W / 2 - 240, 536), (W / 2 + 240, 536)], fill=YELLOW + (255,), width=4)
        draw_tracked(d, sub_foot, f_foot, W / 2, 576, (188, 202, 222, 230), tracking=2.2)

    if sub_foot and kind == "title":
        f_foot = ImageFont.truetype(F_MONO, 21)
        draw_tracked(d, sub_foot, f_foot, W / 2, H - 104, (150, 164, 184, 215), tracking=3.0)

    n_frames = int(round(duration * FPS))
    prev_fi = int(round(n_frames * 0.50))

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

    txt_arr = np.array(txt, dtype=np.float32)
    bg_arr = np.array(bg.convert("RGB"), dtype=np.float32)

    for fi in range(n_frames):
        t = fi / FPS
        rev = ease_out((t - 0.12) / 0.55)
        dy = int(round((1.0 - rev) * 14))
        shifted = np.zeros_like(txt_arr)
        if dy == 0:
            shifted = txt_arr
        elif dy < H:
            shifted[dy:, :, :] = txt_arr[: H - dy, :, :]
        a = (shifted[:, :, 3:4] / 255.0) * rev
        frame = bg_arr * (1.0 - a) + shifted[:, :, :3] * a

        vis = 1.0
        if t < 0.25:
            vis = ease_out(t / 0.25)
        elif t > duration - 0.35:
            vis = 1.0 - ease_in_out((t - (duration - 0.35)) / 0.35)
        frame = np.clip(frame * vis, 0, 255).astype(np.uint8)
        if fi == prev_fi:
            Image.fromarray(frame).save(prev_png)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    wav_tmp.unlink(missing_ok=True)
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with {rc}")

    # Emit relative SRT for Japanese viewers
    def fmt_srt(s: float) -> str:
        ms = int(round(s * 1000))
        h, ms = divmod(ms, 3_600_000)
        m, ms = divmod(ms, 60_000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    en_txt = en_sub or f"{ep_num}  {ep_title}"
    (out_dir / "ja.srt").write_text(f"1\n{fmt_srt(lead if voice_wav else 0.25)} --> {fmt_srt(duration - 0.30)}\n{ja_sub}\n", encoding="utf-8")
    (out_dir / "en.srt").write_text(f"1\n{fmt_srt(lead if voice_wav else 0.25)} --> {fmt_srt(duration - 0.30)}\n{en_txt}\n", encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps({
        "kind": kind, "ep_num": ep_num, "ep_title": ep_title, "duration_sec": round(duration, 3),
        "voiced": voice_wav is not None,
        "resolution": f"{W}x{H}", "fps": FPS, "timescale": TIMESCALE, "audio": "aac 48kHz stereo 192k",
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE: {out_mp4} ({duration:.2f}s, {out_mp4.stat().st_size/1024:.1f} KB)")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--kind", choices=["title", "next"], required=True)
    p.add_argument("--eyebrow", default="")
    p.add_argument("--series", default="AI PCB Design Tutorial 2027")
    p.add_argument("--subtitle", default="PCB Design with EasyEDA Pro & Antigravity")
    p.add_argument("--ep-num", required=True)
    p.add_argument("--ep-title", required=True)
    p.add_argument("--foot", default="")
    p.add_argument("--ja-sub", required=True)
    p.add_argument("--en-sub", default="")
    p.add_argument("--voice-wav", default="")
    p.add_argument("--lead", type=float, default=0.45)
    p.add_argument("--tail", type=float, default=0.75)
    p.add_argument("--duration", type=float, default=3.8)
    p.add_argument("--out-dir", required=True)
    a = p.parse_args()
    eyebrow = a.eyebrow or ("THIS EPISODE" if a.kind == "title" else "NEXT EPISODE")
    vw = Path(a.voice_wav) if a.voice_wav else None
    dur = a.duration
    if vw is not None:
        vd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(vw)], text=True).strip())
        dur = max(dur, a.lead + vd + a.tail)
    render_card(a.kind, eyebrow, a.series, a.subtitle, a.ep_num, a.ep_title, a.foot, dur, Path(a.out_dir), a.ja_sub, en_sub=a.en_sub, voice_wav=vw, lead=a.lead)


if __name__ == "__main__":
    main()
