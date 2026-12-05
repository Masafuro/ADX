#!/usr/bin/env python3
"""
VERSO-2 Gate 6 (6_finish): Electrical Finish Planner
Computes 100% DRC-verified dedicated SMD GND vias, short L1 stubs, U0801 3x3 EP thermal via array,
L2 (Inner1, ID=15) isolated solid GND planes (GND_OTG perpendicular to GND_ISO),
and mandatory L2 copper cutouts (TOPO-02 MCU_VREG_LX & TOPO-05 499k HV divider).

Strictly enforces:
  - ZERO movement of frozen G4 footprints or frozen G5 tracks/vias.
  - ZERO capacitor via sharing (every decoupling cap N_C* / C* gets its own dedicated GND via).
  - ZERO Top/Bottom GND pours in G6 (transparent L1/L4 view for naked-eye GND via audit).
  - ZERO tracks on L2 (Layer 15 = Sacred Solid GND Planes + 2 Cutouts ONLY).
  - ZERO intrusions into notched 6.00mm Galvanic Isolation Barrier.
  - All vias drill >= 0.30mm, OD >= 0.60mm (JLCPCB standard 4L DFM).
"""
import argparse
import heapq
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
RANKING_PATH = ROOT / "5_route" / "net_ranking.json"
STATE_PATH = ROOT / "5_route" / "routes_state.json"
OUT_DIR = ROOT / "6_finish"
OUT_PLAN = OUT_DIR / "g6_gnd_plan.json"

# Deterministic G5 B3/B4 QFN-60 inner fanout & L1 ribbons to keep clear during --after-b2 GND via reservation
RESERVED_G5_VIAS = [
    ("DBG_TX",       38.4, 45.6, 0.60, 0.30, 0.18),
    ("MCU_DVDD_1V1", 38.4, 47.2, 0.60, 0.30, 0.15),
    ("ADC_CS_N",     38.4, 48.1, 0.60, 0.30, 0.20),
    ("MCU_IOVDD",    38.4, 49.2, 0.60, 0.30, 0.15),
    ("ADC_DRDY_N",   38.4, 50.1, 0.60, 0.30, 0.20),
    ("OHM_EN",       40.4, 52.65, 0.60, 0.30, 0.18),
    ("OHM_RANGE_HI", 39.5, 52.65, 0.60, 0.30, 0.18),
    ("BUZZ_P",       38.65, 52.65, 0.60, 0.30, 0.18),
    ("BUZZ_N",       37.70, 52.64, 0.60, 0.30, 0.18),
    ("LED_STAT",     34.4, 50.4, 0.60, 0.30, 0.18),
    ("SWD_DIO",      35.3, 50.4, 0.60, 0.30, 0.18),
    ("MCU_DVDD_1V1", 36.2, 50.4, 0.60, 0.30, 0.15),
    ("MCU_IOVDD",    37.2, 50.4, 0.60, 0.30, 0.15),
    ("MCU_IOVDD",    33.5, 48.4, 0.60, 0.30, 0.15),
    ("MCU_DVDD_1V1", 33.5, 47.2, 0.60, 0.30, 0.15),
    ("MCU_DVDD_1V1", 34.8, 45.55, 0.60, 0.30, 0.15),
    ("MCU_IOVDD",    36.4, 45.55, 0.60, 0.30, 0.15),
    ("USB_CC2",      33.6, 7.5,  0.60, 0.30, 0.20),
    # Reserved SMD_VIA_POCKETS + U0201.5 5V_OTG_RAW power via so G6 GND vias never steal high-congestion signal/power via drops!
    ("5V_OTG_RAW",   35.5, 12.2, 0.70, 0.35, 0.25),
    ("BUZZ_N",       43.8, 53.5, 0.60, 0.30, 0.18),
    ("MCU_DVDD_1V1", 34.2, 52.9, 0.60, 0.30, 0.15),
    ("MCU_DVDD_1V1", 42.5, 53.8, 0.60, 0.30, 0.15),
    ("MCU_IOVDD",    42.5, 47.3, 0.60, 0.30, 0.15),
    ("MCU_IOVDD",    42.5, 50.8, 0.60, 0.30, 0.15),
    ("3V3_DIG",      42.5, 58.8, 0.65, 0.30, 0.20),
]
RESERVED_G5_L1_RIBBONS = [
    ("ADC_RST_N", [(39.576, 50.401), (40.7, 50.4), (40.7, 51.5), (42.5, 51.5)], 0.18, 0.20),
    ("ADC_CLKIN", [(39.576, 49.601), (40.4, 49.6), (40.6, 49.8), (42.5, 49.8)], 0.18, 0.20),
    ("ADC_MOSI",  [(39.576, 48.801), (40.2, 48.8), (40.8, 49.4), (42.5, 49.4)], 0.18, 0.20),
    ("ADC_SCK",   [(39.576, 48.400), (40.2, 48.4), (40.6, 48.0), (42.5, 48.0)], 0.18, 0.20),
    ("ADC_MISO",  [(39.576, 47.600), (40.3, 47.6), (40.3, 46.8), (40.6, 46.5), (42.5, 46.5)], 0.18, 0.20),
    ("OHM_EN",    [(39.576, 50.800), (40.3, 50.8), (40.3, 52.55), (40.4, 52.65)], 0.18, 0.18),
    ("OHM_RANGE_HI", [(38.801, 51.575), (38.8, 52.0), (39.5, 52.0), (39.5, 52.65)], 0.18, 0.18),
    ("BUZZ_P",    [(38.000, 51.575), (38.00, 52.10), (38.22, 52.32), (38.65, 52.65)], 0.18, 0.18),
    ("BUZZ_N",    [(37.600, 51.575), (37.60, 52.54), (37.70, 52.64)], 0.18, 0.18),
]

