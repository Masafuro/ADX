#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_inventory.json deterministically from 2_pages/*/sheet.json
and 3_nets/integrated/{project_ref.json, sch_netlist_easyeda.json}.

Prototype_CARD (v1.1 Bare PCB / ANDON G3):
- All 4 pages (S01..S04), 15 real reference components + 2 NT* Reducer Pads = 17 PCB footprints (all add_into_bom=false).
- 19 nets total, R9 source_sheets_sha256 freshness lock.
"""
import hashlib
import json
import pathlib
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "2_pages"
NETS_DIR = ROOT / "3_nets"
INT_DIR = NETS_DIR / "integrated"
DB_PATH = ROOT / "parts_db" / "parts.sqlite"


def main():
    ref_path = INT_DIR / "project_ref.json"
    nl_path = INT_DIR / "sch_netlist_easyeda.json"
    project_ref = json.loads(ref_path.read_text("utf-8"))
    easyeda_nl = json.loads(nl_path.read_text("utf-8"))

    # Load all 4 frozen sheets
    sheets = []
    source_sha256 = {}
    comp_meta = {}
    real_count = 0
    reducer_count = 0
    for sp in sorted(PAGES_DIR.glob("*/sheet.json")):
        raw = sp.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        pname = data["page"]["name"]
        source_sha256[pname] = hashlib.sha256(raw).hexdigest()
        sheets.append(data)
        for c in data["components"]:
            is_red = bool(c.get("reducer_device"))
            if is_red:
                reducer_count += 1
            else:
                real_count += 1
            comp_meta[c["ref"]] = {
                "page": pname,
                "is_reducer": is_red,
                "lcsc_id": c.get("lcsc_id", ""),
                "reducer_device": c.get("reducer_device", ""),
                "value": c.get("value", ""),
                "role": c.get("role", ""),
                "add_into_bom": bool(c.get("add_into_bom", False)),
            }

    # Verify R9 project_ref freshness
    assert project_ref.get("source_sheets_sha256") == source_sha256, "project_ref.json is STALE vs 2_pages/*/sheet.json!"

    # Enrich real component packages & pin names from local Prototype_CARD parts.sqlite
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    part_info = {}
    pin_names = {}
    for c in comp_meta.values():
        lid = c["lcsc_id"]
        if not lid or lid in part_info:
            continue
        row = conn.execute("SELECT lcsc_id, mpn, package FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
        part_info[lid] = dict(row) if row else {}
        pin_names[lid] = {
            str(r["pin_number"]): r["pin_name"]
            for r in conn.execute("SELECT pin_number, pin_name FROM part_pins WHERE lcsc_id=? AND domain='sch'", (lid,))
        }
    conn.close()

    # Extract actual EasyEDA netlist pins per net
    easyeda_nets = {}
    for comp in (easyeda_nl.get("components") or {}).values():
        des = comp.get("props", {}).get("Designator")
        if not des:
            continue
        for pnum, pinfo in (comp.get("pinInfoMap") or {}).items():
            net = (pinfo.get("net") or "").strip()
            if not net:
                continue
            easyeda_nets.setdefault(net, []).append(f"{des}.{pnum}")
    for net in easyeda_nets:
        easyeda_nets[net] = sorted(easyeda_nets[net])

    # Collect per-net pages, ports, flags from sheets
    net_pages = {}
    net_ports = {}
    net_flags = {}
    for s in sheets:
        pname = s["page"]["name"]
        for net in (s.get("connections") or {}).keys():
            net_pages.setdefault(net, set()).add(pname)
        for p in s.get("net_ports") or []:
            net_ports.setdefault(p["net"], []).append({"page": pname, "id": p["id"], "dir": p.get("dir", p.get("direction", "BI"))})
            net_pages.setdefault(p["net"], set()).add(pname)
        for f in s.get("net_flags") or []:
            net_flags.setdefault(f["net"], []).append({"page": pname, "id": f["id"], "type": f.get("type", "")})
            net_pages.setdefault(f["net"], set()).add(pname)

    def classify_group(net: str) -> str:
        if net in ("GND", "VBUS", "VBUS_LDO_IN", "3V3_LDO_OUT", "3V3"):
            return "G1_POWER_AND_GND"
        if net == "VBUS_LED_5V":
            return "G1B_REDUCER_BRANCHES"
        if net in ("ADX_P01_AIN", "ADX_P02_EXTCLK"):
            return "G2_ADX_BUS_COPLANAR"
        if net.startswith("ADX_P"):
            return "G3_ADX_BUS_STD_IO"
        if net.startswith("LED_"):
            return "G4_LED_INDICATORS"
        return "G9_OTHER"

    nets_out = []
    total_pins = 0
    for net in sorted(easyeda_nets.keys()):
        pins = easyeda_nets[net]
        total_pins += len(pins)
        pages = sorted(net_pages.get(net, set()))
        flags = net_flags.get(net, [])
        ports = net_ports.get(net, [])
        if flags:
            scope = "global_flag"
        elif len(pages) > 1 or ports:
            scope = "cross_page_port"
        else:
            scope = "intra_page"

        pin_details = []
        packages = set()
        for ep in pins:
            ref, pnum = ep.split(".", 1)
            cm = comp_meta.get(ref, {})
            if cm.get("is_reducer"):
                mpn = cm["reducer_device"]
                pkg = f"ADX_FP_{cm['reducer_device'].replace('ADX_', '')}"
                pname_pin = "W" if pnum == "1" else "T"
            else:
                lid = cm.get("lcsc_id", "")
                pi = part_info.get(lid, {})
                mpn = pi.get("mpn", "")
                pkg = pi.get("package", "")
                pname_pin = pin_names.get(lid, {}).get(pnum, "")
            if pkg:
                packages.add(pkg)
            pin_details.append({
                "pin": ep,
                "page": cm.get("page", ""),
                "lcsc_id": cm.get("lcsc_id", ""),
                "is_reducer": bool(cm.get("is_reducer")),
                "mpn": mpn,
                "package": pkg,
                "pin_name": pname_pin,
            })

        nets_out.append({
            "net": net,
            "group": classify_group(net),
            "scope": scope,
            "page_count": len(pages),
            "pages": pages,
            "pin_count": len(pins),
            "pins": pins,
            "packages": sorted(packages),
            "ports": ports,
            "flag_count": len(flags),
            "pin_details": pin_details,
        })

    out = {
        "schema_version": "1.1",
        "project": project_ref["projectName"],
        "projectUuid": project_ref["projectUuid"],
        "source_sheets_sha256": source_sha256,
        "summary": {
            "total_pages": len(sheets),
            "total_real_components": real_count,
            "total_reducer_pads": reducer_count,
            "total_pcb_footprints": len(comp_meta),
            "total_bom_components": sum(1 for c in comp_meta.values() if c["add_into_bom"]),
            "total_nets": len(nets_out),
            "total_connected_pins": total_pins,
            "global_flag_nets": sum(1 for n in nets_out if n["scope"] == "global_flag"),
            "cross_page_port_nets": sum(1 for n in nets_out if n["scope"] == "cross_page_port"),
            "intra_page_nets": sum(1 for n in nets_out if n["scope"] == "intra_page"),
        },
        "nets": nets_out,
    }

    out_path = NETS_DIR / "net_inventory.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(nets_out)} nets, {total_pins} pins, {real_count} real + {reducer_count} NT*, bom={out['summary']['total_bom_components']})")
    by_group = {}
    for n in nets_out:
        by_group.setdefault(n["group"], []).append(n)
    for g in sorted(by_group):
        print(f"\n=== {g} ({len(by_group[g])} nets) ===")
        for n in by_group[g]:
            print(f"  {n['net']:18s} | {n['scope']:15s} | pages={n['page_count']} | pins={n['pin_count']:2d} | {', '.join(n['pins'][:6])}{' ...' if len(n['pins'])>6 else ''}")


if __name__ == "__main__":
    main()
