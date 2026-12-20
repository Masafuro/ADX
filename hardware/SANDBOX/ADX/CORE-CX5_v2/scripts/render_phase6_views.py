#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 6 (6_finish): High-Contrast Full Board + Thermal Vias Zoom PNG (CORE-CX5_v2)."""
import json, math, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
REP = json.loads((ROOT / "6_finish/finish_report.json").read_text())
PRE = json.loads((ROOT / "4_preplace/preplace_report.json").read_text())
METRICS = json.loads((ROOT / "4_preplace/footprint_metrics.json").read_text())
RULES = json.loads((ROOT / "3_nets/net_rules.json").read_text())

metrics_map = {c["designator"]: c for c in METRICS["components"]}
comps_rb = PRE["result"]["placedReadback"]
tracks = REP["tracksExport"]
vias = REP["viasExport"]
net_to_class = {n: nc["name"] for nc in RULES["net_classes"] for n in nc["nets"]}

COLORS = {
    "GND": "#4CAF50", "POWER_2A": "#FF3D3D", "POWER_1A_PIN": "#FF6E40",
    "POWER_IC_PIN": "#FF9100", "POWER_LOGIC": "#FFC400", "MCU_VDD_FINE": "#FFD740",
    "USB_DIFF": "#E040FB", "COPLANAR_SIG": "#00E5FF", "STD_SIG": "#4FC3F7",
}

def rot_pt(dx, dy, deg):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))

def outline_r4(W=88.0, H=58.0, R=4.0, seg=20):
    pts = []
    for cx, cy, a0, a1 in [(W-R, R, -math.pi/2, 0), (W-R, H-R, 0, math.pi/2),
                           (R, H-R, math.pi/2, math.pi), (R, R, math.pi, 1.5*math.pi)]:
        for i in range(seg+1):
            a = a0 + (a1-a0)*(i/seg)
            pts.append((cx + R*math.cos(a), cy + R*math.sin(a)))
    return pts

