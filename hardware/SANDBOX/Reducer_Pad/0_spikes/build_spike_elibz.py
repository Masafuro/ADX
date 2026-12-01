#!/usr/bin/env python3
"""
Generate a valid EasyEDA Pro .elibz containing 2 custom Reducer Pad devices:
  1) ADX_RED_150_020_SYNC  (Pads only: asymmetric 1.50mm / 0.20mm, solder & paste mask closed, Top Assembly trapezoid)
  2) ADX_RED_150_020_EMBED (Same + embedded FILL on Layer 1 to test footprint-embedded bridge copper behavior)
"""
import json
import pathlib
import time
import uuid
import zipfile

SPIKE_DIR = pathlib.Path(__file__).resolve().parent
REF_ELIBZ = SPIKE_DIR / "ref_C17477.elibz"
OUT_ELIBZ = SPIKE_DIR / "adx_reducer_spike.elibz"

# Extract standard LAYER / LAYER_PHYS / PREFERENCE headers from ref_C17477.elibz
with zipfile.ZipFile(REF_ELIBZ) as z:
    ref_efoo = z.read("FOOTPRINT/ccc4e0b0d3734ba393745f2774fd8d65.efoo").decode("utf-8")

layer_lines = [
    ln for ln in ref_efoo.splitlines()
    if ln.startswith('["LAYER"') or ln.startswith('["ACTIVE_LAYER"') or ln.startswith('["LAYER_PHYS"') or ln.startswith('["PREFERENCE"') or ln.startswith('["CANVAS"')
]

NS = uuid.UUID("a1b2c3d4-e5f6-4789-abcd-ef0123456789")
SYM_UUID = uuid.uuid5(NS, "ADX_SYM_REDUCER_2P").hex
FP_SYNC_UUID = uuid.uuid5(NS, "ADX_FP_RED_150_020_SYNC").hex
FP_EMBED_UUID = uuid.uuid5(NS, "ADX_FP_RED_150_020_EMBED").hex
DEV_SYNC_UUID = uuid.uuid5(NS, "ADX_RED_150_020_SYNC").hex
DEV_EMBED_UUID = uuid.uuid5(NS, "ADX_RED_150_020_EMBED").hex

now_ms = int(time.time() * 1000)

# Custom Trapezoid Symbol (.esym, EasyEDA Pro 1.1 format)
# Pin 1 (Left, Wide): x=-20, y=0, length=10, rot=0  -> tip at (-20,0), body at (-10,0)
# Pin 2 (Right, Thin): x=+20, y=0, length=10, rot=180 -> tip at (+20,0), body at (+10,0)
# Trapezoid body: (-10,7) -> (10,2.5) -> (10,-2.5) -> (-10,-7) -> (-10,7)
esym_lines = [
    ["DOCTYPE", "SYMBOL", "1.1"],
    ["HEAD", {"originX": 0, "originY": 0, "version": "2", "symbolType": 2}],
    ["PART", "ADX_RED_2P.1", {"BBOX": [-10, -7, 10, 7]}],
    ["FONTSTYLE", "st_pin", None, "#000000", "Arial", 8, 0, 0, 0, 0, 2, 0],
    ["FONTSTYLE", "st_des", None, "#8800AA", "Arial", 8, 0, 0, 0, 0, 2, 0],
    ["LINESTYLE", "st_body", "#8800AA", 0, "#F3E5F5", 1.5, 1],
    # Pin 1 (Wide)
    ["PIN", "e1", 1, None, -20, 0, 10, 0, "#8800AA", 0, 0],
    ["ATTR", "e2", "e1", "NAME", "W", 0, 0, None, None, 0, "st_pin", 0],
    ["ATTR", "e3", "e1", "NUMBER", "1", 0, 0, None, None, 0, "st_pin", 0],
    ["ATTR", "e4", "e1", "Pin Type", "PASSIVE", 0, 0, None, None, 0, "st_pin", 0],
    # Pin 2 (Thin)
    ["PIN", "e5", 1, None, 20, 0, 10, 180, "#8800AA", 0, 0],
    ["ATTR", "e6", "e5", "NAME", "T", 0, 0, None, None, 0, "st_pin", 0],
    ["ATTR", "e7", "e5", "NUMBER", "2", 0, 0, None, None, 0, "st_pin", 0],
    ["ATTR", "e8", "e5", "Pin Type", "PASSIVE", 0, 0, None, None, 0, "st_pin", 0],
    # Trapezoid body (closed polygon)
    ["POLY", "e9", [-10, 7, 10, 2.5, 10, -2.5, -10, -7], 1, "st_body", 0],
    ["ATTR", "e10", "", "Designator", "NT?", 0, 1, -10, 10, 0, "st_des", 0],
]
esym_txt = "\n".join(json.dumps(x, separators=(",", ":")) for x in esym_lines) + "\n"


