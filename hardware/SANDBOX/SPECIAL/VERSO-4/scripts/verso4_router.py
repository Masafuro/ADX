#!/usr/bin/env python3
"""
Gate 5 (5_route): DRC-Aware 3-Layer (L1/L3/L4) Octilinear A* PCB Router for VERSO-4

Layers:
  - idx 0 -> EasyEDA Layer  1 (L1 Top)
  - idx 1 -> EasyEDA Layer 16 (L3 Inner2 — Horizontal preferred & Power trunks)
  - idx 2 -> EasyEDA Layer  2 (L4 Bottom — Vertical preferred)
  - EasyEDA Layer 15 (L2 Inner1) is 100% SACRED SOLID GND — ZERO signal tracks ever placed!

Features:
  - Exact pad shapes/rotations & SMD vs THT layer blocking from 4_preplace/footprint_metrics.json + preplace_report.json
  - Exact Prohibited Areas: 5.0mm Galvanic Isolation Barrier (Y=15.5..20.5mm), 4x M2.5 corners (R=3.2mm), board outline margin
  - Exact per-NetClass width (default_width_mm), clearance (routing_clearance_mm + pad_fanout_clearance_mm), and via OD/drill
  - Fine-pitch orthogonal pad-exit stubs (0.40mm QFN-80 / 0.50mm WSON / 0.65mm TSSOP / USB-C)
  - 8-direction octilinear A* with bend penalty, Steiner-style same-net trunk sharing, and segment collinear merging
  - Batch-by-batch persistence (5_route/routes_state.json) + Complexity Andon & USB Diff Skew metrics
"""
import argparse
import heapq
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
REPORT_PATH = ROOT / "4_preplace" / "preplace_report.json"
PLAN_PATH = ROOT / "4_preplace" / "preplace_plan.json"
RANKING_PATH = ROOT / "5_route" / "net_ranking.json"
STATE_PATH = ROOT / "5_route" / "routes_state.json"

BOARD_W = 92.0
BOARD_H = 100.0
GRID = 0.20  # 0.20 mm grid (460 x 500 = 230,000 cells/layer)
NX = int(round(BOARD_W / GRID)) + 1
NY = int(round(BOARD_H / GRID)) + 1

LAYER_IDS = [1, 16, 2]  # 0=Top(1), 1=Inner2(16), 2=Bottom(2). Inner1(15)=SACRED GND!
LAYER_TO_IDX = {1: 0, 16: 1, 2: 2}

# 8 directions: (dx, dy, base_dist_mm)
DIRS8 = [
    ( 1,  0, GRID),
    (-1,  0, GRID),
    ( 0,  1, GRID),
    ( 0, -1, GRID),
    ( 1,  1, GRID * 1.41421356),
    ( 1, -1, GRID * 1.41421356),
    (-1,  1, GRID * 1.41421356),
    (-1, -1, GRID * 1.41421356),
]

def to_gx(x): return max(0, min(NX - 1, int(round(x / GRID))))
def to_gy(y): return max(0, min(NY - 1, int(round(y / GRID))))
def from_g(g): return round(g * GRID, 3)

