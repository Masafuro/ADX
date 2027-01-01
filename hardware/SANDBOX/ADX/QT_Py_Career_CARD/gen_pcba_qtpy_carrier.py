#!/usr/bin/env python3
"""
ADX Carrier for QT Py (PCBA Edition v2) — Refined Master Diagram
Key refinements:
1. Reorganized breakout header directly above Left Proto Zone: 1x16P (c=0..15: G, P1..P11, G, 3V, 5V, G)
   -> 100% aligned with Left Proto, includes local 3.3V, frees upper-right area!
2. Two-story (Z-separated) Right-Upper Layout:
   - Y=20.8..28.5 mm: Finger/cable clearance right behind QT Py's STEMMA QT (no parts)
   - Y=29.0..43.0 mm: Single-side SMT Protection (max H=2.2mm) cleanly below 2nd-floor QT Py (Z=6.6..9.6mm)
3. Expanded Left Proto Zone: 17 cols x 11 rows + 14 cols x 3 rows = 229 holes (43.2 x 35.6 mm) + up to 7-pole 5.08mm terminal block!
4. Includes BOTH Front Elevation (X-Z) and Right Side Elevation (Y-Z) to prove 2-story clearance!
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
# 8858 v0.2 SSOT Constants (mm)
# =============================================================================
PCB_W, PCB_H, CORNER_R = 88.0, 58.0, 4.0
M3_HOLES = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
MARKERS = [("M1", 6.0, 44.0), ("M2", 82.0, 44.0), ("M3", 6.0, 14.0), ("M4", 82.0, 14.0)]

# 20P Right-Angle Shrouded Box Header (C9144 BOOMELE 2.54-2*10P, rot=180 deg)
# Real measured geometry: W=33.28mm (X=27.36..60.64), Y=45.35..59.46 (+1.46mm rear duct overhang), H=8.9mm
IDC_X0, IDC_X1, IDC_Y0, IDC_Y1 = 27.36, 60.64, 45.35, 59.46
IDC_PIN_XS = [32.57 + i * 2.54 for i in range(10)]
IDC_PIN_YS = [45.73, 48.27]

XS = [12.25 + c * 2.54 for c in range(26)]
YS = [2.90 + r * 2.54 for r in range(15)]

# Reorganized 1x16P Breakout Header directly above Left Proto Zone (c=0..15, r=14, Y=38.46)
BREAKOUT_16P = [
    ("G",  "#374151"), ("P1", "#1e3a8a"), ("P2", "#1e3a8a"), ("P3", "#1e3a8a"),
    ("P4", "#1e3a8a"), ("P5", "#1e3a8a"), ("P6", "#1e3a8a"), ("P7", "#1e3a8a"),
    ("G",  "#374151"), ("P8", "#1e3a8a"), ("P9", "#1e3a8a"), ("P10","#1e3a8a"),
    ("P11","#1e3a8a"), ("3V", "#7c3aed"), ("5V", "#dc2626"), ("G",  "#374151"),
]

# QT Py Right Slot (Xc = 66.0 mm)
QTPY_XC = 66.0
QTPY_W, QTPY_H = 17.8, 20.8
QTPY_X0, QTPY_X1 = QTPY_XC - QTPY_W / 2.0, QTPY_XC + QTPY_W / 2.0  # 57.1 .. 74.9
QTPY_Y0, QTPY_Y1 = 0.0, 20.8
QTPY_PIN_XL, QTPY_PIN_XR = QTPY_XC - 7.62, QTPY_XC + 7.62
QTPY_PIN_YS = [2.78 + i * 2.54 for i in range(7)]
QTPY_LEFT_PINS = ["5V", "GND", "3V", "MO", "MI", "SCK", "RX"]
QTPY_RIGHT_PINS = ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]

# Front STEMMA QT / Qwiic (C160404 JST SM04B-SRSS-TB, W=6.80mm w/ tabs)
# Centered at Xc=50.60mm -> +0.95mm left clearance to Proto c=13, +1.38mm right clearance to C42379199 SMD pad!
QT_PORT_XC = 50.60


def draw_dim_h(ax, x0, x1, y, text, color="#0f172a", offset=1.1, fs=7.0, va="bottom"):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.05, shrinkA=0, shrinkB=0), zorder=25)
    ax.plot([x0, x0], [y - 0.7, y + 0.7], color=color, lw=0.8, zorder=25)
    ax.plot([x1, x1], [y - 0.7, y + 0.7], color=color, lw=0.8, zorder=25)
    ax.text((x0 + x1) / 2.0, y + offset, text, ha="center", va=va,
            fontsize=fs, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92), zorder=26)


def draw_dim_v(ax, x, y0, y1, text, color="#0f172a", offset=1.2, fs=6.8, ha="left"):
    ax.annotate("", xy=(x, y1), xytext=(x, y0),
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.05, shrinkA=0, shrinkB=0), zorder=25)
    ax.plot([x - 0.7, x + 0.7], [y0, y0], color=color, lw=0.8, zorder=25)
    ax.plot([x - 0.7, x + 0.7], [y1, y1], color=color, lw=0.8, zorder=25)
    ax.text(x + offset, (y0 + y1) / 2.0, text, ha=ha, va="center", rotation=90,
            fontsize=fs, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92), zorder=26)


def draw_nc_sj(ax, cx, cy, col="#fcd34d"):
    ax.add_patch(Rectangle((cx - 0.75, cy - 0.52), 0.62, 1.04, fc=col, ec="#78350f", lw=0.45, zorder=12))
    ax.add_patch(Rectangle((cx + 0.13, cy - 0.52), 0.62, 1.04, fc=col, ec="#78350f", lw=0.45, zorder=12))
    ax.plot([cx - 0.16, cx + 0.16], [cy, cy], color="#92400e", lw=1.5, zorder=13)


def draw_8858_pcba_base(ax):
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

    for name, mx, my in MARKERS:
        ax.add_patch(Rectangle(
            (mx - 3.0, my - 3.0), 6.0, 6.0,
            fc="#fffbeb", ec="#d97706", lw=0.8, ls="--", alpha=0.90, zorder=3
        ))
        if name != "M4":
            ax.add_patch(Circle((mx, my), 1.8, fc="none", ec="#b45309", lw=0.8, zorder=4))
            ax.add_patch(Circle((mx, my), 0.55, fc="#b45309", ec="none", zorder=4))
        else:
            ax.add_patch(Rectangle((mx - 1.7, my - 1.7), 3.4, 3.4, fc="#b45309", ec="none", alpha=0.75, zorder=4))
        ax.text(mx, my - 4.1, name, ha="center", va="top", fontsize=5.8, color="#92400e", fontweight="bold", zorder=5)

    for hx, hy in M3_HOLES:
        ax.add_patch(Circle((hx, hy), 5.0, fc="#fecaca", ec="#dc2626", lw=0.8, ls="--", alpha=0.58, zorder=3))
        ax.add_patch(Circle((hx, hy), 3.5, fc="none", ec="#991b1b", lw=0.6, ls=":", zorder=4))
        ax.add_patch(Circle((hx, hy), 1.65, fc="white", ec="#374151", lw=1.0, zorder=5))

    # 20P Right-Angle Shrouded Box Header (DC3-20P Right-Angle: 33.0 x 13.3 x H8.9 mm, flush inside Y=58!)
    ax.add_patch(Rectangle(
        (IDC_X0, IDC_Y0), IDC_X1 - IDC_X0, IDC_Y1 - IDC_Y0,
        fc="#334155", ec="#0f172a", lw=1.2, alpha=0.92, zorder=6
    ))
    # Central polarization keyway notch on rear opening edge (W=4.5 mm)
    ax.add_patch(Rectangle(
        (44.0 - 2.25, IDC_Y1 - 2.2), 4.5, 2.2,
        fc="#94a3b8", ec="#0f172a", lw=0.7, zorder=7
    ))
    for px in IDC_PIN_XS:
        for py in IDC_PIN_YS:
            ax.add_patch(Circle((px, py), 0.55, fc="#f59e0b", ec="#0f172a", lw=0.4, zorder=7))
    ax.text(44.0, 53.5, "20P Right-Angle ボックスヘッダ\n(C9144 / W33.3 / 背面 +1.46mm)",
            ha="center", va="center", fontsize=6.5, color="white", fontweight="bold", zorder=8)

    # Reorganized 1x16P Breakout Header directly above Left Proto (c=0..15, r=14)
    for c, (lbl, col_txt) in enumerate(BREAKOUT_16P):
        ax.text(XS[c], 41.6, lbl, ha="center", va="center", rotation=90,
                fontsize=6.1, fontweight="bold", color=col_txt, zorder=8)
        fc_p = "#f3e8ff" if lbl == "3V" else ("#fee2e2" if lbl == "5V" else "#fde68a")
        ec_p = "#7c3aed" if lbl == "3V" else ("#dc2626" if lbl == "5V" else "#b45309")
        ax.add_patch(Circle((XS[c], YS[14]), 0.78, fc=fc_p, ec=ec_p, lw=0.7, zorder=6))
        ax.add_patch(Circle((XS[c], YS[14]), 0.36, fc="white", ec="none", zorder=6.2))
    ax.add_patch(Rectangle(
        (XS[0] - 1.2, YS[14] - 1.1), (XS[15] - XS[0]) + 2.4, 2.2,
        fc="none", ec="#b45309", lw=1.0, zorder=6
    ))

    # Expanded Left Proto Grid:
    # - r=0,1,2: c=0..13 (14 cols -> up to 7-pole 5.08mm terminal block at r=0,1!)
    # - r=3..13: c=0..16 (17 cols x 11 rows = 187 holes!) -> Total 229 holes!
    for r in range(0, 14):
        max_c = 14 if r <= 2 else 17
        for c in range(0, max_c):
            x, y = XS[c], YS[r]
            is_io = (r in (0, 1))
            rad = 0.90 if is_io else 0.63
            fc = "#bae6fd" if is_io else "white"
            ec = "#0369a1" if is_io else "#64748b"
            ax.add_patch(Circle((x, y), rad, fc=fc, ec=ec, lw=0.6, zorder=5))
            ax.add_patch(Circle((x, y), rad * 0.44, fc="white", ec="none", zorder=5.2))


def build_figure():
    fig = plt.figure(figsize=(19.2, 12.8), dpi=200, facecolor="white")
    gs = GridSpec(2, 2, height_ratios=[1.54, 0.72], hspace=0.27, wspace=0.12,
                  left=0.035, right=0.975, top=0.885, bottom=0.045)

    fig.suptitle(
        "ADX Carrier for QT Py（G0 部品棚同期版 v2.3）— THT 1点＋片面 SMT 14点・C42379199 (H=5.0mm SMD) ＆ 完全直結ベタ GND",
        fontsize=13.4, fontweight="bold", color="#0f172a", y=0.970
    )
    fig.text(
        0.5, 0.938,
        "全 12 品番 JLCPCB 在庫 ≥ 8,361 個確定 ｜ C9144 (20P RA) ＋ C42379199 (SMD 5.0mm) ＋ C160404 (JST Qwiic Xc=50.6) ＋ C208467 (750mA) ＋ C2980406 (SMF6.0A)",
        ha="center", fontsize=9.1, color="#475569"
    )

    # =========================================================================
    # PANEL A: TOP VIEW — Refined PCBA Component Layout
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    draw_8858_pcba_base(ax1)

    # 1) QT Py Right Slot (Xc=66.0)
    ax1.add_patch(FancyBboxPatch(
        (QTPY_X0, QTPY_Y0), QTPY_W, QTPY_H,
        boxstyle="round,pad=0,rounding_size=1.2",
        fc="#312e81", ec="#1e1b4b", lw=1.6, alpha=0.86, zorder=10
    ))
    for sx in (QTPY_PIN_XL, QTPY_PIN_XR):
        ax1.add_patch(Rectangle((sx - 1.25, QTPY_PIN_YS[0] - 1.27), 2.5, 17.78,
                                fc="#1e293b", ec="#0f172a", lw=0.7, zorder=10.5))
        for py in QTPY_PIN_YS:
            ax1.add_patch(Circle((sx, py), 0.62, fc="#fbbf24", ec="#78350f", lw=0.45, zorder=11.5))

    ax1.add_patch(Rectangle((QTPY_XC - 4.5, -1.2), 9.0, 7.4, fc="#e2e8f0", ec="#334155", lw=1.0, zorder=11))
    ax1.text(QTPY_XC, 2.4, "USB-C (-1.2)", ha="center", va="center", fontsize=5.8, fontweight="bold", color="#0f172a", zorder=12)
    ax1.add_patch(Rectangle((QTPY_XC - 3.0, QTPY_Y1 - 4.0), 6.0, 4.0, fc="#f8fafc", ec="#475569", lw=0.8, zorder=11))
    ax1.text(QTPY_XC, QTPY_Y1 - 2.0, "QT", ha="center", va="center", fontsize=5.5, fontweight="bold", color="#0f172a", zorder=12)

    for py, pl, pr in zip(QTPY_PIN_YS, QTPY_LEFT_PINS, QTPY_RIGHT_PINS):
        ax1.text(QTPY_PIN_XL + 1.45, py, pl, ha="left", va="center", fontsize=4.9, fontweight="bold", color="#fef08a", zorder=13)
        ax1.text(QTPY_PIN_XR - 1.45, py, pr, ha="right", va="center", fontsize=4.9, fontweight="bold", color="#e0e7ff", zorder=13)
    ax1.text(QTPY_XC, 10.6, "QT Py ONLY\n5.0mm SMDソケット\n(C42379199)", ha="center", va="center",
             fontsize=5.3, fontweight="bold", color="white", zorder=13)

    # 2) Right-Upper Two-Story Zone:
    #    - Front Band (Y=20.8..28.5): Finger & Internal QT Cable Clearance (No parts!)
    #    - Rear Band (Y=29.0..43.0, X=56.0..76.5): Single-Side SMT Power Protection (max H=2.2mm, 1st floor!)
    ax1.add_patch(Rectangle(
        (57.2, 20.9), 17.6, 7.6,
        fc="#ede9fe", ec="#7c3aed", lw=0.9, ls="--", alpha=0.55, zorder=8
    ))
    ax1.text(66.0, 24.7, "指逃げ・内部QT挿抜帯\n(部品ゼロ / 7.7 mm)", ha="center", va="center",
             fontsize=5.4, fontweight="bold", color="#5b21b6", zorder=12)

    ax1.add_patch(FancyBboxPatch(
        (55.6, 29.2), 20.6, 13.8,
        boxstyle="round,pad=0,rounding_size=0.8",
        fc="#fffbeb", ec="#d97706", lw=1.3, alpha=0.92, zorder=9
    ))
    ax1.text(65.9, 41.8, "1階: 片面 SMT 電源保護 (最大 H=1.6mm)", ha="center", va="center",
             fontsize=5.2, fontweight="bold", color="#92400e", zorder=12)
    # PTC1 (C208467 BOURNS 1812 24V/750mA, H=0.85mm)
    ax1.add_patch(Rectangle((57.0, 36.8), 4.8, 3.0, fc="#f59e0b", ec="#78350f", lw=0.8, zorder=11))
    ax1.text(59.4, 38.3, "PTC 0.75A", ha="center", va="center", fontsize=4.3, fontweight="bold", color="white", zorder=12)
    # TVS (C2980406 SMF6.0A SOD-123FL, H=1.0mm)
    ax1.add_patch(Rectangle((63.0, 37.1), 4.0, 2.2, fc="#334155", ec="#0f172a", lw=0.8, zorder=11))
    ax1.text(65.0, 38.2, "SMF6.0A", ha="center", va="center", fontsize=4.3, fontweight="bold", color="white", zorder=12)
    # C1, C2 (1206 22uF x2) + C3 (0603 10uF 3V3)
    ax1.add_patch(Rectangle((69.2, 37.6), 3.0, 2.2, fc="#b45309", ec="#451a03", lw=0.7, zorder=11))
    ax1.add_patch(Rectangle((72.6, 37.6), 3.0, 2.2, fc="#b45309", ec="#451a03", lw=0.7, zorder=11))
    ax1.text(70.7, 38.7, "22u", ha="center", va="center", fontsize=4.2, fontweight="bold", color="white", zorder=12)
    ax1.text(74.1, 38.7, "22u", ha="center", va="center", fontsize=4.2, fontweight="bold", color="white", zorder=12)
    ax1.add_patch(Rectangle((57.2, 32.8), 2.8, 1.8, fc="#0ea5e9", ec="#0c4a6e", lw=0.7, zorder=11))
    ax1.text(58.6, 33.7, "3V C", ha="center", va="center", fontsize=4.1, fontweight="bold", color="white", zorder=12)
    # LED_VBUS (0805 green) + LED_3V3 (0805 yellow) + R1, R2 + DNP I2C pullups
    ax1.add_patch(Rectangle((61.4, 32.8), 2.2, 1.6, fc="#22c55e", ec="#14532d", lw=0.7, zorder=11))
    ax1.add_patch(Rectangle((64.4, 32.8), 2.2, 1.6, fc="#eab308", ec="#854d0e", lw=0.7, zorder=11))
    ax1.text(63.8, 30.8, "0805 緑(5V)/黄(3V3) + R", ha="center", va="center", fontsize=4.4, fontweight="bold", color="#334155", zorder=12)
    ax1.add_patch(Rectangle((70.2, 32.8), 4.8, 2.2, fc="white", ec="#94a3b8", lw=0.7, ls=":", zorder=11))
    ax1.text(72.6, 33.9, "I2C PU\n(DNP)", ha="center", va="center", fontsize=4.0, fontweight="bold", color="#64748b", zorder=12)

    # 3) Front STEMMA QT / Qwiic Port at Xc = 50.60 mm (C160404 W=6.80mm w/ tabs)
    ax1.add_patch(FancyBboxPatch(
        (QT_PORT_XC - 3.4, -0.4), 6.8, 5.5,
        boxstyle="round,pad=0,rounding_size=0.4",
        fc="#f8fafc", ec="#0f172a", lw=1.2, zorder=11
    ))
    ax1.add_patch(Rectangle((QT_PORT_XC - 2.6, -0.4), 5.2, 1.4, fc="#cbd5e1", ec="#334155", lw=0.7, zorder=12))
    ax1.text(QT_PORT_XC, 2.5, "Qwiic\nSH4P", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#0f172a", zorder=13)
    ax1.annotate(
        "フロント STEMMA QT (Xc=50.6)\nC160404: 左+0.95 / 右+1.38mm 余裕",
        xy=(QT_PORT_XC, 5.1), xytext=(21.0, 11.2),
        fontsize=6.2, fontweight="bold", color="#5b21b6",
        bbox=dict(boxstyle="round,pad=0.20", fc="#f5f3ff", ec="#7c3aed", lw=0.9, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=1.1, connectionstyle="arc3,rad=-0.10"),
        zorder=22
    )

    # 4) EXPANDED Left Proto Area (c=0..16, r=3..13 + c=0..13, r=0..2 = 229 holes!)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.1, YS[3] - 1.0), (XS[16] - XS[0]) + 2.2, (YS[13] - YS[3]) + 2.0,
        fc="#38bdf8", ec="#0284c7", lw=1.4, ls="--", alpha=0.13, zorder=4
    ))
    ax1.text(
        (XS[0] + XS[16]) / 2.0, 24.8,
        "拡大！左 自由プロト領域\n"
        "17×11 + 14×3 = 229 穴 (幅 43.2 mm)\n"
        "・GND ベタ抜き・配線ゼロ\n"
        "・真上 1×16P から全信号＋3V/5V 即取得",
        ha="center", va="center", fontsize=7.0, fontweight="bold", color="#0c4a6e",
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#0284c7", lw=0.95, alpha=0.94),
        zorder=15
    )

    # Front left 7-pole 5.08mm terminal block zone (c=0..13, r=0,1!)
    ax1.add_patch(Rectangle(
        (XS[0] - 1.1, 0.3), (XS[13] - XS[0]) + 2.2, 6.6,
        fc="#0ea5e9", ec="#0369a1", lw=1.0, ls=":", alpha=0.20, zorder=8
    ))
    ax1.text(
        (XS[0] + XS[13]) / 2.0, 7.6,
        "任意 5.08mm 端子台 最大 7 極 (Φ1.25 / 14列)",
        ha="center", va="bottom", fontsize=6.0, fontweight="bold", color="#0369a1",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#38bdf8", lw=0.6, alpha=0.93),
        zorder=15
    )

    # Reorganized 1x16P Header Callout
    ax1.annotate(
        "★ 新・左寄せ 1×16P 引き出し列 (c0..15)\nG, P1..P7, G, P8..P11, 3V, 5V, G\n→ 左プロト幅と完全一致＆ロジアナ兼用!",
        xy=(XS[5], YS[14] + 1.0), xytext=(11.5, 46.8),
        fontsize=6.1, fontweight="bold", color="#92400e",
        bbox=dict(boxstyle="round,pad=0.20", fc="#fffbeb", ec="#d97706", lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.1),
        zorder=22
    )

    draw_dim_h(ax1, XS[0] - 1.1, XS[16] + 1.1, 33.4, "左プロト幅 43.2 mm (17列)", color="#0369a1", offset=1.0, fs=7.0)
    draw_dim_h(ax1, QTPY_X1, 77.0, 6.0, "+2.1", color="#475569", offset=1.1, fs=6.2)
    ax1.text(44.0, -4.5, "▼ 前面 I/O Edge (Y=0) — 右: USB-C (-1.2) ／ 中右: STEMMA QT ／ 左: 任意 7極端子台 ▼",
             ha="center", va="top", fontsize=7.2, fontweight="bold", color="#0369a1")

    ax1.set_title("A. 表面 PCBA 実装レイアウト (Top View) — 左寄せ 1×16P ＋ 2 階建て右上保護", fontsize=10.3, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlim(-3.5, 91.5)
    ax1.set_ylim(-7.5, 64.5)
    ax1.set_aspect("equal")
    ax1.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax1.set_xlabel("X [mm]", fontsize=8.5)
    ax1.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL B: BOTTOM VIEW (X-Ray) — GND Plane Split & Normally-Closed SJ x15
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    draw_8858_pcba_base(ax2)

    # Solid GND Return Plane on Right & Upper Bus Zone
    ax2.add_patch(Rectangle((54.5, 1.0), 23.0, 43.2, fc="#86efac", ec="#15803d", lw=1.3, alpha=0.25, zorder=3))
    ax2.add_patch(Rectangle((11.0, 37.0), 66.5, 19.5, fc="#86efac", ec="#15803d", lw=1.0, ls=":", alpha=0.20, zorder=2.5))
    ax2.text(
        66.0, 33.8,
        "ベタ GND リターン層\n(右側＋上部 1×16P 帯)",
        ha="center", va="center", fontsize=6.2, fontweight="bold", color="#14532d",
        bbox=dict(boxstyle="round,pad=0.20", fc="white", ec="#16a34a", lw=0.8, alpha=0.92),
        zorder=15
    )

    # Left Proto Zero-Trace & GND Keepout (229 holes)
    ax2.add_patch(Rectangle(
        (XS[0] - 1.1, YS[3] - 1.0), (XS[16] - XS[0]) + 2.2, (YS[13] - YS[3]) + 2.0,
        fc="#f0f9ff", ec="#0284c7", lw=1.4, ls="--", alpha=0.65, zorder=3.5
    ))
    ax2.add_patch(Rectangle(
        (XS[0] - 1.1, YS[0] - 1.1), (XS[13] - XS[0]) + 2.2, (YS[2] - YS[0]) + 2.2,
        fc="#f0f9ff", ec="#0284c7", lw=1.2, ls="--", alpha=0.65, zorder=3.5
    ))
    ax2.text(
        (XS[0] + XS[16]) / 2.0, 21.5,
        "左プロト 229 穴：裏配線 0 本＆ベタ GND 抜き\n"
        "・高圧／絶縁改造も誤短絡ゼロ\n"
        "・真上の 1×16P (G/P1..P11/3V/5V) へ最短配線",
        ha="center", va="center", fontsize=6.9, fontweight="bold", color="#0c4a6e",
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#0284c7", lw=0.95, alpha=0.94),
        zorder=15
    )

    # QT Py Ghost (No Bottom SJs! Complete unbroken Bottom GND Plane under QT Py!)
    ax2.add_patch(Rectangle((QTPY_X0, QTPY_Y0), QTPY_W, QTPY_H, fc="#dcfce7", ec="#15803d", lw=1.3, ls="--", alpha=0.55, zorder=4))
    ax2.text(
        QTPY_XC, 10.4,
        "QT Py 直下裏面\n穴 0・SJ 0\n完全一枚岩ベタ GND!",
        ha="center", va="center", fontsize=5.8, fontweight="bold", color="#14532d",
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#16a34a", lw=0.8, alpha=0.92),
        zorder=15
    )
    # 3V goes cleanly up to 1x16P pin c=13 ("3V") & front STEMMA QT (NEVER to ADX-BUS!)
    ax2.plot([QTPY_PIN_XL, 55.6, 55.6, XS[13], XS[13]], [QTPY_PIN_YS[2], QTPY_PIN_YS[2], 37.3, 37.3, YS[14]],
             color="#7c3aed", lw=1.2, ls="-.", alpha=0.85, zorder=9)

    # Signal bus routing cleanly inside Right Zone -> Upper Highway (Y=39.6..43.8) -> 1x16P & IDC
    for idx, x_lane in enumerate([58.0, 58.8, 59.6, 61.5, 62.3, 63.1, 68.5, 69.3, 70.1, 70.9, 75.2]):
        ax2.plot([x_lane, x_lane], [19.0, 40.5 + (idx % 4) * 0.7],
                 color="#2563eb" if idx < 4 else ("#059669" if idx < 6 else "#7c3aed"),
                 lw=0.8, alpha=0.50, zorder=6)
    # Upper horizontal link from IDC/QT Py to left-shifted 1x16P
    for i in range(4):
        ax2.plot([XS[1], 72.0], [40.2 + i * 0.85, 40.2 + i * 0.85], color="#64748b", lw=0.65, alpha=0.45, zorder=6)

    # 5V thick route via PTC1 at upper right -> IDC VBUS & 1x16P pin c=14 ("5V")
    ax2.plot([QTPY_PIN_XL, 56.5, 56.5, 59.5, 59.5, XS[14], XS[14]],
             [QTPY_PIN_YS[0], QTPY_PIN_YS[0], 38.3, 38.3, 43.2, 43.2, YS[14]],
             color="#dc2626", lw=1.7, alpha=0.85, zorder=9)

    # Front STEMMA QT ghost (Xc=50.6, direct I2C connection, R0301/0302 DNP!)
    ax2.add_patch(Rectangle((QT_PORT_XC - 3.4, -0.4), 6.8, 5.5, fc="#f5f3ff", ec="#7c3aed", lw=1.1, ls="--", alpha=0.75, zorder=5))
    ax2.plot([QT_PORT_XC - 0.5, QT_PORT_XC - 0.5, 56.0], [5.1, 8.2, 8.2], color="#059669", lw=1.0, zorder=9)
    ax2.plot([QT_PORT_XC + 0.5, QT_PORT_XC + 0.5, 56.0], [5.1, 9.2, 9.2], color="#059669", lw=1.0, zorder=9)

    ax2.annotate(
        "前面 QT 直結 (I2C PU は DNP)\n→ 未接続時は開放・SJ 不要",
        xy=(QT_PORT_XC, 5.4), xytext=(17.5, 9.2),
        fontsize=6.0, fontweight="bold", color="#047857",
        bbox=dict(boxstyle="round,pad=0.18", fc="#ecfdf5", ec="#10b981", lw=0.85, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#10b981", lw=1.1),
        zorder=22
    )
    ax2.annotate(
        "カットジャンパ SJ 全廃 (0個)！\n・一点鎖線紫: 3.3V は 1×16P と\n  フロント QT のみ (ADX-BUS 非配電!)",
        xy=(55.6, 26.0), xytext=(13.5, 30.8),
        fontsize=6.2, fontweight="bold", color="#3730a3",
        bbox=dict(boxstyle="round,pad=0.22", fc="#eef2ff", ec="#4f46e5", lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color="#4f46e5", lw=1.2, connectionstyle="arc3,rad=0.14"),
        zorder=22
    )

    # Bottom Test Pads & FAB ID ZONE
    for idx, (tp_lbl, tp_col) in enumerate([("TP_5V", "#dc2626"), ("TP_3V", "#7c3aed"), ("TP_G", "#374151")]):
        ax2.add_patch(Circle((79.5, 22.0 + idx * 4.0), 1.0, fc="#fbbf24", ec=tp_col, lw=1.0, zorder=12))
        ax2.text(81.0, 22.0 + idx * 4.0, tp_lbl, ha="left", va="center", fontsize=4.8, fontweight="bold", color=tp_col, zorder=13)
    ax2.add_patch(Rectangle((3.5, 23.0), 5.0, 14.0, fc="#f1f5f9", ec="#64748b", lw=0.8, ls=":", zorder=4))
    ax2.text(6.0, 30.0, "FAB ID\nZONE", ha="center", va="center", rotation=90, fontsize=5.3, color="#475569", fontweight="bold", zorder=5)

    ax2.text(44.0, -4.5, "※表面透過視（左 229 穴は完全無配線・ベタ抜き / 右側＋上部帯はベタ GND で低ノイズ配線）",
             ha="center", va="top", fontsize=7.0, fontweight="bold", color="#475569")

    ax2.set_title("B. 裏面 GND 分離 ＆ 完全直結配線 (表面透過視・SJ 全廃＆SMDソケットで裏穴 0)", fontsize=10.1, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlim(-3.5, 91.5)
    ax2.set_ylim(-7.5, 64.5)
    ax2.set_aspect("equal")
    ax2.grid(True, which="major", ls=":", lw=0.45, color="#cbd5e1")
    ax2.set_xlabel("X [mm]", fontsize=8.5)
    ax2.set_ylabel("Y [mm]", fontsize=8.5)

    # =========================================================================
    # PANEL C (Bottom Left: Front Elevation X-Z | Bottom Right: Right Side Elevation Y-Z proving 2-story!)
    # =========================================================================
    gs_bot = gs[1, :].subgridspec(1, 2, width_ratios=[1.12, 1.00], wspace=0.10)

    # --- Panel C1: Front Elevation (X-Z) ---
    ax3 = fig.add_subplot(gs_bot[0, 0])
    ax3.add_patch(FancyBboxPatch((-4.0, -8.6), 96.0, 24.0, boxstyle="round,pad=0,rounding_size=1.2",
                                 fc="#e2e8f0", ec="#334155", lw=1.5, zorder=1))
    ax3.add_patch(Rectangle((-2.0, -6.6), 92.0, 20.0, fc="white", ec="#475569", lw=1.0, zorder=2))
    ax3.add_patch(Rectangle((-2.0, -2.1), 4.5, 2.6, fc="#94a3b8", ec="#334155", lw=0.8, zorder=3))
    ax3.add_patch(Rectangle((85.5, -2.1), 4.5, 2.6, fc="#94a3b8", ec="#334155", lw=0.8, zorder=3))
    ax3.add_patch(Rectangle((0.0, -1.6), 88.0, 1.6, fc="#86efac", ec="#166534", lw=1.2, zorder=5))
    ax3.text(44.0, -0.8, "キャリア PCB (88.0 × t1.6 mm)", ha="center", va="center", fontsize=6.4, fontweight="bold", color="#14532d", zorder=6)
    ax3.axhline(13.4, color="#dc2626", lw=1.4, ls="--", zorder=10)
    ax3.text(0.5, 12.1, "天面クリアランス上限 Z = +13.40 mm", fontsize=6.8, fontweight="bold", color="#b91c1c", zorder=11)

    # QT Py (Xc=66.0) with H=5.0mm SMD Socket (C42379199) + 1.5mm Short Pin + 5.8mm QT Py = 12.30mm!
    for sx in (QTPY_PIN_XL, QTPY_PIN_XR):
        ax3.add_patch(Rectangle((sx - 1.25, 0.0), 2.5, 5.0, fc="#475569", ec="#0f172a", lw=0.8, zorder=7))
        ax3.add_patch(Rectangle((sx - 1.25, 5.0), 2.5, 1.5, fc="#1e293b", ec="#0f172a", lw=0.8, zorder=7))
    ax3.add_patch(Rectangle((QTPY_X0, 6.5), QTPY_W, 1.6, fc="#312e81", ec="#1e1b4b", lw=1.0, zorder=8))
    ax3.add_patch(FancyBboxPatch((QTPY_XC - 4.5, 8.1), 9.0, 3.2, boxstyle="round,pad=0,rounding_size=1.0",
                                 fc="#cbd5e1", ec="#334155", lw=1.1, zorder=9))
    ax3.plot([QTPY_X0, QTPY_X1], [12.3, 12.3], color="#4338ca", lw=1.0, ls=":", zorder=9)
    ax3.text(QTPY_XC, 9.7, "USB-C", ha="center", va="center", fontsize=5.6, fontweight="bold", color="#0f172a", zorder=10)
    draw_dim_v(ax3, 77.8, 0.0, 12.3, "12.3", color="#15803d", offset=1.1, fs=6.5)
    ax3.text(77.5, 12.8, "+1.1 ◎", fontsize=6.4, fontweight="bold", color="#15803d", va="center", zorder=12)

    # Front STEMMA QT (Xc=50.6, H=2.90mm)
    ax3.add_patch(Rectangle((QT_PORT_XC - 3.0, 0.0), 6.0, 2.90, fc="#f8fafc", ec="#5b21b6", lw=1.2, zorder=8))
    ax3.text(QT_PORT_XC, 1.45, "QT", ha="center", va="center", fontsize=5.4, fontweight="bold", color="#5b21b6", zorder=9)
    ax3.annotate("STEMMA QT\nH=2.90mm", xy=(QT_PORT_XC, 3.0), xytext=(50.6, 7.6), ha="center",
                 fontsize=5.8, fontweight="bold", color="#5b21b6",
                 bbox=dict(boxstyle="round,pad=0.14", fc="#f5f3ff", ec="#7c3aed", lw=0.7),
                 arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=0.9), zorder=12)

    # Optional 7-Pole 5.08mm Terminal Block on Front Left (X=10.8..46.4 mm!)
    ax3.add_patch(Rectangle((10.8, 0.0), 35.6, 10.2, fc="#e0f2fe", ec="#0284c7", lw=1.1, ls="--", alpha=0.75, zorder=6))
    for i in range(7):
        ax3.add_patch(Rectangle((11.9 + i * 5.08, 2.5), 3.4, 4.2, fc="white", ec="#0369a1", lw=0.7, zorder=7))
    ax3.text(28.6, 8.4, "任意 5.08mm 端子台 (最大 7 極!)", ha="center", va="center",
             fontsize=5.9, fontweight="bold", color="#0369a1", zorder=8)
    ax3.text(44.0, -4.3, "8858 標準筐体 (内寸 92×20 mm) — 標準前面プレートは USB-C ＋ STEMMA QT の 2 穴統一",
             ha="center", va="center", fontsize=6.4, color="#475569", fontweight="bold")

    ax3.set_title("C1. フロント正面断面 (X–Z View) — 最大 7 極端子台 ＋ STEMMA QT ＋ USB-C",
                  fontsize=9.6, fontweight="bold", color="#0f172a", pad=6)
    ax3.set_xlim(-6.0, 94.5)
    ax3.set_ylim(-9.6, 16.5)
    ax3.set_xlabel("X [mm]", fontsize=8.0)
    ax3.set_ylabel("Z [mm]", fontsize=8.0)
    ax3.grid(True, ls=":", lw=0.4, color="#cbd5e1")

    # --- Panel C2: Side Elevation (Y-Z at X=66.0) proving Two-Story Separation! ---
    ax4 = fig.add_subplot(gs_bot[0, 1])
    # Enclosure inner ceiling Z=13.4, bottom Z=-6.6, Front panel wall Y=-1.0..-3.0
    ax4.add_patch(Rectangle((-3.0, -8.6), 70.0, 24.0, fc="#e2e8f0", ec="#334155", lw=1.4, zorder=1))
    ax4.add_patch(Rectangle((-1.0, -6.6), 66.0, 20.0, fc="white", ec="#475569", lw=1.0, zorder=2))
    # Carrier PCB (Y=0..58, Z=-1.6..0.0)
    ax4.add_patch(Rectangle((0.0, -1.6), 58.0, 1.6, fc="#86efac", ec="#166534", lw=1.2, zorder=5))
    ax4.text(29.0, -0.8, "キャリア PCB (Y=0..58 mm, t1.6)", ha="center", va="center", fontsize=6.4, fontweight="bold", color="#14532d", zorder=6)
    ax4.axhline(13.4, color="#dc2626", lw=1.4, ls="--", zorder=10)
    ax4.text(0.5, 12.1, "筐体上面 Z = +13.40 mm", fontsize=6.8, fontweight="bold", color="#b91c1c", zorder=11)

    # 20P Right-Angle Box Header C9144 at Y=45.35..59.46 (+1.46mm rear duct overhang), Z=0..8.9
    ax4.add_patch(Rectangle((45.35, 0.0), 14.11, 8.9, fc="#334155", ec="#0f172a", lw=1.1, zorder=7))
    ax4.text(52.4, 4.45, "C9144 RA\nH=8.9\n(+1.46mm)", ha="center", va="center", fontsize=5.4, fontweight="bold", color="white", zorder=8)

    # QT Py Stack at Y=0..20.8:
    # SMD Socket 5.0mm (Z=0..5.0) + Short-pin mold 1.5mm (Z=5.0..6.5) + QT Py PCB 1.6mm (Z=6.5..8.1)
    ax4.add_patch(Rectangle((1.12, 0.0), 18.55, 5.0, fc="#64748b", ec="#0f172a", lw=0.8, zorder=7))
    ax4.text(10.4, 2.5, "C42379199 SMD 5.0mm", ha="center", va="center", fontsize=5.3, fontweight="bold", color="white", zorder=8)
    ax4.add_patch(Rectangle((1.5, 5.0), 17.8, 1.5, fc="#1e293b", ec="#0f172a", lw=0.7, zorder=7))
    ax4.add_patch(Rectangle((0.0, 6.5), 20.8, 1.6, fc="#312e81", ec="#1e1b4b", lw=1.0, zorder=8))
    # USB-C on front (Y=-1.2..6.2, Z=8.1..11.3)
    ax4.add_patch(Rectangle((-1.2, 8.1), 7.4, 3.2, fc="#cbd5e1", ec="#334155", lw=1.0, zorder=9))
    ax4.text(2.5, 9.7, "USB-C", ha="center", va="center", fontsize=5.2, fontweight="bold", color="#0f172a", zorder=10)
    # QT Py's STEMMA QT connector on rear edge (Y=16.8..20.8, Z=8.1..11.05)
    ax4.add_patch(Rectangle((16.8, 8.1), 4.0, 2.95, fc="#f8fafc", ec="#5b21b6", lw=1.0, zorder=9))
    ax4.text(18.8, 9.6, "QT", ha="center", va="center", fontsize=5.0, fontweight="bold", color="#5b21b6", zorder=10)

    # Cable plug & gentle bend from 2nd-floor QT connector (Y=20.8..38, Z=8.3..10.8)
    ax4.add_patch(Rectangle((20.8, 8.3), 5.2, 2.5, fc="#ede9fe", ec="#7c3aed", lw=0.9, ls="--", zorder=8))
    ax4.plot([26.0, 32.0, 38.0], [9.5, 9.5, 8.2], color="#7c3aed", lw=2.0, ls="--", zorder=8)
    ax4.text(30.5, 11.7, "2階: 内部QTケーブル (Z=8.1~11.1 mm)", ha="center", va="center",
             fontsize=5.8, fontweight="bold", color="#5b21b6",
             bbox=dict(boxstyle="round,pad=0.14", fc="#f5f3ff", ec="#7c3aed", lw=0.7), zorder=12)

    # Finger clearance zone (Y=20.8..28.5, Z=0..8.1)
    ax4.add_patch(Rectangle((20.8, 0.0), 7.7, 8.0, fc="#ede9fe", ec="#7c3aed", lw=0.8, ls=":", alpha=0.45, zorder=5))
    ax4.text(24.6, 3.8, "指逃げ\n7.7mm\n部品0", ha="center", va="center", fontsize=5.3, fontweight="bold", color="#5b21b6", zorder=11)

    # 1st-floor SMT Protection Parts (Y=29.2..43.0, Z=0..1.6 max!)
    ax4.add_patch(Rectangle((29.5, 0.0), 4.5, 0.85, fc="#f59e0b", ec="#78350f", lw=0.8, zorder=8))  # PTC H=0.85
    ax4.add_patch(Rectangle((34.8, 0.0), 3.8, 1.0, fc="#334155", ec="#0f172a", lw=0.8, zorder=8))   # SMF6.0A H=1.0
    ax4.add_patch(Rectangle((39.5, 0.0), 3.2, 1.6, fc="#b45309", ec="#451a03", lw=0.8, zorder=8))   # 22uF H=1.6
    ax4.text(36.0, -4.3, "1階: SMT保護 (最大 H=1.6mm) — 2階 QT 下面まで +6.5mm の空中クリアランス！",
             ha="center", va="center", fontsize=6.4, fontweight="bold", color="#92400e", parse_math=False)
    draw_dim_v(ax4, 41.2, 1.6, 8.1, "+6.5", color="#15803d", offset=1.0, fs=6.2)

    ax4.set_title("C2. 右側面 2 階建て断面 (Y–Z View @ X=66.0) — 指逃げ 7.7mm ＋ 空中 +6.5mm 検証",
                  fontsize=9.6, fontweight="bold", color="#0f172a", pad=6)
    ax4.set_xlim(-4.5, 65.5)
    ax4.set_ylim(-9.6, 16.5)
    ax4.set_xlabel("Y [mm] (前面=0 → 背面IDC=58)", fontsize=8.0)
    ax4.set_ylabel("Z [mm]", fontsize=8.0)
    ax4.grid(True, ls=":", lw=0.4, color="#cbd5e1")

    out_png = "adx_pcba_qtpy_carrier_master.png"
    out_svg = "adx_pcba_qtpy_carrier_master.svg"
    fig.savefig(out_png, dpi=200)
    fig.savefig(out_svg)
    plt.close(fig)
    print(f"Saved: {out_png}, {out_svg}")


if __name__ == "__main__":
    build_figure()
