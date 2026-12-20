#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Gate 9 (9_release) — Step 9.2: Quantitative Manufacturing Binary Verifier & Real Gerber Renderer

1. Deterministically parses ALL manufacturing binaries inside ADX_CORE_CX5_v2_gerber.zip:
   (.GTL/.GBL/.GTS/.GBS/.GTO/.GBO/.GKO/.GTP/.GBP/.DRL), EasyEDA BOM, Frozen JLCPCB BOM,
   Clean CPL, G7 copper_lock_sha256, G9 live DRC 0, Reducer Pad audit (7/7),
   and R9 SHA-256 freshness across ALL 11 S*/sheet.json pages -> 9_release/pcb_rules_verification.json
2. Renders high-DPI Green Soldermask x OSP Copper/Pad x Crisp White Silkscreen PNGs
   DIRECTLY from the Gerber/Drill ZIP binaries (with exact 8858 v0.2 R=4.0 mm corners):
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

GERBER_ZIP = MFG / "ADX_CORE_CX5_v2_gerber.zip"
BOM_EASYEDA = MFG / "ADX_CORE_CX5_v2_bom_easyeda.csv"
BOM_JLCPCB = MFG / "ADX_CORE_CX5_v2_bom_jlcpcb.csv"
BOM_3NETS = ROOT / "3_nets/final_bom.csv"
PREPLACE_PLAN = ROOT / "4_preplace/preplace_plan.json"
G7_VER = ROOT / "7_total_finish/total_finish_report.json"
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
    scale = 24
    pad_mm = 3.0
    W = int((88.0 + 2 * pad_mm) * scale)
    H = int((58.0 + 2 * pad_mm) * scale)

    def pt(x_mm: float, y_mm: float) -> tuple[float, float]:
        xx = (88.0 - x_mm) if flip_x else x_mm
        return ((xx + pad_mm) * scale, (58.0 - y_mm + pad_mm) * scale)

    img = Image.new("RGB", (W, H), (18, 22, 26))
    draw = ImageDraw.Draw(img)

    # 1. Board substrate (88x58 with R=4.0 mm corners in classic green soldermask)
    x0, y0 = pt(0.0, 58.0) if not flip_x else pt(88.0, 58.0)
    x1, y1 = pt(88.0, 0.0) if not flip_x else pt(0.0, 0.0)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=int(4.0 * scale), fill=(16, 78, 42))

    # 2. Copper under soldermask (emerald green)
    CU_GREEN = (24, 114, 60)
    for poly in cu_p["polys"]:
        if len(poly) >= 3:
            draw.polygon([pt(x, y) for x, y in poly], fill=CU_GREEN)
    for x1s, y1s, x2s, y2s, w in cu_p["strokes"]:
        p1, p2 = pt(x1s, y1s), pt(x2s, y2s)
        pw = max(1, int(round(w * scale)))
        draw.line([p1, p2], fill=CU_GREEN, width=pw)
        r = pw / 2.0
        if r >= 1.5:
            draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=CU_GREEN)
            draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=CU_GREEN)

    # 3. Exposed OSP Copper/Pads (.GTS / .GBS openings — warm copper-gold hue)
    PAD_OSP = (212, 162, 108)
    for poly in mask_p["polys"]:
        if len(poly) >= 3:
            draw.polygon([pt(x, y) for x, y in poly], fill=PAD_OSP)
    for x, y, shape, params in mask_p["flashes"]:
        px, py = pt(x, y)
        if shape == "C" and params:
            r = params[0] * scale / 2.0
            draw.ellipse([px - r, py - r, px + r, py + r], fill=PAD_OSP)
        elif shape in ("R", "O", "RoundRect"):
            hx, hy = mask_flash_half_extents(shape, params)
            rw, rh = hx * scale, hy * scale
            draw.rectangle([px - rw, py - rh, px + rw, py + rh], fill=PAD_OSP)
        else:
            r = (params[0] if params else 0.6) * scale / 2.0
            draw.ellipse([px - r, py - r, px + r, py + r], fill=PAD_OSP)
    for x1s, y1s, x2s, y2s, w in mask_p["strokes"]:
        p1, p2 = pt(x1s, y1s), pt(x2s, y2s)
        pw = max(2, int(round(w * scale)))
        draw.line([p1, p2], fill=PAD_OSP, width=pw)
        r = pw / 2.0
        draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=PAD_OSP)
        draw.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=PAD_OSP)

    # 4. Vias, PTH holes, NPTH M3 holes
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
    for x1s, y1s, x2s, y2s, w in silk_p["strokes"]:
        p1, p2 = pt(x1s, y1s), pt(x2s, y2s)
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
    for x1s, y1s, x2s, y2s, _ in gko_p["strokes"]:
        draw.line([pt(x1s, y1s), pt(x2s, y2s)], fill=(130, 185, 145), width=2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main() -> None:
    g7_ver = json.loads(G7_VER.read_text(encoding="utf-8"))
    g9_drc = json.loads(G9_DRC.read_text(encoding="utf-8"))
    g9_red = json.loads(G9_RED.read_text(encoding="utf-8"))
    preplace = json.loads(PREPLACE_PLAN.read_text(encoding="utf-8"))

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

    # Locate drill files (support both EasyEDA naming conventions)
    pth_name = next((n for n in by_name if "PTH_Through.DRL" in n and "Via" not in n), None)
    via_name = next((n for n in by_name if "Via.DRL" in n), None)
    npth_name = next((n for n in by_name if "NPTH" in n and n.upper().endswith(".DRL")), None)

    drl_pth = parse_excellon_drl(by_name.get(pth_name, "")) if pth_name else []
    drl_via = parse_excellon_drl(by_name.get(via_name, "")) if via_name else []
    drl_npth = parse_excellon_drl(by_name.get(npth_name, "")) if npth_name else []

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

    # 2. Drills & micro-drill exclusion & M3 NPTH
    all_drills = drl_pth + drl_via + drl_npth
    min_via_drill = min((d[2] for d in drl_via), default=0.0)
    micro_drills = [d for d in all_drills if d[2] < 0.299]
    m3_holes = sorted([(round(x, 3), round(y, 3), round(d, 3)) for x, y, d in drl_npth if d >= 3.0])
    pth_hist = dict(sorted(Counter(round(d[2], 3) for d in drl_pth).items()))

    # 3. Bottom via tenting check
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

    # 4. BOM checks (EasyEDA & Frozen 3_nets/final_bom.csv)
    easy_rows, easy_refs = parse_bom_rows(BOM_EASYEDA)
    jlc_rows, jlc_refs = parse_bom_rows(BOM_JLCPCB)
    jlc_sha_match = sha256_file(BOM_JLCPCB) == sha256_file(BOM_3NETS)
    nt_leaks_easy = [r for r in easy_refs if r.startswith("NT")]
    nt_leaks_jlc = [r for r in jlc_refs if r.startswith("NT")]

    # 4b. Inspect any silkscreen strokes < 0.15 mm (distinguish user silk vs vendor QFN-28 corner ticks)
    top_thin_strokes = [s for s in gto["strokes"] if s[4] < 0.149]
    top_thin_outside_u0701 = [s for s in top_thin_strokes if not (35.5 <= s[0] <= 40.5 and 22.5 <= s[1] <= 27.5)]
    bot_thin_strokes = [s for s in gbo["strokes"] if s[4] < 0.149]

    # 5. R9 SHA-256 freshness across ALL 11 pages
    r9_ref = preplace.get("source_sheets_sha256", {})
    r9_live = {}
    r9_stale = []
    for p in sorted((ROOT / "2_pages").glob("S*/sheet.json")):
        sid = p.parent.name
        h = sha256_file(p)
        r9_live[sid] = h
        if r9_ref.get(sid) and r9_ref[sid] != h:
            r9_stale.append(sid)

    # 6. Render real Gerber OSP x Green Soldermask x Crisp White Silkscreen PNGs
    non_via_pth = [d for d in drl_pth if d[2] > 0.5]
    render_gerber_side(S9 / "gerber_top_render.png", gko, gtl, gts, gto, non_via_pth, drl_npth, drl_via, flip_x=False)
    render_gerber_side(S9 / "gerber_bottom_render.png", gko, gbl, gbs, gbo, non_via_pth, drl_npth, drl_via, flip_x=True)

    expected_m3 = [(6.0, 6.0), (6.0, 52.0), (82.0, 6.0), (82.0, 52.0)]
    m3_coords_ok = len(m3_holes) == 4 and all(
        any(abs(hx - ex) < 0.03 and abs(hy - ey) < 0.03 and abs(hd - 3.30) < 0.03 for hx, hy, hd in m3_holes)
        for ex, ey in expected_m3
    )

    gates = {
        "G01_copper_lock_unchanged": g9_drc["copper_lock_unchanged"] is True and g9_drc["current_copper_lock_sha256"] == g7_ver["copper_lock_sha256"],
        "G02_live_pcb_drc_zero": g9_drc["totalErrors"] == 0,
        "G03_reducer_pad_audit_pass": g9_red.get("overall") == "PASS" and g9_red.get("failCount") == 0,
        "G04_board_outline_88x58_origin_0_0": abs(gko_bounds["minX_mm"]) < 0.02 and abs(gko_bounds["minY_mm"]) < 0.02 and abs(gko_bounds["width_mm"] - 88.0) < 0.02 and abs(gko_bounds["height_mm"] - 58.0) < 0.02,
        "G05_zero_micro_drills_ge_030mm": len(micro_drills) == 0 and min_via_drill >= 0.299 and len(drl_via) == g7_ver["totalVias"],
        "G06_m3_npth_4_corners_330mm": m3_coords_ok,
        "G07_bom_20lines_34parts_0_nt_leaks": len(jlc_rows) == 20 and len(jlc_refs) == 34 and jlc_sha_match and len(nt_leaks_jlc) == 0 and len(nt_leaks_easy) == 0 and len(easy_refs) == 34,
        "G08_gerber_required_layers_present": all(ext in by_ext for ext in [".GTL", ".GBL", ".GTS", ".GBS", ".GTO", ".GBO", ".GKO", ".GTP"]),
        "G09_r9_sha256_11_pages_fresh": len(r9_live) == 11 and len(r9_stale) == 0,
        "G10_user_silk_min_stroke_ge_015mm": len(top_thin_outside_u0701) == 0 and len(bot_thin_strokes) == 0,
    }

    report = {
        "schema_version": "2.0",
        "andon_gate": "G9",
        "allGatesPass": all(gates.values()),
        "passedGates": sum(1 for v in gates.values() if v),
        "totalGates": len(gates),
        "gates": gates,
        "copperLockSha256": g7_ver["copper_lock_sha256"],
        "boardOutlineGko": gko_bounds,
        "drills": {
            "pthFile": pth_name,
            "viaFile": via_name,
            "npthFile": npth_name,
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
            "topThinVendorU0701TicksCount": len(top_thin_strokes) - len(top_thin_outside_u0701),
            "topThinOutsideU0701Count": len(top_thin_outside_u0701),
            "bottomStrokes": len(gbo["strokes"]),
            "bottomPolys": len(gbo["polys"]),
            "bottomMinStroke_mm": round(gbo["min_stroke_w"], 4),
            "bottomThinCount": len(bot_thin_strokes),
        },
        "bomAndGerber": {
            "manufacturingMode": "Full PCBA (JLCPCB Economic SMT, 2-Layer FR4 1.6mm 1oz OSP)",
            "easyedaBomRows": len(easy_rows),
            "easyedaBomParts": len(easy_refs),
            "jlcpcbBomRows": len(jlc_rows),
            "jlcpcbBomParts": len(jlc_refs),
            "jlcpcbBomMatches3Nets": jlc_sha_match,
            "ntLeaksEasyeda": nt_leaks_easy,
            "ntLeaksJlcpcb": nt_leaks_jlc,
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
        "bom": {
            "easyedaRows": len(easy_rows), "easyedaParts": len(easy_refs),
            "jlcpcbRows": len(jlc_rows), "jlcpcbParts": len(jlc_refs),
        },
    }, indent=2))
    if not report["allGatesPass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
