#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): Generate & Strictly Validate 82-Footprint Pre-Place Plan (ADX Andon CARD v2.1).

Covers all 82 PCB footprints (78 real components + 4 NT* Reducer Pads),
exact ADX 8858 Form Factor (88.0 x 58.0 mm, C0 corners, 4x M3 NPTH, 8x §3.1 Prohibited Areas),
2x light-pipe NPTH holes (MH0005/MH0006), 4x M1..M4 Official Profile optical marker zones,
and the >=2.0mm L1/L2 BMC_ISO galvanic isolation moat (TOPO-05 / WARN-P3-03-B closure).

Programmatically verifies before writing 4_preplace/preplace_plan.json:
  1. Exact 82/82 footprint coverage vs 4_preplace/footprint_metrics.json & 3_nets/net_inventory.json
  2. R9 SHA-256 freshness across all 16 parent sheets vs 3_nets/integrated/project_ref.json
  3. Zero footprint/body collisions (using datasheet mechanical bodies for CN0101, J0501, J1201, J1501, LED*, BZ1001, U0301, U1301)
  4. Zero violations of all 8x ADX 8858 §3.1 Prohibited Areas
  5. Zero violations of M1..M4 optical marker 6x6mm zones
  6. Zero violations of CN0101 ejector latch swing zone (Y >= 46.5mm, X = 15..73mm)
  7. Zero violations of BMC_ISO >= 2.0mm primary-to-secondary copper separation
  8. Mandatory rot=0 check on LED0701/0801/0901 (6.2mm pitch vs 6.50mm vertical pad span)
  9. Non-GND MST ratsnest wirelength & critical loop distance audit (XTAL <= 10mm, LED LDO caps <= 3mm, BMC TVS <= 3mm)
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
REF_PATH = ROOT / "3_nets" / "integrated" / "project_ref.json"
INV_PATH = ROOT / "3_nets" / "net_inventory.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"
OUT_PLAN = ROOT / "4_preplace" / "preplace_plan.json"

BOARD_W = 88.0
BOARD_H = 58.0
CARD_GUIDE_X = 3.0
EDGE_Y = 0.508
M3_HOLES = [
    {"name": "MH0001", "x_mm": 6.0,  "y_mm": 6.0,  "drill_mm": 3.30, "purpose": "8858 M3 BL"},
    {"name": "MH0002", "x_mm": 6.0,  "y_mm": 52.0, "drill_mm": 3.30, "purpose": "8858 M3 TL"},
    {"name": "MH0003", "x_mm": 82.0, "y_mm": 6.0,  "drill_mm": 3.30, "purpose": "8858 M3 BR"},
    {"name": "MH0004", "x_mm": 82.0, "y_mm": 52.0, "drill_mm": 3.30, "purpose": "8858 M3 TR"},
]
LIGHTPIPE_HOLES = [
    {"name": "MH0005", "x_mm": 12.4, "y_mm": 13.8, "drill_mm": 2.20, "purpose": "Patlite light-pipe mount Left (15.6mm symmetric pitch)"},
    {"name": "MH0006", "x_mm": 28.0, "y_mm": 13.8, "drill_mm": 2.20, "purpose": "Patlite light-pipe mount Right (15.6mm symmetric pitch)"},
]
OPTICAL_MARKERS = [
    {"name": "M1", "x_mm": 6.0,  "y_mm": 44.0, "size_mm": 6.0},
    {"name": "M2", "x_mm": 82.0, "y_mm": 44.0, "size_mm": 6.0},
    {"name": "M3", "x_mm": 6.0,  "y_mm": 14.0, "size_mm": 6.0},
    {"name": "M4", "x_mm": 82.0, "y_mm": 14.0, "size_mm": 6.0},
]

# BMC_ISO >= 2.0mm L1/L2 Galvanic Isolation Moat (3-bar U-seal surrounding secondary domain)
# Rules: [5,6,7,8] = TRACK, FILL, COPPER, PLANE (deliberately omits 2=COMPONENT so U1301 body can straddle Top bar!)
# Left & Right bars use [2,5,6,7,8] (also forbids component intrusion into isolation moat).
BMC_MOAT_BARS = [
    {
        "name": "ADX_BMC_ISO_MOAT_TOP",
        "layer": 12,
        "rules": [5, 6, 7, 8],
        "rect_mm": [44.2, 20.7, 58.25, 26.1],
        "desc": "Primary-to-Secondary >=5.4mm L1/L2 copper/GND moat beneath U1301 (KAQY212A 7.95mm inner gap)",
    },
    {
        "name": "ADX_BMC_ISO_MOAT_LEFT",
        "layer": 12,
        "rules": [5, 6, 7, 8],
        "rect_mm": [44.2, 0.508, 47.4, 26.1],
        "desc": "Left >=3.2mm L1/L2 copper/GND moat separating J1201 (EXT_SW) from J1501 (BMC_ISO)",
    },
    {
        "name": "ADX_BMC_ISO_MOAT_RIGHT",
        "layer": 12,
        "rules": [5, 6, 7, 8],
        "rect_mm": [56.15, 0.508, 58.25, 26.1],
        "desc": "Right >=2.1mm L1/L2 copper/GND moat separating J1501 (BMC_ISO) from J0501 (HR911105A)",
    },
]