def make_efoo(uuid: str, title: str, include_fill: bool) -> str:
    # 1 mm = 39.3700787 mil
    # Pad 1 (Wide 1.50 mm): center (-25, 0), width=24 mil (0.61mm), height=59.055 mil (1.50mm)
    # Pad 2 (Thin 0.20 mm): center (+25, 0), width=16 mil (0.41mm), height=7.874 mil (0.20mm)
    # SolderMask & PasteMask = -3937.008 mil -> 100% solder-mask covered, zero paste!
    lines = [
        json.dumps(["DOCTYPE", "FOOTPRINT", "1.8"], separators=(",", ":")),
        json.dumps(["HEAD", {"editorVersion": "2.2.C", "importFlag": 0, "uuid": uuid, "title": title, "source": ""}], separators=(",", ":")),
        *layer_lines,
        # Hidden Designator on Top Assembly (Layer 9) so zero silkscreen clutter!
        json.dumps(["ATTR", "e1", 0, "", 9, None, None, "Designator", "NT?", 0, 0, "default", 35, 4, 0, 0, 3, 0, 0, 0, 0, False], separators=(",", ":")),
        # Trapezoid outline on Top Assembly (Layer 9)
        json.dumps(["POLY", "e2", 0, "", 9, 4, [-37, -29.528, "L", -25, -29.528, 25, -3.937, 33, -3.937, 33, 3.937, 25, 3.937, -25, 29.528, -37, 29.528, -37, -29.528], 0], separators=(",", ":")),
        # Pad 1 (Wide 1.50mm)
        json.dumps(["PAD", "e3", 0, "", 1, "1", -25, 0, 0, None, ["RECT", 24, 59.055, 0], [], 0, 0, 0, 1, 0, -3937.008, -3937.008, -3937.008, -3937.008, 0], separators=(",", ":")),
        # Pad 2 (Thin 0.20mm)
        json.dumps(["PAD", "e4", 0, "", 1, "2", 25, 0, 0, None, ["RECT", 16, 7.874, 0], [], 0, 0, 0, 1, 0, -3937.008, -3937.008, -3937.008, -3937.008, 0], separators=(",", ":")),
    ]
    if include_fill:
        # Solid copper trapezoid on Layer 1 inside footprint
        lines.append(
            json.dumps(["FILL", "e5", 0, "", 1, 0.2, 0, [[-25, -29.528, "L", 25, -3.937, 25, 3.937, -25, 29.528, -25, -29.528]], 0], separators=(",", ":"))
        )
    return "\n".join(lines) + "\n"


