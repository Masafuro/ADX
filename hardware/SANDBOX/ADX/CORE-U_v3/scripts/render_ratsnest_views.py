#!/usr/bin/env python3
"""
Phase 4 (4_preplace): High-Clarity Ratsnest & Floorplan Visualizer (CORE-U v3 — 70 Footprints / 9 NetClasses)

Reads live EasyEDA readback pad coordinates from 4_preplace/preplace_report.json,
footprint envelopes from 4_preplace/footprint_metrics.json, and Phase 3 NetClass
colors from 3_nets/net_rules.json.

Outputs:
  1. 4_preplace/preplace_ratsnest_sig.png  (57 signal/power nets colored MST ratsnest, GND hidden, 10 NT* highlighted)
  2. 4_preplace/preplace_zoom_blocks.png   (3 zoomed critical blocks: USB-COM / MCU+N_NT0901+IDC / POWER_2A+Kelvin+NT*+LDO)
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
    "GND_PLANE":     "#4CAF50",
    "POWER_2A":      "#FF4444",
    "POWER_LOGIC":   "#FF9800",
    "POWER_BRANCH":  "#FFB74D",
    "POWER_3V3_PIN": "#FFCC80",
    "USB_DIFF_FS":   "#E040FB",
    "ANALOG_SENSE":  "#00E5FF",
    "HIGH_Z_PROT":   "#FFD600",
    "SIG_STD":       "#42A5F5",
}
CLASS_WIDTHS = {
    "POWER_2A":      2.3,
    "USB_DIFF_FS":   1.8,
    "ANALOG_SENSE":  1.6,
    "POWER_LOGIC":   1.5,
    "POWER_BRANCH":  1.2,
    "POWER_3V3_PIN": 1.3,
    "HIGH_Z_PROT":   1.2,
    "SIG_STD":       1.15,
    "GND_PLANE":     0.6,
}


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric: dict, x: float, y: float, rot: float):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    if des == "CN1001":
        minx, maxx, miny, maxy = -22.23, 22.23, -4.0, 4.0
    elif des == "J0301":
        minx, maxx, miny, maxy = -4.47, 4.47, -4.98, 2.37
    elif des == "J0601":
        minx, maxx, miny, maxy = -4.47, 4.47, -4.62, 2.18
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


def draw_board_scene(ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim, ylim, show_gnd=False, show_pin_labels=False, title=""):
    ax.set_facecolor("#11161C")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")

    ax.set_xticks(range(0, 95, 5))
    ax.set_yticks(range(0, 65, 5))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(True, color="#1F2933", linewidth=0.5, zorder=0)
    ax.tick_params(colors="#9AA5B1", labelsize=7)
    ax.set_xlabel("X (mm)", color="#9AA5B1", fontsize=8)
    ax.set_ylabel("Y (mm)", color="#9AA5B1", fontsize=8)
    if title:
        ax.set_title(title, color="#F5F7FA", fontsize=10.5, fontweight="bold", pad=8)

    # Board substrate fill
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 58.0, facecolor="#18222B", edgecolor="#FFEB3B", linewidth=1.6, zorder=1))

    # 8858 §3.1 Standard Multi-Layer Prohibited Areas:
    #   - Card guides (Left X=0..3.0, Right X=85.0..88.0)
    #   - Long-edge V-cut margins (Y=0..0.508, Y=57.492..58.0)
    #   - 4x unified 11x11mm corner blocks with inner R=5.0mm quarter-round fillet
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((85.0, 0), 3.0, 58.0, facecolor="#B71C1C", alpha=0.18, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 0), 88.0, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.add_patch(patches.Rectangle((0, 57.492), 88.0, 0.508, facecolor="#B71C1C", alpha=0.22, edgecolor="none", zorder=2))
    ax.axvline(3.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)
    ax.axvline(85.0, color="#EF5350", linestyle=":", linewidth=0.8, alpha=0.7, zorder=2)

    # Optional Marker Zones M1..M4 ([MAY] — not Prohibited Area)
    for mid, mx, my in [("M1", 6.0, 44.0), ("M2", 82.0, 44.0), ("M3", 6.0, 14.0), ("M4", 82.0, 14.0)]:
        ax.add_patch(patches.Rectangle((mx - 3.0, my - 3.0), 6.0, 6.0, facecolor="none", edgecolor="#78909C", linestyle="--", linewidth=0.8, alpha=0.75, zorder=2))
        if xlim[0] <= mx <= xlim[1] and ylim[0] <= my <= ylim[1]:
            ax.text(mx, my, mid, color="#78909C", fontsize=7, ha="center", va="center", clip_on=True, zorder=3)

    # 4x M3 Mounting Holes + Unified 11x11mm inner-R5.0mm corner keepouts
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
        ax.add_patch(patches.Polygon(corner_poly_pts(cname), closed=True, facecolor="#B71C1C", alpha=0.16, edgecolor="#EF5350", linestyle="--", linewidth=0.9, zorder=2))
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        ax.add_patch(patches.Circle((mx, my), 1.65, facecolor="#0B0F14", edgecolor="#ECEFF1", linewidth=1.2, zorder=4))

    # Draw components
    for c in comps_rb:
        ref = c["ref"]
        pm = plan_map[ref]
        bb = comp_world_bbox(metrics_map[ref], c["x_mm"], c["y_mm"], c["rot"])
        is_hard = pm["lock"] == "hard"
        is_nt = bool(re.match(r"^(?:[A-Z]_)?NT\d+$", ref))
        if is_nt:
            ec, fc, lw, ls = "#00E676", "#103326", 1.25, "--"
        elif is_hard:
            ec, fc, lw, ls = "#FFD54F", "#263238", 1.4, "-"
        else:
            ec, fc, lw, ls = "#90A4AE", "#1E2933", 0.85, "-"
        ax.add_patch(patches.Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1],
                                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, alpha=0.90, zorder=5))

        for p in c["pads"]:
            net = p["net"]
            nc = net_to_class.get(net, "")
            pcol = CLASS_COLORS.get(nc, "#607D8B") if net else "#455A64"
            sz = 0.55 if ref == "CN1001" else (0.35 if ref in ("J0601", "J0301") else (0.20 if is_nt else 0.25))
            ax.add_patch(patches.Circle((p["x_mm"], p["y_mm"]), sz, facecolor=pcol, edgecolor="#0B0F14", linewidth=0.3, zorder=7))
            if show_pin_labels and (ref in ("CN1001",) and p["net"] and p["net"] != "GND"):
                if xlim[0] <= p["x_mm"] <= xlim[1] and ylim[0] <= p["y_mm"] <= ylim[1]:
                    if int(p["num"]) % 2 == 0:
                        ax.text(p["x_mm"], p["y_mm"] + 1.1, p["net"].replace("ADX_", ""), color="#CFD8DC", fontsize=5.2, ha="center", va="bottom", rotation=65, clip_on=True, zorder=11)
                    else:
                        ax.text(p["x_mm"], p["y_mm"] - 1.1, p["net"].replace("ADX_", ""), color="#CFD8DC", fontsize=5.2, ha="center", va="top", rotation=65, clip_on=True, zorder=11)

        lx = (bb[0] + bb[2]) / 2.0
        ly = (bb[1] + bb[3]) / 2.0
        if not (xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]):
            continue
        if ref == "CN1001":
            ax.text(lx, bb[3] + 0.55, "CN1001 (20P IDC / 8858 Hard Lock)", color="#FFD54F", fontsize=7.5, fontweight="bold", ha="center", va="bottom", clip_on=True, zorder=12)
            ax.text(bb[0] + 10.5, bb[1] - 0.55, "P1:GND  P2:AIN ->", color="#B0BEC5", fontsize=6.0, ha="left", va="top", clip_on=True, zorder=12)
            ax.text(bb[2] - 10.5, bb[1] - 0.55, "<- P17-20:VBUS", color="#FF8A80", fontsize=6.0, ha="right", va="top", clip_on=True, zorder=12)
        elif ref in ("J0301", "J0601"):
            lbl = "J0301\nUSB-COM" if ref == "J0301" else "J0601\nUSB-POW"
            ax.text(lx, bb[1] + 2.2, lbl, color="#FFD54F", fontsize=7.2, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
        elif ref in ("LED1101", "LED1301", "R1101"):
            lbl = {"LED1101": "LED1101\nSYS", "LED1301": "LED1301\nMCU", "R1101": "R1101\nJP_LED"}[ref]
            ax.text(lx, ly, lbl, color="#FFD54F", fontsize=6.0, fontweight="bold", ha="center", va="center", clip_on=True, zorder=12)
        elif is_nt:
            ax.text(lx, ly, ref, color="#69F0AE", fontsize=5.0, fontweight="bold", ha="center", va="center", clip_on=True, zorder=13)
        else:
            fs = 6.5 if ref.startswith("U") or ref == "R0801" else 5.2
            col = "#FFFFFF" if ref.startswith("U") or ref == "R0801" else "#CFD8DC"
            ax.text(lx, ly, ref, color=col, fontsize=fs, fontweight="bold" if ref.startswith("U") else "normal",
                    ha="center", va="center", clip_on=True, zorder=12)

    # Draw Ratsnest MST edges
    order = ["GND_PLANE", "SIG_STD", "HIGH_Z_PROT", "POWER_BRANCH", "POWER_3V3_PIN", "POWER_LOGIC", "ANALOG_SENSE", "USB_DIFF_FS", "POWER_2A"]
    for cls_name in order:
        if cls_name == "GND_PLANE" and not show_gnd:
            continue
        col = CLASS_COLORS[cls_name]
        lw = CLASS_WIDTHS[cls_name]
        alpha = 0.20 if cls_name == "GND_PLANE" else 0.88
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

    pads_by_net = defaultdict(list)
    for c in comps_rb:
        for p in c["pads"]:
            if p["net"]:
                pads_by_net[p["net"]].append((p["x_mm"], p["y_mm"], c["ref"], p["num"]))

    mst_by_net = {}
    total_sig_len = 0.0
    usb_len = 0.0
    pwr2a_len = 0.0
    for net, pts in pads_by_net.items():
        edges = mst_edges(pts)
        mst_by_net[net] = edges
        nlen = sum(e[2] for e in edges)
        if net != "GND":
            total_sig_len += nlen
        if net in ("USB_COM_DP", "USB_COM_DN"):
            usb_len += nlen
        if net in ("USB_POW_VBUS", "VBUS_EFUSE", "VBUS_PROT"):
            pwr2a_len += nlen

    # 1. Full Board Signal + Power Ratsnest View
    fig, ax = plt.subplots(figsize=(14, 9.5), dpi=180, facecolor="#0D1117")
    title = (
        f"ADX CORE-U v3 — Phase 4 Pre-Place & Color-Coded Ratsnest (61 Signal/Power Nets, GND Hidden)\n"
        f"8858 (88.0 x 58.0 mm) | 74 Footprints (60 Real + 14 NT*) | Non-Conn PCB DRC: {report['result']['liveNonConnDrcErrorCount']} | "
        f"USB D+/D- avg: {usb_len/2:.1f} mm | POWER_2A MST: {pwr2a_len:.0f} mm | Total 61-net MST: {total_sig_len:.0f} mm"
    )
    draw_board_scene(ax, comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim=(-2.5, 90.5), ylim=(-3.5, 61.5), show_gnd=False, show_pin_labels=False, title=title)

    legend_handles = [
        Line2D([0], [0], color=CLASS_COLORS["POWER_2A"], lw=2.4, label="POWER_2A min=1.20mm (USB_POW_VBUS / VBUS_EFUSE / VBUS_PROT)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_LOGIC"], lw=1.7, label="POWER_LOGIC min=0.40mm (3V3 / VBUS_PROT_LDO / CH342_V3)"),
        Line2D([0], [0], color=CLASS_COLORS["POWER_BRANCH"], lw=1.3, label="POWER_BRANCH / 3V3_PIN (post-NT* isolated branches & IC pins)"),
        Line2D([0], [0], color=CLASS_COLORS["USB_DIFF_FS"], lw=2.0, label="USB_DIFF_FS (USB_COM_DP / DN)"),
        Line2D([0], [0], color=CLASS_COLORS["ANALOG_SENSE"], lw=1.8, label="ANALOG_SENSE (Kelvin SNS / ISENSE / VSENSE)"),
        Line2D([0], [0], color=CLASS_COLORS["HIGH_Z_PROT"], lw=1.4, label="HIGH_Z_PROT (EFUSE_* / USB_COM_DET_IN)"),
        Line2D([0], [0], color=CLASS_COLORS["SIG_STD"], lw=1.4, label="SIG_STD (ADX-BUS P01..P11 / UART / UPDI / LED / CC / R0904)"),
        patches.Patch(facecolor="#103326", edgecolor="#00E676", ls="--", lw=1.3, label="14x NT* ADX Reducer Pads (BOM-excluded Net-Ties)"),
        patches.Patch(facecolor="#263238", edgecolor="#FFD54F", lw=1.4, label="8858 Mechanical Anchors (CN1001, J0301, J0601, LED1101/LED1301)"),
        patches.Patch(facecolor="#B71C1C", alpha=0.3, edgecolor="#EF5350", ls="--", label="8858 §3.1 Prohibited (Card Guide 3mm / V-cut 0.508mm / 4x 11x11 R5 Corners)"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0.0, -0.06), ncol=2,
              facecolor="#161B22", edgecolor="#30363D", labelcolor="#E6EDF3", fontsize=7.6)
    plt.tight_layout()
    out_sig = ROOT / "4_preplace" / "preplace_ratsnest_sig.png"
    fig.savefig(out_sig, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Wrote {out_sig}")

    # 2. Zoomed 3-Panel Critical Blocks View (Rev 2 — aligned to human-locked J0301@31 / LED1301@43.5 / LED1101@58.5 / J0601@71)
    fig, axes = plt.subplots(1, 3, figsize=(18.5, 7.4), dpi=180, facecolor="#0D1117")
    draw_board_scene(axes[0], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim=(21, 50), ylim=(-2, 33), show_gnd=False, show_pin_labels=True,
                     title="Block 1: USB-COM Straight-Through & LED1301\n(J0301@31 -> U0401 -> U0201 -> U0501 | LED1301@43.5)")
    draw_board_scene(axes[1], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim=(21, 69), ylim=(25, 57), show_gnd=False, show_pin_labels=True,
                     title="Block 2: MCU Core + N_NT0901/R0904 <-> ADX-BUS 20P\n(N_C0902->N_C0901->N_NT0901->U0901.4 | NT1301/502)")
    draw_board_scene(axes[2], comps_rb, metrics_map, plan_map, net_to_class, mst_by_net,
                     xlim=(51, 84), ylim=(-2, 46), show_gnd=False, show_pin_labels=True,
                     title="Block 3: POWER_2A + LED1101 + 7x NT* + Kelvin + LDO\n(J0601@71 / LED1101@58.5 -> U0101 -> R0801/U0801 -> U0701@79)")
    plt.tight_layout()
    out_zoom = ROOT / "4_preplace" / "preplace_zoom_blocks.png"
    fig.savefig(out_zoom, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Wrote {out_zoom}")


if __name__ == "__main__":
    main()
