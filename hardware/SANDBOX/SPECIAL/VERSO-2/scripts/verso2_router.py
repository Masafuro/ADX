#!/usr/bin/env python3
"""
Gate 5 (5_route): DRC-Aware 3-Layer (L1/L3/L4) Octilinear A* PCB Router for VERSO-2 (64x110mm)

Layers:
  - idx 0 -> EasyEDA Layer  1 (L1 Top)
  - idx 1 -> EasyEDA Layer 16 (L3 Inner2 — Horizontal preferred & Power trunks)
  - idx 2 -> EasyEDA Layer  2 (L4 Bottom — Vertical preferred)
  - EasyEDA Layer 15 (L2 Inner1) is 100% SACRED SOLID GND — ZERO signal tracks ever placed!

VERSO-2 Specific Enhancements:
  - Exact notched 6.00mm Galvanic Isolation Barrier (LEFT X=[0,12.2], RIGHT X=[15.8,64.0] over Y=[22.0,28.0],
    PS_SLOT X=[12.2,15.8] over Y=[24.85,25.15]) allowing 5V_OTG_LIM to reach PS0501.2 cleanly!
  - Dedicated TOPO-02 12MHz Crystal Sanctuary around Y0901/R0901/N_C0901/N_C0902 (blocks noisy digital traces
    such as SPI_ADC on ALL layers from crossing over/under Y0901!).
  - TOPO-03 sequential zero-stub USB-C flow-through (J0101 -> U0201 -> R0401/02) + 90-ohm diff-pair length match <= 0.35mm.
  - Fine-pitch pad exit guard for RP2354A QFN-60 (U0801 0.201mm pads) and ADS131M04 TSSOP-20 (U1101 0.363mm pads).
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

BOARD_W = 64.0
BOARD_H = 110.0
GRID = 0.10  # 0.10 mm fine grid (exact 4 cells per 0.40mm QFN-60 pitch -> zero quantization pinch!)
NX = int(round(BOARD_W / GRID)) + 1
NY = int(round(BOARD_H / GRID)) + 1

LAYER_IDS = [1, 16, 2]  # 0=Top(1), 1=Inner2(16), 2=Bottom(2). Inner1(15)=SACRED GND!
LAYER_TO_IDX = {1: 0, 16: 1, 2: 2}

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

# Deterministic, DRC-verified (ERRS=0, >=0.25mm via-pad, >=0.30mm via-via/XTAL, >=0.19mm seg-pad)
# fanout vias for RP2354A QFN-60 (9 official RPi Pico 2 1.44mm inner-gutter vias + 4 top-right apron vias):
U0801_INNER_FANOUT = {
    ("U0801", "2"):  ("DBG_TX",       [(39.576, 45.601), (38.4, 45.6)],                                      2),
    ("U0801", "6"):  ("MCU_DVDD_1V1", [(39.576, 47.200), (38.4, 47.2)],                                      1),
    ("U0801", "8"):  ("ADC_CS_N",     [(39.576, 48.000), (38.5, 48.0), (38.4, 48.1)],                        2),
    ("U0801", "11"): ("MCU_IOVDD",    [(39.576, 49.200), (38.4, 49.2)],                                      1),
    ("U0801", "13"): ("ADC_DRDY_N",   [(39.576, 50.000), (38.5, 50.0), (38.4, 50.1)],                        2),
    ("U0801", "15"): ("OHM_EN",       [(39.576, 50.800), (40.3, 50.8), (40.3, 52.55), (40.4, 52.65)],        2),
    ("U0801", "16"): ("OHM_RANGE_HI", [(38.801, 51.575), (38.8, 52.0), (39.5, 52.0), (39.5, 52.65)],         2),
    ("U0801", "18"): ("BUZZ_P",       [(38.000, 51.575), (38.00, 52.10), (38.22, 52.32), (38.65, 52.65)],    1),
    ("U0801", "19"): ("BUZZ_N",       [(37.600, 51.575), (37.60, 52.54), (37.70, 52.64)],                    1),
    ("U0801", "27"): ("LED_STAT",     [(34.399, 51.575), (34.4, 50.4)],                                      1),
    ("U0801", "25"): ("SWD_DIO",      [(35.199, 51.575), (35.2, 50.5), (35.3, 50.4)],                        1),
    ("U0801", "23"): ("MCU_DVDD_1V1", [(36.000, 51.180), (36.0, 50.6), (36.2, 50.4)],                        1),
    ("U0801", "20"): ("MCU_IOVDD",    [(37.200, 51.180), (37.2, 50.4)],                                      1),
    ("U0801", "38"): ("MCU_IOVDD",    [(32.800, 48.001), (33.1, 48.001), (33.5, 48.4)],                      1),
    ("U0801", "39"): ("MCU_DVDD_1V1", [(32.800, 47.600), (33.1, 47.600), (33.5, 47.2)],                      1),
    ("U0801", "50"): ("MCU_DVDD_1V1", [(34.800, 44.820), (34.8, 45.55)],                                     1),
    ("U0801", "54"): ("MCU_IOVDD",    [(36.400, 44.820), (36.4, 45.55)],                                     1),
    ("N_C0809", "1"): ("MCU_IOVDD",   [(41.500, 47.300), (42.5, 47.30)],                                     2),
    # J0101.B5 (USB_CC2) clean south via pocket (0.665mm clear of NPTH slot @ 34.565, 0.373mm clear of pads, 0.476mm clear of USB_OTG_DP!)
    ("J0101", "B5"): ("USB_CC2",      [(33.750, 8.200), (33.75, 7.65), (33.6, 7.5)],                         1),
}

# Deterministic, DRC-verified (ERRS=0, >=0.197mm seg-pad, >=0.219mm seg-seg) L1 ribbon escapes past N_C0809/N_C0804:
U0801_L1_RIBBONS = {
    ("U0801", "14"): ("ADC_RST_N", [(39.576, 50.401), (40.7, 50.4), (40.7, 51.5), (42.5, 51.5)]),
    ("U0801", "12"): ("ADC_CLKIN", [(39.576, 49.601), (40.4, 49.6), (40.6, 49.8), (42.5, 49.8)]),
    ("U0801", "10"): ("ADC_MOSI",  [(39.576, 48.801), (40.2, 48.8), (40.8, 49.4), (42.5, 49.4)]),
    ("U0801", "9"):  ("ADC_SCK",   [(39.576, 48.400), (40.2, 48.4), (40.6, 48.0), (42.5, 48.0)]),
    ("U0801", "7"):  ("ADC_MISO",  [(39.576, 47.600), (40.3, 47.6), (40.3, 46.8), (40.6, 46.5), (42.5, 46.5)]),
}

# 6 high-congestion SMD via-drop pockets (>=0.58mm foreign-pad clearance) reserved until their net routes:
SMD_VIA_POCKETS = [
    ("BUZZ_N",       43.8, 53.5),
    ("MCU_DVDD_1V1", 34.2, 52.9),
    ("MCU_DVDD_1V1", 42.5, 53.8),
    ("MCU_IOVDD",    42.6, 47.3),
    ("MCU_IOVDD",    42.5, 50.8),
    ("3V3_DIG",      42.5, 58.8),
]

def to_gx(x): return max(0, min(NX - 1, int(round(x / GRID))))
def to_gy(y): return max(0, min(NY - 1, int(round(y / GRID))))
def from_g(g): return round(g * GRID, 3)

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
    pad_meta = {}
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

        self.committed_tracks = []
        self.committed_vias = []
        self.routed_nets = {}
        self.reserved_g6_tracks = []
        self.reserved_g6_vias = []

        # Intra-pair differential pair partner map (90-ohm USB FS gap = 0.18mm per 3_nets/net_rules.json!)
        self.diff_partner = {}
        rules_cfg = json.loads((ROOT / "3_nets" / "net_rules.json").read_text(encoding="utf-8"))
        for dp in rules_cfg.get("differential_pairs", []):
            self.diff_partner[dp["positive"]] = dp["negative"]
            self.diff_partner[dp["negative"]] = dp["positive"]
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

    def load_g6_reservations(self, g6_path: Path):
        if not g6_path.exists():
            return
        g6 = json.loads(g6_path.read_text(encoding="utf-8"))
        self.reserved_g6_tracks = g6.get("gnd_tracks", [])
        self.reserved_g6_vias = g6.get("gnd_vias", [])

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
        hw_t = trk_w / 2.0
        vr = via_od / 2.0
        buf = 0.010  # 10 um exact DRC margin (0.18 + 0.20 + 0.010 = 0.390mm < 0.400mm QFN-60 pitch!)

        trk_blk = np.zeros((3, NY, NX), dtype=bool)
        via_blk = np.zeros((NY, NX), dtype=bool)
        same_net = np.zeros((3, NY, NX), dtype=bool)

        iso = self.plan["mechanical"]["isolation_barrier"]
        # Board edge 0.55 mm
        e_t = int(math.ceil((0.55 + hw_t + 0.05) / GRID))
        e_v = int(math.ceil((0.55 + vr + 0.05) / GRID))
        trk_blk[:, :e_t, :] = True; trk_blk[:, NY-e_t:, :] = True
        trk_blk[:, :, :e_t] = True; trk_blk[:, :, NX-e_t:] = True
        via_blk[:e_v, :] = True; via_blk[NY-e_v:, :] = True
        via_blk[:, :e_v] = True; via_blk[:, NX-e_v:] = True

        # Exact Notched Isolation Barrier Prohibit Rectangles (LEFT, RIGHT, PS_SLOT)
        for ir in iso.get("prohibit_rects", []):
            iso_buf = 0.06 if net_name == "5V_OTG_LIM" else 0.12
            x1t, x2t = to_gx(ir["x1_mm"] - hw_t - iso_buf), to_gx(ir["x2_mm"] + hw_t + iso_buf)
            y1t, y2t = to_gy(ir["y1_mm"] - hw_t - iso_buf), to_gy(ir["y2_mm"] + hw_t + iso_buf)
            trk_blk[:, y1t:y2t+1, x1t:x2t+1] = True
            x1v, x2v = to_gx(ir["x1_mm"] - vr - 0.12), to_gx(ir["x2_mm"] + vr + 0.12)
            y1v, y2v = to_gy(ir["y1_mm"] - vr - 0.12), to_gy(ir["y2_mm"] + vr + 0.12)
            via_blk[y1v:y2v+1, x1v:x2v+1] = True

        # Strict Domain Side Enforcement:
        #   HOST_OTG stays below barrier (allowing 5V_OTG_LIM inside PS0501 notch up to Y<24.55)
        #   ISO_MEAS stays above barrier (strictly Y>28.0 + margin)
        dom = self.rank_by_net[net_name]["domain"]
        if dom == "HOST_OTG":
            if net_name == "5V_OTG_LIM":
                y_slot_t = to_gy(24.85 - hw_t - 0.12)
                y_slot_v = to_gy(24.85 - vr - 0.12)
                trk_blk[:, y_slot_t:, :] = True
                via_blk[y_slot_v:, :] = True
            else:
                y1_t = to_gy(iso["y1_mm"] - hw_t - 0.12)
                y1_v = to_gy(iso["y1_mm"] - vr - 0.12)
                trk_blk[:, y1_t:, :] = True
                via_blk[y1_v:, :] = True
        elif dom == "ISO_MEAS":
            y2_t = to_gy(iso["y2_mm"] + hw_t + 0.12)
            y2_v = to_gy(iso["y2_mm"] + vr + 0.12)
            if net_name == "5V_ISO":
                # PS0501.4 is at (14.0, 28.81) -> allow its own pad area cleanly above 25.15 notch
                y_slot_t = to_gy(25.15 + hw_t + 0.12)
                y_slot_v = to_gy(25.15 + vr + 0.12)
                trk_blk[:, :y_slot_t+1, :] = True
                via_blk[:y_slot_v+1, :] = True
            else:
                trk_blk[:, :y2_t+1, :] = True
                via_blk[:y2_v+1, :] = True

        # TOPO-02 Crystal Sanctuary: Guard Y0901 (36.9..40.1, 55.1..59.1) + N_C0901 (38.8, 53.7) on ALL layers
        # from noisy digital clocks/SPI, without blocking U0801.24-26 (X=34.8..35.6, Y=51.6..53.2)!
        nc_name = self.rank_by_net[net_name]["net_class"]
        if nc_name not in ("XTAL_12M", "PWR_MCU_FIN"):
            xg0, xg1 = to_gx(36.1 - hw_t), to_gx(40.4 + hw_t)
            yg0, yg1 = to_gy(53.4 - hw_t), to_gy(59.6 + hw_t)
            trk_blk[:, yg0:yg1+1, xg0:xg1+1] = True
            via_blk[yg0:yg1+1, xg0:xg1+1] = True

        # Keep MCU_VREG_VIN (P49 @ 34.40) strictly west of P50 (34.80) right at U0801 neck (Y=43.2..44.5), free to pass L0801 below!
        if net_name == "MCU_VREG_VIN":
            trk_blk[0, to_gy(43.2):to_gy(44.5)+1, to_gx(34.6):to_gx(35.3)+1] = True
        # Keep USB_ISO_DM/DP cleanly east of SMPS P48-P49 and never thread under 0603 cap N_C0802!
        if net_name in ("USB_ISO_DM", "USB_ISO_DP"):
            x_smps = to_gx(34.8)
            y_smps0, y_smps1 = to_gy(37.5), to_gy(45.0)
            trk_blk[0, y_smps0:y_smps1+1, :x_smps] = True
            trk_blk[0, to_gy(41.8):to_gy(42.9)+1, to_gx(35.5):to_gx(37.6)+1] = True
            if net_name == "USB_ISO_DP":
                trk_blk[0, to_gy(42.5):to_gy(44.5)+1, :to_gx(35.5)] = True
        # Keep XTAL_XOUT cleanly east of X=36.0 below Y=55.2 so U0801.24-27 (SWD/RUN/LED) have an open north highway!
        if net_name == "XTAL_XOUT":
            trk_blk[0, to_gy(51.8):to_gy(55.2)+1, :to_gx(36.0)] = True
        # TOPO-02 QFN-60 Courtyard Guard:
        #   - Protect 3.4x3.4mm EP ([34.3,37.7]x[46.3,49.7]) + 0.20mm halo for G6 GND thermal vias (zero signal vias on EP!)
        #   - Keep the official RPi RP2350 HW Guide 1.44mm QFN-60 perimeter gutter (0.42mm clearance) open!
        trk_blk[0, to_gy(45.9):to_gy(50.1)+1, to_gx(33.9):to_gx(38.1)+1] = True
        via_blk[to_gy(45.8):to_gy(50.2)+1, to_gx(33.8):to_gx(38.2)+1] = True

        # TOPO-05 Analog Quiet Zone: Keep SPI_ADC strictly south of U1101 analog face (Y <= 70.5)
        # and east of X=37.5 (direct east corridor around Y0901, never wandering under SWD/RUN/LED!)
        if nc_name == "SPI_ADC":
            y_ana = to_gy(70.5)
            trk_blk[:, y_ana:, :] = True
            via_blk[y_ana:, :] = True
            trk_blk[:, :, :to_gx(37.5)] = True
            via_blk[:, :to_gx(37.5)] = True

        # J0101 USB-C 16P NPTH plastic alignment slots (X=32.0 +/- 2.89, Y=7.6) & front shell keepout on ALL layers
        # (leaves X=[31.0, 33.9], Y=[7.1, 8.2] open strictly for USB_OTG_DP A6<->B6 south bridge & USB_CC2 via @ (33.6,7.5)!)
        for sx0, sx1 in ((27.9, 30.3), (34.3, 36.1)):
            trk_blk[:, to_gy(6.0 - hw_t):to_gy(8.3 + hw_t)+1, to_gx(sx0 - hw_t):to_gx(sx1 + hw_t)+1] = True
            via_blk[to_gy(6.0 - vr):to_gy(8.3 + vr)+1, to_gx(sx0 - vr):to_gx(sx1 + vr)+1] = True
        if net_name == "USB_OTG_DP":
            # Keep Y=[8.4, 10.1] east of B6 clear so USB_VBUS_PIN (B4/A9) glides cleanly at Y=9.7!
            trk_blk[0, to_gy(8.4):to_gy(10.1)+1, to_gx(33.2):to_gx(36.8)+1] = True
        if net_name not in ("USB_OTG_DP", "USB_CC2"):
            trk_blk[:, to_gy(0.0):to_gy(8.3 + hw_t)+1, to_gx(27.0):to_gx(37.0)+1] = True
            via_blk[to_gy(0.0):to_gy(8.3 + vr)+1, to_gx(27.0):to_gx(37.0)+1] = True

        # 4x M2.5 mounting holes (R=3.2mm Prohibit)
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
                gx0, gx1 = to_gx(px - max(0.05, phw - 0.05)), to_gx(px + max(0.05, phw - 0.05))
                gy0, gy1 = to_gy(py - max(0.05, phh - 0.05)), to_gy(py + max(0.05, phh - 0.05))
                if p["is_tht"]:
                    same_net[:, gy0:gy1+1, gx0:gx1+1] = True
                else:
                    same_net[0, gy0:gy1+1, gx0:gx1+1] = True
                if not p["is_tht"]:
                    vgx0, vgx1 = to_gx(px - phw - vr + 0.05), to_gx(px + phw + vr - 0.05)
                    vgy0, vgy1 = to_gy(py - phh - vr + 0.05), to_gy(py + phh + vr - 0.05)
                    via_blk[vgy0:vgy1+1, vgx0:vgx1+1] = True
                continue

            p_info = self.rank_by_net.get(p["net"])
            p_clr = p_info["pad_clr_mm"] if p_info else 0.15
            p_via_clr = p_info["clr_mm"] if p_info else 0.20  # EasyEDA SMD Pad-to-Via uses full routing_clearance_mm (e.g. 0.30mm for XTAL_12M!)
            # USB-C oval shield slots (J0101.17-20) need 0.22mm extra; standard round THT pads need 0.06mm; SMD pads need 0.010mm exact DRC margin
            is_slot_tht = p["is_tht"] and p["ref"] == "J0101"
            extra_tht = 0.10 if is_slot_tht else (0.06 if p["is_tht"] else 0.010)
            req_clr_t = max(pad_clr, p_clr) + extra_tht
            req_clr_v = max(trk_clr, p_via_clr) + (0.14 if is_slot_tht else (0.08 if p["is_tht"] else 0.025))

            ex = phw + hw_t + req_clr_t
            ey = phh + hw_t + req_clr_t
            gx0 = max(0, int(math.floor((px - ex) / GRID)))
            gx1 = min(NX - 1, int(math.ceil((px + ex) / GRID)))
            gy0 = max(0, int(math.floor((py - ey) / GRID)))
            gy1 = min(NY - 1, int(math.ceil((py + ey) / GRID)))
            if gx0 <= gx1 and gy0 <= gy1:
                sub_x = np.abs(np.arange(gx0, gx1 + 1) * GRID - px)
                sub_y = np.abs(np.arange(gy0, gy1 + 1) * GRID - py)
                dx_out = np.maximum(0.0, sub_x - phw)
                dy_out = np.maximum(0.0, sub_y - phh)
                d2 = dy_out[:, None]**2 + dx_out[None, :]**2
                hit = d2 < (hw_t + req_clr_t) ** 2
                if p["is_tht"]:
                    trk_blk[:, gy0:gy1+1, gx0:gx1+1] |= hit
                else:
                    trk_blk[0, gy0:gy1+1, gx0:gx1+1] |= hit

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

        # ADX Reducer Pad (NT*) L1 Trapezoidal Bridging Copper Keepout (TOPO-06):
        # Protect the entire Pad1<->Pad2 bridge copper zone on L1 & via_blk from ALL foreign nets!
        nt_pads = defaultdict(list)
        for p in self.all_pads:
            if p["ref"].startswith(("NT", "N_NT", "K_NT")):
                nt_pads[p["ref"]].append(p)
        for _nt_ref, nps in nt_pads.items():
            if len(nps) != 2:
                continue
            own_nets = {nps[0]["net"], nps[1]["net"]}
            if net_name in own_nets:
                continue
            nt_clr = max(
                trk_clr,
                (self.rank_by_net.get(nps[0]["net"]) or {}).get("clr_mm", 0.20),
                (self.rank_by_net.get(nps[1]["net"]) or {}).get("clr_mm", 0.20),
            ) + 0.05
            bx0 = min(p["x"] - p["hw"] for p in nps)
            bx1 = max(p["x"] + p["hw"] for p in nps)
            by0 = min(p["y"] - p["hh"] for p in nps)
            by1 = max(p["y"] + p["hh"] for p in nps)
            # Track L1 keepout around full bridge copper bounding box
            ex_t = hw_t + nt_clr
            gx0, gx1 = to_gx(bx0 - ex_t), to_gx(bx1 + ex_t)
            gy0, gy1 = to_gy(by0 - ex_t), to_gy(by1 + ex_t)
            trk_blk[0, gy0:gy1+1, gx0:gx1+1] = True
            # Via keepout around full bridge copper bounding box
            ex_v = vr + nt_clr
            vgx0, vgx1 = to_gx(bx0 - ex_v), to_gx(bx1 + ex_v)
            vgy0, vgy1 = to_gy(by0 - ex_v), to_gy(by1 + ex_v)
            via_blk[vgy0:vgy1+1, vgx0:vgx1+1] = True

        # Committed tracks
        for t in self.committed_tracks:
            li = LAYER_TO_IDX.get(t["layer"])
            if li is None:
                continue
            x1, y1, x2, y2 = t["x1"], t["y1"], t["x2"], t["y2"]
            if t["net"] == net_name:
                steps = max(1, int(math.ceil(math.hypot(x2 - x1, y2 - y1) / (GRID * 0.5))))
                for s in range(steps + 1):
                    u = s / steps
                    same_net[li, to_gy(y1 + (y2 - y1) * u), to_gx(x1 + (x2 - x1) * u)] = True
                continue
            seg_l = math.hypot(x2 - x1, y2 - y1)
            if self.diff_partner.get(net_name) == t["net"]:
                # Exact 90-ohm differential intra-pair gap (0.18mm per net_rules.json) + 0.020mm margin!
                t_clr = 0.18 + 0.020
            else:
                # Never relax clearance below routing_clearance_mm for high-clearance nets (XTAL 0.30, USB 0.25, HV 0.50, ANA 0.40)!
                can_relax = (li == 0 and seg_l <= 0.48 and t["w"] <= 0.22 and t["clr"] <= 0.20 and trk_clr <= 0.20)
                eff_t_clr = min(t["clr"], 0.15) if can_relax else t["clr"]
                t_clr = max(min(trk_clr, 0.16) if can_relax else trk_clr, eff_t_clr) + buf
            rt = hw_t + t["w"] / 2.0 + t_clr
            rv = vr + t["w"] / 2.0 + max(trk_clr, t["clr"]) + buf
            self._stamp_capsule(trk_blk[li], x1, y1, x2, y2, rt)
            self._stamp_capsule(via_blk, x1, y1, x2, y2, rv)

        # Committed vias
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

        # Pre-reserved Gate 6 SMD GND stubs & dedicated GND vias (never box in any GND pad!)
        for t in self.reserved_g6_tracks:
            li = LAYER_TO_IDX.get(t["layer"])
            if li is None:
                continue
            t_clr = max(trk_clr, 0.20) + buf
            rt = hw_t + t["w"] / 2.0 + t_clr
            rv = vr + t["w"] / 2.0 + t_clr
            self._stamp_capsule(trk_blk[li], t["x1"], t["y1"], t["x2"], t["y2"], rt)
            self._stamp_capsule(via_blk, t["x1"], t["y1"], t["x2"], t["y2"], rv)
        for v in self.reserved_g6_vias:
            vx, vy = v["x"], v["y"]
            v_clr = max(trk_clr, 0.20) + buf
            rt = hw_t + v["od"] / 2.0 + v_clr
            rv = max(vr + v["od"] / 2.0 + v_clr, (0.30 + v["drill"]) / 2.0 + 0.42)
            gx0, gx1 = to_gx(vx - rv), to_gx(vx + rv)
            gy0, gy1 = to_gy(vy - rv), to_gy(vy + rv)
            sub_x = np.arange(gx0, gx1 + 1) * GRID - vx
            sub_y = np.arange(gy0, gy1 + 1) * GRID - vy
            d2 = sub_y[:, None]**2 + sub_x[None, :]**2
            trk_blk[:, gy0:gy1+1, gx0:gx1+1] |= (d2 <= rt * rt)
            via_blk[gy0:gy1+1, gx0:gx1+1] |= (d2 <= rv * rv)

        # Soft halo around unrouted SMD pads + strict via guard right in front of unrouted U0801/U1101 fine-pitch pins!
        pin_halo = np.zeros((NY, NX), dtype=np.float32)
        for p in self.all_pads:
            if not p["net"] or p["net"] == net_name or p["net"] in self.routed_nets or p["net"] in ("GND_ISO", "GND_OTG"):
                continue
            if p["is_tht"]:
                continue
            rad = 1.2 if p["ref"] in ("U0801", "U1101") else 0.7
            pen = 0.8 if p["ref"] in ("U0801", "U1101") else 0.35
            gx0 = max(0, to_gx(p["x"] - rad))
            gx1 = min(NX - 1, to_gx(p["x"] + rad))
            gy0 = max(0, to_gy(p["y"] - rad))
            gy1 = min(NY - 1, to_gy(p["y"] + rad))
            pin_halo[gy0:gy1+1, gx0:gx1+1] = np.maximum(pin_halo[gy0:gy1+1, gx0:gx1+1], pen)
            # During B1..B3 (Power/Analog/Critical), strictly keep vias 1.5mm away from unrouted U0801/U1101 digital doorways
            # so MCU_IOVDD / MCU_DVDD_1V1 never park fat power vias across SPI_ADC/SWD/DBG pin exits!
            # During B4_DIGITAL, relax to 0.55mm so digital pins can drop clean staggered fanout vias.
            if p["ref"] in ("U0801", "U1101"):
                # Measure via guard from PAD OUTER EDGE on the OUTWARD apron side only (leaving U0801's 1.44mm inner
                # QFN-60 perimeter gutter open per RPi Pico 2 practice, where foreign-pad DRC already gives 0.42mm clearance!)
                v_guard = 0.95 if self.rank_by_net[net_name]["tier"] <= 2 else 0.85
                px, py = p["x"], p["y"]
                if p["ref"] == "U0801":
                    if px > 39.0:
                        vx0, vx1 = to_gx(px + p["hw"] - 0.1), to_gx(px + p["hw"] + v_guard)
                        vy0, vy1 = to_gy(py - p["hh"] - 0.55), to_gy(py + p["hh"] + 0.55)
                    elif px < 33.0:
                        vx0, vx1 = to_gx(px - p["hw"] - v_guard), to_gx(px - p["hw"] + 0.1)
                        vy0, vy1 = to_gy(py - p["hh"] - 0.55), to_gy(py + p["hh"] + 0.55)
                    elif py > 51.0:
                        vx0, vx1 = to_gx(px - p["hw"] - 0.55), to_gx(px + p["hw"] + 0.55)
                        vy0, vy1 = to_gy(py + p["hh"] - 0.1), to_gy(py + p["hh"] + v_guard)
                    else:
                        vx0, vx1 = to_gx(px - p["hw"] - 0.55), to_gx(px + p["hw"] + 0.55)
                        vy0, vy1 = to_gy(py - p["hh"] - v_guard), to_gy(py - p["hh"] + 0.1)
                else:
                    vx0 = max(0, to_gx(px - p["hw"] - v_guard))
                    vx1 = min(NX - 1, to_gx(px + p["hw"] + v_guard))
                    vy0 = max(0, to_gy(py - p["hh"] - v_guard))
                    vy1 = min(NY - 1, to_gy(py + p["hh"] + v_guard))
                via_blk[vy0:vy1+1, vx0:vx1+1] = True
                # Reserve a tight pad-tip doorway on L1 for unrouted QFN-60 / TSSOP-20 pins
                # (skip adjacent sibling XTAL pins during tier-1 so XTAL_XIN can clear XTAL_XOUT's 0.25mm spacing)
                if self.rank_by_net[net_name]["tier"] >= 3 or (net_name == "XTAL_XIN" and abs(p["x"] - 36.8) > 0.55):
                    px, py = p["x"], p["y"]
                    if p["ref"] == "U0801":
                        if px > 39.0:   # Right edge (pad tip X=40.02)
                            trk_blk[0, to_gy(py - 0.05):to_gy(py + 0.05)+1, to_gx(39.9):to_gx(40.4)+1] = True
                        elif px < 33.0: # Left edge (pad tip X=31.99)
                            trk_blk[0, to_gy(py - 0.05):to_gy(py + 0.05)+1, to_gx(31.6):to_gx(32.1)+1] = True
                        elif py > 51.0: # Top edge (pad tip Y=52.02)
                            trk_blk[0, to_gy(51.9):to_gy(52.4)+1, to_gx(px - 0.05):to_gx(px + 0.05)+1] = True
                        elif py < 45.0: # Bottom edge (pad tip Y=43.98)
                            trk_blk[0, to_gy(43.6):to_gy(44.1)+1, to_gx(px - 0.05):to_gx(px + 0.05)+1] = True
                    elif p["ref"] == "U1101" and py < 70.0:  # Bottom SPI edge (pad tip Y=67.26)
                        trk_blk[0, to_gy(66.9):to_gy(67.3)+1, to_gx(px - 0.06):to_gx(px + 0.06)+1] = True

        # Reserve the 9 deterministic QFN-60 inner-gutter via slots for unrouted nets so no earlier net steals them
        for (_ref, _pin), (f_net, f_pts, _f_li) in U0801_INNER_FANOUT.items():
            if f_net != net_name and f_net not in self.routed_nets:
                vx, vy = f_pts[-1]
                rv = vr + 0.30 + max(trk_clr, 0.20) + buf
                rt = hw_t + 0.30 + max(trk_clr, 0.20) + buf
                self._stamp_capsule(via_blk, vx, vy, vx, vy, rv)
                for _li in (0, 1, 2):
                    self._stamp_capsule(trk_blk[_li], vx, vy, vx, vy, rt)
                for k in range(len(f_pts) - 1):
                    self._stamp_capsule(trk_blk[0], f_pts[k][0], f_pts[k][1], f_pts[k+1][0], f_pts[k+1][1], hw_t + 0.09 + max(trk_clr, 0.20) + buf)
                    self._stamp_capsule(via_blk, f_pts[k][0], f_pts[k][1], f_pts[k+1][0], f_pts[k+1][1], vr + 0.09 + max(trk_clr, 0.20) + buf)
        for (_ref, _pin), (r_net, r_pts) in U0801_L1_RIBBONS.items():
            if r_net != net_name and r_net not in self.routed_nets:
                for k in range(len(r_pts) - 1):
                    self._stamp_capsule(trk_blk[0], r_pts[k][0], r_pts[k][1], r_pts[k+1][0], r_pts[k+1][1], hw_t + 0.09 + max(trk_clr, 0.20) + buf)
                    self._stamp_capsule(via_blk, r_pts[k][0], r_pts[k][1], r_pts[k+1][0], r_pts[k+1][1], vr + 0.09 + max(trk_clr, 0.20) + buf)

        for p_net, vx, vy in SMD_VIA_POCKETS:
            if p_net != net_name and p_net not in self.routed_nets:
                rv = vr + 0.32 + max(trk_clr, 0.20) + buf
                rt = hw_t + 0.32 + max(trk_clr, 0.20) + buf
                self._stamp_capsule(via_blk, vx, vy, vx, vy, rv)
                for _li in (0, 1, 2):
                    self._stamp_capsule(trk_blk[_li], vx, vy, vx, vy, rt)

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
        px, py = p["x"], p["y"]
        gx0, gy0 = to_gx(px), to_gy(py)
        allowed_layers = [0, 1, 2] if p["is_tht"] else [0]

        # Special clean fanout for U0801.21/22 (XTAL_XIN/XOUT): attach at outer-corner pad tip (36.855/36.345, 52.08)
        # so track-to-track spacing is 0.310mm > 0.300mm CLR_XTAL_12M AND pad-to-track to P20/P23 is 0.154mm > 0.150mm!
        if p["ref"] == "U0801" and p["num"] == "21":
            ex, ey = 36.95, 52.90
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(36.855, 52.08), (36.855, 52.22), (36.95, 52.315), (36.95, 52.90), (from_g(egx), from_g(egy))]
        if p["ref"] == "U0801" and p["num"] == "22":
            ex, ey = 36.25, 52.80
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(36.345, 52.08), (36.345, 52.22), (36.25, 52.315), (36.25, 52.80), (from_g(egx), from_g(egy))]
        # Special clean fanout for U0801.51/52 (USB_ISO_DM/DP): attach at outer bottom pad tip (Y=44.00)
        # so clearance to inward U0801.50 (44.82) & U0801.53 (44.82) is 0.82mm >> 0.25mm CLR_USB_DIFF_ISO!
        if p["ref"] == "U0801" and p["num"] == "52":
            ex, ey = round(px + 0.20, 3), round(py - 1.02, 3)  # (35.8, 43.4)
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(px, 44.00), (from_g(egx), from_g(egy))]
        if p["ref"] == "U0801" and p["num"] == "51":
            ex, ey = round(px, 3), round(py - 1.12, 3)  # (35.2, 43.3)
            egx, egy = to_gx(ex), to_gy(ey)
            if not trk_blk[0, egy, egx]:
                return 0, egx, egy, [(px, 44.00), (from_g(egx), from_g(egy))]
        # Force ALL J0101 USB-C 16P SMD pads to escape strictly NORTH (+Y, Y>=9.7) away from shell/slots/GND pads!
        # Keep USB_OTG_DP (B6 @ 32.75) at Y=10.2 and USB_OTG_DM (A7 @ 32.25) at Y=10.6 so USB_VBUS_PIN glides cleanly below at Y=9.7!
        if p["ref"] == "J0101" and not p["is_tht"]:
            if p["num"] == "B6":
                egx, egy = to_gx(px), to_gy(10.2)
                if not trk_blk[0, egy, egx]:
                    return 0, egx, egy, [(px, 9.35), (px, 10.2), (from_g(egx), from_g(egy))]
            if p["num"] == "A7":
                egx, egy = to_gx(px), to_gy(10.6)
                if not trk_blk[0, egy, egx]:
                    return 0, egx, egy, [(px, 9.35), (px, 10.6), (from_g(egx), from_g(egy))]
            for dy_mm in (0.95, 1.05, 1.15, 1.25, 1.35, 1.50):
                egx, egy = to_gx(px), to_gy(py + dy_mm)
                if not trk_blk[0, egy, egx]:
                    return 0, egx, egy, [(px, 9.35), (px, from_g(egy)), (from_g(egx), from_g(egy))]

        vx, vy = px - p["cx"], py - p["cy"]
        is_fine_ic = p["ref"] in ("U0801", "U1101", "U0401", "J0101", "U0201", "U0301", "U0601", "U0701", "U1601", "U1701", "U1801")

        def has_free_nbr(li, gx, gy):
            for dx, dy, _ in DIRS8[:4]:
                nx_g, ny_g = gx + dx, gy + dy
                if 0 <= nx_g < NX and 0 <= ny_g < NY and not trk_blk[li, ny_g, nx_g]:
                    return True
            return False

        if not is_fine_ic:
            for li in allowed_layers:
                if not trk_blk[li, gy0, gx0] and has_free_nbr(li, gx0, gy0):
                    return li, gx0, gy0, [(px, py), (from_g(gx0), from_g(gy0))]

        if abs(vx) < 1e-3 and abs(vy) < 1e-3:
            primary_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            fallback_dirs = primary_dirs
        elif abs(vx) >= abs(vy):
            sx = 1 if vx >= 0 else -1
            primary_dirs = [(sx, 0)]
            fallback_dirs = [(sx, 1), (sx, -1), (0, 1), (0, -1), (-sx, 0)]
        else:
            sy = 1 if vy >= 0 else -1
            primary_dirs = [(0, sy)]
            fallback_dirs = [(1, sy), (-1, sy), (1, 0), (-1, 0), (0, -sy)]

        min_d = 4 if is_fine_ic else 2
        for dist_cells in range(min_d, 24):
            for dx, dy in primary_dirs:
                nx_g = max(0, min(NX - 1, gx0 + dx * dist_cells))
                ny_g = max(0, min(NY - 1, gy0 + dy * dist_cells))
                for li in allowed_layers:
                    if not trk_blk[li, ny_g, nx_g] and has_free_nbr(li, nx_g, ny_g):
                        ex, ey = from_g(nx_g), from_g(ny_g)
                        if dx != 0:
                            stub = [(px, py), (ex, py), (ex, ey)]
                        else:
                            stub = [(px, py), (px, ey), (ex, ey)]
                        return li, nx_g, ny_g, stub

        for dist_cells in range(4, 24):
            for dx, dy in fallback_dirs:
                if is_fine_ic and ((abs(vx) >= abs(vy) and dx == 0) or (abs(vy) > abs(vx) and dy == 0)):
                    continue
                nx_g = max(0, min(NX - 1, gx0 + dx * dist_cells))
                ny_g = max(0, min(NY - 1, gy0 + dy * dist_cells))
                for li in allowed_layers:
                    if not trk_blk[li, ny_g, nx_g] and has_free_nbr(li, nx_g, ny_g):
                        ex, ey = from_g(nx_g), from_g(ny_g)
                        if abs(vx) >= abs(vy):
                            mx = round(px + (0.45 if vx >= 0 else -0.45), 3)
                            stub = [(px, py), (mx, py), (ex, ey)]
                        else:
                            my = round(py + (0.45 if vy >= 0 else -0.45), 3)
                            stub = [(px, py), (px, my), (ex, ey)]
                        return li, nx_g, ny_g, stub

        for r in range(2, 26):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dy)) != r:
                        continue
                    nx_g = max(0, min(NX - 1, gx0 + dx))
                    ny_g = max(0, min(NY - 1, gy0 + dy))
                    for li in allowed_layers:
                        if not trk_blk[li, ny_g, nx_g] and has_free_nbr(li, nx_g, ny_g):
                            return li, nx_g, ny_g, [(px, py), (from_g(nx_g), from_g(ny_g))]
        return None

    def astar_route_pair(self, start_l, sx, sy, targets, trk_blk, via_blk, pin_halo, strategy, max_expansions=450000):
        if (start_l, sx, sy) in targets:
            return [(start_l, sx, sy)]

        if strategy == "L1_TOP_0VIA":
            via_cost = 60.0
            layer_mult = (1.0, 2.5, 2.0)
            h_pref = (1.0, 1.0, 1.25)
            v_pref = (1.0, 1.25, 1.0)
        elif strategy == "L1_L3_DIFF90":
            via_cost = 5.0
            layer_mult = (1.0, 1.05, 1.8)
            h_pref = (1.0, 1.0, 1.2)
            v_pref = (1.0, 1.0, 1.0)
        elif strategy in ("L1_TOP_DIFF90", "L1_TOP_HV"):
            via_cost = 25.0
            layer_mult = (1.0, 1.8, 1.5)
            h_pref = (1.0, 1.0, 1.2)
            v_pref = (1.0, 1.2, 1.0)
        elif strategy == "L1_L4_ANALOG":
            via_cost = 8.0
            layer_mult = (1.0, 1.45, 1.15)
            h_pref = (1.0, 1.0, 1.15)
            v_pref = (1.0, 1.15, 1.0)
        elif strategy == "L3_L4_PWR":
            via_cost = 2.0
            layer_mult = (2.20, 1.0, 1.30)
            h_pref = (1.10, 1.0, 1.15)
            v_pref = (1.10, 1.05, 1.0)
        elif strategy == "L1_L3_PWR":
            via_cost = 4.0
            layer_mult = (1.15, 1.0, 1.20)
            h_pref = (1.05, 1.0, 1.15)
            v_pref = (1.05, 1.05, 1.0)
        else:
            via_cost = 4.2
            layer_mult = (1.05, 1.0, 1.02)
            h_pref = (1.0, 1.0, 1.22)
            v_pref = (1.0, 1.22, 1.0)

        t_list = list(targets)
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

        while pq and expansions < max_expansions:
            _, cur_g, cur_k = heapq.heappop(pq)
            if cur_k in closed:
                continue
            closed.add(cur_k)
            if cur_k in target_keys:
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
                if dx != 0 and dy != 0:
                    if trk_blk[cl, cy, nx_g] or trk_blk[cl, ny_g, cx]:
                        continue
                dir_mult = hp if dy == 0 else (vp if dx == 0 else 1.06)
                bend = 0.0 if (pdir == -1 or pdir == di) else 0.30
                halo_pen = (float(pin_halo[ny_g, nx_g]) * (1.0 if cl == 0 else 0.25) if strategy not in ("L1_TOP_0VIA", "L1_TOP_DIFF90", "L1_TOP_HV") else 0.0)
                ng = cur_g + dlen * lm * dir_mult + bend + halo_pen
                if ng < g_score.get(nk, 1e18):
                    g_score[nk] = ng
                    came_from[nk] = cur_k
                    prev_dir[nk] = di
                    heapq.heappush(pq, (ng + heur(nx_g, ny_g) * 1.35, ng, nk))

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
                        heapq.heappush(pq, (ng + heur(cx, cy) * 1.35, ng, nk))

        return None

    @staticmethod
    def compress_path_to_segments(path_nodes, start_stub, end_stub, net_name, trk_w, trk_clr, via_od, via_drill):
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

        sl_id = LAYER_IDS[path_nodes[0][0]]
        for i in range(len(start_stub) - 1):
            add_seg(sl_id, start_stub[i], start_stub[i + 1])

        run = [path_nodes[0]]
        for node in path_nodes[1:]:
            if node[0] != run[-1][0]:
                pts = [(from_g(x), from_g(y)) for _, x, y in run]
                merged = merge_collinear(pts)
                lid = LAYER_IDS[run[0][0]]
                for i in range(len(merged) - 1):
                    add_seg(lid, merged[i], merged[i + 1])
                vias.append({
                    "net": net_name,
                    "x": from_g(node[1]), "y": from_g(node[2]),
                    "od": via_od, "drill": via_drill, "clr": trk_clr,
                })
                run = [node]
            else:
                run.append(node)

        pts = [(from_g(x), from_g(y)) for _, x, y in run]
        merged = merge_collinear(pts)
        el_id = LAYER_IDS[run[0][0]]
        for i in range(len(merged) - 1):
            add_seg(el_id, merged[i], merged[i + 1])

        if end_stub:
            rev = list(reversed(end_stub))
            for i in range(len(rev) - 1):
                add_seg(el_id, rev[i], rev[i + 1])

        return tracks, vias

    def find_u0801_inward_escape(self, p, trk_blk):
        """Escape a U0801 QFN-60 pin inward into the official RPi Pico 2 1.44mm inner perimeter gutter (0.42mm clearance)."""
        px, py = p["x"], p["y"]
        gx0, gy0 = to_gx(px), to_gy(py)
        if px > 39.0:
            dx, dy = -1, 0
        elif px < 33.0:
            dx, dy = 1, 0
        elif py > 51.0:
            dx, dy = 0, -1
        else:
            dx, dy = 0, 1
        for d in range(6, 14):
            nx_g, ny_g = gx0 + dx * d, gy0 + dy * d
            if 0 <= nx_g < NX and 0 <= ny_g < NY and not trk_blk[0, ny_g, nx_g]:
                ex, ey = from_g(nx_g), from_g(ny_g)
                mid = (ex, py) if dy == 0 else (px, ey)
                return 0, nx_g, ny_g, [(px, py), mid, (ex, ey)]
        return None

    def route_net(self, net_info: dict, prefer_u0801_inward: bool = False):
        net_name = net_info["net"]
        pads = self.pads_by_net.get(net_name, [])
        if len(pads) < 2:
            return {"ok": True, "tracks": [], "vias": [], "length_mm": 0.0, "via_count": 0, "detour_ratio": 1.0}

        # G3 WARN-2 compliance: fine-pitch pads (U0801 0.201mm / 0.40mm pitch, U1101 0.363mm / 0.65mm pitch)
        min_pad_dim = min(min(p["hw"], p["hh"]) * 2.0 for p in pads)
        trk_w = net_info["def_w_mm"]
        has_u0801 = any(p["ref"] == "U0801" for p in pads)
        if has_u0801 and net_info["min_w_mm"] <= 0.18 and net_info["net_class"] in ("SPI_ADC", "STD_SIG_ISO", "PWR_MCU_FIN"):
            trk_w = 0.18
        elif has_u0801 and trk_w > 0.20 and net_info["min_w_mm"] <= 0.20:
            trk_w = 0.20
        elif net_name in ("ADC_AIN0P", "ADC_AIN0N", "ADC_AIN1P", "ADC_AIN2P"):
            trk_w = net_info["min_w_mm"]  # 0.18mm cleanly clears 0.65mm TSSOP-20 pitch with 0.40mm ANA_HI_Z clearance!
        elif trk_w > min_pad_dim + 0.02:
            trk_w = round(max(net_info["min_w_mm"], min(trk_w, min_pad_dim)), 2)

        trk_clr = net_info["clr_mm"]
        pad_clr = net_info["pad_clr_mm"]
        via_od = net_info["via_od_mm"]
        via_drill = net_info["via_drill_mm"]
        if net_name == "MCU_VREG_LX":
            strategy = "L1_TOP_0VIA"
        elif net_name in ("MCU_IOVDD", "MCU_DVDD_1V1"):
            strategy = "L3_L4_PWR"  # Route MCU power rings cleanly on L3 Inner2 Power Layer — never build an L1 cage around QFN-60 pins!
        else:
            strategy = net_info["strategy"]

        trk_blk, via_blk, same_net, pin_halo = self.build_masks_for_net(net_name, trk_w, trk_clr, pad_clr, via_od)

        # Directly bridge adjacent same-net twin pins on the same IC (e.g. U0801.53<->54, U0801.44<->45, J0101.A4<->B9)
        # AND non-crossing USB-C 16P interleaved differential bridges (DP A6<->B6 south @ Y=7.75, DM B7<->A7 north @ Y=9.75)!
        pre_bridges = []
        fanout_pre_tracks = []
        fanout_pre_vias = []
        active_pads = []
        bridged_idx = set()
        if net_name == "USB_OTG_DP":
            pa6 = next((p for p in pads if p["ref"] == "J0101" and p["num"] == "A6"), None)
            pb6 = next((p for p in pads if p["ref"] == "J0101" and p["num"] == "B6"), None)
            if pa6 and pb6:
                pts_dp = [(pa6["x"], 8.20), (pa6["x"], 7.75), (pb6["x"], 7.75), (pb6["x"], 8.20)]
                for k in range(len(pts_dp) - 1):
                    fanout_pre_tracks.append({
                        "net": net_name, "layer": 1,
                        "x1": round(pts_dp[k][0], 3), "y1": round(pts_dp[k][1], 3),
                        "x2": round(pts_dp[k+1][0], 3), "y2": round(pts_dp[k+1][1], 3),
                        "w": trk_w, "clr": trk_clr,
                    })
                bridged_idx.add(pads.index(pa6))
        elif net_name == "USB_OTG_DM":
            pb7 = next((p for p in pads if p["ref"] == "J0101" and p["num"] == "B7"), None)
            pa7 = next((p for p in pads if p["ref"] == "J0101" and p["num"] == "A7"), None)
            if pb7 and pa7:
                pts_dm = [(pb7["x"], 9.35), (pb7["x"], 9.75), (pa7["x"], 9.75), (pa7["x"], 9.35)]
                for k in range(len(pts_dm) - 1):
                    fanout_pre_tracks.append({
                        "net": net_name, "layer": 1,
                        "x1": round(pts_dm[k][0], 3), "y1": round(pts_dm[k][1], 3),
                        "x2": round(pts_dm[k+1][0], 3), "y2": round(pts_dm[k+1][1], 3),
                        "w": trk_w, "clr": trk_clr,
                    })
                bridged_idx.add(pads.index(pb7))
        for i in range(len(pads)):
            if i in bridged_idx:
                continue
            active_pads.append(pads[i])
            for j in range(i + 1, len(pads)):
                if j in bridged_idx:
                    continue
                if pads[i]["ref"] == pads[j]["ref"] and math.hypot(pads[i]["x"] - pads[j]["x"], pads[i]["y"] - pads[j]["y"]) <= 0.45:
                    # Keep the pad further from any foreign neighbor if one is U0801.53 vs 54
                    if pads[i]["ref"] == "U0801" and pads[i]["num"] == "53" and pads[j]["num"] == "54":
                        active_pads[-1] = pads[j]
                    pre_bridges.append((pads[i], pads[j]))
                    bridged_idx.add(j)

        escapes = []
        for p in active_pads:
            fk = (p["ref"], p["num"])
            if fk in U0801_INNER_FANOUT and U0801_INNER_FANOUT[fk][0] == net_name:
                _fn, f_pts, f_li = U0801_INNER_FANOUT[fk]
                vx, vy = f_pts[-1]
                for k in range(len(f_pts) - 1):
                    fanout_pre_tracks.append({
                        "net": net_name, "layer": 1,
                        "x1": round(f_pts[k][0], 3), "y1": round(f_pts[k][1], 3),
                        "x2": round(f_pts[k+1][0], 3), "y2": round(f_pts[k+1][1], 3),
                        "w": trk_w, "clr": trk_clr,
                    })
                fanout_pre_vias.append({
                    "net": net_name, "x": round(vx, 3), "y": round(vy, 3),
                    "od": via_od, "drill": via_drill, "clr": trk_clr,
                })
                # Escape directly onto target inner/bottom layer (try f_li first, fallback to the other non-L1 layer if busy)
                use_li = f_li if not trk_blk[f_li, to_gy(vy), to_gx(vx)] else (3 - f_li)
                escapes.append((p, (use_li, to_gx(vx), to_gy(vy), [])))
                continue
            if fk in U0801_L1_RIBBONS and U0801_L1_RIBBONS[fk][0] == net_name:
                _rn, r_pts = U0801_L1_RIBBONS[fk]
                ex, ey = r_pts[-1]
                for k in range(len(r_pts) - 1):
                    fanout_pre_tracks.append({
                        "net": net_name, "layer": 1,
                        "x1": round(r_pts[k][0], 3), "y1": round(r_pts[k][1], 3),
                        "x2": round(r_pts[k+1][0], 3), "y2": round(r_pts[k+1][1], 3),
                        "w": trk_w, "clr": trk_clr,
                    })
                escapes.append((p, (0, to_gx(ex), to_gy(ey), [])))
                continue
            esc = None
            if prefer_u0801_inward and p["ref"] == "U0801" and p["num"] not in ("21", "22", "48", "49", "51", "52"):
                esc = self.find_u0801_inward_escape(p, trk_blk)
            if esc is None:
                esc = self.find_pad_escape(p, trk_blk)
            if esc is None and p["ref"] == "U0801":
                esc = self.find_u0801_inward_escape(p, trk_blk)
            if esc is None:
                return {"ok": False, "error": f"No escape for pad {p['ref']}.{p['num']}"}
            escapes.append((p, esc))
        # For multi-pin power nets (MCU_IOVDD/MCU_DVDD_1V1/3V3_DIG), start the tree at a non-U0801 trunk pad
        # (e.g. N_NT0801/02 or U0601 or open decoupling cap) so each U0801 pad can independently try outward OR inward!
        if net_info["tier"] == 4 and len(escapes) > 2:
            escapes.sort(key=lambda it: (1 if it[0]["ref"] == "U0801" else 0, it[0]["x"], it[0]["y"]))

        # TOPO-03 Zero-Stub Sequential Ordering for USB_OTG_DP / USB_OTG_DM:
        # J0101 (A6/B6 or A7/B7) -> U0201 bottom pin (P6/P4) -> U0201 top pin (P1/P3) -> R0402/R0401!
        if net_name in ("USB_OTG_DP", "USB_OTG_DM"):
            escapes.sort(key=lambda it: (it[0]["y"], it[0]["x"]))

        n = len(escapes)
        connected = [False] * n
        connected[0] = True
        connected_cells = set()
        p0, (l0, gx0, gy0, stub0) = escapes[0]
        connected_cells.add((l0, gx0, gy0))

        net_tracks = list(fanout_pre_tracks)
        net_vias = list(fanout_pre_vias)
        via_seen = {(round(v["x"], 2), round(v["y"], 2)) for v in net_vias}
        # Prevent same-net vias from overlapping earlier same-net vias (EasyEDA Hole-to-Hole >= 0.30mm!)
        for v in net_vias:
            self._stamp_capsule(via_blk, v["x"], v["y"], v["x"], v["y"], v["od"] + 0.35)
        for pa, pb in pre_bridges:
            ya, yb = pa["y"], pb["y"]
            if pa["ref"] == "U0801" and {pa["num"], pb["num"]} == {"53", "54"}:
                ya = yb = 44.82  # Inner pad tip -> 0.82mm clearance to U0801.52 USB_ISO_DP @ 44.00!
            net_tracks.append({
                "net": net_name, "layer": 1,
                "x1": round(pa["x"], 3), "y1": round(ya, 3),
                "x2": round(pb["x"], 3), "y2": round(yb, 3),
                "w": trk_w, "clr": trk_clr,
            })
        for i in range(len(stub0) - 1):
            x1, y1 = round(stub0[i][0], 3), round(stub0[i][1], 3)
            x2, y2 = round(stub0[i + 1][0], 3), round(stub0[i + 1][1], 3)
            if math.hypot(x2 - x1, y2 - y1) >= 0.005:
                net_tracks.append({
                    "net": net_name, "layer": LAYER_IDS[l0],
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "w": trk_w, "clr": trk_clr,
                })

        for step_idx in range(n - 1):
            if net_name in ("USB_OTG_DP", "USB_OTG_DM"):
                best_j = step_idx + 1
            else:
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
            orig_lj = lj
            path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None and orig_lj in (1, 2) and not trk_blk[3 - orig_lj, gyj, gxj]:
                lj = 3 - orig_lj
                path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None:
                lj = orig_lj
                path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy, max_expansions=220000)
            if path is None and orig_lj in (1, 2) and not trk_blk[3 - orig_lj, gyj, gxj]:
                lj = 3 - orig_lj
                path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy, max_expansions=220000)
            if path is None and pj["ref"] == "U0801" and pj["num"] not in ("21", "22", "48", "49", "51", "52") and net_info["tier"] >= 3:
                alt = self.find_u0801_inward_escape(pj, trk_blk) if not prefer_u0801_inward else self.find_pad_escape(pj, trk_blk)
                if alt is not None:
                    lj, gxj, gyj, stubj = alt
                    path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None and trk_w > net_info["min_w_mm"] + 0.01:
                trk_w = net_info["min_w_mm"]
                trk_blk, via_blk, same_net, pin_halo = self.build_masks_for_net(net_name, trk_w, trk_clr, pad_clr, via_od)
                path = self.astar_route_pair(lj, gxj, gyj, connected_cells, trk_blk, via_blk, pin_halo, strategy)
            if path is None:
                if (not prefer_u0801_inward) and any(p["ref"] == "U0801" for p in active_pads) and net_info["tier"] >= 3:
                    return self.route_net(net_info, prefer_u0801_inward=True)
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
                    # Prevent subsequent branches of the SAME multi-pin net from overlapping this via's drill hole!
                    self._stamp_capsule(via_blk, v["x"], v["y"], v["x"], v["y"], v["od"] + 0.35)

            for node in path:
                connected_cells.add(node)
            connected[best_j] = True

        tot_len = sum(math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"]) for t in net_tracks)
        mst_mm = max(0.1, net_info["mst_mm"])
        detour = round(tot_len / mst_mm, 2)
        layer_len = {1: 0.0, 16: 0.0, 2: 0.0}
        for t in net_tracks:
            layer_len[t["layer"]] = layer_len.get(t["layer"], 0.0) + math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"])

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
        rules = json.loads((ROOT / "3_nets" / "net_rules.json").read_text(encoding="utf-8"))
        for dp in rules.get("differential_pairs", []):
            np_name, nn_name = dp["positive"], dp["negative"]
            if np_name not in self.routed_nets or nn_name not in self.routed_nets:
                continue
            lp = self.routed_nets[np_name]["length_mm"]
            ln = self.routed_nets[nn_name]["length_mm"]
            diff = abs(lp - ln)
            if diff <= 0.35:
                print(f"  [DIFF OK] {dp['name']:<14}: P={lp:.2f}mm, N={ln:.2f}mm, skew={diff:.2f}mm (<=0.35mm)")
                continue

            short_net = np_name if lp < ln else nn_name
            need = diff - 0.15
            info = self.routed_nets[short_net]
            r_meta = self.rank_by_net[short_net]
            trk_w = info["width_mm"]
            trk_blk, _, _, pin_halo = self.build_masks_for_net(short_net, trk_w, r_meta["clr_mm"], r_meta["pad_clr_mm"], r_meta["via_od_mm"])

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
                    rem_need = need - added_total
                    max_h = min(3.2, max(0.4, rem_need / 2.0))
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
                                ok = True
                                for qa, qb in ((p1, p2), (p2, p3), (p3, p4)):
                                    steps = max(2, int(math.ceil(math.hypot(qb[0]-qa[0], qb[1]-qa[1]) / (GRID * 0.5))))
                                    for si in range(1, steps):
                                        sx = qa[0] + (qb[0] - qa[0]) * si / steps
                                        sy = qa[1] + (qb[1] - qa[1]) * si / steps
                                        gx, gy = to_gx(sx), to_gy(sy)
                                        if trk_blk[li, gy, gx] or (li == 0 and pin_halo[gy, gx] > 0.0):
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
                for qa, qb in ((p1, p2), (p2, p3), (p3, p4)):
                    self._stamp_capsule(trk_blk[li], qa[0], qa[1], qb[0], qb[1], trk_w + r_meta["clr_mm"] + 0.05)
                added_total += gain

            info["tracks"] = tracks
            info["length_mm"] = round(sum(math.hypot(t["x2"]-t["x1"], t["y2"]-t["y1"]) for t in tracks), 2)
            self.committed_tracks = [t for t in self.committed_tracks if t["net"] != short_net] + tracks
            lp2 = self.routed_nets[np_name]["length_mm"]
            ln2 = self.routed_nets[nn_name]["length_mm"]
            print(f"  [DIFF MATCH] {dp['name']:<14}: P={lp2:.2f}mm, N={ln2:.2f}mm, skew={abs(lp2-ln2):.2f}mm (added +{added_total:.2f}mm on {short_net})")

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
    ap.add_argument("--batch", type=str, default=None, help="Batch name e.g. B1_CRITICAL, B2_ANALOG, B3_POWER, B4_DIGITAL or ALL")
    ap.add_argument("--reset", action="store_true", help="Reset routes_state.json before routing")
    ap.add_argument("--reserve-g6", action="store_true", help="Respect pre-reserved Gate 6 GND vias & L1 stubs in 6_finish/g6_gnd_plan.json")
    args = ap.parse_args()

    all_pads, comp_centers, plan, ranking = load_geometry()
    bg = BoardGrid(all_pads, plan, ranking)
    if args.reserve_g6:
        bg.load_g6_reservations(ROOT / "6_finish" / "g6_gnd_plan.json")
    if args.reset and STATE_PATH.exists():
        STATE_PATH.unlink()
    bg.load_state(STATE_PATH)

    if args.batch and args.batch != "ALL":
        targets = [r for r in ranking["ranked_nets"] if r["batch"] == args.batch]
    else:
        targets = ranking["ranked_nets"]

    t0 = time.time()
    base_routed = dict(bg.routed_nets)
    base_tracks = list(bg.committed_tracks)
    base_vias = list(bg.committed_vias)
    order = list(targets)
    promoted = set()

    for ripup_pass in range(8):
        if ripup_pass > 0:
            bg.routed_nets = dict(base_routed)
            bg.committed_tracks = list(base_tracks)
            bg.committed_vias = list(base_vias)
            print(f"\n  [RIPUP PASS {ripup_pass}] Re-routing batch {args.batch or 'ALL'} with promoted nets: {sorted(promoted)}")
        failures = []
        andons = []
        batch_tracks = 0
        batch_vias = 0
        for r in order:
            nn = r["net"]
            if nn in bg.routed_nets:
                continue
            res = bg.route_net(r)
            if not res["ok"]:
                failures.append((r["rank"], nn, res["error"]))
                print(f"  [FAIL] #{r['rank']:02d} {nn:<18} ({r['net_class']}): {res['error']}")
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
                f"  [OK]   #{r['rank']:02d} {nn:<18} w={res['width_mm']:.2f} "
                f"L={res['length_mm']:5.1f}mm (MST {res['mst_mm']:5.1f}, {res['detour_ratio']:4.2f}x) "
                f"vias={res['via_count']:2d} segs={len(res['tracks']):2d}{flag}"
            )
        if not failures:
            break
        # Promote failed nets to front of their NetClass sub-group (preserving inter-class priority!)
        failed_names = [f[1] for f in failures]
        promoted.update(failed_names)
        new_order = []
        # Group by net_class preserving first-seen class order
        cls_seq = []
        for r in order:
            if r["net_class"] not in cls_seq:
                cls_seq.append(r["net_class"])
        for cn in cls_seq:
            grp = [r for r in order if r["net_class"] == cn]
            prio = [r for r in grp if r["net"] in failed_names]
            rest = [r for r in grp if r["net"] not in failed_names]
            new_order.extend(prio + rest)
        if new_order == order:
            break
        order = new_order

    if args.batch in (None, "ALL", "B1_CRITICAL"):
        bg.match_diff_pairs()

    bg.save_state(STATE_PATH)
    dt = time.time() - t0
    print(f"\n=== BATCH SUMMARY ({args.batch or 'ALL'}) in {dt:.1f}s ===")
    print(f"Routed total: {len(bg.routed_nets)}/71 | Batch new: tracks={batch_tracks}, vias={batch_vias}")
    print(f"Failures: {len(failures)} | Complexity Andon flags: {len(andons)}")
    if failures:
        print("FAILURES:", failures)
        sys.exit(1)

if __name__ == "__main__":
    main()
