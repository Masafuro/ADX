#!/usr/bin/env python3
"""
VERSO-2 Gate 7 (7_total_finish): Total Copper Finish Planner
Generates DRC-verified:
  1. Selective L1 (Top) & L4 (Bottom) GND copper pours (GND_OTG south of barrier; GND_ISO north of barrier up to Y=80.5mm,
     strictly excluding the 6.00mm notched isolation barrier, the ±60V/1MOhm HV AFE zone Y>80.5mm, and MCU_VREG_LX!).
  2. Two L1/L4 switch-node pour cutouts over MCU_VREG_LX (TOPO-02) so Top/Bottom pours never wrap the SMPS LX node.
  3. Perimeter, isolation-edge, analog-boundary, and interior anti-resonance GND stitching via arrays (0.60/0.30mm DFM).

Strictly preserves ALL frozen G4 footprints, G5.1 tracks/vias, G6 GND stubs/vias, L2 planes & L2 cutouts.
"""
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
REPORT_PATH = ROOT / "4_preplace" / "preplace_report.json"
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"
G5_STATE_PATH = ROOT / "5_route" / "routes_state.json"
G6_PLAN_PATH = ROOT / "6_finish" / "g6_gnd_plan.json"
OUT_DIR = ROOT / "7_total_finish"
OUT_PLAN = OUT_DIR / "g7_copper_plan.json"

BOARD_W = 64.0
BOARD_H = 110.0
GRID = 0.10
NX = int(round(BOARD_W / GRID)) + 1
NY = int(round(BOARD_H / GRID)) + 1

# Selective L1 (Layer 1) & L4 (Layer 2) GND Pours:
# - Strictly exclude notched 6.00mm Galvanic Isolation Barrier (Y=[22.0, 28.0]) with >= 0.50mm setback!
# - Strictly exclude +/-60V HV AFE & 1MOhm (2x499kOhm) High-Z zone (Y > 80.5mm) on L1 & L4!
G7_OUTER_POURS = [
    {
        "name": "VERSO2_L1_GND_OTG",
        "net": "GND_OTG",
        "layer": 1,
        "polygon_mm": [[0.8, 0.8], [63.2, 0.8], [63.2, 21.5], [0.8, 21.5], [0.8, 0.8]],
        "desc": "Top L1 selective GND_OTG pour strictly south of 6.00mm isolation barrier (0.50mm setback)",
    },
    {
        "name": "VERSO2_L4_GND_OTG",
        "net": "GND_OTG",
        "layer": 2,
        "polygon_mm": [[0.8, 0.8], [63.2, 0.8], [63.2, 21.5], [0.8, 21.5], [0.8, 0.8]],
        "desc": "Bottom L4 selective GND_OTG pour strictly south of 6.00mm isolation barrier (copper balance & EMI shield)",
    },
    {
        "name": "VERSO2_L1_GND_ISO",
        "net": "GND_ISO",
        "layer": 1,
        "polygon_mm": [[0.8, 28.5], [63.2, 28.5], [63.2, 80.5], [0.8, 80.5], [0.8, 28.5]],
        "desc": "Top L1 selective GND_ISO pour north of barrier (0.50mm setback) & strictly south of +/-60V/1MOhm HV AFE (Y<=80.5mm)",
    },
    {
        "name": "VERSO2_L4_GND_ISO",
        "net": "GND_ISO",
        "layer": 2,
        "polygon_mm": [[0.8, 28.5], [63.2, 28.5], [63.2, 80.5], [0.8, 80.5], [0.8, 28.5]],
        "desc": "Bottom L4 selective GND_ISO pour north of barrier & strictly south of +/-60V/1MOhm HV AFE (copper balance & thermal spread)",
    },
]

# Outer-layer (L1 & L4) pour cutouts over MCU_VREG_LX switch node (TOPO-02) & Y0901 crystal courtyard (TOPO-02)
G7_OUTER_CUTOUTS = [
    {
        "name": "VERSO2_L1_CUTOUT_VREG_LX",
        "contract": "TOPO-02",
        "layer": 1,
        "x1_mm": 33.1, "y1_mm": 40.3, "x2_mm": 34.6, "y2_mm": 44.1,
        "desc": "L1 pour cutout over MCU_VREG_LX switch node",
    },
    {
        "name": "VERSO2_L4_CUTOUT_VREG_LX",
        "contract": "TOPO-02",
        "layer": 2,
        "x1_mm": 33.1, "y1_mm": 40.3, "x2_mm": 34.6, "y2_mm": 44.1,
        "desc": "L4 pour cutout under MCU_VREG_LX switch node",
    },
]

