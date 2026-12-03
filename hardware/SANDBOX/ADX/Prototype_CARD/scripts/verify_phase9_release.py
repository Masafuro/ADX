#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Gate 9 (9_release) — Step 9.2: Quantitative Manufacturing Binary Verifier & Real Gerber Renderer

1. Deterministically parses ALL manufacturing binaries inside ADX_Prototype_CARD_v1_gerber.zip:
   (.GTL/.GBL/.GTS/.GBS/.GTO/.GBO/.GKO/.GTP/.DRL), EasyEDA PCB BOM (0 data rows for Bare PCB),
   Reference BOM (15 real parts / 12 unique LCSC), G7 copper lock SHA-256, G9 live DRC 0,
   Reducer Pad audit, and R9 SHA-256 freshness across all 4 sheet.json files -> 9_release/pcb_rules_verification.json
2. Renders high-DPI realistic Classic Green Soldermask x ENIG Gold Pads x Crisp White Silkscreen PNGs
   DIRECTLY from the Gerber/Drill ZIP binaries:
   - 9_release/gerber_top_render.png
   - 9_release/gerber_bottom_render.png (physically flipped Bottom view!)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import pathlib
import re
import zipfile
from collections import Counter
from typing import Any

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
S9 = ROOT / "9_release"
MFG = S9 / "manufacturing"

GERBER_ZIP = MFG / "ADX_Prototype_CARD_v1_gerber.zip"
BOM_PCB = MFG / "ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv"
BOM_REF_MFG = MFG / "ADX_Prototype_CARD_v1_reference_bom.csv"
BOM_REF_3NETS = ROOT / "3_nets/reference_bom.csv"
G7_VER = ROOT / "7_total_finish/copper_verification.json"
G9_DRC = S9 / "pcb_drc_report.json"
G9_RED = S9 / "reducer_pad_audit.json"


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse_gerber_fmt(txt: str) -> tuple[float, float]:
    u = 25.4 if "%MOIN*%" in txt else 1.0
    m = re.search(r"%FS[LT][AI]X(\d)(\d)Y(\d)(\d)\*%", txt)
    dec = int(m.group(2)) if m else 5
    return u, float(10 ** dec)


def parse_gerber_primitives(txt: str) -> dict[str, Any]:
    u, div = parse_gerber_fmt(txt)
    aps: dict[str, tuple[str, list[float]]] = {}
    for m in re.finditer(r"%ADD(\d+)([A-Za-z_][A-Za-z0-9_]*)(?:,([^%*]+))?\*%", txt):
        code = "D" + m.group(1)
        shape = m.group(2)
        params = [float(x) * u for x in (m.group(3) or "").split("X") if x]
        aps[code] = (shape, params)

    cur_ap = "D10"
    in_reg = False
    cx = cy = 0.0
    cur_poly: list[tuple[float, float]] = []
    strokes: list[tuple[float, float, float, float, float]] = []
    flashes: list[tuple[float, float, str, list[float]]] = []
    polys: list[list[tuple[float, float]]] = []
    min_stroke_w = 999.0

    for raw in txt.replace("\r", "").replace("\n", "").split("*"):
        cmd = raw.strip()
        if not cmd or cmd.startswith("%") or cmd.startswith("G04"):
            continue
        if cmd == "G36":
            in_reg = True
            cur_poly = []
            continue
        if cmd == "G37":
            if len(cur_poly) >= 3:
                polys.append(cur_poly)
            in_reg = False
            cur_poly = []
            continue
        ma = re.match(r"^(?:G54)?(D\d{2,})$", cmd)
        if ma and ma.group(1) not in ("D01", "D02", "D03"):
            cur_ap = ma.group(1)
            continue

        mx = re.search(r"X([+-]?\d+)", cmd)
        my = re.search(r"Y([+-]?\d+)", cmd)
        md = re.search(r"D0([123])$", cmd)
        nx = (int(mx.group(1)) / div) * u if mx else cx
        ny = (int(my.group(1)) / div) * u if my else cy
        if md:
            d = md.group(1)
            shape, params = aps.get(cur_ap, ("C", [0.15]))
            w = params[0] if params else 0.15
            if in_reg:
                if d == "2":
                    if len(cur_poly) >= 3:
                        polys.append(cur_poly)
                    cur_poly = [(nx, ny)]
                elif d == "1":
                    cur_poly.append((nx, ny))
            else:
                if d == "1":
                    strokes.append((cx, cy, nx, ny, w))
                    if w > 0:
                        min_stroke_w = min(min_stroke_w, w)
                elif d == "3":
                    flashes.append((nx, ny, shape, params))
        cx, cy = nx, ny

    return {"aps": aps, "strokes": strokes, "flashes": flashes, "polys": polys, "min_stroke_w": min_stroke_w}


