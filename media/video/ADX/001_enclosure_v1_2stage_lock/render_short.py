#!/usr/bin/env python3
"""Render ADX Short 001 (1080x1920, 30fps, H.264 + AAC 48kHz stereo).

Combines:
- Vertical ARLE.cc industrial nameplate framing (#12151C / #F2E700 / #FFFFFF / #00B06B)
- Selected cuts of hardware/SANDBOX/Enclosure/v1_3slot/result/DJI_20261229073930_0015_D.MP4
- Extracted real click SFX synced to exact visual snap frames
- OmniVoice DEV narration (audio/L1..L5.wav)
"""

from __future__ import annotations

import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
SRC_VIDEO = REPO_ROOT / "hardware" / "SANDBOX" / "Enclosure" / "v1_3slot" / "result" / "DJI_20261229073930_0015_D.MP4"
PHOTO_FRONT = REPO_ROOT / "hardware" / "SANDBOX" / "Enclosure" / "v1_3slot" / "result" / "adx_enclosure_v1_slot_front.jpg"
PHOTO_TOP = REPO_ROOT / "hardware" / "SANDBOX" / "Enclosure" / "v1_3slot" / "result" / "adx_enclosure_v1_slot_top.jpg"
LOGO_WHITE = REPO_ROOT / "brand" / "arle-cc" / "logo" / "arle-cc-white-transparent.png"
AUDIO_DIR = HERE / "audio"
SFX_DIR = HERE / "sfx"
OUT_DIR = HERE / "output"
OUT_MP4 = OUT_DIR / "adx_short_001_2stage_lock.mp4"

W, H = 1080, 1920
FPS = 30
SR = 48000

# Video viewport inside 1080x1920 canvas
VP_Y0 = 420
VP_H = 1020
VP_Y1 = VP_Y0 + VP_H  # 1440

# ARLE.cc Design Tokens
INK = (18, 21, 28)          # #12151C
PANEL = (26, 30, 40)        # #1A1E28
BORDER = (46, 53, 68)       # #2E3544
WHITE = (255, 255, 255)
MUTED = (180, 188, 204)
YELLOW = (242, 231, 0)      # #F2E700 JIS Z 9103
GREEN = (0, 176, 107)       # #00B06B JIS Green

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Timeline (seconds)
T_HOOK = (0.00, 3.00)     # 3.00s
T_BOARD = (3.00, 7.60)    # 4.60s
T_S1 = (7.60, 14.30)      # 6.70s (click @ 11.60s)
T_S2 = (14.30, 20.40)     # 6.10s (click @ 17.02s)
T_NEXT = (20.40, 25.30)   # 4.90s
T_OUTRO = (25.30, 27.90)  # 2.60s
TOTAL_DUR = T_OUTRO[1]
TOTAL_FRAMES = int(round(TOTAL_DUR * FPS))

CLICK1_T = 11.60
CLICK2_T = 17.033


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def draw_d3_mark(mark_h: int, color: tuple = (248, 250, 252, 255)) -> Image.Image:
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


