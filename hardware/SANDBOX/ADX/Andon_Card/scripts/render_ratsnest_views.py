#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): High-Clarity Ratsnest & Mechanical Zone Visualizer (ADX Andon CARD v2.1).

Reads live EasyEDA readback coordinates from 4_preplace/preplace_report.json,
mechanical spec from 4_preplace/preplace_plan.json, pad metrics from 4_preplace/footprint_metrics.json,
and Gate 3 NetClass colors from 3_nets/net_rules.json.

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png     (Full 88x58mm board: 8858 keepouts, M1..M4, BMC moat, 82 comps, 49 non-GND MST nets)
  2. 4_preplace/preplace_zoom_eth_pwr.png     (2-panel zoom: VBUS/Buck/LDO5V/XTAL & W5500/RJ45 100BASE-TX)
  3. 4_preplace/preplace_zoom_patlite_io.png  (2-panel zoom: 1x3 Patlite/LvlShift/Buzzer & EXT_SW/BMC_ISO Moat)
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
    "POWER_3V3":    "#FF9800",
    "POWER_W5500":  "#FFB74D",
    "ETH_DIFF":     "#CE93D8",
    "XTAL_25M":     "#00E5FF",
    "BMC_ISO":      "#FF4081",
    "ETH_SHIELD":   "#A1887F",
    "COPLANAR_SIG": "#26C6DA",
    "SPI_5MHZ":     "#7986CB",
    "STD_SIG":      "#42A5F5",
}
CLASS_WIDTHS = {
    "POWER_2A":     2.4,
    "BMC_ISO":      2.2,
    "ETH_DIFF":     2.0,
    "XTAL_25M":     1.9,
    "POWER_3V3":    1.6,
    "ETH_SHIELD":   1.6,
    "SPI_5MHZ":     1.5,
    "COPLANAR_SIG": 1.5,
    "POWER_W5500":  1.3,
    "STD_SIG":      1.1,
    "GND":          0.5,
}


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric: dict, mech_body_map: dict, x: float, y: float, rot: float):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    if des in mech_body_map:
        ml = mech_body_map[des]
        minx, maxx = min(minx, ml[0]), max(maxx, ml[1])
        miny, maxy = min(miny, ml[2]), max(maxy, ml[3])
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