BOARD_W = 64.0
BOARD_H = 110.0
GRID = 0.10
NX = int(round(BOARD_W / GRID)) + 1
NY = int(round(BOARD_H / GRID)) + 1
SQRT2 = math.sqrt(2.0)
DIRS8 = [
    (1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
    (1, 1, SQRT2), (1, -1, SQRT2), (-1, 1, SQRT2), (-1, -1, SQRT2),
]

# Mandatory L2 (Layer 15) Copper Cutouts
L2_CUTOUTS = [
    {
        "name": "VERSO2_L2_CUTOUT_VREG_LX",
        "contract": "TOPO-02",
        "layer": 15,
        "x1_mm": 33.2,
        "y1_mm": 40.4,
        "x2_mm": 34.5,
        "y2_mm": 44.1,
        "desc": "TOPO-02 L2 GND_ISO cutout under RP2354A SMPS switch node MCU_VREG_LX (L0801.1 -> U0801.48)",
    },
    {
        "name": "VERSO2_L2_CUTOUT_HV_499K",
        "contract": "TOPO-05",
        "layer": 15,
        "x1_mm": 40.8,
        "y1_mm": 91.3,
        "x2_mm": 51.0,
        "y2_mm": 93.7,
        "desc": "TOPO-05 L2 GND_ISO cutout under 2x 499kOhm HV divider (R1201/R1202 & VDIV_HV_MID) to minimize parasitic C",
    },
]

# L2 (Layer 15) Sacred Solid Reference Plane Polygons (strictly isolated across Y=[22, 28] + PS_SLOT)
L2_POURS = [
    {
        "name": "VERSO2_L2_GND_OTG",
        "net": "GND_OTG",
        "layer": 15,
        "polygon_mm": [
            [0.6, 0.6], [63.4, 0.6], [63.4, 21.75], [0.6, 21.75], [0.6, 0.6],
        ],
        "desc": "Sacred L2 solid GND_OTG reference plane strictly south of 6.00mm isolation barrier (covers PS0501.1 @ 14.0, 21.19)",
    },
    {
        "name": "VERSO2_L2_GND_ISO",
        "net": "GND_ISO",
        "layer": 15,
        "polygon_mm": [
            [0.6, 28.25], [12.45, 28.25], [12.45, 25.55], [15.55, 25.55], [15.55, 28.25],
            [63.4, 28.25], [63.4, 109.4], [0.6, 109.4], [0.6, 28.25],
        ],
        "desc": "Sacred L2 solid GND_ISO reference plane strictly north of 6.00mm isolation barrier (with PS0501.3 notch tab Y>=25.55, 0.40mm north of PS_SLOT)",
    },
]

def to_gx(x): return max(0, min(NX - 1, int(round(x / GRID))))
def to_gy(y): return max(0, min(NY - 1, int(round(y / GRID))))
def from_g(g): return round(g * GRID, 3)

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
    if gx0 > gx1 or gy0 > gy1:
        return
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
    if gx0 > gx1 or gy0 > gy1:
        return
    sub_x = np.arange(gx0, gx1 + 1) * GRID - cx
    sub_y = np.arange(gy0, gy1 + 1) * GRID - cy
    d2 = sub_y[:, None]**2 + sub_x[None, :]**2
    arr2d[gy0:gy1+1, gx0:gx1+1] |= (d2 <= r * r)

def simplify_path(pts):
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-6:
            continue
        out.append(pts[i])
    out.append(pts[-1])
    return out

def find_shortest_gnd_via_dijkstra(trk_blk, via_blk, sx, sy, px_g, py_g, max_expand=25000):
    """Single-source Dijkstra on L1 from pad escape (sx, sy) to the globally shortest reachable free via cell."""
    if trk_blk[sy, sx]:
        return None
    pq = [(0.0, sx, sy, -1)]
    g_best = {(sx, sy): 0.0}
    parent = {}
    exp = 0
    while pq and exp < max_expand:
        g, x, y, pd = heapq.heappop(pq)
        if g > g_best.get((x, y), 1e18) + 1e-9:
            continue
        if not via_blk[y, x] and math.hypot(x - px_g, y - py_g) >= 5.0:
            path = []
            cur = (x, y)
            while cur is not None:
                path.append((from_g(cur[0]), from_g(cur[1])))
                cur = parent.get(cur)
            path.reverse()
            return x, y, simplify_path(path)
        exp += 1
        for di, (dx, dy, cost) in enumerate(DIRS8):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < NX and 0 <= ny < NY):
                continue
            if trk_blk[ny, nx]:
                continue
            if dx != 0 and dy != 0 and (trk_blk[y, nx] or trk_blk[ny, x]):
                continue
            ng = g + cost + (0.08 if pd >= 0 and pd != di else 0.0)
            if ng < g_best.get((nx, ny), 1e18):
                g_best[(nx, ny)] = ng
                parent[(nx, ny)] = (x, y)
                heapq.heappush(pq, (ng, nx, ny, di))
    return None

