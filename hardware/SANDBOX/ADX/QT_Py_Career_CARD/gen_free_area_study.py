#!/usr/bin/env python3
"""
8858 v0.2 Carrier for QT Py — Left Free Area & BFF Layout Study
Generates high-resolution 2D plan & Z-height cross-section comparison diagrams.
"""

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_cache")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon
from matplotlib.gridspec import GridSpec

# Japanese font setup
plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# =============================================================================
# 8858 v0.2 SSOT Geometry Constants (mm, Origin = bottom-left (0, 0))
# =============================================================================
PCB_W = 88.0
PCB_H = 58.0
CORNER_R = 4.0

M3_HOLES = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
M3_DRILL_R = 3.30 / 2.0
M3_WASHER_R = 7.00 / 2.0
M3_KEEPOUT_R = 5.00

MARKERS = [
    ("M1", 6.0, 44.0),
    ("M2", 82.0, 44.0),
    ("M3", 6.0, 14.0),
    ("M4", 82.0, 14.0),
]

# C221002 Right-Angle 20P Eject Header
IDC_X0, IDC_X1 = 21.52, 66.48
IDC_Y0, IDC_Y1 = 44.46, 61.48  # +3.48mm overhang beyond Y=58
IDC_PIN_XS = [32.57 + i * 2.54 for i in range(10)]
IDC_PIN_YS = [45.73, 48.27]
IDC_BOSSES = [(26.73, 46.47), (61.27, 46.47)]

# QT Py (Right slot: Xc = 66.0 mm)
QTPY_W, QTPY_H = 17.8, 20.8
QTPY_XC = 66.0
QTPY_X0 = QTPY_XC - QTPY_W / 2.0  # 57.1
QTPY_X1 = QTPY_XC + QTPY_W / 2.0  # 74.9
QTPY_Y0, QTPY_Y1 = 0.0, QTPY_H
QTPY_PIN_DX = 7.62  # 15.24 mm pitch

# Standard BFF (Left slot: Xc = 22.0 mm)
BFF_W, BFF_H = 17.8, 20.8
BFF_XC = 22.0
BFF_X0 = BFF_XC - BFF_W / 2.0  # 13.1
BFF_X1 = BFF_XC + BFF_W / 2.0  # 30.9
BFF_Y0, BFF_Y1 = 0.0, BFF_H


def draw_dim_h(ax, x0, x1, y, text, color="#1f2937", text_offset=1.6, fontsize=8.5, va="bottom"):
    """Draw a horizontal dimension line with arrowheads and label."""
    ax.annotate(
        "", xy=(x1, y), xytext=(x0, y),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0),
        zorder=20
    )
    ax.plot([x0, x0], [y - 0.9, y + 0.9], color=color, lw=0.8, zorder=20)
    ax.plot([x1, x1], [y - 0.9, y + 0.9], color=color, lw=0.8, zorder=20)
    ax.text(
        (x0 + x1) / 2.0, y + text_offset, text,
        ha="center", va=va, fontsize=fontsize, fontweight="bold", color=color,
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
        zorder=21
    )


def draw_dim_v(ax, x, y0, y1, text, color="#1f2937", text_offset=1.6, fontsize=8.5, ha="left", rot=90):
    """Draw a vertical dimension line with arrowheads and label."""
    ax.annotate(
        "", xy=(x, y1), xytext=(x, y0),
        arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0),
        zorder=20
    )
    ax.plot([x - 0.9, x + 0.9], [y0, y0], color=color, lw=0.8, zorder=20)
    ax.plot([x - 0.9, x + 0.9], [y1, y1], color=color, lw=0.8, zorder=20)
    ax.text(
        x + text_offset, (y0 + y1) / 2.0, text,
        ha=ha, va="center", rotation=rot, fontsize=fontsize, fontweight="bold", color=color,
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
        zorder=21
    )


