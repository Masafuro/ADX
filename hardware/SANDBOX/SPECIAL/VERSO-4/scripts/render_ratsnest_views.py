#!/usr/bin/env python3
"""
Gate 4 (4_preplace): High-Clarity Ratsnest & Floorplan Visualizer (VERSO-4 — 288 Footprints / 16 NetClasses)

Reads live EasyEDA readback pad coordinates from 4_preplace/preplace_report.json,
footprint envelopes from 4_preplace/footprint_metrics.json, and Gate 3 NetClass
colors from 3_nets/net_rules.json.

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png  (214 non-GND nets colored MST ratsnest, 5mm ISO barrier, 10 NT*/K_NT* highlighted)
  2. 4_preplace/preplace_zoom_blocks.png   (4 zoomed critical blocks: HOST+ISO Barrier / HV AFE+Relays / MCU+Dual-ADC+AWG / 4A Shunt+Kelvin+LA)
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
    "GND_ISO":        "#2E7D32",
    "GND_OTG":        "#689F38",
    "SHUNT_4A":       "#FF1744",
    "SHUNT_MID_4A":   "#FF5252",
    "HV_60V_AFE":     "#FF6D00",
    "USB_DIFF_90R":   "#E040FB",
    "XTAL_12M":       "#00E676",
    "KELVIN_SENSE":   "#00E5FF",
    "AFE_AWG_ANALOG": "#FFD600",
    "POWER_5V_TRUNK": "#FF9100",
    "POWER_OTG_IN":   "#FFAB40",
    "POWER_ISO_BUS":  "#FFCA28",
    "POWER_ANA_3V3":  "#FFF176",
    "POWER_FINE_MCU": "#FFE082",
    "HS_ADC_DAC_LA":  "#40C4FF",
    "CTRL_RELAY_STD": "#78909C",
}
CLASS_WIDTHS = {
    "SHUNT_4A":       2.4,
    "SHUNT_MID_4A":   2.2,
    "HV_60V_AFE":     1.7,
    "USB_DIFF_90R":   1.8,
    "XTAL_12M":       1.7,
    "KELVIN_SENSE":   1.6,
    "AFE_AWG_ANALOG": 1.3,
    "POWER_5V_TRUNK": 1.6,
    "POWER_OTG_IN":   1.5,
    "POWER_ISO_BUS":  1.3,
    "POWER_ANA_3V3":  1.3,
    "POWER_FINE_MCU": 1.0,
    "HS_ADC_DAC_LA":  0.95,
    "CTRL_RELAY_STD": 0.75,
}

BODY_OVERRIDES = {
    "J0101":  (-4.9,  4.9, -4.4,  3.1),
    "PS0501": (-10.0, 10.0, -3.5, 3.5),
    "U0401":  (-5.2,  5.2, -6.0,  6.0),
    "CN3901": (-16.6, 16.6, -11.4, 4.5),
    "BZ2001": (-6.3,  6.3, -6.1,  6.1),
    "F3301":  (-10.8, 10.8, -2.1, 2.1),
    "K2101":  (-5.1,  5.1, -4.5,  4.5),
    "K2201":  (-5.1,  5.1, -4.5,  4.5),
    "K2301":  (-5.1,  5.1, -4.5,  4.5),
    "K2401":  (-5.1,  5.1, -4.5,  4.5),
    "K3501":  (-5.1,  5.1, -4.5,  4.5),
    "SW1301": (-3.6,  3.6, -2.7,  2.7),
    "U1101":  (-5.4,  5.4, -5.4,  5.4),
    "U3101":  (-5.2,  5.2, -4.6,  4.6),
    "U3201":  (-5.2,  5.2, -4.6,  4.6),
    "U3601":  (-5.0,  5.0, -3.9,  3.9),
    "U3301":  (-3.5,  3.5, -3.9,  3.9),
    "U4001":  (-4.1,  4.1, -4.0,  4.0),
    "U1401":  (-5.1,  5.1, -3.3,  3.3),
    "U1501":  (-5.1,  5.1, -3.3,  3.3),
    "U2701":  (-2.3,  2.3, -4.6,  4.6),
    "R3301":  (-3.8,  3.8, -1.8,  1.8),
    "D3301":  (-3.1,  3.1, -2.0,  2.0),
    "D3302":  (-3.1,  3.1, -2.0,  2.0),
}

def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))

def comp_world_bbox(metric: dict, x: float, y: float, rot: float):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    if des in BODY_OVERRIDES:
        ox1, ox2, oy1, oy2 = BODY_OVERRIDES[des]
        minx, maxx = min(minx, ox1), max(maxx, ox2)
        miny, maxy = min(miny, oy1), max(maxy, oy2)
    pts = [rot_pt(minx, miny, rot), rot_pt(maxx, miny, rot), rot_pt(maxx, maxy, rot), rot_pt(minx, maxy, rot)]
    xs = [x + p[0] for p in pts]
    ys = [y + p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))

def mst_edges(pts):
    n = len(pts)
    if n < 2:
        return []
    vis = [False] * n
    vis[0] = True
    edges = []
    for _ in range(n - 1):
        bd = 1e18
        bp = None
        for i in range(n):
            if not vis[i]: continue
            for j in range(n):
                if vis[j]: continue
                d = math.hypot(pts[i][0]-pts[j][0], pts[i][1]-pts[j][1])
                if d < bd:
                    bd, bp = d, (i, j, d)
        if bp is None: break
        i, j, d = bp
        vis[j] = True
        edges.append((pts[i], pts[j], d))
    return edges

def draw_scene(ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net, xlim, ylim, title="", label_all=False):
    ax.set_facecolor("#0E1318")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.grid(True, color="#1D2731", linewidth=0.45, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    if title:
        ax.set_title(title, color="#F5F7FA", fontsize=10, fontweight="bold", pad=7)

    # Board outline 92 x 100 mm
    ax.add_patch(patches.Rectangle((0, 0), 92.0, 100.0, facecolor="#151E26", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # 5.0 mm Galvanic Isolation Barrier Y=[15.5, 20.5]
    ax.add_patch(patches.Rectangle((0, 15.5), 92.0, 5.0, facecolor="#D50000", alpha=0.22, edgecolor="#FF5252", linestyle="--", linewidth=1.2, zorder=2))
    if xlim[0] <= 36 <= xlim[1] and ylim[0] <= 18.0 <= ylim[1]:
        ax.text(35.0, 18.0, "5.0mm GALVANIC ISOLATION BARRIER (2.5kV/3kV)", color="#FF8A80", fontsize=7.5, fontweight="bold", ha="center", va="center", zorder=3)

    # 4x M2.5 Mounting Holes + R=3.2mm keepout
    for name, mx, my in [("MH1", 4.0, 4.0), ("MH2", 88.0, 4.0), ("MH3", 4.0, 96.0), ("MH4", 88.0, 96.0)]:
        ax.add_patch(patches.Circle((mx, my), 3.2, facecolor="#B71C1C", alpha=0.22, edgecolor="#EF5350", linestyle=":", linewidth=0.9, zorder=2))
        ax.add_patch(patches.Circle((mx, my), 1.35, facecolor="#0E1318", edgecolor="#CFD8DC", linewidth=1.0, zorder=3))

    # Draw components
    for cr in comps_rb:
        ref = cr["ref"]
        m = metrics_map[ref]
        x1, y1, x2, y2 = comp_world_bbox(m, cr["x_mm"], cr["y_mm"], cr["rot"])
        if x2 < xlim[0] or x1 > xlim[1] or y2 < ylim[0] or y1 > ylim[1]:
            continue
        is_nt = bool(re.match(r"^(?:[A-Z]_)?NT\d+$", ref))
        is_iso = ref in ("PS0501", "U0401")
        is_major = (x2 - x1) >= 3.2 or (y2 - y1) >= 3.2 or ref.startswith(("J", "U", "K", "F", "CN", "BZ", "SW", "Y"))
        if is_nt:
            fc, ec, lw, z = "#00BFA5", "#64FFDA", 1.3, 6
        elif is_iso:
            fc, ec, lw, z = "#4A148C", "#EA80FC", 1.5, 5
        elif is_major:
            fc, ec, lw, z = "#263238", "#90A4AE", 1.0, 4
        else:
            fc, ec, lw, z = "#1E293B", "#546E7A", 0.65, 3
        ax.add_patch(patches.Rectangle((x1, y1), x2 - x1, y2 - y1, facecolor=fc, edgecolor=ec, linewidth=lw, alpha=0.88, zorder=z))
        # Draw pads
        for p in cr["pads"]:
            ax.plot(p["x_mm"], p["y_mm"], ".", color="#CFD8DC", markersize=2.2 if label_all else 1.2, zorder=z + 1)
        if label_all or is_major or is_nt:
            fs = 5.4 if not label_all else 6.0
            if ref in ("U1101", "PS0501", "U0401", "CN3901", "BZ2001", "J0101", "F3301"):
                fs = 7.0
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, ref, color="#FFFFFF" if (is_major or is_nt) else "#B0BEC5",
                    fontsize=fs, fontweight="bold" if (is_major or is_nt) else "normal",
                    ha="center", va="center", clip_on=True, zorder=z + 2)

    # Draw non-GND ratsnest MST edges (low priority underneath, high priority on top!)
    order = [
        "CTRL_RELAY_STD", "HS_ADC_DAC_LA", "POWER_FINE_MCU", "POWER_ISO_BUS",
        "POWER_ANA_3V3", "POWER_OTG_IN", "POWER_5V_TRUNK", "AFE_AWG_ANALOG",
        "KELVIN_SENSE", "XTAL_12M", "USB_DIFF_90R", "HV_60V_AFE", "SHUNT_MID_4A", "SHUNT_4A"
    ]
    rank = {c: i for i, c in enumerate(order)}
    items = []
    for net, edges in mst_by_net.items():
        if net in ("GND_ISO", "GND_OTG"):
            continue
        cls = net_to_class.get(net, "CTRL_RELAY_STD")
        items.append((rank.get(cls, 0), cls, net, edges))
    items.sort(key=lambda t: t[0])

    for r_i, cls, net, edges in items:
        col = CLASS_COLORS.get(cls, "#90A4AE")
        lw = CLASS_WIDTHS.get(cls, 0.9)
        alpha = 0.82 if r_i >= 7 else 0.48
        for p1, p2, _ in edges:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=lw, alpha=alpha, zorder=8 + r_i * 0.1)

def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    comps_rb = report["result"]["placedReadback"]
    metrics_map = {c["designator"]: c for c in metrics["components"]}
    plan_map = {p["ref"]: p for p in plan["placements"]}
    net_to_class = {}
    for nc in rules["net_classes"]:
        for nn in nc["nets"]:
            net_to_class[nn] = nc["name"]

    pads_by_net = defaultdict(list)
    for cr in comps_rb:
        for p in cr["pads"]:
            if p["net"]:
                pads_by_net[p["net"]].append((p["x_mm"], p["y_mm"]))
    mst_by_net = {net: mst_edges(pts) for net, pts in pads_by_net.items()}

    # 1. Full board high-contrast ratsnest view
    fig, ax = plt.subplots(figsize=(11.5, 12.2), dpi=180)
    fig.patch.set_facecolor("#0E1318")
    draw_scene(ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net, (-2, 96), (-2, 102),
               title="VERSO-4 Gate 4 Pre-Place (Option A: 92x100mm) — 288 Footprints / 214 Non-GND Nets MST (4-Layer, 5.0mm ISO Barrier)")
    handles = [
        Line2D([0], [0], color=CLASS_COLORS[k], lw=2.5, label=k)
        for k in ["SHUNT_4A", "HV_60V_AFE", "USB_DIFF_90R", "XTAL_12M", "KELVIN_SENSE",
                  "AFE_AWG_ANALOG", "POWER_5V_TRUNK", "POWER_ISO_BUS", "HS_ADC_DAC_LA", "CTRL_RELAY_STD"]
    ]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1.0), facecolor="#151E26",
              edgecolor="#455A64", labelcolor="#ECEFF1", fontsize=7.5, title="NetClass", title_fontsize=8)
    plt.tight_layout()
    out1 = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out1}")

    # 2. 4-Quadrant Zoomed Block Inspection View
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 15.0), dpi=170)
    fig.patch.set_facecolor("#0E1318")
    draw_scene(axes[0, 0], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
               (0, 62), (62, 100), title="Block 1: Top Banana Pads + HV Relays + CH1/CH2 AFE", label_all=True)
    draw_scene(axes[0, 1], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
               (54, 92), (56, 100), title="Block 2: 4A DMM Shunt + Kelvin (K_NT3301..04) + ADS131M04 + AWG", label_all=True)
    draw_scene(axes[1, 0], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
               (0, 68), (0, 38), title="Block 3: HOST_OTG + 5.0mm ISO Barrier (PS0501 / U0401) + ISO Power", label_all=True)
    draw_scene(axes[1, 1], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
               (18, 92), (20, 62), title="Block 4: RP2354B MCU + Dual MS9280 ADCs + LA Buffer + R3901..08 + 20P RA", label_all=True)
    plt.tight_layout()
    out2 = ROOT / "4_preplace" / "preplace_zoom_blocks.png"
    fig.savefig(out2, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out2}")

if __name__ == "__main__":
    main()
