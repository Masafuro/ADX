#!/usr/bin/env python3
"""
Gate 5 (5_route): Strict No-Tie Net Ranking (#01 -> #214) & Routing Instruction Generator (VERSO-4)

Inputs:
  - 3_nets/net_rules.json (16 NetClasses, 6 DiffPairs, TOPO-01..12)
  - 3_nets/net_inventory.json (domains & pin lists)
  - 4_preplace/preplace_report.json (frozen G4 92x100mm live pad coordinates)

Outputs:
  - 5_route/net_ranking.json
  - 5_route/routing_instruction.md
"""
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "3_nets" / "net_rules.json"
INV_PATH = ROOT / "3_nets" / "net_inventory.json"
REPORT_PATH = ROOT / "4_preplace" / "preplace_report.json"
OUT_DIR = ROOT / "5_route"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Strict No-Tie Priority Class Order (exact electrical & spatial hierarchy)
CLASS_ORDER = [
    ("SHUNT_4A",       1, "B1_CRITICAL", "L1_TOP_HEAVY"),
    ("SHUNT_MID_4A",   1, "B1_CRITICAL", "L1_TOP_HEAVY"),
    ("XTAL_12M",       1, "B1_CRITICAL", "L1_TOP_0VIA"),
    ("USB_DIFF_90R",   1, "B1_CRITICAL", "L1_TOP_DIFF90"),
    ("KELVIN_SENSE",   1, "B1_CRITICAL", "L1_TOP_KELVIN"),
    ("HV_60V_AFE",     1, "B1_CRITICAL", "L1_TOP_HV"),
    ("AFE_AWG_ANALOG", 2, "B2_ANALOG",   "L1_L4_ANALOG"),
    ("POWER_FINE_MCU", 3, "B3_POWER",    "L1_L3_PWR"),
    ("POWER_OTG_IN",   3, "B3_POWER",    "L1_L3_PWR"),
    ("POWER_5V_TRUNK", 3, "B3_POWER",    "L1_L3_PWR"),
    ("POWER_ANA_3V3",  3, "B3_POWER",    "L1_L3_PWR"),
    ("POWER_ISO_BUS",  3, "B3_POWER",    "L3_L4_PWR"),
    ("HS_ADC_DAC_LA",  4, "B4_HS_BUS",   "L1_L3_L4_BUS"),
    ("CTRL_RELAY_STD", 5, "B5_CTRL",     "L1_L3_L4_STD"),
]

# Explicit sub-ordering within critical classes (ensures diff pairs stay consecutive!)
NET_SUB_PRIORITY = {
    "I_IN_RAW": 1, "I_SHUNT_HI_P": 2, "I_SHUNT_MID": 3,
    "XTAL_XIN": 1, "XTAL_XOUT": 2, "XTAL_OSC2": 3,
    "USB_OTG_DP_RAW": 1, "USB_OTG_DM_RAW": 2,
    "USB_OTG_DP": 3, "USB_OTG_DM": 4,
    "USB_ISO_UDP": 5, "USB_ISO_UDM": 6,
    "USB_ISO_DDP": 7, "USB_ISO_DDM": 8,
    "USB_ISO_DP": 9, "USB_ISO_DM": 10,
    "MCU_USB_DP": 11, "MCU_USB_DM": 12,
    "I_SENSE_HI_P": 1, "I_SENSE_HI_N": 2,
    "I_SENSE_LO_P": 3, "I_SENSE_LO_N": 4,
    "CH1_DMM_IN": 5, "CH2_DMM_IN": 6, "VREF_NR": 7,
    # SMPS switching loop first in Tier 3
    "MCU_VREG_LX": 1, "1V1_DVDD": 2, "MCU_VREG_VIN": 3,
    "LM27762_C1P": 4, "LM27762_C1N": 5, "LM27762_CP": 6,
    "LM27762_FBP": 7, "LM27762_FBN": 8, "LM27762_VIN": 9, "LM27762_VOUTP": 10,
    # Clocks first in Tier 4
    "ADC_CLK": 1, "ADC1_CLK_DAMP": 2, "ADC2_CLK_DAMP": 3,
    "DAC_CLK": 4, "DAC_CLK_DAMP": 5, "DMM_CLKIN": 6,
    "SPI1_SCK": 7, "SPI1_MOSI": 8, "SPI1_MISO": 9,
}

