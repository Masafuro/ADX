#!/usr/bin/env python3
"""Build AT16-UNO EP01 02_intro v2 — National Geographic documentary B-roll cut.

Reuses the already-approved DEV voiceover (71.56s, mix_02_intro.wav) and
replaces static PowerPoint text slides with 13 short, kinetic visual beats
(real 555_LED timelapse B-roll cropped strictly to safe sanitized agent-step
regions + smooth Ken Burns pans across schematic/PCB/3D renders + UNO '?' hero).

Zero text walls: only whisper-quiet 2-4 word lower-third labels.
Zero client/local paths: 555_LED B-roll is cropped strictly to the right-side
task checklist (x=1270..1902, y=545..901 — no clock, no local paths).

Outputs:
  chunk_v2.mp4        (1920x1080, 30fps, H.264 yuv420p, time_base 1/15360, AAC 48kHz stereo)
  meta_v2.json
  doc_preview_01..06.png
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
EP_ASSETS = HERE.parents[2] / "assets"
ROOT_555 = HERE.parents[3] / "555_LED"
PREVIEW_555 = ROOT_555 / "preview"
SRC_VIDEO = ROOT_555 / "video" / "2026-12-22 08-11-46.mp4"
UNO_PNG = EP_ASSETS / "uno_silhouette_question_transparent.png"
MIX_WAV = HERE / "audio" / "mix_02_intro.wav"
TMP_DIR = Path("/home/ubuntu/.gemini/antigravity/brain/2c8d391e-480d-4654-b31b-f99f66fbc773/scratch/intro_doc_broll")

OUT_MP4 = HERE / "chunk_v2.mp4"
META_JSON = HERE / "meta_v2.json"

W, H = 1920, 1080
FPS = 30
TIMESCALE = 15360
TRANS_DUR = 0.28

YELLOW = (242, 231, 0)
INK = (18, 21, 28)
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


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


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def extract_broll_clip(name: str, ss: float, src_dur: float, out_dur: float, crop_expr: str) -> Path:
    """Extract a sanitized, darkened, smooth timelapse B-roll clip at 1920x1080 30fps."""
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    out = TMP_DIR / f"{name}.mp4"
    speed = src_dur / out_dur
    # Slight documentary grade: subtle contrast bump, cool obsidian tone, smooth Lanczos scale
    vf = (
        f"crop={crop_expr},"
        f"setpts=PTS/{speed:.5f},"
        f"fps={FPS},"
        f"scale={W}:{H}:flags=lanczos,"
        "eq=contrast=1.10:brightness=-0.03:saturation=0.85,"
        "format=rgb24"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{ss:.2f}", "-t", f"{src_dur:.2f}",
        "-i", str(SRC_VIDEO),
        "-an", "-vf", vf,
        "-t", f"{out_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(out),
    ])
    return out


def make_vignette_mask(strength: float = 0.42) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.5) / (H * 0.62)
    d2 = nx * nx + ny * ny
    v = 1.0 - strength * np.clip((d2 - 0.15) / 1.35, 0.0, 1.0)
    return v[:, :, None]


def build_uno_stage() -> tuple[Image.Image, Image.Image]:
    """Dark moody obsidian stage with crisp white-outlined UNO silhouette + glowing yellow '?'."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.6)
    ny = (yy - H * 0.5) / (H * 0.65)
    vign = np.exp(-(nx * nx + ny * ny) * 1.15)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 10.0 + 14.0 * vign
    bg[:, :, 1] = 13.0 + 17.0 * vign
    bg[:, :, 2] = 19.0 + 24.0 * vign
    rng = np.random.default_rng(11)
    bg += rng.uniform(-0.55, 0.55, size=bg.shape).astype(np.float32)
    stage = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Subtle engineering dot matrix
    gd = ImageDraw.Draw(stage)
    for y in range(64, H, 64):
        for x in range(64, W, 64):
            gd.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(160, 178, 204, 24))

    # Load UNO silhouette and give it a refined subtle white rim glow so #12151C pops on dark stage
    uno = Image.open(UNO_PNG).convert("RGBA")
    target_w = 1040
    target_h = int(round(target_w * (uno.height / uno.width)))
    uno_r = uno.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Light white rim halo around silhouette
    pad = 80
    halo_src = Image.new("RGBA", (target_w + pad * 2, target_h + pad * 2), (0, 0, 0, 0))
    fill = Image.new("RGBA", (target_w, target_h), (210, 224, 245, 78))
    halo_src.paste(fill, (pad, pad), uno_r.getchannel("A"))
    halo = halo_src.filter(ImageFilter.GaussianBlur(radius=22))

    # Subtle yellow atmospheric glow at '?' center
    ya = np.zeros((H, W, 4), dtype=np.float32)
    d2q = ((xx - W * 0.53) / 220.0) ** 2 + ((yy - H * 0.50) / 180.0) ** 2
    ya[:, :, 0] = 242
    ya[:, :, 1] = 231
    ya[:, :, 2] = 0
    ya[:, :, 3] = 44.0 * np.exp(-d2q * 1.6)
    stage = Image.alpha_composite(stage, Image.fromarray(np.clip(ya, 0, 255).astype(np.uint8), mode="RGBA"))

    # Compose silhouette with crisp dark-navy tint inside so it separates cleanly from halo
    fg_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ux = (W - target_w) // 2
    uy = (H - target_h) // 2
    fg_canvas.alpha_composite(halo, (ux - pad, uy - pad))
    fg_canvas.alpha_composite(uno_r, (ux, uy))

    # Subtle thin rim border around board silhouette edge (edge highlight)
    return stage.convert("RGB"), fg_canvas


