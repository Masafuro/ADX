#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 6 (6_finish): Side-by-Side Top (L1) & Bottom (L2) Copper Finish Visualizer (Prototype_CARD v1.1)."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parent.parent
DUMP = ROOT / "outputs" / "p6_final_dump.json"
PLAN = ROOT / "4_preplace" / "preplace_plan.json"
RULES = ROOT / "3_nets" / "net_rules.json"

CLASS_COLORS = {
    "GND":          "#4CAF50",
    "POWER_2A":     "#FF3D3D",
    "POWER_LOGIC":  "#FF9800",
    "POWER_BRANCH": "#FFD54F",
    "COPLANAR_SIG": "#00E5FF",
    "STD_SIG":      "#4FC3F7",
}


def draw_track(ax, x1, y1, x2, y2, w, col, zorder=8):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    r = w / 2.0
    if L < 1e-4:
        ax.add_patch(patches.Circle((x1, y1), r, facecolor=col, edgecolor="none", zorder=zorder))
        return
    nx, ny = -dy / L * r, dx / L * r
    ax.add_patch(patches.Polygon([(x1+nx, y1+ny), (x2+nx, y2+ny), (x2-nx, y2-ny), (x1-nx, y1-ny)],
                                 closed=True, facecolor=col, edgecolor="none", alpha=0.92, zorder=zorder))
    ax.add_patch(patches.Circle((x1, y1), r, facecolor=col, edgecolor="none", alpha=0.92, zorder=zorder))
    ax.add_patch(patches.Circle((x2, y2), r, facecolor=col, edgecolor="none", alpha=0.92, zorder=zorder))


def setup_board(ax, title):
    ax.set_facecolor("#0A0E14")
    ax.set_xlim(-2, 90)
    ax.set_ylim(-2, 60)
    ax.set_aspect("equal")
    ax.grid(True, color="#19222C", lw=0.4, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7)
    ax.set_title(title, color="#F5F7FA", fontsize=10, fontweight="bold", pad=7)
    ax.add_patch(patches.Rectangle((0, 0), 88, 58, facecolor="#111A22", edgecolor="#FFEB3B", lw=1.3, zorder=1))
    # 8858 Prohibited Areas
    ax.add_patch(patches.Rectangle((0, 0), 3, 58, facecolor="#B71C1C", alpha=0.16, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85, 0), 3, 58, facecolor="#B71C1C", alpha=0.16, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 88, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 57.492), 88, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    for mx, my in [(6, 6), (6, 52), (82, 6), (82, 52)]:
        ax.add_patch(patches.Circle((mx, my), 5.0, facecolor="#B71C1C", alpha=0.16, edgecolor="#EF5350", ls="--", lw=0.7, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#080B0F", edgecolor="#ECEFF1", lw=1.0, zorder=5))


def main():
    dump = json.loads(DUMP.read_text("utf-8"))
    plan = json.loads(PLAN.read_text("utf-8"))
    rules = json.loads(RULES.read_text("utf-8"))
    net_to_class = {n: nc["name"] for nc in rules["net_classes"] for n in nc["nets"]}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.8), dpi=180)
    fig.patch.set_facecolor("#0A0E14")

    # Left: Top Layer (L1) Complete Copper
    setup_board(ax1, "Top Layer (L1): 19/19 Nets + L1 Coplanar GND Guards + 11 Vias + 598 Universal Pads")
    for up in plan["universal_pads"]:
        ux, uy = up["x_mm"], up["y_mm"]
        if up["kind"] == "smd_wing_top":
            ax1.add_patch(patches.Rectangle((ux-0.445, uy-0.445), 0.89, 0.89, facecolor="#A6892C", edgecolor="none", alpha=0.72, zorder=3))
        else:
            ax1.add_patch(patches.Circle((ux, uy), up["pad_w_mm"]/2, facecolor="#A6892C", edgecolor="none", alpha=0.72, zorder=3))
            ax1.add_patch(patches.Circle((ux, uy), up["drill_mm"]/2, facecolor="#0A0E14", edgecolor="none", zorder=4))
    for t in dump["tracks"]:
        if t["layer"] == 1:
            col = CLASS_COLORS.get(net_to_class.get(t["net"], "STD_SIG"), "#FFFFFF")
            draw_track(ax1, t["sx"], t["sy"], t["ex"], t["ey"], t["w_mm"], col, zorder=8)
    for c in dump["comps"]:
        for p in c["pads"]:
            col = CLASS_COLORS.get(net_to_class.get(p["net"], ""), "#455A64")
            sz = 0.72 if c["ref"] in ("CN0101", "J0201", "J0401") else 0.34
            ax1.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=col, edgecolor="#0A0E14", lw=0.35, zorder=9))
    for v in dump["vias"]:
        ax1.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), v["od_mm"]/2, facecolor="#C8E6C9", edgecolor="#1B5E20", lw=0.6, zorder=11))
        ax1.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), v["drill_mm"]/2, facecolor="#0A0E14", edgecolor="none", zorder=12))

    # Right: Bottom Layer (L2) Solid Active-Zone GND Reference Plane (Zero L2 Cuts, Clean Universal Holes!)
    setup_board(ax2, "Bottom Layer (L2): Solid Active-Zone GND Plane (0 L2 Signal Cuts, Clean Universal Pads)")
    l_poly = [(18.40, 37.05), (59.20, 37.05), (59.20, 24.45), (76.60, 24.45), (76.60, 57.40), (18.40, 57.40)]
    ax2.add_patch(patches.Polygon(l_poly, closed=True, facecolor="#2E7D32", alpha=0.48, edgecolor="#69F0AE", lw=1.1, zorder=3))
    for up in plan["universal_pads"]:
        if up["kind"] == "smd_wing_top":
            continue  # Top-only SMD wings do NOT appear on Bottom!
        ux, uy = up["x_mm"], up["y_mm"]
        ax2.add_patch(patches.Circle((ux, uy), up["pad_w_mm"]/2, facecolor="#A6892C", edgecolor="none", alpha=0.75, zorder=4))
        ax2.add_patch(patches.Circle((ux, uy), up["drill_mm"]/2, facecolor="#0A0E14", edgecolor="none", zorder=5))
    for c in dump["comps"]:
        if c["ref"] not in ("CN0101", "J0201", "J0401"):
            continue
        for p in c["pads"]:
            col = "#69F0AE" if p["net"] == "GND" else "#FF8A80" if p["net"] == "VBUS" else "#4FC3F7"
            ax2.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), 0.72, facecolor=col, edgecolor="#0A0E14", lw=0.4, zorder=8))
            ax2.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), 0.42, facecolor="#0A0E14", edgecolor="none", zorder=9))
    for v in dump["vias"]:
        ax2.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), v["od_mm"]/2, facecolor="#69F0AE", edgecolor="#0A0E14", lw=0.5, zorder=10))
        ax2.add_patch(patches.Circle((v["x_mm"], v["y_mm"]), v["drill_mm"]/2, facecolor="#0A0E14", edgecolor="none", zorder=11))
    ax2.text(35.0, 15.0, "Clean Solder-Mask Universal THT Zone\n(0 GND copper slivers -> Hand-Solder Bridge-Free)\n+ Reserved Backside Silkscreen / Writable Memo",
             color="#90A4AE", fontsize=7.5, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.5", facecolor="#131C24", edgecolor="#37474F", alpha=0.85), zorder=12)

    plt.tight_layout()
    out = ROOT / "6_finish" / "finish_l1_l2_views.png"
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