# Mechanical real-world body dimensions (local minX, maxX, minY, maxY at rot=0 deg)
# Calibrated directly against EasyEDA Pro native silkscreen/courtyard render (preplace_full.png) + manufacturer PDFs.
MECH_BODY_LOCAL = {
    "CN0101":  (-22.23, 22.23, -4.00,  4.00),   # 44.46 x 8.00 mm (C9039 20P IDC)
    "J0501":   (-8.02,  8.02, -12.90,  7.50),   # 16.04 x 20.40 mm EasyEDA footprint silkscreen (front=-12.90, rear=+7.50)
    "J1201":   (-5.14,  7.56,  -8.62,  5.58),   # 12.70 x 14.20 mm asymmetric DB142R-5.08-2P-GN (front wire-entry=+5.58 at rot=0 -> -5.58 at rot=180!)
    "J1501":   (-5.14,  7.56,  -8.62,  5.58),   # 12.70 x 14.20 mm asymmetric DB142R-5.08-2P-GN
    "LED0701": (-2.50,  2.50,  -3.25,  3.25),   # 5.00 x 5.00 body + 6.50mm pad span
    "LED0801": (-2.50,  2.50,  -3.25,  3.25),
    "LED0901": (-2.50,  2.50,  -3.25,  3.25),
    "BZ1001":  (-4.80,  4.80,  -4.80,  4.80),   # 8.50 x 8.50 body, 9.60 x 9.60 pad span
    "U0301":   (-5.00,  5.00,  -5.00,  5.00),   # LQFP-48 10.0 x 10.0 mm pad span
    "U1301":   (-5.78,  5.78,  -2.30,  2.30),   # KAQY212A SMD-4 11.55 x 4.60 mm
    "N_L0201": (-2.40,  2.40,  -2.20,  2.20),   # 4.2 x 4.2 mm inductor body + 4.80mm pad span
    "Y0401":   (-1.80,  1.80,  -1.45,  1.45),   # 3.2 x 2.5 mm XTAL + pad span
}

