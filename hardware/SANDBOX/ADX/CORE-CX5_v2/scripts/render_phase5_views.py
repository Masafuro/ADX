#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 5 (5_route): High-Contrast L1/L2 Routed Track & Zoom Visualizer (CORE-CX5_v2).

Outputs:
  1. 5_route/route_full_l1_l2.png     (Full 88x58mm, R=4.0mm, L1 solid + L2 dashed + 42 vias)
  2. 5_route/route_zoom_clusters.png  (2-panel zoom: USB/MCU/Switchbox & Power/SY6280/ME6211)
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
REP_PATH = ROOT / "5_route" / "all_routed_report.json"
PRE_REP = ROOT / "4_preplace" / "preplace_report.json"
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
    "STD_SIG":      "#4FC3F7",
}


def rot_pt(dx, dy, deg):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric, x, y, rot):
    bb = metric.get("bodyBboxLocal_mm") or metric["padBboxLocal_mm"]
    cs = [rot_pt(bb["minX"], bb["minY"], rot), rot_pt(bb["maxX"], bb["minY"], rot),
          rot_pt(bb["maxX"], bb["maxY"], rot), rot_pt(bb["minX"], bb["maxY"], rot)]
    return (min(x + c[0] for c in cs), min(y + c[1] for c in cs),
            max(x + c[0] for c in cs), max(y + c[1] for c in cs))


def outline_r4_pts(W=88.0, H=58.0, R=4.0, seg=20):
    pts = []
    for cx, cy, a0, a1 in [(W - R, R, -math.pi/2, 0), (W - R, H - R, 0, math.pi/2),
                           (R, H - R, math.pi/2, math.pi), (R, R, math.pi, 1.5*math.pi)]:
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * (i / seg)
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    return pts


def draw_track_capsule(ax, x1, y1, x2, y2, w_mm, color, layer=1, zorder=8):
    if layer == 2:
        ax.plot([x1, x2], [y1, y2], color=color, linewidth=max(0.8, w_mm * 3.8),
                linestyle=(0, (2.2, 1.4)), alpha=0.72, solid_capstyle="round", zorder=zorder - 2)
        return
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


def draw_scene(ax, comps_rb, tracks, vias, metrics_map, net_to_class, xlim, ylim, title=""):
    ax.set_facecolor("#0A0E14")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, color="#1A222C", linewidth=0.45, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7.5)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    ax.set_title(title, color="#F5F7FA", fontsize=10.2, fontweight="bold", pad=8)

    ax.add_patch(patches.Polygon(outline_r4_pts(), closed=True, facecolor="#121B24", edgecolor="#FFEB3B", lw=1.4, zorder=1))
    ax.add_patch(patches.Rectangle((0, 4.0), 3.0, 50.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 4.0), 3.0, 50.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 5.0, facecolor="#B71C1C", alpha=0.14, edgecolor="#EF5350", ls="--", lw=0.7, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#090C10", edgecolor="#ECEFF1", lw=1.1, zorder=4))

    # Components
    for c in comps_rb:
        ref = c["ref"]
        bb = comp_world_bbox(metrics_map[ref], c["x_mm"], c["y_mm"], c["rot"])
        is_nt = bool(re.match(r"^NT\d+$", ref))
        ec = "#00E676" if is_nt else "#546E7A"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor="#19232D", edgecolor=ec, lw=1.0 if is_nt else 0.75,
                                       ls="--" if is_nt else "-", alpha=0.78, zorder=5))
        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#455A64") if net else "#37474F"
            sz = 0.65 if ref in ("CN1001", "J1101") else 0.22
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0A0E14", lw=0.3, zorder=9))
        lx, ly = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        if xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]:
            if ref == "CN1001":
                ax.text(lx, bb[3] - 2.5, "CN1001 (C9144 Box Header)", color="#FFD54F", fontsize=7.2, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
            elif is_nt:
                ax.text(lx, ly, ref, color="#69F0AE", fontsize=4.6, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
            elif ref in ("U0701", "U0201", "U0401", "U0601", "J0101", "J0501", "J1101"):
                ax.text(lx, ly, ref, color="#FFFFFF", fontsize=5.8, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)

    # Routed tracks (L2 first dashed, L1 solid capsule on top)
    for t in sorted(tracks, key=lambda x: -x["layer"]):
        nc = net_to_class.get(t["net"], "STD_SIG")
        col = CLASS_COLORS.get(nc, "#FFFFFF")
        draw_track_capsule(ax, t["x1_mm"], t["y1_mm"], t["x2_mm"], t["y2_mm"], t["w_mm"], col, layer=t["layer"], zorder=8)

    # Vias
    for v in vias:
        ax.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), 0.30, facecolor="#ECEFF1", edgecolor="#0A0E14", lw=0.4, zorder=11))
        ax.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), 0.15, facecolor="#0A0E14", edgecolor="none", zorder=12))


