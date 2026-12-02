#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_rules.json (PBP v3.0 SSOT for EasyEDA Pro pcb_Drc rule injection & Phase 4-5 PCB constraints).

Key PBP v3.0 upgrades over CORE-U_v2:
  1. True "One Net, One Rule" via 10 ADX Reducer Pads (NT0103..NT1301):
     - POWER_2A minWidth = 1.20 mm (default 1.50 mm) — ZERO narrow-trace compromise!
     - POWER_LOGIC (3V3, VBUS_PROT_LDO, CH342_V3) minWidth = 0.40 mm — strict 0.40 mm lock!
     - POWER_BRANCH (0.25-0.30 mm), POWER_3V3_PIN (0.20 mm), ANALOG_SENSE (0.20 mm Kelvin/ADC) separated cleanly.
  2. ALL NetClasses enforce min via drill >= 0.30 mm (JLCPCB 2-layer free tier, zero 0.25mm microdrills).
  3. 100% coverage of all 58 nets from 3_nets/net_inventory.json + R9 source_sheets_sha256 lock.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NETS_DIR = ROOT / "3_nets"
INV_PATH = NETS_DIR / "net_inventory.json"
OUT_PATH = NETS_DIR / "net_rules.json"


def main():
    inv = json.loads(INV_PATH.read_text("utf-8"))
    all_nets = {n["net"] for n in inv["nets"]}
    assert len(all_nets) == 62, f"Expected 62 nets, got {len(all_nets)}"

    net_classes = [
        {
            "name": "GND_PLANE",
            "color": "#2E7D32",
            "trace_width_mm": {"min": 0.25, "default": 0.50, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["GND"],
            "rationale": "2-layer Bottom near-continuous solid GND reference plane + multi-via stitching under U0901.21 (|x|,|y|<=0.42mm, Bottom tented) and U0201.11 GND thermal pads (NEVER under U0101 HotRod VBUS bars) and wide thermal copper at U0701.2 (TPS70933 GND). Pad fanout 0.15mm for 0.40mm QFN pitch."
        },
        {
            "name": "POWER_2A",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 1.20, "default": 1.50, "max": 5.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_POW_VBUS", "VBUS_EFUSE", "VBUS_PROT"],
            "rationale": "TRUE One-Net-One-Rule 2.0A continuous / 2.78A eFuse limit trunk on 1oz 2-layer (min=1.20mm, default=1.50mm + Top copper pour => dT < 8C). ZERO Constraint Regions: all 8 thin branches isolated via NT0103/NT0701/K_NT0801..203/NT1101..503 AND all 4 narrow high-current pin exits isolated via N_NT0601/N_NT0602 (J0601.A9/B9) & N_NT0101/N_NT0102 (U0101.5/6)."
        },
        {
            "name": "POWER_1A_PIN",
            "color": "#E53935",
            "trace_width_mm": {"min": 0.60, "default": 0.70, "max": 1.10},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_POW_VBUS_A9", "USB_POW_VBUS_B9"],
            "rationale": "Short (~0.9mm) 0.70mm parallel ~1.0A entry traces between J0601.A9/B9 (0.701mm pad, 1.15mm exit window) and N_NT0601/N_NT0602 (ADX_RED_150_070). Matches pad width 1:1 with ~1.7A 1oz capacity each."
        },
        {
            "name": "POWER_U101_PIN",
            "color": "#FF5722",
            "trace_width_mm": {"min": 0.30, "default": 0.30, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_POW_VBUS_U101", "VBUS_EFUSE_U101"],
            "rationale": "Ultra-short (~0.4mm) 0.30mm direct HotRod pin stubs between U0101.5/6 (0.300x2.400mm VBUS bars, 0.198mm gap) and N_NT0101/N_NT0102 (ADX_RED_150_030). Total stub+taper resistance 1.61mOhm @85C (3.2mV / 6.5mW @2A, dT < 0.3C) with ZERO Constraint Regions."
        },
        {
            "name": "POWER_LOGIC",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.40, "default": 0.40, "max": 1.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["3V3", "VBUS_PROT_LDO", "CH342_V3"],
            "rationale": "TRUE One-Net-One-Rule 3.3V logic power trunk (min=0.40mm strict lock; >=1.0A capacity for TPS70933 150mA rated / 200-500mA I_CL & ATtiny1616 GPIO full-drive). Every pad on these nets is >=0.40mm (U0701/U0201/U0501 >=0.559mm, NT0701/N_NT0803/N_NT0901=0.40mm). Fine-pitch IC VDD pins U0901.4 (0.201mm) & U0801.3 (0.351mm) isolated via N_NT0901/N_NT0803."
        },
        {
            "name": "POWER_BRANCH",
            "color": "#FB8C00",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 1.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "USB_COM_VBUS",
                "USB_POW_VBUS_DIV",
                "VBUS_PROT_DIV",
                "USB_POW_VBUS_LED",
                "VBUS_PROT_LED_SYS",
                "VBUS_PROT_LED_MCU"
            ],
            "rationale": "Low-current (<15mA) power branches downstream of NT0103/NT0804/NT1101/NT1102/NT1301 (0.25mm default) plus USB_COM_VBUS (~15mA CH342K self-power, J0301 A4/B9/B4/A9 pads are 0.30mm wide)."
        },
        {
            "name": "POWER_3V3_PIN",
            "color": "#FFB300",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["3V3_MCU_VDD", "3V3_SENSE_V"],
            "rationale": "Short (~1mm) 0.20mm fine-pitch IC power entry stubs directly downstream of N_NT0901 (N_C0902/N_C0901 -> N_NT0901 -> U0901.4 QFN-20 0.201mm pad, 5.3mR/1.06mV@200mA) and N_NT0803 (N_C0801 -> N_NT0803 -> U0801.3 SC-70-6 0.351mm pad, <=1.2uV@150uA)."
        },
        {
            "name": "USB_DIFF_FS",
            "color": "#7B1FA2",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.35},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_COM_DP", "USB_COM_DN"],
            "rationale": "USB 2.0 Full-Speed (12 Mbps) symmetric differential pair on 2-layer 1.6mm FR4. Zero stubs straight-through J0301->U0401->U0201, total <=25mm, unbroken Bottom GND. PBP v3.0 R5.1: Via drill upgraded to 0.30mm (0.60mm OD) — zero 0.25mm microdrills."
        },
        {
            "name": "ANALOG_SENSE",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.18, "default": 0.20, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.35,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS_EFUSE_SNS", "VBUS_PROT_SNS", "VBUS_ISENSE", "VBUS_VSENSE"],
            "rationale": "True 4-wire Kelvin sense pair downstream of K_NT0801/K_NT0802 (0.20mm symmetric equal-length to U0801.4/5) + precision ADC outputs VBUS_ISENSE/VBUS_VSENSE (PA7/PA5). Enforces 0.35mm open-routing isolation from all other nets; pad fanout 0.15mm."
        },
        {
            "name": "HIGH_Z_PROT",
            "color": "#F9A825",
            "trace_width_mm": {"min": 0.15, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "EFUSE_EN",
                "EFUSE_OVLO",
                "EFUSE_ILM",
                "EFUSE_DVDT",
                "EFUSE_FLT_N",
                "USB_COM_DET_IN",
                "MCU_USB_COM_DET"
            ],
            "rationale": "10k-100kOhm high-impedance protection, divider, soft-start, and AUD-05 PB5 series protection (MCU_USB_COM_DET) nodes. Place R/C immediately adjacent to U0101/U0501/U0901 pins."
        },
        {
            "name": "SIG_STD",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.15, "default": 0.20, "max": 0.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.18,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "ADX_P01_AIN",
                "ADX_P02_CLK",
                "ADX_P03_DE",
                "ADX_P04_TX",
                "ADX_P05_RX",
                "ADX_P06_SCL",
                "ADX_P07_SDA",
                "ADX_P08_CS",
                "ADX_P09_MOSI",
                "ADX_P10_MISO",
                "ADX_P11_SCK",
                "MCU_UPDI",
                "MCU_USB_TX",
                "MCU_USB_RX",
                "CH342_UPDI_TX",
                "USB_COM_DET",
                "MCU_LED_PWM",
                "USB_COM_CC1",
                "USB_COM_CC2",
                "USB_POW_CC1",
                "USB_POW_CC2",
                "LED_SYS_G_JP",
                "LED_SYS_G_A",
                "LED_SYS_B_A",
                "LED_SYS_B_K",
                "LED_SYS_R_A",
                "LED_MCU_R_A",
                "LED_MCU_G_A",
                "LED_MCU_K",
                "Q502_GATE"
            ],
            "rationale": "Standard 3.3V digital, ADX-BUS v5.0 I/O, Type-C CC Rd, and LED drive signals. Separate MCU_LED_PWM from ANALOG_SENSE and ADX_P01_AIN (via CLR_030MM override). All via drills >=0.30mm."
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
        "project": inv["project"],
        "projectUuid": inv["projectUuid"],
        "source_sheets_sha256": inv["source_sheets_sha256"],
        "pcb_stackup": {
            "layers": 2,
            "material": "FR4-TG155",
            "thickness_mm": 1.6,
            "copper_oz": {"top": 1.0, "bottom": 1.0},
            "surface_finish": "OSP",
            "layer_plan": {
                "L1_Top": "Single-side SMD/THT component placement + primary routing + POWER_2A copper pours + 14x NT* Reducer Pad bridges (ZERO Constraint Regions)",
                "L2_Bottom": "Near-continuous solid GND reference plane (minimal short jumpers <5mm only; zero splits under USB_DIFF_FS, ANALOG_SENSE, U0101, U0901, R0801)"
            }
        },
        "board_mechanical_ref": {
            "form_factor": "8858 (88.0 x 58.0 mm)",
            "mounting_holes": "4x M3 NPTH Phi3.30mm at (6,6), (6,52), (82,6), (82,52) mm with R=5.0mm keepout (non-electrical per 8858_formfactor.md)",
            "edge_keepout_mm": {"top_bottom_long_edges": 0.508, "left_right_card_guide": 3.1},
            "test_points": "None in schematic (OSP board; primary probing via CN1001 20P IDC + onboard CH342K UPDI + passive lands)."
        },
        "global_drc_defaults_mm": {
            "min_trace_width": 0.15,
            "default_trace_width": 0.20,
            "min_clearance": 0.18,
            "min_via_od": 0.60,
            "min_via_drill": 0.30,
            "copper_to_board_outline": 0.508
        },
        "net_classes": net_classes,
        "differential_pairs": [
            {
                "name": "DIFF_USB_COM",
                "positive": "USB_COM_DP",
                "negative": "USB_COM_DN",
                "trace_width_mm": 0.25,
                "gap_mm": 0.15,
                "clearance_mm": 0.30,
                "max_length_mismatch_mm": 2.0,
                "max_total_length_mm": 25.0,
                "notes": "USB 2.0 Full-Speed (12 Mbps) on 2-layer 1.6mm FR4. Strict straight-through order J0301 -> U0401 -> U0201, zero stubs, unbroken Bottom GND underneath."
            }
        ],
        "net_by_net_clearances": [
            {
                "rule_name": "CLR_USB_DIFF_TO_ALL",
                "from_class": "USB_DIFF_FS",
                "to_class": "ALL_OTHER",
                "clearance_mm": 0.30,
                "cad_enforcement": "Bound via NetClass USB_DIFF_FS Safe Spacing = CLR_USB_DIFF_FS (0.30mm Track / 0.15mm Pad).",
                "rationale": "Prevent crosstalk into/from USB_COM D+/D- differential pair."
            },
            {
                "rule_name": "CLR_ANALOG_TO_NOISY",
                "from_class": "ANALOG_SENSE",
                "to_nets": ["MCU_LED_PWM", "USB_COM_DP", "USB_COM_DN", "ADX_P02_CLK", "ADX_P11_SCK"],
                "clearance_mm": 0.35,
                "cad_enforcement": "Strictly enforced via NetClass ANALOG_SENSE Safe Spacing = CLR_ANALOG_SENSE (0.35mm Track / 0.15mm Pad vs all nets).",
                "rationale": "Protect 4-wire Kelvin pair & ADC VBUS_ISENSE/VBUS_VSENSE from PWM, USB, and SPI/clock switching edges."
            },
            {
                "rule_name": "CLR_POWER_2A_TO_SIG",
                "from_class": "POWER_2A",
                "to_class": "SIG_STD",
                "clearance_mm": 0.25,
                "cad_enforcement": "Bound via NetClass POWER_2A Safe Spacing = CLR_POWER_2A (0.25mm Track / 0.15mm Pad).",
                "rationale": "Additional electrical/thermal separation between 2A 5V trunk (12V misconnection tolerant upstream) and 3.3V logic signals."
            },
            {
                "rule_name": "CLR_AIN_TO_PWM",
                "from_nets": ["ADX_P01_AIN"],
                "to_nets": ["MCU_LED_PWM", "USB_COM_DP", "USB_COM_DN"],
                "clearance_mm": 0.30,
                "cad_enforcement": "Strictly enforced via per-net Safe Spacing override CLR_030MM (0.30mm Track / 0.15mm Pad) bound on ADX_P01_AIN and MCU_LED_PWM.",
                "rationale": "Protect ADX-BUS analog input P01 from onboard PWM and USB switching noise."
            }
        ],
        "per_net_clearance_overrides": [
            {"net": "ADX_P01_AIN", "safe_spacing_rule": "CLR_030MM", "routing_clearance_mm": 0.30, "pad_fanout_clearance_mm": 0.15},
            {"net": "MCU_LED_PWM", "safe_spacing_rule": "CLR_030MM", "routing_clearance_mm": 0.30, "pad_fanout_clearance_mm": 0.15}
        ],
        "region_rules_phase4_5": [],
        "reducer_pad_rules": [
            {"ref": "NT0103", "device": "ADX_RED_150_025", "wide_net": "USB_POW_VBUS", "thin_net": "USB_POW_VBUS_DIV",  "placement": "Adjacent to N_C0101/R0101/R0103"},
            {"ref": "NT0701", "device": "ADX_RED_150_040", "wide_net": "VBUS_PROT",    "thin_net": "VBUS_PROT_LDO",     "placement": "Adjacent to D0701/N_C0701/U0701"},
            {"ref": "N_NT0601", "device": "ADX_RED_150_070", "wide_net": "USB_POW_VBUS", "thin_net": "USB_POW_VBUS_A9",   "placement": "Directly above J0601.A9 (~0.9mm stub, 0.70mm width)"},
            {"ref": "N_NT0602", "device": "ADX_RED_150_070", "wide_net": "USB_POW_VBUS", "thin_net": "USB_POW_VBUS_B9",   "placement": "Directly above J0601.B9 (~0.9mm stub, 0.70mm width)"},
            {"ref": "N_NT0101", "device": "ADX_RED_150_030", "wide_net": "USB_POW_VBUS", "thin_net": "USB_POW_VBUS_U101", "placement": "Directly below U0101.5 (-Y, ~0.4mm stub, 0.30mm width)"},
            {"ref": "N_NT0102", "device": "ADX_RED_150_030", "wide_net": "VBUS_EFUSE",   "thin_net": "VBUS_EFUSE_U101",   "placement": "Directly above U0101.6 (+Y, ~0.4mm stub, 0.30mm width)"},
            {"ref": "K_NT0801", "device": "ADX_RED_150_020", "wide_net": "VBUS_EFUSE",   "thin_net": "VBUS_EFUSE_SNS",    "placement": "Directly at R0801.1 inner pad edge (true 4-wire Kelvin)"},
            {"ref": "K_NT0802", "device": "ADX_RED_150_020", "wide_net": "VBUS_PROT",    "thin_net": "VBUS_PROT_SNS",     "placement": "Directly at R0801.2 inner pad edge (true 4-wire Kelvin)"},
            {"ref": "NT0804", "device": "ADX_RED_150_025", "wide_net": "VBUS_PROT",    "thin_net": "VBUS_PROT_DIV",     "placement": "Adjacent to R0802/R0803 VSENSE divider"},
            {"ref": "N_NT0803", "device": "ADX_RED_040_020", "wide_net": "3V3",          "thin_net": "3V3_SENSE_V",       "placement": "Inline N_C0801.1 -> N_NT0803 -> U0801.3 (<=3mm total)"},
            {"ref": "N_NT0901", "device": "ADX_RED_040_020", "wide_net": "3V3",          "thin_net": "3V3_MCU_VDD",       "placement": "Inline N_C0902 -> N_C0901 -> N_NT0901 -> ~1mm -> U0901.4"},
            {"ref": "NT1101", "device": "ADX_RED_150_025", "wide_net": "USB_POW_VBUS", "thin_net": "USB_POW_VBUS_LED",  "placement": "Adjacent to R1104 fault LED branch"},
            {"ref": "NT1102", "device": "ADX_RED_150_025", "wide_net": "VBUS_PROT",    "thin_net": "VBUS_PROT_LED_SYS", "placement": "Adjacent to R1101/R1103 LED_SYS branch"},
            {"ref": "NT1301", "device": "ADX_RED_150_025", "wide_net": "VBUS_PROT",    "thin_net": "VBUS_PROT_LED_MCU", "placement": "Adjacent to R1301/R1302 LED_MCU branch"}
        ],
        "topology_and_dfm_constraints": [
            {
                "id": "TOPO-01",
                "title": "R0801 10mOhm True 4-Wire Kelvin via K_NT0801/K_NT0802",
                "nets": ["VBUS_EFUSE", "VBUS_EFUSE_SNS", "VBUS_PROT", "VBUS_PROT_SNS"],
                "requirement": "Place K_NT0801/K_NT0802 Pin 1 (W) directly at inner edges of R0801 (1206) pads with zero shared 2A trunk; route VBUS_EFUSE_SNS/VBUS_PROT_SNS as symmetric 0.20mm pair to U0801.4/5."
            },
            {
                "id": "TOPO-02",
                "title": "USB-COM ESD Straight-Through Flow (Zero Stubs) & 180-deg Orientation Guard",
                "nets": ["USB_COM_DP", "USB_COM_DN", "USB_COM_VBUS"],
                "requirement": "Place U0401 (USBLC6-2SC6) immediately behind J0301 and route D+/D- straight through pins 1->6 / 3->4 to U0201 (CH342K) with zero T-stubs; verify Pin 1 orientation (180-deg flip shorts VBUS-GND). Place N_C0401 right at U0401.5 and short GND via at Pin 2."
            },
            {
                "id": "TOPO-03",
                "title": "2-Layer Bottom GND Plane Continuity",
                "nets": ["GND"],
                "requirement": "Keep Bottom layer as an unbroken GND plane beneath USB_COM_DP/DN, U0401, U0801/R0801, U0101, and U0901. Any Bottom-layer signal crossover must be <5mm and stitched with flanking GND vias."
            },
            {
                "id": "TOPO-04",
                "title": "eFuse & TVS Surge Path Ordering",
                "nets": ["USB_POW_VBUS", "VBUS_PROT", "GND"],
                "requirement": "Route J0601 -> N_D0601 (SMF12A) -> C0601 -> N_C0101 -> U0101 (TPS259470) in strict inline order; place D0701 (SMF12A) directly on VBUS_PROT trunk before NT0701 -> U0701 LDO."
            },
            {
                "id": "TOPO-05",
                "title": "Thermal Pads, HotRod Copper & U0701 LDO Dissipation",
                "nets": ["GND", "USB_POW_VBUS", "VBUS_EFUSE", "3V3", "VBUS_PROT_LDO"],
                "requirement": "Thermal GND via arrays ONLY under true GND EPs: U0901.21 (QFN-20-EP; >=0.30mm drill, 0.60mm OD within |x|,|y|<=0.42mm, Bottom 100% tented) and U0201.11 (SSOP-10-EP). NEVER place GND vias under U0101 (HotRod Pin 5/6 VBUS bars; dissipate via Top VBUS copper pours). Maximize GND/IN/OUT copper area around U0701 (TPS70933DBVR, +85C thermal limit 85.7mA)."
            },
            {
                "id": "TOPO-06",
                "title": "3V3 Decoupling & N_NT0901/N_NT0803 Inline Proximity + U0801 C_LOAD <= 1nF",
                "nets": ["3V3", "3V3_MCU_VDD", "3V3_SENSE_V", "VBUS_ISENSE", "CH342_V3"],
                "requirement": "Place N_C0902 -> N_C0901 -> N_NT0901 -> ~1mm -> U0901.4 and N_C0801 -> N_NT0803 -> U0801.3 (<=3mm total) strictly inline. Place N_C0202 right at U0201.10. Never exceed C_LOAD <= 1nF on U0801.6 VBUS_ISENSE."
            },
            {
                "id": "TOPO-07",
                "title": "PCBA Critical Landmines (LED1101/502 Pin 3 Chamfer, CN1001 PBT 220C, MSL, No Ultrasonic, R1101 JP_PWR_LED)",
                "nets": ["VBUS_PROT_LED_SYS", "VBUS_PROT_LED_MCU", "LED_SYS_G_JP"],
                "requirement": "LED1101/502 (HVRTB-3433EPX): Chamfer is Pin 3 (B-), NOT Pin 1 (reverse-voltage incompatible -> verify CPL 100%); MSL-2; NO ultrasonic cleaning. CN1001 (C9039): PBT 220C/10s max -> NO reflow (THT wave/hand solder only), verify PTH drill 1.05-1.10mm & -Y Center Key. U0901: MSL-3. R1101 (0805 0R): unobstructed Top placement with silkscreen 'JP_PWR_LED'. J0601/J0301: THT shell legs shorter than 1.6mm PCB -> verify PiP paste fill. C0601-N_C0702 max real height 1.90mm (3D 1.30mm), R0801 max 0.90mm."
            },
            {
                "id": "TOPO-08",
                "title": "Reducer Pad Sync & Manufacturing Exclusion (PBP v3.0 R7)",
                "nets": ["USB_POW_VBUS", "VBUS_EFUSE", "VBUS_PROT", "3V3"],
                "requirement": "Run sync_reducer_pads.mjs at Stage 5A completion to generate bridging copper on all 14 NT* pads; verify 0 mask/paste openings and 0 NT* in BOM/clean CPL via verify_reducer_pads.py; add JLCPCB CAM remark confirming NT* bridging copper is intentional Net-Tie."
            }
        ]
    }

    OUT_PATH.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} (62/62 nets covered across {len(net_classes)} NetClasses, true One-Net-One-Rule + >=0.30mm via drill + 0 Constraint Regions)")


if __name__ == "__main__":
    main()
