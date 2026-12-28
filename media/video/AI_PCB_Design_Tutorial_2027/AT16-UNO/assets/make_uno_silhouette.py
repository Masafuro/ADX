#!/usr/bin/env python3
"""Generate a clean, mechanically accurate Arduino UNO silhouette + '?' graphic
in the ARLE.cc 3-color visual identity (#FFFFFF / #12151C / #F2E700).

Outputs:
  uno_silhouette_question.svg              (scalable vector)
  uno_silhouette_question.png              (1920x1080 on pure white #FFFFFF)
  uno_silhouette_question_transparent.png  (tight-cropped RGBA transparent PNG)
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = "#12151C"
INK_SUB = "#232936"
YELLOW = "#F2E700"
WHITE = "#FFFFFF"

# Real Arduino UNO Rev3 outline in mm (origin top-left, +Y down, canonical photo orientation):
# - USB Type-B upper-left, DC barrel jack lower-left
# - Digital pins along top edge, Power/Analog pins along bottom edge
# - Iconic 2.54 mm stepped nose on the right side enclosing both right M3 holes
BOARD_POLY_MM = [
    (0.0, 0.0),
    (66.04, 0.0),
    (66.04, 12.95),     # Upper-right step before bevel
    (68.58, 15.49),     # Upper 45-deg bevel out
    (68.58, 48.26),     # Right nose edge
    (66.04, 50.80),     # Lower 45-deg bevel back in
    (66.04, 53.34),     # Bottom-right corner
    (0.0, 53.34),
]

# Flip Y check vs official mounting holes (bottom-left -> top-left means y_new = 53.34 - y_old):
# Official bottom-left: (13.97, 2.54), (15.24, 50.80), (66.04, 7.62), (66.04, 35.56)
# With +Y down (digital pins top, power/analog bottom):
#   (13.97, 50.80) bottom-left near power jack
#   (15.24, 2.54)  top-left near USB/digital
#   (66.04, 45.72) bottom-right inside nose
#   (66.04, 17.78) top-right inside nose
MOUNT_HOLES_MM = [
    (13.97, 50.80, 1.60),
    (15.24, 2.54, 1.60),
    (66.04, 45.72, 1.60),
    (66.04, 17.78, 1.60),
]

# Overhanging connectors (in mm, canonical top-left origin):
# USB Type-B port (upper-left, overhangs left by ~6.35 mm)
USB_RECT_MM = (-6.35, 9.50, 10.05, 21.60)
# DC Barrel Jack (lower-left, overhangs left by ~1.90 mm)
DC_RECT_MM = (-1.90, 40.20, 12.60, 49.20)

# Subtle pin-header hint rows (pure silhouettes/cutout dots — no text/trademarks)
# Digital top headers (two banks of 2.54 mm pitch: 10 pins + 8 pins)
DIG_BANK1_X = [18.8 + i * 2.54 for i in range(10)]
DIG_BANK2_X = [45.6 + i * 2.54 for i in range(8)]
# Bottom headers (Power 8 pins + Analog 6 pins)
PWR_BANK_X = [28.0 + i * 2.54 for i in range(8)]
ANA_BANK_X = [50.8 + i * 2.54 for i in range(6)]
# ICSP 2x3 cluster (right center edge)
ICSP_PINS = [(60.96 + c * 2.54, 25.4 + r * 2.54) for r in range(3) for c in range(2)]


def make_svg(out_path: Path) -> None:
    # ViewBox in mm with crisp padding
    vx, vy, vw, vh = -12.0, -6.0, 88.0, 65.34
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in BOARD_POLY_MM)

    usb_x0, usb_y0, usb_x1, usb_y1 = USB_RECT_MM
    dc_x0, dc_y0, dc_x1, dc_y1 = DC_RECT_MM

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {vw} {vh}" width="1600" height="1188">',
        f'  <rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{WHITE}"/>',
        '  <!-- Arduino UNO-shaped PCB silhouette -->',
        '  <g id="uno-silhouette">',
        f'    <polygon points="{pts}" fill="{INK}"/>',
        f'    <rect x="{usb_x0:.2f}" y="{usb_y0:.2f}" width="{usb_x1 - usb_x0:.2f}" height="{usb_y1 - usb_y0:.2f}" rx="0.8" fill="{INK}"/>',
        f'    <rect x="{dc_x0:.2f}" y="{dc_y0:.2f}" width="{dc_x1 - dc_x0:.2f}" height="{dc_y1 - dc_y0:.2f}" rx="0.8" fill="{INK}"/>',
        '    <!-- Subtle connector seam lines -->',
        f'    <line x1="0.0" y1="{usb_y0 + 0.8:.2f}" x2="0.0" y2="{usb_y1 - 0.8:.2f}" stroke="{WHITE}" stroke-width="0.35" opacity="0.28"/>',
        f'    <line x1="0.0" y1="{dc_y0 + 0.8:.2f}" x2="0.0" y2="{dc_y1 - 0.8:.2f}" stroke="{WHITE}" stroke-width="0.35" opacity="0.28"/>',
        '    <!-- Mounting holes (M3 / 3.2 mm) -->',
    ]
    for hx, hy, hr in MOUNT_HOLES_MM:
        lines.append(f'    <circle cx="{hx:.2f}" cy="{hy:.2f}" r="{hr:.2f}" fill="{WHITE}"/>')

    # Subtle pin hole dots
    lines.append('    <!-- Pin header silhouette dots -->')
    for x in DIG_BANK1_X + DIG_BANK2_X:
        lines.append(f'    <circle cx="{x:.2f}" cy="2.54" r="0.62" fill="{WHITE}" opacity="0.45"/>')
    for x in PWR_BANK_X + ANA_BANK_X:
        lines.append(f'    <circle cx="{x:.2f}" cy="50.80" r="0.62" fill="{WHITE}" opacity="0.45"/>')
    for ix, iy in ICSP_PINS:
        lines.append(f'    <circle cx="{ix:.2f}" cy="{iy:.2f}" r="0.58" fill="{WHITE}" opacity="0.45"/>')

    # Subtle center dashed frame hinting "what goes here?"
    lines.append(
        f'    <rect x="19.5" y="12.0" width="35.0" height="29.34" rx="2.0" fill="none" stroke="{YELLOW}" stroke-width="0.55" stroke-dasharray="2.2,1.8" opacity="0.55"/>'
    )
    # Bold geometric question mark centered in the mystery region
    lines.append(
        f'    <text x="37.0" y="34.2" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-weight="700" font-size="24.5" fill="{YELLOW}">?</text>'
    )
    lines.append('  </g>')
    lines.append('</svg>')
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_pngs(out_full: Path, out_trans: Path) -> None:
    # Render at 2x supersampling for razor-sharp anti-aliasing
    SS = 2
    W, H = 1920 * SS, 1080 * SS
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Scale board so it fills ~52% of frame height cleanly with generous margins
    board_h_mm = 53.34
    board_w_mm = 68.58 + 6.35  # incl. USB overhang
    px_per_mm = (H * 0.56) / board_h_mm
    # Center the full visual footprint (-6.35..68.58, 0..53.34)
    mid_x_mm = (-6.35 + 68.58) / 2.0
    mid_y_mm = 53.34 / 2.0
    cx, cy = W / 2.0, H / 2.0

    def pt(x_mm: float, y_mm: float) -> tuple[float, float]:
        return (cx + (x_mm - mid_x_mm) * px_per_mm, cy + (y_mm - mid_y_mm) * px_per_mm)

    ink_rgba = (18, 21, 28, 255)
    yellow_rgba = (242, 231, 0, 255)
    hole_rgba = (255, 255, 255, 0)  # punched transparent (composited later)

    # Draw subtle soft grounded shadow (very light, strictly on PNG canvas only)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    poly_px = [pt(x, y) for x, y in BOARD_POLY_MM]
    ux0, uy0, ux1, uy1 = USB_RECT_MM
    dx0, dy0, dx1, dy1 = DC_RECT_MM
    off = 10 * SS
    spoly = [(x, y + off) for x, y in poly_px]
    sd.polygon(spoly, fill=(18, 21, 28, 22))
    sd.rounded_rectangle([pt(ux0, uy0)[0], pt(ux0, uy0)[1] + off, pt(ux1, uy1)[0], pt(ux1, uy1)[1] + off], radius=int(0.8 * px_per_mm), fill=(18, 21, 28, 22))
    sd.rounded_rectangle([pt(dx0, dy0)[0], pt(dx0, dy0)[1] + off, pt(dx1, dy1)[0], pt(dx1, dy1)[1] + off], radius=int(0.8 * px_per_mm), fill=(18, 21, 28, 22))

    # Main solid charcoal silhouette
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    fd.polygon(poly_px, fill=ink_rgba)
    fd.rounded_rectangle([*pt(ux0, uy0), *pt(ux1, uy1)], radius=int(0.8 * px_per_mm), fill=ink_rgba)
    fd.rounded_rectangle([*pt(dx0, dy0), *pt(dx1, dy1)], radius=int(0.8 * px_per_mm), fill=ink_rgba)

    # Faint connector edge seam lines so USB/DC read instantaneously
    seam_c = (255, 255, 255, 72)
    fd.line([pt(0.0, uy0 + 0.8), pt(0.0, uy1 - 0.8)], fill=seam_c, width=max(1, int(0.35 * px_per_mm)))
    fd.line([pt(0.0, dy0 + 0.8), pt(0.0, dy1 - 0.8)], fill=seam_c, width=max(1, int(0.35 * px_per_mm)))

    # Subtle mounting hole punches (clear alpha)
    mask_punch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mask_punch)
    for hx, hy, hr in MOUNT_HOLES_MM:
        x0, y0 = pt(hx - hr, hy - hr)
        x1, y1 = pt(hx + hr, hy + hr)
        md.ellipse([x0, y0, x1, y1], fill=(255, 255, 255, 255))

    # Punch holes from fg alpha
    import numpy as np
    fg_arr = np.array(fg)
    punch_arr = np.array(mask_punch)[:, :, 3] > 128
    fg_arr[punch_arr, 3] = 0
    fg = Image.fromarray(fg_arr, mode="RGBA")
    fd = ImageDraw.Draw(fg)

    # Subtle pin-header dot hints (crisp, restrained, no trademarks)
    dot_c = (255, 255, 255, 118)
    for x in DIG_BANK1_X + DIG_BANK2_X:
        r = 0.62 * px_per_mm
        px, py = pt(x, 2.54)
        fd.ellipse([px - r, py - r, px + r, py + r], fill=dot_c)
    for x in PWR_BANK_X + ANA_BANK_X:
        r = 0.62 * px_per_mm
        px, py = pt(x, 50.80)
        fd.ellipse([px - r, py - r, px + r, py + r], fill=dot_c)
    for ix, iy in ICSP_PINS:
        r = 0.58 * px_per_mm
        px, py = pt(ix, iy)
        fd.ellipse([px - r, py - r, px + r, py + r], fill=dot_c)

    # Subtle yellow dashed "mystery design area" rectangle
    rx0, ry0 = pt(19.5, 12.0)
    rx1, ry1 = pt(54.5, 41.34)
    dash_col = (242, 231, 0, 145)
    dash_w = max(2, int(0.50 * px_per_mm))
    dash_len = 2.4 * px_per_mm
    gap_len = 1.9 * px_per_mm

    def dashed_line(p0: tuple[float, float], p1: tuple[float, float]) -> None:
        import math
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        while pos < dist:
            end = min(dist, pos + dash_len)
            fd.line([(p0[0] + ux * pos, p0[1] + uy * pos), (p0[0] + ux * end, p0[1] + uy * end)], fill=dash_col, width=dash_w)
            pos += dash_len + gap_len

    dashed_line((rx0, ry0), (rx1, ry0))
    dashed_line((rx1, ry0), (rx1, ry1))
    dashed_line((rx1, ry1), (rx0, ry1))
    dashed_line((rx0, ry1), (rx0, ry0))

    # Crisp bold safety-yellow question mark centered inside mystery area
    q_font = ImageFont.truetype(FONT_BOLD, int(24.5 * px_per_mm))
    qcx, qcy = pt(37.0, 26.67)
    bb = fd.textbbox((0, 0), "?", font=q_font)
    qw, qh = bb[2] - bb[0], bb[3] - bb[1]
    fd.text((qcx - qw / 2.0 - bb[0], qcy - qh / 2.0 - bb[1]), "?", font=q_font, fill=yellow_rgba)

    # Save transparent tight-cropped PNG (without background shadow so it works on any card)
    fg_1x = fg.resize((1920, 1080), Image.Resampling.LANCZOS)
    tb = fg_1x.getbbox()
    pad = 24
    if tb:
        crop = fg_1x.crop((max(0, tb[0] - pad), max(0, tb[1] - pad), min(1920, tb[2] + pad), min(1080, tb[3] + pad)))
    else:
        crop = fg_1x
    crop.save(out_trans)

    # Save full 1920x1080 pure-white PNG
    from PIL import ImageFilter
    white_bg = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    white_bg = Image.alpha_composite(white_bg, shadow.filter(ImageFilter.GaussianBlur(radius=14 * SS)))
    white_bg = Image.alpha_composite(white_bg, fg)
    white_bg.resize((1920, 1080), Image.Resampling.LANCZOS).convert("RGB").save(out_full)


def main() -> None:
    make_svg(HERE / "uno_silhouette_question.svg")
    render_pngs(HERE / "uno_silhouette_question.png", HERE / "uno_silhouette_question_transparent.png")
    print("DONE:", HERE)


if __name__ == "__main__":
    main()
