#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): Generate & mathematically verify 4_preplace/preplace_plan.json for CORE-CX5_v2.

Mechanical standard: 8858 Form Factor v0.2 (88.0 x 58.0 mm, R=4.0 mm corners, origin bottom-left (0,0)).
Bus header: CN1001 = C9144 (BOOMELE Box Header) Hard Lock at (44.0, 47.0) mm, rot=180 deg (+Y rear opening).
Strict No-Routing rule: wiring = 0, vias = 0, pours = 0.
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF_PATH = ROOT / "3_nets" / "integrated" / "project_ref.json"
METRICS_PATH = ROOT / "4_preplace" / "footprint_metrics.json"
OUT_PLAN = ROOT / "4_preplace" / "preplace_plan.json"


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def world_pads(metric: dict, x: float, y: float, rot: float):
    out = []
    for p in metric["pads"]:
        rx, ry = rot_pt(p["dx_mm"], p["dy_mm"], rot)
        w, h = p["w_mm"] or 0.5, p["h_mm"] or 0.5
        if abs(((p["rot"] + rot) % 180) - 90) < 1:
            w, h = h, w
        out.append({
            "num": p["num"],
            "net": p["net"],
            "x": round(x + rx, 3),
            "y": round(y + ry, 3),
            "w": round(w, 3),
            "h": round(h, 3),
            "layer": p["layer"],
            "hole": p["hole"],
        })
    return out