device_json = {
    "devices": {
        DEV_SYNC_UUID: {
            "uuid": DEV_SYNC_UUID,
            "path": "adx_reducer_pad_lib",
            "attributes": {
                "Add into BOM": "no",
                "Convert to PCB": "yes",
                "Designator": "NT?",
                "Symbol": SYM_UUID,
                "Footprint": FP_SYNC_UUID,
                "Name": "ADX_RED_150_020_SYNC",
                "ADX_Type": "ReducerPad",
                "ADX_Wide_mm": "1.50",
                "ADX_Thin_mm": "0.20",
                "SymbolName": json.dumps({"name": "ADX_SYM_REDUCER_2P", "uuid": SYM_UUID, "source": ""}),
                "FootprintName": json.dumps({"name": "ADX_FP_RED_150_020_SYNC", "uuid": FP_SYNC_UUID, "source": ""}),
            },
            "images": [""],
            "ticket": 100,
            "updateTime": now_ms,
            "createTime": now_ms,
            "title": "adx_red_150_020_sync",
            "display_title": "ADX_RED_150_020_SYNC",
            "description": "ADX Logical Reducer Pad 1.50mm -> 0.20mm (Sync Bridge Copper)",
            "custom_tags": json.dumps(["ADX", "ReducerPad"]),
            "source": "",
            "version": "1",
            "symbol_type": 2,
        },
        DEV_EMBED_UUID: {
            "uuid": DEV_EMBED_UUID,
            "path": "adx_reducer_pad_lib",
            "attributes": {
                "Add into BOM": "no",
                "Convert to PCB": "yes",
                "Designator": "NT?",
                "Symbol": SYM_UUID,
                "Footprint": FP_EMBED_UUID,
                "Name": "ADX_RED_150_020_EMBED",
                "ADX_Type": "ReducerPad",
                "ADX_Wide_mm": "1.50",
                "ADX_Thin_mm": "0.20",
                "SymbolName": json.dumps({"name": "ADX_SYM_REDUCER_2P", "uuid": SYM_UUID, "source": ""}),
                "FootprintName": json.dumps({"name": "ADX_FP_RED_150_020_EMBED", "uuid": FP_EMBED_UUID, "source": ""}),
            },
            "images": [""],
            "ticket": 101,
            "updateTime": now_ms,
            "createTime": now_ms,
            "title": "adx_red_150_020_embed",
            "display_title": "ADX_RED_150_020_EMBED",
            "description": "ADX Logical Reducer Pad 1.50mm -> 0.20mm (Embedded Copper Test)",
            "custom_tags": json.dumps(["ADX", "ReducerPad"]),
            "source": "",
            "version": "1",
            "symbol_type": 2,
        },
    },
    "symbols": {
        SYM_UUID: {
            "uuid": SYM_UUID,
            "path": "adx_reducer_pad_lib",
            "ticket": 10,
            "updateTime": now_ms,
            "createTime": now_ms,
            "title": "adx_sym_reducer_2p",
            "display_title": "ADX_SYM_REDUCER_2P",
            "description": "ADX Logical Reducer Pad Symbol (Pin1=Wide, Pin2=Thin)",
            "custom_tags": json.dumps(["ADX", "ReducerPad"]),
            "source": "",
            "version": "1",
            "docType": 2,
        }
    },
    "footprints": {
        FP_SYNC_UUID: {
            "uuid": FP_SYNC_UUID,
            "path": "adx_reducer_pad_lib",
            "ticket": 20,
            "updateTime": now_ms,
            "createTime": now_ms,
            "title": "adx_fp_red_150_020_sync",
            "display_title": "ADX_FP_RED_150_020_SYNC",
            "description": "ADX Reducer Pad Footprint 1.50->0.20mm (Pads only, mask closed)",
            "custom_tags": json.dumps(["ADX", "ReducerPad"]),
            "source": "",
            "version": "1",
            "docType": 4,
        },
        FP_EMBED_UUID: {
            "uuid": FP_EMBED_UUID,
            "path": "adx_reducer_pad_lib",
            "ticket": 21,
            "updateTime": now_ms,
            "createTime": now_ms,
            "title": "adx_fp_red_150_020_embed",
            "display_title": "ADX_FP_RED_150_020_EMBED",
            "description": "ADX Reducer Pad Footprint 1.50->0.20mm (Embedded fill test)",
            "custom_tags": json.dumps(["ADX", "ReducerPad"]),
            "source": "",
            "version": "1",
            "docType": 4,
        },
    },
}

with zipfile.ZipFile(OUT_ELIBZ, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"SYMBOL/{SYM_UUID}.esym", esym_txt)
    z.writestr(f"FOOTPRINT/{FP_SYNC_UUID}.efoo", make_efoo(FP_SYNC_UUID, "ADX_FP_RED_150_020_SYNC", False))
    z.writestr(f"FOOTPRINT/{FP_EMBED_UUID}.efoo", make_efoo(FP_EMBED_UUID, "ADX_FP_RED_150_020_EMBED", True))
    z.writestr("device.json", json.dumps(device_json, indent=2, ensure_ascii=False))

print(f"Built {OUT_ELIBZ} ({OUT_ELIBZ.stat().st_size} bytes)")