def rot_pt(dx, dy, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (dx * c - dy * s, dx * s + dy * c)

def pad_half_extents_mm(pad_metric, comp_rot):
    ps = pad_metric.get("pad")
    if isinstance(ps, list) and len(ps) >= 3:
        hw = float(ps[1]) * 0.0254 / 2.0
        hh = float(ps[2] or ps[1]) * 0.0254 / 2.0
    else:
        hw, hh = 0.25, 0.25
    tot_rot = int(round((comp_rot + (pad_metric.get("rot") or 0)) % 360))
    if tot_rot in (90, 270):
        hw, hh = hh, hw
    return hw, hh

def load_geometry():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    ranking = json.loads(RANKING_PATH.read_text(encoding="utf-8"))

    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    pad_meta = {}  # (ref, num) -> pad_metric
    for ref, cm in m_by_ref.items():
        for pm in cm["pads"]:
            pad_meta[(ref, str(pm["num"]))] = pm

    all_pads = []
    comp_centers = {}
    for cr in report["result"]["placedReadback"]:
        ref = cr["ref"]
        cx, cy, crot = cr["x_mm"], cr["y_mm"], cr["rot"]
        comp_centers[ref] = (cx, cy, crot)
        for p in cr["pads"]:
            pm = pad_meta.get((ref, str(p["num"])), {})
            hw, hh = pad_half_extents_mm(pm, crot)
            is_tht = (p.get("layer") == 12) or (pm.get("hole") is not None)
            all_pads.append({
                "ref": ref,
                "num": str(p["num"]),
                "net": p["net"] or "",
                "x": p["x_mm"],
                "y": p["y_mm"],
                "hw": hw,
                "hh": hh,
                "is_tht": is_tht,
                "cx": cx,
                "cy": cy,
            })

    return all_pads, comp_centers, plan, ranking

class BoardGrid:
    def __init__(self, all_pads, plan, ranking):
        self.all_pads = all_pads
        self.plan = plan
        self.ranking = ranking
        self.rank_by_net = {r["net"]: r for r in ranking["ranked_nets"]}

        # Map each net to integer ID (1..220); 0 = empty, -1 = permanent keepout
        self.net_to_id = {}
        self.id_to_net = {0: ""}
        nid = 1
        for r in ranking["ranked_nets"]:
            self.net_to_id[r["net"]] = nid
            self.id_to_net[nid] = r["net"]
            nid += 1
        for gnd in ("GND_ISO", "GND_OTG", ""):
            if gnd not in self.net_to_id:
                self.net_to_id[gnd] = nid
                self.id_to_net[nid] = gnd
                nid += 1
        self.empty_pad_id = self.net_to_id[""]

        # Base static obstacles:
        #   pad_owner[l, gy, gx] = net_id owning this copper (0 = free, -1 = keepout)
        #   pad_clr[l, gy, gx]   = required clearance (mm) stored as float32 (or max half-width + clr)
        # Simpler & EXACT: maintain for each layer:
        #   owner[l, gy, gx] = int16 (0=free, -1=keepout, >0=net_id)
        #   copper_r[l, gy, gx] = float32 (half-width of trace/via/pad center occupying cell; 0 if free)
        #   clr_req[l, gy, gx]  = float32 (clearance required by that owner)
        # Actually, stamping exact dilated obstacle mask per-net is super fast with precomputed per-net stamps,
        # OR even faster: keep a list of committed tracks & vias + pads, and build a crisp bool `blocked[3, NY, NX]`
        # for the CURRENT net being routed! Wait: building `blocked` for 1 net from ~1000 pads + ~2000 track segs
        # with vectorized numpy slices takes ONLY ~3 ms per net!! AND it is 100.00% EXACT for EVERY net's
        # unique (width, clearance, via_od) without any approximation!!
        self.committed_tracks = []  # list of dicts: {net, layer, x1, y1, x2, y2, w, clr}
        self.committed_vias = []    # list of dicts: {net, x, y, od, drill, clr}
        self.routed_nets = {}       # net -> {tracks, vias, metrics}

        # Precompute static board-keepout mask (isolation barrier, 4x MH, board edge)
        self.static_keepout = np.zeros((NY, NX), dtype=bool)
        xs = np.arange(NX) * GRID
        ys = np.arange(NY) * GRID
        XX, YY = np.meshgrid(xs, ys)
        # Board edge 0.55 mm
        self.static_keepout |= (XX < 0.55) | (XX > BOARD_W - 0.55) | (YY < 0.55) | (YY > BOARD_H - 0.55)
        # 5.0 mm Galvanic Isolation Barrier Y=[15.5, 20.5] + 0.15 mm safety buffer
        iso = plan["mechanical"]["isolation_barrier"]
        self.static_keepout |= (YY >= iso["y1_mm"] - 0.15) & (YY <= iso["y2_mm"] + 0.15)
        # 4x M2.5 mounting holes R=3.2 + 0.15 mm buffer
        for mh in plan["mechanical"]["m25_mounting_holes"]:
            self.static_keepout |= ((XX - mh["x_mm"])**2 + (YY - mh["y_mm"])**2) <= (3.2 + 0.15)**2

        # Group pads by net
        self.pads_by_net = defaultdict(list)
        for p in all_pads:
            if p["net"]:
                self.pads_by_net[p["net"]].append(p)

    def load_state(self, state_path: Path):
        if not state_path.exists():
            return
        st = json.loads(state_path.read_text(encoding="utf-8"))
        self.routed_nets = st.get("routed_nets", {})
        self.committed_tracks = []
        self.committed_vias = []
        for nn, info in self.routed_nets.items():
            for t in info["tracks"]:
                self.committed_tracks.append(t)
            for v in info["vias"]:
                self.committed_vias.append(v)

    def save_state(self, state_path: Path):
        st = {
            "schema_version": "1.0",
            "board_mm": [BOARD_W, BOARD_H],
            "routed_count": len(self.routed_nets),
            "total_tracks": len(self.committed_tracks),
            "total_vias": len(self.committed_vias),
            "routed_nets": self.routed_nets,
        }
        state_path.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")

    def build_masks_for_net(self, net_name: str, trk_w: float, trk_clr: float, pad_clr: float, via_od: float):
        """
        Build EXACT 3-layer boolean obstacle masks for:
          - trk_blk[3, NY, NX]: cells where a track center of width `trk_w` cannot go
          - via_blk[NY, NX]:    cells where a via center of OD `via_od` cannot go (blocks all 3 layers!)
          - same_net[3, NY, NX]: cells already occupied by SAME net tracks/pads (zero-cost Steiner join!)
        """
        hw_t = trk_w / 2.0
        vr = via_od / 2.0
        buf = 0.06  # 60 um rounding + EasyEDA DRC safety margin

        # Expand static keepout by hw_t (for tracks) and vr (for vias)
        t_rad_cells = int(math.ceil((hw_t + 0.05) / GRID))
        v_rad_cells = int(math.ceil((vr + 0.05) / GRID))

        trk_blk = np.zeros((3, NY, NX), dtype=bool)
        via_blk = np.zeros((NY, NX), dtype=bool)
        same_net = np.zeros((3, NY, NX), dtype=bool)

        # Apply static keepout with dilation
        # (fast via exact coordinates instead of morphological ops!)
        iso = self.plan["mechanical"]["isolation_barrier"]
        # Board edge
        e_t = int(math.ceil((0.55 + hw_t + 0.05) / GRID))
        e_v = int(math.ceil((0.55 + vr + 0.05) / GRID))
        trk_blk[:, :e_t, :] = True; trk_blk[:, NY-e_t:, :] = True
        trk_blk[:, :, :e_t] = True; trk_blk[:, :, NX-e_t:] = True
        via_blk[:e_v, :] = True; via_blk[NY-e_v:, :] = True
        via_blk[:, :e_v] = True; via_blk[:, NX-e_v:] = True

        # Isolation barrier Y=[15.5, 20.5]
        y1_t = to_gy(iso["y1_mm"] - hw_t - 0.12)
        y2_t = to_gy(iso["y2_mm"] + hw_t + 0.12)
        trk_blk[:, y1_t:y2_t+1, :] = True
        y1_v = to_gy(iso["y1_mm"] - vr - 0.12)
        y2_v = to_gy(iso["y2_mm"] + vr + 0.12)
        via_blk[y1_v:y2_v+1, :] = True

        # Domain enforcement: HOST_OTG nets stay below barrier; ISO_MEAS nets stay above barrier!
        dom = self.rank_by_net[net_name]["domain"]
        if dom == "HOST_OTG":
            trk_blk[:, y1_t:, :] = True
            via_blk[y1_v:, :] = True
        elif dom == "ISO_MEAS":
            trk_blk[:, :y2_t+1, :] = True
            via_blk[:y2_v+1, :] = True

        # 4x M2.5 mounting holes
        for mh in self.plan["mechanical"]["m25_mounting_holes"]:
            mx, my = mh["x_mm"], mh["y_mm"]
            rt = 3.25 + hw_t + 0.10
            rv = 3.25 + vr + 0.10
            gx0, gx1 = to_gx(mx - rv), to_gx(mx + rv)
            gy0, gy1 = to_gy(my - rv), to_gy(my + rv)
            sub_x = np.arange(gx0, gx1 + 1) * GRID - mx
            sub_y = np.arange(gy0, gy1 + 1) * GRID - my
            d2 = sub_y[:, None]**2 + sub_x[None, :]**2
            trk_blk[:, gy0:gy1+1, gx0:gx1+1] |= (d2 <= rt * rt)
            via_blk[gy0:gy1+1, gx0:gx1+1] |= (d2 <= rv * rv)

        # Foreign pads & same-net pads
        for p in self.all_pads:
            px, py, phw, phh = p["x"], p["y"], p["hw"], p["hh"]
            if p["net"] == net_name:
                # Mark same-net pad cells as target/rejoinable
                gx0, gx1 = to_gx(px - max(0.05, phw - 0.05)), to_gx(px + max(0.05, phw - 0.05))
                gy0, gy1 = to_gy(py - max(0.05, phh - 0.05)), to_gy(py + max(0.05, phh - 0.05))
                if p["is_tht"]:
                    same_net[:, gy0:gy1+1, gx0:gx1+1] = True
                else:
                    same_net[0, gy0:gy1+1, gx0:gx1+1] = True
                # Avoid dropping a via right on top of an SMD pad (keep via clear of SMD pads by 0.15mm unless THT)
                if not p["is_tht"]:
                    vgx0, vgx1 = to_gx(px - phw - vr + 0.05), to_gx(px + phw + vr - 0.05)
                    vgy0, vgy1 = to_gy(py - phh - vr + 0.05), to_gy(py + phh + vr - 0.05)
                    via_blk[vgy0:vgy1+1, vgx0:vgx1+1] = True
                continue

            # Foreign pad! Exact cell-center distance test (eliminates phantom grid rounding bloat!)
            p_info = self.rank_by_net.get(p["net"])
            p_clr = p_info["pad_clr_mm"] if p_info else 0.15
            # Add extra margin around THT pads/slots (e.g. USB-C shield slots J0101.17-20)
            extra_tht = 0.22 if p["is_tht"] else 0.025
            req_clr_t = max(pad_clr, p_clr) + extra_tht
            req_clr_v = max(trk_clr, p_clr) + (0.22 if p["is_tht"] else 0.05)

            ex = phw + hw_t + req_clr_t
            ey = phh + hw_t + req_clr_t
            gx0 = max(0, int(math.floor((px - ex) / GRID)))
            gx1 = min(NX - 1, int(math.ceil((px + ex) / GRID)))
            gy0 = max(0, int(math.floor((py - ey) / GRID)))
            gy1 = min(NY - 1, int(math.ceil((py + ey) / GRID)))
            if gx0 <= gx1 and gy0 <= gy1:
                sub_x = np.abs(np.arange(gx0, gx1 + 1) * GRID - px)
                sub_y = np.abs(np.arange(gy0, gy1 + 1) * GRID - py)
                # Rounded rectangle distance to pad box (phw, phh) <= hw_t + req_clr_t
                dx_out = np.maximum(0.0, sub_x - phw)
                dy_out = np.maximum(0.0, sub_y - phh)
                d2 = dy_out[:, None]**2 + dx_out[None, :]**2
                hit = d2 < (hw_t + req_clr_t) ** 2
                if p["is_tht"]:
                    trk_blk[:, gy0:gy1+1, gx0:gx1+1] |= hit
                else:
                    trk_blk[0, gy0:gy1+1, gx0:gx1+1] |= hit

            # Via obstacle (via spans all 4 layers)
            vex = phw + vr + req_clr_v
            vey = phh + vr + req_clr_v
            vgx0 = max(0, int(math.floor((px - vex) / GRID)))
            vgx1 = min(NX - 1, int(math.ceil((px + vex) / GRID)))
            vgy0 = max(0, int(math.floor((py - vey) / GRID)))
            vgy1 = min(NY - 1, int(math.ceil((py + vey) / GRID)))
            if vgx0 <= vgx1 and vgy0 <= vgy1:
                sub_x = np.abs(np.arange(vgx0, vgx1 + 1) * GRID - px)
                sub_y = np.abs(np.arange(vgy0, vgy1 + 1) * GRID - py)
                dx_out = np.maximum(0.0, sub_x - phw)
                dy_out = np.maximum(0.0, sub_y - phh)
                d2 = dy_out[:, None]**2 + dx_out[None, :]**2
                via_blk[vgy0:vgy1+1, vgx0:vgx1+1] |= (d2 < (vr + req_clr_v) ** 2)

        # Committed tracks (foreign vs same-net)
        for t in self.committed_tracks:
            li = LAYER_TO_IDX.get(t["layer"])
            if li is None:
                continue
            x1, y1, x2, y2 = t["x1"], t["y1"], t["x2"], t["y2"]
            if t["net"] == net_name:
                # Stamp centerline into same_net
                steps = max(1, int(math.ceil(math.hypot(x2 - x1, y2 - y1) / (GRID * 0.5))))
                for s in range(steps + 1):
                    u = s / steps
                    same_net[li, to_gy(y1 + (y2 - y1) * u), to_gx(x1 + (x2 - x1) * u)] = True
                continue
            t_clr = max(trk_clr, t["clr"]) + buf
            rt = hw_t + t["w"] / 2.0 + t_clr
            rv = vr + t["w"] / 2.0 + t_clr
            self._stamp_capsule(trk_blk[li], x1, y1, x2, y2, rt)
            self._stamp_capsule(via_blk, x1, y1, x2, y2, rv)

        # Committed vias (foreign vs same-net)
        for v in self.committed_vias:
            vx, vy = v["x"], v["y"]
            if v["net"] == net_name:
                same_net[:, to_gy(vy), to_gx(vx)] = True
                continue
            v_clr = max(trk_clr, v["clr"]) + buf
            rt = hw_t + v["od"] / 2.0 + v_clr
            rv = vr + v["od"] / 2.0 + v_clr
            gx0, gx1 = to_gx(vx - rv), to_gx(vx + rv)
            gy0, gy1 = to_gy(vy - rv), to_gy(vy + rv)
            sub_x = np.arange(gx0, gx1 + 1) * GRID - vx
            sub_y = np.arange(gy0, gy1 + 1) * GRID - vy
            d2 = sub_y[:, None]**2 + sub_x[None, :]**2
            trk_blk[:, gy0:gy1+1, gx0:gx1+1] |= (d2 <= rt * rt)
            via_blk[gy0:gy1+1, gx0:gx1+1] |= (d2 <= rv * rv)

        # Soft penalty map on L1 right in front of unrouted foreign pads so earlier nets don't hug & box in adjacent IC pins!
        pin_halo = np.zeros((NY, NX), dtype=np.float32)
        for p in self.all_pads:
            if not p["net"] or p["net"] == net_name or p["net"] in self.routed_nets or p["net"] in ("GND_ISO", "GND_OTG"):
                continue
            if p["is_tht"]:
                continue
            gx0 = max(0, to_gx(p["x"] - 1.0))
            gx1 = min(NX - 1, to_gx(p["x"] + 1.0))
            gy0 = max(0, to_gy(p["y"] - 1.0))
            gy1 = min(NY - 1, to_gy(p["y"] + 1.0))
            pin_halo[gy0:gy1+1, gx0:gx1+1] = 2.0

        return trk_blk, via_blk, same_net, pin_halo

    @staticmethod
    def _stamp_capsule(arr2d, x1, y1, x2, y2, r):
        gx0 = to_gx(min(x1, x2) - r)
        gx1 = to_gx(max(x1, x2) + r)
        gy0 = to_gy(min(y1, y2) - r)
        gy1 = to_gy(max(y1, y2) + r)
        sub_x = np.arange(gx0, gx1 + 1) * GRID
        sub_y = np.arange(gy0, gy1 + 1) * GRID
        XX, YY = np.meshgrid(sub_x, sub_y)
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 < 1e-9:
            d2 = (XX - x1)**2 + (YY - y1)**2
        else:
            t = np.clip(((XX - x1) * dx + (YY - y1) * dy) / l2, 0.0, 1.0)
            px = x1 + t * dx
            py = y1 + t * dy
            d2 = (XX - px)**2 + (YY - py)**2
        arr2d[gy0:gy1+1, gx0:gx1+1] |= (d2 <= r * r)

    def find_pad_escape(self, p, trk_blk):
        """
        Find a clean outward-normal escape grid cell for pad `p` so tracks exit fine-pitch pins
        straight outward without EVER cutting sideways through neighboring pads on the same IC!
        Returns (layer_idx, gx, gy, escape_stub_pts_mm)
        """
        px, py = p["x"], p["y"]
        gx0, gy0 = to_gx(px), to_gy(py)
        allowed_layers = [0, 1, 2] if p["is_tht"] else [0]

        # Special clean +/-45 deg outward fanout for U1101.30/31 (XTAL_XIN/XOUT, 0.40mm pitch vs 0.30mm CLR_XTAL_12M!)
        if p["ref"] == "U1101" and p["num"] == "30":
            # Pin 30 is LEFT of Pin 31 -> fan straight down-left away from Pin 31
            ex, ey = round(px - 0.35, 3), round(py - 0.65, 3)
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(px, py), (px, round(py - 0.30, 3)), (from_g(egx), from_g(egy))]
        if p["ref"] == "U1101" and p["num"] == "31":
            # Pin 31 is RIGHT of Pin 30 -> fan straight down-right away from Pin 30
            ex, ey = round(px + 0.35, 3), round(py - 0.65, 3)
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(px, py), (px, round(py - 0.30, 3)), (from_g(egx), from_g(egy))]

        # Compute true outward normal direction away from component center (cx, cy)
        vx, vy = px - p["cx"], py - p["cy"]
        is_fine_ic = p["ref"] in ("U1101", "U3101", "U3201", "U3301", "U3601", "U4001", "U0601", "U0401", "U1401", "U1501", "J0101")

        # For non-fine-pitch pads (2-pin R/C/L, relays, THT), if exact cell is free, use it directly
        if not is_fine_ic:
            for li in allowed_layers:
                if not trk_blk[li, gy0, gx0]:
                    return li, gx0, gy0, [(px, py), (from_g(gx0), from_g(gy0))]

        # Determine primary outward normal vector (nx_dir, ny_dir)
        if abs(vx) < 1e-3 and abs(vy) < 1e-3:
            primary_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        elif abs(vx) >= abs(vy):
            sx = 1 if vx >= 0 else -1
            primary_dirs = [(sx, 0)]
            fallback_dirs = [(sx, 1), (sx, -1), (0, 1), (0, -1), (-sx, 0)]
        else:
            sy = 1 if vy >= 0 else -1
            primary_dirs = [(0, sy)]
            fallback_dirs = [(1, sy), (-1, sy), (1, 0), (-1, 0), (0, -sy)]

        # 1. Strictly search straight outward along primary normal FIRST (min 2 cells on fine ICs so trace clears pad row!)
        min_d = 2 if is_fine_ic else 1
        for dist_cells in range(min_d, 10):
            for dx, dy in primary_dirs:
                nx_g = max(0, min(NX - 1, gx0 + dx * dist_cells))
                ny_g = max(0, min(NY - 1, gy0 + dy * dist_cells))
                for li in allowed_layers:
                    if not trk_blk[li, ny_g, nx_g]:
                        ex, ey = from_g(nx_g), from_g(ny_g)
                        # Straight outward FIRST along pin axis, then tiny snap to grid!
                        if dx != 0:
                            stub = [(px, py), (ex, py), (ex, ey)]
                        else:
                            stub = [(px, py), (px, ey), (ex, ey)]
                        return li, nx_g, ny_g, stub

        # 2. If straight outward is blocked (e.g. crowded IC face), try outward-diagonal rays (NEVER pure sideways on fine ICs!)
        for dist_cells in range(2, 11):
            for dx, dy in (fallback_dirs if abs(vx) >= 1e-3 or abs(vy) >= 1e-3 else primary_dirs):
                if is_fine_ic and ((abs(vx) >= abs(vy) and dx == 0) or (abs(vy) > abs(vx) and dy == 0)):
                    continue
                nx_g = max(0, min(NX - 1, gx0 + dx * dist_cells))
                ny_g = max(0, min(NY - 1, gy0 + dy * dist_cells))
                for li in allowed_layers:
                    if not trk_blk[li, ny_g, nx_g]:
                        ex, ey = from_g(nx_g), from_g(ny_g)
                        # Always exit outward along pin normal first by 0.40mm, THEN angle to (ex, ey)!
                        if abs(vx) >= abs(vy):
                            mx = round(px + (0.45 if vx >= 0 else -0.45), 3)
                            stub = [(px, py), (mx, py), (ex, ey)]
                        else:
                            my = round(py + (0.45 if vy >= 0 else -0.45), 3)
                            stub = [(px, py), (px, my), (ex, ey)]
                        return li, nx_g, ny_g, stub

        # 3. Last-resort fallback
        for r in range(1, 14):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dy)) != r:
                        continue
                    nx_g = max(0, min(NX - 1, gx0 + dx))
                    ny_g = max(0, min(NY - 1, gy0 + dy))
                    for li in allowed_layers:
                        if not trk_blk[li, ny_g, nx_g]:
                            return li, nx_g, ny_g, [(px, py), (from_g(nx_g), from_g(ny_g))]
        return None

    def astar_route_pair(self, start_l, sx, sy, targets, trk_blk, via_blk, pin_halo, strategy, max_expansions=220000):
        """
        3-layer octilinear A* from (start_l, sx, sy) to any cell in `targets` (set of (l, gx, gy)).
        Returns list of (layer_idx, gx, gy) or None.
        """
        if (start_l, sx, sy) in targets:
            return [(start_l, sx, sy)]

        # Strategy-dependent layer & via costs
        if strategy in ("L1_TOP_HEAVY", "L1_TOP_0VIA"):
            via_cost = 40.0
            layer_mult = (1.0, 2.0, 1.7)
            h_pref = (1.0, 1.0, 1.25)
            v_pref = (1.0, 1.25, 1.0)
        elif strategy in ("L1_TOP_DIFF90", "L1_TOP_KELVIN", "L1_TOP_HV"):
            via_cost = 9.0
            layer_mult = (1.0, 1.45, 1.25)
            h_pref = (1.0, 1.0, 1.2)
            v_pref = (1.0, 1.2, 1.0)
        elif strategy == "L1_L4_ANALOG":
            via_cost = 7.5
            layer_mult = (1.0, 1.45, 1.15)
            h_pref = (1.0, 1.0, 1.15)
            v_pref = (1.0, 1.15, 1.0)
        elif strategy in ("L1_L3_PWR", "L3_L4_PWR"):
            via_cost = 4.0
            layer_mult = (1.15, 1.0, 1.20)
            h_pref = (1.05, 1.0, 1.15)
            v_pref = (1.05, 1.05, 1.0)
        else:  # HS_BUS & CTRL: crisp Manhattan L1/L3(H)/L4(V)
            via_cost = 4.2
            layer_mult = (1.05, 1.0, 1.02)
            h_pref = (1.0, 1.0, 1.22)
            v_pref = (1.0, 1.22, 1.0)

        # Target bbox centroid for fast admissible octile heuristic
        t_list = list(targets)
        # Keep up to 16 representative targets for fast heuristic min-dist
        if len(t_list) > 16:
            step = max(1, len(t_list) // 16)
            h_targets = [(tx, ty) for _, tx, ty in t_list[::step]]
        else:
            h_targets = [(tx, ty) for _, tx, ty in t_list]

        def heur(gx, gy):
            best = 1e9
            for tx, ty in h_targets:
                dx = abs(gx - tx)
                dy = abs(gy - ty)
                d = (max(dx, dy) + 0.41421356 * min(dx, dy)) * GRID
                if d < best:
                    best = d
            return best

        # Node key: packed int (l * NY * NX + gy * NX + gx)
        stride_l = NY * NX
        def pack(l, x, y): return l * stride_l + y * NX + x
        def unpack(k):
            l = k // stride_l
            rem = k - l * stride_l
            y = rem // NX
            x = rem - y * NX
            return l, x, y

        target_keys = {pack(l, x, y) for l, x, y in targets}
        start_k = pack(start_l, sx, sy)

        g_score = {start_k: 0.0}
        came_from = {}
        prev_dir = {start_k: -1}
        pq = [(heur(sx, sy), 0.0, start_k)]
        closed = set()
        expansions = 0

        # Allow entering target cells even if slightly near pad obstacle!
        while pq and expansions < max_expansions:
            _, cur_g, cur_k = heapq.heappop(pq)
            if cur_k in closed:
                continue
            closed.add(cur_k)
            if cur_k in target_keys:
                # Reconstruct path
                path = []
                k = cur_k
                while k in came_from:
                    path.append(unpack(k))
                    k = came_from[k]
                path.append(unpack(start_k))
                path.reverse()
                return path

            expansions += 1
            cl, cx, cy = unpack(cur_k)
            pdir = prev_dir.get(cur_k, -1)
            lm = layer_mult[cl]
            hp = h_pref[cl]
            vp = v_pref[cl]

            # 8 planar moves
            for di, (dx, dy, dlen) in enumerate(DIRS8):
                nx_g = cx + dx
                ny_g = cy + dy
                if nx_g < 0 or nx_g >= NX or ny_g < 0 or ny_g >= NY:
                    continue
                nk = pack(cl, nx_g, ny_g)
                if nk in closed:
                    continue
                if trk_blk[cl, ny_g, nx_g] and nk not in target_keys:
                    continue
                # Prevent diagonal corner-cutting through blocked orthogonal neighbors
                if dx != 0 and dy != 0:
                    if trk_blk[cl, cy, nx_g] or trk_blk[cl, ny_g, cx]:
                        continue
                dir_mult = hp if dy == 0 else (vp if dx == 0 else 1.06)
                bend = 0.0 if (pdir == -1 or pdir == di) else 0.30
                halo_pen = float(pin_halo[ny_g, nx_g]) if cl == 0 else 0.0
                ng = cur_g + dlen * lm * dir_mult + bend + halo_pen
                if ng < g_score.get(nk, 1e18):
                    g_score[nk] = ng
                    came_from[nk] = cur_k
                    prev_dir[nk] = di
                    heapq.heappush(pq, (ng + heur(nx_g, ny_g) * 1.08, ng, nk))

            # Via transitions (only if cell is clear in via_blk!)
            if not via_blk[cy, cx]:
                for nl in (0, 1, 2):
                    if nl == cl:
                        continue
                    nk = pack(nl, cx, cy)
                    if nk in closed:
                        continue
                    if trk_blk[nl, cy, cx] and nk not in target_keys:
                        continue
                    ng = cur_g + via_cost
                    if ng < g_score.get(nk, 1e18):
                        g_score[nk] = ng
                        came_from[nk] = cur_k
                        prev_dir[nk] = -1
                        heapq.heappush(pq, (ng + heur(cx, cy) * 1.08, ng, nk))

        return None

    @staticmethod
    def compress_path_to_segments(path_nodes, start_stub, end_stub, net_name, trk_w, trk_clr, via_od, via_drill):
        """
        Convert grid path [(l, gx, gy), ...] + pad escape stubs into clean merged octilinear
        tracks and vias (zero duplicate points, collinear segments merged!).
        """
        tracks = []
        vias = []

        def add_seg(layer_id, p1, p2):
            x1, y1 = round(p1[0], 3), round(p1[1], 3)
            x2, y2 = round(p2[0], 3), round(p2[1], 3)
            if math.hypot(x2 - x1, y2 - y1) < 0.005:
                return
            tracks.append({
                "net": net_name, "layer": layer_id,
                "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                "w": trk_w, "clr": trk_clr,
            })

        # Start stub on start layer
        sl_id = LAYER_IDS[path_nodes[0][0]]
        for i in range(len(start_stub) - 1):
            add_seg(sl_id, start_stub[i], start_stub[i + 1])

        # Group path_nodes into contiguous same-layer runs & vias
        run = [path_nodes[0]]
        for node in path_nodes[1:]:
            if node[0] != run[-1][0]:
                # Flush current run with collinear merge
                pts = [(from_g(x), from_g(y)) for _, x, y in run]
                merged = merge_collinear(pts)
                lid = LAYER_IDS[run[0][0]]
                for i in range(len(merged) - 1):
                    add_seg(lid, merged[i], merged[i + 1])
                # Drop via at transition point
                vias.append({
                    "net": net_name,
                    "x": from_g(node[1]), "y": from_g(node[2]),
                    "od": via_od, "drill": via_drill, "clr": trk_clr,
                })
                run = [node]
            else:
                run.append(node)

        # Flush final run
        pts = [(from_g(x), from_g(y)) for _, x, y in run]
        merged = merge_collinear(pts)
        el_id = LAYER_IDS[run[0][0]]
        for i in range(len(merged) - 1):
            add_seg(el_id, merged[i], merged[i + 1])

        # End stub (reversed: from grid escape point into exact pad center!)
        if end_stub:
            rev = list(reversed(end_stub))
            for i in range(len(rev) - 1):
                add_seg(el_id, rev[i], rev[i + 1])

        return tracks, vias

    def route_net(self, net_info: dict):
        net_name = net_info["net"]
        pads = self.pads_by_net.get(net_name, [])
        if len(pads) < 2:
            return {"ok": True, "tracks": [], "vias": [], "length_mm": 0.0, "via_count": 0, "detour_ratio": 1.0}

        # Choose routing width: use default_width_mm (guaranteed >= min_width_mm & <= max_width_mm!)
        # For SHUNT_4A/SHUNT_MID_4A: use full default_width_mm (2.0 / 1.5 mm) unless pad_w forces smaller -> min_w_mm already verified!
        # Note: For fine-pitch pads where default_width > min_width (e.g., POWER_ISO_BUS def=0.50, min=0.24 on DRV8837 0.249mm pad),
        # check smallest pad of this net! If smallest pad < def_w, use min(def_w, max(min_w, smallest_pad)) so ZERO pad overhang!
        min_pad_dim = min(min(p["hw"], p["hh"]) * 2.0 for p in pads)
        trk_w = net_info["def_w_mm"]
        # On fine-pitch QFN-80 (U1101 0.40mm pitch, 0.221mm pads), use min_w_mm (0.20mm) so adjacent pins have >=0.19mm clearance!
        has_u1101 = any(p["ref"] == "U1101" for p in pads)
        if has_u1101 and trk_w > 0.20 and net_info["min_w_mm"] <= 0.20:
            trk_w = 0.20
        elif trk_w > min_pad_dim + 0.02 and net_info["net_class"] not in ("SHUNT_4A", "SHUNT_MID_4A"):
            trk_w = round(max(net_info["min_w_mm"], min(trk_w, min_pad_dim)), 2)

        trk_clr = net_info["clr_mm"]
        pad_clr = net_info["pad_clr_mm"]
        via_od = net_info["via_od_mm"]
        via_drill = net_info["via_drill_mm"]
        strategy = net_info["strategy"]

        trk_blk, via_blk, same_net, pin_halo = self.build_masks_for_net(net_name, trk_w, trk_clr, pad_clr, via_od)

        # Compute clean escape for every pad
        escapes = []
        for p in pads:
            esc = self.find_pad_escape(p, trk_blk)
            if esc is None:
                return {"ok": False, "error": f"No escape for pad {p['ref']}.{p['num']}"}
            escapes.append((p, esc))

        # Build MST ordering of pads so we route shortest hops first & allow Steiner tee-ins!
        n = len(escapes)
        connected = [False] * n
        connected[0] = True
        connected_cells = set()
        # Seed connected_cells with pad 0 escape AND always emit pad 0's escape stub!
        p0, (l0, gx0, gy0, stub0) = escapes[0]
        connected_cells.add((l0, gx0, gy0))

        net_tracks = []
        net_vias = []
        via_seen = set()
        for i in range(len(stub0) - 1):
            x1, y1 = round(stub0[i][0], 3), round(stub0[i][1], 3)
            x2, y2 = round(stub0[i + 1][0], 3), round(stub0[i + 1][1], 3)
            if math.hypot(x2 - x1, y2 - y1) >= 0.005:
                net_tracks.append({
                    "net": net_name, "layer": LAYER_IDS[l0],
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "w": trk_w, "clr": trk_clr,
                })

        for _ in range(n - 1):
            # Pick closest unconnected pad to any already connected pad
            best_d = 1e18
            best_j = -1
            for j in range(n):
                if connected[j]:
                    continue
                pj = escapes[j][0]
                for i in range(n):
                    if not connected[i]:
                        continue
                    pi = escapes[i][0]
                    d = math.hypot(pj["x"] - pi["x"], pj["y"] - pi["y"])
                    if d < best_d:
                        best_d = d
                        best_j = j

            pj, (lj, gxj, gyj, stubj) = escapes[best_j]
            path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None and trk_w > net_info["min_w_mm"] + 0.01:
                # Retry cleanly at NetClass min_width_mm (strictly One Net One Rule compliant!)
                trk_w = net_info["min_w_mm"]
                trk_blk, via_blk, same_net, pin_halo = self.build_masks_for_net(net_name, trk_w, trk_clr, pad_clr, via_od)
                path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None:
                return {"ok": False, "error": f"A* failed for {net_name} pad {pj['ref']}.{pj['num']}"}

            seg_tracks, seg_vias = self.compress_path_to_segments(
                path, stubj, None, net_name, trk_w, trk_clr, via_od, via_drill
            )
            net_tracks.extend(seg_tracks)
            for v in seg_vias:
                vk = (round(v["x"], 2), round(v["y"], 2))
                if vk not in via_seen:
                    via_seen.add(vk)
                    net_vias.append(v)

            # Add all path grid cells to connected_cells (Steiner tree sharing!)
            for node in path:
                connected_cells.add(node)
            connected[best_j] = True

        # Deduplicate & compute metrics
        tot_len = sum(math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"]) for t in net_tracks)
        mst_mm = max(0.1, net_info["mst_mm"])
        detour = round(tot_len / mst_mm, 2)
        layer_len = {1: 0.0, 16: 0.0, 2: 0.0}
        for t in net_tracks:
            layer_len[t["layer"]] = layer_len.get(t["layer"], 0.0) + math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"])

        # Commit to global obstacle state!
        self.committed_tracks.extend(net_tracks)
        self.committed_vias.extend(net_vias)
        info = {
            "rank": net_info["rank"],
            "batch": net_info["batch"],
            "net_class": net_info["net_class"],
            "width_mm": trk_w,
            "tracks": net_tracks,
            "vias": net_vias,
            "length_mm": round(tot_len, 2),
            "mst_mm": net_info["mst_mm"],
            "detour_ratio": detour,
            "via_count": len(net_vias),
            "layer_len_mm": {str(k): round(v, 2) for k, v in layer_len.items()},
        }
        self.routed_nets[net_name] = info
        return {"ok": True, **info}

    def match_diff_pairs(self):
        """
        Length-match all routed USB 2.0 FS 90-ohm differential pairs to <= 0.35 mm (< 19.7 mil EasyEDA limit)
        by inserting clean DRC-checked rectangular/U trombones on the shorter trace of each pair!
        """
        rules = json.loads((ROOT / "3_nets" / "net_rules.json").read_text(encoding="utf-8"))
        for dp in rules.get("differential_pairs", []):
            np_name, nn_name = dp["positive"], dp["negative"]
            if np_name not in self.routed_nets or nn_name not in self.routed_nets:
                continue
            lp = self.routed_nets[np_name]["length_mm"]
            ln = self.routed_nets[nn_name]["length_mm"]
            diff = abs(lp - ln)
            if diff <= 0.35:
                print(f"  [DIFF OK] {dp['name']:<12}: P={lp:.2f}mm, N={ln:.2f}mm, skew={diff:.2f}mm (<=0.50mm)")
                continue

            short_net = np_name if lp < ln else nn_name
            need = diff - 0.15  # target ~0.15mm residual skew
            info = self.routed_nets[short_net]
            r_meta = self.rank_by_net[short_net]
            trk_w = info["width_mm"]
            trk_blk, _, _, _ = self.build_masks_for_net(short_net, trk_w, r_meta["clr_mm"], r_meta["pad_clr_mm"], r_meta["via_od_mm"])

            # Find longest straight horizontal or vertical segment on short_net to insert clean U-trombones!
            tracks = list(info["tracks"])
            added_total = 0.0
            for _attempt in range(12):
                if added_total >= need - 0.15:
                    break
                best_cand = None
                for idx, t in enumerate(tracks):
                    li = LAYER_TO_IDX.get(t["layer"])
                    if li is None:
                        continue
                    dx, dy = t["x2"] - t["x1"], t["y2"] - t["y1"]
                    seg_len = math.hypot(dx, dy)
                    is_h = abs(dy) < 1e-4 and abs(dx) >= 1.2
                    is_v = abs(dx) < 1e-4 and abs(dy) >= 1.2
                    if not (is_h or is_v):
                        continue
                    # Try U-bump of width 0.80 mm (two legs spaced 0.80mm apart) and height h_bump
                    rem_need = need - added_total
                    max_h = min(3.2, max(0.4, rem_need / 2.0))
                    # Sample candidate bump positions along segment
                    n_pos = max(1, int((seg_len - 1.0) / 0.6))
                    for pi in range(n_pos):
                        u0 = (0.2 + pi * 0.6) / seg_len
                        u1 = (0.2 + pi * 0.6 + 0.8) / seg_len
                        if u1 >= 0.96:
                            break
                        ax, ay = t["x1"] + dx * u0, t["y1"] + dy * u0
                        bx, by = t["x1"] + dx * u1, t["y1"] + dy * u1
                        for side in (1, -1):
                            for h_try in [round(max_h, 2), round(max_h * 0.7, 2), 1.2, 0.8, 0.5]:
                                if h_try < 0.35:
                                    continue
                                if is_h:
                                    p1, p2, p3, p4 = (ax, ay), (ax, ay + side * h_try), (bx, by + side * h_try), (bx, by)
                                else:
                                    p1, p2, p3, p4 = (ax, ay), (ax + side * h_try, ay), (bx + side * h_try, by), (bx, by)
                                # Verify all 3 bump edges are 100% clear in trk_blk (and clear of OTHER segments of short_net!)
                                ok = True
                                for qa, qb in ((p1, p2), (p2, p3), (p3, p4)):
                                    steps = max(2, int(math.ceil(math.hypot(qb[0]-qa[0], qb[1]-qa[1]) / (GRID * 0.5))))
                                    for si in range(1, steps):
                                        sx = qa[0] + (qb[0] - qa[0]) * si / steps
                                        sy = qa[1] + (qb[1] - qa[1]) * si / steps
                                        gx, gy = to_gx(sx), to_gy(sy)
                                        if trk_blk[li, gy, gx]:
                                            ok = False
                                            break
                                    if not ok:
                                        break
                                if ok:
                                    gain = 2.0 * h_try
                                    if best_cand is None or gain > best_cand[0]:
                                        best_cand = (gain, idx, p1, p2, p3, p4, li)
                                    break
                if best_cand is None:
                    break
                gain, idx, p1, p2, p3, p4, li = best_cand
                t = tracks[idx]
                new_segs = []
                pts_seq = [(t["x1"], t["y1"]), p1, p2, p3, p4, (t["x2"], t["y2"])]
                for i in range(len(pts_seq) - 1):
                    xa, ya = round(pts_seq[i][0], 3), round(pts_seq[i][1], 3)
                    xb, yb = round(pts_seq[i+1][0], 3), round(pts_seq[i+1][1], 3)
                    if math.hypot(xb - xa, yb - ya) >= 0.005:
                        new_segs.append({**t, "x1": xa, "y1": ya, "x2": xb, "y2": yb})
                tracks = tracks[:idx] + new_segs + tracks[idx+1:]
                # Stamp newly added bump into trk_blk so subsequent bumps don't overlap it!
                for qa, qb in ((p1, p2), (p2, p3), (p3, p4)):
                    self._stamp_capsule(trk_blk[li], qa[0], qa[1], qb[0], qb[1], trk_w + r_meta["clr_mm"] + 0.05)
                added_total += gain

            # Update short_net tracks & global committed_tracks!
            info["tracks"] = tracks
            info["length_mm"] = round(sum(math.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) for t in tracks), 2)
            self.committed_tracks = [t for t in self.committed_tracks if t["net"] != short_net] + tracks
            lp2 = self.routed_nets[np_name]["length_mm"]
            ln2 = self.routed_nets[nn_name]["length_mm"]
            print(f"  [DIFF MATCH] {dp['name']:<12}: P={lp2:.2f}mm, N={ln2:.2f}mm, skew={abs(lp2-ln2):.2f}mm (added +{added_total:.2f}mm on {short_net})")

def merge_collinear(pts):
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = out[-1], pts[i], pts[i + 1]
        v1 = (p1[0] - p0[0], p1[1] - p0[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        cross = abs(v1[0] * v2[1] - v1[1] * v2[0])
        dot = v1[0] * v2[0] + v1[1] * v2[1]
        if cross < 1e-6 and dot >= 0:
            continue
        out.append(p1)
    out.append(pts[-1])
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=str, default=None, help="Batch name e.g. B1_CRITICAL, B2_ANALOG, ... or ALL")
    ap.add_argument("--reset", action="store_true", help="Reset routes_state.json before routing")
    args = ap.parse_args()

    all_pads, comp_centers, plan, ranking = load_geometry()
    bg = BoardGrid(all_pads, plan, ranking)
    if args.reset and STATE_PATH.exists():
        STATE_PATH.unlink()
    bg.load_state(STATE_PATH)

    if args.batch and args.batch != "ALL":
        targets = [r for r in ranking["ranked_nets"] if r["batch"] == args.batch]
    else:
        targets = ranking["ranked_nets"]

    t0 = time.time()
    failures = []
    andons = []
    batch_tracks = 0
    batch_vias = 0

    for r in targets:
        nn = r["net"]
        if nn in bg.routed_nets:
            continue
        res = bg.route_net(r)
        if not res["ok"]:
            failures.append((r["rank"], nn, res["error"]))
            print(f"  [FAIL] #{r['rank']:03d} {nn:<18} ({r['net_class']}): {res['error']}")
            continue
        batch_tracks += len(res["tracks"])
        batch_vias += res["via_count"]
        flag = ""
        if res["detour_ratio"] > 2.4 and res["mst_mm"] > 6.0:
            flag = " [ANDON:DETOUR]"
            andons.append((r["rank"], nn, f"detour={res['detour_ratio']}x"))
        elif res["via_count"] > max(4, r["pin_count"] * 2):
            flag = " [ANDON:VIAS]"
            andons.append((r["rank"], nn, f"vias={res['via_count']}"))
        print(
            f"  [OK]   #{r['rank']:03d} {nn:<18} w={res['width_mm']:.2f} "
            f"L={res['length_mm']:5.1f}mm (MST {res['mst_mm']:5.1f}, {res['detour_ratio']:4.2f}x) "
            f"vias={res['via_count']:2d} segs={len(res['tracks']):2d}{flag}"
        )

    if args.batch in (None, "ALL", "B1_CRITICAL"):
        bg.match_diff_pairs()

    bg.save_state(STATE_PATH)
    dt = time.time() - t0
    print(f"\n=== BATCH SUMMARY ({args.batch or 'ALL'}) in {dt:.1f}s ===")
    print(f"Routed total: {len(bg.routed_nets)}/214 | Batch new: tracks={batch_tracks}, vias={batch_vias}")
    print(f"Failures: {len(failures)} | Complexity Andon flags: {len(andons)}")
    if failures:
        print("FAILURES:", failures)
        sys.exit(1)

if __name__ == "__main__":
    main()
