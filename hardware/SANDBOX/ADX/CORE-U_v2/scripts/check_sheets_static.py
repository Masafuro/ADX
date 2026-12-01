#!/usr/bin/env python3
"""
Pre-flight static schematic graph checker for design/masses/*.json.
Verifies BEFORE touching EasyEDA Pro:
  - 100% orthogonal wires (0 diagonals)
  - 0 missed T-junction splits (same-net endpoints landing inside segment interiors)
  - 0 accidental cross-net endpoint shorts or collinear overlaps
  - 100% single-component connectivity for every declared net
  - Cross-page NetPort contract symmetry (every cross-page net has matching ports)
"""

import glob
import hashlib
import json
import pathlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT.parent / "CORE-U" / "parts_db" / "parts.sqlite"


def rot_pt(dx, dy, rot, mirror=False):
    if mirror:
        dx = -dx
    r = rot % 360
    if r == 0:
        return (dx, dy)
    if r == 90:
        return (dy, -dx)
    if r == 180:
        return (-dx, -dy)
    if r == 270:
        return (-dy, dx)
    raise ValueError(f"Unsupported rotation: {rot}")


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    files = sorted(glob.glob(str(ROOT / "2_pages/*/sheet.json")))
    if not files:
        print("No page sheet.json files found under 2_pages/.")
        sys.exit(1)

    total_errors = 0
    all_ports = {}
    all_refs = set()
    current_hashes = {}
    total_comps = 0
    total_nc = 0

    for mf in files:
        raw_bytes = pathlib.Path(mf).read_bytes()
        m = json.loads(raw_bytes.decode("utf-8"))
        current_hashes[m["page"]["name"]] = hashlib.sha256(raw_bytes).hexdigest()
        pts = {}
        for c in m["components"]:
            if c["ref"] in all_refs:
                print(f"ERROR: Duplicate ref {c['ref']} in {mf}")
                total_errors += 1
            all_refs.add(c["ref"])
            total_comps += 1
            pins = conn.execute(
                "SELECT pin_number, dx, dy FROM part_pins WHERE lcsc_id=? AND domain='sch'",
                (c["lcsc_id"],),
            ).fetchall()
            if not pins:
                print(f"ERROR: No DB sch pins for {c['lcsc_id']} ({c['ref']})")
                total_errors += 1
            for p in pins:
                rdx, rdy = rot_pt(p["dx"], p["dy"], c.get("rot", 0), c.get("mirror", False))
                pts[f"{c['ref']}.{p['pin_number']}"] = (round(c["x"] + rdx, 2), round(c["y"] + rdy, 2))
        for f in m.get("net_flags", []):
            pts[f"FLAG:{f['id']}"] = (round(f["x"], 2), round(f["y"], 2))
        for p in m.get("net_ports", []):
            pts[f"PORT:{p['id']}"] = (round(p["x"], 2), round(p["y"], 2))
            all_ports.setdefault(p["net"], []).append((m["page"]["name"], p["dir"]))
        total_nc += len(m.get("intentional_nc", []))

        segs = []
        diags = []
        for wi, w in enumerate(m["wires"]):
            coords = []
            for ep in w["path"]:
                pt = (round(ep[0], 2), round(ep[1], 2)) if isinstance(ep, list) else pts[ep]
                if not coords or coords[-1] != pt:
                    coords.append(pt)
            for i in range(len(coords) - 1):
                a, b = coords[i], coords[i + 1]
                if a[0] != b[0] and a[1] != b[1]:
                    diags.append((wi, w["net"], a, b, w["path"]))
                segs.append((wi, w["net"], a, b))

        t_misses, shorts, collinear = [], [], []
        endpoints = set()
        for wi, net, a, b in segs:
            endpoints.add((net, a))
            endpoints.add((net, b))
        for net_e, p in endpoints:
            for wi, net_s, a, b in segs:
                if p == a or p == b:
                    continue
                on_seg = (a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1])) or (
                    a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0])
                )
                if on_seg:
                    if net_e == net_s:
                        t_misses.append((net_e, p, f"wire#{wi}", a, b))
                    else:
                        shorts.append((net_e, p, net_s, f"wire#{wi}", a, b))

        for i in range(len(segs)):
            _, n1, a1, b1 = segs[i]
            for j in range(i + 1, len(segs)):
                _, n2, a2, b2 = segs[j]
                if n1 == n2:
                    continue
                if a1[0] == b1[0] == a2[0] == b2[0]:
                    lo, hi = max(min(a1[1], b1[1]), min(a2[1], b2[1])), min(max(a1[1], b1[1]), max(a2[1], b2[1]))
                    if lo <= hi:
                        collinear.append((n1, n2, "V", a1[0], (lo, hi)))
                elif a1[1] == b1[1] == a2[1] == b2[1]:
                    lo, hi = max(min(a1[0], b1[0]), min(a2[0], b2[0])), min(max(a1[0], b1[0]), max(a2[0], b2[0]))
                    if lo <= hi:
                        collinear.append((n1, n2, "H", a1[1], (lo, hi)))

        parent = {}
        def find(x):
            while parent.get(x, x) != x:
                parent[x] = parent.get(parent[x], parent[x])
                x = parent[x]
            return x
        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry

        for _, _, a, b in segs:
            union(a, b)
        gmap = {}
        for f in m.get("net_flags", []):
            gmap.setdefault(f["net"], []).append(pts[f"FLAG:{f['id']}"])
        for p in m.get("net_ports", []):
            gmap.setdefault(p["net"], []).append(pts[f"PORT:{p['id']}"])
        for gp in gmap.values():
            for k in range(1, len(gp)):
                union(gp[0], gp[k])

        conn_errs = []
        for net, eps in m["connections"].items():
            roots = {find(pts[e]) for e in eps}
            if len(roots) > 1:
                conn_errs.append(f"SPLIT net {net}: {len(roots)} disconnected groups")

        # 3M Parent enforcement: exactly 1 parent (max(sch, pcb) >= 3) per sheet
        parents = []
        for c in m["components"]:
            cnts = conn.execute(
                "SELECT domain, COUNT(*) as n FROM part_pins WHERE lcsc_id=? GROUP BY domain",
                (c["lcsc_id"],),
            ).fetchall()
            max_pins = max((r["n"] for r in cnts), default=0)
            if max_pins >= 3:
                parents.append(f"{c['ref']}({c['lcsc_id']}:{max_pins}p)")
        parent_errs = []
        if len(parents) != 1:
            parent_errs.append(f"3M Parent violation: expected 1 parent (>=3 pins), found {len(parents)}: {parents}")

        page_errs = len(diags) + len(t_misses) + len(shorts) + len(collinear) + len(conn_errs) + len(parent_errs)
        total_errors += page_errs
        status = "PASS" if page_errs == 0 else "FAIL"
        print(f"[{status}] {m['page']['name']:22s} parent={parents} comps={len(m['components']):2d} wires={len(m['wires']):2d} "
              f"diag={len(diags)} t_miss={len(t_misses)} short={len(shorts)} collin={len(collinear)} split={len(conn_errs)}")
        for x in parent_errs: print("   3M_PARENT:", x)
        for x in diags: print("   DIAG:", x)
        for x in t_misses: print("   T_MISS:", x)
        for x in shorts: print("   SHORT:", x)
        for x in collinear: print("   COLLINEAR:", x)
        for x in conn_errs: print("   CONN:", x)

    strict_cross_page = ("--strict-cross-page" in sys.argv)
    print(f"\n=== CROSS-PAGE NETPORT CONTRACT ({len(all_ports)} nets, {total_comps} total comps, {total_nc} intentional NC) ===")
    for net, entries in sorted(all_ports.items()):
        dirs = [d for _, d in entries]
        ok = (len(entries) >= 2) and (("OUT" in dirs and "IN" in dirs) or dirs.count("BI") >= 2)
        if not ok and strict_cross_page:
            total_errors += 1
        tag = "OK" if ok else ("ERR" if strict_cross_page else "OPEN_WIP")
        print(f"  [{tag:8s}] {net:16s} -> {', '.join(f'{pg}({d})' for pg, d in entries)}")

    # R8 Phase-to-Phase Hash Staleness Check (3_nets/ vs 2_pages/)
    check_fresh = ("--check-fresh" in sys.argv)
    phase3_artifacts = [
        ROOT / "3_nets" / "integrated" / "project_ref.json",
        ROOT / "3_nets" / "net_inventory.json",
        ROOT / "3_nets" / "net_rules.json",
    ]
    checked_any = False
    for art in phase3_artifacts:
        if not art.exists():
            continue
        if not checked_any:
            print("\n=== R8 HASH STALENESS CHECK (3_nets/ vs 2_pages/) ===")
            checked_any = True
        data = json.loads(art.read_text(encoding="utf-8"))
        recorded = data.get("source_sheets_sha256")
        rel = art.relative_to(ROOT)
        if not isinstance(recorded, dict):
            print(f"  [NO_HASH ] {rel} (missing source_sheets_sha256)")
            if check_fresh:
                total_errors += 1
            continue
        mismatches = []
        for k in sorted(set(current_hashes) | set(recorded)):
            if current_hashes.get(k) != recorded.get(k):
                mismatches.append(k)
        if not mismatches:
            print(f"  [FRESH   ] {rel} ({len(current_hashes)} sheets exact SHA-256 match)")
        else:
            print(f"  [STALE   ] {rel} -> changed/missing sheets: {', '.join(mismatches)}")
            if check_fresh:
                total_errors += 1

    sys.exit(0 if total_errors == 0 else 1)


if __name__ == "__main__":
    main()
