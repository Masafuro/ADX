#!/usr/bin/env python3
"""
ADX Prototype CARD v1 -> QT Py Carrier DIY Build Recipe Diagram
Uses EXISTING unmodified Prototype CARD v1 PCB (390 holes, r=14 & r=5 vertical bus traces).
Only 1 trace cut (c=18 GND between r=14 and r=5) + 12 short wires + THT protection parts!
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
# Prototype CARD v1 Exact Geometry (mm)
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

QTPY_C_L, QTPY_C_R = 18, 24
QTPY_XC = (XS[QTPY_C_L] + XS[QTPY_C_R]) / 2.0  # 65.59
QTPY_X0, QTPY_X1 = QTPY_XC - 8.9, QTPY_XC + 8.9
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


def draw_proto_v1_base(ax, show_smd_wings=True, show_v1_traces=False):
    """Draw the exact existing Prototype CARD v1 PCB."""
    ax.add_patch(FancyBboxPatch(
        (0, 0), PCB_W, PCB_H,
        boxstyle=f"round,pad=0,rounding_size={CORNER_R}",
        fc="#edf5ef", ec="#166534", lw=1.8, zorder=1
    ))

    for gx0 in (0.0, 85.0):
        ax.add_patch(Rectangle(
            (gx0, 4.0), 3.0, 50.0,
            fc="#fde2e2", ec="#dc2626", lw=0.6, hatch="///", alpha=0.60, zorder=2
        ))

    if show_smd_wings:
        for wx0, lbl in ((3.2, "左SMD翼\n1.27mm\n130P"), (77.2, "右SMD翼\n1.27mm\n130P")):
            ax.add_patch(Rectangle(
                (wx0, 11.2), 7.6, 35.6,
                fc="#fef9c3", ec="#ca8a04", lw=0.8, ls="--", alpha=0.65, zorder=2
            ))
            ax.text(wx0 + 3.8, 29.0, lbl, ha="center", va="center",
                    fontsize=5.8, color="#854d0e", fontweight="bold", zorder=3)

    for hx, hy in M3_HOLES:
        ax.add_patch(Circle((hx, hy), 5.0, fc="#fecaca", ec="#dc2626", lw=0.8, ls="--", alpha=0.55, zorder=3))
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
    ax.text(44.0, 54.0, "20P Right-Angle IDC (C221002)\n既存 Prototype CARD v1 無改変ベース",
            ha="center", va="center", fontsize=7.2, color="white", fontweight="bold", zorder=8)

    # Pinout silk above r=14
    for c, (short_lbl, _) in BUS_PINS.items():
        col_txt = "#dc2626" if short_lbl == "5V" else ("#374151" if short_lbl == "G" else "#1e3a8a")
        ax.text(XS[c], 41.6, short_lbl, ha="center", va="center", rotation=90,
                fontsize=6.1, fontweight="bold", color=col_txt, zorder=8)

    # Existing Prototype v1 bottom vertical bus traces (r=14 <-> r=5 along X(c)+1.27)
    if show_v1_traces:
        for c in range(3, 23):
            x_ch = XS[c] + 1.27
            col_tr = "#fca5a5" if c >= 19 else ("#9ca3af" if c in (3, 5, 7, 13, 18) else "#cbd5e1")
            lw_tr = 1.1 if c >= 19 else 0.75
            if c == 18:
                # Show cut trace on c=18!
                ax.plot([XS[c], x_ch, x_ch], [YS[14], YS[14], YS[7] + 0.6], color="#9ca3af", lw=1.0, zorder=4)
                ax.plot([x_ch, x_ch, XS[c]], [YS[6] + 0.2, YS[5], YS[5]], color="#9ca3af", lw=1.0, ls=":", zorder=4)
            else:
                ax.plot([XS[c], x_ch, x_ch, XS[c]], [YS[14], YS[14], YS[5], YS[5]],
                        color=col_tr, lw=lw_tr, alpha=0.85, zorder=4)

    # All 390 holes of existing Prototype CARD v1
    for r in ROWS:
        for c in COLS:
            x, y = XS[c], YS[r]
            is_io = (r in (0, 1))
            is_bus = (r in (5, 14) and c in BUS_PINS)
            is_qtpy = (c in (QTPY_C_L, QTPY_C_R) and r <= 6)

            if is_qtpy:
                fc, ec, rad = "#c7d2fe", "#3730a3", 0.85 if is_io else 0.78
            elif is_bus:
                fc, ec, rad = "#fde68a", "#b45309", 0.76
            elif is_io:
                fc, ec, rad = "#bae6fd", "#0369a1", 0.90
            else:
                fc, ec, rad = "white", "#64748b", 0.62

            ax.add_patch(Circle((x, y), rad, fc=fc, ec=ec, lw=0.6, zorder=5))
            ax.add_patch(Circle((x, y), rad * 0.44, fc="white", ec="none", zorder=5.2))

    # Row frames for r=14 and r=5 breakout rows
    for ry in (YS[14], YS[5]):
        ax.add_patch(Rectangle(
            (XS[3] - 1.2, ry - 1.1), (XS[22] - XS[3]) + 2.4, 2.2,
            fc="none", ec="#d97706", lw=0.9, ls="-", zorder=6
        ))

    # Column & row index markers for easy hand-soldering reference
    for c in range(0, 26, 2):
        ax.text(XS[c], -1.6, str(c), ha="center", va="top", fontsize=5.6, color="#475569", fontweight="bold")
    for r in (0, 5, 7, 10, 14):
        ax.text(10.6, YS[r], f"r{r}", ha="right", va="center", fontsize=5.5, color="#475569", fontweight="bold")


def build_figure():
    fig = plt.figure(figsize=(19.0, 12.2), dpi=200, facecolor="white")
    gs = GridSpec(2, 2, height_ratios=[1.60, 0.58], hspace=0.26, wspace=0.12,
                  left=0.035, right=0.975, top=0.885, bottom=0.045)

    fig.suptitle(
        "既存 ADX Prototype CARD v1 無改変 → QT Py キャリア DIY 配線作例（カット 1 箇所 ＋ 手配線 12 本）",
        fontsize=14.3, fontweight="bold", color="#0f172a", y=0.968
    )
    fig.text(
        0.5, 0.935,
        "新規基板設計ゼロ！完成済み Prototype CARD v1 の r=5 下側取出し列を活用し、カッター 1 箇所＋最短手配線で 24V 対応 QT Py ホスト化",
        ha="center", fontsize=9.5, color="#475569"
    )

    # =========================================================================
    # PANEL A: TOP VIEW — Component Placement on Unmodified Prototype CARD v1
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    draw_proto_v1_base(ax1, show_smd_wings=True, show_v1_traces=False)

    # Left free areas (Upper r=6..13 + Front r=0..4)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.1, YS[8] - 1.0), (XS[17] - XS[0]) + 2.2, (YS[13] - YS[8]) + 2.0,
        fc="#38bdf8", ec="#0284c7", lw=1.2, ls="--", alpha=0.14, zorder=4
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 29.8,
        "左上フリーエリア (c0..17, r8..13 = 108 穴)\n自作センサー回路・DIP IC・ドライバ等",
        ha="center", va="center", fontsize=7.2, fontweight="bold", color="#0c4a6e",
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#0284c7", lw=0.9, alpha=0.92),
        zorder=15
    )

    ax1.add_patch(Rectangle(
        (XS[0] - 1.1, 0.3), (XS[17] - XS[0]) + 2.2, 12.2,
        fc="#0ea5e9", ec="#0369a1", lw=1.2, ls="--", alpha=0.14, zorder=4
    ))
    ax1.text(
        (XS[0] + XS[17]) / 2.0, 7.2,
        "左前 I/O エリア (c0..17, r0..4)\n5.08mm 端子台 最大 9 極 (裏面配線ゼロ!)",
        ha="center", va="center", fontsize=7.0, fontweight="bold", color="#0369a1",
        bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="#38bdf8", lw=0.8, alpha=0.92),
        zorder=15
    )

    # QT Py on c=18 & c=24, r=0..6
    ax1.add_patch(FancyBboxPatch(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#312e81", ec="#1e1b4b", lw=1.6, alpha=0.82, zorder=10
    ))
    ax1.add_patch(Rectangle((QTPY_XC - 4.5, -1.08), 9.0, 7.2, fc="#e2e8f0", ec="#334155", lw=1.0, zorder=11))
    ax1.text(QTPY_XC, 2.5, "USB-C (-1.1)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#0f172a", zorder=12)
    ax1.add_patch(Rectangle((QTPY_XC - 3.0, QTPY_Y1 - 4.0), 6.0, 4.0, fc="#f8fafc", ec="#475569", lw=0.8, zorder=11))
    ax1.text(QTPY_XC, QTPY_Y1 - 2.0, "QT", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#0f172a", zorder=12)

    # Kapton insulation strip note over c=19..22, r=5 (VBUS pads underneath QT Py)
    ax1.add_patch(Rectangle(
        (XS[19] - 1.0, YS[5] - 1.1), (XS[22] - XS[19]) + 2.0, 2.2,
        fc="#f59e0b", ec="#fef08a", lw=0.9, ls=":", alpha=0.65, zorder=11
    ))
    ax1.text(QTPY_XC, 10.6, "QT Py\n3.5mm+短ピン\n(c18/24)",
             ha="center", va="center", fontsize=5.6, fontweight="bold", color="white", zorder=13)
    for r in range(7):
        ax1.text(XS[QTPY_C_L] + 1.1, YS[r], QTPY_LEFT_PINS[r], ha="left", va="center",
                 fontsize=5.2, fontweight="bold", color="#fef08a", zorder=13)
        ax1.text(XS[QTPY_C_R] - 1.1, YS[r], QTPY_RIGHT_PINS[r], ha="right", va="center",
                 fontsize=5.2, fontweight="bold", color="#e0e7ff", zorder=13)

    # STEMMA QT clearance
    ax1.add_patch(Rectangle(
        (QTPY_XC - 3.6, QTPY_Y1), 7.2, YS[14] - 1.4 - QTPY_Y1,
        fc="#ede9fe", ec="#7c3aed", lw=0.9, ls="--", alpha=0.50, zorder=8
    ))
    ax1.text(QTPY_XC, 27.2, "STEMMA\nQT空間", ha="center", va="center", fontsize=5.7, fontweight="bold", color="#5b21b6", zorder=12)

    # THT Protection parts cleanly aligned to r=13 (VBUS rail) & r=9 (GND rail)!
    # 1) PTC1 (5.08mm radial): (c=19, r=12) <-> (c=19, r=14 VBUS direct!)
    ax1.add_patch(FancyBboxPatch(
        (XS[19] - 1.4, YS[12] - 0.8), 2.8, 6.7,
        boxstyle="round,pad=0,rounding_size=0.8", fc="#f59e0b", ec="#78350f", lw=1.1, zorder=12
    ))
    ax1.text(XS[19], YS[13], "PTC1", ha="center", va="center", rotation=90, fontsize=5.6, fontweight="bold", color="white", zorder=13)

    # 2) D_TVS (axial SA6.0A, 4-grid): (c=23, r=13 VBUS) <-> (c=23, r=9 GND)
    ax1.add_patch(Rectangle((XS[23] - 0.85, YS[9] - 0.4), 1.7, 10.6, fc="#334155", ec="#0f172a", lw=0.9, zorder=12))
    ax1.add_patch(Rectangle((XS[23] - 0.85, YS[12] + 0.6), 1.7, 1.0, fc="#e2e8f0", ec="none", zorder=12.5))
    ax1.text(XS[23], YS[10] + 1.1, "SA6.0A", ha="center", va="center", rotation=90, fontsize=4.9, fontweight="bold", color="white", zorder=13)

    # 3) C_BULK (47-100uF/16V, laid flat): (c=24, r=13 VBUS) <-> (c=24, r=12 -> r=9 GND)
    ax1.add_patch(FancyBboxPatch(
        (XS[24] - 1.15, YS[10] - 0.2), 2.3, 6.8,
        boxstyle="round,pad=0,rounding_size=0.7", fc="#0ea5e9", ec="#0c4a6e", lw=0.9, zorder=12
    ))
    ax1.text(XS[24], YS[11] + 0.6, "100uF", ha="center", va="center", rotation=90, fontsize=4.8, fontweight="bold", color="white", zorder=13)

    # 4) VBUS LED + R (c=25, r=9..13)
    ax1.add_patch(Circle((XS[25], YS[13]), 1.25, fc="#22c55e", ec="#14532d", lw=0.9, zorder=12))
    ax1.text(XS[25], YS[13], "LED", ha="center", va="center", fontsize=4.2, fontweight="bold", color="white", zorder=13)
    ax1.add_patch(Rectangle((XS[25] - 0.7, YS[9] - 0.2), 1.4, 5.8, fc="#fcd34d", ec="#92400e", lw=0.8, zorder=12))
    ax1.text(XS[25], YS[10] + 0.1, "2.2k", ha="center", va="center", rotation=90, fontsize=4.7, fontweight="bold", color="#78350f", zorder=13)

    # Annotation for PTC1 direct into VBUS
    ax1.annotate(
        "PTC1 (MF-R075/R050)\n片足を r14/c19 (VBUS) 直刺し!\nTVS・C・LED は c23..25 (r9~13) へ整列",
        xy=(XS[19], YS[13] + 1.0), xytext=(33.0, 20.8),
        fontsize=6.4, fontweight="bold", color="#92400e",
        bbox=dict(boxstyle="round,pad=0.25", fc="#fffbeb", ec="#d97706", lw=0.9, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.2, connectionstyle="arc3,rad=-0.15"),
        zorder=22
    )

    ax1.text(44.0, -5.2, "※横軸数字は列番号 c=0..25 / r=5 の黄枠が既存下側取出し列 (c=19..22 の VBUS 上はカプトンテープ推奨)",
             ha="center", va="top", fontsize=7.0, fontweight="bold", color="#475569")
    ax1.set_title("A. 表面実装レイアウト（既存 Prototype CARD v1 そのまま使用）", fontsize=10.6, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlim(-3.5, 91.5)
    ax1.set_ylim(-8.0, 64.5)
    ax1.set_aspect("equal")
    ax1.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax1.set_xlabel("X [mm]", fontsize=8.5)
    ax1.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL B: BOTTOM WIRING & SINGLE TRACE CUT (Top X-Ray View)
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    draw_proto_v1_base(ax2, show_smd_wings=False, show_v1_traces=True)

    # Left wing bottom memo & FAB ID
    ax2.add_patch(Rectangle((3.2, 18.0), 7.6, 26.0, fc="#f8fafc", ec="#64748b", lw=0.8, ls="--", alpha=0.85, zorder=3))
    ax2.text(7.0, 31.0, "裏メモ枠\nPROJ/REV", ha="center", va="center", fontsize=5.8, color="#475569", fontweight="bold", zorder=4)
    ax2.add_patch(Rectangle((3.2, 11.2), 7.6, 5.6, fc="#f1f5f9", ec="#94a3b8", lw=0.7, ls=":", zorder=3))
    ax2.text(7.0, 14.0, "FAB ID", ha="center", va="center", fontsize=5.5, color="#64748b", fontweight="bold", zorder=4)

    # QT Py ghost outline
    ax2.add_patch(Rectangle(
        (QTPY_X0, QTPY_Y0), QTPY_X1 - QTPY_X0, QTPY_Y1 - QTPY_Y0,
        fc="#eef2ff", ec="#6366f1", lw=1.1, ls="--", alpha=0.40, zorder=3.5
    ))

    # --- 0) ONLY ONE TRACE CUT: c=18 (Pin 16 GND) at r=9 (super easy to reach, clear of wires!) ---
    cut_x, cut_y = XS[18] + 1.27, YS[9] + 1.2
    ax2.plot([cut_x - 1.1, cut_x + 1.1], [cut_y - 1.1, cut_y + 1.1], color="#dc2626", lw=2.5, zorder=20)
    ax2.plot([cut_x - 1.1, cut_x + 1.1], [cut_y + 1.1, cut_y - 1.1], color="#dc2626", lw=2.5, zorder=20)
    ax2.annotate(
        "★ 唯一のカット箇所 (1本だけ!)\nc=18 (Pin16 GND) の裏トレースを\nr=5〜r=14 間でカッター切断",
        xy=(cut_x, cut_y), xytext=(28.0, 30.8),
        fontsize=7.2, fontweight="bold", color="#b91c1c",
        bbox=dict(boxstyle="round,pad=0.28", fc="#fef2f2", ec="#dc2626", lw=1.2, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.5, connectionstyle="arc3,rad=-0.10"),
        zorder=23
    )

    # --- 1) Power Wires (AWG22-24 Thick Red/Black) ---
    # 5V: QT Py (c=18, r=0) -> PTC1 bottom (c=19, r=12)
    ax2.plot([XS[18], XS[19] + 0.4, XS[19] + 0.4, XS[19]], [YS[0], YS[0], YS[12], YS[12]],
             color="#dc2626", lw=2.2, zorder=12)
    ax2.add_patch(Circle((XS[19], YS[14]), 1.1, fc="#dc2626", ec="white", lw=0.7, zorder=14))

    # GND: QT Py (c=18, r=1) -> Pin 11 GND (c=13, r=5)
    ax2.plot([XS[18], XS[13], XS[13]], [YS[1], YS[1], YS[5]], color="#111827", lw=2.1, zorder=12)
    # Protection rail GND (r=14, c=18 -> r=9, c=23..25) & VBUS (r=14, c=22 -> r=13, c=23..25)
    ax2.plot([XS[18], XS[18], XS[25]], [YS[14], YS[9], YS[9]], color="#374151", lw=1.2, ls="--", zorder=10)
    ax2.plot([XS[22], XS[22], XS[25]], [YS[14], YS[13], YS[13]], color="#ef4444", lw=1.3, ls="--", zorder=10)

    # --- 2) Left Column Ultra-Short Signal Wires (c=18 -> r=5!) ---
    # SCK: (c=18, r=5) -> (c=17, r=5) — ONLY 2.54 mm!
    ax2.plot([XS[18], XS[17]], [YS[5], YS[5]], color=NET_COLOR["SCK"], lw=2.0, zorder=13)
    # MI: (c=18, r=4) -> (c=16, r=5) — ~5.7 mm!
    ax2.plot([XS[18], XS[16], XS[16]], [YS[4], YS[4], YS[5]], color=NET_COLOR["MI"], lw=1.5, zorder=13)
    # MO: (c=18, r=3) -> (c=15, r=5) — ~9.1 mm!
    ax2.plot([XS[18], XS[15], XS[15]], [YS[3], YS[3], YS[5]], color=NET_COLOR["MO"], lw=1.5, zorder=13)
    # RX: (c=18, r=6) -> (c=10, r=5) — along r=6!
    ax2.plot([XS[18], XS[10], XS[10]], [YS[6], YS[6], YS[5]], color=NET_COLOR["RX"], lw=1.4, zorder=13)

    # --- 3) Right Column Clean Harness Bundle along r=7 (Y=20.68..22.8 mm) -> drop 2 grids into r=5! ---
    # Leaves front-left r=0..4 (c=0..17) 100% WIRE-FREE for 5.08mm terminal blocks!
    right_routes = [
        # (qtpy_r, name, target_c, y_harness)
        (6, "TX",  9,  YS[7] - 0.6),
        (5, "SCL", 11, YS[7] - 0.2),
        (4, "SDA", 12, YS[7] + 0.2),
        (3, "A3",  14, YS[7] + 0.6),
        (2, "A2",  8,  YS[7] + 1.0),
        (1, "A1",  6,  YS[7] + 1.4),
        (0, "A0",  4,  YS[7] + 1.8),
    ]
    for idx, (qr, pname, tc, yh) in enumerate(right_routes):
        col = NET_COLOR[pname]
        # Step slightly right beside c=24 (X=74.0..76.2), up to harness Y, left to target_c, drop to r=5!
        x_up = XS[24] + 0.8 + idx * 0.38
        ax2.plot([XS[24], x_up, x_up, XS[tc], XS[tc]],
                 [YS[qr], YS[qr], yh, yh, YS[5]],
                 color=col, lw=1.25, alpha=0.92, zorder=12)

    # Label the clean harness & wire-free front-left zone
    ax2.annotate(
        "右列 7 本 (A0~A3, SDA, SCL, TX)\nAWG28~30 被覆線を r=7 沿いに 1 本に束ねて\nr=5 取出し列へ 2 マス降ろすだけ!",
        xy=(44.0, YS[7] + 1.2), xytext=(15.5, 24.5),
        fontsize=6.6, fontweight="bold", color="#1e3a8a",
        bbox=dict(boxstyle="round,pad=0.22", fc="#eff6ff", ec="#3b82f6", lw=0.9, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#3b82f6", lw=1.2),
        zorder=22
    )

    ax2.annotate(
        "SPI 3本 (MO/MI/SCK)\n2.5〜9mm の超短距離!",
        xy=(XS[16], YS[4] + 0.5), xytext=(22.0, 7.0),
        fontsize=6.6, fontweight="bold", color="#0369a1",
        bbox=dict(boxstyle="round,pad=0.22", fc="#f0f9ff", ec="#0284c7", lw=0.9, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#0284c7", lw=1.2, connectionstyle="arc3,rad=0.12"),
        zorder=22
    )

    ax2.text(
        28.0, 2.2,
        "左前 r=0..4 は手配線ゼロ (端子台OK!)",
        ha="center", va="center", fontsize=6.4, fontweight="bold", color="#065f46",
        bbox=dict(boxstyle="round,pad=0.18", fc="#ecfdf5", ec="#10b981", lw=0.8, alpha=0.94),
        zorder=20
    )

    ax2.text(44.0, -5.2, "※表面透過視（薄灰縦線＝既存 v1 裏面直結トレース / カラー線＝手配線 AWG28〜30・赤黒 AWG22〜24）",
             ha="center", va="top", fontsize=7.0, fontweight="bold", color="#475569")
    ax2.set_title("B. 裏面カット (1箇所) ＆ 最短手配線ルート図 (表面透過視)", fontsize=10.6, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlim(-3.5, 91.5)
    ax2.set_ylim(-8.0, 64.5)
    ax2.set_aspect("equal")
    ax2.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax2.set_xlabel("X [mm]", fontsize=8.5)
    ax2.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL C: 5-Step Build Guide & Quick BOM
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 26)
    ax3.axis("off")

    # Box 1: Build Steps
    ax3.add_patch(FancyBboxPatch((0.5, 0.8), 53.0, 24.0, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#f8fafc", ec="#334155", lw=1.3))
    ax3.text(2.0, 22.0, "製作手順（所要 20〜30 分 / 既存 Prototype CARD v1 無改変）",
             fontsize=9.2, fontweight="bold", color="#0f172a", va="center")
    ax3.text(2.0, 11.2,
             "1. 【事前カット】裏面 c=18 (Pin 16 GND) の r=5 直上をカッターで 1 本切断 → テスターで非導通を確認\n"
             "2. 【絶縁＆ソケット】表面 c=19..22, r=5 (VBUS) 上へカプトンテープ → c=18/24 (r=0..6) へ 3.5mm ロープロソケット実装\n"
             "3. 【保護部品実装】PTC1 (c19, r12..14)・C_BULK (横倒し)・SA6.0A・LED+R を r=9..14 の空き穴へ実装\n"
             "4. 【配線 12 本】電源 2 本 (AWG22-24 赤黒) → 左列 SPI/RX 4 本 (超短距離) → 右列 7 本を r=7 束線で r=5 へ接続\n"
             "5. 【通電検査】QT Py 未装着で 5V-GND 短絡確認 → ショートピン付き QT Py を挿し、PC USB / 24V 同時動作をテスト",
             fontsize=7.6, color="#1e293b", va="center", linespacing=1.55)

    # Box 2: Parts Checklist
    ax3.add_patch(FancyBboxPatch((55.0, 0.8), 44.5, 24.0, boxstyle="round,pad=0.4,rounding_size=1.2",
                                 fc="#fffbeb", ec="#d97706", lw=1.3))
    ax3.text(56.5, 22.0, "必要部品リスト（すべて秋月 / Mouser / DigiKey で入手可能）",
             fontsize=9.2, fontweight="bold", color="#92400e", va="center")
    ax3.text(56.5, 11.2,
             "• 基板＋バス：ADX Prototype CARD v1 ×1 / 20P Eject Header (C221002) ×1\n"
             "• ソケット系：1×7P ロープロソケット (H=3.5mm) ×2 / ショートピンヘッダ ×2\n"
             "• 保護 THT ：ラジアル PTC (MF-R075 推奨 / MF-R050) ×1 / TVS (SA6.0A) ×1\n"
             "• 補助 THT ：電解コン 47〜100µF 16V (横倒し) ×1 / 3mm LED + 2.2kΩ (任意)\n"
             "• マイコン  ：Adafruit QT Py (RP2040 / ESP32-S3 等 ※XIAO は 24V 併用不可)",
             fontsize=7.6, color="#1e293b", va="center", linespacing=1.55)

    out_png = "proto_v1_qtpy_recipe.png"
    out_svg = "proto_v1_qtpy_recipe.svg"
    fig.savefig(out_png, dpi=200)
    fig.savefig(out_svg)
    plt.close(fig)
    print(f"Saved: {out_png}, {out_svg}")


if __name__ == "__main__":
    build_figure()
