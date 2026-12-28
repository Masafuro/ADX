#!/usr/bin/env python3
"""Build reusable, episode-agnostic ARLE.cc splash chunks for the chunk pipeline.

Outputs (under assets/splash/common/):
  00_splash_open/chunk.mp4   (2.80s, 1920x1080, 30fps, H.264 + AAC 48kHz stereo)
  07_splash_close/chunk.mp4  (3.40s, 1920x1080, 30fps, H.264 + AAC 48kHz stereo)

Supports --theme dark|white (default: dark, matching ARLE.cc #12151C + #F2E700).
Does NOT modify legacy splash_open.png / splash_close.png (555_LED archive).
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[5]
LOGO_WHITE = REPO_ROOT / "brand" / "arle-cc" / "logo" / "arle-cc-white-transparent.png"
LOGO_BLACK = REPO_ROOT / "brand" / "arle-cc" / "logo" / "arle-cc-black-transparent.png"
BANNER_BG = REPO_ROOT / "brand" / "arle-cc" / "youtube-banner-draft" / "background_lowangle_pcb_raw.jpg"

W, H = 1920, 1080
FPS = 30
SR = 48000
TIMESCALE = 15360

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

YELLOW = (242, 231, 0)     # #F2E700 JIS Z 9103
INK = (18, 21, 28)         # #12151C


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def draw_tracked_text(
    d: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    center_x: float,
    y: float,
    fill: tuple,
    tracking: float = 0.0,
) -> float:
    advs = [font.getlength(ch) for ch in text]
    total_w = sum(advs) + tracking * max(0, len(text) - 1)
    x = center_x - total_w / 2.0
    for ch, adv in zip(text, advs):
        d.text((x, y), ch, font=font, fill=fill)
        x += adv + tracking
    return total_w


def draw_d3_mark(mark_h: int, color: tuple = (248, 250, 252, 255)) -> Image.Image:
    """Render the D3 monoline corner mark matching brand/arle-cc/youtube-mark-draft."""
    ms = mark_h * 4
    img = Image.new("RGBA", (ms, ms), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = ms / 13.71

    def px(x: float, y: float) -> tuple[float, float]:
        return ((x + 6.01) * u, (y + 6.21) * u)

    ox0, oy0 = -4.9, -5.1
    R, t, arm = 4.0, 1.22, 12.1
    hw = t / 2.0

    band = [px(ox0 - hw, oy0 + arm), px(ox0 - hw, oy0 + R)]
    for i in range(81):
        a = math.radians(180.0 + 90.0 * i / 80.0)
        band.append(px(ox0 + R + (R + hw) * math.cos(a), oy0 + R + (R + hw) * math.sin(a)))
    band.extend([px(ox0 + arm, oy0 - hw), px(ox0 + arm, oy0 + hw)])
    for i in range(80, -1, -1):
        a = math.radians(180.0 + 90.0 * i / 80.0)
        band.append(px(ox0 + R + (R - hw) * math.cos(a), oy0 + R + (R - hw) * math.sin(a)))
    band.extend([px(ox0 + hw, oy0 + R), px(ox0 + hw, oy0 + arm)])
    d.polygon(band, fill=color)

    cx, cy = px(1.1, 0.9)
    ro, ri = (3.0 + hw) * u, (3.0 - hw) * u
    d.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=color)
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=(0, 0, 0, 0))
    return img.resize((mark_h, mark_h), Image.Resampling.LANCZOS)


def tint_rgba(im: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    solid = Image.new("RGBA", im.size, rgb + (255,))
    solid.putalpha(im.split()[3])
    return solid


def load_banner_lockup(wm_h: int = 122, gap: int = 38) -> Image.Image:
    fg = (248, 250, 252)
    raw = Image.open(LOGO_WHITE).convert("RGBA")
    wm_w = int(round(raw.width * (wm_h / raw.height)))
    wm = tint_rgba(raw.resize((wm_w, wm_h), Image.Resampling.LANCZOS), fg)
    mark = draw_d3_mark(int(round(wm_h * 1.05)), fg + (255,))
    lh = max(mark.height, wm.height)
    lockup = Image.new("RGBA", (mark.width + gap + wm.width, lh), (0, 0, 0, 0))
    lockup.paste(mark, (0, (lh - mark.height) // 2), mark)
    lockup.paste(wm, (mark.width + gap, (lh - wm.height) // 2), wm)
    return lockup


def build_background(theme: str) -> Image.Image:
    if theme == "banner":
        bg = Image.open(BANNER_BG).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        bg = ImageEnhance.Brightness(bg).enhance(0.84)
        bg = ImageEnhance.Contrast(bg).enhance(1.08)
        base = Image.alpha_composite(bg.convert("RGBA"), Image.new("RGBA", (W, H), (10, 13, 18, 56)))
        # Subtle radial edge darkening to keep center lockup razor sharp
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W * 0.5) / (W * 0.62)
        ny = (yy - H * 0.48) / (H * 0.68)
        edge = np.clip((nx * nx + ny * ny) * 0.35, 0.0, 0.35)
        arr = np.array(base.convert("RGB"), dtype=np.float32) * (1.0 - edge[:, :, None])
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    is_dark = theme == "dark"
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.65)
    ny = (yy - H * 0.48) / (H * 0.70)
    vign = np.exp(-(nx * nx + ny * ny) * 1.1)

    bg = np.zeros((H, W, 3), dtype=np.float32)
    if is_dark:
        # #0E1117 outer -> #161A23 center (deep industrial slate)
        bg[:, :, 0] = 14.0 + 8.0 * vign
        bg[:, :, 1] = 17.0 + 9.0 * vign
        bg[:, :, 2] = 23.0 + 12.0 * vign
    else:
        bg[:, :, 0] = 238.0 + 17.0 * vign
        bg[:, :, 1] = 240.0 + 15.0 * vign
        bg[:, :, 2] = 244.0 + 11.0 * vign

    rng = np.random.default_rng(7)
    bg += rng.uniform(-0.6, 0.6, size=bg.shape).astype(np.float32)
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Top JIS safety-yellow bar (matches ARLE.cc splash identity)
    bar_h = 8
    d.rectangle([0, 0, W, bar_h], fill=YELLOW + (255,))

    # Subtle industrial dot matrix (64px pitch — avoids Mach-band stripes)
    step = 64
    for y in range(step, H, step):
        for x in range(step, W, step):
            major = ((x // step) % 4 == 0) and ((y // step) % 4 == 0)
            if is_dark:
                c = (190, 200, 218, 22 if major else 10)
            else:
                c = (50, 60, 76, 26 if major else 12)
            r = 2 if major else 1
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    # Clean corner ticks
    m = 50
    tl = 24
    tc = (160, 170, 188, 90) if is_dark else (80, 92, 110, 110)
    for cx, cy, sx, sy in [(m, m + 4, 1, 1), (W - m, m + 4, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(cx, cy), (cx + sx * tl, cy)], fill=tc, width=1)
        d.line([(cx, cy), (cx, cy + sy * tl)], fill=tc, width=1)

    return Image.alpha_composite(img, overlay)


def load_logo(theme: str, target_w: int = 620) -> Image.Image:
    p = LOGO_WHITE if theme == "dark" else LOGO_BLACK
    raw = Image.open(p).convert("RGBA")
    bb = raw.getbbox()
    if bb:
        raw = raw.crop(bb)
    lh = int(round(target_w * (raw.height / raw.width)))
    return raw.resize((target_w, lh), Image.Resampling.LANCZOS)


def apply_alpha(img: Image.Image, factor: float) -> Image.Image:
    if factor >= 0.999:
        return img
    if factor <= 0.001:
        return Image.new("RGBA", img.size, (0, 0, 0, 0))
    out = img.copy()
    a = np.array(out.getchannel("A"), dtype=np.float32) * factor
    out.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), mode="L"))
    return out


def make_audio(kind: str, duration: float, out_wav: Path) -> None:
    """Restrained industrial chime: crisp wake pulse (open) / warm resolve (close)."""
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
            np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.0 * dt)
        )
        l += sig * (1.0 - max(0.0, pan) * 0.4)
        r += sig * (1.0 + min(0.0, pan) * 0.4)

    if kind == "open":
        # Subtle warm bass thump + crisp rising double tick
        tone(0.14, 110.0, 0.075, 5.2, 0.0)
        tone(0.22, 440.0, 0.048, 4.0, -0.25)
        tone(0.32, 659.25, 0.042, 3.6, 0.25)
        tone(0.55, 880.0, 0.018, 4.5, 0.0)
    else:
        # Warm resolving descending pair
        tone(0.18, 659.25, 0.044, 2.8, -0.2)
        tone(0.34, 440.0, 0.048, 2.3, 0.2)
        tone(0.34, 220.0, 0.055, 2.1, 0.0)

    # Gentle tail fade so zero click at chunk boundary
    fade_out = np.clip((duration - t) / 0.30, 0.0, 1.0)
    data = np.stack([l * fade_out, r * fade_out], axis=1)
    pcm = (np.clip(data, -0.95, 0.95) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def render_splash(kind: str, theme: str, duration: float, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    is_banner = theme == "banner"
    is_dark = theme in ("dark", "banner")
    out_mp4 = out_dir / "chunk.mp4"
    preview_png = out_dir / "preview.png"
    meta_json = out_dir / "meta.json"
    wav_tmp = out_dir / "_audio_tmp.wav"

    make_audio(kind, duration, wav_tmp)
    bg_rgba = build_background(theme)
    if is_banner:
        logo = load_banner_lockup(wm_h=118, gap=36)
        lw, lh = logo.size
        # Lift open splash slightly so the wider subtitle clears the caliper & PCB cleanly
        logo_y = int(H * (0.37 if kind == "open" else 0.455)) - lh // 2
    else:
        logo = load_logo(theme, target_w=610)
        lw, lh = logo.size
        logo_y = int(H * 0.435) - lh // 2

    # Soft subtle logo backlight on dark/banner themes
    logo_glow = None
    if is_dark:
        pad = 90
        gs = Image.new("RGBA", (lw + pad * 2, lh + pad * 2), (0, 0, 0, 0))
        wf = Image.new("RGBA", (lw, lh), (0, 0, 0, 120) if is_banner else (255, 255, 255, 72))
        gs.paste(wf, (pad, pad), logo.getchannel("A"))
        logo_glow = gs.filter(ImageFilter.GaussianBlur(radius=28))

    # Text layers
    f_title = ImageFont.truetype(F_BOLD, 28 if is_banner else 38)
    f_url = ImageFont.truetype(F_MONO_B, 32 if is_banner else 34)
    f_foot = ImageFont.truetype(F_MONO, 19 if is_banner else 20)

    fg_main = (248, 250, 252, 255) if is_dark else INK + (255,)
    fg_muted = (203, 213, 225, 235) if is_banner else ((158, 170, 188, 225) if is_dark else (75, 85, 102, 230))
    accent_url = (248, 250, 252, 255) if is_banner else (YELLOW + (255,) if is_dark else INK + (255,))
    rule_col = (248, 250, 252, 190) if is_banner else YELLOW + (255,)

    txt_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(txt_layer)

    if kind == "open":
        y_sub = logo_y + lh + (52 if is_banner else 76)
        draw_tracked_text(dt, "AI PCB DESIGN TUTORIAL 2027", f_title, W / 2, y_sub, fg_main, tracking=3.2 if is_banner else 4.5)
        foot_txt = "OPEN BOARD.  OPEN ENCLOSURE.  OPEN CONTROL." if is_banner else "FIELD NOTES  ·  OPEN HARDWARE"
        draw_tracked_text(dt, foot_txt, f_foot, W / 2, H - 90, fg_muted, tracking=3.8)
    else:
        y_sub = logo_y + lh + (58 if is_banner else 76)
        draw_tracked_text(dt, "https://arle.cc", f_url, W / 2, y_sub, accent_url, tracking=3.5)
        draw_tracked_text(dt, "AI PCB DESIGN TUTORIAL 2027  ·  FURUKAWA KIKAKU", f_foot, W / 2, H - 90, fg_muted, tracking=3.2)

    n_frames = int(round(duration * FPS))
    fade_target = 0.0 if is_dark else 255.0
    preview_fi = int(round(n_frames * 0.52))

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
        frame = bg_rgba.copy()

        # Staggered logo & rule reveal
        rev_logo = ease_out_cubic((t - 0.08) / 0.55)
        rev_line = ease_out_cubic((t - 0.18) / 0.65)
        rev_txt = ease_out_cubic((t - 0.28) / 0.58)

        # Small JIS yellow square marker above logo (legacy dark/white themes only)
        if not is_banner:
            sq = 14
            sq_y = logo_y - 54
            if rev_logo > 0.02:
                sd = ImageDraw.Draw(frame)
                a_sq = int(255 * rev_logo)
                sd.rectangle([W // 2 - sq // 2, sq_y, W // 2 + sq // 2, sq_y + sq], fill=YELLOW + (a_sq,))

        # Logo subtle scale settle (1.03 -> 1.00)
        scale = 1.0 + 0.028 * (1.0 - rev_logo)
        sw = int(round(lw * scale))
        sh = int(round(lh * scale))
        lx = (W - sw) // 2
        ly = (int(H * (0.37 if kind == "open" else 0.455)) if is_banner else int(H * 0.435)) - sh // 2

        if logo_glow is not None:
            pad = 90
            gw_s = int(round(logo_glow.width * scale))
            gh_s = int(round(logo_glow.height * scale))
            lg = logo_glow.resize((gw_s, gh_s), Image.Resampling.BILINEAR)
            glow_a = 0.85 if is_banner else 0.65
            frame.alpha_composite(apply_alpha(lg, rev_logo * glow_a), (lx - int(round(pad * scale)), ly - int(round(pad * scale))))

        l_cur = logo.resize((sw, sh), Image.Resampling.LANCZOS) if abs(scale - 1.0) > 1e-3 else logo
        frame.alpha_composite(apply_alpha(l_cur, rev_logo), (lx, ly))

        # Expanding hairline rule below logo
        half_r = (180 if is_banner else 128) * rev_line
        if half_r > 2:
            rd = ImageDraw.Draw(frame)
            ry = logo_y + lh + (28 if is_banner else 38)
            rd.line([(W / 2 - half_r, ry), (W / 2 + half_r, ry)], fill=rule_col, width=2 if is_banner else 4)

        # Text fade + tiny upward settle
        dy = int(round((1.0 - rev_txt) * 10))
        if rev_txt > 0.01:
            shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            shifted.paste(txt_layer, (0, dy))
            frame = Image.alpha_composite(frame, apply_alpha(shifted, rev_txt))

        # Clean master fade-in / fade-out
        vis = 1.0
        if t < 0.25:
            vis = ease_out_cubic(t / 0.25)
        elif t > duration - 0.35:
            vis = 1.0 - ease_in_out_cubic((t - (duration - 0.35)) / 0.35)

        rgb = frame.convert("RGB")
        if vis < 0.999:
            arr_f = np.array(rgb, dtype=np.float32)
            arr = (arr_f * vis + fade_target * (1.0 - vis)).astype(np.uint8)
        else:
            arr = np.array(rgb, dtype=np.uint8)

        if fi == preview_fi:
            Image.fromarray(arr).save(preview_png)

        proc.stdin.write(arr.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    wav_tmp.unlink(missing_ok=True)
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with {rc}")

    meta = {
        "id": "00_splash_open" if kind == "open" else "07_splash_close",
        "kind": kind,
        "theme": theme,
        "duration_sec": duration,
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "timescale": TIMESCALE,
        "audio": "aac 48kHz stereo 192k",
        "chapter_en": "Opening" if kind == "open" else "Closing",
        "chapter_ja": "オープニング" if kind == "open" else "エンディング",
        "visibility": "public",
    }
    meta_json.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE: {out_mp4} ({duration:.2f}s, {out_mp4.stat().st_size/1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--theme", choices=["banner", "dark", "white"], default="banner")
    args = parser.parse_args()
    render_splash("open", args.theme, 2.80, HERE / "00_splash_open")
    render_splash("close", args.theme, 3.40, HERE / "07_splash_close")


if __name__ == "__main__":
    main()
