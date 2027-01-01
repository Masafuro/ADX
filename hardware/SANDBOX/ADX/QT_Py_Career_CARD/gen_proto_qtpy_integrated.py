#!/usr/bin/env python3
"""
ADX Prototype CARD [QT Py Ready] — v2 Clean-Split Layout
- Right-front QT Py interior (c=19..23, r=0..6) freed for spacious SJ x13 & horizontal routing
- ALL 12 signals (11 GPIO + GND) routed cleanly through Right SMD Wing Bottom (8.0 mm wide highway)
- Left 18x14 = 252 holes (45.7 x 35.6 mm, up to 9-pole 5.08mm terminal block) are 100% ZERO-TRACE!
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
# 8858 v0.2 & Prototype CARD Master Grid Constants (mm)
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

QTPY_LEFT_PINS = ["5V", "GND", "3V", "MO", "MI", "SCK", "RX"]    # r=0..6 at c=18
QTPY_RIGHT_PINS = ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]   # r=0..6 at c=24

NET_COLOR = {
    "5V": "#dc2626", "GND": "#1f2937", "3V": "#9ca3af",
    "MO": "#2563eb", "MI": "#2563eb", "SCK": "#2563eb", "A3": "#0284c7",
    "SDA": "#059669", "SCL": "#059669",
    "TX": "#7c3aed", "RX": "#7c3aed", "A2": "#9333ea",
    "A0": "#d97706", "A1": "#d97706",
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


def draw_base_board(ax, show_smd_wings=True):
    ax.add_patch(FancyBboxPatch(
        (0, 0), PCB_W, PCB_H,
        boxstyle=f"round,pad=0,rounding_size={CORNER_R}",
        fc="#edf5ef", ec="#166534", lw=1.8, zorder=1
    ))

    for gx0 in (0.0, 85.0):
        ax.add_patch(Rectangle(
            (gx0, 4.0), 3.0, 50.0,
            fc="#fde2e2", ec="#dc2626", lw=0.6, hatch="///", alpha=0.65, zorder=2
        ))

    if show_smd_wings:
        for wx0, lbl in ((3.2, "左SMD翼\n1.27mm\n130P"), (77.2, "右SMD翼\n1.27mm\n130P")):
            ax.add_patch(Rectangle(
                (wx0, 11.2), 7.6, 35.6,
                fc="#fef9c3", ec="#ca8a04", lw=0.8, ls="--", alpha=0.72, zorder=2
            ))
            ax.text(wx0 + 3.8, 29.0, lbl, ha="center", va="center",
                    fontsize=6.0, color="#854d0e", fontweight="bold", zorder=3)

    for hx, hy in M3_HOLES:
        ax.add_patch(Circle((hx, hy), 5.0, fc="#fecaca", ec="#dc2626", lw=0.8, ls="--", alpha=0.6, zorder=3))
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
    ax.text(44.0, 54.0, "20P Right-Angle IDC (C221002)\nADX-BUS v5.0 / 上辺 +3.48mm 張り出し",
            ha="center", va="center", fontsize=7.2, color="white", fontweight="bold", zorder=8)

    for c, (short_lbl, _) in BUS_PINS.items():
        col_txt = "#dc2626" if short_lbl == "5V" else ("#374151" if short_lbl == "G" else "#1e3a8a")
        ax.text(XS[c], 41.6, short_lbl, ha="center", va="center", rotation=90,
                fontsize=6.2, fontweight="bold", color=col_txt, zorder=8)

    # Master Grid Holes (skipping QT Py interior c=19..23, r=0..6 -> 35 holes freed for spacious SJ + routing!)
    for r in ROWS:
        for c in COLS:
            if (19 <= c <= 23) and (0 <= r <= 6):
                continue  # Intentionally open for QT Py SJ & clean horizontal routing!
            x, y = XS[c], YS[r]
            is_io = (r in (0, 1))
            is_bus = (r == 14 and c in BUS_PINS)
            is_qtpy_pin = (c in (QTPY_C_L, QTPY_C_R) and r <= 6)

            if is_bus:
                fc, ec, rad = "#fde68a", "#b45309", 0.78
            elif is_qtpy_pin:
                fc, ec, rad = "#c7d2fe", "#3730a3", 0.85 if is_io else 0.75
            elif is_io:
                fc, ec, rad = "#bae6fd", "#0369a1", 0.92
            else:
                fc, ec, rad = "white", "#64748b", 0.65

            ax.add_patch(Circle((x, y), rad, fc=fc, ec=ec, lw=0.65, zorder=5))
            ax.add_patch(Circle((x, y), rad * 0.45, fc="white", ec="none", zorder=5.2))

    ax.add_patch(Rectangle(
        (XS[3] - 1.25, YS[14] - 1.15), (XS[22] - XS[3]) + 2.5, 2.3,
        fc="none", ec="#b45309", lw=1.0, ls="-", zorder=6
    ))


def build_figure():
    fig = plt.figure(figsize=(19.0, 12.2), dpi=200, facecolor="white")
    gs = GridSpec(2, 2, height_ratios=[1.62, 0.56], hspace=0.25, wspace=0.12,
                  left=0.035, right=0.975, top=0.885, bottom=0.045)

    fig.suptitle(
        "統合版 ADX Prototype CARD [QT Py Ready] — 全 12 本 右 SMD 翼裏面幹線 ＋ 左 252 穴完全無配線レイアウト",
        fontsize=14.3, fontweight="bold", color="#0f172a", y=0.968
    )
    fig.text(
        0.5, 0.935,
        "右手前 QT Py 内側 (35穴) を専用 SJ・配線帯へ解放 → 全 12 信号を右 SMD 翼裏面 (幅 8mm) へ一本化、左 18×14 = 252 穴を 100% クリーン化",
        ha="center", fontsize=9.5, color="#475569"
    )

    # =========================================================================
    # PANEL A: TOP VIEW
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    draw_base_board(ax1, show_smd_wings=True)

    # 1) EXPANDED Left Free Universal Zone (c=0..17, r=0..13) — 18 x 14 = 252 holes!
    ax1.add_patch(Rectangle(
        (XS[0] - 1.2, YS[0] - 1.2), (XS[17] - XS[0]) + 2.4, (YS[13] - YS[0]) + 2.4,
        fc="#38bdf8", ec="#0284c7", lw=1.6, ls="-", alpha=0.14, zorder=4
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 23.0,
        "左側 完全フリー ユニバーサル大草原\n"
        "18 列 × 14 行 = 252 穴 (45.7 × 35.6 mm)\n"
        "※表裏ともに事前配線 0 本！\n"
        "※高圧絶縁・DIP IC・市販 BFF・自由改造 OK",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color="#0c4a6e",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#0284c7", lw=1.1, alpha=0.94),
        zorder=15
    )

    # 2) Front I/O Edge 5.08mm Terminal Block on Left (c=0..17 -> up to 9 poles!)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.2, 0.2), (XS[17] - XS[0]) + 2.4, 8.2,
        fc="#0ea5e9", ec="#0369a1", lw=1.2, ls="--", alpha=0.22, zorder=9
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 10.4,
        "r=0,1 大径 Φ1.25 穴：5.08mm 端子台 最大 9 極 (QT Py 左側だけで 45.7 mm!)",
        ha="center", va="bottom", fontsize=6.7, fontweight="bold", color="#0369a1",
        bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#38bdf8", lw=0.7, alpha=0.93),
        zorder=15
    )

    # 3) QT Py on Right (c=18, 24 / r=0..6)
    ax1.add_patch(FancyBboxPatch(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#312e81", ec="#1e1b4b", lw=1.6, alpha=0.82, zorder=10
    ))
    ax1.add_patch(Rectangle(
        (QTPY_XC - 4.5, -1.08), 9.0, 7.2,
        fc="#e2e8f0", ec="#334155", lw=1.0, zorder=11
    ))
    ax1.text(QTPY_XC, 2.5, "USB-C (-1.1)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#0f172a", zorder=12)

    ax1.add_patch(Rectangle(
        (QTPY_XC - 3.0, QTPY_Y1 - 4.0), 6.0, 4.0,
        fc="#f8fafc", ec="#475569", lw=0.8, zorder=11
    ))
    ax1.text(QTPY_XC, QTPY_Y1 - 2.0, "QT", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#0f172a", zorder=12)
    ax1.add_patch(Rectangle(
        (QTPY_XC - 3.8, QTPY_Y1), 7.6, YS[14] - 1.5 - QTPY_Y1,
        fc="#ede9fe", ec="#7c3aed", lw=0.9, ls="--", alpha=0.55, zorder=8
    ))
    ax1.text(QTPY_XC, 29.0, "STEMMA\nQT空間", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#5b21b6", zorder=12)

    for r in range(7):
        ax1.text(XS[QTPY_C_L] + 1.35, YS[r], QTPY_LEFT_PINS[r], ha="left", va="center",
                 fontsize=5.6, fontweight="bold", color="#fef08a", zorder=13)
        ax1.text(XS[QTPY_C_R] - 1.35, YS[r], QTPY_RIGHT_PINS[r], ha="right", va="center",
                 fontsize=5.6, fontweight="bold", color="#e0e7ff", zorder=13)
    ax1.text(QTPY_XC, 11.2, "QT Py\n(c18/24\nr0..6)", ha="center", va="center",
             fontsize=6.5, fontweight="bold", color="white", zorder=13)

    # 4) Compact THT Protection Zone tucked cleanly ABOVE QT Py (c=18..19 & c=23..25, r=8..13)
    # Left of STEMMA QT (c=18..19, r=8..13): Vertical PTC1 (5.08mm pitch) + C_BULK
    ax1.add_patch(Rectangle(
        (XS[18] - 1.1, YS[8] - 1.1), (XS[19] - XS[18]) + 2.2, (YS[13] - YS[8]) + 2.2,
        fc="#fef3c7", ec="#d97706", lw=1.3, alpha=0.85, zorder=9
    ))
    ax1.add_patch(FancyBboxPatch(
        (XS[18] - 0.9, YS[10] + 0.5), 4.3, 6.2,
        boxstyle="round,pad=0,rounding_size=0.8", fc="#f59e0b", ec="#78350f", lw=0.9, zorder=11
    ))
    ax1.text(XS[18] + 1.25, YS[11] + 1.1, "PTC1\nTHT", ha="center", va="center", fontsize=5.2, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Circle((XS[18] + 1.25, YS[8] + 1.0), 1.65, fc="#0ea5e9", ec="#0c4a6e", lw=0.9, zorder=11))
    ax1.text(XS[18] + 1.25, YS[8] + 1.0, "C", ha="center", va="center", fontsize=5.5, fontweight="bold", color="white", zorder=12)

    # Right of STEMMA QT (c=23..25, r=8..13): Vertical TVS + LED + R
    ax1.add_patch(Rectangle(
        (XS[23] - 1.1, YS[8] - 1.1), (XS[25] - XS[23]) + 2.2, (YS[13] - YS[8]) + 2.2,
        fc="#dcfce7", ec="#16a34a", lw=1.3, alpha=0.82, zorder=9
    ))
    ax1.add_patch(Rectangle((XS[23] - 0.85, YS[9] - 0.4), 1.7, 8.2, fc="#334155", ec="#0f172a", lw=0.8, zorder=11))
    ax1.text(XS[23], YS[10] + 1.2, "TVS", ha="center", va="center", rotation=90, fontsize=5.2, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Circle((XS[25] - 0.5, YS[12]), 1.4, fc="#22c55e", ec="#14532d", lw=0.9, zorder=11))
    ax1.text(XS[25] - 0.5, YS[12], "LED", ha="center", va="center", fontsize=4.6, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Rectangle((XS[25] - 1.2, YS[8] + 0.1), 1.5, 5.2, fc="#fcd34d", ec="#92400e", lw=0.8, zorder=11))
    ax1.text(XS[25] - 0.45, YS[9] + 0.2, "R", ha="center", va="center", fontsize=5.3, fontweight="bold", color="#78350f", zorder=12)
    ax1.text(XS[24], YS[13] + 0.3, "保護/LED", ha="center", va="center", fontsize=5.2, fontweight="bold", color="#166534", zorder=12)

    draw_dim_h(ax1, XS[0] - 1.2, XS[17] + 1.2, 33.4, "左フリー幅 45.7 mm (18列 = 252穴!)", color="#0369a1", offset=1.0, fs=7.5)
    draw_dim_v(ax1, 13.0, YS[0] - 1.2, YS[13] + 1.2, "奥行 35.6 mm (14行)", color="#0369a1", offset=1.5, fs=7.4)
    draw_dim_h(ax1, QTPY_X1, 77.0, 6.0, "+2.5", color="#475569", offset=1.2, fs=6.4)
    ax1.text(44.0, -4.6, "▼ 前面 I/O Edge (Y=0) — 右: QT Py USB-C (-1.1mm) / 左: 5.08mm端子台 最大 9 極 ▼",
             ha="center", va="top", fontsize=7.6, fontweight="bold", color="#0369a1")

    ax1.set_title("A. 表面レイアウト (Top View) — 左 252 穴 (18×14) 完全開放 ＋ 右上に THT 保護集約", fontsize=10.5, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlim(-3.5, 91.5)
    ax1.set_ylim(-7.5, 64.5)
    ax1.set_aspect("equal")
    ax1.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax1.set_xlabel("X [mm]", fontsize=8.5)
    ax1.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL B: BOTTOM ROUTING — ALL 12 SIGNALS IN RIGHT SMD WING HIGHWAY!
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    draw_base_board(ax2, show_smd_wings=False)

    # Left Wing Bottom = Memo Box & FAB ID Zone (100% untouched!)
    ax2.add_patch(Rectangle((3.2, 18.0), 7.6, 26.0, fc="#f8fafc", ec="#64748b", lw=0.8, ls="--", alpha=0.85, zorder=3))
    ax2.text(7.0, 31.0, "裏メモ枠\nPROJ/REV\n(無傷)", ha="center", va="center", fontsize=5.8, color="#475569", fontweight="bold", zorder=4)
    ax2.add_patch(Rectangle((3.2, 11.2), 7.6, 5.6, fc="#f1f5f9", ec="#94a3b8", lw=0.7, ls=":", zorder=3))
    ax2.text(7.0, 14.0, "FAB ID", ha="center", va="center", fontsize=5.5, color="#64748b", fontweight="bold", zorder=4)

    # Right SMD Wing Bottom Highway (X=77.0..85.0, Y=11.0..47.0 — 8.0 mm wide, holds ALL 12 traces at 0.60mm pitch!)
    ax2.add_patch(Rectangle((77.0, 11.0), 8.0, 36.0, fc="#fef9c3", ec="#ca8a04", lw=1.2, ls="--", alpha=0.70, zorder=3))
    ax2.text(81.0, 45.6, "右SMD裏\n全12本幹線", ha="center", va="center", fontsize=5.2, color="#854d0e", fontweight="bold", zorder=15)

    # Upper Bus Highway (Y=39.4..44.2 mm)
    ax2.add_patch(Rectangle(
        (XS[3] - 1.0, 39.4), (84.7 - (XS[3] - 1.0)), 4.7,
        fc="#fef3c7", ec="#d97706", lw=0.9, ls=":", alpha=0.50, zorder=3
    ))

    # Left ZERO-TRACE Clean Zone (c=0..17, r=0..13 = 252 holes!)
    ax2.add_patch(Rectangle(
        (XS[0] - 1.2, YS[0] - 1.2), (XS[17] - XS[0]) + 2.4, (YS[13] - YS[0]) + 2.4,
        fc="#ecfdf5", ec="#10b981", lw=1.6, ls="--", alpha=0.60, zorder=3
    ))
    ax2.text(
        (XS[0] + XS[17]) / 2.0, 18.0,
        "左エリア 18×14 = 252 穴\n"
        "裏面配線 文字通り 0 本！\n\n"
        "・1 本の信号線も左へ侵入しない\n"
        "・高圧絶縁 / 9極端子台も完全安全\n"
        "・QT Py 真上 (c19..23) も無配線!",
        ha="center", va="center", fontsize=7.6, fontweight="bold", color="#065f46",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#10b981", lw=1.1, alpha=0.95),
        zorder=15
    )

    # QT Py Dedicated Interior Zone (c=19..23, r=0..6 — holes removed for spacious SJ x13 & clean routing!)
    ax2.add_patch(Rectangle(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        fc="#eef2ff", ec="#4f46e5", lw=1.3, ls="--", alpha=0.55, zorder=4
    ))

    # QT Py Above Clean Zone (c=20..22, r=7..13)
    ax2.add_patch(Rectangle(
        (XS[20] - 0.9, YS[7] - 0.9), (XS[22] - XS[20]) + 1.8, (YS[13] - YS[7]) + 1.8,
        fc="#ecfdf5", ec="#10b981", lw=0.8, ls=":", alpha=0.45, zorder=3.5
    ))

    # =========================================================================
    # ALL 12 SIGNALS (Left 5 + Right 7) -> Right SMD Wing Bottom (X=77.6..84.2, 0.60mm pitch!) -> Upper Highway -> r=14
    # =========================================================================
    ordered_nets = ["GND", "SCK", "MI", "MO", "RX", "TX", "SCL", "SDA", "A3", "A2", "A1", "A0"]
    wing_x = {net: 77.6 + i * 0.60 for i, net in enumerate(ordered_nets)}   # 77.60 .. 84.20 (fits 77.0..85.0!)
    highway_y = {net: 39.65 + i * 0.36 for i, net in enumerate(ordered_nets)}  # 39.65 .. 43.61 (fits 39.4..44.2!)

    # Left column QT Py pins (c=18): r=0(5V), r=1(GND), r=2(3V-NC), r=3(MO), r=4(MI), r=5(SCK), r=6(RX)
    # Because interior holes c=19..23, r=0..6 are removed, we have HUGE open space for large SJs & straight horizontal runs!
    for r, pname in enumerate(QTPY_LEFT_PINS):
        px, py = XS[QTPY_C_L], YS[r]
        if pname == "3V":
            ax2.text(px + 2.2, py, "3V(NC)", ha="left", va="center", fontsize=5.3, color="#64748b", fontweight="bold", zorder=14)
            continue
        if pname == "5V":
            # 5V -> Large SJ inside QT Py zone -> straight up along c=18.5 to PTC1 (c=18, r=11..13) -> VBUS (r=14, c=19..22)
            sj_x = px + 2.4
            ax2.add_patch(Rectangle((sj_x - 0.85, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
            ax2.add_patch(Rectangle((sj_x + 0.13, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
            ax2.plot([px, sj_x - 0.85], [py, py], color="#dc2626", lw=1.4, zorder=10)
            # Route 5V vertically at X=62.0 (inside open QT Py area, then up c=18/19 gap) to PTC1!
            ax2.plot([sj_x + 0.85, XS[19] + 0.2, XS[19] + 0.2, XS[18] + 0.6],
                     [py, py, YS[10] + 1.0, YS[10] + 1.0], color="#dc2626", lw=1.5, ls="-", zorder=10)
            # PTC1 block at c=18..19, r=11..13
            ax2.add_patch(FancyBboxPatch(
                (XS[18] - 0.7, YS[10] + 0.8), 3.8, 5.8,
                boxstyle="round,pad=0,rounding_size=0.6", fc="#fef3c7", ec="#dc2626", lw=1.2, ls="--", zorder=12
            ))
            ax2.text(XS[18] + 1.2, YS[11] + 1.2, "PTC1\n(開)", ha="center", va="center", fontsize=4.8, fontweight="bold", color="#b91c1c", zorder=13)
            ax2.plot([XS[19], XS[19], XS[22]], [YS[13], YS[14], YS[14]], color="#dc2626", lw=1.9, zorder=10)
            continue

        # Spacious SJ inside QT Py footprint (right beside c=18)
        sj_x = px + 2.4
        col = NET_COLOR[pname]
        ax2.add_patch(Rectangle((sj_x - 0.85, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
        ax2.add_patch(Rectangle((sj_x + 0.13, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
        ax2.plot([px, sj_x - 0.85], [py, py], color=col, lw=0.95, zorder=10)

        # Horizontal sweep across QT Py interior (L1 top / dashed under QT Py -> via at X=76.5 -> L2 Right SMD Wing!)
        wx = wing_x[pname]
        hy = highway_y[pname]
        bus_c = PIN_TO_BUS_COL[pname]
        if pname == "GND":
            # GND at r=1 steps up cleanly inside open QT Py interior to Y=19.2 (above r=6!), then straight to Wing!
            y_run = 19.8
            ax2.plot([sj_x + 0.85, 63.0, 63.0, wx], [py, py, y_run, y_run], color=col, lw=1.1, ls=(0, (3, 1.5)), zorder=10)
            ax2.add_patch(Circle((76.6, y_run), 0.42, fc="#f8fafc", ec=col, lw=0.8, zorder=13))
            ax2.plot([wx, wx, XS[bus_c], XS[bus_c]], [y_run, hy, hy, YS[14]], color=col, lw=1.05, zorder=9)
        else:
            # MO (r=3), MI (r=4), SCK (r=5), RX (r=6): straight across QT Py interior (L1 dashed) -> via -> L2 Right Wing!
            y_run = py + 1.27  # passes cleanly between c=24/25 holes!
            ax2.plot([sj_x + 0.85, 63.8, 63.8, wx], [py, py, y_run, y_run], color=col, lw=0.95, ls=(0, (3, 1.5)), zorder=10)
            ax2.add_patch(Circle((76.6, y_run), 0.42, fc="#f8fafc", ec=col, lw=0.8, zorder=13))
            ax2.plot([wx, wx, XS[bus_c], XS[bus_c]], [y_run, hy, hy, YS[14]], color=col, lw=0.95, alpha=0.92, zorder=9)

    # Right column QT Py pins (c=24): r=0(A0), r=1(A1), r=2(A2), r=3(A3), r=4(SDA), r=5(SCL), r=6(TX)
    for r, pname in enumerate(QTPY_RIGHT_PINS):
        px, py = XS[QTPY_C_R], YS[r]
        sj_x = px - 2.4  # Spacious SJ inside open QT Py interior!
        col = NET_COLOR[pname]
        wx = wing_x[pname]
        hy = highway_y[pname]
        bus_c = PIN_TO_BUS_COL[pname]

        ax2.add_patch(Rectangle((sj_x - 0.85, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
        ax2.add_patch(Rectangle((sj_x + 0.13, py - 0.62), 0.72, 1.24, fc="#f59e0b", ec="#78350f", lw=0.55, zorder=12))
        ax2.plot([px, sj_x + 0.85], [py, py], color=col, lw=0.95, zorder=10)

        # Route out from SJ left pad -> step up inside open QT Py interior (dodging M3 keepout Y<=11.0!) -> L2 straight to Right Wing!
        y_exit = 11.45 + (6 - r) * 1.15 if r <= 2 else py
        if r <= 2:
            # A0, A1, A2: step up cleanly inside open QT Py interior (X=67.2..69.0) -> pass above M3 keepout (Y=11.0) -> Right Wing!
            dodge_x = 67.6 + r * 0.75
            y_esc = 11.55 + (2 - r) * 0.78  # 11.55, 12.33, 13.11 (cleanly above M3 keepout Y=11.0!)
            ax2.plot([sj_x - 0.85, dodge_x, dodge_x, wx, wx, XS[bus_c], XS[bus_c]],
                     [py, py, y_esc, y_esc, hy, hy, YS[14]],
                     color=col, lw=0.95, alpha=0.92, zorder=9)
        else:
            # A3(r=3, Y=10.52), SDA(r=4), SCL(r=5), TX(r=6): go right above Y=11.0 straight to Wing!
            y_esc = max(py, 11.15)
            ax2.plot([sj_x - 0.85, 69.6, 69.6, wx, wx, XS[bus_c], XS[bus_c]],
                     [py, py, y_esc, y_esc, hy, hy, YS[14]],
                     color=col, lw=0.95, alpha=0.92, zorder=9)

    # Callouts on Panel B
    ax2.annotate(
        "QT Py 直下 (35穴抜き) 専用スペース\n"
        "・大型 Normally-Open SJ ×13 (ハンダ盛り超ラク!)\n"
        "・左列 5 本は破線(L1表面)→ビア→右SMD裏へ直行",
        xy=(64.0, 14.5), xytext=(15.5, 29.8),
        fontsize=6.9, fontweight="bold", color="#3730a3",
        bbox=dict(boxstyle="round,pad=0.30", fc="#eef2ff", ec="#4f46e5", lw=1.1, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#4f46e5", lw=1.3, connectionstyle="arc3,rad=0.14"),
        zorder=22
    )

    ax2.annotate(
        "全 12 本 (11信号+GND) を右SMD翼裏面 (幅 8mm / 0.60mmピッチ)\n→ 上部 5.6mm 帯へ一本化！左 252 穴＋QT Py直上は完全無配線",
        xy=(80.8, 35.5), xytext=(13.0, 46.8),
        fontsize=6.3, fontweight="bold", color="#854d0e",
        bbox=dict(boxstyle="round,pad=0.20", fc="#fef9c3", ec="#ca8a04", lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#ca8a04", lw=1.2, connectionstyle="arc3,rad=-0.10"),
        zorder=22
    )

    ax2.text(
        44.0, -2.0,
        "実線: 裏面(L2) / 破線+白丸: QT Py直下の表面(L1)横渡し+ビア / 色: 青SPI・緑I2C・紫UART・橙ADC・黒GND・赤5V",
        ha="center", va="top", fontsize=6.5, fontweight="bold", color="#334155",
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#cbd5e1", lw=0.7, alpha=0.95),
        zorder=20
    )
    ax2.text(44.0, -5.2, "※右手前 (c19..23, r0..6) の 35 穴だけ割り切ることで、左 252 穴 (45.7×35.6 mm) が 100% クリーンに開放！",
             ha="center", va="top", fontsize=7.1, fontweight="bold", color="#475569")

    ax2.set_title("B. 全 12 本 右 SMD 翼裏面ハイウェイ ＆ 大型 Normally-Open SJ (表面透過視)", fontsize=10.5, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlim(-3.5, 91.5)
    ax2.set_ylim(-7.5, 64.5)
    ax2.set_aspect("equal")
    ax2.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax2.set_xlabel("X [mm]", fontsize=8.5)
    ax2.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL C: Summary & Comparison Cards
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 26)
    ax3.axis("off")

    # Box 1
    ax3.add_patch(FancyBboxPatch((0.5, 1.0), 33.5, 23.5, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#f0f9ff", ec="#0284c7", lw=1.4))
    ax3.text(2.0, 21.5, "Mode 1：純 Prototype CARD（QT Py なし）",
             fontsize=9.3, fontweight="bold", color="#0c4a6e", va="center")
    ax3.text(2.0, 11.2,
             "• 左 18×14 = 252 穴 (45.7×35.6 mm) は表裏とも配線ゼロ\n"
             "• 下辺 r=0,1 (Φ1.25 大径) に 5.08mm 端子台 最大 9 極\n"
             "• 左右 1.27mm SMD 翼 (260 パッド) ＋ 裏メモ枠そのまま維持\n"
             "• 右下 SJ ×13 未盛り → QT Py 14 穴も独立穴として利用可\n"
             "• ※犠牲になるのは QT Py 内側 (c19..23, r0..6) の 35 穴のみ",
             fontsize=7.9, color="#1e293b", va="center", linespacing=1.55)

    # Box 2
    ax3.add_patch(FancyBboxPatch((35.5, 1.0), 36.0, 23.5, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#fffbeb", ec="#d97706", lw=1.4))
    ax3.text(37.0, 21.5, "Mode 2：本格 QT Py キャリア（QT Py あり）",
             fontsize=9.3, fontweight="bold", color="#92400e", va="center")
    ax3.text(37.0, 11.2,
             "• 右手前へ 3.5mm ロープロソケット実装 (+ショートピン)\n"
             "• QT Py 真上へ THT 保護 (PTC1 / TVS / C / LED) をコンパクト実装\n"
             "• 35穴抜きの広々エリアに大型 SJ ×13 → ハンダ盛り 30 秒で直結!\n"
             "• 全 12 信号が右 SMD 翼裏面 (幅 8mm / 0.6mm ピッチ) を直上\n"
             "• 左 252 穴 (45.7×35.6mm) に何でも載る 1 枚完結キャリア！",
             fontsize=7.9, color="#1e293b", va="center", linespacing=1.55)

    # Box 3: Right SMD Wing Cross-Section Check
    ax3.add_patch(FancyBboxPatch((73.0, 1.0), 26.5, 23.5, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#fefce8", ec="#ca8a04", lw=1.4))
    ax3.text(86.25, 21.5, "右 SMD 翼裏面ハイウェイ 余裕チェック",
             fontsize=9.0, fontweight="bold", color="#854d0e", ha="center", va="center")
    ax3.text(74.8, 11.2,
             "• 有効帯幅：X = 77.0〜85.0 mm (8.0 mm)\n"
             "• 通過本数：全 12 本 (11信号 + GND)\n"
             "• 配線ピッチ：0.60 mm (線幅 0.20 / 隙間 0.40)\n"
             "• 占有幅：6.6 mm (両端余裕 +0.6/+0.8 mm)\n"
             "• 表面 SMD 翼 (Top-Only) と干渉ゼロ！\n"
             "• 8858 v0.2 下面 SMD Only 規格 100% 適合",
             fontsize=7.8, color="#422006", va="center", linespacing=1.52, fontweight="bold")

    out_png = "adx_proto_qtpy_integrated_layout.png"
    out_svg = "adx_proto_qtpy_integrated_layout.svg"
    fig.savefig(out_png, dpi=200)
    fig.savefig(out_svg)
    plt.close(fig)
    print(f"Saved: {out_png}, {out_svg}")


if __name__ == "__main__":
    build_figure()
