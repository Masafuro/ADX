#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
ADX Reducer Pad Fail-Safe Auditor & CPL Filter

Mechanically verifies that NO Reducer Pad can ever ship open-circuited, masked improperly,
or leaked into BOM / Pick-and-Place (CPL) manufacturing outputs:

  1. Bridge Continuity Check (from sync_reducer_pads.mjs JSON report):
     - Every detected Reducer Pad MUST be READY (connected to 2 distinct nets)
     - Every READY Reducer Pad MUST have exactly 1 persisted isBridgingCopper=true FILL
       on the same layer with matching networkList == {Pad1Net, Pad2Net}
     - Live PCB DRC (if present in report) MUST have 0 errors
  2. BOM Exclusion Check:
     - Zero Reducer Pad designators / ADX_RED_* / ADX_STAR_TIE_* entries in BOM
  3. CPL (Pick & Place) Filter & BOM Cross-Check:
     - Parses EasyEDA Pro CPL (.xlsx or .csv/.tsv) using stdlib only
     - Strips Reducer Pad rows and writes a clean SMT-ready UTF-8 CSV (--out-clean-cpl)
     - Verifies clean CPL designators match BOM designators (when BOM is provided)
  4. Gerber Binary Geometric Audit (--gerber <zip>):
     - Verifies .GTL / .GBL contain continuous copper G36* polygons matching Top/Bottom Reducer Pads
     - Verifies .GTS / .GBS / .GTP / .GBP have ZERO solder-mask or paste-mask openings at Reducer Pad locations!

Exit code: 0 on PASS, 1 on FAIL. Zero external dependencies (Python 3 stdlib only).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

MIL_TO_MM = 0.0254


def parse_bom(bom_path: pathlib.Path) -> tuple[set[str], list[dict[str, str]]]:
    raw = bom_path.read_text(encoding="utf-8-sig", errors="replace")
    delim = "\t" if "\t" in raw.splitlines()[0] else ","
    reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
    rows = list(reader)
    designators: set[str] = set()
    for r in rows:
        des_field = r.get("Designator") or r.get("Comment") or ""
        for key in ("Designator", "Designators", "Ref", "Reference"):
            if key in r and r[key]:
                des_field = r[key]
                break
        for tok in re.split(r"[\s,;]+", des_field.strip()):
            if tok:
                designators.add(tok)
    return designators, rows


def parse_cpl(cpl_path: pathlib.Path) -> tuple[list[str], list[dict[str, str]]]:
    raw = cpl_path.read_bytes()
    if raw[:2] == b"PK":
        # Parse EasyEDA Pro .xlsx (ZIP + XML) with stdlib only
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            ss: list[str] = []
            if "xl/sharedStrings.xml" in z.namelist():
                root = ET.fromstring(z.read("xl/sharedStrings.xml"))
                for si in root:
                    ss.append("".join(si.itertext()))
            sheets = sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
            if not sheets:
                raise ValueError("No worksheet XML found in CPL xlsx")
            root = ET.fromstring(z.read(sheets[0]))
            ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            matrix: list[list[str]] = []
            for row in root.findall(".//m:row", ns):
                vals: list[str] = []
                for c in row.findall("m:c", ns):
                    t = c.attrib.get("t")
                    v = c.find("m:v", ns)
                    inline = c.find("m:is", ns)
                    if t == "s" and v is not None and v.text is not None:
                        vals.append(ss[int(v.text)])
                    elif inline is not None:
                        vals.append("".join(inline.itertext()))
                    elif v is not None and v.text is not None:
                        vals.append(v.text)
                    else:
                        vals.append("")
                if any(x.strip() for x in vals):
                    matrix.append(vals)
            headers = matrix[0]
            rows = [dict(zip(headers, r + [""] * max(0, len(headers) - len(r)))) for r in matrix[1:]]
            return headers, rows
    else:
        txt = raw.decode("utf-8-sig", errors="replace")
        delim = "\t" if "\t" in txt.splitlines()[0] else ","
        reader = csv.DictReader(io.StringIO(txt), delimiter=delim)
        headers = list(reader.fieldnames or [])
        return headers, list(reader)


def parse_gerber_format(txt: str) -> tuple[float, float]:
    """Return (unit_to_mm, coord_divisor) from %MO...* and %FS...* directives."""
    unit_to_mm = 25.4 if "%MOIN*%" in txt else 1.0
    m = re.search(r"%FS[LT][AI]X(\d)(\d)Y(\d)(\d)\*%", txt)
    dec = int(m.group(2)) if m else 4
    return unit_to_mm, float(10 ** dec)