def parse_excellon_drl(txt: str) -> list[tuple[float, float, float]]:
    unit_to_mm = 25.4 if "INCH" in txt.upper() else 1.0
    tools: dict[str, float] = {}
    cur_t = None
    holes: list[tuple[float, float, float]] = []
    for line in txt.splitlines():
        s = line.strip()
        if not s or s.startswith(";"):
            continue
        mt = re.match(r"^(T\d+)C([0-9.]+)", s)
        if mt:
            tools[mt.group(1)] = float(mt.group(2)) * unit_to_mm
            continue
        ms = re.match(r"^(T\d+)$", s)
        if ms:
            cur_t = ms.group(1)
            continue
        mc = re.match(r"^X([+-]?[0-9.]+)Y([+-]?[0-9.]+)", s)
        if mc and cur_t in tools:
            x_s, y_s = mc.group(1), mc.group(2)
            x = float(x_s) * unit_to_mm if "." in x_s else (int(x_s) / 1000.0) * unit_to_mm
            y = float(y_s) * unit_to_mm if "." in y_s else (int(y_s) / 1000.0) * unit_to_mm
            holes.append((x, y, tools[cur_t]))
    return holes


def parse_bom_rows(path: pathlib.Path) -> tuple[list[dict[str, str]], set[str]]:
    txt = path.read_text(encoding="utf-8-sig", errors="replace")
    lines = [l for l in txt.splitlines() if l.strip()]
    if not lines:
        return [], set()
    delim = "\t" if "\t" in lines[0] else ","
    rows = list(csv.DictReader(io.StringIO("\n".join(lines)), delimiter=delim))
    refs: set[str] = set()
    for row in rows:
        df = row.get("Designator") or row.get("Designators") or ""
        for tok in re.split(r"[\s,;]+", df.strip()):
            if tok:
                refs.add(tok)
    return rows, refs


def mask_flash_half_extents(shape: str, params: list[float]) -> tuple[float, float]:
    if shape == "C" and params:
        r = params[0] / 2.0
        return r, r
    if shape == "RoundRect" and len(params) >= 5:
        d = params[0]
        hx = max(abs(params[1]), abs(params[3])) + d / 2.0
        hy = max(abs(params[2]), abs(params[4])) + d / 2.0
        return hx, hy
    if shape in ("R", "O") and len(params) >= 2:
        return params[0] / 2.0, params[1] / 2.0
    r = (params[0] if params else 0.6) / 2.0
    return r, r


def count_silk_on_mask(silk_p: dict[str, Any], mask_p: dict[str, Any]) -> int:
    """Count silkscreen stroke endpoints/midpoints falling strictly inside a solder-mask flash opening."""
    mask_boxes: list[tuple[float, float, float, float]] = []
    for fx, fy, shape, params in mask_p["flashes"]:
        hx, hy = mask_flash_half_extents(shape, params)
        mask_boxes.append((fx - hx, fy - hy, fx + hx, fy + hy))
    hits = 0
    for x1, y1, x2, y2, _ in silk_p["strokes"]:
        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        hit = False
        for px, py in ((x1, y1), (mx, my), (x2, y2)):
            for bx1, by1, bx2, by2 in mask_boxes:
                if bx1 <= px <= bx2 and by1 <= py <= by2:
                    hit = True
                    break
            if hit:
                break
        if hit:
            hits += 1
    return hits


