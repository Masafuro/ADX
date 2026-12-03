#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_inventory.json deterministically from 2_pages/S*/sheet.json
and 3_nets/integrated/{project_ref.json, sch_netlist_easyeda.json}.

ADX Andon CARD (v2.1 Full PCBA / ANDON G3):
- All 16 pages (S01..S16), 78 real components (add_into_bom=true) + 4 NT* Reducer Pads (add_into_bom=false) = 82 PCB footprints.
- 50 nets total, R9 source_sheets_sha256 freshness lock.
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

    # Load all 16 frozen sheets
    sheets = []
    source_sha256 = {}
    comp_meta = {}
    real_count = 0
    reducer_count = 0
    nc_count = 0
    for sp in sorted(PAGES_DIR.glob("S*/sheet.json")):
        raw = sp.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        pname = data["page"]["name"]
        source_sha256[pname] = hashlib.sha256(raw).hexdigest()
        sheets.append(data)
        nc_count += len(data.get("intentional_nc") or [])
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
                "add_into_bom": bool(c.get("add_into_bom", not is_red)),
            }

    # Verify R9 project_ref freshness
    assert project_ref.get("source_sheets_sha256") == source_sha256, "project_ref.json is STALE vs 2_pages/S*/sheet.json!"

    # Enrich real component packages & pin names from Andon_Card parts.sqlite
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
        if net in ("GND", "VBUS", "VBUS_BUCK_IN", "VBUS_LED_IN", "VBUS_LED", "BUCK_SW", "3V3", "3V3_AVDD"):
            return "G1_POWER_AND_GND"
        if net in ("3V3_W5500_VDD", "3V3_W5500_AVDD", "W5500_TOCAP", "W5500_1V2O"):
            return "G1B_W5500_POWER_BRANCHES"
        if net in ("ETH_TXP", "ETH_TXN", "ETH_RXP", "ETH_RXN", "ETH_RX_CT", "ETH_SHIELD"):
            return "G2_ETHERNET_100BASETX"
        if net in ("W5500_XI", "W5500_XO", "XTAL_XO_PIN"):
            return "G3_XTAL_25MHZ"
        if net in ("BMC_ISO_A", "BMC_ISO_B"):
            return "G4_BMC_ISOLATED_3K75V"
        if net in ("ADX_P01_EXT_SW", "ADX_P02_BUZZER"):
            return "G5_ADX_BUS_COPLANAR"
        if net.startswith("ADX_P08_") or net.startswith("ADX_P09_") or net.startswith("ADX_P10_") or net.startswith("ADX_P11_"):
            return "G6_SPI_5MHZ_W5500"
        if net.startswith("LED") or net == "ADX_P03_LED_DATA":
            return "G7_PATLITE_RGB_LED"
        return "G8_CTRL_AND_LOCAL"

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
            "total_intentional_nc_pins": nc_count,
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
    print(f"Wrote {out_path} ({len(nets_out)} nets, {total_pins} pins, {real_count} real + {reducer_count} NT*, bom={out['summary']['total_bom_components']}, nc={nc_count})")
    by_group = {}
    for n in nets_out:
        by_group.setdefault(n["group"], []).append(n)
    for g in sorted(by_group):
        print(f"\n=== {g} ({len(by_group[g])} nets) ===")
        for n in by_group[g]:
            print(f"  {n['net']:20s} | {n['scope']:15s} | pages={n['page_count']:2d} | pins={n['pin_count']:2d} | {', '.join(n['pins'][:6])}{' ...' if len(n['pins'])>6 else ''}")


if __name__ == "__main__":
    main()
