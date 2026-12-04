#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_rules.json and 3_nets/net_review.md (ANDON G3 / One Net, One Rule SSOT).

VERSO-4 (4-layer JLCPCB JLC04161H-7628 1.6mm 1oz ENIG/HASL, 82x83mm, Galvanically Isolated >=5.0mm):
  - 16 NetClasses covering 100% of all 216 nets (zero duplicates, zero missing)
  - 6 USB FS 90-ohm Differential Pairs (Host & Isolated sides)
  - True "One Net, One Rule" via 10 NT*/K_NT* Reducer Pads -> Constraint Region = 0
  - ALL NetClasses enforce min via drill >= 0.30 mm (JLCPCB standard free-tier)
  - Priority Tiers (T0..T5) + TOPO-01..12 downstream PCB/Isolation/AFE/Kelvin/EMC contracts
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
    all_set = set(all_nets)

    # Explicit high-priority NetClass assignments
    assigned = set()

    def pick(pred):
        res = sorted(n for n in all_nets if n not in assigned and pred(n))
        assigned.update(res)
        return res

    gnd_iso = pick(lambda n: n == "GND_ISO")
    gnd_otg = pick(lambda n: n == "GND_OTG")
    shunt_4a = pick(lambda n: n in ("I_IN_RAW", "I_SHUNT_HI_P"))
    shunt_mid = pick(lambda n: n == "I_SHUNT_MID")
    kelvin = pick(lambda n: n.startswith(("I_SENSE_", "DMM_AIN", "DMM_LDO")) or n in ("CH1_DMM_IN", "CH2_DMM_IN"))
    hv_60v = pick(lambda n: n in ("CH1_OHM_INJ", "CH2_GEN_BANANA", "CH2_INPUT_RAW") or n.startswith(("CH1_AC", "CH2_AC", "CH1_ATT", "CH2_ATT")))
    usb_diff = pick(lambda n: n in (
        "USB_OTG_DP_RAW", "USB_OTG_DM_RAW", "USB_OTG_DP", "USB_OTG_DM",
        "USB_ISO_UDP", "USB_ISO_UDM", "USB_ISO_DDP", "USB_ISO_DDM",
        "USB_ISO_DP", "USB_ISO_DM", "MCU_USB_DP", "MCU_USB_DM",
    ))
    xtal_12m = pick(lambda n: n.startswith("XTAL_"))
    pwr_5v_trunk = pick(lambda n: n in ("5V_ISO_RAW", "5V_OTG_LIM", "POS_4V0_ANA"))
    pwr_otg_in = pick(lambda n: n in ("5V_OTG_RAW", "USB_ISO_VDD1"))
    pwr_iso_bus = pick(lambda n: n in ("5V_ISO", "3V3_DIG", "3V3_POD", "NEG_4V0_ANA"))
    pwr_ana_3v3 = pick(lambda n: n in ("3V3_ANA", "2V5_REF", "1V0_MID", "OHM_REF_SRC", "REF_1V0_DIV", "VREF_NR"))
    pwr_fine_mcu = pick(lambda n: n in ("MCU_IOVDD", "MCU_VREG_VIN", "1V1_DVDD", "MCU_VREG_LX", "OTG_EFUSE_IN", "OTG_EFUSE_OUT") or n.startswith("LM27762_"))
    afe_awg = pick(lambda n: n.startswith((
        "CH1_CLAMP", "CH2_CLAMP", "CH1_BUF", "CH2_BUF", "CH1_STG2", "CH2_STG2",
        "CH1_ADC", "CH2_ADC", "AWG_", "DAC_IOUT", "DAC_COMP", "DAC_FSADJ", "DAC_REFIO",
        "OHM_MOS", "ADC1_VREF", "ADC1_REF", "ADC2_VREF", "ADC2_REF",
    )))
    hs_bus = pick(lambda n: n.startswith((
        "ADC1_D", "ADC2_D", "ADC_CLK", "ADC1_CLK", "ADC2_CLK",
        "DAC_D", "DAC_CLK", "LA_D", "LA_EXT_", "LA_PIN_",
        "SPI1_", "DMM_CLK", "DMM_CS", "DMM_DRDY", "TRIG_",
    )))
    ctrl_std = pick(lambda n: True)  # All remaining low-speed control/relay/local nets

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
            "rationale": "Isolated measurement domain continuous solid L2 reference plane (GND_ISO). Strictly separated >=5.0mm (milled isolation slit + copper void on all 4 layers) from HOST GND_OTG. Voided beneath S22/S23 1M Ohm attenuator nodes. min=0.20mm fits RP2354B QFN-80 0.221mm pads."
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
            "rationale": "Host USB-C OTG domain ground plane (S01..S05 ONLY). Intra-domain routing clearance 0.20mm fits J0101 USB-C B1/B12 pad-to-slot 0.236mm geometry cleanly (0 footprint DRC); strictly >=5.0mm galvanic barrier to ALL ISO_MEAS nets across all 4 layers (TOPO-01)."
        },
        {
            "name": "SHUNT_4A",
            "priority_tier": "T1_CRITICAL_HV_SHUNT_ISO",
            "color": "#B71C1C",
            "trace_width_mm": {"min": 1.00, "default": 2.00, "max": 4.00},
            "via_mm": {"od": 0.80, "drill": 0.40},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.20,
            "nets": shunt_4a,
            "rationale": "4A DMM current measurement primary trunk: I_IN_RAW (J3301 [mA/A] -> F3301 RL60-300 3A PTC, 6A trip) and I_SHUNT_HI_P (F3301 -> R3301 50mR 2512 shunt). Heavy >=2.0mm pour/trace (dT=10.3C @ 4A, 25.8C @ 6A trip); Kelvin K_NT3301 taps inner pad edge."
        },
        {
            "name": "SHUNT_MID_4A",
            "priority_tier": "T1_CRITICAL_HV_SHUNT_ISO",
            "color": "#C62828",
            "trace_width_mm": {"min": 0.80, "default": 1.50, "max": 3.00},
            "via_mm": {"od": 0.80, "drill": 0.40},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": shunt_mid,
            "rationale": "4A mid-shunt node between R3301 (50mR), R3302 (10R), D3301/D3302 (S3MB), and K3501 (G6KU-2F-Y 2 poles parallel, 0.800mm pads). Kelvin K_NT3302/K_NT3303 tap inner shunt pads."
        },
        {
            "name": "HV_60V_AFE",
            "priority_tier": "T1_CRITICAL_HV_SHUNT_ISO",
            "color": "#AD1457",
            "trace_width_mm": {"min": 0.25, "default": 0.35, "max": 1.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.50,
            "pad_fanout_clearance_mm": 0.25,
            "nets": hv_60v,
            "rationale": "+-60V rated front-end banana/AC-DC/1:20 attenuator/CH2-GEN relay nets (all pads >=0.800mm). >=0.50mm routing clearance (>2x IPC-2221B 60V spec) and L2 GND void beneath 1M Ohm nodes for minimal stray C."
        },
        {
            "name": "USB_DIFF_90R",
            "priority_tier": "T1_CRITICAL_HV_SHUNT_ISO",
            "color": "#6A1B9A",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": usb_diff,
            "rationale": "USB 2.0 FS 12Mbps 90-ohm differential pairs (Host side over GND_OTG, Isolated side over GND_ISO; 4-layer JLC04161H-7628 0.22mm width / 0.18mm gap, P2P mismatch <=0.5mm)."
        },
        {
            "name": "XTAL_12M",
            "priority_tier": "T1_CRITICAL_HV_SHUNT_ISO",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.20, "default": 0.22, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": xtal_12m,
            "rationale": "RP2354B 12MHz fundamental crystal oscillator loop (<=10mm ultra-short, unbroken L2 GND_ISO sanctuary, >=0.30mm guard clearance, zero noisy trace crossings)."
        },
        {
            "name": "KELVIN_SENSE",
            "priority_tier": "T2_PRECISION_ANALOG",
            "color": "#00695C",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": kelvin,
            "rationale": "24-bit ADS131M04 4-wire Kelvin differential current-sense pairs (isolated via K_NT3301..04, 0.200mm thin pins) & CH1/CH2 precision DMM inputs. Route as tight matched differential pairs away from switching loops."
        },
        {
            "name": "AFE_AWG_ANALOG",
            "priority_tier": "T2_PRECISION_ANALOG",
            "color": "#0097A7",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": afe_awg,
            "rationale": "Precision 35MSPS oscilloscope AFE (OPA2197 -> OPA365 -> MS9280) and 125MSPS AWG analog signal chain (MS9708 -> LC LPF -> LMH6643 -> 50R). Short low-capacitance paths over quiet L2 GND_ISO."
        },
        {
            "name": "POWER_5V_TRUNK",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 0.50, "default": 0.80, "max": 2.50},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_5v_trunk,
            "rationale": "5V primary/secondary filtered trunks (5V_OTG_LIM, 5V_ISO_RAW) and POS_4V0_ANA rail (all pads >=0.574mm). Zero narrow-pad compromise."
        },
        {
            "name": "POWER_OTG_IN",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#E53935",
            "trace_width_mm": {"min": 0.30, "default": 0.80, "max": 2.50},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_otg_in,
            "rationale": "HOST_OTG 5V raw entry (5V_OTG_RAW, 4x 0.300mm USB-C pins paralleled into >=0.80mm trunk) and U0401 Side-1 internal 3.3V LDO output (USB_ISO_VDD1, 0.574mm pads) — kept strictly in HOST_OTG power class."
        },
        {
            "name": "POWER_ISO_BUS",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.24, "default": 0.50, "max": 2.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_iso_bus,
            "rationale": "Isolated ISO_MEAS power rails (5V_ISO, 3V3_DIG, 3V3_POD, NEG_4V0_ANA — 100% pure ISO domain). Default 0.50mm–1.00mm trunk; min=0.24mm cleanly fits DRV8837 WSON-8 0.249mm pads with zero Constraint Regions."
        },
        {
            "name": "POWER_ANA_3V3",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#FF8F00",
            "trace_width_mm": {"min": 0.30, "default": 0.50, "max": 1.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_ana_3v3,
            "rationale": "Dedicated ultra-low-noise 3V3_ANA (TPS7A2033 7uVrms), 2V5_REF (REF5025), 1V0_MID, and OHM_REF_SRC rails (all pads >=0.343mm). Star-routed away from digital switching currents."
        },
        {
            "name": "POWER_FINE_MCU",
            "priority_tier": "T3_POWER_RAILS",
            "color": "#FB8C00",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.80},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": pwr_fine_mcu,
            "rationale": "Fine-pitch IC local power branches isolated downstream of N_NT0301/02 (TPS2553D), N_NT0601/02 (LM27762 WSON-12), and N_NT1101/02 (RP2354B QFN-80 + 1V1 SMPS). Every pin >=0.200mm."
        },
        {
            "name": "HS_ADC_DAC_LA",
            "priority_tier": "T4_HS_PARALLEL_BUS",
            "color": "#3949AB",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": hs_bus,
            "rationale": "35MSPS ADC1/2 parallel buses, 125MSPS DAC bus, 100MSPS 8ch LA bus, SPI1 (ADS131M04 + 74HC595x2), and TRIG_AUX. Cleanly fits RP2354B 0.221mm pads; keep clock nets shielded/length-conscious."
        },
        {
            "name": "CTRL_RELAY_STD",
            "priority_tier": "T5_CTRL_RELAY_LOCAL",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.18, "default": 0.22, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ctrl_std,
            "rationale": "Low-speed relay H-bridge coils (21.1mA), 74HC595 control lines, buzzer PWM, BOOTSEL, SWD, USB CC1/CC2, and local bias/fault nets."
        },
    ]

    # Verify 100% disjoint exact partition of all 216 nets
    seen = []
    for nc in net_classes:
        seen.extend(nc["nets"])
    assert len(seen) == len(set(seen)), "Duplicate net across NetClasses!"
    assert set(seen) == all_set, f"NetClass coverage mismatch: missing={all_set-set(seen)}, extra={set(seen)-all_set}"

    diff_pairs = [
        {"name": "USB_OTG_RAW", "positive": "USB_OTG_DP_RAW", "negative": "USB_OTG_DM_RAW", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
        {"name": "USB_OTG", "positive": "USB_OTG_DP", "negative": "USB_OTG_DM", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
        {"name": "USB_ISO_U", "positive": "USB_ISO_UDP", "negative": "USB_ISO_UDM", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
        {"name": "USB_ISO_D", "positive": "USB_ISO_DDP", "negative": "USB_ISO_DDM", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
        {"name": "USB_ISO", "positive": "USB_ISO_DP", "negative": "USB_ISO_DM", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
        {"name": "MCU_USB", "positive": "MCU_USB_DP", "negative": "MCU_USB_DM", "target_z_ohm": 90, "trace_width_mm": 0.22, "gap_mm": 0.18, "max_length_mismatch_mm": 0.5},
    ]

    topological_contracts = [
        {"id": "TOPO-01", "rule": "GALVANIC ISOLATION SLIT >= 5.0 mm", "detail": "Maintain >= 5.0 mm physical copper void (all 4 layers) + routed air slit between HOST_OTG domain (S01..S05 left) and ISO_MEAS domain (S04..S44 right). ONLY PS0501 (6.12mm clearance) and U0401 (wide-body SOIC-16 7.5mm) may straddle the barrier."},
        {"id": "TOPO-02", "rule": "4-LAYER STACKUP (L1 Sig / L2 Solid GND / L3 Power+Sig / L4 Sig)", "detail": "JLCPCB JLC04161H-7628 1.6mm 1oz. L2 is unbroken GND_OTG (left of slit) and unbroken GND_ISO (right of slit)."},
        {"id": "TOPO-03", "rule": "1M OHM ATTENUATOR GND VOID", "detail": "Cut L2 GND_ISO pour directly beneath S22/S23 1M Ohm attenuator nodes (R2201/R2301/C2201/C2301/K2201/K2301) to keep parasitic capacitance within 7.58pF budget."},
        {"id": "TOPO-04", "rule": "4-WIRE KELVIN SHUNT TAP & 4A GND_ISO RETURN", "detail": "K_NT3301..K_NT3304 tap inner edges of R3301 (50mR 2512) and R3302 (10R 1206) symmetrically; I_SENSE_HI/LO pairs NEVER share high-current 4A copper paths. Route 4A return (K3501.2/7 & D3301/D3302 -> J2102 [COM]) via direct Top copper pour + >=4 stitched 0.60/0.30mm vias to L2 GND_ISO, separated from quiet analog ground."},
        {"id": "TOPO-05", "rule": "RP2354B SMPS & XTAL SANCTUARY", "detail": "Place N_C1105/N_C1106 (4.7uF 1206) and L1101 (3.3uH, check white-dot polarity!) < 2mm from U1101 Pins 62-65. Keep Y1201 + 33pF caps < 8mm from Pins 30-31 over solid L2 GND_ISO."},
        {"id": "TOPO-06", "rule": "ANALOG / DIGITAL PARTITIONING", "detail": "Place S21..S38 (AFE, Relays, DMM, ADCs, DAC, AWG, +-4V0, 2V5_REF) in quiet top/left analog half; S11..S20 & S39..S44 (MCU, SR, LA, 20P Header) in digital bottom/right half."},
        {"id": "TOPO-07", "rule": "BANANA & EXPANSION EDGE PLACEMENT", "detail": "Top edge: J2101 [CH1], J2102 [COM], J2401 [CH2/GEN], J3301 [mA/A] (4x safety banana wire pads). Bottom edge: J0101 USB-C OTG. Right edge: CN3901 20P RA Box Header."},
        {"id": "TOPO-08", "rule": "THERMAL COPPER FOR LDOs & SHUNT", "detail": "Provide generous GND_ISO thermal copper & vias on U0701/U0801 (TPS7A2033 Pin 2), U0601 (LM27762 EP), U1101 (RP2354B EP), and R3301 (50mR 2512)."},
        {"id": "TOPO-09", "rule": "TPS2553D ILIM SHORT TRACE", "detail": "Keep R0302 (68k) and R4402 (232k) < 2mm from TPS2553D Pin 5 (ILIM) per TI SLVSDL7 p.15."},
        {"id": "TOPO-10", "rule": "CONSTRAINT REGION = 0 & VIA DRILL >= 0.30mm", "detail": "Zero Constraint Regions permitted; all vias >= 0.30mm drill / 0.60mm OD; all 10 NT*/K_NT* pads verified with addIntoBom=false."},
        {"id": "TOPO-11", "rule": "DFM / NO-WASH PIEZO, SW1301 NC KEEPOUT & SILK POLARITY", "detail": "BZ2001 (PKLCS1212E4001-R1) is unsealed -> no-clean flux only. Keep unrelated copper/traces clear of SW1301 NC pins 2/4 (internally bridged to 1/3). Verify LED1501 (KT-0603G) cathode mark and L1101 dot in JLCPCB 3D/CPL preview."},
        {"id": "TOPO-12", "rule": "HIGH-VOLTAGE ISOLATION SILK & WARNING", "detail": "Mark 5.0mm galvanic isolation boundary clearly on Top & Bottom silkscreen in G8 (HOST 5V OTG | 2.5kV ISO BARRIER | +-60V / 3A MEAS)."},
    ]

    rules = {
        "schema_version": "1.1",
        "gate": "ANDON_G3_NET_RULES",
        "project": inv["project"],
        "projectUuid": inv["projectUuid"],
        "source_sheets_sha256": inv["source_sheets_sha256"],
        "stackup": "JLCPCB 4-Layer JLC04161H-7628 1.6mm FR4-TG155 1oz (L1 Sig / L2 Solid GND / L3 Power+Sig / L4 Sig)",
        "global_drc_defaults_mm": {
            "min_trace_width": 0.18,
            "default_trace_width": 0.22,
            "min_via_drill": 0.30,
            "min_via_od": 0.60,
            "min_clearance": 0.20,
            "pad_fanout_clearance": 0.15,
            "copper_to_board_outline": 0.50,
            "galvanic_barrier_clearance": 5.00,
        },
        "region_rules_phase4_5": [],
        "net_classes": net_classes,
        "differential_pairs": diff_pairs,
        "per_net_clearance_overrides": [],
        "topological_contracts": topological_contracts,
    }

    OUT_JSON.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Generate human-readable net_review.md
    iso = inv["isolation_proof"]
    md = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 3 ネット制約・電気的優先 Tier・絶縁非結合証明レビュー書（`net_review.md`）",
        "",
        f"- **統合プロジェクト**: `{inv['project']}`（全 **44 頁** `Frozen`・実部品 **{inv['summary']['total_real_components']} 点** + `NT*` **{inv['summary']['total_reducer_pads']} 点** = **{inv['summary']['total_pcb_footprints']} PCB フットプリント**）",
        f"- **総ネット数 / 総接続ピン数**: **{inv['summary']['total_nets']} ネット** / **{inv['summary']['total_connected_pins']} ピン**（意図的 N.C. {inv['summary']['total_intentional_nc_pins']} ピン）",
        f"- **One Net, One Rule 準拠**: **16 NetClass** / **6 差動ペア** / **Constraint Region `0` 件** / **全ビア `>= 0.30 mm`**",
        f"- **ガルバニック絶縁非結合証明（BFS）**: **`{iso['verdict']}`**（`HOST_OTG` **{iso['host_domain_net_count']} ネット** ↔ `ISO_MEAS` **{iso['iso_domain_net_count']} ネット**、非絶縁部品による跨ぎ **`{len(iso['illegal_domain_crossing_components'])}` 件**、`GND_OTG`→`GND_ISO` 経路 **`{iso['gnd_otg_reaches_gnd_iso']}`**）",
        "",
        "---",
        "",
        "## 1. 全 16 NetClass（電気的 Priority Tier 順・100% 網羅）",
        "",
        "| Priority Tier | NetClass | ネット数 | 幅 Min / Def / Max (mm) | Via OD/Drill | Clr (mm) | 主な対象・設計根拠 |",
        "| :--- | :--- | :-: | :---: | :---: | :-: | :--- |",
    ]
    for nc in net_classes:
        tw = nc["trace_width_mm"]
        vm = nc["via_mm"]
        md.append(
            f"| `{nc['priority_tier']}` | **`{nc['name']}`** | {len(nc['nets'])} | `{tw['min']:.2f} / {tw['default']:.2f} / {tw['max']:.2f}` | `{vm['od']:.2f}/{vm['drill']:.2f}` | `{nc['routing_clearance_mm']:.2f}` | {nc['rationale']} |"
        )
    md += [
        "",
        "## 2. USB 2.0 FS 90Ω 差動ペア（全 6 ペア）",
        "",
        "| Pair Name | Pos (`D+`) | Neg (`D-`) | Target Z | W / Gap (mm) | Max Skew | Domain |",
        "| :--- | :--- | :--- | :-: | :---: | :-: | :-: |",
    ]
    for dp in diff_pairs:
        dom = "HOST_OTG" if dp["positive"].startswith(("USB_OTG_", "USB_ISO_U")) else "ISO_MEAS"
        md.append(f"| `{dp['name']}` | `{dp['positive']}` | `{dp['negative']}` | `{dp['target_z_ohm']}Ω` | `{dp['trace_width_mm']:.2f} / {dp['gap_mm']:.2f}` | `<= {dp['max_length_mismatch_mm']:.1f}mm` | `{dom}` |")

    md += [
        "",
        "## 3. ガルバニック絶縁非結合証明（Graph BFS 機械検証）",
        "",
        f"- **検証手法**: {iso['method']}",
        f"- **絶縁バリア跨ぎ許可部品（2点のみ）**:",
        f"  - `PS0501` (`F0505S-2WR3`, 3kVrms / 6.12mm): `{', '.join(iso['barrier_device_nets'].get('PS0501', []))}`",
        f"  - `U0401` (`ADUM3160BRWZ-RL`, 2.5kVrms / 7.5mm): `{', '.join(iso['barrier_device_nets'].get('U0401', []))}`",
        f"- **HOST_OTG ドメイン（{iso['host_domain_net_count']} ネット）**: `{', '.join(iso['host_domain_nets'])}`",
        f"- **非絶縁部品によるドメイン跨ぎ**: **`{len(iso['illegal_domain_crossing_components'])}` 件** → **`{iso['verdict']}`**",
        "",
        "## 4. 下流 G4〜G9 トポロジカル契約（`TOPO-01` 〜 `TOPO-12`）",
        "",
    ]
    for tc in topological_contracts:
        md.append(f"- **`{tc['id']}` ({tc['rule']})**: {tc['detail']}")

    md += [
        "",
        "## 5. ファームウェア安全・電力ゲーティング契約（G2/G3 監査引継ぎ）",
        "",
        "- **`FW-01`（5V OTG 電力バジェット管理）**: `U0301` 制限（`346.8mA min / 388.1mA nom`）保護のため、非使用時は `ADC_PWDN=H` / `DAC_SLEEP=H` を維持し、リレーは 1 個ずつ順次 15ms パルス駆動、`3V3_POD` 重負荷（`>50mA`）使用時は Scope 2ch + AWG 50Ω 同時駆動をスロットリングする。",
        "- **`FW-02`（起動グリッチ防止）**: 起動時は `SR_OE_N=H`（`R1401 10kΩ` PU）のまま 16bit 安全初期値をシフト＆ラッチした後に `SR_OE_N=L` を許可する。",
        "- **`FW-03`（過負荷保護・レンジ切替）**: `S25/S26` 1:1 モードで `±60V` 飽和検知時は `< 5 s` 以内に `K2201/K2301` を安全 `1:20` へ自動退避；`S33` 電流測定は `~50 mA` 未満で `10Ω→50mΩ` 自動切上（`S3MB` 軟導通前）。",
        "- **`FW-04`（AWG・LA・Buzzer・TRIG 安全）**: `S37` AWG は反転構成（`-2.903×`）のため LUT 符号反転、`S20` `BUZZER_PWM` は待機時 `LOW` 固定、`S40` `OE#=H` 時は MCU 側 `LA_D0..7` 内部 PD 有効化、`S43` 外部 `TRIG_AUX` 入力時は `3V3_POD` 有効化。",
    ]

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} & {OUT_MD} ({len(net_classes)} NetClasses covering {len(seen)}/{len(all_nets)} nets, {len(diff_pairs)} diff pairs)")


if __name__ == "__main__":
    main()
