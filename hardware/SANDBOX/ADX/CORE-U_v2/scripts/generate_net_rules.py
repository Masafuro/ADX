#!/usr/bin/env python3
"""Generate 3_nets/net_rules.json (SSOT for EasyEDA Pro pcb_Drc rule injection & Phase 4 PCB constraints).

Enforces 100% coverage of all 47 nets from 3_nets/net_inventory.json (no missing/extra/duplicate nets)
and embeds R8 source_sheets_sha256 for automatic staleness detection.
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
    assert len(all_nets) == 47, f"Expected 47 nets, got {len(all_nets)}"

    net_classes = [
        {
            "name": "GND_PLANE",
            "color": "#2E7D32",
            "trace_width_mm": {"min": 0.25, "default": 0.50, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["GND"],
            "rationale": "2-layer Bottom near-continuous solid GND reference plane + multi-via stitching under U301.21/U402.11 GND thermal pads (NOT under U101 HotRod VBUS bars) and around U401 ESD return. Pad fanout clearance separated to 0.15mm for 0.40/0.45mm QFN pitch compatibility."
        },
        {
            "name": "POWER_2A",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 0.20, "default": 1.50, "max": 5.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_POW_VBUS", "VBUS_EFUSE", "VBUS_PROT"],
            "rationale": "2.0A continuous / 3.0A eFuse limit trunk on 1oz 2-layer (default 1.50mm + Top copper pour => dT < 8C). min=0.20mm retained in CORE-U v2 because VBUS_EFUSE shares U201.4 SC-70-6 narrow Kelvin pad (see branch_rules; PBP v2.1 Reducer Pad target). Pad fanout clearance 0.15mm for U101 VQFN-10 (0.198mm gap)."
        },
        {
            "name": "POWER_LOGIC",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.20, "default": 0.40, "max": 1.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["3V3", "USB_COM_VBUS", "CH342_V3"],
            "rationale": "3.3V LDO rail (<=150mA), USB-COM local 5V rail (~15mA), and CH342K internal 3.3V V3 decoupling node. Keep decoupling MLCCs adjacent to IC pins. Pad fanout 0.15mm for U301/J401 pitch."
        },
        {
            "name": "USB_DIFF_FS",
            "color": "#7B1FA2",
            "trace_width_mm": {"min": 0.20, "default": 0.25, "max": 0.35},
            "via_mm": {"od": 0.50, "drill": 0.25},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["USB_COM_DP", "USB_COM_DN"],
            "rationale": "USB 2.0 Full-Speed (12 Mbps) symmetric differential pair on 2-layer 1.6mm FR4. Prioritize short length (<=25mm total), straight-through J401->U401->U402 zero-stub routing, and unbroken Bottom GND directly underneath. Pad fanout 0.15mm for J401 0.50mm USB-C pitch (0.198mm pad gap)."
        },
        {
            "name": "ANALOG_SENSE",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.18, "default": 0.25, "max": 0.50},
            "via_mm": {"od": 0.55, "drill": 0.30},
            "routing_clearance_mm": 0.35,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS_ISENSE", "VBUS_VSENSE"],
            "rationale": "Precision ADC inputs to ATtiny1616 (PA7/PA5). Enforces 0.35mm open-routing isolation from all other nets (strictly covers CLR_ANALOG_TO_NOISY 0.35mm); pad fanout separated to 0.15mm for U301 0.40mm QFN-20 (0.198mm gap) & U201 SC-70-6 (0.299mm gap)."
        },
        {
            "name": "HIGH_Z_PROT",
            "color": "#F9A825",
            "trace_width_mm": {"min": 0.15, "default": 0.20, "max": 0.40},
            "via_mm": {"od": 0.55, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "EFUSE_EN",
                "EFUSE_OVLO",
                "EFUSE_ILM",
                "EFUSE_DVDT",
                "EFUSE_FLT_N",
                "USB_COM_DET_IN"
            ],
            "rationale": "10k-100kOhm high-impedance protection, divider, and soft-start nodes. Place resistors/caps immediately adjacent to U101/U404 pins to minimize loop area. Pad fanout 0.15mm for U101 VQFN-10."
        },
        {
            "name": "SIG_STD",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.15, "default": 0.20, "max": 0.50},
            "via_mm": {"od": 0.55, "drill": 0.30},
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
            "rationale": "Standard 3.3V digital, ADX-BUS v5.0 I/O, Type-C CC Rd, and LED drive signals. Separate MCU_LED_PWM from ANALOG_SENSE and ADX_P01_AIN. Pad fanout 0.15mm for U301 0.40mm QFN-20."
        }
    ]

    # Strict 100% coverage & disjointness check
    assigned = []
    for nc in net_classes:
        assigned.extend(nc["nets"])
    assert len(assigned) == len(set(assigned)), "Duplicate net across NetClasses!"
    assigned_set = set(assigned)
    missing = all_nets - assigned_set
    extra = assigned_set - all_nets
    assert not missing and not extra, f"NetClass mismatch: missing={missing}, extra={extra}"

    rules = {
        "schema_version": "1.0",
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
                "L1_Top": "Single-side SMD/THT component placement + primary routing + POWER_2A copper pours",
                "L2_Bottom": "Near-continuous solid GND reference plane (minimal short jumpers only; zero splits under USB_DIFF_FS, ANALOG_SENSE, U101, U301)"
            },
            "future_note": "4-layer upgrade (L2 solid GND, L3 PWR/Sig) deferred to future revision after comparing 2-layer performance and cost against prior CORE-U builds."
        },
        "board_mechanical_ref": {
            "form_factor": "8858 (88.0 x 58.0 mm)",
            "mounting_holes": "4x M3 NPTH Phi3.30mm at (6,6), (6,52), (82,6), (82,52) mm with R=5.0mm keepout (non-electrical per 8858_formfactor.md)",
            "edge_keepout_mm": {"top_bottom_long_edges": 0.508, "left_right_card_guide": 3.1},
            "test_points": "None in schematic (OSP board; primary probing via CN301 20P IDC + onboard CH342K UPDI + passive lands)."
        },
        "global_drc_defaults_mm": {
            "min_trace_width": 0.15,
            "default_trace_width": 0.20,
            "min_clearance": 0.18,
            "min_via_od": 0.50,
            "min_via_drill": 0.25,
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
                "notes": "USB 2.0 Full-Speed (12 Mbps) on 2-layer 1.6mm FR4. Strict straight-through order J401 -> U401 -> U402, zero stubs, unbroken Bottom GND underneath."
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
                "rationale": "Protect ADC VBUS_ISENSE/VBUS_VSENSE from PWM, USB, and SPI/clock switching edges."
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
                "cad_enforcement": "Strictly enforced via per-net Safe Spacing override CLR_030MM (0.30mm Track / 0.15mm Pad) bound on ADX_P01_AIN and MCU_LED_PWM in overwriteNetRules().",
                "rationale": "Protect ADX-BUS analog input P01 from onboard PWM and USB switching noise."
            }
        ],
        "per_net_clearance_overrides": [
            {"net": "ADX_P01_AIN", "safe_spacing_rule": "CLR_030MM", "routing_clearance_mm": 0.30, "pad_fanout_clearance_mm": 0.15},
            {"net": "MCU_LED_PWM", "safe_spacing_rule": "CLR_030MM", "routing_clearance_mm": 0.30, "pad_fanout_clearance_mm": 0.15}
        ],
        "topology_and_dfm_constraints": [
            {
                "id": "TOPO-01",
                "title": "R201 10mOhm 4-Terminal Kelvin Sensing",
                "nets": ["VBUS_EFUSE", "VBUS_PROT"],
                "requirement": "Tap U201.4 (IN+) and U201.5 (IN-) symmetrically from the inner edges of R201 (1206 10mOhm) pads using narrow 0.20mm Kelvin sense traces; never share high-current 2A trunk segments between R201 and U201."
            },
            {
                "id": "TOPO-02",
                "title": "USB-COM ESD Straight-Through Flow (Zero Stubs)",
                "nets": ["USB_COM_DP", "USB_COM_DN", "USB_COM_VBUS"],
                "requirement": "Place U401 (USBLC6-2SC6) immediately behind J401 and route D+/D- straight through U401 pins 1/6 and 3/4 to U402 (CH342K) with zero T-stubs; place C401 (100nF) right at U401 Pin 5 and drop short low-inductance via to Bottom GND at Pin 2."
            },
            {
                "id": "TOPO-03",
                "title": "2-Layer Bottom GND Plane Continuity",
                "nets": ["GND"],
                "requirement": "Keep Bottom layer as an unbroken GND plane beneath USB_COM_DP/DN, U401, U201/R201, U101, and U301. Any Bottom-layer signal crossover must be short (<5mm) and stitched with flanking GND vias."
            },
            {
                "id": "TOPO-04",
                "title": "eFuse & TVS Surge Path Ordering",
                "nets": ["USB_POW_VBUS", "VBUS_PROT", "GND"],
                "requirement": "Route J101 -> D101 (SMF12A) -> C102 -> C101 -> U101 (TPS259470) in strict inline order; similarly place D103 (SMF12A) near CN301/VBUS_PROT entry before U102 LDO."
            },
            {
                "id": "TOPO-05",
                "title": "Thermal Pad & HotRod Copper Dissipation (U101 / U301 / U402)",
                "nets": ["GND", "USB_POW_VBUS", "VBUS_EFUSE"],
                "requirement": "Place thermal GND via arrays ONLY under true GND exposed pads: U301.21 (QFN-20-EP; keep 0.60mm OD via centers within |x|,|y| <= 0.42mm to clear 0.35mm Via-to-SMD-Pad rule on ANALOG_SENSE) and U402.11 (SSOP-10-EP). NEVER place GND vias under U101 (TPS259470A HotRod VQFN-10 has NO central GND EP; its central bars are Pin 5 USB_POW_VBUS and Pin 6 VBUS_EFUSE — dissipate heat via wide Top-layer VBUS copper pours instead)."
            },
            {
                "id": "TOPO-06",
                "title": "High-Z Divider & Decoupling Proximity",
                "nets": ["EFUSE_EN", "EFUSE_OVLO", "EFUSE_ILM", "EFUSE_DVDT", "USB_COM_DET_IN", "3V3", "CH342_V3"],
                "requirement": "Place R103-R107/C106 directly adjacent to U101, R403/R404 directly adjacent to U404, C403 right at U402 Pin 10, and C301/C302 right at U301 Pin 4/3."
            },
            {
                "id": "TOPO-07",
                "title": "R501 (JP_PWR_LED 0805 0R) Serviceability",
                "nets": ["VBUS_PROT", "LED_SYS_G_JP"],
                "requirement": "Place R501 (0805) in an unobstructed Top-side location with clear silkscreen 'JP_PWR_LED' so users can easily desolder it for ultra-low-power Mode 1 deep sleep."
            }
        ],
        "branch_rules": [
            {
                "net": "USB_POW_VBUS",
                "future_pbp_v2_1_target": "Reducer Pad (ADX_RED_150_025) for R103/R105/R504 branches",
                "trunk": {"path": ["J101.A9/B9", "D101.1", "C102.1", "C101.1", "U101.5"], "min_width_mm": 1.50},
                "branches": [
                    {"to": ["R103.1", "R105.1"], "tap_node": "C101.1", "width_mm": 0.25, "role": "eFuse UVLO/OVLO divider"},
                    {"to": ["R504.1"], "tap_node": "C102.1", "width_mm": 0.25, "role": "LED_SYS Red fault pull-up (<2mA)"}
                ]
            },
            {
                "net": "VBUS_EFUSE",
                "future_pbp_v2_1_target": "Reducer Pad (ADX_RED_150_020) proven in lab/reducer_pad_sample1",
                "trunk": {"path": ["U101.6", "C103.1", "R201.1"], "min_width_mm": 1.50},
                "branches": [
                    {"to": ["U201.4"], "tap_node": "R201.1 (inner pad edge)", "width_mm": 0.20, "role": "35uA 4-wire Kelvin IN+ sense"}
                ]
            },
            {
                "net": "VBUS_PROT",
                "future_pbp_v2_1_target": "Reducer Pad (ADX_RED_150_020 / ADX_RED_150_040 / ADX_RED_150_025) per report/reducer_pad_rd_report.md",
                "trunk": {"path": ["R201.2", "D103.1", "CN301.17-20"], "min_width_mm": 1.50},
                "branches": [
                    {"to": ["U201.5"], "tap_node": "R201.2 (inner pad edge)", "width_mm": 0.20, "role": "35uA 4-wire Kelvin IN- sense"},
                    {"to": ["C104.1", "U102.1"], "tap_node": "D103.1", "width_mm": 0.40, "role": "3V3 LDO input (<=150mA)"},
                    {"to": ["R202.1", "R501.1", "R503.1", "R505.1", "R506.1"], "tap_node": "R201.2", "width_mm": 0.25, "role": "VSENSE divider & LED anodes (<15mA)"}
                ]
            }
        ]
    }

    OUT_PATH.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} (47/47 nets covered across {len(net_classes)} NetClasses, 2-layer FR4-TG155 1oz OSP)")


if __name__ == "__main__":
    main()