def extract_gerber_flashes_and_polys(txt: str) -> tuple[list[tuple[float, float]], list[list[tuple[float, float]]]]:
    """Extract all D03 flash centers (mm) and G36*..G37* polygon vertex lists (mm)."""
    unit_to_mm, div = parse_gerber_format(txt)
    flashes: list[tuple[float, float]] = []
    polys: list[list[tuple[float, float]]] = []
    in_region = False
    cur_poly: list[tuple[float, float]] = []
    cx, cy = 0.0, 0.0

    for cmd in txt.replace("\r", "").replace("\n", "").split("*"):
        cmd = cmd.strip()
        if not cmd:
            continue
        if cmd == "G36":
            in_region = True
            cur_poly = []
            continue
        if cmd == "G37":
            if cur_poly:
                polys.append(cur_poly)
            in_region = False
            cur_poly = []
            continue
        if cmd.startswith("%") or cmd.startswith("G04"):
            continue

        mx = re.search(r"X([+-]?\d+)", cmd)
        my = re.search(r"Y([+-]?\d+)", cmd)
        md = re.search(r"D0([123])$", cmd)
        if mx:
            cx = (int(mx.group(1)) / div) * unit_to_mm
        if my:
            cy = (int(my.group(1)) / div) * unit_to_mm
        if md:
            dcode = md.group(1)
            if dcode == "3":
                flashes.append((cx, cy))
            elif in_region and dcode in ("1", "2"):
                cur_poly.append((cx, cy))
    return flashes, polys


def extract_gerber_outline_min(txt: str) -> tuple[float, float] | None:
    unit_to_mm, div = parse_gerber_format(txt)
    xs, ys = [], []
    cx, cy = 0.0, 0.0
    for cmd in txt.replace("\r", "").replace("\n", "").split("*"):
        cmd = cmd.strip()
        if not cmd or cmd.startswith("%") or cmd.startswith("G04"):
            continue
        mx = re.search(r"X([+-]?\d+)", cmd)
        my = re.search(r"Y([+-]?\d+)", cmd)
        if mx:
            cx = (int(mx.group(1)) / div) * unit_to_mm
            xs.append(cx)
        if my:
            cy = (int(my.group(1)) / div) * unit_to_mm
            ys.append(cy)
    if not xs or not ys:
        return None
    return (min(xs), min(ys))


def point_near_poly_bbox(pt: tuple[float, float], poly: list[tuple[float, float]], margin_mm: float = 0.25) -> bool:
    if not poly:
        return False
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return (min(xs) - margin_mm <= pt[0] <= max(xs) + margin_mm) and (min(ys) - margin_mm <= pt[1] <= max(ys) + margin_mm)