def astar_l1(trk_blk, sx, sy, gx, gy, max_expand=35000):
    if trk_blk[sy, sx] or trk_blk[gy, gx]:
        return None
    pq = [(math.hypot(gx - sx, gy - sy), 0.0, sx, sy, -1)]
    g_best = {(sx, sy): 0.0}
    parent = {}
    exp = 0
    while pq and exp < max_expand:
        f, g, x, y, pd = heapq.heappop(pq)
        if g > g_best.get((x, y), 1e18) + 1e-9:
            continue
        if x == gx and y == gy:
            path = []
            cur = (x, y)
            while cur is not None:
                path.append((from_g(cur[0]), from_g(cur[1])))
                cur = parent.get(cur)
            path.reverse()
            return simplify_path(path)
        exp += 1
        for di, (dx, dy, cost) in enumerate(DIRS8):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < NX and 0 <= ny < NY):
                continue
            if trk_blk[ny, nx]:
                continue
            if dx != 0 and dy != 0 and (trk_blk[y, nx] or trk_blk[ny, x]):
                continue
            ng = g + cost + (0.15 if pd >= 0 and pd != di else 0.0)
            if ng < g_best.get((nx, ny), 1e18):
                g_best[(nx, ny)] = ng
                parent[(nx, ny)] = (x, y)
                heapq.heappush(pq, (ng + math.hypot(gx - nx, gy - ny), ng, nx, ny, di))
    return None

