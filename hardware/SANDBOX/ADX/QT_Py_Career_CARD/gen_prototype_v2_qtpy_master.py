#!/usr/bin/env python3
"""
ADX Prototype CARD v2 (Universal Proto & QT Py Carrier) — Master Architecture Diagram (Plan A: Normally-Closed)
- Single Gerber serves BOTH DIY Bare PCB (THT) and Crowd Supply Semi-PCBA (SMD + 3.5mm Low-Profile Socket)
- Omits v1's front r=5 breakout row -> replaced by right-front QT Py 2x7P (also serves as front signal breakout)
- All 12 signals (11 GPIO + GND) routed cleanly through Right SMD Wing Bottom (8.0 mm wide, 0.60 mm pitch)
- Left 18x14 = 252 holes (45.7 x 35.6 mm, up to 9-pole 5.08 mm terminal block) are 100% ZERO-TRACE
- Normally-Closed cuttable solder jumpers (SJ1..SJ13) in spacious QT Py interior
"""

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_cache")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from matplotlib.gridspec import GridSpec

plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# =============================================================================
# 8858 v0.2 & Prototype CARD v2 Master Grid Constants (mm)
# =============================================================================
PCB_W, PCB_H, CORNER_R = 88.0, 58.0, 4.0
M3_HOLES = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
IDC_X0, IDC_X1, IDC_Y0, IDC_Y1 = 21.52, 66.48, 44.46, 61.48
IDC_PIN_XS = [32.57 + i * 2.54 for i in range(10)]
IDC_PIN_YS = [45.73, 48.27]
IDC_BOSSES = [(26.73, 46.47), (61.27, 46.47)]

COLS = list(range(26))
ROWS = list(range(15))
XS = [12.25 + c * 2.54 for c in COLS]  # 12.25 .. 75.75
YS = [2.90 + r * 2.54 for r in ROWS]   # 2.90 .. 38.46

BUS_PINS = {
    3: ("G", "GND"), 4: ("P1", "A0"), 5: ("G", "GND"), 6: ("P2", "A1"),
    7: ("G", "GND"), 8: ("P3", "A2"), 9: ("P4", "TX"), 10: ("P5", "RX"),
    11: ("P6", "SCL"), 12: ("P7", "SDA"), 13: ("G", "GND"), 14: ("P8", "A3"),
    15: ("P9", "MO"), 16: ("P10", "MI"), 17: ("P11", "SCK"), 18: ("G", "GND"),
    19: ("5V", "VBUS"), 20: ("5V", "VBUS"), 21: ("5V", "VBUS"), 22: ("5V", "VBUS"),
}

# QT Py on Master Grid: c=18 & c=24, r=0..6
QTPY_C_L, QTPY_C_R = 18, 24
QTPY_XC = (XS[QTPY_C_L] + XS[QTPY_C_R]) / 2.0  # 65.59
QTPY_X0, QTPY_X1 = QTPY_XC - 8.9, QTPY_XC + 8.9  # 56.69..74.49
QTPY_Y0, QTPY_Y1 = 0.12, 20.92

QTPY_LEFT_PINS = ["5V", "GND", "3V", "MO", "MI", "SCK", "RX"]
QTPY_RIGHT_PINS = ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]

NET_COLOR = {
    "5V": "#dc2626", "GND": "#1f2937", "3V": "#9ca3af",
    "MO": "#2563eb", "MI": "#1d4ed8", "SCK": "#0284c7", "A3": "#0369a1",
    "SDA": "#059669", "SCL": "#047857",
    "TX": "#7c3aed", "RX": "#9333ea", "A2": "#a21caf",
    "A0": "#d97706", "A1": "#ea580c",
}
PIN_TO_BUS_COL = {
    "A0": 4, "A1": 6, "A2": 8, "TX": 9, "RX": 10,
    "SCL": 11, "SDA": 12, "A3": 14, "MO": 15, "MI": 16, "SCK": 17,
    "GND": 18,
}


def draw_dim_h(ax, x0, x1, y, text, color="#0f172a", offset=1.1, fs=7.4, va="bottom"):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0), zorder=25)
    ax.plot([x0, x0], [y - 0.8, y + 0.8], color=color, lw=0.8, zorder=25)
    ax.plot([x1, x1], [y - 0.8, y + 0.8], color=color, lw=0.8, zorder=25)
    ax.text((x0 + x1) / 2.0, y + offset, text, ha="center", va=va,
            fontsize=fs, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92), zorder=26)