def render_gerber_side(
    out_path: pathlib.Path,
    gko_p: dict[str, Any],
    cu_p: dict[str, Any],
    mask_p: dict[str, Any],
    silk_p: dict[str, Any],
    drills_pth: list[tuple[float, float, float]],
    drills_npth: list[tuple[float, float, float]],
    drills_via: list[tuple[float, float, float]],
    flip_x: bool = False,
) -> None:
    scale = 24  # 24 px/mm -> 88x58mm = 2112x1392 px
    pad_mm = 3.0
    W = int((88.0 + 2 * pad_mm) * scale)
    H = int((58.0 + 2 * pad_mm) * scale)

    def pt(x_mm: float, y_mm: float) -> tuple[float, float]:
        xx = (88.0 - x_mm) if flip_x else x_mm
        return ((xx + pad_mm) * scale, (58.0 - y_mm + pad_mm) * scale)

    img = Image.new("RGB", (W, H), (18, 22, 26))
    draw = ImageDraw.Draw(img)

    # 1. Board substrate (88x58 rectangular C0 board in deep soldermask green)
    draw.rectangle([pt(0.0, 58.0)[0], pt(0.0, 58.0)[1], pt(88.0, 0.0)[0], pt(88.0, 0.0)[1]] if not flip_x else
                   [pt(88.0, 58.0)[0], pt(88.0, 58.0)[1], pt(0.0, 0.0)[0], pt(0.0, 0.0)[1]],
                   fill=(16, 78, 42))

    # 2. Copper under soldermask (emerald green)
    CU_GREEN = (24, 110, 58)
    for poly in cu_p["polys"]:
        if len(poly) >= 3:
            draw.polygon([pt(x, y) for x, y in poly], fill=CU_GREEN)
    for x1, y1, x2, y2, w in cu_p["strokes"]:
        p1, p2 = pt(x1, y1), pt(x2, y2)
        pw = max(1, int(round(w * scale)))
        draw.line([p1, p2], fill=CU_GREEN, width=pw)
        r = pw / 2.0
        if r >= 1.5:
            draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=CU_GREEN)
            draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=CU_GREEN)

    # 3. Exposed ENIG Gold Pads (.GTS / .GBS)
    PAD_GOLD = (218, 188, 108)
    for poly in mask_p["polys"]:
        if len(poly) >= 3:
            draw.polygon([pt(x, y) for x, y in poly], fill=PAD_GOLD)
    for x, y, shape, params in mask_p["flashes"]:
        px, py = pt(x, y)
        if shape == "C" and params:
            r = params[0] * scale / 2.0
            draw.ellipse([px - r, py - r, px + r, py + r], fill=PAD_GOLD)
        elif shape in ("R", "O", "RoundRect"):
            hx, hy = mask_flash_half_extents(shape, params)
            rw, rh = hx * scale, hy * scale
            draw.rectangle([px - rw, py - rh, px + rw, py + rh], fill=PAD_GOLD)
        else:
            r = (params[0] if params else 0.6) * scale / 2.0
            draw.ellipse([px - r, py - r, px + r, py + r], fill=PAD_GOLD)
    for x1, y1, x2, y2, w in mask_p["strokes"]:
        p1, p2 = pt(x1, y1), pt(x2, y2)
        pw = max(2, int(round(w * scale)))
        draw.line([p1, p2], fill=PAD_GOLD, width=pw)
        r = pw / 2.0
        draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=PAD_GOLD)
        draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=PAD_GOLD)

    # 4. Vias (tented), PTH holes, NPTH M3 holes
    for x, y, dia in drills_via:
        px, py = pt(x, y)
        r_ring = 0.30 * scale
        r_hole = (dia / 2.0) * scale
        draw.ellipse([px - r_ring, py - r_ring, px + r_ring, py + r_ring], fill=(14, 62, 34))
        draw.ellipse([px - r_hole, py - r_hole, px + r_hole, py + r_hole], fill=(10, 22, 16))
    for x, y, dia in drills_pth:
        px, py = pt(x, y)
        r_hole = (dia / 2.0) * scale
        draw.ellipse([px - r_hole, py - r_hole, px + r_hole, py + r_hole], fill=(18, 22, 26))
    for x, y, dia in drills_npth:
        px, py = pt(x, y)
        r_hole = (dia / 2.0) * scale
        draw.ellipse([px - r_hole, py - r_hole, px + r_hole, py + r_hole], fill=(18, 22, 26), outline=(145, 145, 135), width=2)

    # 5. Crisp White Silkscreen (.GTO / .GBO)
    WHITE = (244, 246, 242)
    for poly in silk_p["polys"]:
        if len(poly) >= 3:
            draw.polygon([pt(x, y) for x, y in poly], fill=WHITE)
    for x1, y1, x2, y2, w in silk_p["strokes"]:
        p1, p2 = pt(x1, y1), pt(x2, y2)
        pw = max(2, int(round(w * scale)))
        draw.line([p1, p2], fill=WHITE, width=pw)
        r = pw / 2.0
        if r >= 1.2:
            draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=WHITE)
            draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=WHITE)
    for x, y, shape, params in silk_p["flashes"]:
        px, py = pt(x, y)
        r = max(1.5, (params[0] if params else 0.15) * scale / 2.0)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)

    # 6. Board Outline crisp edge
    for x1, y1, x2, y2, _ in gko_p["strokes"]:
        draw.line([pt(x1, y1), pt(x2, y2)], fill=(120, 175, 135), width=2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main() -> None:
    g7_ver = json.loads(G7_VER.read_text(encoding="utf-8"))
    g9_drc = json.loads(G9_DRC.read_text(encoding="utf-8"))
    g9_red = json.loads(G9_RED.read_text(encoding="utf-8"))

    with zipfile.ZipFile(GERBER_ZIP) as z:
        names = z.namelist()
        by_name = {n: z.read(n).decode("utf-8", errors="replace") for n in names if not n.endswith("/")}
        by_ext = {pathlib.Path(n).suffix.upper(): txt for n, txt in by_name.items() if pathlib.Path(n).suffix.upper() != ".DRL"}

    gko = parse_gerber_primitives(by_ext[".GKO"])
    gtl = parse_gerber_primitives(by_ext[".GTL"])
    gbl = parse_gerber_primitives(by_ext[".GBL"])
    gts = parse_gerber_primitives(by_ext[".GTS"])
    gbs = parse_gerber_primitives(by_ext[".GBS"])
    gto = parse_gerber_primitives(by_ext[".GTO"])
    gbo = parse_gerber_primitives(by_ext[".GBO"])

    drl_pth = parse_excellon_drl(by_name.get("Drill_PTH_Through.DRL", ""))
    drl_npth = parse_excellon_drl(by_name.get("Drill_NPTH_Through.DRL", ""))
    drl_via = parse_excellon_drl(by_name.get("Drill_PTH_Through_Via.DRL", ""))

    # 1. Board outline bounds
    gko_xs = [x for s in gko["strokes"] for x in (s[0], s[2])]
    gko_ys = [y for s in gko["strokes"] for y in (s[1], s[3])]
    gko_bounds = {
        "minX_mm": round(min(gko_xs), 4),
        "maxX_mm": round(max(gko_xs), 4),
        "minY_mm": round(min(gko_ys), 4),
        "maxY_mm": round(max(gko_ys), 4),
        "width_mm": round(max(gko_xs) - min(gko_xs), 4),
        "height_mm": round(max(gko_ys) - min(gko_ys), 4),
    }

    # 2. Drills & micro-drill exclusion & M3 NPTH & PTH breakdown
    all_drills = drl_pth + drl_via + drl_npth
    min_via_drill = min((d[2] for d in drl_via), default=0.0)
    micro_drills = [d for d in all_drills if d[2] < 0.299]
    m3_holes = sorted([(round(x, 3), round(y, 3), round(d, 3)) for x, y, d in drl_npth if d >= 3.0])
    pth_hist = dict(sorted(Counter(round(d[2], 3) for d in drl_pth).items()))

    # 3. Bottom via tenting (.GBS openings at via centers)
    tented_vias = 0
    untented_vias = []
    for vx, vy, _ in drl_via:
        opened = any(math.hypot(fx - vx, fy - vy) < 0.35 for fx, fy, _, _ in gbs["flashes"])
        if not opened:
            for poly in gbs["polys"]:
                xs = [p[0] for p in poly]
                ys = [p[1] for p in poly]
                if min(xs) <= vx <= max(xs) and min(ys) <= vy <= max(ys):
                    opened = True
                    break
        if opened:
            untented_vias.append([round(vx, 3), round(vy, 3)])
        else:
            tented_vias += 1

    # 4. Silkscreen vs Solder Mask openings check
    top_silk_on_mask = count_silk_on_mask(gto, gts)
    bot_silk_on_mask = count_silk_on_mask(gbo, gbs)

    # 5. Bare PCB BOM (0 rows) & Reference BOM (15 real parts / 12 unique LCSC / 0 NT*)
    pcb_bom_rows, pcb_bom_refs = parse_bom_rows(BOM_PCB)
    ref_bom_rows, ref_bom_refs = parse_bom_rows(BOM_REF_MFG)
    ref_bom_sha_match = sha256_file(BOM_REF_MFG) == sha256_file(BOM_REF_3NETS)
    nt_leaks_pcb = [r for r in pcb_bom_refs if r.startswith("NT")]
    nt_leaks_ref = [r for r in ref_bom_refs if r.startswith("NT")]

    # 6. R9 SHA-256 freshness across all 4 pages
    r9_ref = g7_ver.get("source_sheets_sha256", {})
    r9_live = {}
    r9_stale = []
    for p in sorted((ROOT / "2_pages").glob("S*/sheet.json")):
        sid = p.parent.name
        h = sha256_file(p)
        r9_live[sid] = h
        if r9_ref.get(sid) and r9_ref[sid] != h:
            r9_stale.append(sid)

    # 7. Render real Gerber ENIG Gold x Classic Green Soldermask x White Silkscreen PNGs!
    non_via_pth = [d for d in drl_pth if d[2] > 0.5]
    render_gerber_side(S9 / "gerber_top_render.png", gko, gtl, gts, gto, non_via_pth, drl_npth, drl_via, flip_x=False)
    render_gerber_side(S9 / "gerber_bottom_render.png", gko, gbl, gbs, gbo, non_via_pth, drl_npth, drl_via, flip_x=True)

    expected_m3 = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
    m3_coords_ok = len(m3_holes) == 4 and all(
        any(abs(hx - ex) < 0.02 and abs(hy - ey) < 0.02 and abs(hd - 3.30) < 0.02 for hx, hy, hd in m3_holes)
        for ex, ey in expected_m3
    )

    expected_pth_hist = {0.3: 39, 0.91: 286, 1.0: 20, 1.1: 40, 1.2: 10, 1.25: 52}
    gates = {
        "G01_copper_lock_unchanged": g9_drc["copper_lock_unchanged"] is True and g9_drc["current_copper_lock_sha256"] == g7_ver["copper_lock_sha256"],
        "G02_live_pcb_drc_zero": g9_drc["totalErrors"] == 0,
        "G03_reducer_pad_audit_pass": g9_red.get("overall") == "PASS" and g9_red.get("failCount") == 0 and g9_red.get("passCount") == 6,
        "G04_board_outline_88x58_origin_0_0": abs(gko_bounds["minX_mm"]) < 0.01 and abs(gko_bounds["minY_mm"]) < 0.01 and abs(gko_bounds["width_mm"] - 88.0) < 0.01 and abs(gko_bounds["height_mm"] - 58.0) < 0.01,
        "G05_zero_micro_drills_ge_030mm": len(micro_drills) == 0 and min_via_drill >= 0.299 and len(drl_via) == 39,
        "G06_m3_npth_4_corners_330mm": m3_coords_ok,
        "G07_pth_hole_inventory_exact": pth_hist == expected_pth_hist and len(non_via_pth) == 408,
        "G08_bottom_vias_100pct_tented": len(untented_vias) == 0 and tented_vias == len(drl_via),
        "G09_bare_pcb_bom_0_rows_and_ref_bom_sha256": len(pcb_bom_rows) == 0 and len(nt_leaks_pcb) == 0 and ref_bom_sha_match and len(ref_bom_refs) == 15 and len(ref_bom_rows) == 12 and len(nt_leaks_ref) == 0,
        "G10_gerber_required_layers_present": all(ext in by_ext for ext in [".GTL", ".GBL", ".GTS", ".GBS", ".GTO", ".GBO", ".GKO", ".GTP"]),
        "G11_r9_sha256_4_pages_fresh": len(r9_live) == 4 and len(r9_stale) == 0,
    }

    report = {
        "schema_version": "1.0",
        "gate": "ANDON_G9_RELEASE_BINARY_VERIFICATION",
        "allGatesPass": all(gates.values()),
        "passedGates": sum(1 for v in gates.values() if v),
        "totalGates": len(gates),
        "gates": gates,
        "copperLockSha256": g7_ver["copper_lock_sha256"],
        "boardOutlineGko": gko_bounds,
        "drills": {
            "viaCount": len(drl_via),
            "minViaDrill_mm": round(min_via_drill, 4),
            "pthCount": len(drl_pth),
            "pthHistogram_mm": pth_hist,
            "npthCount": len(drl_npth),
            "microDrillCount": len(micro_drills),
            "m3Holes_mm": m3_holes,
        },
        "bottomViaTenting": {
            "tentedCount": tented_vias,
            "totalVias": len(drl_via),
            "untentedVias": untented_vias,
            "tentingRatePct": round(100.0 * tented_vias / max(1, len(drl_via)), 2),
        },
        "silkscreenGerberStats": {
            "topStrokes": len(gto["strokes"]),
            "topPolys": len(gto["polys"]),
            "topMinStroke_mm": round(gto["min_stroke_w"], 4),
            "topStrokesOnMaskCount": top_silk_on_mask,
            "bottomStrokes": len(gbo["strokes"]),
            "bottomPolys": len(gbo["polys"]),
            "bottomMinStroke_mm": round(gbo["min_stroke_w"], 4),
            "bottomStrokesOnMaskCount": bot_silk_on_mask,
        },
        "bomAndGerber": {
            "manufacturingMode": "v1.1 Bare PCB (ENIG 2-Layer FR4-TG155)",
            "easyedaPcbBomDataRows": len(pcb_bom_rows),
            "referenceBomRows": len(ref_bom_rows),
            "referenceBomParts": len(ref_bom_refs),
            "referenceBomSha256Matches3Nets": ref_bom_sha_match,
            "referenceBomSha256": sha256_file(BOM_REF_MFG),
            "gerberZipSha256": sha256_file(GERBER_ZIP),
            "gerberZipFiles": sorted(names),
        },
        "r9SheetSha256": r9_live,
        "r9StalePages": r9_stale,
    }
    (S9 / "pcb_rules_verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "allGatesPass": report["allGatesPass"],
        "passed": f"{report['passedGates']}/{report['totalGates']}",
        "gates": gates,
        "gko": gko_bounds,
        "drills": report["drills"],
        "tenting": report["bottomViaTenting"],
        "silk": report["silkscreenGerberStats"],
    }, indent=2))
    if not report["allGatesPass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