def draw_8858_base(ax):
    """Draw the exact 8858 v0.2 PCB outline, keepouts, markers, and 20P IDC."""
    # PCB Rounded Outline
    pcb = FancyBboxPatch(
        (0, 0), PCB_W, PCB_H,
        boxstyle=f"round,pad=0,rounding_size={CORNER_R}",
        fc="#eef6f0", ec="#1b5e20", lw=1.8, zorder=1
    )
    ax.add_patch(pcb)

    # Card guide keepouts (X=0..3, 85..88, Y=4..54)
    for gx0 in (0.0, 85.0):
        ax.add_patch(Rectangle(
            (gx0, 4.0), 3.0, 50.0,
            fc="#fde2e2", ec="#d32f2f", lw=0.6, hatch="///", alpha=0.7, zorder=2
        ))

    # Optical markers M1..M4 (6x6 mm)
    for name, mx, my in MARKERS:
        ax.add_patch(Rectangle(
            (mx - 3.0, my - 3.0), 6.0, 6.0,
            fc="#fff8e1", ec="#d97706", lw=0.7, ls="--", alpha=0.85, zorder=3
        ))
        ax.text(mx, my, name, ha="center", va="center", fontsize=6.5, color="#92400e", fontweight="bold", zorder=4)

    # M3 Mounting Holes + Washer + Keepout (R=5.0)
    for hx, hy in M3_HOLES:
        ax.add_patch(Circle((hx, hy), M3_KEEPOUT_R, fc="#fecaca", ec="#dc2626", lw=0.8, ls="--", alpha=0.65, zorder=3))
        ax.add_patch(Circle((hx, hy), M3_WASHER_R, fc="none", ec="#991b1b", lw=0.6, ls=":", zorder=4))
        ax.add_patch(Circle((hx, hy), M3_DRILL_R, fc="white", ec="#374151", lw=1.0, zorder=5))

    # 20P Right-Angle Eject Header (C221002)
    ax.add_patch(Rectangle(
        (IDC_X0, IDC_Y0), IDC_X1 - IDC_X0, IDC_Y1 - IDC_Y0,
        fc="#374151", ec="#111827", lw=1.2, alpha=0.88, zorder=6
    ))
    # IDC pins
    for px in IDC_PIN_XS:
        for py in IDC_PIN_YS:
            ax.add_patch(Circle((px, py), 0.55, fc="#f59e0b", ec="#111827", lw=0.4, zorder=7))
    # IDC boss holes
    for bx, by in IDC_BOSSES:
        ax.add_patch(Circle((bx, by), 1.4, fc="#9ca3af", ec="#111827", lw=0.6, zorder=7))
    ax.text(
        44.0, 54.0, "20P Right-Angle IDC (C221002)\nX=21.52~66.48 / Y=44.46~61.48",
        ha="center", va="center", fontsize=7.5, color="white", fontweight="bold", zorder=8
    )

    # Pinout silkscreen band (Y=39.0..44.0)
    ax.add_patch(Rectangle(
        (22.0, 39.0), 44.0, 5.0,
        fc="#e5e7eb", ec="#6b7280", lw=0.7, ls=":", alpha=0.75, zorder=3
    ))
    ax.text(
        44.0, 41.5, "IDC ピン表シルク推奨帯 (Y=39~44)",
        ha="center", va="center", fontsize=6.5, color="#374151", zorder=4
    )

    # Effective I/O Edge guideline (Y=0, X=11..77)
    ax.plot([11.0, 77.0], [0.0, 0.0], color="#0284c7", lw=2.8, zorder=9)
    ax.text(44.0, -5.8, "▼ 前面 I/O Edge (Y=0 / 有効長 66.0 mm: X=11.0~77.0) ▼",
            ha="center", va="top", fontsize=7.8, color="#0369a1", fontweight="bold")