def mst_len(pts):
    n = len(pts)
    if n < 2:
        return 0.0
    vis = [False] * n
    vis[0] = True
    tot = 0.0
    for _ in range(n - 1):
        bd, bj = 1e18, -1
        for i in range(n):
            if not vis[i]: continue
            for j in range(n):
                if vis[j]: continue
                d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                if d < bd:
                    bd, bj = d, j
        vis[bj] = True
        tot += bd
    return tot

def main():
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    inv = json.loads(INV_PATH.read_text(encoding="utf-8"))
    rep = json.loads(REPORT_PATH.read_text(encoding="utf-8"))

    nets_raw = inv["nets"]
    net_dom = {k: v["domain"] for k, v in nets_raw.items()} if isinstance(nets_raw, dict) else {
        (n.get("net") or n.get("name")): n["domain"] for n in nets_raw
    }

    pads_by_net = defaultdict(list)
    for c in rep["result"]["placedReadback"]:
        for p in c["pads"]:
            if p["net"]:
                pads_by_net[p["net"]].append({
                    "ref": c["ref"], "pin": p["num"], "x": p["x_mm"], "y": p["y_mm"]
                })

    cls_meta = {nc["name"]: nc for nc in rules["net_classes"]}
    ranked = []
    rank_idx = 0
    for cls_name, tier, batch, strategy in CLASS_ORDER:
        nc = cls_meta[cls_name]
        c_nets = list(nc["nets"])
        # Deterministic No-Tie sort inside class: explicit sub-priority -> shorter MST first (tight loops first!) -> net name
        def sort_k(nn):
            pts = [(p["x"], p["y"]) for p in pads_by_net[nn]]
            ml = mst_len(pts)
            return (NET_SUB_PRIORITY.get(nn, 100), round(ml, 3), nn)
        c_nets.sort(key=sort_k)
        for nn in c_nets:
            rank_idx += 1
            pts = [(p["x"], p["y"]) for p in pads_by_net[nn]]
            ranked.append({
                "rank": rank_idx,
                "net": nn,
                "domain": net_dom.get(nn, "ISO_MEAS"),
                "tier": tier,
                "batch": batch,
                "net_class": cls_name,
                "strategy": strategy,
                "pin_count": len(pts),
                "mst_mm": round(mst_len(pts), 2),
                "min_w_mm": nc["trace_width_mm"]["min"],
                "def_w_mm": nc["trace_width_mm"]["default"],
                "max_w_mm": nc["trace_width_mm"]["max"],
                "clr_mm": nc["routing_clearance_mm"],
                "pad_clr_mm": nc["pad_fanout_clearance_mm"],
                "via_od_mm": nc["via_mm"]["od"],
                "via_drill_mm": nc["via_mm"]["drill"],
            })

    assert len(ranked) == 214, f"Expected 214 non-GND nets, got {len(ranked)}"

    out_json = {
        "schema_version": "1.0",
        "project": rep["project"],
        "board_mm": [92.0, 100.0],
        "layer_policy": {
            "L1_Top (1)": "Primary SMD routing & critical Top-only nets (SHUNT_4A, XTAL_12M, USB_DIFF_90R, KELVIN_SENSE, HV_60V_AFE)",
            "L2_Inner1 (15)": "SACRED SOLID GND REFERENCE PLANE (GND_OTG Y<15.5, GND_ISO Y>20.5, voided under 1M Ohm S22/S23) — ZERO SIGNAL TRACES",
            "L3_Inner2 (16)": "Power rails & Horizontal (X-preferred) signal highways",
            "L4_Bottom (2)": "Vertical (Y-preferred) signal highways & clean orthogonal escapes",
        },
        "source_sheets_sha256": rep["source_sheets_sha256"],
        "total_non_gnd_nets": len(ranked),
        "batches": {
            b: [r["rank"] for r in ranked if r["batch"] == b]
            for b in ["B1_CRITICAL", "B2_ANALOG", "B3_POWER", "B4_HS_BUS", "B5_CTRL"]
        },
        "ranked_nets": ranked,
    }
    (OUT_DIR / "net_ranking.json").write_text(json.dumps(out_json, indent=2) + "\n", encoding="utf-8")

    # Write human-readable routing_instruction.md
    lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 5（`5_route/`）厳密 Net Ranking（`#01 → #214`）＆ 4 層配線指針",
        "",
        f"- **対象プロジェクト**: `{rep['project']}`（`92.0 × 100.0 mm`・4 層 `JLC04161H-7628`）",
        "- **4 層スタック配線方針（厳守）**:",
        "  - **`L1 Top (ID=1)`**: 重要ネット（`SHUNT_4A`, `XTAL_12M`, `USB_DIFF_90R`, `KELVIN_SENSE`, `HV_60V_AFE`）および SMD 局所配線",
        "  - **`L2 Inner1 (ID=15)`**: **連続ソリッド GND 基準プレーン聖域（信号配線 `0` 本厳守）**",
        "  - **`L3 Inner2 (ID=16)`**: 電源幹線および水平（X 優先）高速バス幹線",
        "  - **`L4 Bottom (ID=2)`**: 垂直（Y 優先）高速バス・制御幹線",
        "- **不変条件**: 絶縁バリア（`Y = 15.5 .. 20.5 mm`）銅箔侵入 **`0`**・Constraint Region **`0`**・全ビア `>= 0.30 mm`・全 10 点 `NT*`/`K_NT*` 橋接同期。",
        "",
        "## バッチ構成サマリー",
        "",
        "| Batch | Rank 範囲 | ネット数 | 主対象 NetClass |",
        "| :--- | :-: | :-: | :--- |",
    ]
    for b, desc in [
        ("B1_CRITICAL", "SHUNT_4A, SHUNT_MID_4A, XTAL_12M, USB_DIFF_90R (6対), KELVIN_SENSE, HV_60V_AFE"),
        ("B2_ANALOG",   "AFE_AWG_ANALOG (33本: CH1/CH2 AFE & 125MSPS AWG)"),
        ("B3_POWER",    "POWER_FINE_MCU, POWER_OTG_IN, POWER_5V_TRUNK, POWER_ANA_3V3, POWER_ISO_BUS (28本)"),
        ("B4_HS_BUS",   "HS_ADC_DAC_LA (67本: 35M ADC×2, 125M DAC, 100M 8ch LA, SPI1, DMM)"),
        ("B5_CTRL",     "CTRL_RELAY_STD (46本: リレーコイル, 74HC595, SWD, BOOTSEL, ブザー)"),
    ]:
        rs = out_json["batches"][b]
        lines.append(f"| **`{b}`** | `#{rs[0]:03d} .. #{rs[-1]:03d}` | **{len(rs)}** | {desc} |")

    lines += [
        "",
        "## 全 214 非 GND ネット厳密序列（同率なし `#01 → #214`）",
        "",
        "| Rank | Batch | Net | Domain | NetClass | Pins | MST (mm) | Width Min/Def (mm) | Clr (mm) |",
        "| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: |",
    ]
    for r in ranked:
        lines.append(
            f"| `#{r['rank']:03d}` | `{r['batch']}` | `{r['net']}` | `{r['domain']}` | `{r['net_class']}` | "
            f"{r['pin_count']} | {r['mst_mm']:.1f} | `{r['min_w_mm']:.2f}/{r['def_w_mm']:.2f}` | `{r['clr_mm']:.2f}` |"
        )
    (OUT_DIR / "routing_instruction.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote 5_route/net_ranking.json & 5_route/routing_instruction.md ({len(ranked)} non-GND nets).")
    for b, rs in out_json["batches"].items():
        print(f"  {b:<12}: #{rs[0]:03d}..#{rs[-1]:03d} ({len(rs):2d} nets)")

if __name__ == "__main__":
    main()