def load_lockup(wm_h: int = 44, gap: int = 16) -> Image.Image:
    fg = (248, 250, 252)
    raw = Image.open(LOGO_WHITE).convert("RGBA")
    wm_w = int(round(raw.width * (wm_h / raw.height)))
    wm = tint_rgba(raw.resize((wm_w, wm_h), Image.Resampling.LANCZOS), fg)
    mark = draw_d3_mark(int(round(wm_h * 1.08)), fg + (255,))
    lh = max(mark.height, wm.height)
    lockup = Image.new("RGBA", (mark.width + gap + wm.width, lh), (0, 0, 0, 0))
    lockup.alpha_composite(mark, (0, (lh - mark.height) // 2))
    lockup.alpha_composite(wm, (mark.width + gap, (lh - wm.height) // 2))
    return lockup


def draw_centered_text(d: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, cx: float, y: float, fill: tuple) -> None:
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text((cx - tw / 2, y), text, font=font, fill=fill)


def extract_segment_frames(t0: float, t1: float, n_out: int, crop_box: tuple[int, int, int, int], tmp_dir: Path, tag: str) -> list[Path]:
    """Decode source frames for [t0, t1] at 30fps, crop+resize to (W, VP_H), return n_out paths mapped linearly."""
    seg_dir = tmp_dir / tag
    seg_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = crop_box
    cw, ch = x1 - x0, y1 - y0
    vf = f"fps={FPS},crop={cw}:{ch}:{x0}:{y0},scale={W}:{VP_H}:flags=lanczos"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{max(0.1, t1 - t0):.3f}",
        "-i", str(SRC_VIDEO),
        "-vf", vf,
        "-q:v", "2",
        str(seg_dir / "f_%04d.jpg"),
    ])
    raw_frames = sorted(seg_dir.glob("f_*.jpg"))
    if not raw_frames:
        raise RuntimeError(f"No frames extracted for {tag}")
    if len(raw_frames) == 1:
        return [raw_frames[0]] * n_out
    mapped = []
    for i in range(n_out):
        idx = int(round(i * (len(raw_frames) - 1) / max(1, n_out - 1)))
        mapped.append(raw_frames[min(len(raw_frames) - 1, idx)])
    return mapped


def ken_burns_photo(im: Image.Image, progress: float, z0: float = 1.0, z1: float = 1.08) -> Image.Image:
    iw, ih = im.size
    target_ratio = W / VP_H
    if iw / ih > target_ratio:
        base_h = ih
        base_w = int(round(ih * target_ratio))
    else:
        base_w = iw
        base_h = int(round(iw / target_ratio))
    zoom = z0 + (z1 - z0) * ease_out_cubic(progress)
    cw = int(round(base_w / zoom))
    ch = int(round(base_h / zoom))
    cx, cy = iw // 2, ih // 2
    crop = im.crop((cx - cw // 2, cy - ch // 2, cx - cw // 2 + cw, cy - ch // 2 + ch))
    return crop.resize((W, VP_H), Image.Resampling.LANCZOS)


def read_wav_stereo_f32(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == SR, f"Sample rate mismatch: {path}"
        ch = w.getnchannels()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        return np.stack([raw, raw], axis=1)
    return raw.reshape(-1, ch)[:, :2]


def mix_audio(out_wav: Path) -> None:
    total_samples = int(round(TOTAL_DUR * SR))
    mix = np.zeros((total_samples, 2), dtype=np.float32)

    def place(path: Path, start_s: float, gain_db: float = 0.0) -> None:
        arr = read_wav_stereo_f32(path) * (10.0 ** (gain_db / 20.0))
        i0 = int(round(start_s * SR))
        i1 = min(total_samples, i0 + len(arr))
        if i1 > i0:
            mix[i0:i1] += arr[: i1 - i0]

    # Narration cues (timed around the click SFX so clicks breathe cleanly)
    place(AUDIO_DIR / "L1.wav", T_HOOK[0] + 0.25, 0.0)
    place(AUDIO_DIR / "L2.wav", T_BOARD[0] + 0.18, 0.0)
    place(AUDIO_DIR / "L3a.wav", T_S1[0] + 0.20, 0.0)
    place(AUDIO_DIR / "L3b.wav", CLICK1_T + 0.45, 0.0)
    place(AUDIO_DIR / "L4a.wav", T_S2[0] + 0.22, 0.0)
    place(AUDIO_DIR / "L4b.wav", CLICK2_T + 0.42, 0.0)
    place(AUDIO_DIR / "L5.wav", T_NEXT[0] + 0.25, 0.0)

    # Real extracted click SFX synced precisely to frame events
    place(SFX_DIR / "click_slot3_stage1.wav", CLICK1_T, +1.5)
    place(SFX_DIR / "click_slot3_stage2.wav", CLICK2_T, +2.0)
    # Subtle tactile punctuation at outro logo entry
    place(SFX_DIR / "click_slot2_stage1.wav", T_OUTRO[0] + 0.12, -9.0)

    # Soft peak safety limit
    peak = float(np.max(np.abs(mix)))
    if peak > 0.94:
        mix *= 0.94 / peak

    pcm = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, font: ImageFont.FreeTypeFont) -> int:
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 22, 10
    bw, bh = tw + pad_x * 2, th + pad_y * 2 + 4
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=4, fill=bg)
    d.text((x + pad_x, y + pad_y - bbox[1] + 2), text, font=font, fill=fg)
    return bw


def wrap_text(d: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    f_tag = ImageFont.truetype(F_MONO_B, 26)
    f_title = ImageFont.truetype(F_BOLD, 56)
    f_sub = ImageFont.truetype(F_MONO, 28)
    f_cap = ImageFont.truetype(F_BOLD, 42)
    f_cap_sub = ImageFont.truetype(F_MONO, 26)
    f_click = ImageFont.truetype(F_MONO_B, 30)
    f_outro_sub = ImageFont.truetype(F_MONO_B, 28)
    f_outro_url = ImageFont.truetype(F_MONO, 30)

    lockup_sm = load_lockup(wm_h=38, gap=14)
    lockup_lg = load_lockup(wm_h=86, gap=28)
    photo_front_im = Image.open(PHOTO_FRONT).convert("RGB")
    photo_top_im = Image.open(PHOTO_TOP).convert("RGB")

    with tempfile.TemporaryDirectory(prefix="adx_short_render_") as td:
        tmp = Path(td)
        print("Decoding source video segments...", flush=True)
        # Crop x slightly adjusted per shot so board & enclosure stay dead center, y=0..980 trims mic shadow
        hook_frames = extract_segment_frames(44.70, 47.70, 90, (360, 0, 1480, 980), tmp, "hook")
        board_frames = extract_segment_frames(1.70, 6.30, 138, (460, 0, 1580, 980), tmp, "board")

        # Stage 1: 120 frames (4.00s) inserting 34.60 -> 39.60, then 54 frames (1.80s) slow-mo 39.60 -> 40.50,
        #          then 27 frames (0.90s) subtle hold on upright board
        s1_in = extract_segment_frames(34.60, 39.60, 120, (380, 0, 1500, 980), tmp, "s1_in")
        s1_hold = extract_segment_frames(39.60, 40.50, 54, (380, 0, 1500, 980), tmp, "s1_hold")
        s1_still = [s1_hold[-1]] * 27
        s1_frames = s1_in + s1_hold + s1_still  # 201 frames = 6.70s; click @ local frame 120 (11.60s)

        # Stage 2: 82 frames (2.73s) pushing 40.40 -> 43.12, then 40 frames (1.33s) slow-mo 43.12 -> 43.92,
        #          then 61 frames (2.03s) showing seated board 44.50 -> 46.50
        s2_in = extract_segment_frames(40.40, 43.12, 82, (380, 0, 1500, 980), tmp, "s2_in")
        s2_settle = extract_segment_frames(43.12, 43.92, 40, (380, 0, 1500, 980), tmp, "s2_settle")
        s2_end = extract_segment_frames(44.55, 46.55, 61, (360, 0, 1480, 980), tmp, "s2_end")
        s2_frames = s2_in + s2_settle + s2_end  # 183 frames = 6.10s; click @ local frame 82 (17.03s)

        # Verify audio mix
        mixed_wav = tmp / "mixed_audio.wav"
        print("Mixing audio (DEV narration + extracted clicks)...", flush=True)
        mix_audio(mixed_wav)

        # Start ffmpeg pipe for H.264 + AAC
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "-",
            "-i", str(mixed_wav),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-video_track_timescale", "15360",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(OUT_MP4),
        ]
        print(f"Rendering {TOTAL_FRAMES} frames ({TOTAL_DUR:.2f}s) -> {OUT_MP4}...", flush=True)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None

        for fi in range(TOTAL_FRAMES):
            t = fi / FPS
            canvas = Image.new("RGB", (W, H), INK)
            d = ImageDraw.Draw(canvas)

            if t >= T_OUTRO[0]:
                # Full-screen ARLE.cc outro nameplate
                lt = t - T_OUTRO[0]
                a = ease_out_cubic(lt / 0.55)
                # Subtle 32px technical grid
                for gx in range(0, W, 60):
                    d.line([(gx, 0), (gx, H)], fill=(26, 30, 39), width=1)
                for gy in range(0, H, 60):
                    d.line([(0, gy), (W, gy)], fill=(26, 30, 39), width=1)
                # Top & bottom yellow accent bars
                bar_w = int(W * ease_out_cubic(lt / 0.45))
                d.rectangle([0, 0, bar_w, 8], fill=YELLOW)
                d.rectangle([W - bar_w, H - 8, W, H], fill=YELLOW)

                cy = H // 2 - 80
                lx = (W - lockup_lg.width) // 2
                ly = cy - lockup_lg.height // 2 - int(18 * (1.0 - a))
                lk = lockup_lg.copy()
                lk.putalpha(lk.split()[3].point(lambda p: int(p * a)))
                canvas.paste(lk, (lx, ly), lk)

                line_w = int(380 * ease_out_cubic(max(0.0, (lt - 0.15) / 0.45)))
                d.rectangle([W // 2 - line_w // 2, cy + 72, W // 2 + line_w // 2, cy + 76], fill=YELLOW)

                if lt > 0.25:
                    draw_centered_text(d, "ADX 8858  ·  3-SLOT PROTOTYPE", f_outro_sub, W / 2, cy + 106, WHITE)
                    draw_centered_text(d, "OPEN HARDWARE  ·  IN DEVELOPMENT", f_outro_url, W / 2, cy + 158, MUTED)
                    draw_centered_text(d, "arle.cc", f_outro_sub, W / 2, cy + 236, YELLOW)

                proc.stdin.write(canvas.tobytes())
                continue

            # Top yellow hairline (full width)
            d.rectangle([0, 0, W, 6], fill=YELLOW)

            # Brand bar inside top nameplate
            canvas.paste(lockup_sm, (48, 46), lockup_sm)
            tag_bb = d.textbbox((0, 0), "ADX 8858", font=f_tag)
            tag_w = (tag_bb[2] - tag_bb[0]) + 44
            draw_badge(d, W - 48 - tag_w, 44, "ADX 8858", PANEL, YELLOW, f_tag)
            d.line([(48, 114), (W - 48, 114)], fill=BORDER, width=2)

            # Determine active scene
            if t < T_BOARD[0]:
                # HOOK
                local_i = min(len(hook_frames) - 1, int(round((t - T_HOOK[0]) * FPS)))
                vp = Image.open(hook_frames[local_i]).convert("RGB")
                badge_text, badge_bg, badge_fg = "IN DEVELOPMENT", YELLOW, INK
                title_text = "3-Slot Prototype"
                sub_text = "v1_3slot  ·  3D printed test rig"
                cap_text = "This is ADX, still in development."
                cap_meta = "BUILD LOG 001  ·  OPEN HARDWARE"
            elif t < T_S1[0]:
                # BOARD
                local_i = min(len(board_frames) - 1, int(round((t - T_BOARD[0]) * FPS)))
                vp = Image.open(board_frames[local_i]).convert("RGB")
                badge_text, badge_bg, badge_fg = "NO SCREWS", PANEL, YELLOW
                title_text = "Two-Stage Snap Lock"
                sub_text = "Uses existing M3 mounting holes"
                cap_text = "Same M3 holes. Two-stage snap lock."
                cap_meta = "ADX 8858  ·  88 × 58 mm  ·  t = 1.6 mm"
            elif t < T_S2[0]:
                # STAGE 1
                local_i = min(len(s1_frames) - 1, int(round((t - T_S1[0]) * FPS)))
                vp = Image.open(s1_frames[local_i]).convert("RGB")
                badge_text, badge_bg, badge_fg = "STAGE 1 / 2", YELLOW, INK
                if t < CLICK1_T:
                    title_text = "Rear M3 Hole"
                    sub_text = "Slide in until first pin catches"
                    cap_text = "Stage one catches the rear M3 hole."
                else:
                    title_text = "Stands Upright"
                    sub_text = "Hands-free temporary hold"
                    cap_text = "So the board stands on its own."
                cap_meta = "REAL CLICK AUDIO  ·  SLOT 3"
            elif t < T_NEXT[0]:
                # STAGE 2
                local_i = min(len(s2_frames) - 1, int(round((t - T_S2[0]) * FPS)))
                vp = Image.open(s2_frames[local_i]).convert("RGB")
                if t < CLICK2_T:
                    badge_text, badge_bg, badge_fg = "STAGE 2 / 2", YELLOW, INK
                    title_text = "Push Once More"
                    sub_text = "Advance to front M3 hole"
                    cap_text = "Push once more..."
                else:
                    badge_text, badge_bg, badge_fg = "LOCKED", GREEN, INK
                    title_text = "Front M3 Hole"
                    sub_text = "Seated & retained in rail"
                    cap_text = "Stage two locks into the front M3 hole."
                cap_meta = "REAL CLICK AUDIO  ·  SLOT 3"
            else:
                # NEXT (2 photos with smooth crossfade)
                lt = t - T_NEXT[0]
                ndur = T_NEXT[1] - T_NEXT[0]
                half = ndur / 2.0
                xf = 0.35
                if lt < half - xf / 2:
                    vp = ken_burns_photo(photo_front_im, lt / half, 1.02, 1.10)
                elif lt > half + xf / 2:
                    vp = ken_burns_photo(photo_top_im, (lt - half) / half, 1.02, 1.10)
                else:
                    alpha = (lt - (half - xf / 2)) / xf
                    a_im = ken_burns_photo(photo_front_im, lt / half, 1.02, 1.10)
                    b_im = ken_burns_photo(photo_top_im, (lt - half) / half, 1.02, 1.10)
                    vp = Image.blend(a_im, b_im, alpha)
                badge_text, badge_bg, badge_fg = "NEXT UP", PANEL, YELLOW
                title_text = "Next Adjustments"
                sub_text = "From physical test notes"
                cap_text = "Widen bottom notch.\nTune IDC cable length."
                cap_meta = "FOLLOW DEVELOPMENT  ·  ARLE.cc"

            # Paste video viewport
            canvas.paste(vp, (0, VP_Y0))

            # Subtle border lines around viewport + yellow progress bar right beneath
            d.line([(0, VP_Y0), (W, VP_Y0)], fill=BORDER, width=2)
            d.rectangle([0, VP_Y1, W, VP_Y1 + 6], fill=BORDER)
            prog = min(1.0, t / T_OUTRO[0])
            d.rectangle([0, VP_Y1, int(round(W * prog)), VP_Y1 + 6], fill=YELLOW)

            # Visual click flash indicator synced to real extracted clicks
            for ct, clr in [(CLICK1_T, YELLOW), (CLICK2_T, GREEN)]:
                dt = t - ct
                if 0.0 <= dt < 0.55:
                    # Quick bright frame border pulse + CLICK pill
                    pulse = 1.0 - (dt / 0.55)
                    bw_line = max(2, int(round(8 * pulse)))
                    d.rectangle([bw_line // 2, VP_Y0 + bw_line // 2, W - bw_line // 2, VP_Y1 - bw_line // 2], outline=clr, width=bw_line)
                    px, py, pw, ph = W - 48 - 172, VP_Y0 + 28, 172, 54
                    d.rounded_rectangle([px, py, px + pw, py + ph], radius=4, fill=clr)
                    d.ellipse([px + 20, py + 19, px + 36, py + 35], fill=INK)
                    d.text((px + 50, py + 10), "CLICK", font=f_click, fill=INK)

            # Header badge + title + subtitle
            draw_badge(d, 48, 146, badge_text, badge_bg, badge_fg, f_tag)
            d.rectangle([48, 232, 56, 286], fill=YELLOW)
            d.text((74, 224), title_text, font=f_title, fill=WHITE)
            d.text((74, 304), sub_text, font=f_sub, fill=MUTED)

            # Caption zone (safely above YouTube Shorts bottom UI: y=1470..1690)
            cap_lines = []
            for raw_ln in cap_text.split("\n"):
                cap_lines.extend(wrap_text(d, raw_ln, f_cap, W - 128))
            bar_bottom = 1608 if len(cap_lines) <= 1 else 1664
            d.rectangle([48, 1492, 56, bar_bottom], fill=YELLOW)
            cy = 1490
            for ln in cap_lines[:2]:
                d.text((78, cy), ln, font=f_cap, fill=WHITE)
                cy += 54
            meta_y = 1580 if len(cap_lines) <= 1 else 1632
            d.text((78, meta_y), cap_meta, font=f_cap_sub, fill=MUTED)

            proc.stdin.write(canvas.tobytes())

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret}")

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"DONE: {OUT_MP4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