def draw_dim_v(ax, x, y0, y1, text, color="#0f172a", offset=1.4, fs=7.4, ha="left"):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.1, shrinkA=0, shrinkB=0), zorder=25)
    ax.plot([x - 0.8, x + 0.8], [y0, y0], color=color, lw=0.8, zorder=25)
    ax.plot([x - 0.8, x + 0.8], [y1, y1], color=color, lw=0.8, zorder=25)
    ax.text(x + offset, (y0 + y1) / 2.0, text, ha=ha, va="center", rotation=90,
            fontsize=fs, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92), zorder=26)


def draw_nc_sj(ax, cx, cy, col="#f59e0b"):
    """Draw a Normally-Closed cuttable solder jumper (two pads linked by a thin neck)."""
    # Left & right half-pads
    ax.add_patch(Rectangle((cx - 0.85, cy - 0.58), 0.70, 1.16, fc=col, ec="#78350f", lw=0.5, zorder=12))
    ax.add_patch(Rectangle((cx + 0.15, cy - 0.58), 0.70, 1.16, fc=col, ec="#78350f", lw=0.5, zorder=12))
    # Thin cuttable neck bridging them (Normally-Closed!)
    ax.plot([cx - 0.18, cx + 0.18], [cy, cy], color="#92400e", lw=1.6, zorder=13)


def draw_base_v2(ax, show_smd_wings=True):
    ax.add_patch(FancyBboxPatch(
        (0, 0), PCB_W, PCB_H,
        boxstyle=f"round,pad=0,rounding_size={CORNER_R}",
        fc="#edf5ef", ec="#166534", lw=1.8, zorder=1
    ))

    for gx0 in (0.0, 85.0):
        ax.add_patch(Rectangle(
            (gx0, 4.0), 3.0, 50.0,
            fc="#fde2e2", ec="#dc2626", lw=0.6, hatch="///", alpha=0.62, zorder=2
        ))

    if show_smd_wings:
        for wx0, lbl in ((3.2, "左SMD翼\n1.27mm\n130P"), (77.2, "右SMD翼\n1.27mm\n130P")):
            ax.add_patch(Rectangle(
                (wx0, 11.2), 7.6, 35.6,
                fc="#fef9c3", ec="#ca8a04", lw=0.8, ls="--", alpha=0.72, zorder=2
            ))
            ax.text(wx0 + 3.8, 29.0, lbl, ha="center", va="center",
                    fontsize=5.8, color="#854d0e", fontweight="bold", zorder=3)

    for hx, hy in M3_HOLES:
        ax.add_patch(Circle((hx, hy), 5.0, fc="#fecaca", ec="#dc2626", lw=0.8, ls="--", alpha=0.58, zorder=3))
        ax.add_patch(Circle((hx, hy), 3.5, fc="none", ec="#991b1b", lw=0.6, ls=":", zorder=4))
        ax.add_patch(Circle((hx, hy), 1.65, fc="white", ec="#374151", lw=1.0, zorder=5))

    ax.add_patch(Rectangle(
        (IDC_X0, IDC_Y0), IDC_X1 - IDC_X0, IDC_Y1 - IDC_Y0,
        fc="#334155", ec="#0f172a", lw=1.2, alpha=0.90, zorder=6
    ))
    for px in IDC_PIN_XS:
        for py in IDC_PIN_YS:
            ax.add_patch(Circle((px, py), 0.55, fc="#f59e0b", ec="#0f172a", lw=0.4, zorder=7))
    for bx, by in IDC_BOSSES:
        ax.add_patch(Circle((bx, by), 1.4, fc="#94a3b8", ec="#0f172a", lw=0.6, zorder=7))
    ax.text(44.0, 54.0, "20P Right-Angle IDC (C221002)\nADX-BUS v5.0 / 8858 v0.2 標準",
            ha="center", va="center", fontsize=7.2, color="white", fontweight="bold", zorder=8)

    for c, (short_lbl, _) in BUS_PINS.items():
        col_txt = "#dc2626" if short_lbl == "5V" else ("#374151" if short_lbl == "G" else "#1e3a8a")
        ax.text(XS[c], 41.6, short_lbl, ha="center", va="center", rotation=90,
                fontsize=6.2, fontweight="bold", color=col_txt, zorder=8)

    # Master Grid Holes (skip QT Py interior c=19..23, r=0..6 AND THT/SMD dedicated pad area c=18..19/23..25 r=8..13 kept clean on v2)
    for r in ROWS:
        for c in COLS:
            if (19 <= c <= 23) and (0 <= r <= 6):
                continue  # QT Py interior keepout (Safety silk on Top / Spacious NC-SJs on Bottom)
            x, y = XS[c], YS[r]
            is_left_io = (c <= 17 and r in (0, 1))
            is_bus = (r == 14 and c in BUS_PINS)
            is_qtpy_pin = (c in (QTPY_C_L, QTPY_C_R) and r <= 6)

            if is_bus:
                fc, ec, rad = "#fde68a", "#b45309", 0.78
            elif is_qtpy_pin:
                # Unified Φ1.00 / Φ1.65 mm for ALL 14 QT Py socket pins!
                fc, ec, rad = "#c7d2fe", "#3730a3", 0.82
            elif is_left_io:
                # Large Φ1.25 / Φ1.95 mm for 5.08mm terminal blocks (up to 9 poles!)
                fc, ec, rad = "#bae6fd", "#0369a1", 0.92
            else:
                fc, ec, rad = "white", "#64748b", 0.64

            ax.add_patch(Circle((x, y), rad, fc=fc, ec=ec, lw=0.65, zorder=5))
            ax.add_patch(Circle((x, y), rad * 0.45, fc="white", ec="none", zorder=5.2))

    # r=14 breakout row frame
    ax.add_patch(Rectangle(
        (XS[3] - 1.25, YS[14] - 1.15), (XS[22] - XS[3]) + 2.5, 2.3,
        fc="none", ec="#b45309", lw=1.0, ls="-", zorder=6
    ))