def draw_board_scene(ax, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim, ylim, show_pin_labels=False, title=""):
    mech = plan["mechanical"]
    mech_body_map = mech.get("mech_body_local_mm", {})
    ax.set_facecolor("#0F141A")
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
        ax.set_title(title, color="#F5F7FA", fontsize=10.0, fontweight="bold", pad=8)

    # Board substrate
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 58.0, facecolor="#152028", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # 8858 §3.1 8 Prohibited Areas
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 0.508, facecolor="#B71C1C", alpha=0.26, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 57.492), 88.0, 0.508, facecolor="#B71C1C", alpha=0.26, edgecolor="none", zorder=2))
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
        ax.add_patch(patches.Polygon(corner_poly_pts(cname), closed=True, facecolor="#B71C1C", alpha=0.20,
                                     edgecolor="#EF5350", linestyle="--", linewidth=0.9, zorder=2))

    # M3 NPTH + Light-Pipe NPTH holes
    for mh in mech["m3_mounting_holes"]:
        ax.add_patch(patches.Circle((mh["x_mm"], mh["y_mm"]), mh["drill_mm"] / 2.0,
                                    facecolor="#0B0F14", edgecolor="#ECEFF1", linewidth=1.2, zorder=4))
    for lh in mech["lightpipe_mounting_holes"]:
        ax.add_patch(patches.Circle((lh["x_mm"], lh["y_mm"]), lh["drill_mm"] / 2.0,
                                    facecolor="#0B0F14", edgecolor="#FFD54F", linewidth=1.2, zorder=4))
        if xlim[0] <= lh["x_mm"] <= xlim[1] and ylim[0] <= lh["y_mm"] <= ylim[1]:
            ax.text(lh["x_mm"], lh["y_mm"] + 1.5, lh["name"], color="#FFD54F", fontsize=5.2,
                    ha="center", va="bottom", clip_on=True, zorder=12)

    # M1..M4 Optical Marker Zones (Official Profile 6x6mm)
    for mk in mech["optical_markers_official"]:
        hs = mk["size_mm"] / 2.0
        ax.add_patch(patches.Rectangle((mk["x_mm"] - hs, mk["y_mm"] - hs), mk["size_mm"], mk["size_mm"],
                                       facecolor="#00BCD4", alpha=0.12, edgecolor="#26C6DA", linestyle=":", linewidth=0.9, zorder=2))
        if xlim[0] <= mk["x_mm"] <= xlim[1] and ylim[0] <= mk["y_mm"] <= ylim[1]:
            ax.text(mk["x_mm"], mk["y_mm"], mk["name"], color="#4DD0E1", fontsize=6.5, fontweight="bold",
                    ha="center", va="center", clip_on=True, zorder=11)

    # CN0101 Ejector Latch Swing Zone outline
    ax.add_patch(patches.Rectangle((15.0, 46.5), 58.0, 9.0, facecolor="none", edgecolor="#FFA726",
                                   linestyle=":", linewidth=0.8, alpha=0.65, zorder=3))

    # BMC_ISO >= 2.0mm L1/L2 Galvanic Isolation Moat
    for bar in mech.get("bmc_isolation_moat_bars", []):
        x1, y1, x2, y2 = bar["rect_mm"]
        ax.add_patch(patches.Rectangle((x1, y1), x2 - x1, y2 - y1, facecolor="#E91E63", alpha=0.25,
                                       edgecolor="#FF4081", linestyle="--", linewidth=1.1, hatch="///", zorder=3))

    # Draw all 82 footprints
    for c in comps_rb:
        ref = c["ref"]
        pm = plan_map[ref]
        bb = comp_world_bbox(metrics_map[ref], mech_body_map, c["x_mm"], c["y_mm"], c["rot"])
        is_hard = pm["lock"] == "hard"
        is_nt = bool(re.match(r"^(?:[A-Z]_)?NT\d+$", ref))
        is_bmc = ref in ("J1501", "N_D1501", "U1301")
        if is_nt:
            ec, fc, lw, ls = "#00E676", "#103326", 1.3, "--"
        elif is_bmc:
            ec, fc, lw, ls = "#FF4081", "#2B1522", 1.5, "-"
        elif is_hard:
            ec, fc, lw, ls = "#FFD54F", "#263238", 1.5, "-"
        else:
            ec, fc, lw, ls = "#90A4AE", "#1E2933", 0.9, "-"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, alpha=0.88, zorder=5))

        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#607D8B") if net else "#546E7A"
            sz = 0.50 if ref in ("CN0101", "J0501", "J1201", "J1501") else (0.20 if is_nt else 0.25)
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0B0F14", linewidth=0.3, zorder=7))
            if show_pin_labels and xlim[0] <= p["x_mm"] <= xlim[1] and ylim[0] <= p["y_mm"] <= ylim[1]:
                if ref in ("U0201", "U1601", "U0601", "U1301", "Y0401") and p["net"]:
                    ax.text(p["x_mm"], p["y_mm"] + 0.45, f"{p['num']}:{p['net'][:10]}", color="#ECEFF1",
                            fontsize=4.2, ha="center", va="bottom", clip_on=True, zorder=13)

        lx = (bb[0] + bb[2]) / 2.0
        ly = (bb[1] + bb[3]) / 2.0
        if not (xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]):
            continue
        if ref == "CN0101":
            ax.text(lx, bb[3] + 0.45, "CN0101 (20P IDC / 8858 Hard Lock)", color="#FFD54F",
                    fontsize=7.2, fontweight="bold", ha="center", va="bottom", clip_on=True, zorder=12)
        elif ref == "J0501":
            ax.text(lx, ly - 1.5, "J0501\nHR911105A\n(RJ45)", color="#FFD54F",
                    fontsize=6.6, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
        elif ref in ("J1201", "J1501"):
            sub = "EXT_SW" if ref == "J1201" else "BMC_ISO\n3.75kVrms"
            col = "#FFD54F" if ref == "J1201" else "#FF80AB"
            ax.text(lx, ly, f"{ref}\n{sub}", color=col, fontsize=6.2, fontweight="bold",
                    ha="center", va="center", clip_on=True, zorder=12)
        elif ref in ("LED0701", "LED0801", "LED0901"):
            tier = {"LED0701": "L1", "LED0801": "L2", "LED0901": "L3"}[ref]
            ax.text(lx, ly, f"{ref}\n({tier})", color="#FFD54F", fontsize=5.2, fontweight="bold",
                    ha="center", va="center", clip_on=True, zorder=12)
        elif ref in ("U0301", "BZ1001", "U1301"):
            ax.text(lx, ly, ref, color="#FFFFFF", fontsize=6.6, fontweight="bold",
                    ha="center", va="center", clip_on=True, zorder=12)
        elif is_nt:
            ax.text(lx, ly, ref, color="#69F0AE", fontsize=4.8, fontweight="bold",
                    ha="center", va="center", clip_on=True, zorder=13)
        else:
            ax.text(lx, ly, ref, color="#CFD8DC", fontsize=4.6 if not show_pin_labels else 5.4,
                    ha="center", va="center", clip_on=True, zorder=12)

    # Draw Non-GND Ratsnest MST edges
    order = ["STD_SIG", "POWER_W5500", "COPLANAR_SIG", "SPI_5MHZ", "ETH_SHIELD",
             "POWER_3V3", "XTAL_25M", "ETH_DIFF", "BMC_ISO", "POWER_2A"]
    for cls_name in order:
        col = CLASS_COLORS[cls_name]
        lw = CLASS_WIDTHS[cls_name]
        for net, edges in mst_by_net.items():
            if net_to_class.get(net) != cls_name:
                continue
            for p1, p2, _ in edges:
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=lw, alpha=0.88, zorder=9)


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

    # 1. Full Board Ratsnest Overview
    fig, ax = plt.subplots(figsize=(14.0, 9.6), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    vs = plan["validation_summary"]
    draw_board_scene(
        ax, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(-2.0, 90.0), ylim=(-2.0, 60.5), show_pin_labels=False,
        title=f"ADX Andon CARD (8858) Gate 4 Pre-Place: 82 Footprints (78 Real + 4 NT*) | "
              f"49 Non-GND MST Ratsnest ({vs['non_gnd_mst_mm']} mm) | 8x 8858 Keepout + BMC >=2.0mm Moat"
    )
    legend_handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=2.5, label="POWER_2A (VBUS)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_3V3"], lw=2.0, label="POWER_3V3 / VBUS_LED"),
        Line2D([0], [0], color=CLASS_COLORS["ETH_DIFF"], lw=2.0, label="ETH_DIFF (100BASE-TX)"),
        Line2D([0], [0], color=CLASS_COLORS["XTAL_25M"], lw=2.0, label="XTAL_25M (25MHz)"),
        Line2D([0], [0], color=CLASS_COLORS["BMC_ISO"], lw=2.2, label="BMC_ISO (3.75kVrms Sec)"),
        Line2D([0], [0], color=CLASS_COLORS["SPI_5MHZ"], lw=1.8, label="SPI_5MHZ (W5500)"),
        Line2D([0], [0], color=CLASS_COLORS["COPLANAR_SIG"], lw=1.8, label="COPLANAR_SIG (P01/P02)"),
        Line2D([0], [0], color=CLASS_COLORS["STD_SIG"], lw=1.4, label="STD_SIG / POWER_W5500"),
        patches.Patch(facecolor="#E91E63", edgecolor="#FF4081", alpha=0.4, hatch="///", label="BMC_ISO >=2.0mm L1/L2 Moat"),
        patches.Patch(facecolor="#B71C1C", edgecolor="#EF5350", alpha=0.4, label="8858 §3.1 Prohibited Areas (8/8)"),
    ]
    ax.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, -0.16), ncol=4,
              facecolor="#141B22", edgecolor="#37474F", labelcolor="#ECEFF1", fontsize=7.2)
    plt.tight_layout()
    out1 = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out1, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 2. Zoom A: Power (VBUS/Buck/LDO5V) + XTAL + Ethernet (W5500/RJ45)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 7.2), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax1, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(46.0, 86.0), ylim=(33.0, 56.5), show_pin_labels=True,
        title="Zoom 1: VBUS Surge -> S02 Buck + S16 LDO5V + S04 25MHz XTAL + SPI Corridor"
    )
    draw_board_scene(
        ax2, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(56.0, 86.0), ylim=(-0.5, 42.0), show_pin_labels=False,
        title="Zoom 2: S03 W5500 + S05 HR911105A RJ45 (Zero-Crossing ETH_DIFF & AVDD)"
    )
    plt.tight_layout()
    out2 = ROOT / "4_preplace" / "preplace_zoom_eth_pwr.png"
    fig.savefig(out2, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    # 3. Zoom B: Patlite RGB + Level Shifter + Buzzer & EXT_SW + BMC_ISO Isolation Moat
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 7.2), dpi=180)
    fig.patch.set_facecolor("#0B0F14")
    draw_board_scene(
        ax1, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(7.0, 35.0), ylim=(-0.5, 44.5), show_pin_labels=True,
        title="Zoom 3: 1x3 Patlite (rot=0, 6.2mm pitch) + MH0005/06 + S06 LvlShift + S10-11 Buzzer"
    )
    draw_board_scene(
        ax2, comps_rb, plan, metrics_map, plan_map, net_to_class, mst_by_net,
        xlim=(29.0, 62.0), ylim=(-0.5, 38.0), show_pin_labels=True,
        title="Zoom 4: S12 EXT_SW ESD Entry + S13-15 Isolated BMC PhotoMOS & >=2.0mm Moat"
    )
    plt.tight_layout()
    out3 = ROOT / "4_preplace" / "preplace_zoom_patlite_io.png"
    fig.savefig(out3, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Wrote {out1}")
    print(f"Wrote {out2}")
    print(f"Wrote {out3}")


if __name__ == "__main__":
    main()