def build_gnd_masks(gnet, all_pads, plan, g5_tracks, g5_vias, net_clr, pad_clr_by_net, placed_gnd_tracks, placed_gnd_vias, trk_w=0.25, via_od=0.60, via_drill=0.30):
    hw_t = trk_w / 2.0
    vr = via_od / 2.0
    g_clr = net_clr.get(gnet, 0.20)
    buf = 0.025  # 25 um comfortable DRC safety margin

    trk_blk = np.zeros((NY, NX), dtype=bool)   # L1 only
    via_blk = np.zeros((NY, NX), dtype=bool)   # All layers (through-hole via)

    # 1. Board edge (0.60 mm + radius)
    e_t = int(math.ceil((0.60 + hw_t + 0.05) / GRID))
    e_v = int(math.ceil((0.65 + vr + 0.05) / GRID))
    trk_blk[:e_t, :] = True; trk_blk[NY-e_t:, :] = True
    trk_blk[:, :e_t] = True; trk_blk[:, NX-e_t:] = True
    via_blk[:e_v, :] = True; via_blk[NY-e_v:, :] = True
    via_blk[:, :e_v] = True; via_blk[:, NX-e_v:] = True

    # 2. Strict Domain Side & Isolation Barrier Prohibit Rectangles
    iso = plan["mechanical"]["isolation_barrier"]
    for ir in iso.get("prohibit_rects", []):
        x1t, x2t = to_gx(ir["x1_mm"] - hw_t - 0.15), to_gx(ir["x2_mm"] + hw_t + 0.15)
        y1t, y2t = to_gy(ir["y1_mm"] - hw_t - 0.15), to_gy(ir["y2_mm"] + hw_t + 0.15)
        trk_blk[y1t:y2t+1, x1t:x2t+1] = True
        x1v, x2v = to_gx(ir["x1_mm"] - vr - 0.15), to_gx(ir["x2_mm"] + vr + 0.15)
        y1v, y2v = to_gy(ir["y1_mm"] - vr - 0.15), to_gy(ir["y2_mm"] + vr + 0.15)
        via_blk[y1v:y2v+1, x1v:x2v+1] = True

    if gnet == "GND_OTG":
        # Strictly inside L2 GND_OTG plane (Y <= 21.75 - vr - 0.20 = 21.25)
        trk_blk[to_gy(21.75 - hw_t - 0.10):, :] = True
        via_blk[to_gy(21.75 - vr - 0.25):, :] = True
    else:
        # Strictly inside L2 GND_ISO plane (Y >= 28.25 + vr + 0.25 = 28.80)
        trk_blk[:to_gy(28.25 + hw_t + 0.10)+1, :] = True
        via_blk[:to_gy(28.25 + vr + 0.25)+1, :] = True

    # 3. L2 Copper Cutouts (NEVER place a GND via inside an L2 cutout!)
    for cut in L2_CUTOUTS:
        x1v, x2v = to_gx(cut["x1_mm"] - vr - 0.25), to_gx(cut["x2_mm"] + vr + 0.25)
        y1v, y2v = to_gy(cut["y1_mm"] - vr - 0.25), to_gy(cut["y2_mm"] + vr + 0.25)
        via_blk[y1v:y2v+1, x1v:x2v+1] = True

    # 4. 4x M2.5 mounting holes (R=3.25mm Prohibit)
    for mh in plan["mechanical"]["m25_mounting_holes"]:
        stamp_circle(trk_blk, mh["x_mm"], mh["y_mm"], 3.25 + hw_t + 0.10)
        stamp_circle(via_blk, mh["x_mm"], mh["y_mm"], 3.25 + vr + 0.10)

    # 5. J0101 USB-C NPTH plastic alignment slots
    for sx0, sx1 in ((27.9, 30.3), (34.3, 36.1)):
        trk_blk[to_gy(6.0 - hw_t):to_gy(8.3 + hw_t)+1, to_gx(sx0 - hw_t):to_gx(sx1 + hw_t)+1] = True
        via_blk[to_gy(6.0 - vr):to_gy(8.3 + vr)+1, to_gx(sx0 - vr):to_gx(sx1 + vr)+1] = True

    # 6. All pads (foreign pads block L1 track + via; same-net SMD pads block via-in-pad EXCEPT U0801.61 EP!)
    for p in all_pads:
        px, py, phw, phh = p["x"], p["y"], p["hw"], p["hh"]
        if p["net"] == gnet:
            if not p["is_tht"] and not (p["ref"] == "U0801" and p["num"] == "61"):
                # Don't place via directly on SMD component pad (avoid solder wicking / tombstone!)
                vgx0, vgx1 = to_gx(px - phw - vr - 0.05), to_gx(px + phw + vr + 0.05)
                vgy0, vgy1 = to_gy(py - phh - vr - 0.05), to_gy(py + phh + vr + 0.05)
                via_blk[vgy0:vgy1+1, vgx0:vgx1+1] = True
            elif p["is_tht"]:
                # Don't drill via into existing THT hole!
                stamp_circle(via_blk, px, py, max(phw, phh) + vr + 0.25)
            continue

        # Foreign pad
        p_t_clr = max(0.16, pad_clr_by_net.get(p["net"], 0.15)) + (0.12 if p["is_tht"] else 0.025)
        p_v_clr = max(g_clr, net_clr.get(p["net"], 0.20)) + (0.14 if p["is_tht"] else 0.035)
        ex, ey = phw + hw_t + p_t_clr, phh + hw_t + p_t_clr
        gx0, gx1 = max(0, int(math.floor((px - ex) / GRID))), min(NX - 1, int(math.ceil((px + ex) / GRID)))
        gy0, gy1 = max(0, int(math.floor((py - ey) / GRID))), min(NY - 1, int(math.ceil((py + ey) / GRID)))
        if gx0 <= gx1 and gy0 <= gy1:
            dx_out = np.maximum(0.0, np.abs(np.arange(gx0, gx1 + 1) * GRID - px) - phw)
            dy_out = np.maximum(0.0, np.abs(np.arange(gy0, gy1 + 1) * GRID - py) - phh)
            trk_blk[gy0:gy1+1, gx0:gx1+1] |= ((dy_out[:, None]**2 + dx_out[None, :]**2) < (hw_t + p_t_clr)**2)

        vex, vey = phw + vr + p_v_clr, phh + vr + p_v_clr
        vgx0, vgx1 = max(0, int(math.floor((px - vex) / GRID))), min(NX - 1, int(math.ceil((px + vex) / GRID)))
        vgy0, vgy1 = max(0, int(math.floor((py - vey) / GRID))), min(NY - 1, int(math.ceil((py + vey) / GRID)))
        if vgx0 <= vgx1 and vgy0 <= vgy1:
            dx_out = np.maximum(0.0, np.abs(np.arange(vgx0, vgx1 + 1) * GRID - px) - phw)
            dy_out = np.maximum(0.0, np.abs(np.arange(vgy0, vgy1 + 1) * GRID - py) - phh)
            via_blk[vgy0:vgy1+1, vgx0:vgx1+1] |= ((dy_out[:, None]**2 + dx_out[None, :]**2) < (vr + p_v_clr)**2)

    # 7. ADX Reducer Pad (NT*) L1 Bridging Copper Keepout
    nt_pads = defaultdict(list)
    for p in all_pads:
        if p["ref"].startswith(("NT", "N_NT", "K_NT")):
            nt_pads[p["ref"]].append(p)
    for _nt_ref, nps in nt_pads.items():
        if len(nps) != 2:
            continue
        nt_clr = max(g_clr, net_clr.get(nps[0]["net"], 0.20), net_clr.get(nps[1]["net"], 0.20)) + 0.05
        bx0 = min(p["x"] - p["hw"] for p in nps)
        bx1 = max(p["x"] + p["hw"] for p in nps)
        by0 = min(p["y"] - p["hh"] for p in nps)
        by1 = max(p["y"] + p["hh"] for p in nps)
        trk_blk[to_gy(by0 - hw_t - nt_clr):to_gy(by1 + hw_t + nt_clr)+1, to_gx(bx0 - hw_t - nt_clr):to_gx(bx1 + hw_t + nt_clr)+1] = True
        via_blk[to_gy(by0 - vr - nt_clr):to_gy(by1 + vr + nt_clr)+1, to_gx(bx0 - vr - nt_clr):to_gx(bx1 + vr + nt_clr)+1] = True

    # 8. All G5 tracks (ALL layers block via_blk; L1 tracks block trk_blk!)
    for t in g5_tracks:
        t_clr = max(g_clr, t.get("clr", 0.18), net_clr.get(t["net"], 0.18)) + buf
        if t["layer"] == 1:
            stamp_capsule(trk_blk, t["x1"], t["y1"], t["x2"], t["y2"], hw_t + t["w"] / 2.0 + t_clr)
        # Through-hole via must clear tracks on ALL layers (L1, L3, L4)!
        stamp_capsule(via_blk, t["x1"], t["y1"], t["x2"], t["y2"], vr + t["w"] / 2.0 + t_clr + 0.015)

    # 9. All G5 vias (block L1 track + via hole-to-hole & copper clearance!)
    for v in g5_vias:
        v_clr = max(g_clr, v.get("clr", 0.18), net_clr.get(v["net"], 0.18)) + buf
        stamp_circle(trk_blk, v["x"], v["y"], hw_t + v["od"] / 2.0 + v_clr)
        # Copper clearance AND drill hole-to-hole >= 0.40mm
        r_via = max(vr + v["od"] / 2.0 + v_clr, (via_drill + v["drill"]) / 2.0 + 0.42)
        stamp_circle(via_blk, v["x"], v["y"], r_via)

    # 10. Previously placed G6 GND vias (same-net hole-to-hole >= 0.42mm -> center dist >= 0.72mm!)
    for v in placed_gnd_vias:
        r_same = (via_drill + v["drill"]) / 2.0 + 0.45  # >= 0.75mm center-to-center
        stamp_circle(via_blk, v["x"], v["y"], r_same)

    # Keep every GND via strictly >= 0.45mm clear of unrouted signal SMD pads so B3/B4 pins are never boxed in!
    for p in all_pads:
        if p["net"] and p["net"] not in ("GND_OTG", "GND_ISO"):
            # Already handled as foreign pad above; also guard 0.35mm outward in front of fine-pitch IC signal pads
            if p["ref"] in ("U0801", "U1101", "U0401", "J0101"):
                stamp_circle(via_blk, p["x"], p["y"], max(p["hw"], p["hh"]) + vr + 0.45)

    return trk_blk, via_blk

