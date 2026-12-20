#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): High-Clarity Ratsnest & Zone Visualizer for CORE-CX5_v2 (8858 v0.2).

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png     (Full 88x58mm, R=4.0mm, GND hidden, 39 non-GND nets)
  2. 4_preplace/preplace_ratsnest_full.png    (Full 88x58mm, all 40 nets incl. GND)
  3. 4_preplace/preplace_zoom_clusters.png    (2-panel zoom: Power/SY6280/ME6211 & USB/MCU/F-02)
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "4_preplace" / "preplace_report.json"
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"

CLASS_COLORS = {
    "GND":          "#4CAF50",
    "POWER_2A":     "#FF3D3D",
    "POWER_1A_PIN": "#FF6E40",
    "POWER_IC_PIN": "#FF9100",
    "POWER_LOGIC":  "#FFC400",
    "MCU_VDD_FINE": "#FFD740",
    "USB_DIFF":     "#E040FB",
    "COPLANAR_SIG": "#00E5FF",
    "STD_SIG":      "#42A5F5",
}
CLASS_WIDTHS = {
    "POWER_2A":     2.4,
    "POWER_1A_PIN": 1.8,
    "POWER_IC_PIN": 1.5,
    "POWER_LOGIC":  1.5,
    "MCU_VDD_FINE": 1.3,
    "USB_DIFF":     2.0,
    "COPLANAR_SIG": 1.7,
    "STD_SIG":      1.0,
    "GND":          0.5,
}


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric: dict, x: float, y: float, rot: float):
    bb = metric.get("bodyBboxLocal_mm") or metric["padBboxLocal_mm"]
    corners = [
        rot_pt(bb["minX"], bb["minY"], rot),
        rot_pt(bb["maxX"], bb["minY"], rot),
        rot_pt(bb["maxX"], bb["maxY"], rot),
        rot_pt(bb["minX"], bb["maxY"], rot),
    ]
    xs = [x + c[0] for c in corners]
    ys = [y + c[1] for c in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def mst_edges(pts):
    n = len(pts)
    if n < 2:
        return []
    visited = [False] * n
    visited[0] = True
    edges = []
    for _ in range(n - 1):
        best_d = 1e18
        best_pair = None
        for i in range(n):
            if not visited[i]:
                continue
            for j in range(n):
                if visited[j]:
                    continue
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < best_d:
                    best_d = d
                    best_pair = (i, j, d)
        if best_pair is None:
            break
        i, j, d = best_pair
        visited[j] = True
        edges.append((pts[i], pts[j], d))
    return edges


def outline_r4_pts(W=88.0, H=58.0, R=4.0, seg=20):
    pts = []
    corners = [
        (W - R, R, -math.pi / 2, 0),
        (W - R, H - R, 0, math.pi / 2),
        (R, H - R, math.pi / 2, math.pi),
        (R, R, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * (i / seg)
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    return pts


def draw_board_scene(ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim, ylim, show_gnd=False, title=""):
    ax.set_facecolor("#0F141A")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(range(0, 95, 5))
    ax.set_yticks(range(0, 65, 5))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(True, color="#1D2731", linewidth=0.5, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7.5)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    if title:
        ax.set_title(title, color="#F5F7FA", fontsize=10.5, fontweight="bold", pad=8)

    # 8858 v0.2 Board substrate (R=4.0mm)
    ax.add_patch(patches.Polygon(outline_r4_pts(), closed=True, facecolor="#16222B", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # Card guides & top/bottom copper-only edges
    ax.add_patch(patches.Rectangle((0, 4.0), 3.0, 50.0, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 4.0), 3.0, 50.0, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((4.0, 0), 80.0, 0.508, facecolor="#FF8F00", alpha=0.28, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((4.0, 57.492), 80.0, 0.508, facecolor="#FF8F00", alpha=0.28, edgecolor="none", zorder=2))
    ax.axvline(3.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)
    ax.axvline(85.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)

    # M3 holes + R=5mm keepouts + optical marker reserved boxes
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 5.0, facecolor="#B71C1C", alpha=0.16, edgecolor="#EF5350", linestyle="--", linewidth=0.8, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#0B0F14", edgecolor="#ECEFF1", linewidth=1.2, zorder=4))
    for mid, mx, my in [("M1", 6, 44), ("M2", 82, 44), ("M3", 6, 14), ("M4", 82, 14)]:
        ax.add_patch(patches.Rectangle((mx - 3, my - 3), 6, 6, facecolor="none", edgecolor="#90A4AE", linestyle=":", linewidth=0.7, alpha=0.7, zorder=2))
        ax.text(mx, my, mid, color="#90A4AE", fontsize=6.0, ha="center", va="center", clip_on=True, zorder=3)

    # Reserve band for 90-deg IDC pinout silk
    ax.add_patch(patches.Rectangle((31.0, 35.5), 26.0, 8.5, facecolor="none", edgecolor="#607D8B", linestyle=":", linewidth=0.8, zorder=2))

    # Draw 41 footprints
    for c in comps_rb:
        ref = c["ref"]
        pm = plan_map[ref]
        bb = comp_world_bbox(metrics_map[ref], c["x_mm"], c["y_mm"], c["rot"])
        is_hard = pm["lock"] == "hard"
        is_nt = bool(re.match(r"^NT\d+$", ref))
        if is_nt:
            ec, fc, lw, ls = "#00E676", "#103326", 1.2, "--"
        elif is_hard:
            ec, fc, lw, ls = "#FFD54F", "#263238", 1.5, "-"
        elif ref in ("U0701", "U0201", "U0401", "U0601"):
            ec, fc, lw, ls = "#80D8FF", "#1A2E3D", 1.2, "-"
        else:
            ec, fc, lw, ls = "#B0BEC5", "#1E2933", 0.9, "-"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, alpha=0.86, zorder=5))

        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#607D8B") if net else "#455A64"
            sz = 0.50 if ref in ("CN1001", "J1101") else (0.20 if is_nt else 0.25)
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0B0F14", linewidth=0.3, zorder=7))

        lx = (bb[0] + bb[2]) / 2.0
        ly = (bb[1] + bb[3]) / 2.0
        if not (xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]):
            continue
        if ref == "CN1001":
            ax.text(lx, bb[3] - 2.5, "CN1001 (C9144 Box Header / Hard Lock)\nPin 1 (32.57, 45.73)  |  +Y Opening",
                    color="#FFD54F", fontsize=7.5, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
        elif is_nt:
            ax.text(lx, ly, ref, color="#69F0AE", fontsize=4.8, fontweight="bold", ha="center", va="center", clip_on=True, zorder=13)
        elif ref in ("J0101", "J0501", "SW0301", "SW0801", "SW0901"):
            ax.text(lx, bb[1] - 0.8, ref, color="#FFE082", fontsize=6.0, fontweight="bold", ha="center", va="top", clip_on=True, zorder=13)
        else:
            fs = 6.2 if ref == "U0701" else (5.5 if ref in ("U0201", "U0401", "U0601", "J1101") else 4.9)
            ax.text(lx, ly, ref, color="#FFFFFF" if ref.startswith("U") else "#E0E6ED",
                    fontsize=fs, fontweight="bold" if ref.startswith("U") or ref.startswith("LED") else "normal",
                    ha="center", va="center", clip_on=True, zorder=13)

    # Draw Ratsnest MST edges
    order = ["GND", "STD_SIG", "COPLANAR_SIG", "POWER_LOGIC", "MCU_VDD_FINE", "POWER_IC_PIN", "POWER_1A_PIN", "USB_DIFF", "POWER_2A"]
    for cls_name in order:
        if cls_name == "GND" and not show_gnd:
            continue
        col = CLASS_COLORS[cls_name]
        lw = CLASS_WIDTHS[cls_name]
        alpha = 0.22 if cls_name == "GND" else 0.90
        for net, edges in mst_by_net.items():
            if net_to_class.get(net) != cls_name:
                continue
            for p1, p2, _ in edges:
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=lw, alpha=alpha, zorder=9)


def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    metrics_map = {c["designator"]: c for c in metrics["components"]}
    plan_map = {p["ref"]: p for p in plan["placements"]}
    comps_rb = report["result"]["placedReadback"]

    net_to_class = {}
    for nc in rules["net_classes"]:
        for n in nc["nets"]:
            net_to_class[n] = nc["name"]

    pts_by_net = defaultdict(list)
    for c in comps_rb:
        for p in c["pads"]:
            if p["net"]:
                pts_by_net[p["net"]].append((p["x_mm"], p["y_mm"]))
    mst_by_net = {net: mst_edges(pts) for net, pts in pts_by_net.items()}

    legend_handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=2.5, label="POWER_2A (USB_POW_VBUS, VBUS)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_1A_PIN"], lw=2.0, label="POWER_1A_PIN (PINA/B)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_IC_PIN"], lw=1.8, label="POWER_IC_PIN (IN/OUT/LDO_IN)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_LOGIC"], lw=1.8, label="POWER_LOGIC (3V3) / MCU_VDD_FINE"),
        Line2D([0], [0], color=CLASS_COLORS["USB_DIFF"], lw=2.2, label="USB_DIFF (USB_DP/DN)"),
        Line2D([0], [0], color=CLASS_COLORS["COPLANAR_SIG"], lw=1.9, label="COPLANAR_SIG (P01_AIN, P02_EXTCLK)"),
        Line2D([0], [0], color=CLASS_COLORS["STD_SIG"], lw=1.5, label="STD_SIG (26 nets)"),
        patches.Patch(facecolor="#103326", edgecolor="#00E676", label="NT* Reducer Pad (7x)"),
        patches.Patch(facecolor="#B71C1C", edgecolor="#EF5350", alpha=0.4, label="8858 v0.2 Keepout (8/8)"),
    ]

    # 1. Full board (GND hidden)
    fig, ax = plt.subplots(figsize=(13.5, 9.2), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(-2.0, 90.0), ylim=(-3.5, 62.0), show_gnd=False,
        title="ADX CORE-CX5 v2 (8858 v0.2, R=4.0mm) Gate 4 Pre-Place: 41 Comps (34 Real + 7 NT*) | Non-GND Ratsnest (39 Nets)"
    )
    ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=3,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.5)
    plt.tight_layout()
    out1 = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 2. Full board (ALL nets incl. GND)
    fig, ax = plt.subplots(figsize=(13.5, 9.2), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(-2.0, 90.0), ylim=(-3.5, 62.0), show_gnd=True,
        title="ADX CORE-CX5 v2 Gate 4 Pre-Place: Full Ratsnest incl. GND (40 Nets, 0 Copper Tracks)"
    )
    lh2 = legend_handles + [Line2D([0], [0], color=CLASS_COLORS["GND"], lw=1.2, alpha=0.6, label="GND (plane in G6/G7)")]
    ax.legend(handles=lh2, loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=3,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.5)
    plt.tight_layout()
    out2 = ROOT / "4_preplace" / "preplace_ratsnest_full.png"
    fig.savefig(out2, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 3. 2-Panel Zoom (USB/MCU & Power/SY6280/ME6211)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.8), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax1, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(20.0, 52.0), ylim=(0.0, 32.0), show_gnd=False,
        title="Zoom 1: USB-COM -> USBLC6 -> CH32X035 + R0901 (F-02) + NT0701"
    )
    draw_board_scene(
        ax2, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(50.0, 78.0), ylim=(0.0, 39.0), show_gnd=False,
        title="Zoom 2: USB-POW -> NT0101/02 -> SY6280 (F-04) -> ME6211 (F-01)"
    )
    plt.tight_layout()
    out3 = ROOT / "4_preplace" / "preplace_zoom_clusters.png"
    fig.savefig(out3, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote {out1}\nWrote {out2}\nWrote {out3}")


if __name__ == "__main__":
    main()