def draw_qtpy(ax):
    """Draw Adafruit QT Py on the right (Xc=66.0)."""
    # Board body
    ax.add_patch(FancyBboxPatch(
        (QTPY_X0, QTPY_Y0), QTPY_W, QTPY_H,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#312e81", ec="#1e1b4b", lw=1.4, alpha=0.92, zorder=10
    ))
    # USB-C protruding -1.2mm
    ax.add_patch(Rectangle(
        (QTPY_XC - 4.5, -1.2), 9.0, 7.4,
        fc="#cbd5e1", ec="#334155", lw=1.0, zorder=11
    ))
    ax.text(QTPY_XC, 2.4, "USB-C", ha="center", va="center", fontsize=6.5, color="#0f172a", fontweight="bold", zorder=12)

    # STEMMA QT on top edge
    ax.add_patch(Rectangle(
        (QTPY_XC - 3.0, QTPY_Y1 - 4.2), 6.0, 4.2,
        fc="#f8fafc", ec="#475569", lw=0.8, zorder=11
    ))
    ax.text(QTPY_XC, QTPY_Y1 - 2.1, "QT", ha="center", va="center", fontsize=5.8, color="#0f172a", fontweight="bold", zorder=12)

    # 2x7 pins
    pin_ys = [2.78 + i * 2.54 for i in range(7)]
    for side in (-1, 1):
        px = QTPY_XC + side * QTPY_PIN_DX
        for py in pin_ys:
            ax.add_patch(Circle((px, py), 0.65, fc="#fbbf24", ec="#78350f", lw=0.5, zorder=12))

    ax.text(
        QTPY_XC, 11.4, "Adafruit QT Py\n17.8×20.8 mm\n(Xc=66.0)",
        ha="center", va="center", fontsize=7.0, color="white", fontweight="bold", zorder=13
    )

    # STEMMA QT cable clearance area above QT Py
    ax.add_patch(Rectangle(
        (QTPY_XC - 4.5, QTPY_Y1), 9.0, IDC_Y0 - QTPY_Y1,
        fc="#ede9fe", ec="#7c3aed", lw=0.8, ls="--", alpha=0.55, zorder=4
    ))
    ax.text(
        QTPY_XC + 6.8, 30.5, "STEMMA QT\n開放 23.7mm",
        ha="center", va="center", fontsize=6.5, color="#5b21b6", fontweight="bold", zorder=9
    )


