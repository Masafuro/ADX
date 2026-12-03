#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): High-Clarity Ratsnest, Universal Pad & Smart Zone Visualizer (Prototype_CARD v1.1).

Reads live EasyEDA readback coordinates from 4_preplace/preplace_report.json,
preplace_plan.json (including all 598 universal free pads), footprint_metrics.json,
and Gate 3 NetClass colors from 3_nets/net_rules.json.

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png    (Full 88x58mm board: 8858 keepouts + 598 universal pads + 17 comps + 18 non-GND MST ratsnest)
  2. 4_preplace/preplace_zoom_smartzone.png  (2-panel zoom: CN0101->J0201 breakout corridor & Smart Zone LDO/LED/Rail)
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
    "POWER_2A":     "#FF4444",
    "POWER_LOGIC":  "#FF9800",
    "POWER_BRANCH": "#FFB74D",
    "COPLANAR_SIG": "#00E5FF",
    "STD_SIG":      "#42A5F5",
}
CLASS_WIDTHS = {
    "POWER_2A":     2.4,
    "COPLANAR_SIG": 1.8,
    "POWER_LOGIC":  1.7,
    "POWER_BRANCH": 1.3,
    "STD_SIG":      1.2,
    "GND":          0.6,
}


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric: dict, x: float, y: float, rot: float):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    if des == "CN0101":
        minx, maxx, miny, maxy = -22.23, 22.23, -4.0, 4.0
    else:
        minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    corners = [
        rot_pt(minx, miny, rot),
        rot_pt(maxx, miny, rot),
        rot_pt(maxx, maxy, rot),
        rot_pt(minx, maxy, rot),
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


def draw_board_scene(ax, comps_rb, universal_pads, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim, ylim, show_gnd=False, show_pin_labels=False, title=""):
    ax.set_facecolor("#0F141A")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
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

    # Board substrate
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 58.0, facecolor="#16222B", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # 8858 §3.1 8 Prohibited Areas
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.20, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.20, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 0.508, facecolor="#B71C1C", alpha=0.24, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 57.492), 88.0, 0.508, facecolor="#B71C1C", alpha=0.24, edgecolor="none", zorder=2))
    ax.axvline(3.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)
    ax.axvline(85.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)

    def corner_poly_pts(corner):
        pts = []
        def arc(cx, cy, d0, d1):
            for i in range(17):
                rad = math.radians(d0 + (d1 - d0) * i / 16.0)
                pts.append((cx + 5.0 * math.cos(rad), cy + 5.0 * math.sin(rad)))
        if corner == "BL":
            pts += [(0, 0), (11, 0)]; arc(6, 6, 0, 90); pts += [(0, 11)]
        elif corner == "BR":
            pts += [(88, 0), (88, 11)]; arc(82, 6, 90, 180); pts += [(77, 0)]
        elif corner == "TR":
            pts += [(88, 58), (77, 58)]; arc(82, 52, 180, 270); pts += [(88, 47)]
        elif corner == "TL":
            pts += [(0, 58), (0, 47)]; arc(6, 52, 270, 360); pts += [(11, 58)]
        return pts

    for cname in ("BL", "TL", "BR", "TR"):
        ax.add_patch(patches.Polygon(corner_poly_pts(cname), closed=True, facecolor="#B71C1C", alpha=0.18, edgecolor="#EF5350", linestyle="--", linewidth=0.9, zorder=2))
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#0B0F14", edgecolor="#ECEFF1", linewidth=1.2, zorder=4))

    # Draw all 598 universal free pads (ENIG gold styling!)
    for up in universal_pads:
        ux, uy = up["x_mm"], up["y_mm"]
        if not (xlim[0] - 2 <= ux <= xlim[1] + 2 and ylim[0] - 2 <= uy <= ylim[1] + 2):
            continue
        if up["kind"] == "tht_io_edge_large":
            ax.add_patch(patches.Circle((ux, uy), up["pad_w_mm"] / 2.0, facecolor="#D4AF37", edgecolor="#8D6E1B", linewidth=0.35, alpha=0.90, zorder=3))
            ax.add_patch(patches.Circle((ux, uy), up["drill_mm"] / 2.0, facecolor="#0B0F14", edgecolor="none", zorder=4))
        elif up["kind"] == "tht_main_std":
            ax.add_patch(patches.Circle((ux, uy), up["pad_w_mm"] / 2.0, facecolor="#C5A038", edgecolor="#6D5417", linewidth=0.30, alpha=0.82, zorder=3))
            ax.add_patch(patches.Circle((ux, uy), up["drill_mm"] / 2.0, facecolor="#0B0F14", edgecolor="none", zorder=4))
        else:  # smd_wing_top
            w, h = up["pad_w_mm"], up["pad_h_mm"]
            ax.add_patch(patches.Rectangle((ux - w / 2.0, uy - h / 2.0), w, h, facecolor="#C8A238", edgecolor="#6D5417", linewidth=0.25, alpha=0.80, zorder=3))

    # Draw 17 footprints
    for c in comps_rb:
        ref = c["ref"]
        pm = plan_map[ref]
        bb = comp_world_bbox(metrics_map[ref], c["x_mm"], c["y_mm"], c["rot"])
        is_hard = pm["lock"] == "hard"
        is_nt = bool(re.match(r"^(?:[A-Z]_)?NT\d+$", ref))
        if is_nt:
            ec, fc, lw, ls = "#00E676", "#103326", 1.3, "--"
        elif is_hard:
            ec, fc, lw, ls = "#FFD54F", "#263238", 1.5, "-"
        else:
            ec, fc, lw, ls = "#B0BEC5", "#1E2933", 0.95, "-"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, alpha=0.88, zorder=5))

        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#607D8B") if net else "#546E7A"
            sz = 0.55 if ref in ("CN0101", "J0201", "J0401") else (0.24 if is_nt else 0.30)
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0B0F14", linewidth=0.35, zorder=7))
            if show_pin_labels and xlim[0] <= p["x_mm"] <= xlim[1] and ylim[0] <= p["y_mm"] <= ylim[1]:
                if ref == "U0301":
                    lbl = f"{p['num']}:{p['net'] or 'NC'}"
                    ax.text(p["x_mm"], p["y_mm"] + (0.65 if p["y_mm"] > c["y_mm"] else -0.65),
                            lbl, color="#ECEFF1", fontsize=5.2, ha="center", va="center", clip_on=True, zorder=13)
                elif ref == "CN0101" and p["net"] and p["net"] != "GND" and int(p["num"]) % 2 == 0:
                    ax.text(p["x_mm"], p["y_mm"] + 1.0, p["net"].replace("ADX_", ""), color="#CFD8DC",
                            fontsize=5.2, ha="center", va="bottom", rotation=55, clip_on=True, zorder=12)

        lx = (bb[0] + bb[2]) / 2.0
        ly = (bb[1] + bb[3]) / 2.0
        if not (xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]):
            continue
        if ref == "CN0101":
            ax.text(lx, bb[3] + 0.55, "CN0101 (20P IDC / 8858 Hard Lock)", color="#FFD54F", fontsize=7.8, fontweight="bold", ha="center", va="bottom", clip_on=True, zorder=12)
        elif ref == "J0201":
            ax.text(lx, bb[1] - 0.50, "J0201 (2x20P ADX-BUS v5.0 Breakout)", color="#FFD54F", fontsize=7.0, fontweight="bold", ha="center", va="top", clip_on=True, zorder=12)
        elif ref == "J0401":
            ax.text(lx, bb[1] - 0.55, "J0401 (2x5P 3V3/GND Rail)", color="#FFCC80", fontsize=6.4, fontweight="bold", ha="center", va="top", clip_on=True, zorder=12)
        elif is_nt:
            ax.text(lx, ly, ref, color="#69F0AE", fontsize=5.6, fontweight="bold", ha="center", va="center", clip_on=True, zorder=13)
        else:
            fs = 6.6 if ref == "U0301" else 5.6
            col = "#FFFFFF" if ref == "U0301" else "#E0E6ED"
            ax.text(lx, ly, ref, color=col, fontsize=fs, fontweight="bold" if ref in ("U0301", "LED0201", "LED0401") else "normal",
                    ha="center", va="center", clip_on=True, zorder=12)

    # Draw Ratsnest MST edges
    order = ["GND", "STD_SIG", "POWER_BRANCH", "POWER_LOGIC", "COPLANAR_SIG", "POWER_2A"]
    for cls_name in order:
        if cls_name == "GND" and not show_gnd:
            continue
        col = CLASS_COLORS[cls_name]
        lw = CLASS_WIDTHS[cls_name]
        alpha = 0.20 if cls_name == "GND" else 0.90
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
    universal_pads = plan["universal_pads"]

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

    # 1. Full Board Ratsnest & Universal Pad Overview
    fig, ax = plt.subplots(figsize=(13.5, 9.2), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    us = plan["universal_summary"]
    draw_board_scene(
        ax, comps_rb, universal_pads, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(-2.0, 90.0), ylim=(-2.0, 60.5), show_gnd=False, show_pin_labels=False,
        title=f"ADX Prototype CARD (8858) Gate 4 Pre-Place: 17 Comps + {us['total_free_pads']} Universal Pads "
              f"(I/O Edge {us['tht_io_edge_large_count']} + Main THT {us['tht_main_std_count']} + Top SMD {us['smd_wing_top_count']}) | Non-GND Ratsnest"
    )
    legend_handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=2.5, label="POWER_2A (VBUS)"),
        Line2D([0], [0], color=CLASS_COLORS["COPLANAR_SIG"], lw=2.0, label="COPLANAR_SIG (P01_AIN, P02_EXTCLK)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_LOGIC"], lw=2.0, label="POWER_LOGIC (VBUS_LDO_IN, 3V3_LDO_OUT, 3V3)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_BRANCH"], lw=1.6, label="POWER_BRANCH (VBUS_LED_5V)"),
        Line2D([0], [0], color=CLASS_COLORS["STD_SIG"], lw=1.6, label="STD_SIG (P03..P11, LED_*)"),
        patches.Patch(facecolor="#D4AF37", edgecolor="#8D6E1B", label="Universal THT / I/O Edge Large / Top SMD Pads (598)"),
        patches.Patch(facecolor="#B71C1C", edgecolor="#EF5350", alpha=0.4, label="8858 §3.1 Prohibited Areas (8/8 Locked)"),
    ]
    ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=3,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.5)
    plt.tight_layout()
    out1 = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 2. 2-Panel High-Magnification Zoom (Breakout Corridor & Smart Zone)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.8), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax1, comps_rb, universal_pads, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(17.0, 71.0), ylim=(35.0, 56.5), show_gnd=False, show_pin_labels=True,
        title="Zoom 1: CN0101 -> J0201 Zero-Crossing Breakout + Bus Option Strip (R0203/R0201/R0202)"
    )
    draw_board_scene(
        ax2, comps_rb, universal_pads, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(57.0, 78.5), ylim=(22.5, 44.5), show_gnd=False, show_pin_labels=True,
        title="Zoom 2: Smart Zone (NT0301/U0301/N_C0301..03/R0301/J0401 + NT0201/LED0201/LED0401)"
    )
    plt.tight_layout()
    out2 = ROOT / "4_preplace" / "preplace_zoom_smartzone.png"
    fig.savefig(out2, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote {out1}")
    print(f"Wrote {out2}")


if __name__ == "__main__":
    main()