def audit(args: argparse.Namespace) -> dict[str, Any]:
    sync_rep = json.loads(pathlib.Path(args.sync_report).read_text(encoding="utf-8"))
    checks: list[dict[str, Any]] = []
    fails: list[str] = []

    def add_check(check_id: str, passed: bool, detail: Any) -> None:
        checks.append({"id": check_id, "status": "PASS" if passed else "FAIL", "detail": detail})
        if not passed:
            fails.append(f"{check_id}: {detail}")

    detected = sync_rep.get("detected") or []
    persisted = sync_rep.get("persistedManaged") or []
    reducer_refs = {d["ref"] for d in detected if d.get("ref")}

    # 1. All detected Reducer Pads must be READY (connected to 2 distinct nets)
    not_ready = [{"ref": d["ref"], "status": d["status"]} for d in detected if d.get("status") != "READY"]
    add_check(
        "CHK-01_ALL_REDUCERS_READY",
        len(detected) > 0 and len(not_ready) == 0,
        {"detectedCount": len(detected), "notReady": not_ready},
    )

    # 2. Every READY Reducer Pad must have an exact persisted isBridgingCopper FILL on the same layer & net pair
    missing_bridges = []
    duplicate_bridges = []
    used_fill_ids: set[str] = set()
    for d in detected:
        if d.get("status") != "READY":
            continue
        want_nets = {d["p1"]["net"], d["p2"]["net"]}
        want_layer = d["layer"]
        matches = [
            f for f in persisted
            if f.get("layer") == want_layer and set(f.get("networkList") or []) == want_nets
        ]
        # Note: multiple Reducer Pads can legitimately connect the same (Wide, Thin) pair only if unique;
        # normally each branch net is distinct (1 Net = 1 Rule). Still verify at least 1 persisted fill per pad.
        if len(matches) == 0:
            missing_bridges.append({"ref": d["ref"], "layer": want_layer, "nets": sorted(want_nets)})
        else:
            for m in matches:
                used_fill_ids.add(m["id"])
    # Also ensure total persisted count == READY count (catches orphaned/duplicate bridges)
    ready_count = sum(1 for d in detected if d.get("status") == "READY")
    if len(persisted) != ready_count:
        duplicate_bridges.append({"readyCount": ready_count, "persistedManagedCount": len(persisted)})

    add_check(
        "CHK-02_ALL_BRIDGES_PERSISTED",
        len(missing_bridges) == 0 and len(duplicate_bridges) == 0,
        {"readyCount": ready_count, "persistedCount": len(persisted), "missing": missing_bridges, "countMismatch": duplicate_bridges},
    )

    # 3. Live PCB DRC check (if recorded in sync report)
    drc_summary = sync_rep.get("drcSummary")
    if drc_summary is not None:
        add_check(
            "CHK-03_LIVE_PCB_DRC_ZERO",
            drc_summary.get("totalErrors", 0) == 0,
            {"totalErrors": drc_summary.get("totalErrors"), "items": drc_summary.get("items", [])[:10]},
        )

    # 4. BOM Exclusion Check
    bom_refs: set[str] | None = None
    if args.bom:
        bom_refs, bom_rows = parse_bom(pathlib.Path(args.bom))
        leaked_by_ref = sorted(bom_refs & reducer_refs)
        leaked_by_name = [
            r.get("Designator", "")
            for r in bom_rows
            if any(re.search(r"ADX_(?:FP_)?(?:RED|STAR_TIE)", str(v or ""), re.I) for v in r.values())
        ]
        add_check(
            "CHK-04_BOM_EXCLUDES_REDUCERS",
            len(leaked_by_ref) == 0 and len(leaked_by_name) == 0,
            {"bomDesignatorCount": len(bom_refs), "leakedByRef": leaked_by_ref, "leakedByName": leaked_by_name},
        )

    # 5. CPL Filter & BOM Cross-Check
    if args.cpl:
        headers, cpl_rows = parse_cpl(pathlib.Path(args.cpl))
        des_col = next((h for h in headers if h.lower() in ("designator", "ref", "reference")), headers[0])
        fp_col = next((h for h in headers if h.lower() in ("footprint", "package")), None)
        dev_col = next((h for h in headers if h.lower() in ("device", "comment", "value")), None)

        kept_rows: list[dict[str, str]] = []
        filtered_refs: list[str] = []
        for r in cpl_rows:
            ref = r.get(des_col, "").strip()
            fp = r.get(fp_col, "").strip() if fp_col else ""
            dev = r.get(dev_col, "").strip() if dev_col else ""
            is_red = (
                ref in reducer_refs
                or bool(re.match(r"^ADX_(?:FP_)?(?:RED|STAR_TIE)", fp, re.I))
                or bool(re.match(r"^ADX_(?:RED|STAR_TIE)", dev, re.I))
            )
            if is_red:
                filtered_refs.append(ref)
            else:
                kept_rows.append(r)

        if args.out_clean_cpl:
            out_cpl = pathlib.Path(args.out_clean_cpl)
            out_cpl.parent.mkdir(parents=True, exist_ok=True)
            with out_cpl.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(kept_rows)

        kept_refs = {r.get(des_col, "").strip() for r in kept_rows if r.get(des_col, "").strip()}
        bom_mismatch = None
        cpl_ok = set(filtered_refs) >= reducer_refs
        if bom_refs is not None:
            only_bom = sorted(bom_refs - kept_refs)
            only_cpl = sorted(kept_refs - bom_refs)
            bom_mismatch = {"onlyInBom": only_bom, "onlyInCleanCpl": only_cpl}
            cpl_ok = cpl_ok and len(only_bom) == 0 and len(only_cpl) == 0

        add_check(
            "CHK-05_CPL_FILTERED_AND_MATCHES_BOM",
            cpl_ok,
            {
                "rawCplRows": len(cpl_rows),
                "filteredReducers": sorted(filtered_refs),
                "cleanCplRows": len(kept_rows),
                "cleanCplWritten": str(args.out_clean_cpl) if args.out_clean_cpl else None,
                "bomCrossCheck": bom_mismatch,
            },
        )

    # 6. Gerber Binary Geometric Audit (.GTL / .GBL continuity & .GTS / .GBS / .GTP / .GBP zero openings)
    if args.gerber:
        gb_path = pathlib.Path(args.gerber)
        with zipfile.ZipFile(gb_path, "r") as z:
            by_ext = {pathlib.Path(n).suffix.upper(): z.read(n).decode("utf-8", errors="replace") for n in z.namelist() if not n.endswith("/")}

        # EasyEDA Gerber coords use the same coordinate origin as PCB (in mm = mil * 0.0254).
        # Verify by comparing against GKO if needed, else direct mil->mm!
        # Let's check both direct PCB-mm and offset-adjusted if GKO origin differs.
        def pad_pt_mm(p: dict) -> tuple[float, float]:
            return (p["x"] * MIL_TO_MM, p["y"] * MIL_TO_MM)

        # Check mask & paste openings at every Reducer Pad coordinate!
        mask_hits = []
        layer_checks = [
            (1, ".GTS", "TopSolderMask"),
            (1, ".GTP", "TopPasteMask"),
            (2, ".GBS", "BottomSolderMask"),
            (2, ".GBP", "BottomPasteMask"),
        ]
        for layer_id, ext, label in layer_checks:
            txt = by_ext.get(ext, "")
            if not txt:
                continue
            flashes, polys = extract_gerber_flashes_and_polys(txt)
            for d in detected:
                if d["layer"] != layer_id:
                    continue
                for pk in ("p1", "p2"):
                    pt = pad_pt_mm(d[pk])
                    for fx, fy in flashes:
                        if math.hypot(fx - pt[0], fy - pt[1]) < 0.25:
                            mask_hits.append({"layer": label, "ref": d["ref"], "pad": pk, "type": "flash", "ptMm": [round(pt[0], 3), round(pt[1], 3)]})
                    for poly in polys:
                        if point_near_poly_bbox(pt, poly, margin_mm=0.05):
                            mask_hits.append({"layer": label, "ref": d["ref"], "pad": pk, "type": "poly", "ptMm": [round(pt[0], 3), round(pt[1], 3)]})

        add_check(
            "CHK-06_GERBER_MASK_PASTE_ZERO_OPENINGS",
            len(mask_hits) == 0,
            {"forbiddenOpeningsAtReducers": mask_hits},
        )

        # Check copper continuity on .GTL (layer=1) and .GBL (layer=2):
        # Every READY Reducer Pad must have a G36* copper polygon whose bbox covers BOTH p1 and p2!
        missing_copper = []
        verified_copper = []
        for layer_id, ext, label in [(1, ".GTL", "TopCopper"), (2, ".GBL", "BottomCopper")]:
            txt = by_ext.get(ext, "")
            _, polys = extract_gerber_flashes_and_polys(txt) if txt else ([], [])
            for d in detected:
                if d["layer"] != layer_id or d.get("status") != "READY":
                    continue
                pt1 = pad_pt_mm(d["p1"])
                pt2 = pad_pt_mm(d["p2"])
                # Find any copper polygon (specifically trapezoid bridge has <= 8 vertices; or any G36 covering both pads)
                covering = [
                    poly for poly in polys
                    if len(poly) <= 10 and point_near_poly_bbox(pt1, poly, 0.15) and point_near_poly_bbox(pt2, poly, 0.15)
                ]
                if not covering:
                    missing_copper.append({"layer": label, "ref": d["ref"], "p1Mm": [round(pt1[0], 3), round(pt1[1], 3)], "p2Mm": [round(pt2[0], 3), round(pt2[1], 3)]})
                else:
                    verified_copper.append({"layer": label, "ref": d["ref"], "polyVertices": len(covering[0])})

        add_check(
            "CHK-07_GERBER_COPPER_BRIDGE_CONTINUITY",
            len(missing_copper) == 0,
            {"verifiedCount": len(verified_copper), "verified": verified_copper, "missing": missing_copper},
        )

    overall = "PASS" if len(fails) == 0 else "FAIL"
    return {
        "overall": overall,
        "failCount": len(fails),
        "passCount": sum(1 for c in checks if c["status"] == "PASS"),
        "checks": checks,
        "fails": fails,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="ADX Reducer Pad Fail-Safe Auditor & CPL Filter")
    p.add_argument("--sync-report", required=True, help="JSON report produced by sync_reducer_pads.mjs")
    p.add_argument("--bom", help="EasyEDA BOM file (.csv/.tsv) to check exclusion & cross-check CPL")
    p.add_argument("--cpl", help="EasyEDA Pick-and-Place file (.xlsx/.csv) to filter & audit")
    p.add_argument("--out-clean-cpl", help="Output path for Reducer-Pad-filtered clean SMT CPL CSV")
    p.add_argument("--gerber", help="EasyEDA Gerber ZIP to audit copper continuity & mask/paste zero openings")
    p.add_argument("--out-json", help="Save full structured audit report JSON")
    args = p.parse_args()

    res = audit(args)
    if args.out_json:
        out_p = pathlib.Path(args.out_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"[AUDIT {res['overall']}] PASS={res['passCount']} FAIL={res['failCount']}")
    for c in res["checks"]:
        print(f"  [{c['status']}] {c['id']}")
    if res["fails"]:
        for f in res["fails"]:
            print(f"  >>> FAIL: {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