def main():
    rep = json.loads(REP_PATH.read_text("utf-8"))
    pre = json.loads(PRE_REP.read_text("utf-8"))
    metrics = json.loads(METRICS_PATH.read_text("utf-8"))
    rules = json.loads(RULES_PATH.read_text("utf-8"))

    metrics_map = {c["designator"]: c for c in metrics["components"]}
    comps_rb = pre["result"]["placedReadback"]
    tracks = rep["tracksExport"]
    vias = rep["viasExport"]
    net_to_class = {n: nc["name"] for nc in rules["net_classes"] for n in nc["nets"]}

    fig, ax = plt.subplots(figsize=(13.5, 9.2), dpi=180)
    fig.patch.set_facecolor("#0A0E14")
    draw_scene(ax, comps_rb, tracks, vias, metrics_map, net_to_class,
               xlim=(-2, 90), ylim=(-2, 61),
               title=f"ADX CORE-CX5 v2 Gate 5 Complete: 39/39 Non-GND Nets | {len(tracks)} Tracks, {len(vias)} Vias | Non-GND Unrouted=0, Non-Conn DRC=0")
    handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=4.0, label="POWER_2A (1.20mm)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_1A_PIN"], lw=2.8, label="POWER_1A_PIN (0.70mm)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_IC_PIN"], lw=2.0, label="POWER_IC_PIN / 3V3 (0.40mm)"),
        Line2D([0], [0], color=CLASS_COLORS["USB_DIFF"], lw=2.2, label="USB_DIFF (0.20mm, <10mil skew)"),
        Line2D([0], [0], color=CLASS_COLORS["COPLANAR_SIG"], lw=1.8, label="COPLANAR_SIG (0.20mm, 0.30mm clr)"),
        Line2D([0], [0], color=CLASS_COLORS["STD_SIG"], lw=1.6, label="STD_SIG (0.20mm) — Solid=L1 / Dashed=L2"),
        Line2D([0], [0], marker="o", color="w", mfc="#ECEFF1", mec="#0A0E14", ms=6, ls="none", label="TH Via (0.60/0.30mm)"),
        patches.Patch(facecolor="#4CAF50", label="GND Pads (Reserved for G6/G7 Planes)"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=4,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.2)
    plt.tight_layout()
    out1 = ROOT / "5_route" / "route_full_l1_l2.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.8), dpi=180)
    fig.patch.set_facecolor("#0A0E14")
    draw_scene(ax1, comps_rb, tracks, vias, metrics_map, net_to_class,
               xlim=(25.0, 56.0), ylim=(12.0, 51.5),
               title="Zoom 1: USB_FS + Switchbox ADX-BUS v5.0 (L1 V / L2 H) + F-02 R0901")
    draw_scene(ax2, comps_rb, tracks, vias, metrics_map, net_to_class,
               xlim=(50.0, 77.0), ylim=(0.0, 39.0),
               title="Zoom 2: USB-POW -> NT0101/02 -> SY6280 (F-04) -> ME6211 (F-01)")
    plt.tight_layout()
    out2 = ROOT / "5_route" / "route_zoom_clusters.png"
    fig.savefig(out2, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote {out1}\nWrote {out2}")


if __name__ == "__main__":
    main()
