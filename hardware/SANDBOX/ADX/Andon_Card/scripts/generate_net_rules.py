#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_rules.json and 3_nets/net_review.md (ANDON G3 / PBP v3.0 SSOT).

ADX Andon CARD v2.1 (Full PCBA, 2-layer FR4-TG155 1.6mm 1oz OSP):
  - 11 NetClasses covering 100% of all 50 nets (zero duplicates, zero missing)
  - 2 Differential Pairs (ETH_TX, ETH_RX) for 100BASE-TX
  - True "One Net, One Rule" via 4 NT* Reducer Pads (NT0201, N_NT0301, N_NT0302, NT1601) -> Constraint Region = 0
  - ALL NetClasses enforce min via drill >= 0.30 mm (JLCPCB 2-layer free tier)
  - Priority Tiers (T0..T5) + TOPO-01..08 downstream PCB/EMC/isolation/PCBA contracts
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NETS_DIR = ROOT / "3_nets"
INV_PATH = NETS_DIR / "net_inventory.json"
OUT_JSON = NETS_DIR / "net_rules.json"
OUT_MD = NETS_DIR / "net_review.md"


def main():
    inv = json.loads(INV_PATH.read_text("utf-8"))
    all_nets = {n["net"] for n in inv["nets"]}
    assert len(all_nets) == 50, f"Expected 50 nets, got {len(all_nets)}"

    net_classes = [
        {
            "name": "GND",
            "priority_tier": "T0_PLANE_AND_SANCTUARY",
            "color": "#2E7D32",
            "trace_width_mm": {"min": 0.25, "default": 0.40, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["GND"],
            "rationale": "2-layer Bottom continuous solid GND reference plane (unbroken beneath W5500, ETH_DIFF, 25MHz XTAL, TPS54202 Buck loop; strictly voided >=2.0mm around BMC_ISO secondary on BOTH L1 and L2). min=0.25mm cleanly fits W5500 LQFP-48 0.269mm pads."
        },
        {
            "name": "POWER_2A",
            "priority_tier": "T2_POWER_TRUNK",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 1.00, "default": 1.50, "max": 5.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS"],
            "rationale": "TRUE One-Net-One-Rule 2A-rated 5V (4.5-5.5V) VBUS trunk (default=1.50mm + 2x2 solid Top pour on CN0101.17-20; min=1.00mm cleanly satisfies N_D0101 SOD-123FL 1.001x1.199mm pad with >2.5A 1oz capacity vs 0.40A Card max). Branches isolated via NT0201 & NT1601."
        },
        {
            "name": "POWER_3V3",
            "priority_tier": "T2_POWER_BRANCH",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.40, "default": 0.50, "max": 2.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS_BUCK_IN", "BUCK_SW", "3V3", "3V3_AVDD", "VBUS_LED_IN", "VBUS_LED"],
            "rationale": "Local 3.3V PoL Buck (TPS54202), AVDD filtered trunk, and 5.0V regulated LED trunk (TPS7B6950). Every connected pad (NT*.2=0.400, U1601=0.490, U0201=0.531, U0601=0.599, LED*=1.001) is >=0.40mm. Keep VBUS_LED IR drop <50mV (<0.45R) at 109mA."
        },
        {
            "name": "POWER_W5500",
            "priority_tier": "T2_POWER_W5500",
            "color": "#FB8C00",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.80},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["3V3_W5500_VDD", "3V3_W5500_AVDD", "W5500_TOCAP", "W5500_1V2O"],
            "rationale": "Fine-pitch W5500 LQFP-48 (0.269mm pad) power & internal LDO cap branches isolated downstream of N_NT0301/N_NT0302 (ADX_RED_040_020, Pin2=0.200mm)."
        },
        {
            "name": "ETH_DIFF",
            "priority_tier": "T1_CRITICAL_HS_AND_ISO",
            "color": "#7B1FA2",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["ETH_TXP", "ETH_TXN", "ETH_RXP", "ETH_RXN"],
            "rationale": "100BASE-TX differential pairs between W5500 and HR911105A (2-layer 1.6mm 1oz: 0.22mm width / 0.20mm intra-pair gap / >=0.30mm to other nets, unbroken L2 GND, P2P mismatch <=0.5mm)."
        },
        {
            "name": "XTAL_25M",
            "priority_tier": "T1_CRITICAL_HS_AND_ISO",
            "color": "#00ACC1",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["W5500_XI", "W5500_XO", "XTAL_XO_PIN"],
            "rationale": "W5500 25MHz fundamental crystal oscillator loop (<=10mm ultra-short, unbroken L2 GND sanctuary, >=0.30mm guard clearance, zero noisy trace crossings)."
        },
        {
            "name": "BMC_ISO",
            "priority_tier": "T1_CRITICAL_HS_AND_ISO",
            "color": "#C2185B",
            "trace_width_mm": {"min": 0.40, "default": 0.50, "max": 1.20},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.40,
            "pad_fanout_clearance_mm": 0.25,
            "nets": ["BMC_ISO_A", "BMC_ISO_B"],
            "rationale": "3.75kVrms galvanically isolated secondary dry-contact output (MAX DC 30V / 250mA @ +70C). Intra-pair >=0.40mm; MUST maintain >=2.0mm L1/L2 copper & GND void to ALL primary nets."
        },
        {
            "name": "ETH_SHIELD",
            "priority_tier": "T3_SHIELD_AND_COPLANAR",
            "color": "#5D4037",
            "trace_width_mm": {"min": 0.50, "default": 0.80, "max": 2.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.20,
            "nets": ["ETH_SHIELD"],
            "rationale": "HR911105A metal shell AC-coupled to GND via C0503 (1nF 2kV 1206). Short low-inductance >=0.80mm connection."
        },
        {
            "name": "COPLANAR_SIG",
            "priority_tier": "T3_SHIELD_AND_COPLANAR",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.25, "default": 0.25, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["ADX_P01_EXT_SW", "ADX_P02_BUZZER"],
            "rationale": "ADX-BUS-SPEC-v5.0 coplanar-guarded P01 (AIN/EXT_SW) and P02 (EXTCLK/2.7kHz Buzzer PWM) flanked by CN0101 GND Pins 1, 3, 5."
        },
        {
            "name": "SPI_5MHZ",
            "priority_tier": "T4_SPI_BUS",
            "color": "#3949AB",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.45},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["ADX_P08_W5500_CS", "ADX_P09_SPI_MOSI", "ADX_P10_SPI_MISO", "ADX_P11_SPI_SCK"],
            "rationale": "100% W5500-dedicated 5MHz SPI bus from CN0101 Pins 12-15 to U0301 Pins 32-35 over continuous L2 GND."
        },
        {
            "name": "STD_SIG",
            "priority_tier": "T5_STD_IO_AND_LOCAL",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "ADX_P03_LED_DATA",
                "ADX_P04_BMC_CTRL",
                "ADX_P05_W5500_RST",
                "BMC_GATE",
                "BMC_LED_A",
                "BMC_LED_K",
                "BUCK_BOOT",
                "BUCK_FB",
                "BUZZER_GATE",
                "BUZZER_N",
                "ETH_RX_CT",
                "EXT_SW_TERM",
                "LED1_TO_LED2",
                "LED2_TO_LED3",
                "LED_DIN_5V",
                "LED_DIN_5V_RAW",
                "RJ45_LED_GRN_A",
                "RJ45_LED_YEL_A",
                "W5500_ACTLED",
                "W5500_EXRES1",
                "W5500_LINKLED",
                "W5500_PMODE_HI"
            ],
            "rationale": "Standard 3.3V/5V digital control, 800kbps serial LED chain, Buck FB/BOOT, RJ45 status LEDs, buzzer/BMC primary drive, and EXT_SW filter nodes. Route BUZZER_N at 0.30-0.40mm; keep BUCK_FB short & far from BUCK_SW."
        }
    ]

    differential_pairs = [
        {
            "name": "ETH_TX",
            "positive": "ETH_TXP",
            "negative": "ETH_TXN",
            "trace_width_mm": 0.22,
            "gap_mm": 0.20,
            "max_length_mismatch_mm": 0.50,
            "target_impedance_ohm": 100
        },
        {
            "name": "ETH_RX",
            "positive": "ETH_RXP",
            "negative": "ETH_RXN",
            "trace_width_mm": 0.22,
            "gap_mm": 0.20,
            "max_length_mismatch_mm": 0.50,
            "target_impedance_ohm": 100
        }
    ]

    # Strict 100% coverage & disjointness check
    assigned = []
    for nc in net_classes:
        assert nc["via_mm"]["drill"] >= 0.30, f"PBP v3.0 R5.1 violation: {nc['name']} via drill < 0.30mm!"
        assigned.extend(nc["nets"])
    assert len(assigned) == len(set(assigned)), "Duplicate net across NetClasses!"
    assigned_set = set(assigned)
    missing = all_nets - assigned_set
    extra = assigned_set - all_nets
    assert not missing and not extra, f"NetClass mismatch: missing={missing}, extra={extra}"

    rules = {
        "schema_version": "2.0",
        "pbp_version": "3.0",
        "andon_gate": "G3",
        "project": inv["project"],
        "projectUuid": inv["projectUuid"],
        "source_sheets_sha256": inv["source_sheets_sha256"],
        "manufacturing_target": {
            "mode": "full_pcba",
            "lot_size_prototype": 5,
            "add_into_bom_policy": "78 real components add_into_bom=true; 4 NT* Reducer Pads add_into_bom=false (0 NT* BOM/CPL leaks)"
        },
        "pcb_stackup": {
            "layers": 2,
            "material": "FR4-TG155",
            "thickness_mm": 1.6,
            "copper_oz": {"top": 1.0, "bottom": 1.0},
            "surface_finish": "OSP",
            "layer_plan": {
                "L1_Top": "Single-side Top SMT (74 SMD + 4 THT) + primary routing + VBUS 2x2 pour + Top coplanar GND guard + isolated BMC_ISO island (>=2.0mm void)",
                "L2_Bottom": "Continuous solid GND reference plane (unbroken under W5500/ETH_DIFF/XTAL/Buck; >=2.0mm void under entire BMC_ISO secondary; 100% tented vias)"
            }
        },
        "board_mechanical_ref": {
            "form_factor": "8858 (88.0 x 58.0 mm, C0 corners, origin bottom-left (0,0))",
            "mounting_holes": "4x M3 NPTH Phi3.30mm at (6,6), (6,52), (82,6), (82,52) mm with R=5.0mm keepout",
            "optical_markers": "M1..M4 Official Profile at (6,44), (82,44), (6,14), (82,14) mm (6x6mm keepout)",
            "lightpipe_mounting_holes": "2x NPTH Phi2.2mm (MH0005/MH0006) near 1x3 Patlite column / SPACE band (finalized in G4)",
            "edge_keepout_mm": {"top_bottom_long_edges": 0.508, "left_right_card_guide": 3.1}
        },
        "global_drc_defaults_mm": {
            "min_trace_width": 0.20,
            "default_trace_width": 0.25,
            "min_clearance": 0.18,
            "min_via_od": 0.60,
            "min_via_drill": 0.30,
            "copper_to_board_outline": 0.508
        },
        "net_classes": net_classes,
        "differential_pairs": differential_pairs,
        "net_by_net_clearances": [
            {
                "rule_name": "CLR_BMC_ISO_TO_PRIMARY_2MM",
                "from_class": "BMC_ISO",
                "to_class": "ALL_PRIMARY",
                "clearance_mm": 2.00,
                "cad_enforcement": "Enforced via L1/L2 Keepout Void >=2.0mm around entire BMC secondary domain (U1301.3/4, N_D1501, J1501) + NetClass CLR_BMC_ISO (0.40mm intra-pair).",
                "rationale": "Preserve KAQY212A 3.75kVrms galvanic isolation barrier on 2-layer FR4."
            },
            {
                "rule_name": "CLR_ETH_DIFF_AND_XTAL",
                "from_class": "ETH_DIFF / XTAL_25M",
                "to_class": "ALL_OTHER",
                "clearance_mm": 0.30,
                "cad_enforcement": "Bound via NetClass CLR_ETH_DIFF / CLR_XTAL_25M (0.30mm Track / 0.15mm Pad) + DifferentialPair 0.20mm intra-pair gap.",
                "rationale": "Prevent crosstalk into 100BASE-TX differential pairs and 25MHz fundamental crystal."
            },
            {
                "rule_name": "CLR_POWER_2A_TO_ALL",
                "from_class": "POWER_2A",
                "to_class": "ALL_OTHER",
                "clearance_mm": 0.25,
                "cad_enforcement": "Bound via NetClass CLR_POWER_2A (0.25mm Track / 0.15mm Pad).",
                "rationale": "Electrical/thermal separation for 2A VBUS trunk."
            }
        ],
        "per_net_clearance_overrides": [],
        "region_rules_phase4_5": [],
        "reducer_pad_rules": [
            {
                "ref": "NT0201",
                "device": "ADX_RED_150_040",
                "wide_net": "VBUS",
                "thin_net": "VBUS_BUCK_IN",
                "placement": "Between VBUS trunk/C0101 and S02 TPS54202 input caps (N_C0201/N_C0202)"
            },
            {
                "ref": "N_NT0301",
                "device": "ADX_RED_040_020",
                "wide_net": "3V3",
                "thin_net": "3V3_W5500_VDD",
                "placement": "[NEAR] Between 3V3 rail and W5500 Pin 28 (VDD) + N_C0306 (100nF)"
            },
            {
                "ref": "N_NT0302",
                "device": "ADX_RED_040_020",
                "wide_net": "3V3_AVDD",
                "thin_net": "3V3_W5500_AVDD",
                "placement": "[NEAR] Between FB0301/C0301 (3V3_AVDD) and W5500 AVDD pins (4,8,11,15,17,21) + N_C0302..05"
            },
            {
                "ref": "NT1601",
                "device": "ADX_RED_150_040",
                "wide_net": "VBUS",
                "thin_net": "VBUS_LED_IN",
                "placement": "Between VBUS trunk/C0101 and S16 TPS7B6950 input cap (N_C1601 4.7uF 50V)"
            }
        ],
        "topology_and_dfm_constraints": [
            {
                "id": "TOPO-01",
                "title": "VBUS Entry Surge Sequence & 2x2 Island (S01)",
                "requirement": "CN0101 Hard Lock at (44.0, 51.0) mm. Strict series surge order: CN0101.17-20 (2x2 solid copper island) -> N_D0101 (SMF12A) -> C0101 (10uF) -> NT0201 / NT1601. CN0101 PBT max 220C (post-reflow THT); open latch swing ~58mm."
            },
            {
                "id": "TOPO-02",
                "title": "TPS54202 Buck High-di/dt Loop & FB Isolation (S02)",
                "requirement": "Minimize U0201/N_C0201/N_C0202/N_L0201/N_C0204/N_C0205 loop on Top over unbroken L2 GND. Keep BUCK_FB (R0201/R0202/N_C0207) short & shielded away from BUCK_SW. U0201.5 (EN) strictly isolated (zero stubs/vias)."
            },
            {
                "id": "TOPO-03",
                "title": "W5500 100BASE-TX Differential Pairs & 25MHz Crystal Sanctuary (S03-S05)",
                "requirement": "Unbroken L2 GND beneath W5500, Y0401 (<=10mm from U0301.30/31), ETH_TX+/-, ETH_RX+/- (0.22/0.20mm, P2P <=0.5mm). J0501 (HR911105A) center X <= 67.5mm to clear M3 BR. W5500 MSL-3; HR911105A THT."
            },
            {
                "id": "TOPO-04",
                "title": "1x3 Classic Patlite Column (rot=0 Mandatory) & Low-IR VBUS_LED (S06-S09, S16)",
                "requirement": "LED0701/0801/0901 at X=14.0/20.2/26.4mm (pitch 6.2mm, 1.2mm baffle ribs) strictly rot=0 deg (90/270 causes 6.50>6.20mm pad collision!). Pin 3 chamfer = GND. U1601 (TPS7B6950) same-side caps <=3mm + thermal GND vias; total VBUS_LED IR drop <50mV (<0.45R). XL-5050 MSL-5 & 240+/-5C peak reflow."
            },
            {
                "id": "TOPO-05",
                "title": "3.75kVrms BMC Galvanic Isolation Sanctuary (S13-S15)",
                "requirement": "Strictly enforce >=2.0mm copper/GND void on BOTH L1 and L2 between primary domain and BMC secondary (U1301.3/4, N_D1501, J1501, BMC_ISO_A/B). Strict surge order J1501 -> N_D1501 (<=3mm) -> U1301.3/4. Gap >=1.8mm between J1201 and J1501. G8 silk: MAX DC 30V / 250mA."
            },
            {
                "id": "TOPO-06",
                "title": "Buzzer PWM Loop & EXT_SW Entry ESD Order (S10-S12)",
                "requirement": "Tightly group BZ1001, N_D1001, C1001, Q1101 (route BUZZER_N 0.30-0.40mm); keep BZ1001 away from V-cut & clear Sound Port (+Y); reflow <=250C / No-Clean only. Strict ESD order J1201.1 -> N_D1201 (<=2mm, own GND via) -> R1201/R1202 -> C1201."
            },
            {
                "id": "TOPO-07",
                "title": "Zero Microdrills, 100% Bottom Tenting & NT* Net-Tie Sync",
                "requirement": "All vias strictly >=0.30mm drill (0.60mm OD; POWER_2A/ETH_SHIELD 0.35/0.70mm), 100% Bottom solder-mask tented. All 4 NT* synchronized via sync_reducer_pads.mjs with 0 mask/paste openings and 0 BOM/CPL leaks; add JLCPCB CAM remark."
            },
            {
                "id": "TOPO-08",
                "title": "Firmware Hard Safety Contracts (G8 DEVELOPER_REFERENCE.md)",
                "requirement": "W5500: drive P05 LOW >=1ms (rec 2ms) + wait >=1ms on boot. Buzzer: force P02 LOW when idle/WDT. LEDs: 10MHz T0H=300ns/T1H=700ns/Trst>=120us, IRQ off during 72-bit frame, warm-reset clear (0,0,0)x3. EXT_SW: >=20-50ms SW debounce."
            }
        ]
    }

    OUT_JSON.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({len(net_classes)} NetClasses covering {len(assigned)}/50 nets, {len(differential_pairs)} DiffPairs, Constraint Region=0, all via drills >=0.30mm)")

    # Write human-readable 3_nets/net_review.md
    md = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 3 ネットルール・優先度ティア・制約レビュー書（`net_review.md`）",
        "",
        f"- **対象プロジェクト**: `{inv['project']}`（全 16 頁 `Frozen`・R9 `[FRESH]`）",
        f"- **規模**: **50 ネット** / **82 PCB フットプリント**（実部品 **78 点** ＋ `NT*` Reducer Pad **4 点**） / **22 意図的 N.C. ピン**",
        "- **One Net, One Rule 宣言**: **11 NetClass ＋ 2 差動ペア（`ETH_TX` / `ETH_RX`）・Constraint Region `0`・全ビア穴径 `>= 0.30 mm`**",
        "",
        "## 1. 全 11 NetClass ＆ Priority Tier 一覧（50/50 ネット完全網羅）",
        "",
        "| Priority Tier | NetClass | 幅 min / def / max (mm) | 離隔 Track / Pad (mm) | ビア OD / Drill (mm) | ネット数 | 所属ネット |",
        "| :--- | :--- | :---: | :---: | :---: | :-: | :--- |",
    ]
    for nc in net_classes:
        tw = nc["trace_width_mm"]
        va = nc["via_mm"]
        nets_s = ", ".join(f"`{x}`" for x in nc["nets"])
        md.append(
            f"| `{nc['priority_tier']}` | **`{nc['name']}`** | `{tw['min']:.2f} / {tw['default']:.2f} / {tw['max']:.2f}` | "
            f"`{nc['routing_clearance_mm']:.2f} / {nc['pad_fanout_clearance_mm']:.2f}` | `{va['od']:.2f} / {va['drill']:.2f}` | "
            f"{len(nc['nets'])} | {nets_s} |"
        )
    md += [
        "",
        "## 2. 100BASE-TX 差動ペア契約（2 ペア）",
        "",
        "| ペア名 | Positive | Negative | 線幅 / ペア内間隔 | 等長許容 | 目標インピーダンス |",
        "| :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for dp in differential_pairs:
        md.append(f"| **`{dp['name']}`** | `{dp['positive']}` | `{dp['negative']}` | `{dp['trace_width_mm']:.2f} / {dp['gap_mm']:.2f} mm` | `<= {dp['max_length_mismatch_mm']:.2f} mm` | `{dp['target_impedance_ohm']} Ω` |")

    md += [
        "",
        "## 3. Reducer Pad（`NT*` 4 点）幹線／支線分離契約",
        "",
        "| Ref | デバイス | Wide (`Pin 1`) | Thin (`Pin 2`) | 配置目的 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for rp in rules["reducer_pad_rules"]:
        md.append(f"| **`{rp['ref']}`** | `{rp['device']}` | `{rp['wide_net']}` | `{rp['thin_net']}` | {rp['placement']} |")

    md += [
        "",
        "## 4. 下流トポロジ・EMC・絶縁・PCBA 契約（`TOPO-01` 〜 `TOPO-08`）",
        "",
    ]
    for t in rules["topology_and_dfm_constraints"]:
        md.append(f"- **`{t['id']}` — {t['title']}**: {t['requirement']}")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