def build_gist_end_card() -> Image.Image:
    """Clean, minimal documentary final card for Show Bible Rule 3 (Public Gist)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.6)
    ny = (yy - H * 0.5) / (H * 0.65)
    vign = np.exp(-(nx * nx + ny * ny) * 1.1)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 12.0 + 10.0 * vign
    bg[:, :, 1] = 15.0 + 12.0 * vign
    bg[:, :, 2] = 21.0 + 16.0 * vign
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)

    for y in range(64, H, 64):
        for x in range(64, W, 64):
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(160, 178, 204, 20))

    f_eye = ImageFont.truetype(F_MONO_B, 22)
    f_big = ImageFont.truetype(F_BOLD, 60)
    f_sub = ImageFont.truetype(F_MONO, 25)

    def center(txt: str, font, y: int, fill: tuple) -> None:
        w = d.textbbox((0, 0), txt, font=font)[2]
        d.text(((W - w) / 2, y), txt, font=font, fill=fill)

    center("FULL SESSION LOG", f_eye, int(H * 0.36), YELLOW + (255,))
    center("GitHub Gist in the description", f_big, int(H * 0.425), WHITE + (255,))
    d.line([(W / 2 - 180, int(H * 0.545)), (W / 2 + 180, int(H * 0.545))], fill=YELLOW + (255,), width=4)
    center("Every prompt & reply  ·  Excerpts on screen", f_sub, int(H * 0.585), (186, 198, 214, 230))
    return img.convert("RGB")


def ken_burns_crop(img: Image.Image, p: float, box0: tuple[float, float, float, float], box1: tuple[float, float, float, float]) -> np.ndarray:
    """Smoothly interpolate fractional crop box (x0,y0,x1,y1 in 0..1) -> 1920x1080 RGB."""
    e = ease_in_out(p)
    iw, ih = img.size
    x0 = (box0[0] + (box1[0] - box0[0]) * e) * iw
    y0 = (box0[1] + (box1[1] - box0[1]) * e) * ih
    x1 = (box0[2] + (box1[2] - box0[2]) * e) * iw
    y1 = (box0[3] + (box1[3] - box0[3]) * e) * ih
    crop = img.crop((x0, y0, x1, y1))
    # Enforce clean aspect-preserved fit
    return np.array(crop.resize((W, H), Image.Resampling.BILINEAR), dtype=np.float32)


def prepare_still(path: Path, dark_grade: bool = True, letterbox_bg: tuple = (18, 21, 28)) -> Image.Image:
    """Load preview PNG into exact 16:9 canvas with clean borderless framing."""
    raw = Image.open(path).convert("RGB")
    rw, rh = raw.size
    target_ar = W / H
    src_ar = rw / rh
    # Crop away top header labels on EasyEDA preview PNGs if present
    if path.name.startswith("pcb_3d_") or path.name.startswith("pcb_"):
        raw = raw.crop((0, int(rh * 0.065), rw, rh))
        rw, rh = raw.size
        src_ar = rw / rh
    if src_ar > target_ar:
        # Fit height by expanding canvas vertically (prevents clipping board)
        nh = int(round(rw / target_ar))
        canvas = Image.new("RGB", (rw, nh), letterbox_bg)
        canvas.paste(raw, (0, (nh - rh) // 2))
        out = canvas
    else:
        nw = int(round(rh * target_ar))
        bg_c = (250, 250, 252) if "schematic" in path.name else letterbox_bg
        canvas = Image.new("RGB", (nw, rh), bg_c)
        canvas.paste(raw, ((nw - rw) // 2, 0))
        out = canvas

    if dark_grade:
        arr = np.array(out, dtype=np.float32)
        if "schematic" in path.name:
            # Slightly warm muted parchment tone so white schematic never blinds the viewer
            arr *= np.array([0.92, 0.91, 0.88], dtype=np.float32)
        else:
            arr = (arr - 128.0) * 1.07 + 122.0
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    return out


def make_lower_third(label: str, sub: str = "") -> Image.Image:
    """Whisper-quiet NatGeo documentary lower-third (bottom-left, max 2-4 words)."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not label:
        return ov
    d = ImageDraw.Draw(ov)
    f_l = ImageFont.truetype(F_MONO_B, 24)
    f_s = ImageFont.truetype(F_MONO, 17)
    lw = d.textbbox((0, 0), label, font=f_l)[2]
    sw = d.textbbox((0, 0), sub, font=f_s)[2] if sub else 0
    bw = max(lw, sw) + 54
    bh = 74 if sub else 50
    x0, y0 = 72, H - 72 - bh
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(12, 16, 23, 200))
    d.rectangle([x0, y0, x0 + 6, y0 + bh], fill=YELLOW + (255,))
    d.text((x0 + 24, y0 + (12 if sub else 11)), label, font=f_l, fill=WHITE + (255,))
    if sub:
        d.text((x0 + 24, y0 + 44), sub, font=f_s, fill=(190, 202, 220, 225))
    return ov


