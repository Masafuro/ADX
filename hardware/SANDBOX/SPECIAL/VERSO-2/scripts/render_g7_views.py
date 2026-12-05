#!/usr/bin/env python3
"""
Render high-resolution Gate 7 (7_total_finish) Total Copper Finish verification views for VERSO-2.
Produces 7_total_finish/g7_layers.png (2x3 figure):
  Top row:
    1. L1 Top Copper + Selective L1 GND Pours (GND_OTG Cyan / GND_ISO Emerald, Y<=80.5mm, VREG_LX cutout) + 288 Vias
    2. L2 Inner1 Sacred Solid GND Planes + 2 Cutouts (VREG_LX & 499kOhm HV) + All 185 GND Vias
    3. L4 Bottom Copper + Selective L4 GND Pours (Balanced Top/Bottom, Y<=80.5mm, VREG_LX cutout) + 288 Vias
  Bottom row:
    4. Zoom A: OTG Zone + 6.00mm Barrier + Barrier Fence Stitching + N_NT0101 Bridge
    5. Zoom B: RP2354A QFN-60 + VREG_LX 3-Layer Cutout + Y0901 Sanctuary + Stitching
    6. Zoom C: Analog/HV Quiet Boundary (Y=80.5mm L1/L4 Pour Stop) + 499kOhm L2 Cutout + +/-60V HV Zone
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.collections import LineCollection

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
REPORT_PATH = ROOT / "4_preplace" / "preplace_report.json"
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
G5_STATE_PATH = ROOT / "5_route" / "routes_state.json"
G6_PLAN_PATH = ROOT / "6_finish" / "g6_gnd_plan.json"
G7_PLAN_PATH = ROOT / "7_total_finish" / "g7_copper_plan.json"
G7_VER_PATH = ROOT / "7_total_finish" / "copper_verification.json"
OUT_PATH = ROOT / "7_total_finish" / "g7_layers.png"

LAYER_COLORS = {1: "#ff3b30", 16: "#f5a623", 2: "#2f80ed"}

def pad_half_extents_mm(pm, crot):
    ps = pm.get("pad")
    if isinstance(ps, list) and len(ps) >= 3:
        hw = float(ps[1]) * 0.0254 / 2.0
        hh = float(ps[2] or ps[1]) * 0.0254 / 2.0
    else:
        hw, hh = 0.25, 0.25
    if int(round((crot + (pm.get("rot") or 0)) % 360)) in (90, 270):
        hw, hh = hh, hw
    return hw, hh

def draw_base(ax, plan, report, metrics, g6, g7, pour_layer=None, show_labels=False, xlim=(-2, 66), ylim=(-2, 112)):
    ax.set_facecolor("#0d1218")
    ax.add_patch(Rectangle((0, 0), 64, 110, fill=False, edgecolor="#94a3b8", lw=1.2, zorder=1))

    # Draw pours for requested layer (1, 15, or 2)
    all_pours = g6["l2_pours"] + g7["outer_pours"]
    all_cutouts = g6["l2_cutouts"] + g7["outer_cutouts"]
    if pour_layer is not None:
        for pr in all_pours:
            if pr["layer"] == pour_layer:
                fc = "#06b6d436" if pr["net"] == "GND_OTG" else "#10b98134"
                ec = "#22d3ee" if pr["net"] == "GND_OTG" else "#34d399"
                ax.add_patch(Polygon(pr["polygon_mm"], closed=True, facecolor=fc, edgecolor=ec, lw=1.0, zorder=1))
        for cut in all_cutouts:
            if cut["layer"] == pour_layer:
                ax.add_patch(Rectangle(
                    (cut["x1_mm"], cut["y1_mm"]), cut["x2_mm"] - cut["x1_mm"], cut["y2_mm"] - cut["y1_mm"],
                    facecolor="#0d1218ee", edgecolor="#facc15", lw=1.1, ls="--", hatch="///", zorder=3
                ))

    # Notched Isolation Barrier
    for ir in plan["mechanical"]["isolation_barrier"].get("prohibit_rects", []):
        ax.add_patch(Rectangle(
            (ir["x1_mm"], ir["y1_mm"]), ir["x2_mm"] - ir["x1_mm"], ir["y2_mm"] - ir["y1_mm"],
            facecolor="#ff00aa24", edgecolor="#ff55cc", lw=0.8, ls="--", zorder=2
        ))

    # Mounting holes
    for mh in plan["mechanical"]["m25_mounting_holes"]:
        ax.add_patch(Circle((mh["x_mm"], mh["y_mm"]), 3.2, facecolor="#33415555", edgecolor="#64748b", lw=0.7, ls=":", zorder=2))
        ax.add_patch(Circle((mh["x_mm"], mh["y_mm"]), 1.35, facecolor="#090d12", edgecolor="#cbd5e1", lw=0.7, zorder=3))

    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    pad_meta = {(ref, str(pm["num"])): pm for ref, cm in m_by_ref.items() for pm in cm["pads"]}
    nt_widths = {"N_NT0101": (1.50, 0.30), "N_NT0801": (0.40, 0.20), "N_NT0802": (0.40, 0.20)}

    for cr in report["result"]["placedReadback"]:
        ref, cx, cy, crot = cr["ref"], cr["x_mm"], cr["y_mm"], cr["rot"]
        if show_labels and xlim[0] <= cx <= xlim[1] and ylim[0] <= cy <= ylim[1]:
            if ref in ("J0101", "J1201", "U0401", "PS0501", "U0801", "Y0901", "U1101", "L0801", "N_C0812", "R1201", "R1202", "N_NT0101", "N_NT0801", "N_NT0802"):
                ax.text(cx, cy, ref, color="#f8fafc", fontsize=6.5, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.12", fc="#000000aa", ec="none"), zorder=14)
        if pour_layer in (1, None) and ref in nt_widths and xlim[0] - 3 <= cx <= xlim[1] + 3 and ylim[0] - 3 <= cy <= ylim[1] + 3:
            p1 = [p for p in cr["pads"] if str(p["num"]) == "1"][0]
            p2 = [p for p in cr["pads"] if str(p["num"]) == "2"][0]
            w1, w2 = nt_widths[ref]
            dx, dy = p2["x_mm"] - p1["x_mm"], p2["y_mm"] - p1["y_mm"]
            L = (dx*dx + dy*dy)**0.5 or 1.0
            nx, ny = -dy/L, dx/L
            ax.add_patch(Polygon([
                (p1["x_mm"] + nx*w1/2, p1["y_mm"] + ny*w1/2),
                (p2["x_mm"] + nx*w2/2, p2["y_mm"] + ny*w2/2),
                (p2["x_mm"] - nx*w2/2, p2["y_mm"] - ny*w2/2),
                (p1["x_mm"] - nx*w1/2, p1["y_mm"] - ny*w1/2),
            ], closed=True, facecolor="#ff6b6b88", edgecolor="#ffd166", lw=0.7, zorder=4))
        for p in cr["pads"]:
            px, py = p["x_mm"], p["y_mm"]
            if not (xlim[0] - 3 <= px <= xlim[1] + 3 and ylim[0] - 3 <= py <= ylim[1] + 3):
                continue
            pm = pad_meta.get((ref, str(p["num"])), {})
            hw, hh = pad_half_extents_mm(pm, crot)
            is_tht = (p.get("layer") == 12) or (pm.get("hole") is not None)
            fc = "#d4af37cc" if is_tht else ("#06b6d4aa" if p["net"] == "GND_OTG" else ("#10b981aa" if p["net"] == "GND_ISO" else "#64748b88"))
            ax.add_patch(Rectangle((px - hw, py - hh), 2*hw, 2*hh, facecolor=fc, edgecolor="none", zorder=3))

    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect("equal")
    ax.tick_params(colors="#94a3b8", labelsize=7)
    for sp in ax.spines.values(): sp.set_color("#334155")

def draw_copper(ax, g5, g6, g7, sig_layers, show_gnd_stubs=False, show_sig_vias=True, show_gnd_vias=True, show_stitch=True, lw_scale=2.0):
    for ly in sig_layers:
        segs, lws = [], []
        for info in g5["routed_nets"].values():
            for t in info["tracks"]:
                if t["layer"] == ly:
                    segs.append([(t["x1"], t["y1"]), (t["x2"], t["y2"])])
                    lws.append(max(0.7, t["w"] * lw_scale))
        if segs:
            ax.add_collection(LineCollection(segs, colors=LAYER_COLORS[ly], linewidths=lws, capstyle="round", alpha=0.88, zorder=6))

    if show_gnd_stubs:
        segs = [[(t["x1"], t["y1"]), (t["x2"], t["y2"])] for t in g6["gnd_tracks"]]
        lws = [max(0.8, t["w"] * lw_scale) for t in g6["gnd_tracks"]]
        if segs:
            ax.add_collection(LineCollection(segs, colors="#4ade80", linewidths=lws, capstyle="round", alpha=0.92, zorder=8))

    if show_sig_vias:
        for info in g5["routed_nets"].values():
            for v in info["vias"]:
                ax.add_patch(Circle((v["x"], v["y"]), v["od"]/2.0, facecolor="#38bdf8", edgecolor="#0f172a", lw=0.35, alpha=0.9, zorder=10))
                ax.add_patch(Circle((v["x"], v["y"]), v["drill"]/2.0, facecolor="#090d12", edgecolor="none", zorder=11))

    if show_gnd_vias:
        for v in g6["gnd_vias"]:
            fc = "#22d3ee" if v["net"] == "GND_OTG" else "#4ade80"
            ax.add_patch(Circle((v["x"], v["y"]), v["od"]/2.0, facecolor=fc, edgecolor="#064e3b", lw=0.4, alpha=0.95, zorder=11))
            ax.add_patch(Circle((v["x"], v["y"]), v["drill"]/2.0, facecolor="#090d12", edgecolor="none", zorder=12))

    if show_stitch:
        for v in g7["stitch_vias"]:
            fc = "#facc15" if v["net"] == "GND_OTG" else "#fde047"
            ax.add_patch(Circle((v["x"], v["y"]), v["od"]/2.0, facecolor=fc, edgecolor="#713f12", lw=0.5, alpha=0.98, zorder=12))
            ax.add_patch(Circle((v["x"], v["y"]), v["drill"]/2.0, facecolor="#090d12", edgecolor="none", zorder=13))

def main():
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    g5 = json.loads(G5_STATE_PATH.read_text(encoding="utf-8"))
    g6 = json.loads(G6_PLAN_PATH.read_text(encoding="utf-8"))
    g7 = json.loads(G7_PLAN_PATH.read_text(encoding="utf-8"))
    ver = json.loads(G7_VER_PATH.read_text(encoding="utf-8"))

    fig, axes = plt.subplots(2, 3, figsize=(18, 14), facecolor="#0b0f14")
    sha12 = ver["copper_lock_sha256"][:12]
    fig.suptitle(
        f"VERSO-2 Gate 7 Total Copper Finish — 6 Pours (L1/L2/L4) | 288 Vias (89 Yellow Stitch) | 0 Total DRC | copper_lock={sha12}...",
        color="#f8fafc", fontsize=13, fontweight="bold", y=0.985
    )

    draw_base(axes[0, 0], plan, report, metrics, g6, g7, pour_layer=1)
    draw_copper(axes[0, 0], g5, g6, g7, [1], show_gnd_stubs=True, show_sig_vias=True, show_gnd_vias=True, show_stitch=True, lw_scale=2.0)
    axes[0, 0].set_title("L1 Top + Selective GND Pours (Y<=80.5mm, VREG_LX Cutout) + Yellow Stitch", color="#e2e8f0", fontsize=9.2, pad=6)

    draw_base(axes[0, 1], plan, report, metrics, g6, g7, pour_layer=15)
    draw_copper(axes[0, 1], g5, g6, g7, [], show_gnd_stubs=False, show_sig_vias=False, show_gnd_vias=True, show_stitch=True)
    axes[0, 1].set_title("L2 Sacred Solid GND Planes + 2 Cutouts + All 185 GND Vias (96 Ded + 89 Stitch)", color="#e2e8f0", fontsize=9.2, pad=6)

    draw_base(axes[0, 2], plan, report, metrics, g6, g7, pour_layer=2)
    draw_copper(axes[0, 2], g5, g6, g7, [2], show_gnd_stubs=False, show_sig_vias=True, show_gnd_vias=True, show_stitch=True, lw_scale=2.0)
    axes[0, 2].set_title("L4 Bottom + Balanced Selective GND Pours (Y<=80.5mm, VREG_LX Cutout)", color="#e2e8f0", fontsize=9.2, pad=6)

    zooms = [
        (axes[1, 0], (0, 64),  (0, 35),   1,  "Zoom A: OTG Zone + Barrier Fence Stitching + 6mm Void + N_NT0101"),
        (axes[1, 1], (24, 52), (38, 66),  1,  "Zoom B: U0801 + VREG_LX Cutout + Y0901 + Dig/Ana Boundary Stitch"),
        (axes[1, 2], (0, 64),  (66, 110), 1,  "Zoom C: Y=80.5mm L1/L4 Pour Stop + ±60V/1MΩ Clear Zone + Perimeter Stitch"),
    ]
    for ax, xl, yl, ply, title in zooms:
        draw_base(ax, plan, report, metrics, g6, g7, pour_layer=ply, show_labels=True, xlim=xl, ylim=yl)
        draw_copper(ax, g5, g6, g7, [2, 16, 1], show_gnd_stubs=True, show_sig_vias=True, show_gnd_vias=True, show_stitch=True, lw_scale=3.8)
        ax.set_title(title, color="#e2e8f0", fontsize=9.2, pad=6)

    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(OUT_PATH, dpi=180, facecolor=fig.get_facecolor())
    print(f"Wrote {OUT_PATH}")

if __name__ == "__main__":
    main()
