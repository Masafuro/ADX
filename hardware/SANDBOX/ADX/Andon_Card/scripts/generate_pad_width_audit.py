#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""ANDON G3 Mandatory Gate: Programmatic Full-Pin Pad Width Audit (3_nets/pad_width_audit.json).

Verifies EVERY connected pin across ALL 50 nets against its assigned NetClass minWidth:
  - Real components: measured PCB pad_width & pad_height from parts_db/parts.sqlite (part_pins domain='pcb')
  - Reducer Pads (NT*): wide_width (Pin 1) & thin_width (Pin 2) from hardware/library/reducer_pad/spec/catalog.json

Fails with non-zero exit code (ANDON STOP) if ANY pin on ANY net has effective_entry_width_mm < netclass_min_width_mm.
"""
import json
import pathlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO_ROOT = ROOT.parent.parent.parent.parent
NETS_DIR = ROOT / "3_nets"
INV_PATH = NETS_DIR / "net_inventory.json"
RULES_PATH = NETS_DIR / "net_rules.json"
DB_PATH = ROOT / "parts_db" / "parts.sqlite"
REDUCER_CATALOG_PATH = REPO_ROOT / "hardware" / "library" / "reducer_pad" / "spec" / "catalog.json"
OUT_PATH = NETS_DIR / "pad_width_audit.json"


def main():
    inv = json.loads(INV_PATH.read_text("utf-8"))
    rules = json.loads(RULES_PATH.read_text("utf-8"))
    catalog = json.loads(REDUCER_CATALOG_PATH.read_text("utf-8"))

    assert inv["source_sheets_sha256"] == rules["source_sheets_sha256"], "R9 SHA-256 mismatch between net_inventory and net_rules!"

    net_to_class = {}
    for nc in rules["net_classes"]:
        for net in nc["nets"]:
            net_to_class[net] = nc

    reducer_geom = {d["name"]: d["geometry_mm"] for d in catalog["devices"]}

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    pcb_pads = {}
    for row in conn.execute("SELECT lcsc_id, pin_number, pad_width, pad_height, pad_type FROM part_pins WHERE domain='pcb'"):
        key = (row["lcsc_id"], str(row["pin_number"]))
        w, h = float(row["pad_width"]), float(row["pad_height"])
        # If multiple PCB pads share a logical pin number (e.g. DB142R 2 THT pins per pole), keep minimum width conservatively
        if key not in pcb_pads or min(w, h) < min(pcb_pads[key]["pad_width_mm"], pcb_pads[key]["pad_height_mm"]):
            pcb_pads[key] = {
                "pad_width_mm": w,
                "pad_height_mm": h,
                "pad_type": row["pad_type"] or "SMD",
            }
    conn.close()

    net_results = []
    blockers = []
    total_pins_checked = 0

    for n in inv["nets"]:
        net_name = n["net"]
        nc = net_to_class[net_name]
        req_min_w = float(nc["trace_width_mm"]["min"])
        req_def_w = float(nc["trace_width_mm"]["default"])

        pin_audits = []
        min_pad_on_net = None
        min_pad_pin = None

        for pd in n["pin_details"]:
            total_pins_checked += 1
            ep = pd["pin"]
            ref, pnum = ep.split(".", 1)
            if pd["is_reducer"]:
                dev = pd["mpn"]
                g = reducer_geom[dev]
                if pnum == "1":
                    eff_w = float(g["wide_width"])
                    pad_w, pad_h = float(g["pad1_length"]), float(g["wide_width"])
                    pad_src = f"reducer_catalog:{dev}.wide_width"
                else:
                    eff_w = float(g["thin_width"])
                    pad_w, pad_h = float(g["pad2_length"]), float(g["thin_width"])
                    pad_src = f"reducer_catalog:{dev}.thin_width"
                pad_type = "SMD_REDUCER"
            else:
                lid = pd["lcsc_id"]
                info = pcb_pads.get((lid, pnum))
                assert info is not None, f"Missing PCB pad measurement in parts.sqlite for {ep} ({lid}.{pnum})!"
                pad_w = info["pad_width_mm"]
                pad_h = info["pad_height_mm"]
                eff_w = min(pad_w, pad_h)
                pad_type = info["pad_type"]
                pad_src = f"parts_db:{lid}.pcb_pin_{pnum}"

            margin = round(eff_w - req_min_w, 4)
            status = "PASS" if eff_w + 1e-6 >= req_min_w else "FAIL"
            entry = {
                "pin": ep,
                "mpn": pd["mpn"],
                "package": pd["package"],
                "pad_type": pad_type,
                "pad_width_mm": pad_w,
                "pad_height_mm": pad_h,
                "effective_entry_width_mm": eff_w,
                "required_min_width_mm": req_min_w,
                "margin_mm": margin,
                "source": pad_src,
                "status": status,
            }
            pin_audits.append(entry)
            if min_pad_on_net is None or eff_w < min_pad_on_net:
                min_pad_on_net = eff_w
                min_pad_pin = ep
            if status == "FAIL":
                blockers.append({"net": net_name, "net_class": nc["name"], **entry})

        net_results.append({
            "net": net_name,
            "net_class": nc["name"],
            "required_min_width_mm": req_min_w,
            "required_default_width_mm": req_def_w,
            "pin_count": len(pin_audits),
            "min_effective_pad_width_mm": min_pad_on_net,
            "limiting_pin": min_pad_pin,
            "min_margin_mm": round(min_pad_on_net - req_min_w, 4) if min_pad_on_net is not None else None,
            "status": "PASS" if all(p["status"] == "PASS" for p in pin_audits) else "FAIL",
            "pins": pin_audits,
        })

    out = {
        "schema_version": "1.0",
        "gate": "ANDON_G3_PAD_WIDTH_AUDIT",
        "project": inv["project"],
        "source_sheets_sha256": inv["source_sheets_sha256"],
        "summary": {
            "total_nets_audited": len(net_results),
            "total_pins_audited": total_pins_checked,
            "blocker_count": len(blockers),
            "constraint_regions_required": len(blockers),
            "verdict": "PASS" if len(blockers) == 0 else "FAIL",
        },
        "blockers": blockers,
        "nets": net_results,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"=== ANDON G3 PAD WIDTH AUDIT: {out['summary']['verdict']} ===")
    print(f"Nets: {len(net_results)} | Pins audited: {total_pins_checked} | Blockers: {len(blockers)} | Constraint Regions required: {len(blockers)}")
    for nr in net_results:
        print(f"  [{nr['status']}] {nr['net']:20s} ({nr['net_class']:12s}) | req>={nr['required_min_width_mm']:.2f}mm | minPad={nr['min_effective_pad_width_mm']:.3f}mm ({nr['limiting_pin']}) | margin={nr['min_margin_mm']:+.3f}mm")

    if blockers:
        print("ANDON ABORT: Narrow-pad blockers detected!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