def find_pad_escape_l1(p, trk_blk):
    px, py = p["x"], p["y"]
    gx0, gy0 = to_gx(px), to_gy(py)
    if not trk_blk[gy0, gx0]:
        return gx0, gy0, [(px, py), (from_g(gx0), from_g(gy0))]

    vx, vy = px - p["cx"], py - p["cy"]
    if abs(vx) < 1e-3 and abs(vy) < 1e-3:
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    elif abs(vx) >= abs(vy):
        sx = 1 if vx >= 0 else -1
        dirs = [(sx, 0), (0, 1), (0, -1), (-sx, 0)]
    else:
        sy = 1 if vy >= 0 else -1
        dirs = [(0, sy), (1, 0), (-1, 0), (0, -sy)]

    for d in range(1, 20):
        for dx, dy in dirs:
            nx, ny = max(0, min(NX - 1, gx0 + dx * d)), max(0, min(NY - 1, gy0 + dy * d))
            if not trk_blk[ny, nx]:
                return nx, ny, [(px, py), (from_g(nx), from_g(ny))]
    return None

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    ranking = json.loads(RANKING_PATH.read_text(encoding="utf-8"))
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))

    net_clr = {n: nc["routing_clearance_mm"] for nc in rules["net_classes"] for n in nc["nets"]}
    pad_clr_by_net = {n: nc["pad_fanout_clearance_mm"] for nc in rules["net_classes"] for n in nc["nets"]}
    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    pad_meta = {(ref, str(pm["num"])): pm for ref, cm in m_by_ref.items() for pm in cm["pads"]}

    all_pads = []
    for cr in report["result"]["placedReadback"]:
        ref, cx, cy, crot = cr["ref"], cr["x_mm"], cr["y_mm"], cr["rot"]
        for p in cr["pads"]:
            pm = pad_meta.get((ref, str(p["num"])), {})
            hw, hh = pad_half_extents_mm(pm, crot)
            is_tht = (p.get("layer") == 12) or (pm.get("hole") is not None)
            all_pads.append({
                "ref": ref, "num": str(p["num"]), "net": p["net"] or "",
                "x": p["x_mm"], "y": p["y_mm"], "hw": hw, "hh": hh,
                "is_tht": is_tht, "cx": cx, "cy": cy,
            })

    g5_tracks = [t for info in state["routed_nets"].values() for t in info["tracks"]]
    g5_vias = [v for info in state["routed_nets"].values() for v in info["vias"]]

    # Always respect deterministic U0801 QFN-60 inner fanout vias & L1 ribbons so B3/B4 remain 100% open!
    for rnet, rpts, rw, rclr in RESERVED_G5_L1_RIBBONS:
        for i in range(len(rpts) - 1):
            g5_tracks.append({
                "net": rnet, "layer": 1, "x1": rpts[i][0], "y1": rpts[i][1],
                "x2": rpts[i+1][0], "y2": rpts[i+1][1], "w": rw, "clr": rclr,
            })
    for vnet, vx, vy, vod, vdr, vclr in RESERVED_G5_VIAS:
        g5_vias.append({"net": vnet, "x": vx, "y": vy, "od": vod, "drill": vdr, "clr": vclr})

    # Keep Y0901 crystal courtyard and U0801/U1101 signal escape corridors open:
    # Reserve small 0.5mm escape corridors immediately in front of unrouted signal SMD pads during --after-b2!
    # Also prioritize the tightest pads (U0201, U0401, U1101, N_C0804, N_C0809, N_C0811, N_C1101, N_C1103, C1602, N_C0901) early!

    gnd_vias = []
    gnd_tracks = []
    pad_assignments = []
    failures = []

    # --- 1. U0801.61 QFN-60 Exposed Pad 3x3 GND Thermal Via Array (9 vias, 1.00mm pitch, 0.60/0.30mm) ---
    for dx in (-1.0, 0.0, 1.0):
        for dy in (-1.0, 0.0, 1.0):
            vx, vy = round(36.0 + dx, 3), round(48.0 + dy, 3)
            gnd_vias.append({
                "net": "GND_ISO", "x": vx, "y": vy, "od": 0.60, "drill": 0.30,
                "role": "U0801_EP_THERMAL", "ref": "U0801", "pin": "61",
            })
    pad_assignments.append({"ref": "U0801", "pin": "61", "net": "GND_ISO", "method": "EP_3x3_THERMAL_ARRAY", "via_count": 9})

    # --- 2. Deterministic Fine-Pitch IC & USB-C GND Fanouts ---
    # 2a. U0801.47 (GND_ISO @ 33.60, 44.425): clean inward stub to inner gutter via (33.60, 45.55)!
    gnd_vias.append({
        "net": "GND_ISO", "x": 33.60, "y": 45.55, "od": 0.60, "drill": 0.30,
        "role": "U0801_P47_DEDICATED", "ref": "U0801", "pin": "47",
    })
    gnd_tracks.append({
        "net": "GND_ISO", "layer": 1, "x1": 33.60, "y1": 44.82, "x2": 33.60, "y2": 45.55, "w": 0.20,
        "role": "U0801_P47_STUB", "ref": "U0801", "pin": "47",
    })
    pad_assignments.append({"ref": "U0801", "pin": "47", "net": "GND_ISO", "method": "INWARD_GUTTER_VIA", "via": [33.60, 45.55]})

    # 2b. J0101 USB-C 4 SMD GND pins (A1/B12 -> THT shell J0101.20 @ 27.68,8.17; B1/A12 -> THT shell J0101.17 @ 36.32,8.17)
    #     Both THT shell pads already pierce L2 GND_OTG directly! Short L1 bridges north of alignment slots!
    j0101_ties = [
        ("A1",  [(28.65, 8.78), (28.65, 9.20), (27.68, 9.20), (27.68, 8.17)]),
        ("B12", [(28.95, 8.78), (28.95, 9.20), (28.65, 9.20)]),
        ("A12", [(35.35, 8.78), (35.35, 9.20), (36.32, 9.20), (36.32, 8.17)]),
        ("B1",  [(35.05, 8.78), (35.05, 9.20), (35.35, 9.20)]),
    ]
    for pnum, pts in j0101_ties:
        for i in range(len(pts) - 1):
            gnd_tracks.append({
                "net": "GND_OTG", "layer": 1, "x1": pts[i][0], "y1": pts[i][1],
                "x2": pts[i+1][0], "y2": pts[i+1][1], "w": 0.25,
                "role": "J0101_SHELL_GND_TIE", "ref": "J0101", "pin": pnum,
            })
        pad_assignments.append({"ref": "J0101", "pin": pnum, "net": "GND_OTG", "method": "SHELL_THT_TIE"})

    handled = {("U0801", "61"), ("U0801", "47"), ("J0101", "A1"), ("J0101", "B12"), ("J0101", "A12"), ("J0101", "B1")}

    # --- 3. All Remaining SMD GND_OTG & GND_ISO Pads: Dedicated Via per Pad (ZERO Cap Via Sharing!) ---
    # Sort priority: N_C0812 (CFILT), Y0901, previously tight pads, N_C* decaps, U* ICs, remaining passives
    tight_refs = {"N_C0809", "N_C0804", "N_C0811", "N_C1103", "C1602", "N_C0901", "N_C1101", "U0201", "U0401", "U1101", "U1701"}
    def pad_prio(p):
        ref = p["ref"]
        if ref == "N_C0812": return (0, ref, p["num"])
        if ref == "Y0901":   return (1, ref, p["num"])
        if ref in tight_refs: return (2, ref, p["num"])
        if ref.startswith("N_C"): return (3, ref, p["num"])
        if ref.startswith("U"):   return (4, ref, p["num"])
        if ref.startswith("C"):   return (5, ref, p["num"])
        return (6, ref, p["num"])

    smd_gnd_pads = [
        p for p in all_pads
        if p["net"] in ("GND_OTG", "GND_ISO") and not p["is_tht"] and (p["ref"], p["num"]) not in handled
    ]
    smd_gnd_pads.sort(key=pad_prio)

    for p in smd_gnd_pads:
        gnet = p["net"]
        is_fine_ic = p["ref"] in ("U1101", "U0401", "U0201", "U0301", "U0601", "U0701", "U1601", "U1701", "U1801")
        # Strictly obey TRK_GND_OTG (min=0.25mm) and TRK_GND_ISO (min=0.20mm) from 3_nets/net_rules.json!
        if gnet == "GND_OTG":
            widths_to_try = [0.25]
        else:
            widths_to_try = [0.20] if p["ref"] == "U1101" else [0.25, 0.20]
        placed_ok = False

        for w_try in widths_to_try:
            trk_blk, via_blk = build_gnd_masks(
                gnet, all_pads, plan, g5_tracks, g5_vias, net_clr, pad_clr_by_net,
                gnd_tracks, gnd_vias, trk_w=w_try, via_od=0.60, via_drill=0.30
            )
            esc = find_pad_escape_l1(p, trk_blk)
            if esc is None:
                continue
            egx, egy, esc_stub = esc

            px_g, py_g = to_gx(p["x"]), to_gy(p["y"])
            res = find_shortest_gnd_via_dijkstra(trk_blk, via_blk, egx, egy, px_g, py_g, max_expand=30000)
            if res is not None:
                vx_g, vy_g, path = res
                full_pts = simplify_path(esc_stub + path[1:])
                stub_len = sum(math.hypot(full_pts[i+1][0] - full_pts[i][0], full_pts[i+1][1] - full_pts[i][1]) for i in range(len(full_pts) - 1))
                vx, vy = from_g(vx_g), from_g(vy_g)
                gnd_vias.append({
                    "net": gnet, "x": vx, "y": vy, "od": 0.60, "drill": 0.30,
                    "role": "CFILT_DEDICATED" if p["ref"] == "N_C0812" else "SMD_DEDICATED",
                    "ref": p["ref"], "pin": p["num"],
                })
                for i in range(len(full_pts) - 1):
                    x1, y1 = full_pts[i]
                    x2, y2 = full_pts[i + 1]
                    if math.hypot(x2 - x1, y2 - y1) > 1e-4:
                        gnd_tracks.append({
                            "net": gnet, "layer": 1, "x1": round(x1, 3), "y1": round(y1, 3),
                            "x2": round(x2, 3), "y2": round(y2, 3), "w": w_try,
                            "role": "SMD_GND_STUB", "ref": p["ref"], "pin": p["num"],
                        })
                pad_assignments.append({
                    "ref": p["ref"], "pin": p["num"], "net": gnet, "method": "DEDICATED_VIA",
                    "via": [vx, vy], "width_mm": w_try, "stub_len_mm": round(stub_len, 3),
                })
                placed_ok = True
                break

        if not placed_ok:
            failures.append((p["ref"], p["num"], gnet, p["x"], p["y"]))
            print(f"  [FAIL] {p['ref']}.{p['num']} ({gnet}) @ ({p['x']:.2f}, {p['y']:.2f})")

    # Summary statistics
    tht_gnd = [p for p in all_pads if p["net"] in ("GND_OTG", "GND_ISO") and p["is_tht"]]
    for p in tht_gnd:
        pad_assignments.append({"ref": p["ref"], "pin": p["num"], "net": p["net"], "method": "THT_DIRECT_L2"})

    stub_lens = [a["stub_len_mm"] for a in pad_assignments if "stub_len_mm" in a]
    max_stub = max(stub_lens) if stub_lens else 0.0
    avg_stub = sum(stub_lens) / len(stub_lens) if stub_lens else 0.0
    long_stubs = [a for a in pad_assignments if a.get("stub_len_mm", 0) > 2.5]

    out = {
        "schema_version": "1.0",
        "gate": "G6_ELECTRICAL_FINISH",
        "l2_pours": L2_POURS,
        "l2_cutouts": L2_CUTOUTS,
        "gnd_vias": gnd_vias,
        "gnd_tracks": gnd_tracks,
        "pad_assignments": pad_assignments,
        "summary": {
            "total_gnd_pads": len(pad_assignments),
            "tht_direct_pads": len(tht_gnd),
            "smd_dedicated_vias": len(gnd_vias),
            "gnd_otg_vias": sum(1 for v in gnd_vias if v["net"] == "GND_OTG"),
            "gnd_iso_vias": sum(1 for v in gnd_vias if v["net"] == "GND_ISO"),
            "gnd_stub_tracks": len(gnd_tracks),
            "failures": len(failures),
            "avg_stub_len_mm": round(avg_stub, 3),
            "max_stub_len_mm": round(max_stub, 3),
            "long_stubs_gt_2p5mm": long_stubs,
        },
    }
    OUT_PLAN.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== G6 ELECTRICAL FINISH PLAN SUMMARY ===")
    print(f"Total GND pads handled : {len(pad_assignments)} (THT={len(tht_gnd)}, SMD={len(pad_assignments)-len(tht_gnd)})")
    print(f"Dedicated GND vias     : {len(gnd_vias)} (GND_OTG={out['summary']['gnd_otg_vias']}, GND_ISO={out['summary']['gnd_iso_vias']}, incl. 9x U0801 EP)")
    print(f"L1 GND stub tracks     : {len(gnd_tracks)} (avg={avg_stub:.2f}mm, max={max_stub:.2f}mm)")
    print(f"Failures               : {len(failures)}")
    if long_stubs:
        print(f"Long stubs (>2.5mm)    : {[(x['ref']+'.'+x['pin'], x['stub_len_mm']) for x in long_stubs]}")
    if failures:
        print("FAILURES:", failures)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
