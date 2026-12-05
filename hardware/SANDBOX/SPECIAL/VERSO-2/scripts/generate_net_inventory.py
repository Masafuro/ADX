#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_inventory.json deterministically from 2_pages/S*/sheet.json
and 3_nets/integrated/{project_ref.json, sch_netlist_easyeda.json}.

VERSO-2 (ANDON v0.5 / Gate 3):
- All 18 frozen pages (S01..S18), 124 real components + 3 NT* Reducer Pads = 127 PCB footprints.
- R9 source_sheets_sha256 freshness lock across all 18 pages.
- Automated Graph BFS Galvanic Isolation Non-Coupling Proof (HOST GND_OTG vs ISO GND_ISO).
"""
import hashlib
import json
import pathlib
import sqlite3
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "2_pages"
NETS_DIR = ROOT / "3_nets"
INT_DIR = NETS_DIR / "integrated"
DB_PATH = ROOT / "parts_db" / "parts.sqlite"

HOST_NET_EXACT = {
    "GND_OTG", "USB_VBUS_PIN", "USB_ISO_VDD1", "USB_UDM_ISO", "USB_UDP_ISO",
}
HOST_NET_PREFIXES = ("5V_OTG_", "OTG_EFUSE_", "USB_OTG_", "USB_CC")
ISOLATION_BARRIER_REFS = {"PS0501", "U0401"}


def is_host_net(net: str) -> bool:
    return net in HOST_NET_EXACT or any(net.startswith(p) for p in HOST_NET_PREFIXES)


def main():
    ref_path = INT_DIR / "project_ref.json"
    nl_path = INT_DIR / "sch_netlist_easyeda.json"
    project_ref = json.loads(ref_path.read_text("utf-8"))
    easyeda_nl = json.loads(nl_path.read_text("utf-8"))

    # Load all 18 frozen sheets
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

    assert len(sheets) == 18, f"Expected 18 sheets, got {len(sheets)}"
    assert project_ref.get("source_sheets_sha256") == source_sha256, "project_ref.json is STALE vs 2_pages/S*/sheet.json!"

    # Enrich from VERSO-2 parts.sqlite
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

    # Extract actual EasyEDA integrated netlist pins per net
    easyeda_nets = {}
    comp_to_nets = {}
    for comp in (easyeda_nl.get("components") or {}).values():
        des = comp.get("props", {}).get("Designator")
        if not des:
            continue
        for pnum, pinfo in (comp.get("pinInfoMap") or {}).items():
            net = (pinfo.get("net") or "").strip()
            if not net:
                continue
            easyeda_nets.setdefault(net, []).append(f"{des}.{pnum}")
            comp_to_nets.setdefault(des, set()).add(net)
    for net in easyeda_nets:
        easyeda_nets[net] = sorted(easyeda_nets[net])

    # Graph BFS Galvanic Isolation Non-Coupling Proof (excluding barrier devices PS0501 & U0401)
    adj = {n: set() for n in easyeda_nets}
    for des, nset in comp_to_nets.items():
        if des in ISOLATION_BARRIER_REFS:
            continue
        nlist = list(nset)
        for i in range(len(nlist)):
            for j in range(i + 1, len(nlist)):
                adj[nlist[i]].add(nlist[j])
                adj[nlist[j]].add(nlist[i])

    visited_host = set()
    q = deque(["GND_OTG"])
    visited_host.add("GND_OTG")
    while q:
        cur = q.popleft()
        for nxt in adj.get(cur, ()):
            if nxt not in visited_host:
                visited_host.add(nxt)
                q.append(nxt)

    iso_leak = sorted(n for n in visited_host if not is_host_net(n))
    host_missing = sorted(n for n in easyeda_nets if is_host_net(n) and n not in visited_host)
    barrier_check = {
        "PS0501": sorted(comp_to_nets.get("PS0501", set())),
        "U0401": sorted(comp_to_nets.get("U0401", set())),
    }
    domain_crossers = []
    for des, nset in sorted(comp_to_nets.items()):
        has_h = any(is_host_net(n) for n in nset)
        has_i = any(not is_host_net(n) for n in nset)
        if has_h and has_i and des not in ISOLATION_BARRIER_REFS:
            domain_crossers.append({"ref": des, "nets": sorted(nset)})

    isolation_proof = {
        "method": "Full-Netlist Component-Graph BFS (excluding verified 2.5kVrms/1kV galvanic barrier devices U0401 & PS0501)",
        "barrier_devices": sorted(ISOLATION_BARRIER_REFS),
        "barrier_device_nets": barrier_check,
        "host_domain_net_count": len(visited_host),
        "host_domain_nets": sorted(visited_host),
        "iso_domain_net_count": len(easyeda_nets) - len(visited_host),
        "gnd_otg_reaches_gnd_iso": "GND_ISO" in visited_host,
        "unexpected_iso_nets_reached_from_host": iso_leak,
        "unreached_host_nets": host_missing,
        "illegal_domain_crossing_components": domain_crossers,
        "verdict": "PASS" if ("GND_ISO" not in visited_host and not iso_leak and not domain_crossers) else "FAIL",
    }
    assert isolation_proof["verdict"] == "PASS", f"FATAL GALVANIC ISOLATION VIOLATION: {isolation_proof}"

    # Collect per-net pages, ports, flags from sheets
    net_pages = {}
    net_ports = {}
    net_flags = {}
    for s in sheets:
        pname = s["page"]["name"]
        for net in (s.get("connections") or {}).keys():
            net_pages.setdefault(net, set()).add(pname)
        for p in s.get("net_ports") or []:
            net_ports.setdefault(p["net"], []).append({"page": pname, "id": p["id"], "dir": p.get("dir", "BI")})
            net_pages.setdefault(p["net"], set()).add(pname)
        for f in s.get("net_flags") or []:
            net_flags.setdefault(f["net"], []).append({"page": pname, "id": f["id"], "type": f.get("type", "")})
            net_pages.setdefault(f["net"], set()).add(pname)

    def classify_group(net: str) -> str:
        if net in ("GND_OTG", "GND_ISO"):
            return "G0_GND_PLANES"
        if is_host_net(net):
            return "G1_HOST_OTG_USB"
        if net in ("J1_V_OHM", "VDIV_HV_MID", "OHM_SW_HV", "OHM_PROT_MID"):
            return "G2_HV_60V_INPUT"
        if net in ("5V_ISO", "5V_ISO_FILT", "3V3_DIG", "3V3_ANA", "MCU_IOVDD", "MCU_VREG_VIN", "MCU_VREG_AVDD", "MCU_VREG_LX", "MCU_DVDD_1V1"):
            return "G3_ISO_POWER"
        if net.startswith(("USB_ISO_", "USB_DD", "XTAL_")):
            return "G4_USB_ISO_AND_XTAL"
        if net in ("V_DIV", "V_CLAMP", "V_CLAMP_PROT", "V_CLAMP_BUF", "V_EX", "V_EX_DIV", "OHM_SW_LO", "OHM_SW_HI", "ADC_CAP_1V8") or net.startswith("ADC_AIN"):
            return "G5_PRECISION_AFE_ADC"
        if net.startswith("ADC_"):
            return "G6_SPI_ADC"
        return "G7_MCU_CTRL_UX"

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
            "domain": "HOST_OTG" if is_host_net(net) else "ISO_MEAS",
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
        "isolation_proof": isolation_proof,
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
            "host_domain_nets": isolation_proof["host_domain_net_count"],
            "iso_domain_nets": isolation_proof["iso_domain_net_count"],
            "galvanic_isolation_verdict": isolation_proof["verdict"],
        },
        "nets": nets_out,
    }

    out_path = NETS_DIR / "net_inventory.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"Summary: {json.dumps(out['summary'], indent=2)}")


if __name__ == "__main__":
    main()
