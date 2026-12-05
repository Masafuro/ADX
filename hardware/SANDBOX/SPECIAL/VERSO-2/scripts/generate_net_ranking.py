#!/usr/bin/env python3
"""
Gate 5 (5_route): Strict No-Tie Net Ranking (#01 -> #71) & Routing Instruction Generator (VERSO-2)

Inputs:
  - 3_nets/net_rules.json (16 NetClasses, 4 DiffPairs, TOPO-01..06)
  - 3_nets/net_inventory.json (domains & pin lists)
  - 4_preplace/preplace_report.json (frozen G4 64x110mm live pad coordinates)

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

# Strict No-Tie Priority Class Order:
#   B1_CRITICAL    : XTAL_12M, USB_DIFF_HOST/ISO, ANA_HV_60V (0-via Top L1 critical!)
#   B2_ANALOG      : ANA_HI_Z (0-via quiet AFE/ADC!)
#   B3_DIGITAL     : USB_VBUS_PIN + SPI_ADC + STD_SIG_HOST/ISO (clean QFN-60 signal fanout first!)
#   B4_POWER       : DC power distribution trunks on L3 Inner2 Power Layer (with per-pad QFN-60 inward/outward escape!)
CLASS_ORDER = [
    ("XTAL_12M",      1, "B1_CRITICAL", "L1_TOP_0VIA"),
    ("USB_DIFF_HOST", 1, "B1_CRITICAL", "L1_TOP_DIFF90"),
    ("USB_DIFF_ISO",  1, "B1_CRITICAL", "L1_TOP_DIFF90"),
    ("ANA_HV_60V",    1, "B1_CRITICAL", "L1_TOP_HV"),
    ("ANA_HI_Z",      2, "B2_ANALOG",   "L1_L4_ANALOG"),
    ("PWR_VBUS_HOST", 3, "B3_DIGITAL",  "L1_L3_PWR"),
    ("SPI_ADC",       3, "B3_DIGITAL",  "L1_L3_L4_BUS"),
    ("STD_SIG_HOST",  3, "B3_DIGITAL",  "L1_L3_L4_STD"),
    ("STD_SIG_ISO",   3, "B3_DIGITAL",  "L1_L3_L4_STD"),
    ("PWR_MCU_FIN",   4, "B4_POWER",    "L3_L4_PWR"),
    ("PWR_5V_HOST",   4, "B4_POWER",    "L1_L3_PWR"),
    ("PWR_5V_ISO",    4, "B4_POWER",    "L1_L3_PWR"),
    ("PWR_3V3_ANA",   4, "B4_POWER",    "L1_L3_PWR"),
    ("PWR_3V3_DIG",   4, "B4_POWER",    "L3_L4_PWR"),
]

# Explicit sub-ordering within critical classes (keeps diff pairs consecutive & SMPS loop first!)
NET_SUB_PRIORITY = {
    "XTAL_XIN": 1, "XTAL_XOUT": 2, "XTAL_XOUT_RAW": 3,
    "USB_OTG_DP": 1, "USB_OTG_DM": 2,
    "USB_UDP_ISO": 3, "USB_UDM_ISO": 4,
    "USB_DDP_ISO": 1, "USB_DDM_ISO": 2,
    "USB_ISO_DP": 3, "USB_ISO_DM": 4,
    "J1_V_OHM": 1, "VDIV_HV_MID": 2, "OHM_PROT_MID": 3, "OHM_SW_HV": 4,
    # Analog critical inputs first
    "ADC_AIN0P": 1, "ADC_AIN0N": 2, "ADC_AIN1P": 3, "ADC_AIN2P": 4,
    "V_DIV": 5, "V_CLAMP": 6, "V_CLAMP_PROT": 7, "V_CLAMP_BUF": 8,
    "OHM_SW_LO": 9, "OHM_SW_HI": 10, "V_EX_DIV": 11, "ADC_CAP_1V8": 12,
    # RP2354A SMPS monotonic left-to-right P48 (LX) -> P49 (VIN) -> P50 (DVDD) -> P46 (AVDD) -> IOVDD!
    "MCU_VREG_LX": 1, "MCU_VREG_VIN": 2, "MCU_DVDD_1V1": 3, "MCU_VREG_AVDD": 4, "MCU_IOVDD": 5,
    "5V_OTG_RAW": 1, "5V_OTG_LIM": 2, "USB_ISO_VDD1": 3,
    "5V_ISO": 1, "5V_ISO_FILT": 2,
    "3V3_ANA": 1, "V_EX": 2,
    # Proven 7/7 Pass-0 SPI_ADC order (CS_N & MISO first, then RST/DRDY/CLKIN/MOSI/SCK)!
    "ADC_CS_N": 1, "ADC_MISO": 2, "ADC_RST_N": 3, "ADC_DRDY_N": 4, "ADC_CLKIN": 5, "ADC_MOSI": 6, "ADC_SCK": 7,
    # Non-crossing top-right gateway order (BUZZ_N inner -> BUZZ_P middle -> OHM_RANGE_HI outer -> OHM_EN!)
    "BUZZ_N": 1, "BUZZ_P": 2, "OHM_RANGE_HI": 3, "OHM_EN": 4, "SWD_DIO": 5, "MCU_RUN": 6, "SWD_CLK": 7,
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

    assert len(ranked) == 71, f"Expected 71 non-GND nets, got {len(ranked)}"

    out_json = {
        "schema_version": "1.0",
        "project": rep["project"],
        "board_mm": [64.0, 110.0],
        "layer_policy": {
            "L1_Top (1)": "Primary SMD routing & critical Top-only nets (XTAL_12M, USB_DIFF_HOST/ISO, ANA_HV_60V, MCU_VREG_LX)",
            "L2_Inner1 (15)": "SACRED SOLID GND REFERENCE PLANE (GND_OTG Y<22.0, GND_ISO Y>28.0, cutouts under VREG_LX & 499k HV divider in G6) — ZERO SIGNAL TRACES",
            "L3_Inner2 (16)": "Power rails & Horizontal (X-preferred) signal highways",
            "L4_Bottom (2)": "Vertical (Y-preferred) signal highways & clean orthogonal escapes",
        },
        "source_sheets_sha256": rep["source_sheets_sha256"],
        "total_non_gnd_nets": len(ranked),
        "batches": {
            b: [r["rank"] for r in ranked if r["batch"] == b]
            for b in ["B1_CRITICAL", "B2_ANALOG", "B3_DIGITAL", "B4_POWER"]
        },
        "ranked_nets": ranked,
    }
    (OUT_DIR / "net_ranking.json").write_text(json.dumps(out_json, indent=2) + "\n", encoding="utf-8")

    lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 5（`5_route/`）厳密 Net Ranking（`#01 → #71`）＆ 4 層配線指針",
        "",
        f"- **対象プロジェクト**: `{rep['project']}`（`64.0 × 110.0 mm`・4 層 `JLC04161H-7628`）",
        "- **4 層スタック配線方針（厳守）**:",
        "  - **`L1 Top (ID=1)`**: 最重要ネット（`XTAL_12M`, `USB_DIFF_HOST/ISO`, `ANA_HV_60V`, `MCU_VREG_LX`）および SMD 局所配線",
        "  - **`L2 Inner1 (ID=15)`**: **連続ソリッド GND 基準プレーン聖域（信号配線 `0` 本厳守）**",
        "  - **`L3 Inner2 (ID=16)`**: 電源幹線および水平（X 優先）幹線",
        "  - **`L4 Bottom (ID=2)`**: 垂直（Y 優先）幹線・制御配線",
        "- **不変条件**: 絶縁バリア（`Y = 22.0 .. 28.0 mm`、`PS0501` ノッチ `Y = 24.85 .. 25.15 mm`）銅箔侵入 **`0`**・Constraint Region **`0`**・全ビア `>= 0.30 mm`・全 3 点 `NT*` 橋接同期。",
        "",
        "## バッチ構成サマリー",
        "",
        "| Batch | Rank 範囲 | ネット数 | 主対象 NetClass |",
        "| :--- | :-: | :-: | :--- |",
    ]
    for b, desc in [
        ("B1_CRITICAL", "XTAL_12M (3), USB_DIFF_HOST/ISO (4対=8), ANA_HV_60V (4)"),
        ("B2_ANALOG",   "ANA_HI_Z (12本: 24-bit ADC 入力, V_DIV, V_CLAMP, 抵抗レンジ)"),
        ("B3_DIGITAL",  "PWR_VBUS_HOST (1), SPI_ADC (7), STD_SIG_HOST (5), STD_SIG_ISO (18) — QFN-60 信号ファンアウト優先"),
        ("B4_POWER",    "PWR_MCU_FIN (5), PWR_5V_HOST (3), PWR_5V_ISO (2), PWR_3V3_ANA (2), PWR_3V3_DIG (1) — L3 電源幹線"),
    ]:
        rs = out_json["batches"][b]
        lines.append(f"| **`{b}`** | `#{rs[0]:02d} .. #{rs[-1]:02d}` | **{len(rs)}** | {desc} |")

    lines += [
        "",
        "## 全 71 非 GND ネット厳密序列（同率なし `#01 → #71`）",
        "",
        "| Rank | Batch | Net | Domain | NetClass | Pins | MST (mm) | Width Min/Def (mm) | Clr (mm) |",
        "| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: |",
    ]
    for r in ranked:
        lines.append(
            f"| `#{r['rank']:02d}` | `{r['batch']}` | `{r['net']}` | `{r['domain']}` | `{r['net_class']}` | "
            f"{r['pin_count']} | {r['mst_mm']:.1f} | `{r['min_w_mm']:.2f}/{r['def_w_mm']:.2f}` | `{r['clr_mm']:.2f}` |"
        )
    (OUT_DIR / "routing_instruction.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote 5_route/net_ranking.json & 5_route/routing_instruction.md ({len(ranked)} non-GND nets).")
    for b, rs in out_json["batches"].items():
        print(f"  {b:<12}: #{rs[0]:02d}..#{rs[-1]:02d} ({len(rs):2d} nets)")

if __name__ == "__main__":
    main()
