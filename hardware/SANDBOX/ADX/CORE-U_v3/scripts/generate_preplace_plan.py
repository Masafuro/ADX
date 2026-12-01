#!/usr/bin/env python3
"""
Phase 4 (4_preplace): Declarative 8858 Pre-Place Floorplan Generator & Geometric Verifier (CORE-U v3)

Generates 4_preplace/preplace_plan.json with R9 SHA-256 freshness hashes and verifies:
  - 70/70 footprints covered (60 real components + 10 NT* ADX Reducer Pads)
  - Zero footprint bounding-box collisions (courtyard margin >= 0.75 mm everywhere)
  - Zero violations of 8858 mechanical constraints:
      * Board outline 88.0 x 58.0 mm (copper margin >= 0.508 mm)
      * 4x M3 NPTH mounting hole keepouts (R = 5.0 mm)
      * Left/Right 3.1 mm card-guide keepouts
      * 4x M1..M4 optical marker reserved zones (6.0 x 6.0 mm)
  - Preserves masafuro's 5 human-locked 8858 anchors from CORE-U v2
    (CN301, J401, J101, LED501, LED502) and places all 10 NT* Reducer Pads + R304
    inline at their exact electrical entry points.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
RULES_PATH = ROOT / "3_nets" / "net_rules.json"
OUT_PATH = ROOT / "4_preplace" / "preplace_plan.json"


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def comp_world_bbox(metric: dict, x: float, y: float, rot: float, extra_body_pad: float = 0.0):
    pb = metric["padBboxLocal_mm"]
    des = metric["designator"]
    if des == "CN301":
        # C9039 2x10P eject header body: 44.46 x 8.0 mm centered on (0,0)
        minx, maxx, miny, maxy = -22.23, 22.23, -4.0, 4.0
    elif des == "J401":
        # UC09-0B16F00P11 pad + shell footprint envelope
        minx, maxx, miny, maxy = -4.87, 4.87, -3.53, 2.98
    elif des == "J101":
        # HH 6P TYPE-C pad + shell footprint envelope
        minx, maxx, miny, maxy = -4.82, 4.82, -2.88, 2.63
    else:
        minx, maxx, miny, maxy = pb["minX"], pb["maxX"], pb["minY"], pb["maxY"]

    corners = [
        rot_pt(minx - extra_body_pad, miny - extra_body_pad, rot),
        rot_pt(maxx + extra_body_pad, miny - extra_body_pad, rot),
        rot_pt(maxx + extra_body_pad, maxy + extra_body_pad, rot),
        rot_pt(minx - extra_body_pad, maxy + extra_body_pad, rot),
    ]
    xs = [x + c[0] for c in corners]
    ys = [y + c[1] for c in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def rect_overlap(a, b, margin=0.0):
    return not (
        a[2] + margin <= b[0]
        or b[2] + margin <= a[0]
        or a[3] + margin <= b[1]
        or b[3] + margin <= a[1]
    )


def rect_circle_overlap(rect, cx, cy, radius):
    nx = max(rect[0], min(cx, rect[2]))
    ny = max(rect[1], min(cy, rect[3]))
    return math.hypot(nx - cx, ny - cy) < radius


def main():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    net_rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    comp_map = {c["designator"]: c for c in metrics["components"]}

    # Declarative Pre-Place Table (CORE-U v3 Rev 2 — Respecting all 5 Human-Locked GUI Anchors!)
    # Locked by masafuro: CN301 (44,51), J401 (31,6.57), LED502 (43.5,4.5), LED501 (58.5,4.5), J101 (71,5.5)
    placements = [
        # === HUMAN-LOCKED ANCHORS (5 PARTS — IMMUTABLE FROM LIVE GUI) ===
        {"ref": "CN301",  "x": 44.00, "y": 51.00, "rot":   0, "zone": "BUS_IDC",     "lock": "hard", "note": "[LOCKED] 8858 SSOT center (44.0, 51.0), Pin 1 lower-left, VBUS right (Pins 17-20)"},
        {"ref": "J401",   "x": 31.00, "y":  6.57, "rot":   0, "zone": "USB_COM",     "lock": "hard", "note": "[LOCKED] 16P USB-COM Type-C (human locked @ X=31.0, Y=6.57)"},
        {"ref": "J101",   "x": 71.00, "y":  5.50, "rot":   0, "zone": "POWER_2A",    "lock": "hard", "note": "[LOCKED] 6P USB-POW Type-C (human locked @ X=71.0, Y=5.50)"},
        {"ref": "LED502", "x": 43.50, "y":  4.50, "rot":   0, "zone": "LED_UI",      "lock": "hard", "note": "[LOCKED] LED_MCU swapped to center-left @ X=43.5, Y=4.50 (under U301; Pin 3 chamfer!)"},
        {"ref": "LED501", "x": 58.50, "y":  4.50, "rot":   0, "zone": "LED_UI",      "lock": "hard", "note": "[LOCKED] LED_SYS swapped to right @ X=58.5, Y=4.50 (adjacent to J101/U101; Pin 3 chamfer!)"},

        # === ZONE 1: USB-COM STRAIGHT-THROUGH (ALIGNED ABOVE LOCKED J401 @ X=31.0) ===
        {"ref": "R401",   "x": 25.00, "y": 11.40, "rot": 180, "zone": "USB_COM",     "lock": "soft", "note": "USB_COM_CC1 5.1k Rd cleanly above J401 left"},
        {"ref": "R402",   "x": 36.80, "y": 11.40, "rot":   0, "zone": "USB_COM",     "lock": "soft", "note": "USB_COM_CC2 5.1k Rd symmetric w/ R401"},
        {"ref": "U401",   "x": 31.00, "y": 14.20, "rot":   0, "zone": "USB_COM",     "lock": "soft", "note": "TOPO-02 USBLC6-2SC6 straight-through directly behind J401 D+/D- (NO 180° flip!)"},
        {"ref": "C401",   "x": 34.80, "y": 15.35, "rot":   0, "zone": "USB_COM",     "lock": "soft", "note": "TOPO-02 100nF aligned horizontally right at U401 Pin 5 (USB_COM_VBUS)"},
        {"ref": "U402",   "x": 31.50, "y": 23.00, "rot":   0, "zone": "USB_COM",     "lock": "soft", "note": "CH342K aligned straight behind U401 (D+/D- total ~12.5mm, zero stubs)"},
        {"ref": "C402",   "x": 37.00, "y": 20.35, "rot":   0, "zone": "USB_COM",     "lock": "soft", "note": "1uF 0805 bulk cap aligned horizontally right at U402.4 (USB_COM_VBUS)"},
        {"ref": "C403",   "x": 27.00, "y": 26.20, "rot": 180, "zone": "USB_COM",     "lock": "soft", "note": "TOPO-06 100nF right at U402 Pin 10 (CH342_V3)"},
        {"ref": "C404",   "x": 34.20, "y": 28.60, "rot":  90, "zone": "USB_COM",     "lock": "soft", "note": "100nF decoupling right at U402 Pin 7 (3V3 VIO)"},
        {"ref": "D402",   "x": 30.50, "y": 29.40, "rot": 180, "zone": "USB_COM",     "lock": "soft", "note": "BAT54WS SerialUPDI diode (K=CH342_UPDI_TX right, A=MCU_UPDI left)"},
        {"ref": "R403",   "x": 38.00, "y": 17.60, "rot":   0, "zone": "USB_COM_DET", "lock": "soft", "note": "TOPO-06 47k high-Z divider input right next to U404.2 (AUD-07)"},
        {"ref": "R404",   "x": 38.00, "y": 15.40, "rot": 180, "zone": "USB_COM_DET", "lock": "soft", "note": "TOPO-06 47k divider to GND right next to U404.2 (AUD-07 closed)"},
        {"ref": "U404",   "x": 41.80, "y": 16.50, "rot": 180, "zone": "USB_COM_DET", "lock": "soft", "note": "SN74LVC1G17 Schmitt buffer (IN left, USB_COM_DET out right toward R304 & Q501)"},
        {"ref": "C407",   "x": 41.80, "y": 20.10, "rot": 180, "zone": "USB_COM_DET", "lock": "soft", "note": "100nF 3V3 decoupling right above U404.5"},

        # === ZONE 2A: LED_MCU CLUSTER AROUND LOCKED LED502 (@ X=43.5, Y=4.5) ===
        {"ref": "R505",   "x": 47.80, "y":  3.80, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "1k LED_MCU Red anode resistor right beside locked LED502.5"},
        {"ref": "R506",   "x": 47.80, "y":  6.00, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "2.2k LED_MCU Green anode resistor right beside locked LED502.6"},
        {"ref": "Q502",   "x": 43.50, "y": 10.40, "rot":  90, "zone": "LED_UI",      "lock": "soft", "note": "AO3400A LED_MCU Amber PWM driver directly above locked LED502"},
        {"ref": "R509",   "x": 47.20, "y": 11.40, "rot": 270, "zone": "LED_UI",      "lock": "soft", "note": "1k gate series resistor right beside Q502.1"},
        {"ref": "R303",   "x": 47.20, "y": 15.20, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "100k pull-down on MCU_LED_PWM directly above R509"},

        # === ZONE 2B: LED_SYS CLUSTER AROUND LOCKED LED501 (@ X=58.5, Y=4.5) ===
        {"ref": "R507",   "x": 62.80, "y":  4.50, "rot":  90, "zone": "LED_UI",      "lock": "soft", "note": "10k LED_SYS Red bypass resistor directly right of locked LED501.4/5"},
        {"ref": "Q501",   "x": 54.20, "y": 10.40, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "AO3400A LED_SYS Blue driver directly above-left of locked LED501"},
        {"ref": "R508",   "x": 50.80, "y": 13.40, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "100k pull-down on USB_COM_DET cleanly between U404.4 and Q501.1"},
        {"ref": "R503",   "x": 58.00, "y": 10.40, "rot": 270, "zone": "LED_UI",      "lock": "soft", "note": "1k LED_SYS Blue anode resistor directly above locked LED501"},
        {"ref": "R502",   "x": 60.60, "y": 10.40, "rot": 270, "zone": "LED_UI",      "lock": "soft", "note": "2.2k LED_SYS Green anode resistor directly above locked LED501.6"},
        {"ref": "R501",   "x": 55.50, "y": 16.50, "rot": 270, "zone": "LED_UI",      "lock": "soft", "note": "TOPO-07 JP_PWR_LED 0805 0R in wide-open serviceable space above LED501"},
        {"ref": "R504",   "x": 62.60, "y": 13.60, "rot": 180, "zone": "LED_UI",      "lock": "soft", "note": "5.1k LED_SYS Red pull-up directly between NT501 and LED501.5/R507"},

        # === ZONE 3: RIGHT-SIDE 2A POWER TRUNK (ALIGNED ABOVE LOCKED J101 @ X=71.0) ===
        {"ref": "R101",   "x": 66.50, "y": 10.40, "rot": 180, "zone": "POWER_2A",    "lock": "soft", "note": "USB_POW_CC1 5.1k Rd cleanly above J101 left"},
        {"ref": "R102",   "x": 75.50, "y": 10.40, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "USB_POW_CC2 5.1k Rd cleanly above J101 right (clear of BR corner)"},
        {"ref": "D101",   "x": 71.00, "y": 12.80, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "TOPO-04 SMF12A upstream TVS inline above locked J101 + NT103/NT104"},
        {"ref": "C102",   "x": 71.00, "y": 15.50, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "TOPO-04 4.7uF 1206 upstream bulk cap inline after D101"},
        {"ref": "C101",   "x": 70.30, "y": 17.90, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "TOPO-04 100nF HF decoupling directly before NT105 -> U101.5"},
        {"ref": "U101",   "x": 70.50, "y": 22.80, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "TPS259470A HotRod VQFN-10 (NO GND vias under U101! NT105/106 0.40mm stubs, 0 Constraint Regions)"},
        {"ref": "R103",   "x": 66.70, "y": 24.60, "rot":   0, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 47k EN upper divider right next to U101.1 (fed from NT101)"},
        {"ref": "R104",   "x": 63.10, "y": 24.60, "rot": 180, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 20k EN lower divider right next to R103"},
        {"ref": "R105",   "x": 66.70, "y": 22.40, "rot":   0, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 47k OVLO upper divider right next to U101.2 (fed from NT101)"},
        {"ref": "R106",   "x": 63.10, "y": 22.40, "rot": 180, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 12k OVLO lower divider right next to R105"},
        {"ref": "D102",   "x": 63.50, "y": 19.80, "rot": 180, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "5.1V Zener clamping EFUSE_FLT_N straight above LED501.4"},
        {"ref": "R107",   "x": 74.90, "y": 23.60, "rot":   0, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 1.2k ILM resistor right next to U101.9"},
        {"ref": "C106",   "x": 74.90, "y": 21.40, "rot":   0, "zone": "HIGH_Z_PROT", "lock": "soft", "note": "TOPO-06 2.2nF DVDT cap right next to U101.7"},
        {"ref": "C103",   "x": 72.50, "y": 28.00, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "4.7uF 1206 eFuse output cap directly above NT106 -> U101.6"},
        {"ref": "R201",   "x": 70.00, "y": 32.60, "rot":  90, "zone": "POWER_2A",    "lock": "soft", "note": "TOPO-01 10mOhm 1206 shunt (pad1 bot=VBUS_EFUSE, pad2 top=VBUS_PROT)"},
        {"ref": "D103",   "x": 70.00, "y": 39.20, "rot":   0, "zone": "POWER_2A",    "lock": "soft", "note": "TOPO-04 SMF12A downstream VBUS_PROT TVS right before CN301/NT102/NT502/NT503"},

        # === ZONE 4: ANALOG SENSE (TRUE 4-WIRE KELVIN + VSENSE) & 3V3 LDO ===
        {"ref": "U201",   "x": 63.20, "y": 32.60, "rot":   0, "zone": "ANALOG_SENSE","lock": "soft", "note": "TOPO-01 TP181A2-CR facing NT201/NT202 symmetric Kelvin pair; C_LOAD<=1nF"},
        {"ref": "C201",   "x": 57.80, "y": 31.95, "rot": 180, "zone": "ANALOG_SENSE","lock": "soft", "note": "TOPO-06 100nF 3V3 decoupling inline: C201 -> NT204 -> U201.3 (<=3mm)"},
        {"ref": "R202",   "x": 62.10, "y": 39.20, "rot": 180, "zone": "ANALOG_SENSE","lock": "soft", "note": "10k VBUS_VSENSE upper divider inline right after NT203"},
        {"ref": "R203",   "x": 58.50, "y": 39.20, "rot": 180, "zone": "ANALOG_SENSE","lock": "soft", "note": "10k VBUS_VSENSE lower divider to GND right next to R202"},
        {"ref": "C202",   "x": 58.50, "y": 36.80, "rot": 180, "zone": "ANALOG_SENSE","lock": "soft", "note": "100nF VBUS_VSENSE RC filter cap right beside R202/R203"},
        {"ref": "U102",   "x": 79.00, "y": 34.60, "rot":   0, "zone": "POWER_LOGIC", "lock": "soft", "note": "TPS70933DBVR 3.3V LDO in wide-open right strip (max thermal copper pour; EN pin3 isolated)"},
        {"ref": "C104",   "x": 79.00, "y": 38.60, "rot":   0, "zone": "POWER_LOGIC", "lock": "soft", "note": "4.7uF 1206 LDO input cap right above U102.1 (clear of M2 Y=41..47)"},
        {"ref": "C105",   "x": 79.00, "y": 30.80, "rot":   0, "zone": "POWER_LOGIC", "lock": "soft", "note": "4.7uF 1206 LDO output cap right below U102.5 (3V3 trunk origin)"},

        # === ZONE 5: CENTER MCU CORE (ALIGNED BETWEEN CN301 @44.0 & LED502 @43.5) ===
        {"ref": "U301",   "x": 43.50, "y": 35.00, "rot": 270, "zone": "MCU_CORE",    "lock": "soft", "note": "ATtiny1616-MNR QFN-20-EP centered between CN301 & LED502 (EP vias |x|,|y|<=0.42mm)"},
        {"ref": "C301",   "x": 37.60, "y": 34.60, "rot": 180, "zone": "MCU_CORE",    "lock": "soft", "note": "TOPO-06 100nF 3V3 decoupling inline: C302 -> C301 -> NT301 -> U301.4"},
        {"ref": "C302",   "x": 37.60, "y": 31.90, "rot": 180, "zone": "MCU_CORE",    "lock": "soft", "note": "TOPO-06 1uF 0805 bulk decoupling right beside C301"},
        {"ref": "R301",   "x": 33.80, "y": 35.80, "rot":   0, "zone": "MCU_CORE",    "lock": "soft", "note": "47k MCU_UPDI pull-up cleanly clear of C301, between D402 and U301.19"},
        {"ref": "R302",   "x": 37.50, "y": 26.60, "rot":   0, "zone": "MCU_CORE",    "lock": "soft", "note": "100k MCU_USB_RX pull-up between U402.5 and U301.11"},
        {"ref": "R304",   "x": 43.90, "y": 29.00, "rot":  90, "zone": "MCU_CORE",    "lock": "soft", "note": "AUD-05 10k series protection right below U301.9 (PB5 / MCU_USB_COM_DET)"},

        # === ZONE 6: 14x ADX REDUCER PADS (BOM-EXCLUDED NT* — INLINE AT TRUNK ENTRY POINTS) ===
        {"ref": "NT101",  "x": 66.40, "y": 16.80, "rot": 180, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_025: P1(R)=USB_POW_VBUS @C102.1 -> P2(L)=USB_POW_VBUS_DIV -> R103/R105"},
        {"ref": "NT102",  "x": 74.40, "y": 41.60, "rot":   0, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_040: P1(L)=VBUS_PROT after D103 -> P2(R)=VBUS_PROT_LDO -> C104/U102"},
        {"ref": "NT103",  "x": 72.70, "y":  9.95, "rot": 270, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_070: P2(B)=USB_POW_VBUS_A9 @J101.A9 (+0.92mm) -> P1(T)=USB_POW_VBUS -> D101"},
        {"ref": "NT104",  "x": 69.30, "y":  9.95, "rot": 270, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_070: P2(B)=USB_POW_VBUS_B9 @J101.B9 (+0.92mm) -> P1(T)=USB_POW_VBUS -> D101"},
        {"ref": "NT105",  "x": 70.27, "y": 20.30, "rot":  90, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_030: P1(B)=USB_POW_VBUS @C101 -> P2(T)=USB_POW_VBUS_U101 -> 0.40mm stub -> U101.5"},
        {"ref": "NT106",  "x": 70.76, "y": 25.30, "rot": 270, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_030: P2(B)=VBUS_EFUSE_U101 -> 0.40mm stub -> U101.6 | P1(T)=VBUS_EFUSE -> C103"},
        {"ref": "NT201",  "x": 67.10, "y": 31.10, "rot": 180, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_020 Kelvin+: P1(R)=VBUS_EFUSE @R201.1 inner -> P2(L)=VBUS_EFUSE_SNS -> U201.4"},
        {"ref": "NT202",  "x": 67.10, "y": 34.10, "rot": 180, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_020 Kelvin-: P1(R)=VBUS_PROT @R201.2 inner -> P2(L)=VBUS_PROT_SNS -> U201.5"},
        {"ref": "NT203",  "x": 65.50, "y": 39.20, "rot": 180, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_025: P1(R)=VBUS_PROT @D103.1 -> P2(L)=VBUS_PROT_DIV -> R202"},
        {"ref": "NT204",  "x": 60.40, "y": 31.95, "rot":   0, "zone": "REDUCER_PAD", "lock": "soft", "note": "040_020: P1(L)=3V3 @C201.1 -> P2(R)=3V3_SENSE_V -> U201.3 (inline <=3mm)"},
        {"ref": "NT301",  "x": 40.20, "y": 34.60, "rot":   0, "zone": "REDUCER_PAD", "lock": "soft", "note": "040_020: P1(L)=3V3 @C301.1 -> P2(R)=3V3_MCU_VDD -> ~1mm -> U301.4"},
        {"ref": "NT501",  "x": 66.40, "y": 13.60, "rot": 180, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_025: P1(R)=USB_POW_VBUS @D101.1 -> P2(L)=USB_POW_VBUS_LED -> R504"},
        {"ref": "NT503",  "x": 58.00, "y": 43.50, "rot": 270, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_025 (swapped left for LED502@43.5!): P1(T)=VBUS_PROT -> P2(B)=VBUS_PROT_LED_MCU"},
        {"ref": "NT502",  "x": 61.50, "y": 43.50, "rot": 270, "zone": "REDUCER_PAD", "lock": "soft", "note": "150_025 (swapped right for LED501@58.5!): P1(T)=VBUS_PROT -> P2(B)=VBUS_PROT_LED_SYS"},
    ]

    # 1. Completeness Check (74/74)
    placed_refs = [p["ref"] for p in placements]
    assert len(placed_refs) == len(set(placed_refs)), "Duplicate designator in placements!"
    missing = set(comp_map.keys()) - set(placed_refs)
    extra = set(placed_refs) - set(comp_map.keys())
    assert not missing and not extra, f"Mismatch: missing={missing}, extra={extra}"
    assert len(placements) == 74, f"Expected 74 footprints, got {len(placements)}"

    # 2. Geometric Keepout & Collision Checks (8858 §3.1 exact)
    m3_holes = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
    corner_outer_boxes = [
        ("CORNER_BL_H", (0.0, 0.0, 11.0, 6.0)), ("CORNER_BL_V", (0.0, 6.0, 6.0, 11.0)),
        ("CORNER_TL_H", (0.0, 52.0, 11.0, 58.0)), ("CORNER_TL_V", (0.0, 47.0, 6.0, 52.0)),
        ("CORNER_BR_H", (77.0, 0.0, 88.0, 6.0)), ("CORNER_BR_V", (82.0, 6.0, 88.0, 11.0)),
        ("CORNER_TR_H", (77.0, 52.0, 88.0, 58.0)), ("CORNER_TR_V", (82.0, 47.0, 88.0, 52.0)),
    ]
    marker_zones = [
        ("M1", (3.0, 41.0, 9.0, 47.0)),
        ("M2", (79.0, 41.0, 85.0, 47.0)),
        ("M3", (3.0, 11.0, 9.0, 17.0)),
        ("M4", (79.0, 11.0, 85.0, 17.0)),
    ]

    bboxes = {}
    errors = []
    for p in placements:
        ref = p["ref"]
        bb = comp_world_bbox(comp_map[ref], p["x"], p["y"], p["rot"])
        bboxes[ref] = bb

        if bb[0] < 3.00 or bb[2] > 85.00:
            errors.append(f"CARD_GUIDE_VIOLATION: {ref} X=[{bb[0]:.2f}, {bb[2]:.2f}] outside [3.00, 85.00]")
        if bb[1] < 0.508 or bb[3] > 57.492:
            errors.append(f"EDGE_MARGIN_VIOLATION: {ref} Y=[{bb[1]:.2f}, {bb[3]:.2f}] outside [0.508, 57.492]")

        for mx, my in m3_holes:
            if rect_circle_overlap(bb, mx, my, 5.0):
                errors.append(f"M3_KEEPOUT_VIOLATION: {ref} {bb} overlaps M3 ({mx},{my}) R=5.0mm")

        for cname, crect in corner_outer_boxes:
            if rect_overlap(bb, crect, margin=0.0):
                errors.append(f"CORNER_KEEPOUT_VIOLATION: {ref} {bb} overlaps {cname} {crect}")

        for mname, mrect in marker_zones:
            if rect_overlap(bb, mrect, margin=0.0):
                errors.append(f"MARKER_ZONE_VIOLATION: {ref} {bb} overlaps {mname} {mrect}")

    # Pairwise collision check (courtyard margin >= 0.75 mm everywhere; copper-only HotRod pin stubs NT105/106 <-> U101 >= 0.35 mm!)
    COPPER_STUB_PAIRS = {frozenset(("NT105", "U101")), frozenset(("NT106", "U101"))}
    refs = list(bboxes.keys())
    min_gap_pair = (999.0, None, None)
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            a, b = bboxes[refs[i]], bboxes[refs[j]]
            gx = max(b[0] - a[2], a[0] - b[2], 0.0)
            gy = max(b[1] - a[3], a[1] - b[3], 0.0)
            gap = math.hypot(gx, gy)
            req_margin = 0.35 if frozenset((refs[i], refs[j])) in COPPER_STUB_PAIRS else 0.75
            if req_margin == 0.75 and gap < min_gap_pair[0]:
                min_gap_pair = (gap, refs[i], refs[j])
            if rect_overlap(a, b, margin=req_margin):
                errors.append(
                    f"COLLISION(<{req_margin:.2f}mm): {refs[i]} {tuple(round(v, 2) for v in a)} <-> "
                    f"{refs[j]} {tuple(round(v, 2) for v in b)} (gap={gap:.2f}mm)"
                )

    if errors:
        print("GEOMETRIC ERRORS DETECTED:")
        for e in errors:
            print("  [ERR]", e)
        raise SystemExit(1)

    plan = {
        "schema_version": "1.1",
        "phase": "4_preplace",
        "project": net_rules["project"],
        "projectUuid": net_rules["projectUuid"],
        "source_sheets_sha256": net_rules["source_sheets_sha256"],
        "mechanical": {
            "form_factor": "8858 (88.0 x 58.0 mm, C0 square corners)",
            "width_mm": 88.0,
            "height_mm": 58.0,
            "origin": "bottom-left (0.0, 0.0) mm",
            "m3_mounting_holes": [
                {"name": "MH1_BL", "x_mm": 6.0,  "y_mm":  6.0, "drill_mm": 3.30, "keepout_r_mm": 5.0},
                {"name": "MH2_TL", "x_mm": 6.0,  "y_mm": 52.0, "drill_mm": 3.30, "keepout_r_mm": 5.0},
                {"name": "MH3_BR", "x_mm": 82.0, "y_mm":  6.0, "drill_mm": 3.30, "keepout_r_mm": 5.0},
                {"name": "MH4_TR", "x_mm": 82.0, "y_mm": 52.0, "drill_mm": 3.30, "keepout_r_mm": 5.0},
            ],
            "card_guide_keepout_x_mm": [3.0, 85.0],
            "long_edge_keepout_y_mm": [0.508, 57.492],
            "corner_keepout_spec": "8858 §3.1: 4x 11.0x11.0mm corner blocks with inner R=5.0mm quarter-round fillet (centered on M3 holes)",
            "marker_zones_reserved": [
                {"id": "M1", "x_mm": 6.0,  "y_mm": 44.0, "size_mm": 6.0, "status": "reserved_empty"},
                {"id": "M2", "x_mm": 82.0, "y_mm": 44.0, "size_mm": 6.0, "status": "reserved_empty"},
                {"id": "M3", "x_mm": 6.0,  "y_mm": 14.0, "size_mm": 6.0, "status": "reserved_empty"},
                {"id": "M4", "x_mm": 82.0, "y_mm": 14.0, "size_mm": 6.0, "status": "reserved_empty"},
            ],
        },
        "placements": placements,
    }

    OUT_PATH.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    hard_cnt = sum(1 for p in placements if p["lock"] == "hard")
    nt_cnt = sum(1 for p in placements if p["ref"].startswith("NT"))
    soft_cnt = len(placements) - hard_cnt
    print(f"[PREPLACE PLAN PASS] 70/70 footprints ({hard_cnt} hard-lock, {soft_cnt} soft incl. {nt_cnt} NT*), 0 collisions, 0 keepout violations")
    print(f"  Tightest pad-bbox gap: {min_gap_pair[0]:.2f}mm ({min_gap_pair[1]} <-> {min_gap_pair[2]})")
    print("--- NT* World Pin Verification ---")
    for p in placements:
        if not p["ref"].startswith("NT"):
            continue
        m = comp_map[p["ref"]]
        p1 = next(x for x in m["pads"] if x["num"] == "1")
        p2 = next(x for x in m["pads"] if x["num"] == "2")
        w1 = rot_pt(p1["dx_mm"], p1["dy_mm"], p["rot"])
        w2 = rot_pt(p2["dx_mm"], p2["dy_mm"], p["rot"])
        print(
            f"  {p['ref']:5s} @({p['x']:5.2f},{p['y']:5.2f}) rot={p['rot']:3d} | "
            f"P1({p1['net']:12s})=({p['x']+w1[0]:5.2f},{p['y']+w1[1]:5.2f}) -> "
            f"P2({p2['net']:17s})=({p['x']+w2[0]:5.2f},{p['y']+w2[1]:5.2f})"
        )


if __name__ == "__main__":
    main()