def build_figure():
    fig = plt.figure(figsize=(18.5, 12.2), dpi=200, facecolor="white")
    gs = GridSpec(2, 2, height_ratios=[1.52, 0.82], hspace=0.30, wspace=0.13,
                  left=0.04, right=0.97, top=0.885, bottom=0.055)

    fig.suptitle(
        "8858 v0.2 キャリア設計スタディ：QT Py 右寄せ時の左側フリーエリア実測 vs BFF 配置 & ワイド拡張比較",
        fontsize=14.5, fontweight="bold", color="#0f172a", y=0.970
    )
    fig.text(
        0.5, 0.938,
        "基準規格：8858 Form Factor v0.2 (88.0×58.0 mm, R4, M3 76×46, C221002 Right-Angle IDC @ (44,47), 標準筐体上面クリアランス 13.4 mm)",
        ha="center", fontsize=9.5, color="#475569"
    )

    # =========================================================================
    # PANEL A: Pure Left Free Area with QT Py on Right
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    draw_8858_base(ax1)
    draw_qtpy(ax1)

    # Main Left Free Area (avoiding M3 X=11, QT Py -2mm = 55.1, IDC silk Y=39.0)
    free_x0, free_x1 = 11.0, 55.1
    # Extended zone up to IDC rear edge Y=44.46
    ax1.add_patch(Rectangle(
        (free_x0, 39.0), free_x1 - free_x0, IDC_Y0 - 39.0,
        fc="#bae6fd", ec="#0284c7", lw=0.8, ls=":", alpha=0.45, zorder=4
    ))
    # Core free zone (Y=0..39.0)
    ax1.add_patch(Rectangle(
        (free_x0, 0.5), free_x1 - free_x0, 38.5,
        fc="#38bdf8", ec="#0369a1", lw=1.6, ls="-", alpha=0.28, zorder=5
    ))

    # Auxiliary SMD wing between M1 & M3 (X=3..11, Y=17..41)
    ax1.add_patch(Rectangle(
        (3.0, 17.0), 8.0, 24.0,
        fc="#a7f3d0", ec="#059669", lw=1.0, ls="--", alpha=0.45, zorder=4
    ))
    ax1.text(7.0, 29.0, "左補助\n8×24", ha="center", va="center", fontsize=6.5, color="#065f46", fontweight="bold", zorder=8)

    # Center label for free area
    ax1.text(
        33.0, 20.5,
        "左側フリーエリア\n（I/O Edge 連続）\n\n"
        "幅 44.1 × 奥行 39.0 mm\n"
        "(IDC帯除外・QT Py 2mm離隔)\n"
        "※IDC背面まで最大 44.1×44.5",
        ha="center", va="center", fontsize=8.2, color="#0c4a6e", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.40", fc="white", ec="#0284c7", lw=1.1, alpha=0.94),
        zorder=15
    )

    # Dimensions on Panel A
    draw_dim_h(ax1, 11.0, 55.1, 35.5, "有効フリー幅 44.1 mm (M3端〜QT Py 2mm離隔)", color="#0369a1", text_offset=1.2, fontsize=7.8)
    draw_dim_h(ax1, 11.0, 57.1, 3.8, "純 I/O Edge 残幅 46.1 mm", color="#0c4a6e", text_offset=1.1, fontsize=7.8)
    draw_dim_v(ax1, 12.6, 0.0, 39.0, "奥行 39.0 mm", color="#0369a1", text_offset=1.5, fontsize=7.8)
    draw_dim_v(ax1, 53.6, 0.0, 44.46, "最大 44.5 mm", color="#0284c7", text_offset=-1.5, ha="right", fontsize=7.5)
    draw_dim_h(ax1, 74.9, 77.0, 9.0, "+2.1", color="#475569", text_offset=1.2, fontsize=6.8)

    ax1.set_title("A. QT Py 右寄せ (Xc=66.0) 時の左側フリーエリア実測", fontsize=11.0, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlim(-4.5, 92.5)
    ax1.set_ylim(-9.8, 65.0)
    ax1.set_aspect("equal")
    ax1.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax1.set_xlabel("X [mm]", fontsize=8.5)
    ax1.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL B: Placing BFF on Left vs Wide Expansion Overlay & Collisions
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    draw_8858_base(ax2)
    draw_qtpy(ax2)

    # 1) Standard BFF (Xc=22.0, 17.8x20.8 mm)
    ax2.add_patch(FancyBboxPatch(
        (BFF_X0, BFF_Y0), BFF_W, BFF_H,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#f59e0b", ec="#92400e", lw=1.6, alpha=0.88, zorder=10
    ))
    # BFF 2x7 pins (mirror)
    pin_ys = [2.78 + i * 2.54 for i in range(7)]
    for side in (-1, 1):
        px = BFF_XC + side * QTPY_PIN_DX
        for py in pin_ys:
            ax2.add_patch(Circle((px, py), 0.65, fc="#fef3c7", ec="#78350f", lw=0.5, zorder=12))

    # Pin-inner effective I/O Edge of BFF (12.7 mm wide!)
    eff_x0, eff_x1 = BFF_XC - 6.35, BFF_XC + 6.35
    ax2.add_patch(Rectangle(
        (eff_x0, -1.2), 12.7, 5.2,
        fc="#ef4444", ec="#991b1b", lw=1.2, alpha=0.82, zorder=13
    ))
    ax2.text(BFF_XC, 1.4, "12.7mm", ha="center", va="center", fontsize=6.5, color="white", fontweight="bold", zorder=14)
    ax2.text(
        BFF_XC, 12.0, "標準 BFF\n17.8×20.8\n(Xc=22.0)",
        ha="center", va="center", fontsize=7.2, color="#451a03", fontweight="bold", zorder=13
    )

    # 2) Collision Example A: LiIon BFF side JST connector going left into M3 keepout!
    ax2.annotate(
        "LiIon BFF:\n左側面JSTが\nM3座面干渉!",
        xy=(11.5, 10.4), xytext=(-3.2, 22.5),
        fontsize=7.0, fontweight="bold", color="#b91c1c",
        bbox=dict(boxstyle="round,pad=0.25", fc="#fef2f2", ec="#dc2626", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.3),
        zorder=22
    )
    ax2.add_patch(Rectangle((9.0, 7.0), 4.1, 6.8, fc="#dc2626", ec="#7f1d1d", lw=0.9, ls="--", alpha=0.45, zorder=11))

    # 3) Collision Example B: DC Power BFF (26.6 x 30.4 mm) centered at Xc=22.0
    dc_w, dc_h = 26.6, 30.4
    dc_x0 = BFF_XC - dc_w / 2.0  # 8.7 -> collides with M3 keepout (X=11.0) & M3 marker (X=9.0)!
    ax2.add_patch(Rectangle(
        (dc_x0, 0.0), dc_w, dc_h,
        fc="none", ec="#dc2626", lw=1.5, ls=(0, (4, 2)), zorder=14
    ))
    ax2.text(
        10.0, 31.0,
        "DC Power BFF 外形 (26.6×30.4)\n→ 左M3座面・M3マーカー衝突＋H=12.6アウト",
        ha="left", va="bottom", fontsize=6.6, color="#b91c1c", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.20", fc="#fef2f2", ec="#ef4444", lw=0.7, alpha=0.94),
        zorder=22
    )

    # 4) Wide ADX Mini-Expansion Envelope Overlay (42 x 28 mm, X=12..54, Y=0..28)
    wide_x0, wide_x1, wide_y0, wide_y1 = 12.0, 54.0, 0.0, 28.0
    ax2.add_patch(Rectangle(
        (wide_x0, wide_y0), wide_x1 - wide_x0, wide_y1 - wide_y0,
        fc="#06b6d4", ec="#0e7490", lw=1.8, ls="--", alpha=0.14, zorder=9
    ))
    # Rear horizontal connector concept inside wide expansion (e.g. 2x7P at Y=23..26)
    ax2.add_patch(Rectangle(
        (23.0, 23.0), 20.0, 3.8,
        fc="#0e7490", ec="#164e63", lw=1.0, alpha=0.85, zorder=15
    ))
    ax2.text(33.0, 24.9, "奥側横ピン案 (2×7P)", ha="center", va="center", fontsize=6.5, color="white", fontweight="bold", zorder=16)

    # Unused gap between BFF and QT Py
    draw_dim_h(ax2, 30.9, 57.1, 10.4, "中央に余る 26.2 mm", color="#64748b", text_offset=1.3, fontsize=7.8)

    # Compare effective I/O edges at bottom
    draw_dim_h(ax2, 12.0, 54.0, 36.6, "ワイド拡張案: 42×28 mm (前面 I/O Edge ~40 mm = BFFの3倍!)", color="#0e7490", text_offset=1.0, fontsize=7.4)
    draw_dim_h(ax2, eff_x0, eff_x1, -2.2, "BFF 有効幅 12.7", color="#dc2626", text_offset=-1.5, fontsize=7.0, va="top")

    ax2.set_title("B. 左へ標準 BFF を置いた場合の実態 vs ワイド拡張 (42×28) 比較", fontsize=11.0, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlim(-4.5, 92.5)
    ax2.set_ylim(-9.8, 65.0)
    ax2.set_aspect("equal")
    ax2.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax2.set_xlabel("X [mm]", fontsize=8.5)
    ax2.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL C (Bottom Full Width): Z-Height Cross-Section Stackup Study
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, :])

    # Reference Z planes
    # Bottom inner enclosure wall: Z = -5.0 mm
    # PCB: Z = 0.0 to 1.6 mm (wait: let's set PCB top surface = Z=0.0 so clearance = 13.4 mm is super intuitive!)
    # Top inner enclosure wall: Z = +13.4 mm
    # Bottom inner enclosure wall: Z = -1.6 - 5.0 = -6.6 mm

    ax3.axhspan(-6.6, -1.6, color="#f1f5f9", alpha=0.8, zorder=0)
    ax3.axhspan(-1.6, 0.0, color="#86efac", ec="#166534", lw=1.2, alpha=0.85, zorder=2)
    ax3.axhline(13.4, color="#dc2626", lw=2.0, ls="--", zorder=10)
    ax3.axhspan(13.4, 20.5, color="#fee2e2", alpha=0.55, zorder=1)
    ax3.axhline(-6.6, color="#475569", lw=1.4, ls="-", zorder=10)

    ax3.text(0.6, -0.8, "キャリア PCB (1.6 mm)", va="center", ha="left", fontsize=7.8, fontweight="bold", color="#14532d", zorder=5)
    ax3.text(0.6, -4.1, "下面クリアランス 5.0 mm\n(THTリード ≤3.0 mm)", va="center", ha="left", fontsize=7.2, color="#475569", zorder=5)
    ax3.text(0.8, 14.0, "▲ 8858 標準筐体 天面内壁\n   (上面クリアランス Z = +13.40 mm)",
             va="bottom", ha="left", fontsize=8.0, fontweight="bold", color="#b91c1c",
             bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#fca5a5", lw=0.8, alpha=0.92), zorder=11)

    # Bar stackup cases along X (shifted slightly right so left margin holds reference labels cleanly)
    cases = [
        (21.0, 10.5, "① QT Py\n(5.0mmソケット\n+標準モールド)",
         [(5.0, "#64748b", "ソケット 5.0"), (2.54, "#1e293b", "樹脂 2.54"), (5.8, "#4338ca", "QT Py 5.8")],
         "計 13.34 mm\n(余裕 0.06: 公差ギリ)", "#d97706"),

        (38.0, 10.5, "② QT Py\n(3.5mmソケット\n+ショートピン)",
         [(3.5, "#64748b", "3.5"), (1.5, "#1e293b", "1.5"), (5.8, "#4338ca", "QT Py 5.8")],
         "計 10.80 mm\n(余裕 +2.6 mm OK)", "#15803d"),

        (55.0, 10.5, "③ CAN BFF\n(5.0mmソケット\n+標準モールド)",
         [(5.0, "#64748b", "ソケット 5.0"), (2.54, "#1e293b", "樹脂 2.54"), (7.1, "#f59e0b", "CAN BFF 7.1")],
         "計 14.64 mm\n天面衝突 OUT!", "#dc2626"),

        (72.0, 10.5, "④ CAN BFF\n(3.5mmソケット\n+ショートピン)",
         [(3.5, "#64748b", "3.5"), (1.5, "#1e293b", "1.5"), (7.1, "#f59e0b", "CAN BFF 7.1")],
         "計 12.10 mm\n(余裕 +1.3 mm OK)", "#0369a1"),

        (89.0, 10.5, "⑤ DC Power BFF\n(単体 H=12.6mm\n+3.5mmソケット)",
         [(3.5, "#64748b", "3.5"), (1.5, "#1e293b", "1.5"), (12.6, "#ef4444", "DC BFF 12.6")],
         "計 17.60 mm\n完全アウト!", "#dc2626"),
    ]

    for xc, w, title, segs, status, scolor in cases:
        z = 0.0
        for h, col, stxt in segs:
            ax3.add_patch(Rectangle((xc - w / 2.0, z), w, h, fc=col, ec="white", lw=0.8, alpha=0.92, zorder=6))
            if h >= 2.0:
                ax3.text(xc, z + h / 2.0, stxt, ha="center", va="center", fontsize=6.8, color="white", fontweight="bold", zorder=7)
            else:
                ax3.text(xc + w / 2.0 + 0.5, z + h / 2.0, stxt, ha="left", va="center", fontsize=6.3, color="#1e293b", fontweight="bold", zorder=7)
            z += h
        # Status badge cleanly above every bar
        ax3.text(xc, z + 0.5, status, ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=scolor,
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=scolor, lw=1.0), zorder=12)
        # Bottom label
        ax3.text(xc, -6.35, title, ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#0f172a",
                 bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#cbd5e1", lw=0.6, alpha=0.94), zorder=12)

    # Note box on right/left
    ax3.set_title("C. Z方向スタックアップ断面検証（ピンヘッダ樹脂モールド厚込み・標準筐体 Z上限 = +13.40 mm）",
                  fontsize=11.0, fontweight="bold", color="#0f172a", pad=8)
    ax3.set_xlim(0.0, 100.0)
    ax3.set_ylim(-7.0, 20.5)
    ax3.set_ylabel("PCB上面基準 Z [mm]", fontsize=8.5)
    ax3.set_xticks([])
    ax3.grid(True, axis="y", ls=":", lw=0.5, color="#cbd5e1")

    out_png = "qtpy_left_area_bff_study.png"
    out_svg = "qtpy_left_area_bff_study.svg"
    fig.savefig(out_png, dpi=200)
    fig.savefig(out_svg)
    plt.close(fig)
    print(f"Saved: {out_png}, {out_svg}")


if __name__ == "__main__":
    build_figure()