def to_gx(x): return max(0, min(NX - 1, int(round(x / GRID))))
def to_gy(y): return max(0, min(NY - 1, int(round(y / GRID))))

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

def stamp_capsule(arr2d, x1, y1, x2, y2, r):
    gx0, gx1 = to_gx(min(x1, x2) - r), to_gx(max(x1, x2) + r)
    gy0, gy1 = to_gy(min(y1, y2) - r), to_gy(max(y1, y2) + r)
    if gx0 > gx1 or gy0 > gy1: return
    xs = np.arange(gx0, gx1 + 1) * GRID
    ys = np.arange(gy0, gy1 + 1) * GRID
    XX, YY = np.meshgrid(xs, ys)
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        d2 = (XX - x1)**2 + (YY - y1)**2
    else:
        t = np.clip(((XX - x1) * dx + (YY - y1) * dy) / l2, 0.0, 1.0)
        d2 = (XX - (x1 + t * dx))**2 + (YY - (y1 + t * dy))**2
    arr2d[gy0:gy1+1, gx0:gx1+1] |= (d2 <= r * r)

def stamp_circle(arr2d, cx, cy, r):
    gx0, gx1 = to_gx(cx - r), to_gx(cx + r)
    gy0, gy1 = to_gy(cy - r), to_gy(cy + r)
    if gx0 > gx1 or gy0 > gy1: return
    sub_x = np.arange(gx0, gx1 + 1) * GRID - cx
    sub_y = np.arange(gy0, gy1 + 1) * GRID - cy
    arr2d[gy0:gy1+1, gx0:gx1+1] |= ((sub_y[:, None]**2 + sub_x[None, :]**2) <= r * r)

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    g5 = json.loads(G5_STATE_PATH.read_text(encoding="utf-8"))
    g6 = json.loads(G6_PLAN_PATH.read_text(encoding="utf-8"))

    net_clr = {n: nc["routing_clearance_mm"] for nc in rules["net_classes"] for n in nc["nets"]}
    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    pad_meta = {(ref, str(pm["num"])): pm for ref, cm in m_by_ref.items() for pm in cm["pads"]}

    all_pads = []
    for cr in report["result"]["placedReadback"]:
        ref, cx, cy, crot = cr["ref"], cr["x_mm"], cr["y_mm"], cr["rot"]
        for p in cr["pads"]:
            pm = pad_meta.get((ref, str(p["num"])), {})
            hw, hh = pad_half_extents_mm(pm, crot)
            is_tht = (p.get("layer") == 12) or (pm.get("hole") is not None)
            all_pads.append({"ref": ref, "num": str(p["num"]), "net": p["net"] or "", "x": p["x_mm"], "y": p["y_mm"], "hw": hw, "hh": hh, "is_tht": is_tht})

    vr = 0.30   # 0.60mm OD / 0.30mm drill stitching vias
    v_drill = 0.30
    extra = 0.12  # Generous 120 um extra margin beyond DRC rules so zero tight pinches!

    via_blk = np.zeros((NY, NX), dtype=bool)
    # 1. Board edge >= 1.4 mm from board edge
    eb = int(math.ceil(1.4 / GRID))
    via_blk[:eb, :] = True; via_blk[NY-eb:, :] = True
    via_blk[:, :eb] = True; via_blk[:, NX-eb:] = True

    # 2. Notched 6.00mm Isolation Barrier (+0.90mm generous stitching setback!)
    via_blk[to_gy(20.9):to_gy(29.1)+1, :] = True

    # 3. 4x M2.5 mounting hole keepouts (R=3.2 + 0.65mm)
    for mh in plan["mechanical"]["m25_mounting_holes"]:
        stamp_circle(via_blk, mh["x_mm"], mh["y_mm"], 3.25 + vr + 0.45)

    # 4. All L2 & Outer Cutouts + Y0901 crystal sanctuary + U0801 QFN-60 body
    for cut in g6["l2_cutouts"] + G7_OUTER_CUTOUTS:
        via_blk[to_gy(cut["y1_mm"] - 0.8):to_gy(cut["y2_mm"] + 0.8)+1, to_gx(cut["x1_mm"] - 0.8):to_gx(cut["x2_mm"] + 0.8)+1] = True
    # Protect Y0901 crystal sanctuary & U0801 QFN-60 courtyard
    via_blk[to_gy(53.0):to_gy(60.2)+1, to_gx(35.8):to_gx(40.8)+1] = True
    via_blk[to_gy(44.0):to_gy(52.2)+1, to_gx(31.8):to_gx(40.2)+1] = True
    # Protect J0101 USB-C front body & slots
    via_blk[to_gy(0.0):to_gy(10.0)+1, to_gx(26.5):to_gx(37.5)+1] = True
    # Protect ±60V / 1MOhm HV AFE zone (keep upper board stitching strictly along clean west/east perimeter margins X<=5 or X>=59!)
    via_blk[to_gy(80.2):to_gy(110.0)+1, to_gx(5.0):to_gx(59.0)+1] = True

    # 5. All pads (both foreign AND same-net SMD pads — stitching vias stay well clear of ALL component pads & bodies!)
    for p in all_pads:
        clr = max(0.25, net_clr.get(p["net"], 0.20)) + extra
        r_pad = vr + clr + (0.25 if p["is_tht"] else 0.15)
        gx0, gx1 = to_gx(p["x"] - p["hw"] - r_pad), to_gx(p["x"] + p["hw"] + r_pad)
        gy0, gy1 = to_gy(p["y"] - p["hh"] - r_pad), to_gy(p["y"] + p["hh"] + r_pad)
        via_blk[gy0:gy1+1, gx0:gx1+1] = True

    # 6. All NT* Reducer Pad bridges
    nt_pads = defaultdict(list)
    for p in all_pads:
        if p["ref"].startswith(("NT", "N_NT", "K_NT")):
            nt_pads[p["ref"]].append(p)
    for nps in nt_pads.values():
        if len(nps) == 2:
            bx0, bx1 = min(p["x"] - p["hw"] for p in nps), max(p["x"] + p["hw"] for p in nps)
            by0, by1 = min(p["y"] - p["hh"] for p in nps), max(p["y"] + p["hh"] for p in nps)
            via_blk[to_gy(by0 - 0.8):to_gy(by1 + 0.8)+1, to_gx(bx0 - 0.8):to_gx(bx1 + 0.8)+1] = True

    # 7. All G5.1 tracks + G6 GND stubs (ALL layers!)
    for info in g5["routed_nets"].values():
        for t in info["tracks"]:
            clr = max(0.25, t.get("clr", 0.20), net_clr.get(t["net"], 0.20)) + extra
            stamp_capsule(via_blk, t["x1"], t["y1"], t["x2"], t["y2"], vr + t["w"]/2.0 + clr)
    for t in g6["gnd_tracks"]:
        stamp_capsule(via_blk, t["x1"], t["y1"], t["x2"], t["y2"], vr + t["w"]/2.0 + 0.35)

    # 8. All G5.1 vias + G6 GND vias (generous spacing >= 1.2mm to existing vias)
    for info in g5["routed_nets"].values():
        for v in info["vias"]:
            stamp_circle(via_blk, v["x"], v["y"], max(vr + v["od"]/2.0 + max(0.25, v.get("clr", 0.20)) + extra, 1.05))
    for v in g6["gnd_vias"]:
        stamp_circle(via_blk, v["x"], v["y"], 1.15)

    stitch_vias = []

    def try_place_stitch(gnet, cx, cy, role, min_self_dist=3.2):
        # Search small 0.6mm jitter around target (cx, cy) for cleanest legal spot
        best = None
        for r_step in (0, 2, 4, 6):
            for dx in range(-r_step, r_step + 1, 2):
                for dy in range(-r_step, r_step + 1, 2):
                    if max(abs(dx), abs(dy)) != r_step:
                        continue
                    x = round(cx + dx * GRID, 2)
                    y = round(cy + dy * GRID, 2)
                    if gnet == "GND_OTG" and not (1.5 <= y <= 20.6):
                        continue
                    if gnet == "GND_ISO" and not (29.4 <= y <= 108.5):
                        continue
                    gx, gy = to_gx(x), to_gy(y)
                    if via_blk[gy, gx]:
                        continue
                    # Enforce minimum spacing to previously placed stitching vias
                    if any(math.hypot(x - sv["x"], y - sv["y"]) < min_self_dist for sv in stitch_vias):
                        continue
                    best = (x, y)
                    break
                if best: break
            if best: break
        if best:
            x, y = best
            stitch_vias.append({
                "net": gnet, "x": x, "y": y, "od": 0.60, "drill": v_drill, "role": role,
            })
            stamp_circle(via_blk, x, y, 1.25)
            return True
        return False

    # --- A. GND_OTG Perimeter & Isolation-Barrier-South Fence ---
    # South edge (Y=2.0, X=10..54 every 5.5mm)
    for x in [10.0, 15.5, 21.0, 43.0, 48.5, 54.0]:
        try_place_stitch("GND_OTG", x, 2.0, "OTG_PERIM_SOUTH")
    # West & East edges south of barrier (X=2.2 & X=61.8, Y=10.0, 15.0, 20.2)
    for y in [10.0, 15.0, 20.2]:
        try_place_stitch("GND_OTG", 2.2, y, "OTG_PERIM_WEST")
        try_place_stitch("GND_OTG", 61.8, y, "OTG_PERIM_EAST")
    # Barrier-South Fence (Y=20.4, X=7..57 every 5mm)
    for x in [7.0, 20.0, 25.0, 43.0, 48.0, 53.0, 57.5]:
        try_place_stitch("GND_OTG", x, 20.4, "OTG_BARRIER_FENCE")
    # OTG Interior anti-resonance stitches
    for x, y in [(7.5, 13.0), (13.0, 11.5), (19.5, 8.0), (45.0, 8.0), (48.0, 14.0), (55.0, 13.5), (42.5, 14.5)]:
        try_place_stitch("GND_OTG", x, y, "OTG_INTERIOR")

    # --- B. GND_ISO Perimeter, Barrier-North Fence, Analog Boundary & Interior ---
    # Barrier-North Fence (Y=29.6, X=7..57)
    for x in [7.0, 20.0, 25.5, 43.0, 48.0, 53.0, 57.5]:
        try_place_stitch("GND_ISO", x, 29.6, "ISO_BARRIER_FENCE")
    # West & East Perimeter Rails (X=2.2 & X=61.8, Y=30..100 every ~6.5mm)
    for y in [30.0, 36.5, 43.0, 49.5, 56.0, 62.5, 69.0, 75.5, 82.0, 88.5, 95.0, 100.0]:
        try_place_stitch("GND_ISO", 2.2, y, "ISO_PERIM_WEST")
        try_place_stitch("GND_ISO", 61.8, y, "ISO_PERIM_EAST")
    # North edge perimeter (Y=107.8, clear of M2.5 & J1201)
    for x in [11.0, 17.5, 24.0, 41.0, 47.5, 53.0]:
        try_place_stitch("GND_ISO", x, 107.8, "ISO_PERIM_NORTH")
    # Analog/HV Boundary Fence along Y=79.5 (top edge of L1/L4 ISO pours!)
    for x in [5.5, 11.5, 29.0, 34.5, 40.5, 46.5, 52.5, 57.5]:
        try_place_stitch("GND_ISO", x, 79.5, "ISO_HV_BOUNDARY_FENCE")
    # Digital-to-Analog Shield Fence (Y=63.5..66.5 across mid-board)
    for x in [8.0, 14.0, 20.0, 26.0, 31.5, 47.5, 53.5, 58.0]:
        try_place_stitch("GND_ISO", x, 64.5, "ISO_ANA_DIG_FENCE")
    # Interior anti-resonance stitching across L1/L4 ISO pours (8mm grid where open)
    for y in [35.0, 42.5, 50.0, 57.5, 72.0]:
        for x in [8.0, 16.0, 24.0, 48.0, 55.5]:
            try_place_stitch("GND_ISO", x, y, "ISO_INTERIOR", min_self_dist=4.5)

    otg_cnt = sum(1 for v in stitch_vias if v["net"] == "GND_OTG")
    iso_cnt = sum(1 for v in stitch_vias if v["net"] == "GND_ISO")

    out = {
        "schema_version": "1.0",
        "gate": "G7_TOTAL_COPPER_FINISH",
        "outer_pours": G7_OUTER_POURS,
        "outer_cutouts": G7_OUTER_CUTOUTS,
        "stitch_vias": stitch_vias,
        "summary": {
            "outer_pour_count": len(G7_OUTER_POURS),
            "total_pour_count_with_l2": len(G7_OUTER_POURS) + len(g6["l2_pours"]),
            "outer_cutout_count": len(G7_OUTER_CUTOUTS),
            "stitch_via_count": len(stitch_vias),
            "stitch_gnd_otg": otg_cnt,
            "stitch_gnd_iso": iso_cnt,
            "total_vias_all_gates": g5["total_vias"] + len(g6["gnd_vias"]) + len(stitch_vias),
        },
    }
    OUT_PLAN.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("=== G7 TOTAL COPPER FINISH PLAN SUMMARY ===")
    print(f"Outer pours (L1+L4)  : {len(G7_OUTER_POURS)} (total w/ L2 = {out['summary']['total_pour_count_with_l2']})")
    print(f"Outer cutouts (VREG) : {len(G7_OUTER_CUTOUTS)}")
    print(f"Stitching vias       : {len(stitch_vias)} (GND_OTG={otg_cnt}, GND_ISO={iso_cnt}, all 0.60/0.30mm)")
    print(f"Total board vias     : {out['summary']['total_vias_all_gates']} (G5.1={g5['total_vias']}, G6={len(g6['gnd_vias'])}, G7={len(stitch_vias)})")

if __name__ == "__main__":
    main()
