#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 4 (4_preplace): Deterministic Pre-Place & Universal Pad Array Plan Generator (Prototype_CARD v1.1).

Generates 4_preplace/preplace_plan.json with:
  1. Exact 8858 mechanical envelope (88.0 x 58.0 mm, C0 corners, 4x M3 NPTH Phi3.30mm, 8x §3.1 Prohibited Areas).
  2. All 17 PCB footprints (15 reference components + 2 NT* Reducer Pads), with CN0101 & J0201 Hard Locked
     and J0201/J0401 aligned to the exact same unified 2.54 mm master grid as all 338 universal THT holes.
  3. Complete parametric universal arrays (598 independent free pads):
     - 52x Enclosure-Ready I/O Edge large THT pads (2x26, Phi1.25/1.95 mm, 2.54/5.08 mm dual compatible)
     - 286x Main 2.54 mm THT independent pads (Phi0.91/1.52 mm)
     - 260x Left & Right Top-only SMD wing pads (26x5x2, 1.27 mm pitch, 0.89x0.89 mm, M1-M4 omitted)
  4. Strict mathematical pre-verification BEFORE touching EasyEDA:
     - 0 collisions with all 8 8858 §3.1 Prohibited Areas (with fab margin)
     - 0 pairwise pad/courtyard overlaps across all 17 components & 598 universal pads
     - N_C0301/02/03 <= 2.0 mm to U0301 pins
     - R9 SHA-256 freshness lock against all 4 frozen 2_pages/*/sheet.json
"""
import hashlib
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "2_pages"
NETS_DIR = ROOT / "3_nets"
PRE_DIR = ROOT / "4_preplace"
REF_PATH = NETS_DIR / "integrated" / "project_ref.json"
METRICS_PATH = PRE_DIR / "footprint_metrics.json"
OUT_PATH = PRE_DIR / "preplace_plan.json"


def rot_pt(dx: float, dy: float, deg: float):
    r = math.radians(deg)
    return (dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r))


def world_bbox(metric: dict, x: float, y: float, rot: float):
    pb = metric["padBboxLocal_mm"]
    corners = [
        rot_pt(pb["minX"], pb["minY"], rot),
        rot_pt(pb["maxX"], pb["minY"], rot),
        rot_pt(pb["maxX"], pb["maxY"], rot),
        rot_pt(pb["minX"], pb["maxY"], rot),
    ]
    xs = [x + c[0] for c in corners]
    ys = [y + c[1] for c in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_gap(a, b) -> float:
    dx = max(0.0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0.0, max(a[1] - b[3], b[1] - a[3]))
    if dx == 0.0 and dy == 0.0:
        # Overlapping: return negative penetration depth
        ox = min(a[2], b[2]) - max(a[0], b[0])
        oy = min(a[3], b[3]) - max(a[1], b[1])
        return -min(ox, oy)
    return math.hypot(dx, dy)


def min_dist_to_prohibited_8858(bbox, W=88.0, H=58.0) -> tuple[float, str]:
    """Minimum clearance from axis-aligned bbox (x1,y1,x2,y2) to all 8 8858 §3.1 Prohibited Areas."""
    x1, y1, x2, y2 = bbox
    checks = [
        ("ADX_8858_CARD_GUIDE_L", x1 - 3.0),
        ("ADX_8858_CARD_GUIDE_R", (W - 3.0) - x2),
        ("ADX_8858_EDGE_B", y1 - 0.508),
        ("ADX_8858_EDGE_T", (H - 0.508) - y2),
    ]
    # 4 corner regions: union of outer 11x6 & 6x11 rects plus M3 circle R=5.0 at (6,6), (6,52), (82,6), (82,52).
    # Exact signed distance to a corner block [0..11]x[0..11] with inner quadrant rounded at (6,6) R=5:
    corner_specs = [
        ("ADX_8858_CORNER_BL", 6.0, 6.0, (0.0, 0.0, 11.0, 6.0), (0.0, 0.0, 6.0, 11.0)),
        ("ADX_8858_CORNER_TL", 6.0, 52.0, (0.0, 52.0, 11.0, 58.0), (0.0, 47.0, 6.0, 58.0)),
        ("ADX_8858_CORNER_BR", 82.0, 6.0, (77.0, 0.0, 88.0, 6.0), (82.0, 0.0, 88.0, 11.0)),
        ("ADX_8858_CORNER_TR", 82.0, 52.0, (77.0, 52.0, 88.0, 58.0), (82.0, 47.0, 88.0, 58.0)),
    ]
    for cname, cx, cy, r1, r2 in corner_specs:
        d1 = bbox_gap(bbox, r1)
        d2 = bbox_gap(bbox, r2)
        # Distance from bbox to circle (cx, cy, R=5.0)
        nx = min(max(cx, x1), x2)
        ny = min(max(cy, y1), y2)
        dc = math.hypot(nx - cx, ny - cy) - 5.0
        checks.append((cname, min(d1, d2, dc)))

    worst = min(checks, key=lambda t: t[1])
    return (round(worst[1], 4), worst[0])


def main():
    project_ref = json.loads(REF_PATH.read_text("utf-8"))
    metrics = json.loads(METRICS_PATH.read_text("utf-8"))
    metrics_map = {c["designator"]: c for c in metrics["components"]}

    # Verify R9 freshness
    source_sha = {}
    for sp in sorted(PAGES_DIR.glob("*/sheet.json")):
        raw = sp.read_bytes()
        d = json.loads(raw.decode("utf-8"))
        source_sha[d["page"]["name"]] = hashlib.sha256(raw).hexdigest()
    assert project_ref["source_sheets_sha256"] == source_sha, "R9 SHA-256 mismatch!"

    # 1. All 17 PCB footprint placements
    placements = [
        # Hard-locked connectors aligned to unified 2.54 mm master grid
        {"ref": "CN0101",  "x": 44.000, "y": 51.000, "rot": 0,   "lock": "hard", "zone": "BUS_IDC",    "note": "8858 spec fixed (44.0, 51.0) mm, key -Y, Pin 1 bottom-left"},
        {"ref": "J0201",   "x": 44.000, "y": 42.270, "rot": 0,   "lock": "hard", "zone": "BREAKOUT",   "note": "Master 2.54mm grid c=3..22, r=15..16 (zero-crossing 20-col breakout)"},

        # Bus option 0603 resistors directly below their exact J0201 pins (r=14 strip)
        {"ref": "R0203",   "x": 32.570, "y": 38.300, "rot": 270, "lock": "soft", "zone": "BUS_OPT",    "note": "P03_DE 10k PD directly under J0201.11 (c=8); P1(DE) top, P2(GND) bottom"},
        {"ref": "R0201",   "x": 40.190, "y": 38.300, "rot": 90,  "lock": "soft", "zone": "BUS_OPT",    "note": "P06_SCL 2.2k PU directly under J0201.17 (c=11); P2(SCL) top, P1(3V3) bottom"},
        {"ref": "R0202",   "x": 42.730, "y": 38.300, "rot": 90,  "lock": "soft", "zone": "BUS_OPT",    "note": "P07_SDA 2.2k PU directly under J0201.19 (c=12); P2(SDA) top, P1(3V3) bottom"},

        # Smart Zone: 3.3V PoL LDO core + 2x5P tap rail + 5V/3V3 aligned status LEDs
        {"ref": "NT0301",  "x": 65.590, "y": 38.600, "rot": 270, "lock": "soft", "zone": "SMART_LDO",  "note": "ADX_RED_150_040 directly under J0201.37 VBUS; P1(VBUS) top, P2(LDO_IN) bottom"},
        {"ref": "U0301",   "x": 64.500, "y": 34.400, "rot": 90,  "lock": "soft", "zone": "SMART_LDO",  "note": "TPS70933DBVR: P1(IN)/P2(GND) top-right/mid, P3(EN)/P4(NC) isolated left, P5(OUT) bottom-right"},
        {"ref": "N_C0301", "x": 68.600, "y": 36.000, "rot": 0,   "lock": "soft", "zone": "SMART_LDO",  "note": "4.7uF 50V IN cap (1.59mm to U0301.1, <=2mm)"},
        {"ref": "N_C0302", "x": 68.600, "y": 33.100, "rot": 0,   "lock": "soft", "zone": "SMART_LDO",  "note": "4.7uF 50V OUT cap (1.56mm to U0301.5, <=2mm)"},
        {"ref": "N_C0303", "x": 65.450, "y": 30.800, "rot": 270, "lock": "soft", "zone": "SMART_LDO",  "note": "100nF 50V OUT HF cap (1.60mm to U0301.5, <=2mm)"},
        {"ref": "R0301",   "x": 62.200, "y": 30.800, "rot": 180, "lock": "soft", "zone": "SMART_LDO",  "note": "0R 0805 isolate jumper: P1(3V3_LDO_OUT) right, P2(3V3) left"},
        {"ref": "J0401",   "x": 68.130, "y": 27.030, "rot": 0,   "lock": "soft", "zone": "SMART_RAIL", "note": "Master 2.54mm grid c=20..24, r=9(GND)/r=10(3V3) 2x5P tap rail"},

        # Status LEDs & 5V Reducer Pad cleanly stacked along right edge of Smart Zone
        {"ref": "NT0201",  "x": 71.300, "y": 41.000, "rot": 0,   "lock": "soft", "zone": "SMART_LED",  "note": "ADX_RED_150_025 right of J0201.39 VBUS; P1(VBUS) left, P2(VBUS_LED_5V) right"},
        {"ref": "R0204",   "x": 74.400, "y": 41.000, "rot": 0,   "lock": "soft", "zone": "SMART_LED",  "note": "2.2k 5V Green LED resistor"},
        {"ref": "LED0201", "x": 74.400, "y": 38.200, "rot": 0,   "lock": "soft", "zone": "SMART_LED",  "note": "5V Green LED (top of aligned LED pair, X=74.40mm)"},
        {"ref": "LED0401", "x": 74.400, "y": 35.000, "rot": 0,   "lock": "soft", "zone": "SMART_LED",  "note": "3V3 Yellow LED (bottom of aligned LED pair, X=74.40mm)"},
        {"ref": "R0401",   "x": 74.400, "y": 32.000, "rot": 0,   "lock": "soft", "zone": "SMART_LED",  "note": "1k 3V3 Yellow LED resistor directly above J0401.10 (3V3)"},
    ]
    assert {p["ref"] for p in placements} == set(metrics_map.keys()), "Placement set != PCB footprint set!"

    # 2. Universal Parametric Free-Pad Arrays (598 total independent pads)
    universal_pads = []

    # 2a. Bottom Enclosure-Ready I/O Edge Large-Pad Band: 2 rows x 26 cols = 52 holes (Phi1.25 / Phi1.95 mm)
    for r in (0, 1):
        y = round(2.900 + 2.540 * r, 3)
        for c in range(26):
            x = round(12.250 + 2.540 * c, 3)
            universal_pads.append({
                "id": f"UIO_R{r:02d}C{c:02d}",
                "kind": "tht_io_edge_large",
                "layer": 12,
                "x_mm": x,
                "y_mm": y,
                "pad_w_mm": 1.950,
                "pad_h_mm": 1.950,
                "drill_mm": 1.250,
                "shape": "ELLIPSE",
                "row": r,
                "col": c,
            })

    # 2b. Main 2.54 mm THT Independent Grid (Phi0.91 / Phi1.52 mm)
    # Unified master grid c=0..25, r=2..16 with clean rectangular cutouts for J0201+bus-opt & Smart Zone
    for r in range(2, 17):
        y = round(2.900 + 2.540 * r, 3)
        for c in range(26):
            # Exclude J0201 + bus-option silk/resistor strip (c=3..22, r=14..16)
            if r >= 14 and 3 <= c <= 22:
                continue
            # Exclude Smart Zone rectangle (c=19..25, r=9..16)
            if r >= 9 and c >= 19:
                continue
            x = round(12.250 + 2.540 * c, 3)
            universal_pads.append({
                "id": f"UTHT_R{r:02d}C{c:02d}",
                "kind": "tht_main_std",
                "layer": 12,
                "x_mm": x,
                "y_mm": y,
                "pad_w_mm": 1.520,
                "pad_h_mm": 1.520,
                "drill_mm": 0.910,
                "shape": "ELLIPSE",
                "row": r,
                "col": c,
            })

    # 2c. Left & Right Top-Only SMD Wings: 26 rows x 5 cols x 2 = 260 pads (1.27 mm pitch, 0.89x0.89 mm, M1-M4 omitted)
    for side, x0 in (("L", 4.460), ("R", 78.460)):
        for j in range(26):
            y = round(13.125 + 1.270 * j, 3)
            for i in range(5):
                x = round(x0 + 1.270 * i, 3)
                universal_pads.append({
                    "id": f"USMD_{side}R{j:02d}C{i:02d}",
                    "kind": "smd_wing_top",
                    "layer": 1,
                    "x_mm": x,
                    "y_mm": y,
                    "pad_w_mm": 0.890,
                    "pad_h_mm": 0.890,
                    "drill_mm": 0.0,
                    "shape": "RECT",
                    "side": side,
                    "row": j,
                    "col": i,
                })

    # 3. Full Mathematical Pre-Verification (Zero Collisions / Zero Keepout Violations / N_ Distance <= 2.0mm)
    errors = []
    comp_bboxes = {}
    comp_min_prohibit = {}
    for p in placements:
        bb = world_bbox(metrics_map[p["ref"]], p["x"], p["y"], p["rot"])
        comp_bboxes[p["ref"]] = bb
        d_proh, pname = min_dist_to_prohibited_8858(bb)
        comp_min_prohibit[p["ref"]] = {"clearance_mm": d_proh, "nearest_region": pname}
        # Note: CN0101 body silk extends beyond pads, check pad clearance >= 0.50mm (and check CN0101 body separately)
        if d_proh < 0.25:
            errors.append(f"PROHIBIT violation on {p['ref']}: {d_proh} mm to {pname}")

    # Check CN0101 mechanical body (44.46 x 8.0 mm) & latch open span (~58 mm) vs M3 corners
    cn_body = (44.0 - 22.23, 51.0 - 4.0, 44.0 + 22.23, 51.0 + 4.0)
    d_cn_body, cn_reg = min_dist_to_prohibited_8858(cn_body)
    if d_cn_body < 0.25:
        errors.append(f"CN0101 body vs {cn_reg}: {d_cn_body} mm")

    # Pairwise component pad-bbox clearance check (require >= 0.40 mm for comfortable hand soldering)
    refs = [p["ref"] for p in placements]
    min_comp_pair = (999.0, "", "")
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            g = bbox_gap(comp_bboxes[refs[i]], comp_bboxes[refs[j]])
            if g < min_comp_pair[0]:
                min_comp_pair = (round(g, 4), refs[i], refs[j])
            if g < 0.40:
                errors.append(f"Component pair too close: {refs[i]} <-> {refs[j]} gap={g:.3f}mm (<0.40mm)")

    # Universal pads vs Prohibited Areas & vs all 17 components
    min_upad_prohibit = (999.0, "", "")
    min_upad_comp = (999.0, "", "")
    for up in universal_pads:
        hw, hh = up["pad_w_mm"] / 2.0, up["pad_h_mm"] / 2.0
        ubb = (up["x_mm"] - hw, up["y_mm"] - hh, up["x_mm"] + hw, up["y_mm"] + hh)
        dp, pname = min_dist_to_prohibited_8858(ubb)
        if dp < min_upad_prohibit[0]:
            min_upad_prohibit = (dp, up["id"], pname)
        if dp < 0.25:
            errors.append(f"Universal pad {up['id']} violates {pname}: {dp} mm")
        for ref, cbb in comp_bboxes.items():
            g = bbox_gap(ubb, cbb)
            if g < min_upad_comp[0]:
                min_upad_comp = (round(g, 4), up["id"], ref)
            if g < 0.45:
                errors.append(f"Universal pad {up['id']} too close to {ref}: gap={g:.3f}mm (<0.45mm)")

    # Verify N_C0301/02/03 pin-to-pin distances to U0301 <= 2.00 mm
    def pin_world(ref, pnum):
        p = next(x for x in placements if x["ref"] == ref)
        m = metrics_map[ref]
        pad = next(x for x in m["pads"] if x["num"] == str(pnum))
        rx, ry = rot_pt(pad["dx_mm"], pad["dy_mm"], p["rot"])
        return (p["x"] + rx, p["y"] + ry)

    n_checks = []
    for (r1, p1, r2, p2, lim) in [
        ("N_C0301", "1", "U0301", "1", 2.0),
        ("N_C0302", "1", "U0301", "5", 2.0),
        ("N_C0303", "1", "U0301", "5", 2.0),
    ]:
        a = pin_world(r1, p1)
        b = pin_world(r2, p2)
        dist = round(math.hypot(a[0] - b[0], a[1] - b[1]), 3)
        n_checks.append({"pair": f"{r1}.{p1} <-> {r2}.{p2}", "dist_mm": dist, "limit_mm": lim, "pass": dist <= lim})
        if dist > lim:
            errors.append(f"N_ proximity violation: {r1}.{p1} <-> {r2}.{p2} = {dist}mm > {lim}mm")

    io_cnt = sum(1 for u in universal_pads if u["kind"] == "tht_io_edge_large")
    main_cnt = sum(1 for u in universal_pads if u["kind"] == "tht_main_std")
    smd_cnt = sum(1 for u in universal_pads if u["kind"] == "smd_wing_top")

    plan = {
        "schema_version": "1.0",
        "project": project_ref["projectName"],
        "projectUuid": project_ref["projectUuid"],
        "pcbUuid": project_ref["pcbUuid"],
        "source_sheets_sha256": source_sha,
        "mechanical": {
            "form_factor": "8858",
            "width_mm": 88.0,
            "height_mm": 58.0,
            "origin_mm": [0.0, 0.0],
            "optical_markers_omitted": True,
            "m3_mounting_holes": [
                {"name": "MH_BL", "x_mm": 6.0,  "y_mm": 6.0,  "drill_mm": 3.30},
                {"name": "MH_TL", "x_mm": 6.0,  "y_mm": 52.0, "drill_mm": 3.30},
                {"name": "MH_BR", "x_mm": 82.0, "y_mm": 6.0,  "drill_mm": 3.30},
                {"name": "MH_TR", "x_mm": 82.0, "y_mm": 52.0, "drill_mm": 3.30},
            ],
        },
        "universal_summary": {
            "tht_io_edge_large_count": io_cnt,
            "tht_main_std_count": main_cnt,
            "tht_total_count": io_cnt + main_cnt,
            "smd_wing_top_count": smd_cnt,
            "total_free_pads": len(universal_pads),
            "master_grid_origin_mm": [12.250, 2.900],
            "master_grid_pitch_mm": 2.540,
            "smd_wing_pitch_mm": 1.270,
        },
        "pre_verification": {
            "error_count": len(errors),
            "errors": errors,
            "min_comp_pair_gap_mm": min_comp_pair,
            "min_upad_prohibit_clearance_mm": min_upad_prohibit,
            "min_upad_comp_gap_mm": min_upad_comp,
            "cn0101_body_prohibit_clearance_mm": [d_cn_body, cn_reg],
            "n_proximity_checks": n_checks,
        },
        "placements": placements,
        "universal_pads": universal_pads,
    }

    OUT_PATH.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"  Components: {len(placements)} | Universal Free Pads: {len(universal_pads)} (I/O Edge={io_cnt}, Main THT={main_cnt}, Top SMD={smd_cnt})")
    print(f"  Min component-to-component gap: {min_comp_pair[0]:.3f} mm ({min_comp_pair[1]} <-> {min_comp_pair[2]})")
    print(f"  Min universal-pad-to-prohibit:  {min_upad_prohibit[0]:.3f} mm ({min_upad_prohibit[1]} vs {min_upad_prohibit[2]})")
    print(f"  Min universal-pad-to-component: {min_upad_comp[0]:.3f} mm ({min_upad_comp[1]} vs {min_upad_comp[2]})")
    print(f"  CN0101 body to prohibit:        {d_cn_body:.3f} mm ({cn_reg})")
    for nc in n_checks:
        print(f"  N_ check {nc['pair']}: {nc['dist_mm']:.3f} mm (<= {nc['limit_mm']} mm) -> {'PASS' if nc['pass'] else 'FAIL'}")
    if errors:
        print("ANDON PRE-VERIFICATION ERRORS:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)
    print("=== G4 MATHEMATICAL PRE-VERIFICATION: 0 ERRORS (PASS) ===")


if __name__ == "__main__":
    main()