def make_top_tag() -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    txt = "AT16-UNO  ·  EP01"
    f = ImageFont.truetype(F_MONO_B, 17)
    tw = d.textbbox((0, 0), txt, font=f)[2]
    d.rectangle([72, 48, 72 + tw + 30, 82], fill=(12, 16, 23, 175))
    d.rectangle([72, 48, 76, 82], fill=YELLOW + (255,))
    d.text((88, 55), txt, font=f, fill=(235, 240, 248, 225))
    return ov


def open_raw_reader(mp4: Path):
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(mp4),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)


def composite_rgba(rgb_f32: np.ndarray, ov: Image.Image, alpha_scale: float) -> np.ndarray:
    if alpha_scale <= 0.005:
        return rgb_f32
    oa = np.array(ov, dtype=np.float32)
    a = (oa[:, :, 3:4] / 255.0) * alpha_scale
    return rgb_f32 * (1.0 - a) + oa[:, :, :3] * a


def main() -> None:
    total_dur = probe_duration(MIX_WAV)
    print(f"Voiceover mix duration: {total_dur:.3f}s")

    # Slide durations from meta.json so every cut aligns snugly to DEV's phrasing
    v1_meta = json.loads((HERE / "meta.json").read_text(encoding="utf-8"))
    s_bounds = {s["id"]: (s["start"], s["end"]) for s in v1_meta["slides"]}

    def split_span(sid: str, fracs: list[float]) -> list[tuple[float, float]]:
        t0, t1 = s_bounds[sid]
        dur = t1 - t0
        pts = [t0] + [t0 + dur * f for f in fracs] + [t1]
        return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]

    s1a, s1b = split_span("s01_title", [0.50])
    s2a, s2b, s2c = split_span("s02_env", [0.36, 0.68])
    s3a, s3b, s3c = split_span("s03_scope", [0.36, 0.68])
    s4a, s4b, s4c = split_span("s04_intent", [0.28, 0.60])
    s5a, s5b = split_span("s05_gist", [0.46])

    # Extract 3 safe, sanitized live motion B-roll clips from 555_LED (checklist area only)
    # Safe crop x=1268, y=540, w=640, h=360 (exact 16:9 — zero clock, zero local paths!)
    SAFE_CROP = "640:360:1268:540"
    print("Extracting sanitized 555_LED B-roll clips...")
    broll_1 = extract_broll_clip("broll_sch_steps", 270.0, 120.0, (s2a[1] - s2a[0]) + 0.5, SAFE_CROP)
    broll_2 = extract_broll_clip("broll_pcb_steps", 770.0, 180.0, (s2c[1] - s2c[0]) + 0.5, SAFE_CROP)
    broll_3 = extract_broll_clip("broll_fast_steps", 920.0, 200.0, (s4a[1] - s4a[0]) + 0.5, SAFE_CROP)
    broll_4 = extract_broll_clip("broll_notes_steps", 400.0, 140.0, (s5a[1] - s5a[0]) + 0.5, SAFE_CROP)

    # Preload crisp stills
    uno_bg, uno_fg = build_uno_stage()
    gist_card = build_gist_end_card()
    img_3d_top = prepare_still(PREVIEW_555 / "pcb_3d_top.png")
    img_3d_bot = prepare_still(PREVIEW_555 / "pcb_3d_bottom.png")
    img_pcb_top = prepare_still(PREVIEW_555 / "pcb_top.png")
    img_pcb_bot = prepare_still(PREVIEW_555 / "pcb_bottom.png")
    img_sch = prepare_still(PREVIEW_555 / "schematic.png")

    shots = [
        {"t0": s1a[0], "t1": s1a[1], "kind": "uno", "label": "AT16-UNO", "sub": "ORIGINAL ARDUINO-COMPATIBLE BOARD", "b0": (0.04, 0.04, 0.96, 0.96), "b1": (0.00, 0.00, 1.00, 1.00)},
        {"t0": s1b[0], "t1": s1b[1], "kind": "still", "img": img_3d_top, "label": "EasyEDA Pro  ×  Antigravity IDE", "sub": "FROM SCHEMATIC TO 3D BOARD", "b0": (0.08, 0.10, 0.92, 0.92), "b1": (0.00, 0.02, 1.00, 0.98)},
        {"t0": s2a[0], "t1": s2a[1], "kind": "video", "path": broll_1, "label": "MCP SETUP  ·  SKIPPED", "sub": "ASK GEMINI INSIDE ANTIGRAVITY"},
        {"t0": s2b[0], "t1": s2b[1], "kind": "still", "img": img_pcb_top, "label": "AI USAGE NOTE", "sub": "FREE TIER MAY RUN SHORT", "b0": (0.00, 0.05, 0.78, 0.85), "b1": (0.20, 0.10, 0.98, 0.90)},
        {"t0": s2c[0], "t1": s2c[1], "kind": "video", "path": broll_2, "label": "PRO  →  ULTRA", "sub": "UPGRADED FOR HEAVY PCB DESIGN"},
        {"t0": s3a[0], "t1": s3a[1], "kind": "still", "img": img_sch, "label": "GENERALIST PERSPECTIVE", "sub": "NOT A DEDICATED EE SPECIALIST", "b0": (0.08, 0.15, 0.82, 0.85), "b1": (0.18, 0.12, 0.92, 0.82)},
        {"t0": s3b[0], "t1": s3b[1], "kind": "still", "img": img_pcb_bot, "label": "NOT A THEORY LECTURE", "sub": "VERIFY DATASHEETS & RULES", "b0": (0.12, 0.08, 0.94, 0.90), "b1": (0.02, 0.05, 0.84, 0.87)},
        {"t0": s3c[0], "t1": s3c[1], "kind": "still", "img": img_3d_bot, "label": "COLLABORATIVE WORKFLOW", "sub": "IDEAS INTO PCB DESIGN DATA", "b0": (0.10, 0.10, 0.90, 0.90), "b1": (0.00, 0.02, 1.00, 0.98)},
        {"t0": s4a[0], "t1": s4a[1], "kind": "video", "path": broll_3, "label": "FAST-MOVING FIELD", "sub": "WORKFLOWS EVOLVE QUICKLY"},
        {"t0": s4b[0], "t1": s4b[1], "kind": "still", "img": img_sch, "label": "ONE-SHOT IS CLOSE", "sub": "IF DETAILS DON'T MATTER", "b0": (0.00, 0.02, 1.00, 0.98), "b1": (0.14, 0.16, 0.86, 0.86)},
        {"t0": s4c[0], "t1": s4c[1], "kind": "uno", "label": "YOUR OWN INTENT", "sub": "EVERY CORNER OF THE DESIGN", "b0": (0.00, 0.00, 1.00, 1.00), "b1": (0.18, 0.16, 0.86, 0.84)},
        {"t0": s5a[0], "t1": s5a[1], "kind": "video", "path": broll_4, "label": "EXCERPTS & FIELD NOTES", "sub": "EDITED FOR CLARITY"},
        {"t0": s5b[0], "t1": total_dur, "kind": "card", "img": gist_card, "label": "", "sub": ""},
    ]

    # Precompute overlays & UNO combined composite for smooth scaling
    uno_full = uno_bg.copy().convert("RGBA")
    uno_full.alpha_composite(uno_fg, (0, 0))
    uno_rgb = uno_full.convert("RGB")
    for sh in shots:
        sh["ov"] = make_lower_third(sh["label"], sh["sub"])
    top_tag = make_top_tag()
    vign = make_vignette_mask(0.40)

    # Open rawvideo readers for video shots lazily
    readers: dict[int, tuple] = {}
    last_video_frame: dict[int, np.ndarray] = {}

    def get_shot_frame(idx: int, t: float) -> np.ndarray:
        sh = shots[idx]
        p = max(0.0, min(1.0, (t - sh["t0"]) / max(0.01, sh["t1"] - sh["t0"])))
        if sh["kind"] == "uno":
            arr = ken_burns_crop(uno_rgb, p, sh["b0"], sh["b1"])
        elif sh["kind"] == "still":
            arr = ken_burns_crop(sh["img"], p, sh["b0"], sh["b1"]) * vign
        elif sh["kind"] == "card":
            arr = np.array(sh["img"], dtype=np.float32)
        else:
            if idx not in readers:
                readers[idx] = open_raw_reader(sh["path"])
            proc = readers[idx]
            assert proc.stdout is not None
            raw = proc.stdout.read(W * H * 3)
            if len(raw) == W * H * 3:
                arr = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 3)).astype(np.float32) * vign
                last_video_frame[idx] = arr
            else:
                arr = last_video_frame.get(idx, np.zeros((H, W, 3), dtype=np.float32))
        # Subtle lower-third fade in/out
        dt = t - sh["t0"]
        rem = sh["t1"] - t
        lt_a = min(1.0, ease_out((dt - 0.15) / 0.35)) * min(1.0, ease_out(rem / 0.25))
        if sh["label"]:
            arr = composite_rgba(arr, sh["ov"], lt_a)
        if sh["kind"] != "card":
            arr = composite_rgba(arr, top_tag, 0.92)
        return arr

    # Preview timestamps across the documentary cut
    preview_idxs = {0: 1, 1: 2, 2: 3, 4: 4, 10: 5, 12: 6}
    saved_prev: set[int] = set()

    n_frames = int(round(total_dur * FPS))
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(MIX_WAV),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR_OUT := 48000),
        "-movflags", "+faststart",
        "-shortest",
        str(OUT_MP4),
    ]
    out_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert out_proc.stdin is not None

    active_cache: dict[int, np.ndarray] = {}
    for fi in range(n_frames):
        t = fi / FPS
        si = len(shots) - 1
        for k, sh in enumerate(shots):
            if sh["t0"] <= t < sh["t1"]:
                si = k
                break
        cur = get_shot_frame(si, t)
        active_cache[si] = cur

        # Clean quick crossfade between documentary shots
        dt = t - shots[si]["t0"]
        if si > 0 and dt < TRANS_DUR and (si - 1) in active_cache:
            cp = ease_in_out(dt / TRANS_DUR)
            frame = active_cache[si - 1] * (1.0 - cp) + cur * cp
        else:
            frame = cur

        # Gentle fade-in from black (0.35s) and fade-out to black (0.45s)
        if t < 0.35:
            frame = frame * ease_out(t / 0.35)
        elif t > total_dur - 0.45:
            frame = frame * (1.0 - ease_in_out((t - (total_dur - 0.45)) / 0.45))

        out_u8 = np.clip(frame, 0, 255).astype(np.uint8)

        if si in preview_idxs and si not in saved_prev and dt >= (shots[si]["t1"] - shots[si]["t0"]) * 0.50:
            pnum = preview_idxs[si]
            Image.fromarray(out_u8).save(HERE / f"doc_preview_{pnum:02d}.png")
            saved_prev.add(si)

        out_proc.stdin.write(out_u8.tobytes())

    out_proc.stdin.close()
    rc = out_proc.wait()
    for p in readers.values():
        if p.stdout:
            p.stdout.close()
        p.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with {rc}")

    meta = {
        "id": "02_intro",
        "version": "v2_documentary",
        "episode": "AT16-UNO_EP01",
        "voice": "DEV",
        "lang": "English",
        "duration_sec": round(total_dur, 3),
        "shot_count": len(shots),
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "timescale": TIMESCALE,
        "audio": f"aac {SR_OUT}Hz stereo 192k",
        "chapter_en": "Intro & Approach",
        "chapter_ja": "はじめに・企画の前提",
        "shots": [
            {"index": i + 1, "t0": round(s["t0"], 2), "t1": round(s["t1"], 2), "kind": s["kind"], "label": s["label"]}
            for i, s in enumerate(shots)
        ],
    }
    META_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE! {OUT_MP4} ({total_dur:.2f}s, {OUT_MP4.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
