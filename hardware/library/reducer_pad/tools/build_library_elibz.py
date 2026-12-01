#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
ADX Reducer Pad Library Builder

Reads `spec/catalog.json` (SSOT) and deterministically generates:
  - `easyeda/adx_reducer_pad.elibz` (EasyEDA Pro native library archive: 2 symbols, 5 footprints, 5 devices)
  - `easyeda/manifest.json`         (Deterministic UUIDs, geometry specs, and SHA-256 of .elibz)

Zero external dependencies (Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import uuid
import zipfile

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT_DIR / "spec" / "catalog.json"
LIB_DIR = ROOT_DIR / "easyeda"
OUT_ELIBZ = LIB_DIR / "adx_reducer_pad.elibz"
OUT_MANIFEST = LIB_DIR / "manifest.json"

MM_TO_MIL = 39.37007874015748
DETERMINISTIC_TS_MS = 1796112000000  # 2026-12-01T00:00:00Z for reproducible builds

# Standard EasyEDA Pro v1.8 footprint layer headers (matches native EasyEDA Pro V4.1)
EFOO_STANDARD_HEADERS = [
    ["CANVAS", 0, 0, "mm", 10, 10, 0.5, 0.5, 1, 1, 0, 0, 5],
    ["LAYER", 1, "TOP", "Top Layer", 3, "#ff0000", 1, "#7f0000", 1],
    ["LAYER", 2, "BOTTOM", "Bottom Layer", 3, "#0000ff", 1, "#00007f", 1],
    ["LAYER", 3, "TOP_SILK", "Top Silkscreen Layer", 3, "#ffcc00", 1, "#7f6600", 1],
    ["LAYER", 4, "BOT_SILK", "Bottom Silkscreen Layer", 3, "#66cc33", 1, "#336619", 1],
    ["LAYER", 7, "TOP_PASTE_MASK", "Top Paste Mask Layer", 3, "#808080", 1, "#404040", 1],
    ["LAYER", 8, "BOT_PASTE_MASK", "Bottom Paste Mask Layer", 3, "#800000", 1, "#400000", 1],
    ["LAYER", 5, "TOP_SOLDER_MASK", "Top Solder Mask Layer", 3, "#800080", 1, "#400040", 1],
    ["LAYER", 6, "BOT_SOLDER_MASK", "Bottom Solder Mask Layer", 3, "#aa00ff", 1, "#55007f", 1],
    ["LAYER", 13, "DOCUMENT", "Document Layer", 3, "#ffffff", 1, "#7f7f7f", 1],
    ["LAYER", 11, "OUTLINE", "Board Outline Layer", 3, "#ff00ff", 1, "#7f007f", 1],
    ["LAYER", 12, "MULTI", "Multi-Layer", 3, "#c0c0c0", 1, "#606060", 1],
    ["LAYER", 9, "TOP_ASSEMBLY", "Top Assembly Layer", 3, "#33cc99", 1, "#19664c", 1],
    ["LAYER", 10, "BOT_ASSEMBLY", "Bottom Assembly Layer", 3, "#5555ff", 1, "#2a2a7f", 1],
    ["LAYER", 14, "MECHANICAL", "Mechanical Layer", 3, "#f022f0", 1, "#781178", 1],
    ["LAYER", 52, "COMPONENT_MODEL", "Component Model Layer", 3, "#ffffff", 1, "#7f7f7f", 1],
    ["LAYER", 48, "COMPONENT_SHAPE", "Component Shape Layer", 3, "#00cccc", 1, "#006666", 1],
    ["LAYER", 51, "PIN_FLOATING", "Pin Floating Layer", 3, "#ff99ff", 1, "#7f4c7f", 1],
    ["LAYER", 49, "COMPONENT_MARKING", "Component Marking Layer", 3, "#66ffcc", 1, "#337f66", 1],
    ["LAYER", 50, "PIN_SOLDERING", "Pin Soldering Layer", 3, "#cc9999", 1, "#664c4c", 1],
    ["ACTIVE_LAYER", 1],
    ["LAYER_PHYS", 3, "", 0, 0, 0, 1],
    ["LAYER_PHYS", 7, "", 0, 0, 0, 1],
    ["LAYER_PHYS", 5, "", 0.394, 3.3, 0.02, 1],
    ["LAYER_PHYS", 1, "", 1.379, 0, 0, 1],
    ["LAYER_PHYS", 2, "", 1.378, 0, 0, 1],
    ["LAYER_PHYS", 6, "", 0.394, 3.3, 0.02, 1],
    ["LAYER_PHYS", 8, "", 0, 0, 0, 1],
    ["LAYER_PHYS", 4, "", 0, 0, 0, 1],
    ["PREFERENCE", 0, 10, 0, 24, 12, 1, 0, "L45", 1, 1, 0, 1, "", 0, 1, "OPTIMIZA_NONE", 0, "OPTIMIZA_NONE", 1, 1],
]


def r3(val: float) -> float:
    return round(val, 3)


def make_esym(sym_cfg: dict) -> str:
    sym_id = sym_cfg["id"]
    kind = sym_cfg["kind"]
    p1_name = sym_cfg["pin1_name"]
    p2_name = sym_cfg["pin2_name"]

    if kind == "reducer":
        stroke = "#8800AA"
        fill = "#F3E5F5"
        body_poly = [-10, 7, 10, 2.5, 10, -2.5, -10, -7]
        bbox = [-10, -7, 10, 7]
    else:
        # Star-Tie: symmetric pinched bow-tie / diamond symbol
        stroke = "#00695C"
        fill = "#E0F2F1"
        body_poly = [-10, 6, 0, 2, 10, 6, 10, -6, 0, -2, -10, -6]
        bbox = [-10, -6, 10, 6]

    lines = [
        ["DOCTYPE", "SYMBOL", "1.1"],
        ["HEAD", {"originX": 0, "originY": 0, "version": "2", "symbolType": 2}],
        ["PART", f"{sym_id}.1", {"BBOX": bbox}],
        ["FONTSTYLE", "st_pin", None, "#000000", "Arial", 8, 0, 0, 0, 0, 2, 0],
        ["FONTSTYLE", "st_des", None, stroke, "Arial", 8, 0, 0, 0, 0, 2, 0],
        ["LINESTYLE", "st_body", stroke, 0, fill, 1.5, 1],
        # Pin 1 (Left = Wide / Side A)
        ["PIN", "e1", 1, None, -20, 0, 10, 0, stroke, 0, 0],
        ["ATTR", "e2", "e1", "NAME", p1_name, 0, 0, None, None, 0, "st_pin", 0],
        ["ATTR", "e3", "e1", "NUMBER", "1", 0, 0, None, None, 0, "st_pin", 0],
        ["ATTR", "e4", "e1", "Pin Type", "PASSIVE", 0, 0, None, None, 0, "st_pin", 0],
        # Pin 2 (Right = Thin / Side B)
        ["PIN", "e5", 1, None, 20, 0, 10, 180, stroke, 0, 0],
        ["ATTR", "e6", "e5", "NAME", p2_name, 0, 0, None, None, 0, "st_pin", 0],
        ["ATTR", "e7", "e5", "NUMBER", "2", 0, 0, None, None, 0, "st_pin", 0],
        ["ATTR", "e8", "e5", "Pin Type", "PASSIVE", 0, 0, None, None, 0, "st_pin", 0],
        # Body Polygon
        ["POLY", "e9", body_poly, 1, "st_body", 0],
        # Designator (NT?)
        ["ATTR", "e10", "", "Designator", "NT?", 0, 1, -10, 10, 0, "st_des", 0],
    ]
    return "\n".join(json.dumps(x, separators=(",", ":")) for x in lines) + "\n"


def make_efoo(fp_uuid: str, fp_name: str, dev_cfg: dict, mask_exp_mil: float) -> str:
    g = dev_cfg["geometry_mm"]
    w1_mil = r3(g["wide_width"] * MM_TO_MIL)
    w2_mil = r3(g["thin_width"] * MM_TO_MIL)
    l1_mil = r3(g["pad1_length"] * MM_TO_MIL)
    l2_mil = r3(g["pad2_length"] * MM_TO_MIL)
    half_pitch_mil = r3((g["pitch"] / 2.0) * MM_TO_MIL)

    x1 = -half_pitch_mil
    x2 = half_pitch_mil
    hw1 = r3(w1_mil / 2.0)
    hw2 = r3(w2_mil / 2.0)
    hl1 = r3(l1_mil / 2.0)
    hl2 = r3(l2_mil / 2.0)

    # Assembly outline (Layer 9) shows exact tapered body + Pad1/Pad2 outer bounds (ZERO silkscreen!)
    if dev_cfg["category"] == "star_tie":
        # Pinched bow-tie guide on Top Assembly (Layer 9)
        neck = r3(min(hw1, hw2) * 0.45)
        asm_path = [
            r3(x1 - hl1), -hw1, "L",
            x1, -hw1,
            0, -neck,
            x2, -hw2,
            r3(x2 + hl2), -hw2,
            r3(x2 + hl2), hw2,
            x2, hw2,
            0, neck,
            x1, hw1,
            r3(x1 - hl1), hw1,
            r3(x1 - hl1), -hw1,
        ]
    else:
        # Trapezoid guide on Top Assembly (Layer 9)
        asm_path = [
            r3(x1 - hl1), -hw1, "L",
            x1, -hw1,
            x2, -hw2,
            r3(x2 + hl2), -hw2,
            r3(x2 + hl2), hw2,
            x2, hw2,
            x1, hw1,
            r3(x1 - hl1), hw1,
            r3(x1 - hl1), -hw1,
        ]

    # Small orientation chevron/bar on Layer 9 near Pin 1 (Wide side) so GUI direction is unmistakable
    bar_x = r3(x1 - hl1 - 4.0)
    bar_h = r3(max(hw1 * 0.6, 5.0))
    pin1_mark = [bar_x, -bar_h, "L", bar_x, bar_h]

    lines = [
        ["DOCTYPE", "FOOTPRINT", "1.8"],
        ["HEAD", {"editorVersion": "2.2.C", "importFlag": 0, "uuid": fp_uuid, "title": fp_name, "source": ""}],
        *EFOO_STANDARD_HEADERS,
        # Hidden Designator on Top Assembly (Layer 9) -> ZERO silkscreen on board!
        ["ATTR", "e1", 0, "", 9, None, None, "Designator", "NT?", 0, 0, "default", 35, 4, 0, 0, 3, 0, 0, 0, 0, False],
        # Assembly outline (Layer 9)
        ["POLY", "e2", 0, "", 9, 4, asm_path, 0],
        ["POLY", "e3", 0, "", 9, 4, pin1_mark, 0],
        # Pad 1 (Wide / Side A) — 100% solder-mask covered, ZERO paste!
        ["PAD", "e4", 0, "", 1, "1", x1, 0, 0, None, ["RECT", l1_mil, w1_mil, 0], [], 0, 0, 0, 1, 0, mask_exp_mil, mask_exp_mil, mask_exp_mil, mask_exp_mil, 0],
        # Pad 2 (Thin / Side B) — 100% solder-mask covered, ZERO paste!
        ["PAD", "e5", 0, "", 1, "2", x2, 0, 0, None, ["RECT", l2_mil, w2_mil, 0], [], 0, 0, 0, 1, 0, mask_exp_mil, mask_exp_mil, mask_exp_mil, mask_exp_mil, 0],
    ]
    return "\n".join(json.dumps(x, separators=(",", ":")) for x in lines) + "\n"


def build() -> dict:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    ns = uuid.UUID(catalog["uuid_namespace"])
    defaults = catalog["defaults"]
    mask_exp = float(defaults["mask_expansion_mil"])
    tags_json = json.dumps(defaults["classification"], ensure_ascii=False)
    lib_path_tag = catalog["library_name"].lower()

    sym_uuids: dict[str, str] = {}
    symbols_meta: dict[str, dict] = {}
    esym_files: dict[str, str] = {}

    for idx, sym_cfg in enumerate(catalog["symbols"], start=1):
        sid = sym_cfg["id"]
        suuid = uuid.uuid5(ns, f"SYMBOL:{sid}").hex
        sym_uuids[sid] = suuid
        esym_files[f"SYMBOL/{suuid}.esym"] = make_esym(sym_cfg)
        symbols_meta[suuid] = {
            "uuid": suuid,
            "path": lib_path_tag,
            "ticket": 10 + idx,
            "updateTime": DETERMINISTIC_TS_MS,
            "createTime": DETERMINISTIC_TS_MS,
            "title": sid.lower(),
            "display_title": sid,
            "description": sym_cfg["description"],
            "custom_tags": tags_json,
            "source": "",
            "version": catalog["schema_version"],
            "docType": 2,
        }

    footprints_meta: dict[str, dict] = {}
    devices_meta: dict[str, dict] = {}
    efoo_files: dict[str, str] = {}
    manifest_devices: list[dict] = []

    for idx, dev_cfg in enumerate(catalog["devices"], start=1):
        dname = dev_cfg["name"]
        fp_name = dev_cfg["footprint_name"]
        sym_id = dev_cfg["symbol_id"]
        suuid = sym_uuids[sym_id]
        fpuuid = uuid.uuid5(ns, f"FOOTPRINT:{fp_name}").hex
        duuid = uuid.uuid5(ns, f"DEVICE:{dname}").hex

        g = dev_cfg["geometry_mm"]
        # Sanity check: raw pad gap >= 0.40 mm so pre-sync placement never violates spacing rules
        raw_gap = g["pitch"] - (g["pad1_length"] / 2.0 + g["pad2_length"] / 2.0)
        if raw_gap < 0.40:
            raise ValueError(f"{dname}: raw pad gap {raw_gap:.3f} mm < 0.40 mm")

        efoo_txt = make_efoo(fpuuid, fp_name, dev_cfg, mask_exp)
        efoo_files[f"FOOTPRINT/{fpuuid}.efoo"] = efoo_txt

        footprints_meta[fpuuid] = {
            "uuid": fpuuid,
            "path": lib_path_tag,
            "ticket": 50 + idx,
            "updateTime": DETERMINISTIC_TS_MS,
            "createTime": DETERMINISTIC_TS_MS,
            "title": fp_name.lower(),
            "display_title": fp_name,
            "description": f"{dev_cfg['use_case']} (Solder/Paste mask closed, Sync Bridge Copper)",
            "custom_tags": tags_json,
            "source": "",
            "version": catalog["schema_version"],
            "docType": 4,
        }

        devices_meta[duuid] = {
            "uuid": duuid,
            "path": lib_path_tag,
            "attributes": {
                "Add into BOM": "no",
                "Convert to PCB": "yes",
                "Designator": f"{defaults['designator_prefix']}?",
                "Symbol": suuid,
                "Footprint": fpuuid,
                "Name": dev_cfg["display_value"],
                "Value": dev_cfg["display_value"],
                "ADX_Type": "ReducerPad",
                "ADX_Category": dev_cfg["category"],
                "ADX_Wide_mm": f"{g['wide_width']:.2f}",
                "ADX_Thin_mm": f"{g['thin_width']:.2f}",
                "ADX_Pitch_mm": f"{g['pitch']:.2f}",
                "SymbolName": json.dumps({"name": sym_id, "uuid": suuid, "source": ""}, separators=(",", ":")),
                "FootprintName": json.dumps({"name": fp_name, "uuid": fpuuid, "source": ""}, separators=(",", ":")),
            },
            "images": [""],
            "ticket": 100 + idx,
            "updateTime": DETERMINISTIC_TS_MS,
            "createTime": DETERMINISTIC_TS_MS,
            "title": dname.lower(),
            "display_title": dname,
            "description": f"{dev_cfg['use_case']} | BOM=No | Sync Bridge Copper",
            "custom_tags": tags_json,
            "source": "",
            "version": catalog["schema_version"],
            "symbol_type": 2,
        }

        manifest_devices.append({
            "name": dname,
            "display_value": dev_cfg["display_value"],
            "category": dev_cfg["category"],
            "device_uuid": duuid,
            "symbol_id": sym_id,
            "symbol_uuid": suuid,
            "footprint_name": fp_name,
            "footprint_uuid": fpuuid,
            "geometry_mm": g,
            "raw_pad_gap_mm": round(raw_gap, 3),
            "tier_from": dev_cfg["tier_from"],
            "tier_to": dev_cfg["tier_to"],
        })

    device_json = {
        "devices": devices_meta,
        "symbols": symbols_meta,
        "footprints": footprints_meta,
    }

    LIB_DIR.mkdir(parents=True, exist_ok=True)
    # Write deterministic ZIP (fixed timestamps)
    with zipfile.ZipFile(OUT_ELIBZ, "w", compression=zipfile.ZIP_DEFLATED) as z:
        def write_det(arcname: str, content: str) -> None:
            zi = zipfile.ZipInfo(arcname, date_time=(2026, 12, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, content.encode("utf-8"))

        for arc, txt in sorted(esym_files.items()):
            write_det(arc, txt)
        for arc, txt in sorted(efoo_files.items()):
            write_det(arc, txt)
        write_det("device.json", json.dumps(device_json, indent=2, ensure_ascii=False) + "\n")

    elibz_sha256 = hashlib.sha256(OUT_ELIBZ.read_bytes()).hexdigest()

    # Built-in self-verification of generated .elibz
    verify_generated_elibz(OUT_ELIBZ, expected_devices=len(catalog["devices"]), expected_symbols=len(catalog["symbols"]))

    manifest = {
        "schema_version": catalog["schema_version"],
        "library_name": catalog["library_name"],
        "elibz_file": "adx_reducer_pad.elibz",
        "elibz_bytes": OUT_ELIBZ.stat().st_size,
        "elibz_sha256": elibz_sha256,
        "symbols": [{"id": k, "uuid": v} for k, v in sym_uuids.items()],
        "devices": manifest_devices,
    }
    OUT_MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def verify_generated_elibz(elibz_path: pathlib.Path, expected_devices: int, expected_symbols: int) -> None:
    with zipfile.ZipFile(elibz_path, "r") as z:
        names = set(z.namelist())
        dj = json.loads(z.read("device.json").decode("utf-8"))
        assert len(dj["devices"]) == expected_devices, "Device count mismatch"
        assert len(dj["symbols"]) == expected_symbols, "Symbol count mismatch"
        assert len(dj["footprints"]) == expected_devices, "Footprint count mismatch"

        for duuid, dev in dj["devices"].items():
            attrs = dev["attributes"]
            assert attrs["Add into BOM"] == "no", f"{duuid}: Add into BOM must be no"
            assert attrs["Convert to PCB"] == "yes", f"{duuid}: Convert to PCB must be yes"
            assert attrs["Designator"] == "NT?", f"{duuid}: Designator must be NT?"
            assert f"SYMBOL/{attrs['Symbol']}.esym" in names, f"{duuid}: missing .esym"
            assert f"FOOTPRINT/{attrs['Footprint']}.efoo" in names, f"{duuid}: missing .efoo"

        for fpuuid in dj["footprints"]:
            efoo = z.read(f"FOOTPRINT/{fpuuid}.efoo").decode("utf-8")
            pads = []
            for ln in efoo.splitlines():
                arr = json.loads(ln)
                kind = arr[0]
                if kind == "PAD":
                    pads.append(arr)
                    # Check solder/paste mask closed (-3937.008)
                    for idx in (17, 18, 19, 20):
                        assert arr[idx] <= -3000, f"{fpuuid}: pad mask expansion not closed at index {idx}"
                elif kind in ("POLY", "FILL"):
                    layer_id = arr[4]
                    assert layer_id not in (1, 2, 3, 4, 7, 8), f"{fpuuid}: forbidden primitive on layer {layer_id}"
            assert len(pads) == 2, f"{fpuuid}: expected exactly 2 pads, got {len(pads)}"


if __name__ == "__main__":
    m = build()
    print(f"[BUILD OK] {OUT_ELIBZ} ({m['elibz_bytes']} bytes, sha256={m['elibz_sha256'][:16]}...)")
    for d in m["devices"]:
        print(f"  - {d['name']:18s} | fp={d['footprint_name']:21s} | gap={d['raw_pad_gap_mm']:.3f}mm | uuid={d['device_uuid']}")
