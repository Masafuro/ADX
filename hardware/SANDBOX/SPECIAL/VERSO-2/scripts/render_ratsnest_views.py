#!/usr/bin/env python3
"""
Gate 4 (4_preplace): High-Clarity Ratsnest & Floorplan Visualizer (VERSO-2 — 127 Footprints / 16 NetClasses)

Reads live EasyEDA readback pad coordinates from 4_preplace/preplace_report.json,
footprint envelopes from 4_preplace/footprint_metrics.json, and Gate 3 NetClass
colors from 3_nets/net_rules.json.

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png  (71 non-GND nets colored MST ratsnest, 6mm ISO barrier, 3 NT* highlighted)
  2. 4_preplace/preplace_zoom_blocks.png   (4 zoomed critical blocks: Top HV/AFE / ADS131M04+AFE / RP2354A+XTAL+UX / HOST+6mm ISO+Power)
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
    "ANA_HV_60V":     "#FF1744",
    "USB_DIFF_HOST":  "#E040FB",
    "USB_DIFF_ISO":   "#EA80FC",
    "XTAL_12M":       "#00E676",
    "ANA_HI_Z":       "#00E5FF",
    "PWR_5V_HOST":    "#FF5252",
    "PWR_VBUS_HOST":  "#FF8A80",
    "PWR_5V_ISO":     "#FF6D00",
    "PWR_3V3_DIG":    "#FFA726",
    "PWR_3V3_ANA":    "#FFD600",
    "PWR_MCU_FIN":    "#FFAB91",
    "SPI_ADC":        "#40C4FF",
    "STD_SIG_HOST":   "#90A4AE",
    "STD_SIG_ISO":    "#78909C",
}
CLASS_WIDTHS = {
    "ANA_HV_60V":     2.2,
    "USB_DIFF_HOST":  1.8,
    "USB_DIFF_ISO":   1.8,
    "XTAL_12M":       1.8,
    "ANA_HI_Z":       1.5,
    "PWR_5V_HOST":    1.5,
    "PWR_VBUS_HOST":  1.4,
    "PWR_5V_ISO":     1.5,
    "PWR_3V3_DIG":    1.3,
    "PWR_3V3_ANA":    1.4,
    "PWR_MCU_FIN":    1.1,
    "SPI_ADC":        1.1,
    "STD_SIG_HOST":   0.85,
    "STD_SIG_ISO":    0.85,
}

BODY_OVERRIDES = {
    "J0101":  (-4.9,  4.9, -4.4,  3.1),
    "PS0501": (-6.0,  6.0, -4.8,  4.8),
    "U0401":  (-5.2,  5.2, -6.0,  6.0),
    "D0501":  (-3.2,  3.2, -1.5,  1.5),
    "U0801":  (-4.2,  4.2, -4.2,  4.2),
    "L0801":  (-1.8,  1.8, -1.5,  1.5),
    "Y0901":  (-2.0,  2.0, -1.6,  1.6),
    "BZ0801": (-6.3,  6.3, -6.1,  6.1),
    "SW1001": (-3.6,  3.6, -2.7,  2.7),
    "U1101":  (-3.5,  3.5, -3.9,  3.9),
    "J1201":  (-5.3,  5.3, -4.2,  4.2),
    "D1202":  (-3.6,  3.6, -2.0,  2.0),
    "U1401":  (-2.3,  2.3, -4.6,  4.6),
    "R1401":  (-3.8,  3.8, -1.8,  1.8),
    "R1402":  (-3.8,  3.8, -1.8,  1.8),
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

def draw_scene(ax, comps_rb, metrics_map, plan, net_to_class, mst_by_net, xlim, ylim, title="", label_all=False):
    bw = plan["mechanical"]["width_mm"]
    bh = plan["mechanical"]["height_mm"]
    iso = plan["mechanical"]["isolation_barrier"]

    ax.set_facecolor("#0E1318")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.grid(True, color="#1D2731", linewidth=0.45, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    if title:
        ax.set_title(title, color="#F5F7FA", fontsize=9.5, fontweight="bold", pad=7)

    # Board outline 64 x 110 mm
    ax.add_patch(patches.Rectangle((0, 0), bw, bh, facecolor="#151E26", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # Notched 6.0 mm Galvanic Isolation Barrier
    for ir in iso.get("prohibit_rects", []):
        ax.add_patch(patches.Rectangle(
            (ir["x1_mm"], ir["y1_mm"]), ir["x2_mm"] - ir["x1_mm"], ir["y2_mm"] - ir["y1_mm"],
            facecolor="#D50000", alpha=0.25, edgecolor="#FF5252", linestyle="--", linewidth=1.1, zorder=2
        ))
    iso_mid_y = (iso["y1_mm"] + iso["y2_mm"]) / 2.0
    if xlim[0] <= 46 <= xlim[1] and ylim[0] <= iso_mid_y <= ylim[1]:
        ax.text(50.5, iso_mid_y, "6.0mm ISO BARRIER", color="#FF8A80", fontsize=7.5, fontweight="bold", ha="center", va="center", zorder=3)

    # 4x M2.5 Mounting Holes + R=3.2mm keepout
    for mh in plan["mechanical"]["m25_mounting_holes"]:
        mx, my = mh["x_mm"], mh["y_mm"]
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
        is_major = (x2 - x1) >= 3.2 or (y2 - y1) >= 3.2 or ref.startswith(("J", "U", "BZ", "SW", "Y", "D05", "D1202"))
        if is_nt:
            fc, ec, lw, z = "#00BFA5", "#64FFDA", 1.3, 6
        elif is_iso:
            fc, ec, lw, z = "#4A148C", "#EA80FC", 1.5, 5
        elif is_major:
            fc, ec, lw, z = "#263238", "#90A4AE", 1.0, 4
        else:
            fc, ec, lw, z = "#1E293B", "#546E7A", 0.65, 3
        ax.add_patch(patches.Rectangle((x1, y1), x2 - x1, y2 - y1, facecolor=fc, edgecolor=ec, linewidth=lw, alpha=0.88, zorder=z))
        for p in cr["pads"]:
            ax.plot(p["x_mm"], p["y_mm"], ".", color="#CFD8DC", markersize=2.4 if label_all else 1.4, zorder=z + 1)
        if label_all or is_major or is_nt:
            fs = 5.8 if not label_all else 6.2
            if ref in ("U0801", "U1101", "PS0501", "U0401", "BZ0801", "J0101", "J1201"):
                fs = 7.2
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, ref, color="#FFFFFF" if (is_major or is_nt) else "#B0BEC5",
                    fontsize=fs, fontweight="bold" if (is_major or is_nt) else "normal",
                    ha="center", va="center", clip_on=True, zorder=z + 2)

    # Draw non-GND ratsnest MST edges
    order = [
        "STD_SIG_ISO", "STD_SIG_HOST", "SPI_ADC", "PWR_MCU_FIN",
        "PWR_3V3_DIG", "PWR_3V3_ANA", "PWR_5V_ISO", "PWR_VBUS_HOST", "PWR_5V_HOST",
        "ANA_HI_Z", "XTAL_12M", "USB_DIFF_ISO", "USB_DIFF_HOST", "ANA_HV_60V"
    ]
    rank = {c: i for i, c in enumerate(order)}
    items = []
    for net, edges in mst_by_net.items():
        if net in ("GND_ISO", "GND_OTG"):
            continue
        cls = net_to_class.get(net, "STD_SIG_ISO")
        items.append((rank.get(cls, 0), cls, net, edges))
    items.sort(key=lambda t: t[0])

    for r_i, cls, net, edges in items:
        col = CLASS_COLORS.get(cls, "#90A4AE")
        lw = CLASS_WIDTHS.get(cls, 0.9)
        alpha = 0.88 if r_i >= 9 else 0.55
        for p1, p2, _ in edges:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=lw, alpha=alpha, zorder=8 + r_i * 0.1)

def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    comps_rb = report["result"]["placedReadback"]
    metrics_map = {c["designator"]: c for c in metrics["components"]}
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
    fig, ax = plt.subplots(figsize=(8.6, 13.0), dpi=180)
    fig.patch.set_facecolor("#0E1318")
    draw_scene(ax, comps_rb, metrics_map, plan, net_to_class, mst_by_net, (-2, 66), (-2, 112),
               title="VERSO-2 Gate 4 Pre-Place (64x110mm, 4L) — 127 Footprints / 71 Non-GND Nets MST")
    handles = [
        Line2D([0], [0], color=CLASS_COLORS[k], lw=2.5, label=k)
        for k in ["ANA_HV_60V", "USB_DIFF_HOST", "USB_DIFF_ISO", "XTAL_12M", "ANA_HI_Z",
                  "PWR_5V_HOST", "PWR_5V_ISO", "PWR_3V3_DIG", "PWR_3V3_ANA", "PWR_MCU_FIN", "SPI_ADC", "STD_SIG_ISO"]
    ]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.02, 1.0), facecolor="#151E26",
              edgecolor="#455A64", labelcolor="#ECEFF1", fontsize=7.5, title="NetClass", title_fontsize=8)
    plt.tight_layout()
    out1 = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out1}")

    # 2. 4-Quadrant Zoomed Block Inspection View
    fig, axes = plt.subplots(2, 2, figsize=(14.5, 14.0), dpi=170)
    fig.patch.set_facecolor("#0E1318")
    draw_scene(axes[0, 0], comps_rb, metrics_map, plan, net_to_class, mst_by_net,
               (0, 64), (78, 110), title="Block 1: J1201 Terminal + 70V TVS + HV Divider & Ohms PhotoMOS", label_all=True)
    draw_scene(axes[0, 1], comps_rb, metrics_map, plan, net_to_class, mst_by_net,
               (0, 64), (58, 86), title="Block 2: ADS131M04 24-bit ADC + OPA365 x2 + SN74LVC1G3157", label_all=True)
    draw_scene(axes[1, 0], comps_rb, metrics_map, plan, net_to_class, mst_by_net,
               (0, 64), (28, 62), title="Block 3: ISO LDOs + RP2354A SMPS + 12MHz XTAL + SWD + Buzzer + SW1001", label_all=True)
    draw_scene(axes[1, 1], comps_rb, metrics_map, plan, net_to_class, mst_by_net,
               (0, 64), (0, 34), title="Block 4: HOST_OTG (J0101/U0201/U0301) + 6.0mm ISO Barrier (PS0501/U0401)", label_all=True)
    plt.tight_layout()
    out2 = ROOT / "4_preplace" / "preplace_zoom_blocks.png"
    fig.savefig(out2, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out2}")

if __name__ == "__main__":
    main()
