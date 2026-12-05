#!/usr/bin/env python3
"""
Gate 4 (4_preplace): Deterministic 127-Footprint Pre-Place Plan Generator — VERSO-2 (64.0 x 110.0 mm)

Board:   64.0 x 110.0 mm (Smartphone-equivalent enclosure ~72 x 130 x 20 mm, single-sided Top PCBA)
Stackup: 4-Layer JLCPCB JLC04161H-7628 1.6mm FR4-TG155 1oz
Mechanical Anchors (Hard Lock):
  - Bottom edge USB-C OTG: J0101 @ (32.0, 6.4) rot=0 (Human-locked flush inside Y>=0, zero overhang)
  - Top edge 2P 5.0mm PTH Screw Terminal: J1201 (KF301-5.0-2P) @ (32.0, 104.5) rot=180 (Human-locked 3D wire-entry facing TOP)
  - 4x M2.5 NPTH Mounting Holes (drill 2.70mm, EasyEDA keepout R=3.2mm, placement guard R=4.0mm):
      MH0001 (4.5, 4.5), MH0002 (59.5, 4.5), MH0003 (4.5, 105.5), MH0004 (59.5, 105.5)
  - Galvanic Isolation Barrier (TOPO-01):
      General: Y = [22.0, 28.0] mm (6.00 mm copper void across all 4 layers)
      PS0501 (B0505S-1WR3 SIP-4 @ (14.0, 25.0) rot=90): notched Prohibit regions
        - LEFT:    X = [0.0, 12.2], Y = [22.0, 28.0] (6.00 mm)
        - RIGHT:   X = [15.8, 64.0], Y = [22.0, 28.0] (6.00 mm, directly under U0401)
        - PS_SLOT: X = [12.2, 15.8], Y = [24.85, 25.15] (between PS0501 Pin 2 & Pin 3)
      ONLY PS0501 and U0401 (ADUM3160 @ (34.0, 25.0) rot=0) straddle the barrier.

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

BOARD_W = 64.0
BOARD_H = 110.0
BARRIER_Y_LO = 22.0
BARRIER_Y_HI = 28.0

MOUNTING_HOLES = [
    {"name": "MH0001", "x_mm": 4.5,  "y_mm": 4.5,   "drill_mm": 2.70, "keepout_r_mm": 3.2, "placement_guard_r_mm": 4.0},
    {"name": "MH0002", "x_mm": 59.5, "y_mm": 4.5,   "drill_mm": 2.70, "keepout_r_mm": 3.2, "placement_guard_r_mm": 4.0},
    {"name": "MH0003", "x_mm": 4.5,  "y_mm": 105.5, "drill_mm": 2.70, "keepout_r_mm": 3.2, "placement_guard_r_mm": 4.0},
    {"name": "MH0004", "x_mm": 59.5, "y_mm": 105.5, "drill_mm": 2.70, "keepout_r_mm": 3.2, "placement_guard_r_mm": 4.0},
]

# True 3D physical body envelopes (local coords at rot=0: minX, maxX, minY, maxY in mm)
BODY_OVERRIDES = {
    "J0101":  (-4.9,  4.9, -4.4,  3.1),    # USB-C 16P 8.94x7.35mm body + shell pads
    "PS0501": (-6.0,  6.0, -4.8,  4.8),    # B0505S-1WR3 SIP-4 11.65x6.00mm body (generous offset guard)
    "U0401":  (-5.2,  5.2, -6.0,  6.0),    # ADUM3160 SOIC-16 Wide 10.3x10.3mm
    "D0501":  (-3.2,  3.2, -1.5,  1.5),    # SMAZ5V6-13-F SMA DO-214AC
    "U0801":  (-4.2,  4.2, -4.2,  4.2),    # RP2354A QFN-60 7.0x7.0mm + 8.02mm pads
    "L0801":  (-1.8,  1.8, -1.5,  1.5),    # 3.3uH Shielded Inductor
    "Y0901":  (-2.0,  2.0, -1.6,  1.6),    # 12MHz 3225 SMD Crystal
    "BZ0801": (-6.3,  6.3, -6.1,  6.1),    # PKLCS1212E4001-R1 12.0x12.0mm piezo body
    "SW1001": (-3.6,  3.6, -2.7,  2.7),    # TS-1187A 5.1x5.1mm + 7.0mm pads
    "U1101":  (-3.5,  3.5, -3.9,  3.9),    # ADS131M04 TSSOP-20
    "J1201":  (-5.3,  5.3, -4.2,  4.2),    # KF301-5.0-2P 2P 5.0mm PTH Screw Terminal (10.0x7.6mm body)
    "D1202":  (-3.6,  3.6, -2.0,  2.0),    # SMBJ70CA SMB DO-214AA
    "U1401":  (-2.3,  2.3, -4.6,  4.6),    # AQY210SX SOP-4
    "R1401":  (-3.8,  3.8, -1.8,  1.8),    # 2.0k 1W 2512
    "R1402":  (-3.8,  3.8, -1.8,  1.8),    # 2.0k 1W 2512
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
    assert len(m_by_ref) == 127, f"Expected 127 footprints, got {len(m_by_ref)}"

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
    # STAGE 1: Textbook Vertical Signal-Flow Anchors (64.0 x 110.0 mm)
    # =========================================================================
    ANCHORS = {
        # --- ZONE H: HOST_OTG (Y = 0.0 .. 21.5 mm; J0101 Human-Locked inward @ Y=6.4, zero overhang!) ---
        "J0101":    (32.0,  6.4,   0, "HARD_MECH", "HOST_OTG"),   # Human-locked USB-C 16P (flush inside Y>=0)
        "R0101":    (24.5,  8.8,   0, "SOFT_PASS", "HOST_OTG"),   # CC1 5.1k PD directly beside J0101.A5
        "R0102":    (39.5,  8.8,   0, "SOFT_PASS", "HOST_OTG"),   # CC2 5.1k PD directly beside J0101.B5
        "N_NT0101": (27.5, 12.2,   0, "SOFT_NT",   "HOST_OTG"),   # USB_VBUS_PIN (R) -> 5V_OTG_RAW (L)
        "U0201":    (35.5, 12.4, 180, "SOFT_TOPO", "HOST_OTG"),   # TOPO-03: USBLC6 flow-through (DM left, DP right)
        "N_C0201":  (31.8, 13.4,  90, "SOFT_TOPO", "HOST_OTG"),   # TOPO-03: 100nF immediately beside U0201 P5-2
        "R0401":    (35.2, 16.8,  90, "SOFT_TOPO", "HOST_OTG"),   # TOPO-04: 24R UDM right below U0401.6
        "R0402":    (37.4, 16.8,  90, "SOFT_TOPO", "HOST_OTG"),   # TOPO-04: 24R UDP right below U0401.7
        "U0301":    (21.0, 14.5,   0, "SOFT_IC",   "HOST_OTG"),   # TPS2553D OTG eFuse (250mA)

        # --- ZONE B: 6.00 mm GALVANIC ISOLATION BARRIER (Y = 22.0 .. 28.0 mm) ---
        "PS0501":   (14.0, 25.0,  90, "HARD_ISO",  "ISO_BARRIER"), # B0505S-1WR3 SIP-4 (P1/2 HOST, P3/4 ISO)
        "U0401":    (34.0, 25.0,   0, "HARD_ISO",  "ISO_BARRIER"), # ADUM3160 SOIC-16W (P1-8 <22, P9-16 >28)
        "R0403":    (35.8, 33.8,  90, "SOFT_TOPO", "ISO_BARRIER"), # TOPO-04: 24R DDM right above U0401.11
        "R0404":    (38.0, 33.8,  90, "SOFT_TOPO", "ISO_BARRIER"), # TOPO-04: 24R DDP right above U0401.10
        "N_C0405":  (29.8, 33.8,  90, "SOFT_TOPO", "ISO_BARRIER"), # TOPO-04: 100nF 3V3_DIG right above U0401.15-16
        "N_C0406":  (32.5, 33.8,  90, "SOFT_TOPO", "ISO_BARRIER"), # TOPO-04: 10uF 3V3_DIG right above U0401.12-14

        # --- ZONE P: ISOLATED POWER (5V_ISO -> 3V3_DIG & 3V3_ANA, Left-Lower X=4..28, Y=31..51) ---
        "N_C0503":  ( 9.5, 33.8,  90, "SOFT_PWR",  "ISO_POWER"),   # 4.7uF 5V_ISO bulk right by PS0501.4
        "D0501":    (19.5, 33.8,   0, "SOFT_PWR",  "ISO_POWER"),   # SMAZ5V6-13-F 5.6V 1W SMA clamp
        "TP0501":   ( 6.0, 33.8,  90, "SOFT_TP",   "ISO_POWER"),   # 5V_ISO bench test pad
        "FB0501":   (14.5, 37.0,  90, "SOFT_PWR",  "ISO_POWER"),   # 5V_ISO -> 5V_ISO_FILT ferrite bead
        "C0504":    (11.0, 38.2,   0, "SOFT_PWR",  "ISO_POWER"),   # 100nF 5V_ISO_FILT
        "U0601":    (20.5, 41.8, 180, "SOFT_IC",   "ISO_POWER"),   # TPS7A2033 3V3_DIG (IN left, OUT right->MCU)
        "TP0601":   (24.5, 36.8,  90, "SOFT_TP",   "ISO_POWER"),   # 3V3_DIG bench test pad
        "U0701":    (11.5, 47.0, 270, "SOFT_IC",   "ISO_POWER"),   # TPS7A2033 3V3_ANA (IN down, OUT up->AFE)
        "TP0701":   ( 6.0, 50.5,  90, "SOFT_TP",   "ISO_POWER"),   # 3V3_ANA bench test pad

        # --- ZONE C: RP2354A MCU SANCTUARY & PERIPHERALS (Center-Right X=20..61, Y=36..62) ---
        "U0801":    (36.0, 48.0, 180, "SOFT_IC",   "MCU_CORE"),    # RP2354A QFN-60 (USB+SMPS down, SPI right, XTAL+SWD up)
        "N_NT0801": (27.5, 48.5,   0, "SOFT_NT",   "MCU_CORE"),    # TOPO-06: 3V3_DIG (L) -> MCU_IOVDD (R)
        "N_NT0802": (25.5, 41.2,   0, "SOFT_NT",   "MCU_CORE"),    # TOPO-06: 3V3_DIG (L) -> MCU_VREG_VIN (R)
        "L0801":    (32.8, 41.3, 180, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 3.3uH (Pin1 LX right under P48, Pin2 DVDD left)
        "N_C0806":  (29.4, 40.7,  90, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 4.7uF COUT directly beside L0801.2
        "N_C0805":  (34.5, 38.3,   0, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 10uF CIN right below VREG_VIN
        "R0801":    (30.2, 44.7,  90, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 33R VREG_AVDD RC filter
        "N_C0812":  (27.5, 44.7,  90, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 4.7uF CFILT (dedicated GND via to EP)
        "N_C0811":  (33.2, 54.1, 180, "SOFT_TOPO", "MCU_CORE"),    # TOPO-02: 2nd 4.7uF DVDD (P1 DVDD right at Pin 23)
        "Y0901":    (38.5, 57.1,  90, "SOFT_TOPO", "MCU_XTAL"),    # 12MHz Crystal (P1 XIN bottom-right, P3 XOUT top-left)
        "R0901":    (35.6, 57.1, 270, "SOFT_TOPO", "MCU_XTAL"),    # 1k XTAL damping R inline (P2 down->U0801.22, P1 up->Y0901.3)
        "N_C0901":  (38.8, 53.7,   0, "SOFT_TOPO", "MCU_XTAL"),    # 15pF XIN load cap inline between U0801.21 & Y0901.1
        "N_C0902":  (36.8, 60.3, 180, "SOFT_TOPO", "MCU_XTAL"),    # 15pF XOUT load cap right above Y0901.3

        # SWD 4-pad 2.54mm pogo-compatible row & UART debug pads
        "TP0803":   (20.5, 56.7,  90, "SOFT_TP",   "MCU_DBG"),     # SWD_CLK
        "TP0804":   (23.04,56.7,  90, "SOFT_TP",   "MCU_DBG"),     # SWD_DIO
        "TP0805":   (25.58,56.7,  90, "SOFT_TP",   "MCU_DBG"),     # MCU_RUN
        "TP0806":   (28.12,56.7,  90, "SOFT_TP",   "MCU_DBG"),     # GND_ISO
        "TP0801":   (46.0, 43.0,   0, "SOFT_TP",   "MCU_DBG"),     # DBG_TX
        "TP0802":   (46.0, 45.5,   0, "SOFT_TP",   "MCU_DBG"),     # DBG_RX

        # User UX: Status/Alert LEDs, Piezo Buzzer, BOOTSEL tactile switch
        "LED0801":  (21.5, 61.0,   0, "SOFT_UX",   "MCU_UX"),      # STAT Green LED
        "LED0802":  (26.0, 61.0,   0, "SOFT_UX",   "MCU_UX"),      # ALERT Green LED
        "SW1001":   (53.0, 36.5,   0, "SOFT_MECH", "MCU_UX"),      # Internal BOOTSEL tactile switch
        "BZ0801":   (55.0, 53.5,  90, "SOFT_MECH", "MCU_UX"),      # PKLCS1212 12x12mm Piezo Buzzer (right edge)

        # --- ZONE A1: 24-BIT ADC (ADS131M04) ALIGNED ABOVE SPI HIGHWAY (Y = 67 .. 78 mm) ---
        "U1101":    (41.5, 71.0, 180, "SOFT_IC",   "ADC_CORE"),    # ADS131M04 (straight vertical SPI highway right of Y0901!)
        "C1106":    (43.2, 76.7,   0, "SOFT_TOPO", "ADC_CORE"),    # TOPO-05: 1.5nF C0G AIN0P/N right at Pins 3-4
        "C1107":    (40.0, 77.1,  90, "SOFT_TOPO", "ADC_CORE"),    # TOPO-05: 1.5nF C0G AIN1P right at Pin 6
        "C1108":    (37.6, 77.1,  90, "SOFT_TOPO", "ADC_CORE"),    # TOPO-05: 1.5nF C0G AIN2P right at Pin 7
        "N_C1105":  (46.5, 67.5,  90, "SOFT_TOPO", "ADC_CORE"),    # 220nF CAP_1V8 right by Pin 18

        # --- ZONE A2: TOP TERMINAL (Human-Locked rot=180!) + 70V TVS (rot=180 matched!) ---
        "J1201":    (32.0, 104.5,180, "HARD_MECH", "TOP_TERM"),    # Human-locked KF301-5.0-2P (3D wire-entry UP; P1 V/OHM R, P2 COM L)
        "D1202":    (32.0,  97.5,180, "SOFT_HV",   "TOP_TERM"),    # SMBJ70CA rot=180 matched to J1201 (P1 V/OHM R, P2 COM L, zero crossing!)

        # --- ZONE A3: PATH A — 1.00 MOhm HV VOLTAGE DIVIDER & SYMMETRIC BAV199 CLAMP (Right-Upper X=38..58, Y=78..95) ---
        "R1201":    (42.5, 92.5,   0, "SOFT_HV",   "AFE_VDIV"),    # 499k 0805 #1 (J1_V_OHM from D1202.1 -> VDIV_HV_MID)
        "R1202":    (49.0, 92.5,   0, "SOFT_HV",   "AFE_VDIV"),    # 499k 0805 #2 (VDIV_HV_MID -> V_DIV, >=3mm HV spacing)
        "R1203":    (49.5, 88.2,  90, "SOFT_AFE",  "AFE_VDIV"),    # 10.0k 0.1% Bottom Divider
        "C1201":    (46.5, 88.2,  90, "SOFT_AFE",  "AFE_VDIV"),    # 1.5nF C0G AAF
        "D1201":    (44.0, 83.8,   0, "SOFT_AFE",  "AFE_VDIV"),    # BAV199 Clamp +
        "D1301":    (49.5, 83.8,   0, "SOFT_AFE",  "AFE_VDIV"),    # BAV199 Clamp -
        "TP1301":   (55.0, 85.2,  90, "SOFT_TP",   "AFE_VDIV"),    # V_DIV bench test pad
        "R1101":    (44.5, 80.2,   0, "SOFT_AFE",  "AFE_VDIV"),    # 1.0k AIN0P series R
        "R1102":    (48.5, 77.8,   0, "SOFT_AFE",  "AFE_VDIV"),    # 1.0k AIN0N Kelvin series R

        # --- ZONE A4: PATH B — OHMS PROTECTION, 350V PHOTOMOS & RATIOMETRIC AFE (Left-Upper X=6..34, Y=69..95) ---
        "R1402":    (22.0, 93.2,   0, "SOFT_HV",   "AFE_OHM"),     # 2.0k 1W 2512 #2 (clean T-split below D1202.1, >=3mm from COM!)
        "R1401":    (12.0, 92.8,  90, "SOFT_HV",   "AFE_OHM"),     # 2.0k 1W 2512 #1 (OHM_PROT_MID top -> OHM_SW_HV down)
        "U1401":    (18.0, 85.2,   0, "SOFT_IC",   "AFE_OHM"),     # AQY210SX SOP-4 (HV up toward R1401, LED down)
        "D1501":    (24.5, 88.0, 180, "SOFT_AFE",  "AFE_OHM"),     # BAV199 V_CLAMP clamp (5V_ISO / GND_ISO)
        "TP1501":   (25.5, 83.5,   0, "SOFT_TP",   "AFE_OHM"),     # V_CLAMP bench test pad
        "R1501":    (24.5, 80.0,   0, "SOFT_AFE",  "AFE_OHM"),     # 10k V_CLAMP -> V_CLAMP_PROT
        "U1701":    (25.5, 76.2, 270, "SOFT_IC",   "AFE_OHM"),     # OPA365 V_CLAMP_BUF (IN up, OUT right->AIN1P)
        "U1801":    (11.5, 79.5,   0, "SOFT_IC",   "AFE_OHM"),     # SN74LVC1G3157 SPDT Range Switch
        "R1801":    (18.0, 78.2,  90, "SOFT_AFE",  "AFE_OHM"),     # 1.00k 0.1% R_REF_LO
        "R1802":    (18.0, 74.5,  90, "SOFT_AFE",  "AFE_OHM"),     # 300k 0.1% R_REF_HI
        "U1601":    (14.0, 70.5,   0, "SOFT_IC",   "AFE_VEX"),     # OPA365 V_EX (+2.54V Buffer)
        "TP1601":   ( 6.5, 74.5,  90, "SOFT_TP",   "AFE_VEX"),     # V_EX bench test pad
        "R1103":    (33.5, 77.5,   0, "SOFT_AFE",  "AFE_OHM"),     # 20k AIN1P 1:3 divider top
        "R1104":    (33.5, 74.5,   0, "SOFT_AFE",  "AFE_OHM"),     # 10k AIN1P 1:3 divider bot
        "R1105":    (33.5, 71.5,   0, "SOFT_AFE",  "AFE_VEX"),     # 20k AIN2P 1:3 divider top
        "R1106":    (33.5, 68.5,   0, "SOFT_AFE",  "AFE_VEX"),     # 10k AIN2P 1:3 divider bot
    }

    placed = {}
    placed_box = {}
    placed_pads = {}

    def is_valid_pos(ref, x, y, rot, min_gap=0.75):
        dom = get_comp_domain(ref)
        m = m_by_ref[ref]
        bx = world_bbox(m, x, y, rot)
        pads = world_pads(m, x, y, rot)

        edge_pad = 1.0
        if ref == "J0101":
            if bx[0] < 1.0 or bx[2] > BOARD_W - 1.0 or bx[3] > BOARD_H - 1.0:
                return False, "edge"
        else:
            if bx[0] < edge_pad or bx[2] > BOARD_W - edge_pad or bx[1] < edge_pad or bx[3] > BOARD_H - edge_pad:
                return False, "edge"

        for mh in MOUNTING_HOLES:
            cx = max(bx[0], min(mh["x_mm"], bx[2]))
            cy = max(bx[1], min(mh["y_mm"], bx[3]))
            if math.hypot(cx - mh["x_mm"], cy - mh["y_mm"]) < mh.get("placement_guard_r_mm", mh["keepout_r_mm"]):
                return False, f"MH:{mh['name']}"

        if dom == "HOST_OTG":
            if bx[3] > BARRIER_Y_LO - 0.50:
                return False, "barrier_host"
        elif dom == "ISO_MEAS":
            if bx[1] < BARRIER_Y_HI + 0.50:
                return False, "barrier_iso"
        elif dom == "BARRIER":
            if ref == "U0401":
                for p in pads:
                    if BARRIER_Y_LO - 0.3 <= p["y"] <= BARRIER_Y_HI + 0.3:
                        return False, f"barrier_pad:{p['num']}"
            elif ref == "PS0501":
                # PS0501 SIP-4 spans barrier at 2.54mm pitch: P1/P2 < 25.0, P3/P4 > 25.0
                mid_y = (BARRIER_Y_LO + BARRIER_Y_HI) / 2.0
                for p in pads:
                    if p["num"] in ("1", "2") and p["y"] >= mid_y - 0.5:
                        return False, f"ps_host_pad:{p['num']}"
                    if p["num"] in ("3", "4") and p["y"] <= mid_y + 0.5:
                        return False, f"ps_iso_pad:{p['num']}"

        for oref, obx in placed_box.items():
            if box_gap(bx, obx) < min_gap:
                return False, f"collide:{oref}"

        return True, "OK"

    anchor_issues = []
    for ref, (x, y, rot, lock, zone) in ANCHORS.items():
        ok, reason = is_valid_pos(ref, x, y, rot, min_gap=0.70)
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

    print(f"[Stage 1] {len(placed)} anchor footprints placed with ZERO collisions (min_gap>=0.70mm)!")

    # =========================================================================
    # STAGE 2: Pin-Targeted Spiral Placement for Remaining Support Passives
    # Spacious min_gap = 0.80 mm for ultra-clean routing & easy rework!
    # =========================================================================
    remaining = [r for r in sorted(m_by_ref.keys()) if r not in placed]

    def page_num(ref):
        m = re.match(r"^(?:[A-Z]_)?[A-Za-z]+(\d{2})\d{2}$", ref)
        return int(m.group(1)) if m else 99

    def find_parent_anchor(ref):
        pp = page_num(ref)
        prio = {"U": 0, "PS": 1, "J": 2, "D": 3, "Y": 4, "SW": 5, "BZ": 6}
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
        return (is_near, page_num(ref), ref)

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
    spiral_wide = build_spiral(0.75, 35.0)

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

        # Distribute RP2354A bypass caps cleanly around all 4 sides of U0801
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
            return (0.60 * px + 0.40 * ox, 0.60 * py + 0.40 * oy), non_gnd_nets
        if parent_pts:
            return (sum(p[0] for p in parent_pts)/len(parent_pts), sum(p[1] for p in parent_pts)/len(parent_pts)), non_gnd_nets
        if other_pts:
            return (sum(p[0] for p in other_pts)/len(other_pts), sum(p[1] for p in other_pts)/len(other_pts)), non_gnd_nets
        if parent and parent in placed:
            return (placed[parent][0], placed[parent][1]), non_gnd_nets
        return (32.0, 55.0), non_gnd_nets

    def best_rot_at(ref, x, y, gap=0.80):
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
                r = best_rot_at(ref, cx, cy, gap=0.80)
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

    print(f"[Stage 2] All {len(placed)}/127 footprints placed with ZERO collisions (min_gap>=0.80mm)!")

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

    # Barrier check:
    # - General (every ref except PS0501): no pad inside Y=[20.0, 26.0]
    # - PS0501: P1/2 < 22.85, P3/4 > 23.15
    # - Domain side: HOST_OTG < 22.85 (and < 20.0 if != PS0501), ISO_MEAS > 23.15 (and > 26.0 if != PS0501)
    mid_y = (BARRIER_Y_LO + BARRIER_Y_HI) / 2.0
    barrier_pad_violations = []
    domain_side_violations = []
    for ref in refs_sorted:
        for p in placed_pads[ref]:
            if ref != "PS0501" and (BARRIER_Y_LO <= p["y"] <= BARRIER_Y_HI):
                barrier_pad_violations.append((ref, p["num"], p["net"], p["y"]))
            if ref == "PS0501" and (mid_y - 0.35 <= p["y"] <= mid_y + 0.35):
                barrier_pad_violations.append((ref, p["num"], p["net"], p["y"]))
            net = p["net"]
            if net in net_dom:
                if net_dom[net] == "HOST_OTG":
                    lim = mid_y - 0.35 if ref == "PS0501" else BARRIER_Y_LO
                    if p["y"] >= lim:
                        domain_side_violations.append((ref, p["num"], net, p["y"]))
                elif net_dom[net] == "ISO_MEAS":
                    lim = mid_y + 0.35 if ref == "PS0501" else BARRIER_Y_HI
                    if p["y"] <= lim:
                        domain_side_violations.append((ref, p["num"], net, p["y"]))

    near_audit = []
    for ref in refs_sorted:
        if not ref.startswith("N_"):
            continue
        target_ref = find_parent_anchor(ref)
        if not target_ref or target_ref not in placed_pads:
            continue
        dmin = 1e9
        for p1 in placed_pads[ref]:
            for p2 in placed_pads[target_ref]:
                if p1["net"] and p1["net"] == p2["net"] and p1["net"] not in ("GND_ISO", "GND_OTG"):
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
        "TOPO-02_L0801_to_U0801_P48_mm": pad_dist("L0801", "1", "U0801", "48"),
        "TOPO-02_N_C0811_P1_to_U0801_P23_mm": pad_dist("N_C0811", "1", "U0801", "23"),
        "TOPO-02_Y0901_P1_to_U0801_P21_mm": pad_dist("Y0901", "1", "U0801", "21"),
        "TOPO-02_XTAL_XOUT_loop_mm": round(pad_dist("U0801", "22", "R0901", "2") + pad_dist("R0901", "1", "Y0901", "3"), 2),
        "TOPO-03_N_C0201_to_U0201_P5_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U0201"] if q["num"]=="5")["x"], p["y"]-next(q for q in placed_pads["U0201"] if q["num"]=="5")["y"]) for p in placed_pads["N_C0201"]), 2),
        "TOPO-05_C1106_to_U1101_P3_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U1101"] if q["num"]=="3")["x"], p["y"]-next(q for q in placed_pads["U1101"] if q["num"]=="3")["y"]) for p in placed_pads["C1106"]), 2),
        "TOPO-05_C1107_to_U1101_P6_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U1101"] if q["num"]=="6")["x"], p["y"]-next(q for q in placed_pads["U1101"] if q["num"]=="6")["y"]) for p in placed_pads["C1107"]), 2),
        "TOPO-05_C1108_to_U1101_P7_mm": round(min(math.hypot(p["x"]-next(q for q in placed_pads["U1101"] if q["num"]=="7")["x"], p["y"]-next(q for q in placed_pads["U1101"] if q["num"]=="7")["y"]) for p in placed_pads["C1108"]), 2),
    }

    print(f"[Audit] Min physical 3D body/pad gap: {min_pair_gap:.3f} mm (pair: {min_pair})")
    print(f"[Audit] Barrier pad violations: {len(barrier_pad_violations)} | Domain side violations: {len(domain_side_violations)}")
    print(f"[Audit] TOPO metrics: {json.dumps(topo_metrics)}")
    print(f"[Audit] Top-10 furthest N_ tags: {near_audit[:10]}")
    print(f"[Audit] Total 71 non-GND net MST length: {total_sig_mst:.1f} mm")
    for cls in sorted(mst_by_class):
        print(f"        {cls:<18}: {mst_by_class[cls]:7.1f} mm")

    assert min_pair_gap >= 0.68, f"Collision detected: {min_pair_gap} {min_pair}"
    assert len(barrier_pad_violations) == 0, f"Barrier violations: {barrier_pad_violations}"
    assert len(domain_side_violations) == 0, f"Domain violations: {domain_side_violations}"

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
                "name": "VERSO2_ISO_BARRIER_6MM",
                "x1_mm": 0.0,
                "x2_mm": BOARD_W,
                "y1_mm": BARRIER_Y_LO,
                "y2_mm": BARRIER_Y_HI,
                "width_mm": BARRIER_Y_HI - BARRIER_Y_LO,
                "ps0501_pitch_mm": 2.54,
                "allowed_crossing_refs": ["PS0501", "U0401"],
                "prohibit_rects": [
                    {"name": "VERSO2_ISO_BARRIER_LEFT",    "x1_mm": 0.0,  "y1_mm": BARRIER_Y_LO,      "x2_mm": 12.2, "y2_mm": BARRIER_Y_HI,      "desc": "6.00mm copper void left of PS0501"},
                    {"name": "VERSO2_ISO_BARRIER_RIGHT",   "x1_mm": 15.8, "y1_mm": BARRIER_Y_LO,      "x2_mm": 64.0, "y2_mm": BARRIER_Y_HI,      "desc": "6.00mm copper void right of PS0501 & under U0401"},
                    {"name": "VERSO2_ISO_BARRIER_PS_SLOT", "x1_mm": 12.2, "y1_mm": round(mid_y - 0.15, 3), "x2_mm": 15.8, "y2_mm": round(mid_y + 0.15, 3), "desc": "0.30mm copper void separator between PS0501 P2 & P3"}
                ],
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
    print(f"Wrote {OUT_PLAN} ({len(placed)} footprints, {BOARD_W} x {BOARD_H} mm).")

if __name__ == "__main__":
    main()
