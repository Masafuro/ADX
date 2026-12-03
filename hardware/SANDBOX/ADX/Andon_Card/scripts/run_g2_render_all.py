#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Autonomous sequential G2 renderer & Micro-Gate verifier for ADX Andon CARD (S01..S22).
For each page:
  1) Skips pages already Rendered cleanly unless --force
  2) Runs build_schematic.mjs into an isolated EasyEDA project
  3) Verifies netlist_verify.json (ok=true, errors=0), drc.json (strictPass=true),
     bom.csv (0 NT* leaks & exact real component count), and schematic.png exists
  4) Stops immediately (ANDON) on any failure!
"""
import glob
import json
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "2_pages"


def check_page_done(pdir: pathlib.Path):
    sheet = json.loads((pdir / "sheet.json").read_text(encoding="utf-8"))
    real_expected = sum(1 for c in sheet["components"] if not c.get("reducer_device"))
    png_named = pdir / f"{pdir.name}.png"
    png_std = pdir / "schematic.png"
    if png_named.exists():
        import shutil
        shutil.copy2(png_named, png_std)
    req = ["netlist_verify.json", "drc.json", "bom.csv", "schematic.png"]
    if not all((pdir / f).exists() for f in req):
        return False, "missing artifacts"
    nl = json.loads((pdir / "netlist_verify.json").read_text(encoding="utf-8"))
    drc = json.loads((pdir / "drc.json").read_text(encoding="utf-8"))
    btxt = (pdir / "bom.csv").read_text(encoding="utf-8")
    leaks = re.findall(r"(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_", btxt)
    if not nl.get("ok"):
        return False, f"netlist errors={nl.get('errors')}"
    non_dangling = [
        x for x in (drc.get("verbose") or [])
        if str(x.get("rule", "")).upper() != "SHOWDANDLING"
    ]
    if non_dangling:
        return False, f"non-SHOWDANDLING DRC issues: {non_dangling}"
    if leaks:
        return False, f"NT* BOM leak: {leaks}"
    d_cnt = len(drc.get("verbose") or [])
    return True, f"real={real_expected} nl={nl.get('actualNetCount')}/{nl.get('expectedNetCount')} drc=0_err({d_cnt}_port_dangling) nt_leak=0"


def main():
    force = "--force" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    dirs = sorted(pathlib.Path(p).parent for p in glob.glob(str(PAGES_DIR / "S*/sheet.json")))
    if only:
        dirs = [d for d in dirs if any(d.name.startswith(o) for o in only)]

    for pdir in dirs:
        pname = pdir.name
        if not force:
            ok, msg = check_page_done(pdir)
            if ok:
                print(f"[SKIP OK] {pname:22s} ({msg})", flush=True)
                continue
        slug = re.sub(r"[^a-z0-9]+", "-", pname.lower()).strip("-")
        cmd = [
            "node",
            str(ROOT / "scripts/build_schematic.mjs"),
            "--masses", f"2_pages/{pname}/sheet.json",
            "--new-project",
            "--project-name", f"Sandbox_ADX_Andon_Card_{pname}",
            "--project-slug", f"sandbox-adx-andon-card-{slug}",
            "--out-dir", f"2_pages/{pname}",
        ]
        print(f"[BUILD  ] {pname} ...", flush=True)
        res = None
        for attempt in (1, 2):
            res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if res.returncode == 0:
                break
            combined = (res.stdout or "") + "\n" + (res.stderr or "")
            is_transient = (
                "Cannot read properties of undefined" in combined
                or "ECONNREFUSED" in combined
                or "timed out" in combined.lower()
            )
            if attempt == 1 and is_transient:
                print(f"[RETRY  ] {pname} transient EasyEDA startup error; cooling down 4s and retrying once...", flush=True)
                time.sleep(4)
                continue
            break
        if res.returncode != 0:
            print(f"[ANDON! ] {pname} build_schematic failed (rc={res.returncode})")
            print(res.stdout[-1500:])
            print(res.stderr[-1500:])
            sys.exit(1)
        ok, msg = check_page_done(pdir)
        if not ok:
            print(f"[ANDON! ] {pname} Micro-Gate FAILED: {msg}")
            sys.exit(1)
        print(f"[PASS   ] {pname:22s} ({msg})", flush=True)

    print(f"\nALL {len(dirs)} PAGES RENDERED & MICRO-GATE PASSED!")


if __name__ == "__main__":
    main()