def world_bbox(metric: dict, x: float, y: float, rot: float, use_body: bool = True):
    bb = metric["bodyBboxLocal_mm"] if use_body and metric.get("bodyBboxLocal_mm") else metric["padBboxLocal_mm"]
    corners = [
        rot_pt(bb["minX"], bb["minY"], rot),
        rot_pt(bb["maxX"], bb["minY"], rot),
        rot_pt(bb["maxX"], bb["maxY"], rot),
        rot_pt(bb["minX"], bb["maxY"], rot),
    ]
    xs = [x + c[0] for c in corners]
    ys = [y + c[1] for c in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_overlap(a, b, margin=0.0):
    return not (a[2] + margin <= b[0] or b[2] + margin <= a[0] or a[3] + margin <= b[1] or b[3] + margin <= a[1])


def pad_to_pad_dist(pads_a, num_a, pads_b, num_b):
    pa = next((p for p in pads_a if p["num"] == str(num_a)), None)
    pb = next((p for p in pads_b if p["num"] == str(num_b)), None)
    if not pa or not pb:
        return None
    return round(math.hypot(pa["x"] - pb["x"], pa["y"] - pb["y"]), 3)


def check_m3_keepout(x, y):
    for mx, my in [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]:
        d = math.hypot(x - mx, y - my)
        if d < 5.0:
            return (mx, my, round(d, 3))
    return None


def main():
    ref_data = json.loads(REF_PATH.read_text(encoding="utf-8"))
    metrics_data = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    m_map = {c["designator"]: c for c in metrics_data["components"]}

    # Placements: (x, y, rot, lock, zone, note)
    # Power domain on RIGHT (straight USB-POW -> SY6280 -> VBUS -> CN1001.17-20)
    # Logic/USB domain on CENTER/LEFT (SW0901/SW0801 + USB-COM -> USBLC6 -> CH32X035 -> CN1001.2-15)
    placements = [
        # --- HARD LOCK: 20P Right-Angle Box Header (8858 v0.2 Plan B) ---
        {"ref": "CN1001", "x": 44.0, "y": 47.0, "rot": 180, "lock": "hard", "zone": "BUS_REAR",
         "note": "C9144 Box Header, +Y rear opening, Pin 1 at (32.570, 45.731) mm"},

        # --- FRONT 66.0mm I/O EDGE (X = 11.0..77.0 mm) ---
        {"ref": "SW0901", "x": 16.5, "y": 2.15, "rot": 0, "lock": "collab", "zone": "FRONT_IO",
         "note": "ROM ISP BOOT (PC17), actuator -Y"},
        {"ref": "SW0801", "x": 26.0, "y": 2.15, "rot": 0, "lock": "collab", "zone": "FRONT_IO",
         "note": "UF2 BOOT (PC0), actuator -Y"},
        {"ref": "J0501",  "x": 38.0, "y": 4.05, "rot": 0, "lock": "collab", "zone": "FRONT_IO",
         "note": "USB-COM 16P, ~+0.93mm front overhang, front slot pad edge Y=0.522mm (clear of EDGE_B 0.508mm)"},
        {"ref": "SW0301", "x": 52.5, "y": 2.65, "rot": 0, "lock": "collab", "zone": "FRONT_IO",
         "note": "POW_SW / HW RESET (MSK12C02), knob -Y (+1.00mm overhang)"},
        {"ref": "J0101",  "x": 67.5, "y": 3.50, "rot": 0, "lock": "collab", "zone": "FRONT_IO",
         "note": "USB-POW 6P, +1.12mm front overhang, front slot pad edge Y=0.87mm"},

        # --- S01: USB-POW 6P support (CC Rd 5.1k + dual 1A -> 2A Reducers NT0101/0102) ---
        {"ref": "R0101",  "x": 65.5, "y": 8.0,  "rot": 90,  "lock": "collab", "zone": "S01_USB_POW",
         "note": "5.1k CC1 Rd close to J0101.A5"},
        {"ref": "R0102",  "x": 69.5, "y": 8.0,  "rot": 90,  "lock": "collab", "zone": "S01_USB_POW",
         "note": "5.1k CC2 Rd close to J0101.B5"},
        {"ref": "NT0101", "x": 72.5, "y": 9.0,  "rot": 270, "lock": "collab", "zone": "S01_USB_POW",
         "note": "ADX_RED_150_070: J0101.A9 (0.70mm) -> USB_POW_VBUS (1.20mm)"},
        {"ref": "NT0102", "x": 62.5, "y": 9.0,  "rot": 270, "lock": "collab", "zone": "S01_USB_POW",
         "note": "ADX_RED_150_070: J0101.B9 (0.70mm) -> USB_POW_VBUS (1.20mm)"},

        # --- S03: POW_SW support ---
        {"ref": "NT0301", "x": 51.0, "y": 7.4,  "rot": 90,  "lock": "collab", "zone": "S03_SW_POW",
         "note": "ADX_RED_150_070: USB_POW_VBUS (1.20mm) -> SW_POW_VIN (0.40mm)"},

        # --- S02: SY6280AAAC 5V/2A Current-Limit Switch (F-04: NT0201/0202 <=1.0mm from U0201.5/1!) ---
        # U0201 rot=180: P5(IN)=(+0.95,-1.146), P4(EN)=(-0.95,-1.146), P1(OUT)=(+0.95,+1.147), P2(GND)=(0,+1.147), P3(ISET)=(-0.95,+1.147)
        {"ref": "U0201",  "x": 67.5, "y": 19.0, "rot": 180, "lock": "collab", "zone": "S02_EFUSE",
         "note": "SY6280AAAC 5V/2A eFuse; P5(IN) faces -Y, P1(OUT) faces +Y, P4(EN) faces SW0301"},
        {"ref": "NT0201", "x": 68.45,"y": 16.0, "rot": 90,  "lock": "collab", "zone": "S02_EFUSE",
         "note": "ADX_RED_150_070: USB_POW_VBUS (1.20mm) -> IN_IC (0.40mm), <=1.0mm neck to U0201.5 (F-04)"},
        {"ref": "N_C0201","x": 71.8, "y": 15.2, "rot": 270, "lock": "collab", "zone": "S02_EFUSE",
         "note": "10uF 0805 IN decoupling close to NT0201/U0201.5"},
        {"ref": "NT0202", "x": 68.45,"y": 22.0, "rot": 270, "lock": "collab", "zone": "S02_EFUSE",
         "note": "ADX_RED_150_070: VBUS (1.20mm) -> OUT_IC (0.40mm), <=1.0mm neck to U0201.1 (F-04)"},
        {"ref": "N_C0202","x": 71.8, "y": 22.8, "rot": 90,  "lock": "collab", "zone": "S02_EFUSE",
         "note": "10uF 0805 OUT decoupling close to NT0202/U0201.1"},
        {"ref": "R0201",  "x": 63.0, "y": 21.0, "rot": 0,   "lock": "collab", "zone": "S02_EFUSE",
         "note": "3.3k ISET close to U0201.3"},
        {"ref": "R0202",  "x": 62.5, "y": 15.8, "rot": 0,   "lock": "collab", "zone": "S02_EFUSE",
         "note": "10k EN pull-up between SW0301 and U0201.4"},

        # --- S04: ME6211C33 3.3V LDO + PWR LED (F-01: N_C0401 right next to U0401.1!) ---
        # U0401 rot=90: P1(VIN)=(+1.154,-0.95), P2(GND)=(+1.154,0), P3(CE)=(+1.154,+0.95), P5(VOUT)=(-1.152,-0.95), P4(NC)=(-1.152,+0.95)
        {"ref": "U0401",  "x": 61.0, "y": 32.0, "rot": 90,  "lock": "collab", "zone": "S04_LDO",
         "note": "ME6211C33M5G-N; VIN/CE face +X (VBUS), VOUT faces -X (MCU 3V3)"},
        {"ref": "NT0401", "x": 65.5, "y": 31.0, "rot": 180, "lock": "collab", "zone": "S04_LDO",
         "note": "ADX_RED_150_070: VBUS (1.20mm) -> VBUS_LDO_IN (0.40mm)"},
        {"ref": "N_C0401","x": 62.8, "y": 27.6, "rot": 270, "lock": "collab", "zone": "S04_LDO",
         "note": "1uF 0805 VIN decoupling directly beside U0401.1 (F-01)"},
        {"ref": "N_C0402","x": 57.5, "y": 29.0, "rot": 270, "lock": "collab", "zone": "S04_LDO",
         "note": "1uF 0805 VOUT decoupling directly beside U0401.5"},
        {"ref": "N_C0403","x": 56.8, "y": 32.6, "rot": 180, "lock": "collab", "zone": "S04_LDO",
         "note": "100nF 0603 VOUT bypass beside U0401.5"},
        {"ref": "R0401",  "x": 69.0, "y": 35.5, "rot": 0,   "lock": "collab", "zone": "S04_LDO",
         "note": "1k PWR LED resistor"},
        {"ref": "LED0401","x": 74.0, "y": 35.5, "rot": 180, "lock": "collab", "zone": "S04_LDO",
         "note": "PWR LED (KT-0805G, green), visible right side"},

        # --- S05: USB-COM 16P support (CC Rd 5.1k) ---
        {"ref": "R0501",  "x": 34.0, "y": 8.8,  "rot": 90,  "lock": "collab", "zone": "S05_USB_COM",
         "note": "5.1k CC1 Rd close to J0501.A5"},
        {"ref": "R0502",  "x": 42.0, "y": 8.8,  "rot": 90,  "lock": "collab", "zone": "S05_USB_COM",
         "note": "5.1k CC2 Rd close to J0501.B5"},

        # --- S06: USBLC6-2SC6 ESD Protection (J0501 -> U0601 -> U0701, Option A isolated VBUS!) ---
        {"ref": "U0601",  "x": 38.0, "y": 11.8, "rot": 0,   "lock": "collab", "zone": "S06_ESD",
         "note": "USBLC6-2SC6 directly inline between J0501 and U0701"},
        {"ref": "N_C0601","x": 38.0, "y": 15.25, "rot": 90,  "lock": "collab", "zone": "S06_ESD",
         "note": "100nF 0603 isolated USB_COM_VBUS bypass adjacent to U0601.5 (vertical = clear parallel USB_DP/DN lanes)"},

        # --- S07: CH32X035G8U6 MCU (QFN-28 + EPAD) & F-02 R0901 ---
        {"ref": "U0701",  "x": 38.0, "y": 25.0, "rot": 90,  "lock": "collab", "zone": "S07_MCU",
         "note": "CH32X035G8U6 QFN-28; USB_DP/DN face -Y (U0601), SPI faces +Y (CN1001), 3V3_MCU faces +X (U0401)"},
        {"ref": "NT0701", "x": 41.8, "y": 24.2, "rot": 180, "lock": "collab", "zone": "S07_MCU",
         "note": "ADX_RED_040_020: 3V3 (0.40mm) -> 3V3_MCU (0.20mm), directly beside U0701.2"},
        {"ref": "N_C0701","x": 42.3, "y": 21.8, "rot": 270, "lock": "collab", "zone": "S07_MCU",
         "note": "100nF 0603 MCU VDD bypass directly beside NT0701/U0701.2"},
        {"ref": "N_C0702","x": 48.0, "y": 24.5, "rot": 270, "lock": "collab", "zone": "S07_MCU",
         "note": "4.7uF 1206 MCU bulk bypass"},
        {"ref": "R0901",  "x": 39.2, "y": 20.6, "rot": 90,  "lock": "collab", "zone": "S09_ROM_BOOT",
         "note": "1k ROM ISP series R directly beside U0701.27 (USB_DP) per F-02!"},
        {"ref": "R0801",  "x": 44.5, "y": 27.5, "rot": 180, "lock": "collab", "zone": "S08_UF2_BOOT",
         "note": "10k UF2 BOOT pull-up close to U0701.3"},
        {"ref": "R0703",  "x": 33.5, "y": 21.5, "rot": 180, "lock": "collab", "zone": "S07_MCU",
         "note": "10k SWDIO pull-up close to U0701.25"},

        # --- S07: USER LEDs (left visible strip) ---
        {"ref": "R0701",  "x": 28.0, "y": 25.4, "rot": 180, "lock": "collab", "zone": "S07_MCU",
         "note": "1k USER1 LED resistor close to U0701.17"},
        {"ref": "LED0701","x": 22.5, "y": 25.4, "rot": 0,   "lock": "collab", "zone": "S07_MCU",
         "note": "USER1 LED (KT-0805Y, yellow)"},
        {"ref": "R0702",  "x": 28.0, "y": 28.4, "rot": 180, "lock": "collab", "zone": "S07_MCU",
         "note": "1k USER2 LED resistor close to U0701.18"},
        {"ref": "LED0702","x": 22.5, "y": 28.4, "rot": 0,   "lock": "collab", "zone": "S07_MCU",
         "note": "USER2 LED (KT-0805Y, yellow)"},

        # --- S11: Onboard 1x4P SDI Debug Header (OSP-safe, Pin 1=3V3, 2=GND, 3=SWDIO, 4=SWCLK) ---
        {"ref": "J1101",  "x": 15.5, "y": 25.5, "rot": 90,  "lock": "collab", "zone": "S11_SDI",
         "note": "KH-2.54PH180-1X4P-L11.5 vertical debug header (clear of M1/M3/CN1001)"},
    ]

    # Validate completeness
    placed_refs = {p["ref"] for p in placements}
    expected_refs = set(m_map.keys())
    if placed_refs != expected_refs:
        missing = expected_refs - placed_refs
        extra = placed_refs - expected_refs
        raise SystemExit(f"Placement mismatch! missing={missing}, extra={extra}")

    # Compute world bboxes & pads
    info = {}
    for p in placements:
        ref = p["ref"]
        m = m_map[ref]
        info[ref] = {
            "spec": p,
            "body_bb": world_bbox(m, p["x"], p["y"], p["rot"], use_body=True),
            "pad_bb": world_bbox(m, p["x"], p["y"], p["rot"], use_body=False),
            "pads": world_pads(m, p["x"], p["y"], p["rot"]),
        }

    # 1. Check component body-to-body overlaps
    refs = sorted(info.keys())
    overlaps = []
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            ra, rb = refs[i], refs[j]
            ba, bb = info[ra]["body_bb"], info[rb]["body_bb"]
            if bbox_overlap(ba, bb, margin=0.0):
                overlaps.append((ra, rb, [round(v, 2) for v in ba], [round(v, 2) for v in bb]))

    # 2. Check pad-to-keepout violations (X in [3,85], Y in [0.508, 57.492], outside M3 R=5mm)
    ko_violations = []
    for ref in refs:
        for pad in info[ref]["pads"]:
            px, py = pad["x"], pad["y"]
            hw, hh = pad["w"] / 2.0, pad["h"] / 2.0
            if px - hw < 3.0 or px + hw > 85.0:
                ko_violations.append((ref, pad["num"], f"CardGuide X={px:.2f}±{hw:.2f}"))
            if py - hh < 0.508 or py + hh > 57.492:
                ko_violations.append((ref, pad["num"], f"Edge Keepout Y={py:.2f}±{hh:.2f}"))
            m3hit = check_m3_keepout(px, py)
            if m3hit:
                ko_violations.append((ref, pad["num"], f"M3 Keepout {m3hit}"))

    # 3. Check key proximity targets (F-01, F-02, F-04, N_ decoupling)
    dists = {
        "NT0201.2 -> U0201.5 (F-04 <=1.0? target short)": pad_to_pad_dist(info["NT0201"]["pads"], 2, info["U0201"]["pads"], 5),
        "NT0202.2 -> U0201.1 (F-04 <=1.0? target short)": pad_to_pad_dist(info["NT0202"]["pads"], 2, info["U0201"]["pads"], 1),
        "N_C0201.1 -> U0201.5": pad_to_pad_dist(info["N_C0201"]["pads"], 1, info["U0201"]["pads"], 5),
        "N_C0202.1 -> U0201.1": pad_to_pad_dist(info["N_C0202"]["pads"], 1, info["U0201"]["pads"], 1),
        "N_C0401.1 -> U0401.1 (F-01)": pad_to_pad_dist(info["N_C0401"]["pads"], 1, info["U0401"]["pads"], 1),
        "N_C0402.1 -> U0401.5": pad_to_pad_dist(info["N_C0402"]["pads"], 1, info["U0401"]["pads"], 5),
        "N_C0403.1 -> U0401.5": pad_to_pad_dist(info["N_C0403"]["pads"], 1, info["U0401"]["pads"], 5),
        "N_C0601.1 -> U0601.5 (USB_COM_VBUS)": pad_to_pad_dist(info["N_C0601"]["pads"], 1, info["U0601"]["pads"], 5),
        "NT0701.2 -> U0701.2 (3V3_MCU)": pad_to_pad_dist(info["NT0701"]["pads"], 2, info["U0701"]["pads"], 2),
        "N_C0701.1 -> NT0701.2 (100nF)": pad_to_pad_dist(info["N_C0701"]["pads"], 1, info["NT0701"]["pads"], 2),
        "R0901.2 -> U0701.27 (F-02 USB_DP)": pad_to_pad_dist(info["R0901"]["pads"], 2, info["U0701"]["pads"], 27),
        "U0601.3 -> J0501.A6 (USB_DP)": pad_to_pad_dist(info["U0601"]["pads"], 3, info["J0501"]["pads"], "A6"),
        "U0601.1 -> J0501.A7 (USB_DN)": pad_to_pad_dist(info["U0601"]["pads"], 1, info["J0501"]["pads"], "A7"),
        "U0601.4 -> U0701.27 (USB_DP)": pad_to_pad_dist(info["U0601"]["pads"], 4, info["U0701"]["pads"], 27),
        "U0601.6 -> U0701.26 (USB_DN)": pad_to_pad_dist(info["U0601"]["pads"], 6, info["U0701"]["pads"], 26),
        "CN1001.1 world": (info["CN1001"]["pads"][0]["x"], info["CN1001"]["pads"][0]["y"]),
    }

    print(f"Placements: {len(placements)}/{len(expected_refs)}")
    print(f"Body overlaps: {len(overlaps)}")
    for o in overlaps:
        print("  OVERLAP:", o)
    print(f"Keepout violations (pads): {len(ko_violations)}")
    for k in ko_violations:
        print("  KEEPOUT:", k)
    print("Key pad-to-pad distances (mm):")
    for k, v in dists.items():
        print(f"  {k}: {v}")

    # Write preplace_plan.json
    plan = {
        "schema_version": "2.0",
        "andon_gate": "G4",
        "project": ref_data["projectName"],
        "projectUuid": ref_data["projectUuid"],
        "pcbUuid": ref_data["pcbUuid"],
        "source_sheets_sha256": ref_data["source_sheets_sha256"],
        "mechanical": {
            "form_factor": "8858 v0.2",
            "width_mm": 88.0,
            "height_mm": 58.0,
            "corner_radius_mm": 4.0,
            "m3_mounting_holes": [
                {"name": "MH1", "x_mm": 6.0,  "y_mm": 6.0,  "drill_mm": 3.30},
                {"name": "MH2", "x_mm": 6.0,  "y_mm": 52.0, "drill_mm": 3.30},
                {"name": "MH3", "x_mm": 82.0, "y_mm": 6.0,  "drill_mm": 3.30},
                {"name": "MH4", "x_mm": 82.0, "y_mm": 52.0, "drill_mm": 3.30},
            ],
            "optical_markers_reserved": [
                {"id": "M1", "x_mm": 6.0,  "y_mm": 44.0},
                {"id": "M2", "x_mm": 82.0, "y_mm": 44.0},
                {"id": "M3", "x_mm": 6.0,  "y_mm": 14.0},
                {"id": "M4", "x_mm": 82.0, "y_mm": 14.0},
            ],
        },
        "validation": {
            "body_overlap_count": len(overlaps),
            "pad_keepout_violation_count": len(ko_violations),
            "key_distances_mm": dists,
        },
        "placements": placements,
    }
    OUT_PLAN.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PLAN}")


if __name__ == "__main__":
    main()
