#!/usr/bin/env python3
"""
Phase 5 (5_route): High-Clarity Copper Route Visualizer (Top L1 + Bottom L2 + Vias + Fanout Regions)
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"

CLASS_COLORS = {
    "GND_PLANE":    "#4CAF50",
    "POWER_2A":     "#FF4444",
    "POWER_LOGIC":  "#FF9800",
    "USB_DIFF_FS":  "#E040FB",
    "ANALOG_SENSE": "#00E5FF",
    "HIGH_Z_PROT":  "#FFD600",
    "SIG_STD":      "#42A5F5",
}


def rot_pt(dx, dy, deg):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric, x, y, rot):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    if des == "CN301": minx, maxx, miny, maxy = -22.23, 22.23, -4.0, 4.0
    elif des == "J401": minx, maxx, miny, maxy = -4.47, 4.47, -4.98, 2.37
    elif des == "J101": minx, maxx, miny, maxy = -4.47, 4.47, -4.62, 2.18
    else: minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    cs = [rot_pt(minx, miny, rot), rot_pt(maxx, miny, rot), rot_pt(maxx, maxy, rot), rot_pt(minx, maxy, rot)]
    return (min(x+c[0] for c in cs), min(y+c[1] for c in cs), max(x+c[0] for c in cs), max(y+c[1] for c in cs))


def main():
    report_path = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / "5_route" / "p5_1_critical_report.json")
    out_png = Path(sys.argv[2]) if len(sys.argv) > 2 else (ROOT / "5_route" / "p5_1_critical_routes.png")

    rep = json.loads(report_path.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    metrics_map = {c["designator"]: c for c in metrics["components"]}
    adj_map = {a["ref"]: a for a in rep.get("smdAdjustments", [])}
    net_to_class = {n: nc["name"] for nc in rules["net_classes"] for n in nc["nets"]}

    fig, ax = plt.subplots(figsize=(14.5, 9.8), dpi=180, facecolor="#0D1117")
    ax.set_facecolor("#11161C")
    ax.set_aspect("equal")
    ax.set_xticks(range(0, 95, 5))
    ax.set_yticks(range(0, 65, 5))
    ax.set_xlim(-2.5, 90.5)
    ax.set_ylim(-3.5, 61.5)
    ax.grid(True, color="#1F2933", linewidth=0.5, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)

    drc = rep["drc"]
    usb = rep.get("usbDiffLength_mm", {})
    unrouted = drc.get("connErrorCount", drc.get("critUnroutedCount", drc.get("totalUnrouted", 0)))
    title = (
        f"ADX CORE-U v2 — Phase 5 ({rep.get('stage','P5')}) 45-deg Full Copper + Bottom GND Plane\n"
        f"Tracks: {len(rep['tracks'])} | Vias: {len(rep['vias'])} | "
        f"Live EasyEDA PCB DRC Errors: {drc['nonConnErrorCount'] + unrouted} "
        f"(Non-Conn: {drc['nonConnErrorCount']}, Unrouted: {unrouted})"
    )
    ax.set_title(title, color="#F5F7FA", fontsize=11, fontweight="bold", pad=8)

    # Board outline & keepouts
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 58.0, facecolor="#16202A", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))
    if rep.get("pourPolygon_mm"):
        ax.add_patch(patches.Polygon(rep["pourPolygon_mm"], closed=True, facecolor="#1B5E20", alpha=0.28, edgecolor="#4CAF50", lw=1.0, ls="-", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 3.1, 58.0, facecolor="#B71C1C", alpha=0.16, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((84.9, 0), 3.1, 58.0, facecolor="#B71C1C", alpha=0.16, edgecolor="none", zorder=2))
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 5.0, facecolor="#B71C1C", alpha=0.12, edgecolor="#EF5350", ls="--", lw=0.8, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#0B0F14", edgecolor="#ECEFF1", lw=1.2, zorder=4))

    # Fanout Rule Regions
    for name, (x1, y1, x2, y2) in [("U301_FANOUT", (39.35, 31.85, 44.65, 37.15)), ("J401_FANOUT", (22.60, 7.60, 25.40, 10.30))]:
        ax.add_patch(patches.Rectangle((x1, y1), x2-x1, y2-y1, facecolor="none", edgecolor="#80CBC4", ls=":", lw=0.9, alpha=0.8, zorder=3))

    # Draw components
    for p in plan["placements"]:
        ref = p["ref"]
        x, y, rot = p["x"], p["y"], p["rot"]
        if ref in adj_map:
            x, y, rot = adj_map[ref]["x"], adj_map[ref]["y"], adj_map[ref]["rot"]
        bb = comp_world_bbox(metrics_map[ref], x, y, rot)
        is_hard = p["lock"] == "hard"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2]-bb[0], bb[3]-bb[1],
                                       facecolor="#1E2933", edgecolor="#FFD54F" if is_hard else "#607D8B",
                                       lw=1.3 if is_hard else 0.7, alpha=0.8, zorder=4))
        lx, ly = (bb[0]+bb[2])/2.0, (bb[1]+bb[3])/2.0
        ax.text(lx, ly, ref, color="#FFD54F" if is_hard else "#B0BEC5", fontsize=6.0 if is_hard or ref.startswith("U") else 4.8,
                fontweight="bold" if is_hard or ref.startswith("U") else "normal", ha="center", va="center", zorder=14)

    # Draw Bottom L2 tracks (dashed cyan/blue tint) then Top L1 tracks (solid true-scaled width!)
    # Scale mm linewidth to Matplotlib points accurately (~7.2 pt per mm on 14.5in / 93mm plot)
    pts_per_mm = 7.4
    for layer in [2, 1]:
        for t in rep["tracks"]:
            if t["layer"] != layer:
                continue
            nc = net_to_class.get(t["net"], "SIG_STD")
            col = "#5C6BC0" if layer == 2 else CLASS_COLORS.get(nc, "#42A5F5")
            ls = "--" if layer == 2 else "-"
            lw = max(1.1, t["width_mm"] * pts_per_mm)
            ax.plot([t["x1"], t["x2"]], [t["y1"], t["y2"]], color=col, linewidth=lw, linestyle=ls,
                    solid_capstyle="round", alpha=0.88 if layer == 1 else 0.80, zorder=8 if layer == 2 else 10)

    # Draw Vias
    for v in rep["vias"]:
        ax.add_patch(patches.Circle((v["x"], v["y"]), v["od_mm"]/2.0, facecolor="#CFD8DC", edgecolor="#11161C", lw=0.5, zorder=12))
        ax.add_patch(patches.Circle((v["x"], v["y"]), v["drill_mm"]/2.0, facecolor="#0B0F14", edgecolor="none", zorder=13))

    legend_handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=4.5, label="POWER_2A Top (1.50-1.60mm 2A Trunk + 0.20mm Kelvin)"),
        Line2D([0], [0], color=CLASS_COLORS["USB_DIFF_FS"], lw=2.2, label="USB_DIFF_FS Top (0.25mm J401->U401->U402 Straight-Through)"),
        Line2D([0], [0], color=CLASS_COLORS["ANALOG_SENSE"], lw=2.2, label="ANALOG_SENSE Top (0.25mm, >=0.35mm Clearance)"),
        Line2D([0], [0], color=CLASS_COLORS["HIGH_Z_PROT"], lw=1.8, label="HIGH_Z_PROT Top (0.20mm Compact)"),
        Line2D([0], [0], color="#5C6BC0", lw=2.0, ls="--", label="Bottom L2 Short Jumpers (Minimal, Zero Split under Diff/Analog)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#CFD8DC", markeredgecolor="#0B0F14", markersize=6, lw=0, label="Through-Hole Vias"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0.0, -0.06), ncol=2,
              facecolor="#161B22", edgecolor="#30363D", labelcolor="#E6EDF3", fontsize=7.8)
    plt.tight_layout()
    fig.savefig(out_png, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Wrote {out_png}")


if __name__ == "__main__":
    main()
