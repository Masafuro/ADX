#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_rules.json and 3_nets/net_review.md (ANDON G3 / One Net, One Rule SSOT).

VERSO-2 (4-layer JLCPCB JLC04161H-7628 1.6mm 1oz, ~64x110mm, Galvanically Isolated >=6.0mm general / 2.54mm under B0505S):
  - 11 NetClasses covering 100% of all nets (zero duplicates, zero missing)
  - 4 USB FS 90-ohm Differential Pairs (Host & Isolated sides)
  - True "One Net, One Rule" via 3 NT* Reducer Pads -> Constraint Region = 0
  - ALL NetClasses enforce min via drill >= 0.30 mm (JLCPCB standard free-tier)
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
    all_nets = sorted(n["net"] for n in inv["nets"])
    assigned = set()

    def pick(pred):
        res = sorted(n for n in all_nets if n not in assigned and pred(n))
        assigned.update(res)
        return res

    gnd_iso = pick(lambda n: n == "GND_ISO")
    gnd_otg = pick(lambda n: n == "GND_OTG")
    hv_60v = pick(lambda n: n in ("J1_V_OHM", "VDIV_HV_MID", "OHM_SW_HV", "OHM_PROT_MID"))
    usb_diff_host = pick(lambda n: n in ("USB_OTG_DP", "USB_OTG_DM", "USB_UDP_ISO", "USB_UDM_ISO"))
    usb_diff_iso = pick(lambda n: n in ("USB_DDP_ISO", "USB_DDM_ISO", "USB_ISO_DP", "USB_ISO_DM"))
    xtal_12m = pick(lambda n: n.startswith("XTAL_"))
    ana_hi_z = pick(lambda n: n in (
        "V_DIV", "V_CLAMP", "V_CLAMP_PROT", "V_CLAMP_BUF", "V_EX_DIV",
        "OHM_SW_LO", "OHM_SW_HI", "ADC_CAP_1V8",
    ) or n.startswith("ADC_AIN"))
    pwr_5v_host = pick(lambda n: n in ("5V_OTG_RAW", "5V_OTG_LIM", "USB_ISO_VDD1"))
    pwr_vbus_host = pick(lambda n: n == "USB_VBUS_PIN")
    pwr_5v_iso = pick(lambda n: n in ("5V_ISO", "5V_ISO_FILT"))
    pwr_3v3_dig = pick(lambda n: n == "3V3_DIG")
    pwr_3v3_ana = pick(lambda n: n in ("3V3_ANA", "V_EX"))
    pwr_mcu_fin = pick(lambda n: n in (
        "MCU_IOVDD", "MCU_VREG_VIN", "MCU_VREG_AVDD", "MCU_VREG_LX", "MCU_DVDD_1V1",
    ))
    spi_adc = pick(lambda n: n.startswith("ADC_"))
    std_sig_host = pick(lambda n: n.startswith(("USB_CC", "OTG_EFUSE_")))
    std_sig_iso = pick(lambda n: True)

    net_classes = [
        {
            "name": "GND_ISO",
            "priority_tier": "T0_PLANE_AND_SANCTUARY",
            "color": "#2E7D32",
            "trace_width_mm": {"min": 0.20, "default": 0.40, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": gnd_iso,
            "rationale": "Isolated measurement domain continuous L2 reference plane (GND_ISO = COM). Strictly separated >=6.0mm general (>=2.54mm SIP-4 pitch under PS0501) from HOST GND_OTG. L2 copper cutout directly under RP2354A VREG_LX and 1MOhm divider HV nodes. min=0.20mm fits RP2354A QFN-60 0.201mm pads."
        },
        {
            "name": "GND_OTG",
            "priority_tier": "T0_PLANE_AND_SANCTUARY",
            "color": "#1B5E20",
            "trace_width_mm": {"min": 0.25, "default": 0.50, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": gnd_otg,
            "rationale": "Host USB-C OTG domain ground plane (S01..S05 ONLY). Strictly disjoint from GND_ISO across all 4 layers (verified 100% by BFS proof)."
        },
        {
            "name": "ANA_HV_60V",
            "priority_tier": "T1_CRITICAL_HV_ISO_TIMING",
            "color": "#AD1457",
            "trace_width_mm": {"min": 0.25, "default": 0.35, "max": 1.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.50,
            "pad_fanout_clearance_mm": 0.25,
            "nets": hv_60v,
            "rationale": "+-60V DC continuous input & protection path (J1201 KF301 -> SMBJ70CA -> 499k x2 & 2.0k 1W x2 -> AQY210SX). >=0.50mm routing clearance (>2x IPC-2221B 60V spec) and strict isolation from digital traces."
        },
        {
            "name": "USB_DIFF_HOST",
            "priority_tier": "T1_CRITICAL_HV_ISO_TIMING",
            "domain": "HOST_OTG",
            "color": "#6A1B9A",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": usb_diff_host,
            "rationale": "Host-side USB 2.0 FS 90-ohm differential pairs over GND_OTG (J0101 -> U0201 -> R0401/02 -> U0401; length match <=1.0mm)."
        },
        {
            "name": "USB_DIFF_ISO",
            "priority_tier": "T1_CRITICAL_HV_ISO_TIMING",
            "domain": "ISO_MEAS",
            "color": "#8E24AA",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": usb_diff_iso,
            "rationale": "Isolated-side USB 2.0 FS 90-ohm differential pairs over GND_ISO (U0401 -> R0403/04 24R single-stage -> RP2354A; length match <=1.0mm)."
        },
        {
            "name": "XTAL_12M",
            "priority_tier": "T1_CRITICAL_HV_ISO_TIMING",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": xtal_12m,
            "rationale": "RP2354A 12MHz fundamental crystal oscillator loop (<=10mm ultra-short, unbroken L2 GND_ISO sanctuary, >=0.30mm guard clearance, zero noisy trace crossings)."
        },
        {
            "name": "ANA_HI_Z",
            "priority_tier": "T2_PRECISION_ANALOG",
            "color": "#00695C",
            "trace_width_mm": {"min": 0.18, "default": 0.25, "max": 0.45},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.40,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ana_hi_z,
            "rationale": "High-impedance 24-bit ADC & ratiometric AFE nodes (V_DIV, V_CLAMP, V_CLAMP_PROT, V_CLAMP_BUF, ADC_AIN0..2, OHM_SW_LO/HI, ADC_CAP_1V8). min=0.18mm fits ADS131M04 0.363mm pads; >=0.40mm clearance from digital/PWM/SPI nets."
        },
        {
            "name": "PWR_5V_HOST",
            "priority_tier": "T3_POWER_RAILS",
            "domain": "HOST_OTG",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 0.45, "default": 0.50, "max": 2.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_5v_host,
            "rationale": "HOST_OTG 5V/VDD1 primary power buses (5V_OTG_RAW, 5V_OTG_LIM, USB_ISO_VDD1; ~86mA OTG). Domain-pure HOST_OTG; min=0.45mm fits all pads (>=0.531mm) with zero compromise."
        },
        {
            "name": "PWR_VBUS_HOST",
            "priority_tier": "T3_POWER_RAILS",
            "domain": "HOST_OTG",
            "color": "#E53935",
            "trace_width_mm": {"min": 0.25, "default": 0.30, "max": 0.60},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_vbus_host,
            "rationale": "HOST_OTG post-N_NT0101 USB-C VBUS pin fanout (0.300mm pad width on J0101 UC09-0B16F00P11)."
        },
        {
            "name": "PWR_5V_ISO",
            "priority_tier": "T3_POWER_RAILS",
            "domain": "ISO_MEAS",
            "color": "#C62828",
            "trace_width_mm": {"min": 0.45, "default": 0.50, "max": 2.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_5v_iso,
            "rationale": "ISO_MEAS 5V secondary buses (5V_ISO, 5V_ISO_FILT; ~62mA ISO, SMAZ5V6-13-F clamp). Domain-pure ISO_MEAS."
        },
        {
            "name": "PWR_3V3_DIG",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.35, "default": 0.40, "max": 1.50},
            "via_mm": {"od": 0.65, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_3v3_dig,
            "rationale": "Isolated digital +3.3V bus from U0601 TPS7A2033 to U0401 Side2, U1101 DVDD, and N_NT0801/02 (L3 power zone). min=0.35mm fits ADS131M04 0.363mm DVDD pad cleanly."
        },
        {
            "name": "PWR_3V3_ANA",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#FFB300",
            "trace_width_mm": {"min": 0.30, "default": 0.35, "max": 1.20},
            "via_mm": {"od": 0.65, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_3v3_ana,
            "rationale": "Ultra-low-noise (7uVrms) analog +3.3V bus from U0701 TPS7A2033 and V_EX (+2.54V) excitation rail. min=0.30mm fits ADS131M04 0.363mm AVDD & SN74LVC1G3157 0.450mm pads cleanly."
        },
        {
            "name": "PWR_MCU_FIN",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#FF7043",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.60},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.15,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_mcu_fin,
            "rationale": "Fine-pitch post-NT* power fanout nets (USB_VBUS_PIN 0.30mm; RP2354A QFN-60 0.201mm pads: MCU_IOVDD, MCU_VREG_VIN, MCU_VREG_AVDD, MCU_VREG_LX, MCU_DVDD_1V1). Enforce L2 cutout under MCU_VREG_LX and Kelvin VREG_FB."
        },
        {
            "name": "SPI_ADC",
            "priority_tier": "T4_DIGITAL_SPI_AND_CTRL",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": spi_adc,
            "rationale": "24-bit ADS131M04 SPI0 + CLKIN (2-8MHz) + DRDY/RST digital signals. Keep strictly away from ANA_HI_Z / ANA_HV_60V traces (zero parallel runs or crossings)."
        },
        {
            "name": "STD_SIG_HOST",
            "priority_tier": "T4_DIGITAL_SPI_AND_CTRL",
            "domain": "HOST_OTG",
            "color": "#455A64",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": std_sig_host,
            "rationale": "HOST_OTG low-speed signals (USB_CC1/CC2 5.1k PD, TPS2553 EN/FAULT/ILIM). Domain-pure HOST_OTG."
        },
        {
            "name": "STD_SIG_ISO",
            "priority_tier": "T4_DIGITAL_SPI_AND_CTRL",
            "domain": "ISO_MEAS",
            "color": "#546E7A",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": std_sig_iso,
            "rationale": "ISO_MEAS low-speed control, PhotoMOS/range GPIO, buzzer differential PWM, LEDs, SWD/UART debug pads. Domain-pure ISO_MEAS."
        },
    ]

    # Verify 100% net coverage, zero duplicates
    covered = []
    for nc in net_classes:
        covered.extend(nc["nets"])
    assert len(covered) == len(set(covered)), "Duplicate net in net_classes!"
    assert set(covered) == set(all_nets), f"Net coverage mismatch! missing={set(all_nets)-set(covered)}, extra={set(covered)-set(all_nets)}"

    diff_pairs = [
        {"name": "DP_USB_OTG", "positive": "USB_OTG_DP", "negative": "USB_OTG_DM", "net_class": "USB_DIFF_HOST", "impedance_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 1.0, "domain": "HOST_OTG"},
        {"name": "DP_USB_U_ISO", "positive": "USB_UDP_ISO", "negative": "USB_UDM_ISO", "net_class": "USB_DIFF_HOST", "impedance_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 1.0, "domain": "HOST_OTG"},
        {"name": "DP_USB_D_ISO", "positive": "USB_DDP_ISO", "negative": "USB_DDM_ISO", "net_class": "USB_DIFF_ISO", "impedance_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 1.0, "domain": "ISO_MEAS"},
        {"name": "DP_USB_ISO", "positive": "USB_ISO_DP", "negative": "USB_ISO_DM", "net_class": "USB_DIFF_ISO", "impedance_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 1.0, "domain": "ISO_MEAS"},
    ]

    topo_contracts = [
        {"id": "TOPO-01", "rule": "Galvanic Isolation Barrier: >=6.0mm 4-layer copper void (milled slot optional) between HOST_OTG (S01..S05) and ISO_MEAS (S04..S18); 2.54mm SIP-4 pitch under PS0501 only. Zero non-barrier crossings."},
        {"id": "TOPO-02", "rule": "RP2354A SMPS Sanctuary (S08): Layer-2 copper cutout directly under VREG_LX; L0801 white polarity dot -> VREG_LX; Kelvin VREG_FB tapped at N_C0806 (COUT); N_C0811 placed at DVDD Pin 23; dedicated CFILT (N_C0812) GND via to EP (not shared with CIN/COUT PGND)."},
        {"id": "TOPO-03", "rule": "USB-C ESD Flow-Through (S01/S02/S04): Zero-stub sequential routing J0101 -> U0201 (Pin 1/6 & Pin 3/4) -> R0401/02 -> U0401; N_C0201 immediately adjacent to U0201 Pin 5-2."},
        {"id": "TOPO-04", "rule": "ADuM3160 Bypass & Single-Stage Termination (S04): Keep VBUS1/VDD1/VDD2 bypass loops <=10mm; place R0401..04 (24R+-1%) directly adjacent to U0401 pins."},
        {"id": "TOPO-05", "rule": "ADS131M04 Analog Quiet Zone (S11/S12/S13/S15..S18): Place C1106/C1107/C1108 (1.5nF C0G) right at U1101 pins 3-7; route V_DIV, V_CLAMP, V_CLAMP_PROT, ADC_AIN* >=0.40mm away from SPI_ADC/PWM; void L2 under 499k HV divider nodes."},
        {"id": "TOPO-06", "rule": "Reducer Pad Integrity: N_NT0101, N_NT0801, N_NT0802 placed cleanly on PCB with 0 BOM/CPL leaks; Constraint Region count = 0."},
    ]

    out = {
        "schema_version": "1.1",
        "project": inv["project"],
        "source_sheets_sha256": inv["source_sheets_sha256"],
        "board_stackup": {
            "layers": 4,
            "profile": "JLC04161H-7628",
            "thickness_mm": 1.6,
            "copper_oz": 1.0,
            "min_via_drill_mm": 0.30,
            "constraint_regions_allowed": 0,
        },
        "global_drc_defaults_mm": {
            "min_trace_width": 0.18,
            "default_trace_width": 0.20,
            "min_clearance": 0.18,
            "min_via_od": 0.60,
            "min_via_drill": 0.30,
            "copper_to_board_outline": 0.50,
        },
        "per_net_clearance_overrides": [],
        "region_rules_phase4_5": [],
        "summary": {
            "total_nets": len(all_nets),
            "total_net_classes": len(net_classes),
            "total_diff_pairs": len(diff_pairs),
            "total_topo_contracts": len(topo_contracts),
        },
        "net_classes": net_classes,
        "differential_pairs": diff_pairs,
        "topology_contracts": topo_contracts,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write human-readable 3_nets/net_review.md
    md = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 3 ネット分類・配線ルール設計書（`One Net, One Rule` / `net_review.md`）",
        "",
        f"- **対象プロジェクト**: `{inv['project']}`（全 **18 頁**・全 **{len(all_nets)} ネット**・**{len(net_classes)} NetClass**・Constraint Region **`0`**）",
        "- **基板スタックアップ**: 4 層 `JLC04161H-7628` `1.6 mm` `1 oz`（最小ビア穴径 `>= 0.30 mm`）",
        f"- **ガルバニック絶縁 BFS 証明**: **`{inv['isolation_proof']['verdict']}`**（HOST `{inv['isolation_proof']['host_domain_net_count']}` ネット ⊥ ISO `{inv['isolation_proof']['iso_domain_net_count']}` ネット、バリア跨ぎは `U0401`・`PS0501` の 2 部品のみ）",
        "",
        "## 1. NetClass 一覧（電気的優先度 Tier 順）",
        "",
        "| Priority Tier | NetClass | ネット数 | 最小幅 / 目標幅 (mm) | 配線離隔 (mm) | Via OD/Drill | 所属ネット |",
        "| :--- | :--- | :-: | :-: | :-: | :-: | :--- |",
    ]
    for nc in net_classes:
        tw = nc["trace_width_mm"]
        vi = nc["via_mm"]
        nstr = ", ".join(f"`{x}`" for x in nc["nets"])
        md.append(
            f"| `{nc['priority_tier']}` | **`{nc['name']}`** | {len(nc['nets'])} | `{tw['min']:.2f}` / `{tw['default']:.2f}` | `{nc['routing_clearance_mm']:.2f}` | `{vi['od']:.2f}/{vi['drill']:.2f}` | {nstr} |"
        )
    md += [
        "",
        "## 2. 差動ペア契約（`USB_DIFF_90` / `90 Ω`）",
        "",
        "| Pair Name | P (+) | N (-) | Domain | Zdiff | Max Skew |",
        "| :--- | :--- | :--- | :-: | :-: | :-: |",
    ]
    for dp in diff_pairs:
        md.append(f"| `{dp['name']}` | `{dp['positive']}` | `{dp['negative']}` | `{dp['domain']}` | `{dp['impedance_ohm']} Ω` | `<= {dp['max_length_mismatch_mm']} mm` |")
    md += [
        "",
        "## 3. 下流 PCB トポロジ契約（`TOPO-01..06`）",
        "",
    ]
    for tc in topo_contracts:
        md.append(f"- **`{tc['id']}`**: {tc['rule']}")
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD} ({len(all_nets)} nets across {len(net_classes)} classes)")


if __name__ == "__main__":
    main()
