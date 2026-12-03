#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 5 (5_route): High-Contrast Routed Track & Zoom Visualizer (Prototype_CARD v1.1).

Reads live routed tracks from 5_route/batch2_report.json, live pad positions from
4_preplace/preplace_report.json, universal pads from 4_preplace/preplace_plan.json,
and NetClass colors from 3_nets/net_rules.json.

Outputs:
  1. 5_route/route_full_l1.png            (Full 88x58mm high-contrast L1 routed board)
  2. 5_route/route_zoom_harp_smartzone.png (2-panel zoom: 1.27->2.54mm ADX-BUS Harp & Smart Zone LDO/LED)
"""
import json
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
B2_PATH = ROOT / "5_route" / "batch2_report.json"
PRE_REP = ROOT / "4_preplace" / "preplace_report.json"
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"

CLASS_COLORS = {
    "GND":          "#4CAF50",
    "POWER_2A":     "#FF3D3D",
    "POWER_LOGIC":  "#FF9800",
    "POWER_BRANCH": "#FFD54F",
    "COPLANAR_SIG": "#00E5FF",
    "STD_SIG":      "#4FC3F7",
}


def rot_pt(dx, dy, deg):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric, x, y, rot):
    pb = metric["padBboxLocal_mm"]
    if metric["designator"] == "CN0101":
        minx, maxx, miny, maxy = -22.23, 22.23, -4.0, 4.0
    else:
        minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    cs = [rot_pt(minx, miny, rot), rot_pt(maxx, miny, rot), rot_pt(maxx, maxy, rot), rot_pt(minx, maxy, rot)]
    return (min(x + c[0] for c in cs), min(y + c[1] for c in cs), max(x + c[0] for c in cs), max(y + c[1] for c in cs))


def draw_track_capsule(ax, x1, y1, x2, y2, w_mm, color, zorder=8):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    r = w_mm / 2.0
    if L < 1e-4:
        ax.add_patch(patches.Circle((x1, y1), r, facecolor=color, edgecolor="none", zorder=zorder))
        return
    nx, ny = -dy / L * r, dx / L * r
    poly = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
    ax.add_patch(patches.Polygon(poly, closed=True, facecolor=color, edgecolor="none", alpha=0.92, zorder=zorder))
    ax.add_patch(patches.Circle((x1, y1), r, facecolor=color, edgecolor="none", alpha=0.92, zorder=zorder))
    ax.add_patch(patches.Circle((x2, y2), r, facecolor=color, edgecolor="none", alpha=0.92, zorder=zorder))


def draw_scene(ax, comps_rb, tracks, universal_pads, metrics_map, net_to_class, xlim, ylim, title="", show_labels=True):
    ax.set_facecolor("#0A0E14")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.grid(True, color="#1A222C", linewidth=0.45, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7.5)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    ax.set_title(title, color="#F5F7FA", fontsize=10.2, fontweight="bold", pad=8)

    ax.add_patch(patches.Rectangle((0, 0), 88.0, 58.0, facecolor="#121B24", edgecolor="#FFEB3B", linewidth=1.4, zorder=1))

    # 8858 Prohibited Areas
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 57.492), 88.0, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 5.0, facecolor="#B71C1C", alpha=0.16, edgecolor="#EF5350", ls="--", lw=0.8, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#090C10", edgecolor="#ECEFF1", lw=1.1, zorder=4))

    # Universal pads (dimmed gold so routed copper pops with high contrast!)
    for up in universal_pads:
        ux, uy = up["x_mm"], up["y_mm"]
        if not (xlim[0] - 2 <= ux <= xlim[1] + 2 and ylim[0] - 2 <= uy <= ylim[1] + 2):
            continue
        if up["kind"] == "smd_wing_top":
            w, h = up["pad_w_mm"], up["pad_h_mm"]
            ax.add_patch(patches.Rectangle((ux - w / 2, uy - h / 2), w, h, facecolor="#7E6928", edgecolor="none", alpha=0.55, zorder=3))
        else:
            ax.add_patch(patches.Circle((ux, uy), up["pad_w_mm"] / 2, facecolor="#7E6928", edgecolor="none", alpha=0.60, zorder=3))
            ax.add_patch(patches.Circle((ux, uy), up["drill_mm"] / 2, facecolor="#0A0E14", edgecolor="none", zorder=4))

    # Component outlines & pads
    for c in comps_rb:
        ref = c["ref"]
        bb = comp_world_bbox(metrics_map[ref], c["x_mm"], c["y_mm"], c["rot"])
        is_nt = bool(re.match(r"^(?:[A-Z]_)?NT\d+$", ref))
        ec = "#00E676" if is_nt else "#607D8B"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor="#19232D", edgecolor=ec, lw=1.1 if is_nt else 0.8,
                                       ls="--" if is_nt else "-", alpha=0.75, zorder=5))
        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#455A64") if net else "#37474F"
            sz = 0.72 if ref in ("CN0101", "J0201", "J0401") else 0.35
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0A0E14", lw=0.4, zorder=9))
            if ref in ("CN0101", "J0201", "J0401"):
                ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), 0.42, facecolor="#0A0E14", edgecolor="none", zorder=10))
        if show_labels:
            lx, ly = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            if xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]:
                if ref == "CN0101":
                    ax.text(lx, bb[3] + 0.5, "CN0101 (20P IDC)", color="#FFD54F", fontsize=7.5, fontweight="bold", ha="center", va="bottom", zorder=12)
                elif ref == "J0201":
                    ax.text(lx, bb[1] - 0.5, "J0201 (2x20P Breakout)", color="#FFD54F", fontsize=6.8, fontweight="bold", ha="center", va="top", zorder=12)
                elif ref == "J0401":
                    ax.text(lx, bb[1] - 0.5, "J0401 (3V3/GND Rail)", color="#FFCC80", fontsize=6.4, fontweight="bold", ha="center", va="top", zorder=12)
                else:
                    ax.text(lx, ly, ref, color="#69F0AE" if is_nt else "#FFFFFF", fontsize=5.8, fontweight="bold", ha="center", va="center", zorder=12)

    # Routed copper tracks at TRUE physical width!
    for t in tracks:
        nc = net_to_class.get(t["net"], "STD_SIG")
        col = CLASS_COLORS.get(nc, "#FFFFFF")
        draw_track_capsule(ax, t["x1_mm"], t["y1_mm"], t["x2_mm"], t["y2_mm"], t["w_mm"], col, zorder=8)


def main():
    b2 = json.loads(B2_PATH.read_text("utf-8"))
    pre = json.loads(PRE_REP.read_text("utf-8"))
    plan = json.loads(PLAN_PATH.read_text("utf-8"))
    metrics = json.loads(METRICS_PATH.read_text("utf-8"))
    rules = json.loads(RULES_PATH.read_text("utf-8"))

    metrics_map = {c["designator"]: c for c in metrics["components"]}
    comps_rb = pre["result"]["placedReadback"]
    tracks = b2["tracksExport"]
    universal_pads = plan["universal_pads"]
    net_to_class = {n: nc["name"] for nc in rules["net_classes"] for n in nc["nets"]}

    # 1. Full board high-contrast L1 view
    fig, ax = plt.subplots(figsize=(13.5, 9.0), dpi=180)
    fig.patch.set_facecolor("#0A0E14")
    draw_scene(ax, comps_rb, tracks, universal_pads, metrics_map, net_to_class,
               xlim=(-2, 90), ylim=(-2, 60.5),
               title=f"Gate 5 Routed Signal & Power (18/18 Non-GND Nets, 100% Top L1, 0 Vias, 0 L2 Cuts, Non-Conn DRC = 0)")
    handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=4.0, label="POWER_2A: VBUS (1.50 mm)"),
        Line2D([0], [0], color=CLASS_COLORS["COPLANAR_SIG"], lw=2.2, label="COPLANAR_SIG: P01_AIN, P02_EXTCLK (0.30 mm)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_LOGIC"], lw=2.8, label="POWER_LOGIC: LDO/3V3 (0.50 mm)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_BRANCH"], lw=2.0, label="POWER_BRANCH: VBUS_LED_5V (0.30 mm)"),
        Line2D([0], [0], color=CLASS_COLORS["STD_SIG"], lw=1.8, label="STD_SIG: P03..P11, LED_* (0.25 mm)"),
        patches.Patch(facecolor="#4CAF50", label="GND Pads (Reserved for G6 L2 Plane + L1 Coplanar Guards)"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.6)
    plt.tight_layout()
    out1 = ROOT / "5_route" / "route_full_l1.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 2. 2-panel high-mag zoom
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), dpi=180)
    fig.patch.set_facecolor("#0A0E14")
    draw_scene(ax1, comps_rb, tracks, universal_pads, metrics_map, net_to_class,
               xlim=(18.0, 71.0), ylim=(35.5, 55.5),
               title="Zoom 1: Zero-Crossing 1.27->2.54mm ADX-BUS v5.0 Harp (Pins 1/3/5/11/16 GND Slots Open)")
    draw_scene(ax2, comps_rb, tracks, universal_pads, metrics_map, net_to_class,
               xlim=(58.0, 78.0), ylim=(23.5, 44.5),
               title="Zoom 2: Smart Zone (NT0301/U0301/N_C0301..03/R0301/J0401 + NT0201/LED0201/LED0401)")
    plt.tight_layout()
    out2 = ROOT / "5_route" / "route_zoom_harp_smartzone.png"
    fig.savefig(out2, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote {out1}")
    print(f"Wrote {out2}")


if __name__ == "__main__":
    main()