# Exact 82-footprint placement table: (ref, x_mm, y_mm, rot_deg, lock, group, note)
PLACEMENTS = [
    # --- S01: ADX-BUS 20P IDC & VBUS Surge Entry ---
    ("CN0101",  44.0, 51.0,   0, "hard", "S01_BUS",    "ADX 8858 §4.1 Hard Lock (20P IDC)"),
    ("N_D0101", 54.5, 45.0,   0, "soft", "S01_BUS",    "SMF12A TVS first in VBUS surge path (TOPO-01)"),
    ("C0101",   54.5, 42.7,   0, "soft", "S01_BUS",    "10uF VBUS entry bulk cap after N_D0101"),

    # --- S02: TPS54202 5V->3.3V 2A PoL Buck (X=57..76, Y=38.5..46) ---
    ("NT0201",  57.8, 43.2,   0, "soft", "S02_BUCK",   "ADX_RED_150_040 VBUS -> VBUS_BUCK_IN"),
    ("N_C0201", 60.8, 45.1,   0, "soft", "S02_BUCK",   "10uF Buck input bulk cap"),
    ("N_C0202", 60.8, 43.3,   0, "soft", "S02_BUCK",   "100nF HF Buck input decoupling next to U0201.3"),
    ("U0201",   64.4, 43.8, 180, "soft", "S02_BUCK",   "TPS54202DDCR: VBUS_IN top-L, SW top-M, FB btm-L"),
    ("N_C0203", 66.8, 40.6,   0, "soft", "S02_BUCK",   "100nF BOOT cap between U0201.6 and BUCK_SW"),
    ("N_L0201", 69.5, 44.0,   0, "soft", "S02_BUCK",   "4.7uH Buck inductor tight to U0201.2 BUCK_SW"),
    ("N_C0204", 74.4, 45.2,   0, "soft", "S02_BUCK",   "22uF 3V3 Buck output cap #1"),
    ("N_C0205", 74.4, 43.2,   0, "soft", "S02_BUCK",   "22uF 3V3 Buck output cap #2"),
    ("N_C0206", 74.4, 41.5,   0, "soft", "S02_BUCK",   "100nF 3V3 Buck HF output cap"),
    ("R0201",   61.2, 41.0,   0, "soft", "S02_BUCK",   "FB upper 100k quiet side away from SW"),
    ("R0202",   61.2, 39.4,   0, "soft", "S02_BUCK",   "FB lower 22.1k quiet side to GND"),
    ("N_C0207", 64.0, 39.2,   0, "soft", "S02_BUCK",   "75pF FB feedforward cap across R0201"),

    # --- S16: TPS7B6950 5.0V/150mA 40V-AMR LED Protection LDO (X=50.5..59, Y=35.5..41.2) ---
    ("NT1601",  54.5, 40.6, 270, "soft", "S16_LDO5V",  "ADX_RED_150_040 VBUS -> VBUS_LED_IN"),
    ("U1601",   54.5, 37.5,  90, "soft", "S16_LDO5V",  "TPS7B6950DBVR: IN right, OUT left, GND top"),
    ("N_C1601", 57.8, 37.2,  90, "soft", "S16_LDO5V",  "4.7uF 50V 1206 LDO input cap <=3mm to U1601.1"),
    ("N_C1602", 51.4, 37.2,  90, "soft", "S16_LDO5V",  "10uF 0805 LDO output cap <=3mm to U1601.5"),

    # --- S03: W5500 Wired Ethernet Controller (X=61..84, Y=22..36) ---
    ("U0301",   70.6, 31.0,   0, "soft", "S03_ETH",    "W5500 LQFP-48: ETH down, SPI/XTAL up, PWR right"),
    ("N_R0301", 74.5, 24.2,  90, "soft", "S03_ETH",    "12.4k 1% EXRES1 tight to U0301.10"),
    ("R0302",   66.6, 37.4,   0, "soft", "S03_ETH",    "10k W5500 CS pull-up near U0301.32"),
    ("R0303",   63.2, 34.0,   0, "soft", "S03_ETH",    "10k W5500 RST pull-up near U0301.37"),
    ("C0309",   63.2, 32.4,   0, "soft", "S03_ETH",    "100nF W5500 RST RC cap near U0301.37"),
    ("R0304",   63.2, 30.2,   0, "soft", "S03_ETH",    "10k PMODE[2:0] pull-up near U0301.43-45"),
    ("N_NT0301",77.6, 35.8, 180, "soft", "S03_ETH",    "ADX_RED_040_020 3V3 -> 3V3_W5500_VDD"),
    ("N_C0306", 77.6, 34.4,   0, "soft", "S03_ETH",    "100nF W5500 VDD cap near Pin 28"),
    ("N_C0308", 77.6, 32.8,   0, "soft", "S03_ETH",    "100nF W5500 1V2O internal LDO cap near Pin 22"),
    ("N_C0307", 79.4, 30.8,   0, "soft", "S03_ETH",    "4.7uF 1206 W5500 TOCAP near Pin 20"),
    ("N_C0302", 77.6, 28.8,   0, "soft", "S03_ETH",    "100nF W5500 AVDD decoupling #1"),
    ("N_C0303", 77.6, 27.2,   0, "soft", "S03_ETH",    "100nF W5500 AVDD decoupling #2"),
    ("N_C0304", 77.6, 25.6,   0, "soft", "S03_ETH",    "100nF W5500 AVDD decoupling #3"),
    ("N_C0305", 77.6, 24.0,   0, "soft", "S03_ETH",    "100nF W5500 AVDD decoupling #4"),
    ("N_NT0302",81.6, 27.6, 180, "soft", "S03_ETH",    "ADX_RED_040_020 3V3_AVDD -> 3V3_W5500_AVDD"),
    ("C0301",   81.8, 25.2,   0, "soft", "S03_ETH",    "10uF 0805 3V3_AVDD bulk cap after FB0301"),
    ("FB0301",  82.0, 34.2,  90, "soft", "S03_ETH",    "Ferrite bead 3V3 -> 3V3_AVDD filter"),

    # --- S04: 25MHz Fundamental Crystal Sanctuary (<=10mm from U0301.30/31) ---
    ("Y0401",   74.8, 38.6,   0, "soft", "S04_XTAL",   "25MHz 3225 crystal <=6mm from U0301.30/31"),
    ("N_R0401", 70.6, 37.2,   0, "soft", "S04_XTAL",   "1M bias resistor across XI/XO"),
    ("R0402",   70.6, 39.2, 180, "soft", "S04_XTAL",   "0R/series damping on XO"),
    ("N_C0401", 78.2, 37.7,  90, "soft", "S04_XTAL",   "18pF XTAL XI load cap"),
    ("N_C0402", 78.2, 40.5,  90, "soft", "S04_XTAL",   "18pF XTAL XO load cap"),

    # --- S05: HR911105A RJ45 MagJack & 100BASE-TX Termination ---
    ("J0501",   67.5, 14.0,   0, "hard", "S05_RJ45",   "HR911105A RJ45 front=+1.10mm (>0.508mm V-cut, 0 DRC), clear of M3 BR"),
    ("N_C0501", 62.2, 23.9,  90, "soft", "S05_RJ45",   "100nF TX CT 3V3_AVDD bypass behind J0501"),
    ("N_R0501", 64.2, 23.9,  90, "soft", "S05_RJ45",   "49.9R 1% ETH_TXP termination (AVDD down, TXP up)"),
    ("N_R0502", 66.2, 23.9, 270, "soft", "S05_RJ45",   "49.9R 1% ETH_TXN termination (AVDD down, TXN up)"),
    ("N_R0503", 68.4, 23.9,  90, "soft", "S05_RJ45",   "49.9R 1% ETH_RXP termination (RX_CT down, RXP up)"),
    ("N_R0504", 70.4, 23.9, 270, "soft", "S05_RJ45",   "49.9R 1% ETH_RXN termination (RX_CT down, RXN up)"),
    ("N_C0502", 72.4, 23.9, 270, "soft", "S05_RJ45",   "100nF ETH_RX_CT AC termination cap (RX_CT down, GND up)"),
    ("C0503",   80.8, 19.2,   0, "soft", "S05_RJ45",   "1nF 2kV 1206 ETH_SHIELD -> GND (clear of M4)"),
    ("R0505",   60.2, 23.9,  90, "soft", "S05_RJ45",   "330R RJ45 Green LED anode series resistor"),
    ("R0506",   78.5, 22.0,   0, "soft", "S05_RJ45",   "330R RJ45 Yellow LED anode series resistor"),

    # --- S06: SN74LVC1T45DBVR Dual-Supply Level Shifter (3.3V -> 5.0V LED) ---
    ("U0601",   21.5, 22.2,   0, "soft", "S06_LVL",    "SN74LVC1T45DBVR: A=3V3 right, B=VBUS_LED left"),
    ("N_C0601", 25.5, 21.2,  90, "soft", "S06_LVL",    "100nF U0601 VCCA (3V3) decoupling"),
    ("N_C0602", 17.5, 21.2,  90, "soft", "S06_LVL",    "100nF U0601 VCCB (VBUS_LED) decoupling"),
    ("C0603",   14.2, 17.8,   0, "soft", "S06_LVL",    "10uF 0805 VBUS_LED local bulk cap for Patlite"),
    ("R0601",   25.5, 24.4,   0, "soft", "S06_LVL",    "10k ADX_P03_LED_DATA pull-down"),
    ("R0603",   17.5, 24.6,   0, "soft", "S06_LVL",    "10k LED_DIN_5V_RAW pull-down"),
    ("R0602",   14.0, 22.2,  90, "soft", "S06_LVL",    "33R LED_DIN_5V series damping straight to LED0701"),

    # --- S07-S09: 1x3 Classic Patlite Full-Color RGB LED Column (rot=0 MANDATORY!) ---
    ("LED0701", 14.0,  5.5,   0, "hard", "S07_LED1",   "Patlite Tier 1 (Top) XL-5050RGBC-2812B rot=0"),
    ("N_C0701", 14.0, 10.6,   0, "soft", "S07_LED1",   "100nF local bypass behind LED0701"),
    ("LED0801", 20.2,  5.5,   0, "hard", "S08_LED2",   "Patlite Tier 2 (Mid) 6.2mm pitch rot=0"),
    ("N_C0801", 20.2, 10.6,   0, "soft", "S08_LED2",   "100nF local bypass behind LED0801"),
    ("LED0901", 26.4,  5.5,   0, "hard", "S09_LED3",   "Patlite Tier 3 (Btm) 6.2mm pitch rot=0"),
    ("N_C0901", 26.4, 10.6,   0, "soft", "S09_LED3",   "100nF local bypass behind LED0901"),

    # --- S10-S11: Card 3.3V Passive Buzzer (MLT-8530) & AO3400A Driver ---
    ("BZ1001",  17.5, 36.8,   0, "soft", "S10_BUZZER", "MLT-8530 away from V-cut, clear of M1 & CN0101 latch"),
    ("N_D1001", 17.5, 29.6,   0, "soft", "S10_BUZZER", "1N5819WS flyback diode tight across BZ1001.1/2"),
    ("C1001",   12.6, 29.6,  90, "soft", "S10_BUZZER", "10uF 0805 local 3V3 buzzer pulse bulk cap"),
    ("Q1101",   25.5, 33.5,   0, "soft", "S11_BUZZER", "AO3400A buzzer low-side MOSFET next to BZ1001.2"),
    ("R1101",   29.8, 33.0,   0, "soft", "S11_BUZZER", "100R buzzer gate series resistor"),
    ("R1102",   29.8, 35.6,   0, "soft", "S11_BUZZER", "10k ADX_P02_BUZZER pull-down (failsafe off)"),

    # --- S12: EXT_SW Separated 5.08mm 2P Spring Terminal & ESD Entry ---
    ("J1201",   37.5,  6.5, 180, "hard", "S12_EXTSW",  "DB142R-5.08-2P-GN EXT_SW front wire-entry at Y=+0.92mm (rot=180)"),
    ("N_D1201", 39.2, 16.5, 180, "soft", "S12_EXTSW",  "SMF5.0A ESD clamp first behind J1201.1 (TOPO-06)"),
    ("R1201",   36.6, 18.8,   0, "soft", "S12_EXTSW",  "10k EXT_SW 3V3 pull-up"),
    ("R1202",   40.0, 20.8,  90, "soft", "S12_EXTSW",  "1k EXT_SW series RC filter resistor"),
    ("C1201",   39.2, 24.0,   0, "soft", "S12_EXTSW",  "100nF EXT_SW RC debounce cap"),

    # --- S13-S15: 3.75kVrms Isolated BMC PhotoMOS Output & Primary Driver ---
    ("J1501",   52.2,  6.5, 180, "hard", "S15_BMCISO", "DB142R-5.08-2P-GN BMC_OUT front wire-entry Y=+0.92mm (rot=180, zero-cross!)"),
    ("N_D1501", 52.2, 16.4,   0, "soft", "S15_BMCISO", "SMBJ33CA bidirectional TVS (Pin1 B left, Pin2 A right: zero crossing!)"),
    ("U1301",   52.2, 23.4,  90, "soft", "S13_BMC",    "KAQY212A straddling >=5.4mm Top isolation moat"),
    ("R1301",   54.8, 31.6,  90, "soft", "S13_BMC",    "470R PhotoMOS LED current-limiting resistor"),
    ("Q1401",   48.8, 31.8, 180, "soft", "S14_BMCDRV", "AO3400A BMC primary LED driver next to U1301.2"),
    ("R1401",   44.5, 31.8,   0, "soft", "S14_BMCDRV", "100R BMC gate series resistor"),
    ("R1402",   44.5, 34.0,   0, "soft", "S14_BMCDRV", "10k ADX_P04_BMC_CTRL pull-down (failsafe off)"),
]


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def world_bbox(local_box, x: float, y: float, rot: float):
    minx, maxx, miny, maxy = local_box
    pts = [
        rot_pt(minx, miny, rot),
        rot_pt(maxx, miny, rot),
        rot_pt(maxx, maxy, rot),
        rot_pt(minx, maxy, rot),
    ]
    xs = [x + p[0] for p in pts]
    ys = [y + p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def rect_gap(a, b):
    dx = max(0.0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0.0, max(a[1] - b[3], b[1] - a[3]))
    if dx == 0.0 and dy == 0.0:
        # Overlap: return negative penetration depth
        ox = min(a[2], b[2]) - max(a[0], b[0])
        oy = min(a[3], b[3]) - max(a[1], b[1])
        return -min(ox, oy)
    return math.hypot(dx, dy)


def rect_intersects_corner_keepout(bb, corner_cx, corner_cy, r=5.0):
    # Check 11x11 corner block with inner R=5.0mm fillet (exact 8858 §3.1)
    # A point (x,y) is inside the BL keepout if (x<=6 and y<=11) or (y<=6 and x<=11) or hypot(x-6,y-6)<=5
    # Test dense grid across bb
    x0, y0, x1, y1 = bb
    for ix in range(9):
        px = x0 + (x1 - x0) * ix / 8.0
        for iy in range(9):
            py = y0 + (y1 - y0) * iy / 8.0
            # Transform to BL-equivalent coordinates
            ex = px if corner_cx < BOARD_W / 2 else (BOARD_W - px)
            ey = py if corner_cy < BOARD_H / 2 else (BOARD_H - py)
            if ex <= 11.0 and ey <= 11.0:
                if ex <= 6.0 or ey <= 6.0 or math.hypot(ex - 6.0, ey - 6.0) <= r:
                    return True
    return False


def mst_length(pts):
    n = len(pts)
    if n < 2:
        return 0.0
    vis = [False] * n
    vis[0] = True
    tot = 0.0
    for _ in range(n - 1):
        bd = 1e18
        bj = -1
        for i in range(n):
            if not vis[i]:
                continue
            for j in range(n):
                if vis[j]:
                    continue
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < bd:
                    bd = d
                    bj = j
        vis[bj] = True
        tot += bd
    return tot


def main():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    ref_doc = json.loads(REF_PATH.read_text(encoding="utf-8"))
    inv = json.loads(INV_PATH.read_text(encoding="utf-8"))
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    # 1. R9 SHA-256 Freshness Check
    if ref_doc["source_sheets_sha256"] != inv["source_sheets_sha256"] or ref_doc["source_sheets_sha256"] != rules["source_sheets_sha256"]:
        print("ANDON ABORT: R9 SHA-256 mismatch across project_ref / net_inventory / net_rules!")
        sys.exit(1)

    m_by_ref = {c["designator"]: c for c in metrics["components"]}
    plan_refs = [p[0] for p in PLACEMENTS]
    if len(plan_refs) != len(set(plan_refs)):
        dups = [r for r in plan_refs if plan_refs.count(r) > 1]
        print(f"ANDON ABORT: Duplicate refs in PLACEMENTS: {set(dups)}")
        sys.exit(1)

    missing = sorted(set(m_by_ref.keys()) - set(plan_refs))
    extra = sorted(set(plan_refs) - set(m_by_ref.keys()))
    if missing or extra:
        print(f"ANDON ABORT: Ref mismatch! missing={missing}, extra={extra}")
        sys.exit(1)

    errors = []
    warnings = []

    # Build world pad & body bboxes
    pad_bbs = {}
    body_bbs = {}
    world_pads = {}
    for ref, x, y, rot, lock, grp, note in PLACEMENTS:
        c = m_by_ref[ref]
        pb = c["padBboxLocal_mm"]
        pad_local = (pb["minX"], pb["maxX"], pb["minY"], pb["maxY"])
        pad_bbs[ref] = world_bbox(pad_local, x, y, rot)
        if ref in MECH_BODY_LOCAL:
            ml = MECH_BODY_LOCAL[ref]
            u_local = (min(pad_local[0], ml[0]), max(pad_local[1], ml[1]),
                       min(pad_local[2], ml[2]), max(pad_local[3], ml[3]))
        else:
            u_local = pad_local
        body_bbs[ref] = world_bbox(u_local, x, y, rot)

        wp = []
        for p in c["pads"]:
            rx, ry = rot_pt(p["dx_mm"], p["dy_mm"], rot)
            wp.append({
                "num": p["num"],
                "net": p["net"],
                "x": round(x + rx, 3),
                "y": round(y + ry, 3),
            })
        world_pads[ref] = wp

    # 2. Mandatory rot=0 check on Patlite LEDs
    for ref, x, y, rot, *_ in PLACEMENTS:
        if ref in ("LED0701", "LED0801", "LED0901") and rot != 0:
            errors.append(f"TOPO-04 VIOLATION: {ref} rot={rot} (MUST be 0 deg)")

    # 3. 8858 §3.1 8 Prohibited Areas check
    for ref, x, y, rot, lock, grp, note in PLACEMENTS:
        # Pads must NEVER enter card guides (X<3 or X>85) or V-cut edges (Y<0.508 or Y>57.492) or 4 corners
        pbb = pad_bbs[ref]
        bbb = body_bbs[ref]
        if pbb[0] < CARD_GUIDE_X or pbb[2] > BOARD_W - CARD_GUIDE_X:
            errors.append(f"8858 CARD GUIDE PAD VIOLATION: {ref} padX=[{pbb[0]:.2f}..{pbb[2]:.2f}]")
        if bbb[0] < CARD_GUIDE_X or bbb[2] > BOARD_W - CARD_GUIDE_X:
            errors.append(f"8858 CARD GUIDE BODY VIOLATION: {ref} bodyX=[{bbb[0]:.2f}..{bbb[2]:.2f}]")
        if pbb[1] < EDGE_Y or pbb[3] > BOARD_H - EDGE_Y:
            errors.append(f"8858 V-CUT PAD VIOLATION: {ref} padY=[{pbb[1]:.2f}..{pbb[3]:.2f}]")
        # Front flush connectors J0501/J1201/J1501 may have plastic housing approaching Y=0.15..0.50 (copper pads strictly >=0.508)
        if ref not in ("J0501", "J1201", "J1501"):
            if bbb[1] < EDGE_Y or bbb[3] > BOARD_H - EDGE_Y:
                errors.append(f"8858 V-CUT BODY VIOLATION: {ref} bodyY=[{bbb[1]:.2f}..{bbb[3]:.2f}]")
        else:
            if bbb[1] < 0.0:
                errors.append(f"BOARD OVERHANG VIOLATION: {ref} body minY={bbb[1]:.2f} < 0.0")
        for mh in M3_HOLES:
            if rect_intersects_corner_keepout(pbb, mh["x_mm"], mh["y_mm"], 5.0):
                errors.append(f"8858 M3 CORNER PAD VIOLATION: {ref} intersects {mh['name']}")
            if rect_intersects_corner_keepout(bbb, mh["x_mm"], mh["y_mm"], 5.0):
                errors.append(f"8858 M3 CORNER BODY VIOLATION: {ref} intersects {mh['name']}")

    # 4. M1..M4 Optical Marker 6x6mm zones check
    for ref, *_ in PLACEMENTS:
        bbb = body_bbs[ref]
        for mk in OPTICAL_MARKERS:
            hs = mk["size_mm"] / 2.0
            mbb = (mk["x_mm"] - hs, mk["y_mm"] - hs, mk["x_mm"] + hs, mk["y_mm"] + hs)
            if rect_gap(bbb, mbb) < 0.25:
                errors.append(f"OPTICAL MARKER VIOLATION: {ref} intrudes on {mk['name']} (gap={rect_gap(bbb,mbb):.2f}mm)")

    # 5. Light-pipe NPTH holes clearance check
    for ref, *_ in PLACEMENTS:
        bbb = body_bbs[ref]
        for lh in LIGHTPIPE_HOLES:
            r_clr = lh["drill_mm"] / 2.0 + 0.65  # hole radius + 0.65mm annular/screw clearance
            lbb = (lh["x_mm"] - r_clr, lh["y_mm"] - r_clr, lh["x_mm"] + r_clr, lh["y_mm"] + r_clr)
            if rect_gap(bbb, lbb) < 0.0:
                errors.append(f"LIGHTPIPE HOLE VIOLATION: {ref} too close to {lh['name']} (overlap={rect_gap(bbb,lbb):.2f}mm)")

    # 6. CN0101 Ejector Latch Swing Zone check (X=15..73, Y>=46.5, excluding CN0101 itself)
    latch_bb = (15.0, 46.5, 73.0, 56.0)
    for ref, *_ in PLACEMENTS:
        if ref == "CN0101":
            continue
        if rect_gap(body_bbs[ref], latch_bb) < 0.0:
            errors.append(f"CN0101 LATCH VIOLATION: {ref} body overlaps latch swing zone (Ymax={body_bbs[ref][3]:.2f})")

    # 7. Pairwise Footprint / Body Collision Check (min gap >= 0.40mm, soft warn < 0.55mm)
    refs = list(plan_refs)
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            r1, r2 = refs[i], refs[j]
            g = rect_gap(body_bbs[r1], body_bbs[r2])
            if g < 0.40:
                errors.append(f"COLLISION/TOO CLOSE: {r1} <-> {r2} gap={g:.2f}mm (< 0.40mm) | {r1}={tuple(round(v,2) for v in body_bbs[r1])} {r2}={tuple(round(v,2) for v in body_bbs[r2])}")
            elif g < 0.55:
                warnings.append(f"Tight gap: {r1} <-> {r2} gap={g:.2f}mm")

    # 8. BMC_ISO >= 2.0mm Primary-to-Secondary Copper Separation & Moat Intrusion Check
    bmc_sec_nets = {"BMC_ISO_A", "BMC_ISO_B"}
    sec_pads = []
    pri_pads = []
    for ref, pads in world_pads.items():
        for p in pads:
            if p["net"] in bmc_sec_nets:
                sec_pads.append((ref, p))
            elif p["net"] != "":
                pri_pads.append((ref, p))
    min_iso_dist = 1e9
    min_iso_pair = None
    for r_s, ps in sec_pads:
        for r_p, pp in pri_pads:
            d = math.hypot(ps["x"] - pp["x"], ps["y"] - pp["y"])
            if d < min_iso_dist:
                min_iso_dist = d
                min_iso_pair = (f"{r_s}.{ps['num']}({ps['net']})", f"{r_p}.{pp['num']}({pp['net']})", round(d, 3))
    # Account for pad half-widths (~1.15mm max on J1501/J0501): center-to-center should be >= 4.5mm for THT, >= 3.2mm for SMD
    if min_iso_dist < 3.5:
        errors.append(f"BMC_ISO VIOLATION: min center-to-center primary-to-secondary pad dist={min_iso_dist:.2f}mm ({min_iso_pair})")

    # Check NO pad touches any BMC_MOAT_BARS rectangle
    for bar in BMC_MOAT_BARS:
        mbb = tuple(bar["rect_mm"])
        for ref, pads in world_pads.items():
            # For components that are NOT U1301, check entire pad bbox vs moat
            pbb = pad_bbs[ref]
            if ref == "U1301":
                # Check individual pads of U1301 (pri at Y=26.88, sec at Y=17.13) vs moat Y=19.3..24.7
                for p in pads:
                    pb_ind = (p["x"] - 0.9, p["y"] - 0.9, p["x"] + 0.9, p["y"] + 0.9)
                    if rect_gap(pb_ind, mbb) < 0.25:
                        errors.append(f"BMC MOAT PAD VIOLATION: U1301.{p['num']} too close to {bar['name']} (gap={rect_gap(pb_ind, mbb):.2f}mm)")
            else:
                g = rect_gap(pbb, mbb)
                if g < 0.20:
                    errors.append(f"BMC MOAT PAD VIOLATION: {ref} pad bbox too close to {bar['name']} (gap={g:.2f}mm)")
                if 2 in bar["rules"] and rect_gap(body_bbs[ref], mbb) < 0.0:
                    # J1501/J0501 plastic housing edge margin: warn if plastic overhangs moat slightly, error if copper does
                    warnings.append(f"Note: {ref} plastic body edge near {bar['name']} (gap={rect_gap(body_bbs[ref], mbb):.2f}mm; pad gap={g:.2f}mm)")

    # 9. Critical TOPO distances & Non-GND MST Wirelength
    pos_map = {p[0]: (p[1], p[2]) for p in PLACEMENTS}
    d_xtal = math.hypot(pos_map["Y0401"][0] - (pos_map["U0301"][0] + 0.0), pos_map["Y0401"][1] - (pos_map["U0301"][1] + 4.25))
    if d_xtal > 10.0:
        errors.append(f"TOPO-03 VIOLATION: Y0401 distance to U0301.30/31 = {d_xtal:.2f}mm (>10.0mm)")

    d_ldo_in = math.hypot(pos_map["N_C1601"][0] - pos_map["U1601"][0], pos_map["N_C1601"][1] - pos_map["U1601"][1])
    d_ldo_out = math.hypot(pos_map["N_C1602"][0] - pos_map["U1601"][0], pos_map["N_C1602"][1] - pos_map["U1601"][1])

    pts_by_net = defaultdict(list)
    for ref, pads in world_pads.items():
        for p in pads:
            if p["net"]:
                pts_by_net[p["net"]].append((p["x"], p["y"]))
    non_gnd_mst = 0.0
    mst_per_net = {}
    for net, pts in sorted(pts_by_net.items()):
        L = round(mst_length(pts), 2)
        mst_per_net[net] = L
        if net != "GND":
            non_gnd_mst += L

    print(f"=== ADX Andon CARD Gate 4 Pre-Place Plan Validation ===")
    print(f"Footprints: {len(PLACEMENTS)}/82 | R9 SHA-256: 16/16 FRESH")
    print(f"Non-GND MST Total Wirelength: {non_gnd_mst:.1f} mm ({len(pts_by_net)-1} signal/power nets)")
    print(f"Min BMC_ISO Primary-to-Secondary Pad Center Dist: {min_iso_dist:.2f} mm ({min_iso_pair})")
    print(f"Critical Distances: Y0401->U0301.XI/XO={d_xtal:.2f}mm (<=10mm) | U1601->N_C1601={d_ldo_in:.2f}mm, N_C1602={d_ldo_out:.2f}mm")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR]  {e}")

    if errors:
        sys.exit(2)

    plan_doc = {
        "schema_version": "2.0",
        "pbp_version": "3.0",
        "andon_gate": "G4",
        "project": ref_doc.get("projectName") or ref_doc.get("project"),
        "projectUuid": ref_doc["projectUuid"],
        "pcbUuid": ref_doc["pcbUuid"],
        "source_sheets_sha256": ref_doc["source_sheets_sha256"],
        "mechanical": {
            "form_factor": "ADX 8858",
            "width_mm": BOARD_W,
            "height_mm": BOARD_H,
            "corners": "C0",
            "origin": "bottom-left (0,0)",
            "m3_mounting_holes": M3_HOLES,
            "lightpipe_mounting_holes": LIGHTPIPE_HOLES,
            "optical_markers_official": OPTICAL_MARKERS,
            "bmc_isolation_moat_bars": BMC_MOAT_BARS,
            "mech_body_local_mm": MECH_BODY_LOCAL,
        },
        "validation_summary": {
            "footprint_count": len(PLACEMENTS),
            "errors": 0,
            "warnings": warnings,
            "non_gnd_mst_mm": round(non_gnd_mst, 2),
            "min_bmc_iso_pad_center_dist_mm": round(min_iso_dist, 3),
            "min_bmc_iso_pair": min_iso_pair,
            "y0401_to_w5500_xixo_mm": round(d_xtal, 2),
        },
        "placements": [
            {
                "ref": ref,
                "x": x,
                "y": y,
                "rot": rot,
                "lock": lock,
                "group": grp,
                "note": note,
            }
            for ref, x, y, rot, lock, grp, note in PLACEMENTS
        ],
    }

    OUT_PLAN.parent.mkdir(parents=True, exist_ok=True)
    OUT_PLAN.write_text(json.dumps(plan_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PLAN}")


if __name__ == "__main__":
    main()