def draw_scene(ax, xlim, ylim, title):
    ax.set_facecolor("#0A0E14")
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal", adjustable="box")
    ax.grid(True, color="#1A222C", lw=0.45, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7.2)
    ax.set_title(title, color="#F5F7FA", fontsize=9.8, fontweight="bold", pad=7)

    # Substrate & Bottom L2 solid GND plane
    ax.add_patch(patches.Polygon(outline_r4(), closed=True, facecolor="#101820", edgecolor="#FFEB3B", lw=1.4, zorder=1))
    l2_pts = [(11.2,0.6),(76.8,0.6),(76.8,11.2),(84.9,11.2),(84.9,46.8),(76.8,46.8),(76.8,57.4),(11.2,57.4),(11.2,46.8),(3.1,46.8),(3.1,11.2),(11.2,11.2)]
    ax.add_patch(patches.Polygon(l2_pts, closed=True, facecolor="#1B5E20", alpha=0.38, edgecolor="#4CAF50", lw=0.8, zorder=2))
    for mx, my in [(6,6),(6,52),(82,6),(82,52)]:
        ax.add_patch(patches.Circle((mx,my), 1.65, facecolor="#090C10", edgecolor="#ECEFF1", lw=1.0, zorder=4))

    for c in comps_rb:
        ref = c["ref"]
        bb = metrics_map[ref].get("bodyBboxLocal_mm") or metrics_map[ref]["padBboxLocal_mm"]
        cs = [rot_pt(bb["minX"],bb["minY"],c["rot"]), rot_pt(bb["maxX"],bb["minY"],c["rot"]),
              rot_pt(bb["maxX"],bb["maxY"],c["rot"]), rot_pt(bb["minX"],bb["maxY"],c["rot"])]
        x0,y0,x1,y1 = min(c["x_mm"]+p[0] for p in cs), min(c["y_mm"]+p[1] for p in cs), max(c["x_mm"]+p[0] for p in cs), max(c["y_mm"]+p[1] for p in cs)
        is_nt = bool(re.match(r"^NT\d+$", ref))
        ax.add_patch(patches.Rectangle((x0,y0), x1-x0, y1-y0, facecolor="#18222C", edgecolor="#00E676" if is_nt else "#607D8B", lw=0.9 if is_nt else 0.7, ls="--" if is_nt else "-", alpha=0.75, zorder=4))
        for p in c["pads"]:
            col = COLORS.get(net_to_class.get(p["net"], ""), "#455A64") if p["net"] else "#37474F"
            ax.add_patch(patches.Circle((p["x_mm"],p["y_mm"]), 0.62 if ref in ("CN1001","J1101") else 0.20, facecolor=col, edgecolor="#0A0E14", lw=0.25, zorder=8))
        lx, ly = (x0+x1)/2, (y0+y1)/2
        if xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1] and ref in ("CN1001","U0701","U0201","U0401","U0601","J0101","J0501","J1101"):
            ax.text(lx, ly + (1.5 if ref=="CN1001" else 0), ref, color="#FFFFFF", fontsize=6.0, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)

    for t in sorted(tracks, key=lambda x: -x["layer"]):
        col = COLORS.get(net_to_class.get(t["net"], "STD_SIG"), "#FFFFFF")
        if t["layer"] == 2:
            ax.plot([t["x1_mm"],t["x2_mm"]], [t["y1_mm"],t["y2_mm"]], color=col, lw=max(0.7, t["w_mm"]*3.2), ls=(0,(2,1.4)), alpha=0.68, zorder=6)
        else:
            ax.plot([t["x1_mm"],t["x2_mm"]], [t["y1_mm"],t["y2_mm"]], color=col, lw=max(0.9, t["w_mm"]*3.5), alpha=0.92, solid_capstyle="round", zorder=7)
    for v in vias:
        is_gnd = v["net"] == "GND"
        ax.add_patch(patches.Circle((v["x_mm"],v["y_mm"]), 0.30, facecolor="#69F0AE" if is_gnd else "#ECEFF1", edgecolor="#0A0E14", lw=0.35, zorder=10))
        ax.add_patch(patches.Circle((v["x_mm"],v["y_mm"]), 0.14, facecolor="#0A0E14", edgecolor="none", zorder=11))

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16.5, 6.2), dpi=170, gridspec_kw={"width_ratios": [1.8, 1, 1]})
fig.patch.set_facecolor("#0A0E14")
draw_scene(ax1, (-2, 90), (-2, 60), "Gate 6 Full: L2 Solid GND + 40/40 Nets | Total DRC = 0")
draw_scene(ax2, (33.5, 43.0), (20.5, 29.5), "Zoom: U0701 EPAD 4x Thermal Vias")
draw_scene(ax3, (61.5, 73.5), (14.5, 24.5), "Zoom: U0201 SY6280 3x Thermal Vias (F-04)")
handles = [
    patches.Patch(facecolor="#1B5E20", edgecolor="#4CAF50", label="Bottom L2 Solid GND Reference Plane"),
    Line2D([0],[0], marker="o", color="w", mfc="#69F0AE", mec="#0A0E14", ms=6, ls="none", label="GND Via (32x incl. EPAD 4x, SY6280 3x)"),
    Line2D([0],[0], marker="o", color="w", mfc="#ECEFF1", mec="#0A0E14", ms=6, ls="none", label="Signal Via (42x, 0.60/0.30mm)"),
    Line2D([0],[0], color="#FF3D3D", lw=3.0, label="POWER_2A (1.20mm)"),
    Line2D([0],[0], color="#E040FB", lw=2.0, label="USB_DIFF (0.20mm)"),
    Line2D([0],[0], color="#00E5FF", lw=1.8, label="COPLANAR_SIG"),
]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=3, facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.5)
plt.tight_layout()
out = ROOT / "6_finish/g6_full_and_thermal.png"
fig.savefig(out, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close(fig)
print(f"Wrote {out}")