def build_figure():
    fig = plt.figure(figsize=(19.2, 12.6), dpi=200, facecolor="white")
    gs = GridSpec(2, 2, height_ratios=[1.58, 0.64], hspace=0.25, wspace=0.12,
                  left=0.035, right=0.975, top=0.885, bottom=0.04)

    fig.suptitle(
        "ADX Prototype CARD v2 [Universal Proto & QT Py Carrier] — 案 A（Normally-Closed）マスター設計図",
        fontsize=14.4, fontweight="bold", color="#0f172a", y=0.970
    )
    fig.text(
        0.5, 0.938,
        "手前 r=5 を廃し右手前を QT Py 型 2×7P へ刷新 ｜ 同一ガーバー 1 枚で「DIY ベア PCB (THT)」と「Crowd Supply 完成品 PCBA (SMD)」に完全両対応",
        ha="center", fontsize=9.4, color="#475569"
    )

    # =========================================================================
    # PANEL A: TOP VIEW — Zoning, Hole Specs & THT/SMD Hybrid Protection
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    draw_base_v2(ax1, show_smd_wings=True)

    # 1) Left Zero-Trace Universal Prairie (c=0..17, r=0..13 = 252 holes)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.2, YS[0] - 1.2), (XS[17] - XS[0]) + 2.4, (YS[13] - YS[0]) + 2.4,
        fc="#38bdf8", ec="#0284c7", lw=1.6, alpha=0.13, zorder=4
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 23.0,
        "左側 完全無配線 ユニバーサル大草原\n"
        "18 列 × 14 行 = 252 穴 (45.7 × 35.6 mm)\n"
        "・表裏配線 0 本（高圧絶縁 / 自由改造 OK）\n"
        "・市販 BFF / DIP IC / センサー自由搭載",
        ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0c4a6e",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#0284c7", lw=1.1, alpha=0.94),
        zorder=15
    )

    # Front left large holes (r=0,1 -> Φ1.25 for 5.08mm terminal blocks up to 9 poles)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.2, 0.2), (XS[17] - XS[0]) + 2.4, 8.2,
        fc="#0ea5e9", ec="#0369a1", lw=1.1, ls="--", alpha=0.22, zorder=8
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 10.3,
        "r=0,1 大径 Φ1.25 (36穴)：5.08mm 産業用端子台 最大 9 極",
        ha="center", va="bottom", fontsize=6.7, fontweight="bold", color="#0369a1",
        bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#38bdf8", lw=0.7, alpha=0.94),
        zorder=15
    )

    # 2) QT Py Slot (c=18 & c=24, r=0..6, unified Φ1.00 mm holes!)
    ax1.add_patch(FancyBboxPatch(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#312e81", ec="#1e1b4b", lw=1.6, alpha=0.82, zorder=10
    ))
    ax1.add_patch(Rectangle((QTPY_XC - 4.5, -1.08), 9.0, 7.2, fc="#e2e8f0", ec="#334155", lw=1.0, zorder=11))
    ax1.text(QTPY_XC, 2.5, "USB-C (-1.1)", ha="center", va="center", fontsize=5.9, fontweight="bold", color="#0f172a", zorder=12)
    ax1.add_patch(Rectangle((QTPY_XC - 3.0, QTPY_Y1 - 4.0), 6.0, 4.0, fc="#f8fafc", ec="#475569", lw=0.8, zorder=11))
    ax1.text(QTPY_XC, QTPY_Y1 - 2.0, "QT", ha="center", va="center", fontsize=5.6, fontweight="bold", color="#0f172a", zorder=12)

    for r in range(7):
        ax1.text(XS[QTPY_C_L] + 1.15, YS[r], QTPY_LEFT_PINS[r], ha="left", va="center",
                 fontsize=5.3, fontweight="bold", color="#fef08a", zorder=13)
        ax1.text(XS[QTPY_C_R] - 1.15, YS[r], QTPY_RIGHT_PINS[r], ha="right", va="center",
                 fontsize=5.3, fontweight="bold", color="#e0e7ff", zorder=13)
    ax1.text(QTPY_XC, 10.9, "QT Py ONLY\nΦ1.00統一\n(NO XIAO)", ha="center", va="center",
             fontsize=5.7, fontweight="bold", color="white", zorder=13)

    # 3V local tap indicator right beside c=18, r=2
    ax1.annotate(
        "3.3V ローカル引出し\n(ADX-BUS 非配電)",
        xy=(XS[18] - 0.8, YS[2]), xytext=(40.0, 5.2),
        fontsize=5.8, fontweight="bold", color="#6d28d9",
        bbox=dict(boxstyle="round,pad=0.16", fc="#f5f3ff", ec="#8b5cf6", lw=0.7, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#8b5cf6", lw=1.0),
        zorder=22
    )

    # 3) STEMMA QT Cable Clearance (c=20..22, r=7..13)
    ax1.add_patch(Rectangle(
        (QTPY_XC - 3.6, QTPY_Y1), 7.2, YS[14] - 1.5 - QTPY_Y1,
        fc="#ede9fe", ec="#7c3aed", lw=0.9, ls="--", alpha=0.55, zorder=8
    ))
    ax1.text(QTPY_XC, 28.8, "STEMMA\nQT空間", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#5b21b6", zorder=12)

    # 4) THT / SMD Hybrid Power Protection Zone (c=18..19 & c=23..25, r=8..13)
    # Left block: PTC1 (THT 5.08 / SMD 1206) + C_BULK (THT / SMD 1206)
    ax1.add_patch(Rectangle(
        (XS[18] - 1.1, YS[8] - 1.1), (XS[19] - XS[18]) + 2.2, (YS[13] - YS[8]) + 2.2,
        fc="#fef3c7", ec="#d97706", lw=1.3, alpha=0.88, zorder=9
    ))
    ax1.add_patch(FancyBboxPatch(
        (XS[18] - 0.8, YS[11] - 0.6), 4.1, 6.2,
        boxstyle="round,pad=0,rounding_size=0.7", fc="#f59e0b", ec="#78350f", lw=0.9, zorder=11
    ))
    ax1.text(XS[18] + 1.25, YS[12], "PTC1\n750mA\nTHT/SMD", ha="center", va="center", fontsize=4.5, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(FancyBboxPatch(
        (XS[18] - 0.7, YS[8] - 0.4), 3.9, 4.4,
        boxstyle="round,pad=0,rounding_size=0.7", fc="#0ea5e9", ec="#0c4a6e", lw=0.9, zorder=11
    ))
    ax1.text(XS[18] + 1.25, YS[8] + 1.8, "C_BULK\nTHT/SMD", ha="center", va="center", fontsize=4.4, fontweight="bold", color="white", zorder=12)

    # Right block: TVS (SA6.0A / SMAJ6.0A) + LED1 + R1 (THT / 0603)
    ax1.add_patch(Rectangle(
        (XS[23] - 1.1, YS[8] - 1.1), (XS[25] - XS[23]) + 2.2, (YS[13] - YS[8]) + 2.2,
        fc="#dcfce7", ec="#16a34a", lw=1.3, alpha=0.86, zorder=9
    ))
    ax1.add_patch(Rectangle((XS[23] - 0.85, YS[9] - 0.5), 1.7, 9.6, fc="#334155", ec="#0f172a", lw=0.8, zorder=11))
    ax1.text(XS[23], YS[10] + 1.7, "TVS 6.0A", ha="center", va="center", rotation=90, fontsize=4.8, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Circle((XS[25] - 0.4, YS[12] + 0.5), 1.35, fc="#22c55e", ec="#14532d", lw=0.9, zorder=11))
    ax1.text(XS[25] - 0.4, YS[12] + 0.5, "LED", ha="center", va="center", fontsize=4.4, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Rectangle((XS[25] - 1.1, YS[8] + 0.2), 1.4, 5.4, fc="#fcd34d", ec="#92400e", lw=0.8, zorder=11))
    ax1.text(XS[25] - 0.4, YS[9] + 0.3, "R", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#78350f", zorder=12)
    ax1.text(XS[24], YS[13] + 0.6, "THT/SMD共用", ha="center", va="center", fontsize=4.6, fontweight="bold", color="#166534", zorder=12)

    # r=14 Logic Analyzer callout
    ax1.annotate(
        "r=14 (1×20P): 純 Proto バス取出し\n兼 ロジアナ用プローブピン列",
        xy=(XS[8], YS[14] + 1.0), xytext=(14.0, 46.8),
        fontsize=6.3, fontweight="bold", color="#92400e",
        bbox=dict(boxstyle="round,pad=0.20", fc="#fffbeb", ec="#d97706", lw=0.8, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.1),
        zorder=22
    )

    draw_dim_h(ax1, XS[0] - 1.2, XS[17] + 1.2, 33.4, "左フリー幅 45.7 mm (18列 = 252穴)", color="#0369a1", offset=1.0, fs=7.4)
    draw_dim_v(ax1, 13.0, YS[0] - 1.2, YS[13] + 1.2, "奥行 35.6 mm (14行)", color="#0369a1", offset=1.4, fs=7.3)
    draw_dim_h(ax1, QTPY_X1, 77.0, 6.0, "+2.5", color="#475569", offset=1.2, fs=6.3)
    ax1.text(44.0, -4.6, "▼ 前面 I/O Edge (Y=0) — 右: QT Py USB-C (-1.1mm) / 左: 5.08mm端子台 最大 9 極 ▼",
             ha="center", va="top", fontsize=7.5, fontweight="bold", color="#0369a1")

    ax1.set_title("A. 表面マスター配置 (Top View) — THT/SMD コンパチ電源保護 ＋ 左 252 穴完全開放", fontsize=10.4, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlim(-3.5, 91.5)
    ax1.set_ylim(-7.5, 64.5)
    ax1.set_aspect("equal")
    ax1.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax1.set_xlabel("X [mm]", fontsize=8.5)
    ax1.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL B: BOTTOM ROUTING & NORMALLY-CLOSED CUTTABLE SJ x13 (Top X-Ray)
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    draw_base_v2(ax2, show_smd_wings=False)

    # Left Wing Bottom: Memo & FAB ID (100% untouched)
    ax2.add_patch(Rectangle((3.2, 18.0), 7.6, 26.0, fc="#f8fafc", ec="#64748b", lw=0.8, ls="--", alpha=0.85, zorder=3))
    ax2.text(7.0, 31.0, "裏メモ枠\nPROJ/REV\n(無傷)", ha="center", va="center", fontsize=5.8, color="#475569", fontweight="bold", zorder=4)
    ax2.add_patch(Rectangle((3.2, 11.2), 7.6, 5.6, fc="#f1f5f9", ec="#94a3b8", lw=0.7, ls=":", zorder=3))
    ax2.text(7.0, 14.0, "FAB ID", ha="center", va="center", fontsize=5.5, color="#64748b", fontweight="bold", zorder=4)

    # Right SMD Wing Bottom Highway (8.0 mm wide -> all 12 traces at 0.60mm pitch!)
    ax2.add_patch(Rectangle((77.0, 11.0), 8.0, 36.0, fc="#fef9c3", ec="#ca8a04", lw=1.2, ls="--", alpha=0.70, zorder=3))
    ax2.text(81.0, 45.6, "右SMD裏\n全12本幹線", ha="center", va="center", fontsize=5.2, color="#854d0e", fontweight="bold", zorder=15)

    # Upper Bus Highway (Y=39.4..44.2 mm)
    ax2.add_patch(Rectangle(
        (XS[3] - 1.0, 39.4), (84.7 - (XS[3] - 1.0)), 4.7,
        fc="#fef3c7", ec="#d97706", lw=0.9, ls=":", alpha=0.50, zorder=3
    ))

    # Left 252-hole ZERO-TRACE Zone
    ax2.add_patch(Rectangle(
        (XS[0] - 1.2, YS[0] - 1.2), (XS[17] - XS[0]) + 2.4, (YS[13] - YS[0]) + 2.4,
        fc="#ecfdf5", ec="#10b981", lw=1.6, ls="--", alpha=0.58, zorder=3
    ))
    ax2.text(
        (XS[0] + XS[17]) / 2.0, 18.2,
        "左エリア 18×14 = 252 穴\n"
        "表裏ともに事前配線 0 本！\n\n"
        "・v1 の中央 20 本縦断配線を全廃\n"
        "・高圧絶縁 / 9極端子台 / 自由回路 OK",
        ha="center", va="center", fontsize=7.5, fontweight="bold", color="#065f46",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#10b981", lw=1.1, alpha=0.95),
        zorder=15
    )

    # QT Py Dedicated Interior Box
    ax2.add_patch(Rectangle(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        fc="#eef2ff", ec="#4f46e5", lw=1.3, ls="--", alpha=0.55, zorder=4
    ))

    # All 12 signals -> Right SMD Wing Bottom -> Upper Highway -> r=14
    ordered_nets = ["GND", "SCK", "MI", "MO", "RX", "TX", "SCL", "SDA", "A3", "A2", "A1", "A0"]
    wing_x = {net: 77.6 + i * 0.60 for i, net in enumerate(ordered_nets)}
    highway_y = {net: 39.65 + i * 0.36 for i, net in enumerate(ordered_nets)}

    # Left column (c=18): 5V (NC-SJ -> PTC1 -> VBUS), GND/MO/MI/SCK/RX (NC-SJ -> L1 dashed -> via -> L2 Wing!)
    for r, pname in enumerate(QTPY_LEFT_PINS):
        px, py = XS[QTPY_C_L], YS[r]
        if pname == "3V":
            ax2.text(px + 2.0, py, "3V(独立)", ha="left", va="center", fontsize=5.1, color="#6d28d9", fontweight="bold", zorder=14)
            continue
        sj_x = px + 2.4
        draw_nc_sj(ax2, sj_x, py, col="#fca5a5" if pname == "5V" else "#fcd34d")

        if pname == "5V":
            ax2.plot([px, sj_x - 0.85], [py, py], color="#dc2626", lw=1.4, zorder=10)
            ax2.plot([sj_x + 0.85, XS[19] + 0.2, XS[19] + 0.2, XS[18] + 0.6],
                     [py, py, YS[11], YS[11]], color="#dc2626", lw=1.6, zorder=10)
            ax2.add_patch(FancyBboxPatch(
                (XS[18] - 0.7, YS[11] - 0.5), 3.9, 5.8,
                boxstyle="round,pad=0,rounding_size=0.6", fc="#fef3c7", ec="#dc2626", lw=1.2, ls="--", zorder=12
            ))
            ax2.text(XS[18] + 1.25, YS[12], "PTC1\n(直列)", ha="center", va="center", fontsize=4.8, fontweight="bold", color="#b91c1c", zorder=13)
            ax2.plot([XS[19], XS[19], XS[22]], [YS[13], YS[14], YS[14]], color="#dc2626", lw=1.9, zorder=10)
            continue

        col = NET_COLOR[pname]
        wx, hy, bus_c = wing_x[pname], highway_y[pname], PIN_TO_BUS_COL[pname]
        ax2.plot([px, sj_x - 0.85], [py, py], color=col, lw=0.95, zorder=10)
        y_run = 19.8 if pname == "GND" else (py + 1.27)
        x_step = 63.0 if pname == "GND" else 63.8
        ax2.plot([sj_x + 0.85, x_step, x_step, wx], [py, py, y_run, y_run], color=col, lw=1.0, ls=(0, (3, 1.5)), zorder=10)
        ax2.add_patch(Circle((76.6, y_run), 0.42, fc="#f8fafc", ec=col, lw=0.8, zorder=13))
        ax2.plot([wx, wx, XS[bus_c], XS[bus_c]], [y_run, hy, hy, YS[14]], color=col, lw=0.95, alpha=0.92, zorder=9)

    # Right column (c=24): A0..A3, SDA, SCL, TX (NC-SJ -> L2 direct -> Right SMD Wing!)
    for r, pname in enumerate(QTPY_RIGHT_PINS):
        px, py = XS[QTPY_C_R], YS[r]
        sj_x = px - 2.4
        col = NET_COLOR[pname]
        wx, hy, bus_c = wing_x[pname], highway_y[pname], PIN_TO_BUS_COL[pname]
        draw_nc_sj(ax2, sj_x, py, col="#fcd34d")
        ax2.plot([px, sj_x + 0.85], [py, py], color=col, lw=0.95, zorder=10)

        if r <= 2:
            dodge_x = 67.6 + r * 0.75
            y_esc = 11.55 + (2 - r) * 0.78
            ax2.plot([sj_x - 0.85, dodge_x, dodge_x, wx, wx, XS[bus_c], XS[bus_c]],
                     [py, py, y_esc, y_esc, hy, hy, YS[14]], color=col, lw=0.95, alpha=0.92, zorder=9)
        else:
            y_esc = max(py, 11.15)
            ax2.plot([sj_x - 0.85, 69.6, 69.6, wx, wx, XS[bus_c], XS[bus_c]],
                     [py, py, y_esc, y_esc, hy, hy, YS[14]], color=col, lw=0.95, alpha=0.92, zorder=9)

    # Callouts on Panel B
    ax2.annotate(
        "★ 案 A：大型 Normally-Closed ジャンパ ×13\n"
        "・初期直結 → そのまま即 QT Py キャリア & PCBA 出荷可!\n"
        "・純 Proto 時は手前 14P 取出し口としてもそのまま使える\n"
        "・特定ピン分離はカッター 1 回／再接続はハンダ盛り 1 秒",
        xy=(64.0, 14.5), xytext=(14.5, 29.2),
        fontsize=6.7, fontweight="bold", color="#3730a3",
        bbox=dict(boxstyle="round,pad=0.28", fc="#eef2ff", ec="#4f46e5", lw=1.1, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#4f46e5", lw=1.3, connectionstyle="arc3,rad=0.14"),
        zorder=22
    )

    ax2.annotate(
        "全 12 本 (11信号+GND) 右 SMD 翼裏面 (幅 8mm / 0.60mmピッチ)\n→ 上部 5.6mm 帯 → r=14 へ直結！",
        xy=(80.8, 35.5), xytext=(14.0, 46.8),
        fontsize=6.3, fontweight="bold", color="#854d0e",
        bbox=dict(boxstyle="round,pad=0.20", fc="#fef9c3", ec="#ca8a04", lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#ca8a04", lw=1.2, connectionstyle="arc3,rad=-0.10"),
        zorder=22
    )

    ax2.text(
        44.0, -2.0,
        "実線: 裏面(L2) / 破線+白丸: QT Py直下L1横渡し+ビア / 茶ネック: Normally-Closed SJ (初期直結・カット可)",
        ha="center", va="top", fontsize=6.4, fontweight="bold", color="#334155",
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#cbd5e1", lw=0.7, alpha=0.95),
        zorder=20
    )
    ax2.text(44.0, -5.2, "※表面透過視（左 252 穴＋QT Py 真上 21 穴は完全無配線、左 SMD 翼裏メモ枠＆FAB ID も完全無傷）",
             ha="center", va="top", fontsize=7.0, fontweight="bold", color="#475569")

    ax2.set_title("B. 裏面配線 ＆ Normally-Closed カット可能 SJ ×13 (表面透過視)", fontsize=10.4, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlim(-3.5, 91.5)
    ax2.set_ylim(-7.5, 64.5)
    ax2.set_aspect("equal")
    ax2.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax2.set_xlabel("X [mm]", fontsize=8.5)
    ax2.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL C (Bottom 3 Cards): Dual SKU / THT+SMD Hybrid / NC-SJ Enlarged
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 28)
    ax3.axis("off")

    # Card 1: 1 Gerber -> 2 Products!
    ax3.add_patch(FancyBboxPatch((0.5, 0.8), 34.5, 26.2, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#f0f9ff", ec="#0284c7", lw=1.4))
    ax3.text(2.0, 24.0, "1 枚のガーバーで 2 製品を同時カバー",
             fontsize=9.2, fontweight="bold", color="#0c4a6e", va="center")
    ax3.text(2.0, 12.2,
             "【展開 ①】DIY ベア PCB（ADX Prototype CARD v2）\n"
             "  ・原価数百円：そのまま純ユニバーサル (左 252 穴＋端子台 9 極)\n"
             "  ・手前 14P 穴がそのまま 11 信号取出し口としても機能\n"
             "  ・ソケット＋THT 保護を盛れば配線 0 本で即 QT Py キャリア\n\n"
             "【展開 ②】Crowd Supply 完成品 PCBA（Proto-Carrier）\n"
             "  ・IDC＋3.5mm ソケット＋SMD 保護実装済 (+ショートピン同梱)\n"
             "  ・QT Py を挿すだけで 24V 対応ホスト＋左 252 穴カスタム可!",
             fontsize=7.3, color="#1e293b", va="center", linespacing=1.42)

    # Card 2: THT / SMD Hybrid Footprint Diagram
    ax3.add_patch(FancyBboxPatch((36.5, 0.8), 30.0, 26.2, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#fffbeb", ec="#d97706", lw=1.4))
    ax3.text(51.5, 24.0, "THT / SMD コンパチ電源保護パッド",
             fontsize=9.0, fontweight="bold", color="#92400e", ha="center", va="center")

    # Draw coaxial THT+SMD pad illustration (PTC1 5.08mm / 1206)
    # Two THT holes at X=43.5 & 59.5, Y=16.5; SMD 1206 pads inside at X=47.5..50.5 & 52.5..55.5
    ax3.plot([43.5, 49.0], [16.5, 16.5], color="#d97706", lw=3.0)
    ax3.plot([54.0, 59.5], [16.5, 16.5], color="#d97706", lw=3.0)
    ax3.add_patch(Circle((43.5, 16.5), 1.7, fc="#f59e0b", ec="#78350f", lw=1.0))
    ax3.add_patch(Circle((43.5, 16.5), 0.75, fc="white", ec="none"))
    ax3.add_patch(Circle((59.5, 16.5), 1.7, fc="#f59e0b", ec="#78350f", lw=1.0))
    ax3.add_patch(Circle((59.5, 16.5), 0.75, fc="white", ec="none"))
    ax3.add_patch(Rectangle((47.4, 14.7), 2.8, 3.6, fc="#fbbf24", ec="#92400e", lw=1.0))
    ax3.add_patch(Rectangle((52.8, 14.7), 2.8, 3.6, fc="#fbbf24", ec="#92400e", lw=1.0))
    # Dashed SMD 1206 body
    ax3.add_patch(Rectangle((48.2, 15.2), 6.6, 2.6, fc="none", ec="#dc2626", lw=1.0, ls="--"))
    ax3.text(51.5, 19.6, "SMD 1206 / SMA (工場 PCBA 用)", fontsize=6.6, fontweight="bold", color="#dc2626", ha="center")
    ax3.text(51.5, 12.6, "THT 5.08mm ラジアル / アキシャル (DIY 用)", fontsize=6.6, fontweight="bold", color="#92400e", ha="center")

    ax3.text(38.0, 6.0,
             "• PTC1 ：MF-R075 (THT) ⇔ 1206 750mA (SMD)\n"
             "• D_TVS：SA6.0A (THT)  ⇔ SMAJ6.0A (SMD)\n"
             "• C/LED：電解・3mm LED ⇔ 1206・0603 (SMD)",
             fontsize=7.2, color="#1e293b", va="center", linespacing=1.48, fontweight="bold")

    # Card 3: Normally-Closed SJ Mechanism (Plan A)
    ax3.add_patch(FancyBboxPatch((68.0, 0.8), 31.5, 26.2, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#eef2ff", ec="#4f46e5", lw=1.4))
    ax3.text(83.75, 24.0, "案 A：Normally-Closed SJ 構造（裏面拡大）",
             fontsize=9.0, fontweight="bold", color="#3730a3", ha="center", va="center")

    # Step 1: Default CLOSED
    ax3.text(70.0, 19.2, "① 初期状態（直結 = CLOSED）", fontsize=7.3, fontweight="bold", color="#15803d", va="center")
    ax3.add_patch(Rectangle((70.5, 14.3), 2.4, 3.0, fc="#fcd34d", ec="#78350f", lw=1.0))
    ax3.add_patch(Rectangle((74.3, 14.3), 2.4, 3.0, fc="#fcd34d", ec="#78350f", lw=1.0))
    ax3.plot([72.9, 74.3], [15.8, 15.8], color="#92400e", lw=2.2)
    ax3.text(78.2, 15.8, "0.2mm 細ネックで初期導通\n→ ハンダ盛り 0 回で即動作!", fontsize=6.8, color="#1e293b", va="center", fontweight="bold")

    # Step 2: Cut when needed
    ax3.text(70.0, 10.6, "② 特定ピン分離（カッター切断）", fontsize=7.3, fontweight="bold", color="#dc2626", va="center")
    ax3.add_patch(Rectangle((70.5, 5.7), 2.4, 3.0, fc="#fcd34d", ec="#78350f", lw=1.0))
    ax3.add_patch(Rectangle((74.3, 5.7), 2.4, 3.0, fc="#fcd34d", ec="#78350f", lw=1.0))
    ax3.plot([73.1, 74.1], [6.4, 8.0], color="#dc2626", lw=1.8)
    ax3.plot([73.1, 74.1], [8.0, 6.4], color="#dc2626", lw=1.8)
    ax3.text(78.2, 7.2, "左自作回路を割り込ませたい\nピンだけ 1 回カット（再接続は\nハンダ盛り 1 秒で元通り!）", fontsize=6.6, color="#1e293b", va="center", fontweight="bold")

    out_png = "adx_prototype_v2_qtpy_master.png"
    out_svg = "adx_prototype_v2_qtpy_master.svg"
    fig.savefig(out_png, dpi=200)
    fig.savefig(out_svg)
    plt.close(fig)
    print(f"Saved: {out_png}, {out_svg}")


if __name__ == "__main__":
    build_figure()
