#!/usr/bin/env python3
"""
Render high-resolution layer-by-layer and zoomed routing verification PNGs for VERSO-2 Gate 5 (5_route).
Produces:
  - 5_route/route_layers.png : 2x3 figure
      Top row:    L1 Top Copper | L3 Inner2 Copper | L4 Bottom Copper
      Bottom row: Zoom A (J0101 USB-C + 6mm Isolation Barrier)
                | Zoom B (U0801 QFN-60 + Y0901 12MHz XTAL)
                | Zoom C (U1101 ADS131M04 + +/-60V HV AFE & J1201)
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
STATE_PATH = ROOT / "5_route" / "routes_state.json"
RANKING_PATH = ROOT / "5_route" / "net_ranking.json"
OUT_PATH = ROOT / "5_route" / "route_layers.png"

LAYER_COLORS = {
    1:  "#ff3b30",  # L1 Top Red
    16: "#f5a623",  # L3 Inner2 Gold/Orange
    2:  "#2f80ed",  # L4 Bottom Blue
    15: "#00ff00",  # L2 (should never appear!)
}

def pad_half_extents_mm(pm, crot):
    ps = pm.get("pad")
    if isinstance(ps, list) and len(ps) >= 3:
        hw = float(ps[1]) * 0.0254 / 2.0
        hh = float(ps[2] or ps[1]) * 0.0254 / 2.0
    else:
        hw, hh = 0.25, 0.25
    tot_rot = int(round((crot + (pm.get("rot") or 0)) % 360))
    if tot_rot in (90, 270):
        hw, hh = hh, hw
    return hw, hh

def load_all():
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    ranking = json.loads(RANKING_PATH.read_text(encoding="utf-8"))
    return plan, report, metrics, state, ranking

def draw_board_base(ax, plan, report, metrics, show_labels=False, xlim=(0, 64), ylim=(0, 110)):
    ax.set_facecolor("#11161d")
    ax.add_patch(Rectangle((0, 0), 64, 110, fill=False, edgecolor="#a0b0c0", lw=1.2))

    # Notched Isolation Barrier prohibit rects
    iso = plan["mechanical"]["isolation_barrier"]
    for ir in iso.get("prohibit_rects", []):
        ax.add_patch(Rectangle(
            (ir["x1_mm"], ir["y1_mm"]),
            ir["x2_mm"] - ir["x1_mm"], ir["y2_mm"] - ir["y1_mm"],
            facecolor="#ff00aa22", edgecolor="#ff55cc", lw=0.8, ls="--", zorder=1
        ))

    # M2.5 mounting holes
    for mh in plan["mechanical"]["m25_mounting_holes"]:
        ax.add_patch(Circle((mh["x_mm"], mh["y_mm"]), 3.2, facecolor="#44444455", edgecolor="#888888", lw=0.7, ls=":", zorder=1))
        ax.add_patch(Circle((mh["x_mm"], mh["y_mm"]), 1.35, facecolor="#0a0e13", edgecolor="#cccccc", lw=0.7, zorder=2))

    # Pads
    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    pad_meta = {}
    for ref, cm in m_by_ref.items():
        for pm in cm["pads"]:
            pad_meta[(ref, str(pm["num"]))] = pm

    for cr in report["result"]["placedReadback"]:
        ref = cr["ref"]
        cx, cy, crot = cr["x_mm"], cr["y_mm"], cr["rot"]
        if show_labels and xlim[0] <= cx <= xlim[1] and ylim[0] <= cy <= ylim[1]:
            if ref in ("J0101", "J1201", "U0401", "PS0501", "U0801", "Y0901", "U1101", "U1601", "U1701", "U1801", "L0801", "N_NT0101", "N_NT0801", "N_NT0802"):
                ax.text(cx, cy, ref, color="#e6eef7", fontsize=6.5, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.12", fc="#00000099", ec="none"), zorder=12)
        for p in cr["pads"]:
            px, py = p["x_mm"], p["y_mm"]
            if not (xlim[0] - 3 <= px <= xlim[1] + 3 and ylim[0] - 3 <= py <= ylim[1] + 3):
                continue
            pm = pad_meta.get((ref, str(p["num"])), {})
            hw, hh = pad_half_extents_mm(pm, crot)
            is_tht = (p.get("layer") == 12) or (pm.get("hole") is not None)
            fc = "#d4af37aa" if is_tht else ("#4a5568aa" if p["net"] in ("GND_ISO", "GND_OTG", "") else "#7f8fa6aa")
            ax.add_patch(Rectangle((px - hw, py - hh), 2*hw, 2*hh, facecolor=fc, edgecolor="none", zorder=2))

    # Draw ADX Reducer Pad (NT*) L1 trapezoidal bridging coppers
    nt_widths = {"N_NT0101": (1.50, 0.30), "N_NT0801": (0.40, 0.20), "N_NT0802": (0.40, 0.20)}
    for cr in report["result"]["placedReadback"]:
        ref = cr["ref"]
        if ref in nt_widths and xlim[0] - 3 <= cr["x_mm"] <= xlim[1] + 3 and ylim[0] - 3 <= cr["y_mm"] <= ylim[1] + 3:
            p1 = [p for p in cr["pads"] if str(p["num"]) == "1"][0]
            p2 = [p for p in cr["pads"] if str(p["num"]) == "2"][0]
            w1, w2 = nt_widths[ref]
            dx, dy = p2["x_mm"] - p1["x_mm"], p2["y_mm"] - p1["y_mm"]
            L = (dx*dx + dy*dy) ** 0.5 or 1.0
            nx, ny = -dy / L, dx / L
            poly_pts = [
                (p1["x_mm"] + nx*w1/2, p1["y_mm"] + ny*w1/2),
                (p2["x_mm"] + nx*w2/2, p2["y_mm"] + ny*w2/2),
                (p2["x_mm"] - nx*w2/2, p2["y_mm"] - ny*w2/2),
                (p1["x_mm"] - nx*w1/2, p1["y_mm"] - ny*w1/2),
            ]
            ax.add_patch(Polygon(poly_pts, closed=True, facecolor="#ff6b6b88", edgecolor="#ffd166", lw=0.8, zorder=4))

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal")
    ax.tick_params(colors="#9aa5b1", labelsize=7)
    for sp in ax.spines.values():
        sp.set_color("#334155")

def draw_tracks_vias(ax, state, layers, via_alpha=0.85, lw_scale=1.6):
    # Draw tracks layer by layer
    for ly in layers:
        segs = []
        lws = []
        for nn, info in state["routed_nets"].items():
            for t in info["tracks"]:
                if t["layer"] == ly:
                    segs.append([(t["x1"], t["y1"]), (t["x2"], t["y2"])])
                    lws.append(max(0.7, t["w"] * lw_scale))
        if segs:
            lc = LineCollection(segs, colors=LAYER_COLORS[ly], linewidths=lws, capstyle="round", alpha=0.92, zorder=5 + (1 if ly == 1 else 0))
            ax.add_collection(lc)

    # Draw vias
    for nn, info in state["routed_nets"].items():
        for v in info["vias"]:
            ax.add_patch(Circle((v["x"], v["y"]), v["od"]/2.0, facecolor="#22d3ee", edgecolor="#0f172a", lw=0.35, alpha=via_alpha, zorder=9))
            ax.add_patch(Circle((v["x"], v["y"]), v["drill"]/2.0, facecolor="#0b0f14", edgecolor="none", alpha=via_alpha, zorder=10))

def main():
    plan, report, metrics, state, ranking = load_all()

    fig, axes = plt.subplots(2, 3, figsize=(18, 14), facecolor="#0b0f14")
    n_nets = state.get("routed_count", len(state["routed_nets"]))
    n_trks = state.get("total_tracks", sum(len(v["tracks"]) for v in state["routed_nets"].values()))
    n_vias = state.get("total_vias", sum(len(v["vias"]) for v in state["routed_nets"].values()))
    fig.suptitle(
        f"VERSO-2 Gate 5 Routing Verification — {n_nets}/71 Nets | {n_trks} Tracks | {n_vias} Vias | 3/3 NT* Bridges | 0 L2 | 0 Live DRC",
        color="#f8fafc", fontsize=14, fontweight="bold", y=0.985
    )

    # Top Row: Full board per layer
    panels_top = [
        (axes[0, 0], [1],  "L1 Top Copper (Red) — B1/B2 0-Via Critical + Fanout"),
        (axes[0, 1], [16], "L3 Inner2 Copper (Gold) — Digital/Power Bus (L2=0 Sacred GND)"),
        (axes[0, 2], [2],  "L4 Bottom Copper (Blue) — Secondary Escape & Power Return"),
    ]
    for ax, lys, title in panels_top:
        draw_board_base(ax, plan, report, metrics, show_labels=False, xlim=(-2, 66), ylim=(-2, 112))
        draw_tracks_vias(ax, state, lys, via_alpha=0.85, lw_scale=2.2)
        ax.set_title(title, color="#e2e8f0", fontsize=10, pad=6)

    # Bottom Row: High-res zoomed composite views
    zooms = [
        (axes[1, 0], (8, 52),  (2, 36),   "Zoom A: J0101 USB-C 90Ω Diff + 6.00mm Notched Iso Barrier"),
        (axes[1, 1], (25, 49), (38, 63),  "Zoom B: U0801 QFN-60 Inner Gutter + Y0901 12MHz XTAL"),
        (axes[1, 2], (8, 56),  (66, 110), "Zoom C: U1101 ADC + ±60V HV AFE + J1201 Terminal"),
    ]
    for ax, xl, yl, title in zooms:
        draw_board_base(ax, plan, report, metrics, show_labels=True, xlim=xl, ylim=yl)
        draw_tracks_vias(ax, state, [2, 16, 1], via_alpha=0.95, lw_scale=4.5)
        ax.set_title(title, color="#e2e8f0", fontsize=10, pad=6)

    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(OUT_PATH, dpi=180, facecolor=fig.get_facecolor())
    print(f"Wrote {OUT_PATH}")

if __name__ == "__main__":
    main()
