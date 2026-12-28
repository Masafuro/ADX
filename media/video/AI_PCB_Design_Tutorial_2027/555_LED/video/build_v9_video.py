#!/usr/bin/env python3
"""Render 555_LED v9: DEV Field Note Essay — pure ARLE.cc white-paper aesthetic
(#FFFFFF paper / #F4F5F7 RAL 7035 desk / #12151C nameplate / #F2E700 fluorescent marker).
No synthetic booth characters, no clutter — just real evidence and 7 sharp field notes.
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
BUILD_DIR = VIDEO_DIR / "build_v9"
CARDS_DIR = BUILD_DIR / "cards"
SEGS_DIR = BUILD_DIR / "segments"
PREVIEW_DIR = VIDEO_DIR.parent / "preview"
SRC_VIDEO = VIDEO_DIR / "2026-12-22 08-11-46.mkv"
LOGO_WHITE = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/brand/arle-cc/logo/arle-cc-white-transparent.png")

W, H = 1920, 1080
FPS = 30

# ARLE-GUIDELINE-VISUAL-001 (白 82% / 黒 15% / 黄 3%)
PAPER = (255, 255, 255)      # #FFFFFF
SURFACE = (244, 245, 247)    # #F4F5F7 (RAL 7035)
SURFACE_ALT = (234, 236, 239)# #EAECEF
BORDER = (216, 220, 227)     # #D8DCE3
BORDER_S = (184, 192, 204)   # #B8C0CC
INK = (18, 21, 28)           # #12151C
INK_SEC = (63, 71, 84)       # #3F4754
INK_MUTED = (91, 100, 114)   # #5B6472
DIM_TEXT = (178, 185, 196)
YELLOW = (242, 231, 0)       # #F2E700 JIS Z 9103
GREEN = (0, 176, 107)        # #00B06B
RED = (255, 75, 0)           # #FF4B00
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Exact verbatim excerpts from 2026-12-22 08-11-46_review.md
DOCS = {
    "letter_dev1": (
        "MESSAGE 01  ·  FROM: DEV", "08:12 JST",
        [
            "Let's design a simple 555 timer LED blinker PCB in EasyEDA Pro using MCP.",
            "Before you start building, propose a simple plan first: power input,",
            "key components, target blink rate, and rough board size. Keep it short.",
        ],
    ),
    "letter_gem1": (
        "REPLY 01  ·  FROM: GEMINI", "08:13 JST (+1 min)",
        [
            "Here is a proposed plan for the 555 timer LED blinker PCB:",
            "",
            "- Power input: 5 V DC via a 2-pin 2.54 mm header (J1, VCC/GND)",
            "- Target blink rate: ~1 Hz (0.99 Hz, ~53% duty cycle)",
            "- U1: NE555P · D1: 5 mm red LED · J1: 1×2 header",
            "- R1: 10 kΩ · R2: 68 kΩ · R3: 330 Ω",
            "- C1: 10 µF · C2: 10 nF · C3: 100 nF",
            "- Board size: 40 mm × 25 mm, 2-layer PCB, bottom GND pour",
        ],
    ),
    "letter_err": (
        "REPLY 02  ·  FROM: GEMINI", "08:15 JST",
        [
            "I tried to connect to the EasyEDA Pro MCP server, and got this error:",
            "Cannot reach EasyEDA Pro bridge at http://127.0.0.1:3030/mcp (ECONNREFUSED).",
            "Start start_easyeda_bridge.bat on Windows and retry.",
        ],
    ),
    "letter_dev3": (
        "MESSAGE 04  ·  FROM: DEV", "08:24 JST",
        [
            "The schematic looks super clean — great catch fixing the ONENETNAME warning too.",
            "I want to complete this project without looking directly at the EasyEDA UI,",
            "so please also export/generate preview images for me to review!",
            "",
            "First, please move on to the PCB layout: 40 mm × 25 mm, 2-layer board,",
            "mounting holes, bottom GND pour, English silkscreen, strict DRC.",
            "Pause with a concise summary and image paths once DRC passes.",
        ],
    ),
    "letter_fixes": (
        "SESSION SUMMARY  ·  SELF-CHECKS & FIXES", "08:37 JST",
        [
            "- Verified C1 polarity — rotated to 270° so + faced TIMING node.",
            "- Fixed ONENETNAME warning — removed duplicate TIMING label.",
            "- Rebuilt bottom GND pour — connected all 6 GND pads (DRC 0/0/0).",
            "- Repositioned 4 overlapping/upside-down top silkscreen labels.",
            "- Bottom silkscreen '555 LED BLINKER v1.0' was double-mirrored → mirror: false.",
            "- Converted UTF-16 BOM/CPL CSVs to UTF-8 · chunked 9.4 MB 3D STEP.",
        ],
    ),
}


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_badge(d: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 18, pad_x: int = 14, pad_y: int = 6) -> int:
    font = fnt(F_MONO, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * pad_x
    h = (bb[3] - bb[1]) + 2 * pad_y + 4
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def base_desk(progress: float, tag: str, caption: str, dark: bool = False) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    bg = INK if dark else SURFACE
    img = Image.new("RGBA", (W, H), bg + (255,))
    d = ImageDraw.Draw(img)
    dot_c = (32, 37, 48, 255) if dark else (216, 221, 229, 255)
    for x in range(48, W, 60):
        for y in range(96, H - 140, 60):
            d.rectangle([x, y, x + 2, y + 2], fill=dot_c)

    # Top industrial nameplate bar (#12151C + 4px #F2E700 progress hairline)
    d.rectangle([0, 0, W, 66], fill=INK + (255,))
    d.rectangle([0, 0, W, 4], fill=(37, 42, 53, 255))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))
    d.rectangle([42, 27, 54, 39], fill=YELLOW + (255,))
    d.text((70, 22), tag, font=fnt(F_MONO, 19), fill=WHITE + (255,))

    logo = Image.open(LOGO_WHITE).convert("RGBA")
    lw = 104
    lh = int(logo.height * lw / logo.width)
    img.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 42 - lw, 19))

    # Clean quiet bottom subtitle bar (no avatars, pure essay clarity!)
    d.rectangle([0, H - 122, W, H], fill=INK + (255,))
    d.rectangle([0, H - 122, W, H - 120], fill=(37, 42, 53, 255))
    wrapped = textwrap.wrap(caption, width=88)
    fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
    tf = fnt(F_REG, fsize_c)
    lh_t = fsize_c + 9
    ty = H - 120 + (120 - len(wrapped) * lh_t) // 2
    for ln in wrapped:
        tw = int(d.textlength(ln, font=tf))
        d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
        ty += lh_t
    return img, d


def fit_crop(canvas: Image.Image, src: Path, box: tuple[int, int, int, int], crop_top: int = 0, pad: int = 12, bg: tuple = (26, 28, 33)) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    d.rectangle([x0, y0, x1, y1], fill=bg + (255,))
    im = Image.open(src).convert("RGBA")
    if crop_top > 0:
        im = im.crop((0, crop_top, im.width, im.height))
    scale = min((bw - 2 * pad) / im.width, (bh - 2 * pad) / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    canvas.alpha_composite(im.resize((nw, nh), Image.Resampling.LANCZOS), (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))


def render_note(progress: float, tag: str, num: str, title: str, sub: str, caption: str, is_final: bool = False) -> Image.Image:
    # Field Note Principle Cards use crisp high-contrast industrial white sheet (or dark hero for NOTE 07!)
    img, d = base_desk(progress, tag, caption, dark=is_final)
    sx0, sy0, sx1, sy1 = 150, 126, W - 150, H - 178
    if not is_final:
        d.rectangle([sx0 + 10, sy0 + 10, sx1 + 10, sy1 + 10], fill=(214, 219, 227, 255))
        d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER + (255,), width=2)
        d.rectangle([sx0, sy0, sx0 + 14, sy1], fill=INK + (255,))
        d.rectangle([sx0, sy0, sx0 + 14, sy0 + 120], fill=YELLOW + (255,))
        num_bg, num_fg = INK, YELLOW
        t_col, s_col = INK, INK_SEC
        div_c = BORDER
    else:
        d.rectangle([sx0, sy0, sx1, sy1], fill=(24, 28, 36, 255), outline=(48, 56, 72, 255), width=2)
        d.rectangle([sx0, sy0, sx1, sy0 + 6], fill=YELLOW + (255,))
        num_bg, num_fg = YELLOW, INK
        t_col, s_col = WHITE, (180, 189, 204)
        div_c = (48, 56, 72)

    draw_badge(d, sx0 + 96, sy0 + 104, num, num_bg, num_fg, size=24, pad_x=22, pad_y=8)

    lines = title.split("\n")
    max_tw = (sx1 - sx0) - 192
    fsize = 66
    while fsize > 40:
        tf = fnt(F_BOLD, fsize)
        if all(d.textlength(ln, font=tf) <= max_tw for ln in lines):
            break
        fsize -= 2
    tf = fnt(F_BOLD, fsize)
    lh_n = fsize + 20
    ty = sy0 + 220
    for ln in lines:
        d.text((sx0 + 96, ty), ln, font=tf, fill=t_col + (255,))
        ty += lh_n

    d.rectangle([sx0 + 96, ty + 34, sx0 + 280, ty + 38], fill=YELLOW + (255,) if is_final else INK + (255,))
    d.text((sx0 + 96, ty + 74), sub, font=fnt(F_REG, 31), fill=s_col + (255,))
    return img


def render_letter(progress: float, tag: str, doc_key: str, highlight: list[int], caption: str) -> Image.Image:
    img, d = base_desk(progress, tag, caption)
    title, meta, lines = DOCS[doc_key]
    sx0, sy0, sx1, sy1 = 150, 126, W - 150, H - 178
    d.rectangle([sx0 + 10, sy0 + 10, sx1 + 10, sy1 + 10], fill=(214, 219, 227, 255))
    d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER + (255,), width=2)
    d.rectangle([sx0, sy0, sx1, sy0 + 62], fill=SURFACE + (255,))
    d.rectangle([sx0, sy0 + 60, sx1, sy0 + 62], fill=INK + (255,))
    d.text((sx0 + 44, sy0 + 19), title, font=fnt(F_MONO, 21), fill=INK + (255,))
    mf = fnt(F_MONO_R, 18)
    d.text((sx1 - 44 - int(d.textlength(meta, font=mf)), sy0 + 21), meta, font=mf, fill=INK_MUTED + (255,))

    max_len = max((len(x) for x in lines), default=40)
    fsize = 30 if max_len <= 70 else 26 if max_len <= 82 else 23
    font_r = fnt(F_MONO_R, fsize)
    font_b = fnt(F_MONO, fsize)
    lh = fsize + 32
    y = sy0 + 62 + ((sy1 - (sy0 + 62)) - len(lines) * lh) // 2

    for i, ln in enumerate(lines):
        if i in highlight and ln.strip():
            tw = int(d.textlength(ln, font=font_b))
            d.rectangle([sx0 + 46, y - 8, min(sx1 - 44, sx0 + 72 + tw), y + fsize + 12], fill=YELLOW + (255,))
            d.rectangle([sx0 + 36, y - 8, sx0 + 44, y + fsize + 12], fill=INK + (255,))
            d.text((sx0 + 58, y), ln, font=font_b, fill=INK + (255,))
        else:
            d.text((sx0 + 58, y), ln, font=font_r, fill=DIM_TEXT + (255,))
        y += lh
    return img


def render_exhibit(progress: float, b: dict) -> Image.Image:
    plate = b["plate"]
    img, d = base_desk(progress, b["tag"], b["caption"])
    sx0, sy0, sx1, sy1 = 150, 114, W - 150, H - 166
    d.rectangle([sx0 + 10, sy0 + 10, sx1 + 10, sy1 + 10], fill=(214, 219, 227, 255))
    d.rectangle([sx0, sy0, sx1, sy1], fill=PAPER + (255,), outline=BORDER + (255,), width=2)

    if plate == "exhibit_3d":
        fit_crop(img, PREVIEW_DIR / "pcb_3d_top.png", (sx0 + 24, sy0 + 24, sx1 - 24, sy1 - 24), crop_top=72, pad=16)
        draw_badge(d, sx0 + 44, sy0 + 44, b.get("badge", "555 LED BLINKER"), YELLOW, INK, size=19)
    elif plate == "exhibit_sch":
        d.text((sx0 + 36, sy0 + 20), "NE555_LED_Blinker  ·  Schematic1 / P1  ·  Strict ERC 0 / 0", font=fnt(F_MONO, 19), fill=INK + (255,))
        fit_crop(img, PREVIEW_DIR / "schematic.png", (sx0 + 20, sy0 + 62, sx1 - 20, sy1 - 20), crop_top=0, pad=10, bg=PAPER)
    elif plate == "exhibit_2d":
        d.text((sx0 + 36, sy0 + 20), "TOP (GTL + Silkscreen, 0 vias)", font=fnt(F_MONO, 18), fill=INK + (255,))
        d.text((W // 2 + 20, sy0 + 20), "BOTTOM (GND Pour + Mirror-Fixed v1.0)", font=fnt(F_MONO, 18), fill=INK + (255,))
        fit_crop(img, PREVIEW_DIR / "pcb_top.png", (sx0 + 20, sy0 + 62, W // 2 - 12, sy1 - 20), crop_top=72, pad=12)
        fit_crop(img, PREVIEW_DIR / "pcb_bottom.png", (W // 2 + 12, sy0 + 62, sx1 - 20, sy1 - 20), crop_top=72, pad=12)
    elif plate == "exhibit_files":
        d.text((sx0 + 44, sy0 + 28), "VERIFIED MANUFACTURING PACKAGE  (output/)", font=fnt(F_MONO, 21), fill=INK + (255,))
        d.rectangle([sx0 + 44, sy0 + 68, sx1 - 44, sy0 + 70], fill=INK + (255,))
        rows = [
            ("GERBER", "NE555_LED_Blinker_Gerber.zip", "51.4 KB · 13 layers + drills"),
            ("BOM", "NE555_LED_Blinker_BOM.xlsx / .csv", "9 LCSC parts (UTF-8)"),
            ("CPL", "NE555_LED_Blinker_CPL.xlsx / .csv", "Pick-and-place mm coords"),
            ("3D STEP", "NE555_LED_Blinker_3D.step", "9.4 MB ISO-10303-21"),
            ("PDF", "Schematic.pdf + PCB.pdf (4-page)", "Vector + render review PDF"),
        ]
        y = sy0 + 106
        for tag_f, name, meta in rows:
            d.rectangle([sx0 + 44, y, sx1 - 44, y + 112], fill=SURFACE + (255,), outline=BORDER + (255,), width=2)
            d.rectangle([sx0 + 44, y, sx0 + 54, y + 112], fill=INK + (255,))
            d.text((sx0 + 82, y + 40), tag_f, font=fnt(F_MONO, 22), fill=INK + (255,))
            d.text((sx0 + 260, y + 38), name, font=fnt(F_MONO, 25), fill=INK + (255,))
            d.text((sx0 + 980, y + 42), meta, font=fnt(F_REG, 22), fill=INK_MUTED + (255,))
            y += 130
    elif plate == "exhibit_jlc":
        d.rectangle([sx0, sy0, sx1, sy1], fill=INK + (255,))
        d.rectangle([sx0, sy0, sx1, sy0 + 6], fill=YELLOW + (255,))
        draw_badge(d, sx0 + 84, sy0 + 104, "SAMPLE SPONSOR SLOT", YELLOW, INK, size=22, pad_x=20, pad_y=8)
        draw_badge(d, sx0 + 426, sy0 + 104, "#PR", (37, 42, 53), WHITE, size=22, pad_x=20, pad_y=8)
        d.text((sx0 + 84, sy0 + 240), "JLCPCB", font=fnt(F_BOLD, 102), fill=WHITE + (255,))
        d.text((sx0 + 84, sy0 + 378), "PCB & PCBA Prototyping", font=fnt(F_BOLD, 48), fill=YELLOW + (255,))
        d.text((sx0 + 84, sy0 + 468), "Upload Gerber + BOM + CPL directly for fabrication & assembly.", font=fnt(F_REG, 30), fill=(180, 189, 204, 255))
        d.text((sx0 + 84, sy0 + 544), "Placeholder card previewing PR placement for the 2027 series.", font=fnt(F_MONO_R, 21), fill=INK_MUTED + (255,))
    return img


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SEGS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads((BUILD_DIR / "timeline_v9.json").read_text(encoding="utf-8"))
    total_dur = float(data["total_duration"])
    seg_files = []

    for b in data["beats"]:
        bid, plate = b["id"], b["plate"]
        dur = float(b["duration"])
        prog = (float(b["start"]) + dur * 0.5) / max(1.0, total_dur)
        out_mp4 = SEGS_DIR / f"{bid}.mp4"
        print(f"Rendering {bid:<10} ({dur:5.2f}s) [{plate}]")

        if plate == "splash":
            vf = f"scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.40,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(VIDEO_DIR / b["image"]),
                 "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])
        elif plate == "obs_clip":
            p = CARDS_DIR / f"{bid}.png"
            ov, d = base_desk(prog, b["tag"], b["caption"], dark=True)
            x0, y0, x1, y1 = 220, 96, W - 220, H - 154
            d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
            d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=YELLOW + (255,), width=2)
            ov.save(p)
            ps, pe = b["pip"]
            src_len = max(0.5, pe - ps)
            vw, vh = 1480, 830
            vx = (W - vw) // 2
            fc = (
                f"color=c=#12151C:s={W}x{H}:d={dur:.3f}:r={FPS}[base];"
                f"[0:v]setpts={dur/src_len:.6f}*PTS,scale={vw}:{vh},fps={FPS}[obs];"
                f"[base][obs]overlay={vx}:{y0}[withobs];"
                f"[withobs][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"
            )
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ps:.3f}", "-t", f"{src_len:.3f}", "-i", str(SRC_VIDEO),
                 "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p), "-i", str(VIDEO_DIR / b["wav"]),
                 "-filter_complex", fc, "-map", "[vout]", "-map", "2:a", "-t", f"{dur:.3f}",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out_mp4)])
        else:
            p = CARDS_DIR / f"{bid}.png"
            if plate in ("note", "note_final"):
                render_note(prog, b["tag"], b["num"], b["title"], b["sub"], b["caption"], is_final=(plate == "note_final")).save(p)
            elif plate in DOCS:
                render_letter(prog, b["tag"], plate, b["highlight"], b["caption"]).save(p)
            else:
                render_exhibit(prog, b).save(p)
            vf = f"scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.18,fade=t=out:st={max(0.0, dur-0.16):.2f}:d=0.16,format=yuv420p"
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p),
                 "-i", str(VIDEO_DIR / b["wav"]), "-vf", vf,
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(out_mp4)])
        seg_files.append(out_mp4)

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n", encoding="utf-8")
    raw_cat = BUILD_DIR / "555_LED_v9_raw.mp4"
    out_mp4 = BUILD_DIR / "555_LED_v9_field_notes_en.mp4"
    srt_path = BUILD_DIR / "subtitles_v9_en.srt"

    print("Concatenating v9 segments...")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_cat)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_cat), "-i", str(srt_path),
         "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English", str(out_mp4)])
    raw_cat.unlink(missing_ok=True)
    print(f"\nDONE! v9 Field Note Essay: {out_mp4}")


if __name__ == "__main__":
    main()
