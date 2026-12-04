#!/usr/bin/env python3
"""
Gate 4 (4_preplace): Deterministic 288-Footprint Pre-Place Plan Generator — VERSO-4 (Option A: 92.0 x 100.0 mm)

Board: 92.0 x 100.0 mm (within JLCPCB 100x100mm standard 4-layer tier, single-sided Top PCBA)
Stackup: 4-Layer JLCPCB JLC04161H-7628 1.6mm FR4-TG155 1oz
Mechanical Anchors (Hard Lock):
  - Bottom edge USB-C OTG: J0101 @ (46.0, 4.5) rot=0
  - Top edge 4x Banana wire pads (19.05mm pitch centered on X=46.0):
      J2101 [CH1]     @ (17.4, 96.5)
      J2102 [COM]     @ (36.5, 96.5)
      J2401 [CH2/GEN] @ (55.5, 96.5)
      J3301 [mA/A]    @ (74.6, 96.5)
  - Right edge 20P RA Box Header: CN3901 @ (83.5, 44.0) rot=90
  - 4x M2.5 NPTH Mounting Holes (drill 2.70mm, EasyEDA keepout R=3.2mm, placement guard R=4.0mm):
      MH0001 (4.0, 4.0), MH0002 (88.0, 4.0), MH0003 (4.0, 96.0), MH0004 (88.0, 96.0)
  - Galvanic Isolation Barrier (TOPO-01):
      Y = [14.5, 19.5] mm (5.00 mm copper void across all 4 layers, X = 0..92 mm)
      ONLY PS0501 (rot=90 @ 22.0, 18.3) and U0401 (rot=0 @ 48.0, 17.0) straddle it.

Zero copper routing (0 tracks, 0 vias, 0 pours).
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
INV_PATH = ROOT / "3_nets" / "net_inventory.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"
REF_PATH = ROOT / "3_nets" / "integrated" / "project_ref.json"
OUT_PLAN = ROOT / "4_preplace" / "preplace_plan.json"

BOARD_W = 92.0
BOARD_H = 100.0
BARRIER_Y_LO = 15.5
BARRIER_Y_HI = 20.5

MOUNTING_HOLES = [
    {"name": "MH0001", "x_mm": 4.0,  "y_mm": 4.0,  "drill_mm": 2.70, "keepout_r_mm": 4.0},
    {"name": "MH0002", "x_mm": 88.0, "y_mm": 4.0,  "drill_mm": 2.70, "keepout_r_mm": 4.0},
    {"name": "MH0003", "x_mm": 4.0,  "y_mm": 96.0, "drill_mm": 2.70, "keepout_r_mm": 4.0},
    {"name": "MH0004", "x_mm": 88.0, "y_mm": 96.0, "drill_mm": 2.70, "keepout_r_mm": 4.0},
]

# True 3D physical body envelopes (local coords at rot=0: minX, maxX, minY, maxY in mm)
BODY_OVERRIDES = {
    "J0101":  (-4.9,  4.9, -4.4,  3.1),    # USB-C 16P 8.94x7.35mm body + shell pads
    "PS0501": (-10.0, 10.0, -3.5, 3.5),    # F0505S-2WR3 SIP-4 19.7x7.0mm body
    "U0401":  (-5.2,  5.2, -6.0,  6.0),    # ADUM3160 SOIC-16 Wide 10.3x10.3mm
    "CN3901": (-16.6, 16.6, -11.4, 4.5),   # 2.54-2x10P RA Box Header 33.0x13.9mm shroud
    "BZ2001": (-6.3,  6.3, -6.1,  6.1),    # PKLCS1212E4001-R1 12.0x12.0mm piezo body
    "F3301":  (-10.8, 10.8, -2.1, 2.1),    # RL60-300 PTC disc L21.3xW3.0mm
    "K2101":  (-5.1,  5.1, -4.5,  4.5),    # G6KU-2F-Y 10.0x6.5mm body + 8.8mm pads
    "K2201":  (-5.1,  5.1, -4.5,  4.5),
    "K2301":  (-5.1,  5.1, -4.5,  4.5),
    "K2401":  (-5.1,  5.1, -4.5,  4.5),
    "K3501":  (-5.1,  5.1, -4.5,  4.5),
    "SW1301": (-3.6,  3.6, -2.7,  2.7),    # TS-1187A 5.1x5.1mm + 7.0mm pads
    "U1101":  (-5.4,  5.4, -5.4,  5.4),    # RP2354B QFN-80 10.5x10.5mm
    "U3101":  (-5.2,  5.2, -4.6,  4.6),    # MS9280 SSOP-28
    "U3201":  (-5.2,  5.2, -4.6,  4.6),    # MS9280 SSOP-28
    "U3601":  (-5.0,  5.0, -3.9,  3.9),    # MS9708 TSSOP-28
    "U3301":  (-3.5,  3.5, -3.9,  3.9),    # ADS131M04 TSSOP-20
    "U4001":  (-4.1,  4.1, -4.0,  4.0),    # SN74LVC8T245 TSSOP-24
    "U1401":  (-5.1,  5.1, -3.7,  3.7),    # 74HC595 SOIC-16
    "U1501":  (-5.1,  5.1, -3.7,  3.7),
    "U2701":  (-2.3,  2.3, -4.6,  4.6),    # AQY210SX SOP-4
    "R3301":  (-3.8,  3.8, -1.8,  1.8),    # 2512 50mR 3W Shunt
    "D3301":  (-3.1,  3.1, -2.0,  2.0),    # S3MB SMB
    "D3302":  (-3.1,  3.1, -2.0,  2.0),
    "J2101":  (-1.3,  1.3, -1.3,  1.3),    # 18AWG solder wire pad clearance
    "J2102":  (-1.3,  1.3, -1.3,  1.3),
    "J2401":  (-1.3,  1.3, -1.3,  1.3),
    "J3301":  (-1.3,  1.3, -1.3,  1.3),
}

def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (dx * c - dy * s, dx * s + dy * c)

def get_local_bbox(metric: dict):
    des = metric["designator"]
    pb = metric["padBboxLocal_mm"]
    minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]
    if des in BODY_OVERRIDES:
        ox1, ox2, oy1, oy2 = BODY_OVERRIDES[des]
        minx, maxx = min(minx, ox1), max(maxx, ox2)
        miny, maxy = min(miny, oy1), max(maxy, oy2)
    return (minx, maxx, miny, maxy)

def world_bbox(metric: dict, x: float, y: float, rot: float):
    minx, maxx, miny, maxy = get_local_bbox(metric)
    pts = [rot_pt(minx, miny, rot), rot_pt(maxx, miny, rot), rot_pt(maxx, maxy, rot), rot_pt(minx, maxy, rot)]
    xs = [x + p[0] for p in pts]
    ys = [y + p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))

def world_pads(metric: dict, x: float, y: float, rot: float):
    out = []
    for p in metric["pads"]:
        rx, ry = rot_pt(p["dx_mm"], p["dy_mm"], rot)
        out.append({"num": p["num"], "net": p["net"], "x": x + rx, "y": y + ry})
    return out

def box_gap(b1, b2):
    dx = max(0.0, b1[0] - b2[2], b2[0] - b1[2])
    dy = max(0.0, b1[1] - b2[3], b2[1] - b1[3])
    if dx == 0.0 and dy == 0.0:
        ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
        oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
        return -min(ox, oy)
    return math.hypot(dx, dy)

def main():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    inv = json.loads(INV_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    proj_ref = json.loads(REF_PATH.read_text(encoding="utf-8"))

    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    assert len(m_by_ref) == 288, f"Expected 288 footprints, got {len(m_by_ref)}"

    nets_raw = inv["nets"]
    net_items = list(nets_raw.items()) if isinstance(nets_raw, dict) else [(n.get("net") or n.get("name"), n) for n in nets_raw]
    net_dom = {k: v["domain"] for k, v in net_items}
    comp_doms = defaultdict(set)
    for k, v in net_items:
        for p in v["pins"]:
            ref = p.split(".")[0] if isinstance(p, str) else p["ref"]
            comp_doms[ref].add(v["domain"])

    def get_comp_domain(ref):
        ds = comp_doms[ref]
        if len(ds) == 2:
            return "BARRIER"
        return next(iter(ds)) if ds else "ISO_MEAS"

    # =========================================================================
    # STAGE 1: Spacious 92x100mm Floorplan Anchors (3-5mm routing streets!)
    # =========================================================================
    ANCHORS = {
        # --- ZONE H: HOST_OTG (Y = 0.8 .. 14.0 mm) ---
        "J0101":    (46.0,  4.5,   0, "HARD_MECH", "HOST_OTG"),   # Bottom-center USB-C 16P
        "U0201":    (55.2, 10.2,   0, "SOFT_IC",   "HOST_OTG"),   # USBLC6-2SC6 right-inline to U0401 P6-7
        "U0301":    (33.5,  8.2,   0, "SOFT_IC",   "HOST_OTG"),   # TPS2553D OTG eFuse
        "N_NT0301": (37.5,  6.5, 180, "SOFT_NT",   "HOST_OTG"),   # 5V_OTG_RAW -> OTG_EFUSE_IN
        "N_NT0302": (29.5, 10.0, 180, "SOFT_NT",   "HOST_OTG"),   # OTG_EFUSE_OUT -> 5V_OTG_LIM
        "R0302":    (33.5, 11.1,   0, "SOFT_TOPO", "HOST_OTG"),   # TOPO-09: ILIM 68k <2mm to U0301.5

        # --- ZONE B: 5.0 mm GALVANIC ISOLATION BARRIER (Y = 15.5 .. 20.5 mm) ---
        "PS0501":   (22.0, 19.3,  90, "HARD_ISO",  "ISO_BARRIER"), # F0505S-2WR3 (P1/2 <15.5, P5/7 >20.5)
        "U0401":    (48.0, 18.0,   0, "HARD_ISO",  "ISO_BARRIER"), # ADUM3160 (P1-8 <15.5, P9-16 >20.5)
        "N_C0405":  (41.2, 24.0,  90, "SOFT_NEAR", "ISO_BARRIER"), # 100nF 3V3_DIG right by U0401.15-16
        "N_C0406":  (45.5, 25.6,   0, "SOFT_NEAR", "ISO_BARRIER"), # 10uF 3V3_DIG right by U0401.12-14
        "R0403":    (49.5, 25.6,   0, "SOFT_NEAR", "ISO_BARRIER"), # 24R USB_ISO_DDM right by U0401.11
        "R0404":    (52.5, 25.6,   0, "SOFT_NEAR", "ISO_BARRIER"), # 24R USB_ISO_DDP right by U0401.10

        # --- ZONE P: ISOLATED POWER & PRECISION REF (Quiet Left Corridor X=4..38, Y=22..70) ---
        "FB0501":   (28.0, 27.5,   0, "SOFT_PWR",  "ISO_POWER"),   # 5V_ISO_RAW -> 5V_ISO by PS0501.7
        "D0501":    (28.5, 23.5,   0, "SOFT_PWR",  "ISO_POWER"),   # 5.1V Zener clamp
        "U0601":    ( 9.5, 29.5,   0, "SOFT_IC",   "ISO_POWER"),   # LM27762 +-4V0_ANA
        "N_NT0601": (13.5, 31.7, 180, "SOFT_NT",   "ISO_POWER"),   # 5V_ISO -> LM27762_VIN
        "N_NT0602": ( 5.5, 31.7,   0, "SOFT_NT",   "ISO_POWER"),   # POS_4V0_ANA -> LM27762_VOUTP
        "U0701":    (35.0, 23.8, 180, "SOFT_IC",   "ISO_POWER"),   # TPS7A2033 3V3_DIG
        "U0801":    ( 9.5, 43.0,   0, "SOFT_IC",   "ISO_POWER"),   # TPS7A2033 3V3_ANA
        "U0901":    ( 9.5, 54.0,   0, "SOFT_IC",   "ISO_REF"),     # REF5025 2V5_REF
        "U1001":    ( 9.5, 65.5,   0, "SOFT_IC",   "ISO_REF"),     # OPA2197 1V0_MID & OHM_REF

        # --- ZONE A: TOP BANANA PADS (19.05mm pitch) & HV AFE / RELAYS (Y = 66 .. 98 mm) ---
        "J2101":    (17.4, 96.5,   0, "HARD_MECH", "TOP_BANANA"),  # CH1 Banana pad
        "J2102":    (36.5, 96.5,   0, "HARD_MECH", "TOP_BANANA"),  # COM (GND_ISO) Banana pad
        "J2401":    (55.5, 96.5,   0, "HARD_MECH", "TOP_BANANA"),  # CH2/GEN Banana pad
        "J3301":    (74.6, 96.5,   0, "HARD_MECH", "TOP_BANANA"),  # mA/A Banana pad

        "K2201":    (12.5, 86.5,   0, "SOFT_RLY",  "HV_AFE"),      # CH1 1:20 Attenuator Relay
        "K2101":    (27.0, 87.5,   0, "SOFT_RLY",  "HV_AFE"),      # CH1/CH2 AC/DC Relay
        "K2301":    (42.0, 87.5,   0, "SOFT_RLY",  "HV_AFE"),      # CH2 1:20 Attenuator Relay
        "K2401":    (56.0, 87.5,   0, "SOFT_RLY",  "HV_AFE"),      # CH2/AWG Gen Relay
        "U2701":    (21.0, 76.0,   0, "SOFT_IC",   "HV_AFE"),      # AQY210SX 350V OHM PhotoMOS
        "D2501":    (12.5, 76.5,   0, "SOFT_AFE",  "HV_AFE"),      # BAV99 CH1 Clamp
        "D2601":    (42.0, 76.5,   0, "SOFT_AFE",  "HV_AFE"),      # BAV99 CH2 Clamp

        "U2801":    (31.0, 76.0,   0, "SOFT_IC",   "AFE_CHAIN"),   # OPA2197 Stage-1 Dual Buffer
        "U2901":    (24.5, 67.5,   0, "SOFT_IC",   "AFE_CHAIN"),   # OPA365 CH1 Stage-2
        "U3001":    (36.0, 67.5,   0, "SOFT_IC",   "AFE_CHAIN"),   # OPA365 CH2 Stage-2

        # --- RELAY H-BRIDGE DRIVERS (Right next to each relay with generous cap space!) ---
        "U1601":    ( 4.5, 79.0,   0, "SOFT_IC",   "RLY_DRV"),     # DRV8837 -> K2201 (RLY1)
        "U1901":    (34.5, 87.5,  90, "SOFT_IC",   "RLY_DRV"),     # DRV8837 -> K2101 (RLY4)
        "U1701":    (49.0, 84.0,   0, "SOFT_IC",   "RLY_DRV"),     # DRV8837 -> K2301 (RLY2)
        "U1801":    (53.5, 78.5,   0, "SOFT_IC",   "RLY_DRV"),     # DRV8837 -> K2401 (RLY3)
        "U3401":    (64.5, 77.5,   0, "SOFT_IC",   "RLY_DRV"),     # DRV8837 -> K3501 (RLY5)

        # --- ZONE B: DUAL 35MSPS ADCs (10mm Wide Bus Highway to U1101!) ---
        "U3101":    (25.5, 57.0,  90, "SOFT_IC",   "ADC_DUAL"),    # MS9280 CH1 (D0-9 face RIGHT to MCU)
        "U3201":    (25.5, 43.0,  90, "SOFT_IC",   "ADC_DUAL"),    # MS9280 CH2 (D0-9 face RIGHT to MCU)

        # --- ZONE D: TOP-RIGHT 4A DMM SHUNT + KELVIN + ADS131M04 ---
        "F3301":    (73.5, 89.5,   0, "SOFT_SHUNT","DMM_SHUNT"),   # RL60-300 3A PTC (21.3x3mm)
        "R3301":    (83.5, 82.5,   0, "SOFT_SHUNT","DMM_SHUNT"),   # 50mR 3W 2512 Shunt
        "K_NT3301": (81.5, 79.0, 270, "SOFT_KELV", "DMM_SHUNT"),   # Kelvin HI_P tap on R3301
        "K_NT3302": (85.5, 79.0, 270, "SOFT_KELV", "DMM_SHUNT"),   # Kelvin HI_N tap on R3301
        "K3501":    (72.0, 80.5,   0, "SOFT_RLY",  "DMM_SHUNT"),   # G6KU-2F-Y Shunt Relay
        "R3302":    (75.0, 72.5,   0, "SOFT_SHUNT","DMM_SHUNT"),   # 10R 0.1% 1206 Shunt
        "K_NT3303": (73.0, 69.8, 270, "SOFT_KELV", "DMM_SHUNT"),   # Kelvin LO_P tap on R3302
        "K_NT3304": (77.0, 69.8, 270, "SOFT_KELV", "DMM_SHUNT"),   # Kelvin LO_N tap on R3302
        "D3301":    (84.5, 74.0,   0, "SOFT_SHUNT","DMM_SHUNT"),   # S3MB Clamp +
        "D3302":    (84.5, 68.5, 180, "SOFT_SHUNT","DMM_SHUNT"),   # S3MB Clamp -
        "U3301":    (71.5, 63.0, 180, "SOFT_IC",   "DMM_ADC"),     # ADS131M04 (inputs UP, SPI DOWN)

        # --- ZONE C: RP2354B MCU SANCTUARY (4-Side Open Routing Streets!) ---
        "U1101":    (45.5, 50.0,   0, "SOFT_IC",   "MCU_CORE"),    # RP2354B QFN-80
        "N_NT1101": (52.5, 53.0,  90, "SOFT_NT",   "MCU_CORE"),    # 3V3_DIG -> MCU_IOVDD
        "N_NT1102": (51.2, 57.2, 270, "SOFT_NT",   "MCU_CORE"),    # 3V3_DIG -> MCU_VREG_VIN
        "L1101":    (48.3, 57.2,   0, "SOFT_TOPO", "MCU_CORE"),    # TOPO-05: 3.3uH SMPS <2.5mm to P63
        "Y1201":    (44.0, 41.0,   0, "SOFT_TOPO", "MCU_XTAL"),    # TOPO-05: 12MHz XTAL <4mm to P30-31
        "SW1301":   (41.5, 61.0,   0, "SOFT_MECH", "MCU_CORE"),    # Internal BOOTSEL tactile SW
        "TP1101":   (48.0, 41.0,  90, "SOFT_TP",   "MCU_CORE"),    # SWD PAD 1
        "TP1102":   (50.2, 41.0,  90, "SOFT_TP",   "MCU_CORE"),    # SWD PAD 2
        "TP1103":   (52.4, 41.0,  90, "SOFT_TP",   "MCU_CORE"),    # SWD PAD 3
        "TP1104":   (54.6, 41.0,  90, "SOFT_TP",   "MCU_CORE"),    # SWD PAD 4
        "U1401":    (37.5, 32.0,   0, "SOFT_IC",   "CTRL_SR"),     # 74HC595 #1 (Relays)
        "U1501":    (49.5, 32.0,   0, "SOFT_IC",   "CTRL_SR"),     # 74HC595 #2 (System)

        # --- ZONE G: 125MSPS AWG DAC + AMP + CLAMP ---
        "U3601":    (59.0, 56.5,  90, "SOFT_IC",   "AWG_CHAIN"),   # MS9708 DAC
        "U3701":    (59.0, 68.5,   0, "SOFT_IC",   "AWG_CHAIN"),   # LMH6643MAX AWG Amp
        "D3801":    (59.0, 75.5,   0, "SOFT_AWG",  "AWG_CHAIN"),   # BAV99 AWG Output Clamp -> K2401

        # --- ZONE E: RIGHT-EDGE 20P RA HEADER + 8ch LOGIC ANALYZER + POD SWITCH + BUZZER ---
        "CN3901":   (83.5, 44.0,  90, "HARD_MECH", "RIGHT_LA"),    # 20P RA Box Header (X=[79.0..94.9], Y=[27.4..60.6])
        "U4001":    (64.5, 45.0,  90, "SOFT_IC",   "RIGHT_LA"),    # SN74LVC8T245 LA Buffer
        "U4101":    (71.5, 50.5,   0, "SOFT_IC",   "RIGHT_LA"),    # SRV05-4 LA ESD Lo
        "U4201":    (71.5, 41.5,   0, "SOFT_IC",   "RIGHT_LA"),    # SRV05-4 LA ESD Hi
        "U4301":    (71.5, 33.5,   0, "SOFT_IC",   "RIGHT_LA"),    # USBLC6 TRIG_AUX ESD
        "U4401":    (72.5, 26.0,   0, "SOFT_IC",   "RIGHT_LA"),    # TPS2553D 3V3_POD Switch
        "R4402":    (72.5, 28.9,   0, "SOFT_TOPO", "RIGHT_LA"),    # TOPO-09: ILIM 232k <2mm to U4401.5
        "C4402":    (72.5, 22.6,   0, "SOFT_PWR",  "RIGHT_LA"),    # 10uF 3V3_DIG input cap
        "C4404":    (76.2, 25.0,  90, "SOFT_PWR",  "RIGHT_LA"),    # 10uF 3V3_POD output cap
        "R4401":    (76.2, 29.0,  90, "SOFT_PASS", "RIGHT_LA"),    # 10k POD_3V3_EN PD
        "R4403":    (76.2, 32.0,  90, "SOFT_PASS", "RIGHT_LA"),    # 10k POD_FAULT_N PU
        # Dedicated neat inline column of 8x 100R LA series resistors right between ESD (71.5) & CN3901 (79.0)!
        "R3901":    (76.0, 55.4,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D0 -> CN3901.1
        "R3902":    (76.0, 52.8,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D1 -> CN3901.3
        "R3903":    (76.0, 50.3,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D2 -> CN3901.5
        "R3904":    (76.0, 47.8,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D3 -> CN3901.7
        "R3905":    (76.0, 45.2,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D4 -> CN3901.9
        "R3906":    (76.0, 42.7,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D5 -> CN3901.11
        "R3907":    (76.0, 40.2,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D6 -> CN3901.13
        "R3908":    (76.0, 37.6,   0, "SOFT_LA",   "RIGHT_LA"),    # LA_D7 -> CN3901.15
        "R4301":    (76.0, 35.1,   0, "SOFT_LA",   "RIGHT_LA"),    # TRIG_AUX -> CN3901.17

        # --- BUZZER (Generous acoustic coupling area near right edge!) ---
        "BZ2001":   (62.5, 29.0,   0, "SOFT_MECH", "BUZZER"),      # PKLCS1212 12x12mm
        "Q2001":    (58.5, 39.0,   0, "SOFT_IC",   "BUZZER"),      # AO3400A Buzzer MOSFET
    }

    placed = {}
    placed_box = {}
    placed_pads = {}

    def is_valid_pos(ref, x, y, rot, min_gap=0.70):
        dom = get_comp_domain(ref)
        m = m_by_ref[ref]
        bx = world_bbox(m, x, y, rot)
        pads = world_pads(m, x, y, rot)

        edge_pad = 1.0
        if ref == "J0101":
            if bx[0] < 1.0 or bx[2] > BOARD_W - 1.0 or bx[3] > BOARD_H - 1.0:
                return False, "edge"
        elif ref == "CN3901":
            if bx[0] < 1.0 or bx[1] < 1.0 or bx[3] > BOARD_H - 1.0:
                return False, "edge"
        else:
            if bx[0] < edge_pad or bx[2] > BOARD_W - edge_pad or bx[1] < edge_pad or bx[3] > BOARD_H - edge_pad:
                return False, "edge"

        for mh in MOUNTING_HOLES:
            cx = max(bx[0], min(mh["x_mm"], bx[2]))
            cy = max(bx[1], min(mh["y_mm"], bx[3]))
            if math.hypot(cx - mh["x_mm"], cy - mh["y_mm"]) < mh["keepout_r_mm"]:
                return False, f"MH:{mh['name']}"

        if dom == "HOST_OTG":
            if bx[3] > BARRIER_Y_LO - 0.50:
                return False, "barrier_host"
        elif dom == "ISO_MEAS":
            if bx[1] < BARRIER_Y_HI + 0.50:
                return False, "barrier_iso"
        elif dom == "BARRIER":
            for p in pads:
                if BARRIER_Y_LO - 0.3 <= p["y"] <= BARRIER_Y_HI + 0.3:
                    return False, f"barrier_pad:{p['num']}"

        for oref, obx in placed_box.items():
            if box_gap(bx, obx) < min_gap:
                return False, f"collide:{oref}"

        return True, "OK"

    anchor_issues = []
    for ref, (x, y, rot, lock, zone) in ANCHORS.items():
        ok, reason = is_valid_pos(ref, x, y, rot, min_gap=0.65)
        if not ok:
            anchor_issues.append((ref, x, y, rot, reason))
        placed[ref] = (x, y, rot, lock, zone)
        placed_box[ref] = world_bbox(m_by_ref[ref], x, y, rot)
        placed_pads[ref] = world_pads(m_by_ref[ref], x, y, rot)

    if anchor_issues:
        print("STAGE-1 ANCHOR ISSUES:")
        for it in anchor_issues:
            print(" ", it)
        raise SystemExit(1)

    print(f"[Stage 1] {len(placed)} anchor footprints placed with ZERO collisions (min_gap>=0.65mm)!")

    # =========================================================================
    # STAGE 2: Pin-Targeted Spiral Placement for Remaining ~198 Support Passives
    # Spacious min_gap = 0.70 mm for effortless 0.60/0.30mm via fanout!
    # =========================================================================
    remaining = [r for r in sorted(m_by_ref.keys()) if r not in placed]

    def page_num(ref):
        m = re.match(r"^(?:[A-Z]_)?[A-Za-z]+(\d{2})\d{2}$", ref)
        return int(m.group(1)) if m else 99

    def find_parent_anchor(ref):
        pp = page_num(ref)
        prio = {"U": 0, "PS": 1, "K": 2, "CN": 3, "Q": 4, "D": 5, "Y": 6, "SW": 7, "J": 8}
        cands = []
        for aref in placed:
            m = re.match(r"^([A-Za-z]+)(\d{2})01$", aref)
            if m and int(m.group(2)) == pp:
                cands.append((prio.get(m.group(1), 9), aref))
        if cands:
            cands.sort()
            return cands[0][1]
        return None

    def rem_sort_key(ref):
        is_near = 0 if ref.startswith("N_") else 1
        is_smps_xtal = 0 if ref in ("N_C1105", "N_C1106", "N_C1201", "N_C1202", "R1201", "R0401", "R0402") else 1
        return (is_smps_xtal, is_near, page_num(ref), ref)

    remaining.sort(key=rem_sort_key)

    def build_spiral(step_mm, max_r_mm):
        pts = [(0.0, 0.0)]
        for rad_i in range(1, int(max_r_mm / step_mm) + 1):
            r = rad_i * step_mm
            n_ang = max(8, int(2 * math.pi * rad_i))
            for k in range(n_ang):
                ang = 2 * math.pi * k / n_ang
                gx = round((r * math.cos(ang)) / step_mm) * step_mm
                gy = round((r * math.sin(ang)) / step_mm) * step_mm
                pts.append((gx, gy))
        seen, out = set(), []
        for pt in pts:
            if pt not in seen:
                seen.add(pt)
                out.append(pt)
        return out

    spiral_fast = build_spiral(0.50, 14.0)
    spiral_fine = build_spiral(0.25, 14.0)
    spiral_wide = build_spiral(0.75, 40.0)

    net_placed_pads = defaultdict(list)
    for oref, opads in placed_pads.items():
        for op in opads:
            if op["net"]:
                net_placed_pads[op["net"]].append((oref, op["x"], op["y"]))

    def get_target_for_passive(ref):
        m = m_by_ref[ref]
        parent = find_parent_anchor(ref)
        non_gnd_nets = [p["net"] for p in m["pads"] if p["net"] and p["net"] not in ("GND_ISO", "GND_OTG")]
        parent_pts, other_pts = [], []
        for net in non_gnd_nets:
            for oref, ox, oy in net_placed_pads.get(net, ()):
                if oref == parent:
                    parent_pts.append((ox, oy))
                else:
                    other_pts.append((ox, oy))

        if ref == "N_C1105":
            pts = [p for p in placed_pads["U1101"] if p["num"] == "65"]
            if pts:
                return (pts[0]["x"], pts[0]["y"] + 1.5), non_gnd_nets
        if ref == "N_C1106":
            pts = [p for p in placed_pads["U1101"] if p["num"] in ("61", "64")]
            if pts:
                return (sum(p["x"] for p in pts)/len(pts), sum(p["y"] for p in pts)/len(pts) + 1.5), non_gnd_nets

        if ref.startswith("N_") and parent_pts:
            if len(parent_pts) > 1:
                pp = page_num(ref)
                sibs = [placed[r][:2] for r in placed if r.startswith("N_") and page_num(r) == pp]
                if sibs:
                    best_pt = max(parent_pts, key=lambda pt: min(math.hypot(pt[0]-s[0], pt[1]-s[1]) for s in sibs))
                    return best_pt, non_gnd_nets
            return parent_pts[0], non_gnd_nets

        if parent_pts and other_pts:
            px = sum(p[0] for p in parent_pts) / len(parent_pts)
            py = sum(p[1] for p in parent_pts) / len(parent_pts)
            ox = sum(p[0] for p in other_pts) / len(other_pts)
            oy = sum(p[1] for p in other_pts) / len(other_pts)
            return (0.65 * px + 0.35 * ox, 0.65 * py + 0.35 * oy), non_gnd_nets
        if parent_pts:
            return (sum(p[0] for p in parent_pts)/len(parent_pts), sum(p[1] for p in parent_pts)/len(parent_pts)), non_gnd_nets
        if other_pts:
            return (sum(p[0] for p in other_pts)/len(other_pts), sum(p[1] for p in other_pts)/len(other_pts)), non_gnd_nets
        if parent and parent in placed:
            return (placed[parent][0], placed[parent][1]), non_gnd_nets
        return (46.0, 50.0), non_gnd_nets

    def best_rot_at(ref, x, y, gap=0.70):
        m = m_by_ref[ref]
        best_r = None
        best_cost = 1e18
        for r in (0, 90, 180, 270):
            ok, _ = is_valid_pos(ref, x, y, r, min_gap=gap)
            if not ok:
                continue
            cost = 0.0
            for p in world_pads(m, x, y, r):
                net = p["net"]
                if not net or net in ("GND_ISO", "GND_OTG"):
                    continue
                pts = net_placed_pads.get(net)
                if pts:
                    cost += min(math.hypot(p["x"] - ox, p["y"] - oy) for _, ox, oy in pts)
            if cost < best_cost:
                best_cost = cost
                best_r = r
        return best_r

    failed_rem = []
    for ref in remaining:
        (tx, ty), _ = get_target_for_passive(ref)
        dom = get_comp_domain(ref)
        if dom == "HOST_OTG":
            ty = min(ty, BARRIER_Y_LO - 1.5)
        elif dom == "ISO_MEAS":
            ty = max(ty, BARRIER_Y_HI + 1.5)

        tx = round(tx / 0.50) * 0.50
        ty = round(ty / 0.50) * 0.50
        found = None
        for sp_list in (spiral_fast, spiral_fine, spiral_wide):
            for dx, dy in sp_list:
                cx = round(tx + dx, 3)
                cy = round(ty + dy, 3)
                r = best_rot_at(ref, cx, cy, gap=0.70)
                if r is not None:
                    found = (cx, cy, r)
                    break
            if found is not None:
                break
        if found is None:
            failed_rem.append(ref)
            continue
        cx, cy, r = found
        parent = find_parent_anchor(ref)
        zone = placed[parent][4] if parent and parent in placed else ("HOST_OTG" if dom == "HOST_OTG" else "ISO_MISC")
        placed[ref] = (cx, cy, r, "SOFT_PASSIVE", zone)
        placed_box[ref] = world_bbox(m_by_ref[ref], cx, cy, r)
        wp = world_pads(m_by_ref[ref], cx, cy, r)
        placed_pads[ref] = wp
        for op in wp:
            if op["net"]:
                net_placed_pads[op["net"]].append((ref, op["x"], op["y"]))

    if failed_rem:
        print(f"ERROR: Failed to place {len(failed_rem)} components: {failed_rem}")
        raise SystemExit(1)

    print(f"[Stage 2] All {len(placed)}/288 footprints placed with ZERO collisions (min_gap>=0.70mm)!")

    # =========================================================================
    # STAGE 3: Comprehensive Gate 4 Quantitative Audits
    # =========================================================================
    refs_sorted = sorted(placed.keys())
    min_pair_gap = 1e9
    min_pair = None
    for i in range(len(refs_sorted)):
        r1, b1 = refs_sorted[i], placed_box[refs_sorted[i]]
        for j in range(i + 1, len(refs_sorted)):
            r2 = refs_sorted[j]
            g = box_gap(b1, placed_box[r2])
            if g < min_pair_gap:
                min_pair_gap, min_pair = g, (r1, r2)

    barrier_pad_violations = []
    domain_side_violations = []
    for ref in refs_sorted:
        for p in placed_pads[ref]:
            if BARRIER_Y_LO <= p["y"] <= BARRIER_Y_HI:
                barrier_pad_violations.append((ref, p["num"], p["net"], p["y"]))
            net = p["net"]
            if net in net_dom:
                if net_dom[net] == "HOST_OTG" and p["y"] >= BARRIER_Y_LO:
                    domain_side_violations.append((ref, p["num"], net, p["y"]))
                elif net_dom[net] == "ISO_MEAS" and p["y"] <= BARRIER_Y_HI:
                    domain_side_violations.append((ref, p["num"], net, p["y"]))

    near_audit = []
    for ref in refs_sorted:
        if not (ref.startswith("N_") or ref.startswith("K_")):
            continue
        if ref in ("K_NT3301", "K_NT3302"):
            target_ref = "R3301"
        elif ref in ("K_NT3303", "K_NT3304"):
            target_ref = "R3302"
        else:
            target_ref = find_parent_anchor(ref)
        if not target_ref or target_ref not in placed_pads:
            continue
        dmin = 1e9
        for p1 in placed_pads[ref]:
            for p2 in placed_pads[target_ref]:
                if p1["net"] and p1["net"] == p2["net"] and (p1["net"] not in ("GND_ISO", "GND_OTG") or ref == "K_NT3304"):
                    d = math.hypot(p1["x"] - p2["x"], p1["y"] - p2["y"])
                    if d < dmin:
                        dmin = d
        near_audit.append({"ref": ref, "target": target_ref, "pad_dist_mm": round(dmin, 2)})
    near_audit.sort(key=lambda x: -x["pad_dist_mm"])

    net_to_class = {}
    for nc in rules["net_classes"]:
        for nn in nc["nets"]:
            net_to_class[nn] = nc["name"]

    def mst_len(pts):
        n = len(pts)
        if n < 2:
            return 0.0
        vis = [False] * n
        vis[0] = True
        tot = 0.0
        for _ in range(n - 1):
            bd, bj = 1e18, -1
            for i in range(n):
                if not vis[i]: continue
                for j in range(n):
                    if vis[j]: continue
                    d = math.hypot(pts[i][0]-pts[j][0], pts[i][1]-pts[j][1])
                    if d < bd:
                        bd, bj = d, j
            vis[bj] = True
            tot += bd
        return tot

    pads_by_net = defaultdict(list)
    for ref in refs_sorted:
        for p in placed_pads[ref]:
            if p["net"]:
                pads_by_net[p["net"]].append((p["x"], p["y"]))

    mst_by_class = defaultdict(float)
    total_sig_mst = 0.0
    for net, pts in pads_by_net.items():
        if net in ("GND_ISO", "GND_OTG"):
            continue
        ml = mst_len(pts)
        total_sig_mst += ml
        mst_by_class[net_to_class.get(net, "UNKNOWN")] += ml

    def pad_dist(r1, p1_num, r2, p2_num):
        a = next(p for p in placed_pads[r1] if p["num"] == str(p1_num))
        b = next(p for p in placed_pads[r2] if p["num"] == str(p2_num))
        return round(math.hypot(a["x"] - b["x"], a["y"] - b["y"]), 2)

    topo_metrics = {
        "TOPO-01_barrier_pad_violations": len(barrier_pad_violations),
        "TOPO-01_domain_side_violations": len(domain_side_violations),
        "TOPO-05_L1101_to_U1101_P63_mm": pad_dist("L1101", "1", "U1101", "63"),
        "TOPO-05_Y1201_to_U1101_P30_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U1101"] if q["num"]=="30")["x"], p["y"]-next(q for q in placed_pads["U1101"] if q["num"]=="30")["y"]) for p in placed_pads["Y1201"]), 2),
        "TOPO-09_R0302_to_U0301_P5_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U0301"] if q["num"]=="5")["x"], p["y"]-next(q for q in placed_pads["U0301"] if q["num"]=="5")["y"]) for p in placed_pads["R0302"]), 2),
        "TOPO-09_R4402_to_U4401_P5_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U4401"] if q["num"]=="5")["x"], p["y"]-next(q for q in placed_pads["U4401"] if q["num"]=="5")["y"]) for p in placed_pads["R4402"]), 2),
    }

    print(f"[Audit] Min physical 3D body/pad gap: {min_pair_gap:.3f} mm (pair: {min_pair})")
    print(f"[Audit] Barrier pad violations: {len(barrier_pad_violations)} | Domain side violations: {len(domain_side_violations)}")
    print(f"[Audit] TOPO metrics: {json.dumps(topo_metrics)}")
    print(f"[Audit] Top-10 furthest N_/K_ tags: {near_audit[:10]}")
    print(f"[Audit] Total 214 non-GND net MST length: {total_sig_mst:.1f} mm")
    for cls in sorted(mst_by_class):
        print(f"        {cls:<18}: {mst_by_class[cls]:7.1f} mm")

    assert min_pair_gap >= 0.64, f"Collision detected: {min_pair_gap} {min_pair}"
    assert len(barrier_pad_violations) == 0
    assert len(domain_side_violations) == 0

    plan_obj = {
        "schema_version": "2.0",
        "project": proj_ref["projectName"],
        "source_sheets_sha256": proj_ref["source_sheets_sha256"],
        "mechanical": {
            "width_mm": BOARD_W,
            "height_mm": BOARD_H,
            "copper_layers": 4,
            "stackup": "JLCPCB JLC04161H-7628 1.6mm FR4-TG155 1oz",
            "m25_mounting_holes": MOUNTING_HOLES,
            "isolation_barrier": {
                "name": "VERSO4_ISO_BARRIER_5MM",
                "x1_mm": 0.0,
                "x2_mm": BOARD_W,
                "y1_mm": BARRIER_Y_LO,
                "y2_mm": BARRIER_Y_HI,
                "width_mm": BARRIER_Y_HI - BARRIER_Y_LO,
                "allowed_crossing_refs": ["PS0501", "U0401"],
            },
        },
        "audit_summary": {
            "total_components": len(placed),
            "min_body_pad_gap_mm": round(min_pair_gap, 3),
            "min_gap_pair": list(min_pair),
            "total_non_gnd_mst_mm": round(total_sig_mst, 1),
            "mst_by_netclass_mm": {k: round(v, 1) for k, v in sorted(mst_by_class.items())},
            "topo_metrics": topo_metrics,
            "max_near_tag_dist_mm": near_audit[0]["pad_dist_mm"] if near_audit else 0.0,
            "near_tag_audit_top15": near_audit[:15],
        },
        "placements": [
            {
                "ref": r,
                "x": round(placed[r][0], 3),
                "y": round(placed[r][1], 3),
                "rot": placed[r][2],
                "lock": placed[r][3],
                "zone": placed[r][4],
                "domain": get_comp_domain(r),
            }
            for r in refs_sorted
        ],
    }

    OUT_PLAN.write_text(json.dumps(plan_obj, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PLAN} ({len(placed)} footprints, 92.0 x 100.0 mm).")

if __name__ == "__main__":
    main()
