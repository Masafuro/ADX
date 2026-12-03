#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Generate 3_nets/net_rules.json (ANDON G3 / PBP v3.0 SSOT for EasyEDA Pro pcb_Drc rule injection).

Prototype_CARD v1.1 Bare PCB (2-layer FR4-TG155 1.6mm 1oz ENIG):
  1. True "One Net, One Rule" via 2 ADX Reducer Pads (NT0201, NT0301) -> ZERO Constraint Regions:
     - POWER_2A (VBUS): min=1.20mm / default=1.50mm, via drill 0.35mm / OD 0.70mm
     - POWER_LOGIC (VBUS_LDO_IN, 3V3_LDO_OUT, 3V3): min=0.40mm / default=0.50mm, via drill 0.30mm / OD 0.60mm
     - POWER_BRANCH (VBUS_LED_5V): min=0.25mm / default=0.30mm, via drill 0.30mm / OD 0.60mm
     - COPLANAR_SIG (ADX_P01_AIN, ADX_P02_EXTCLK): min=0.25mm / default=0.30mm, routing clr=0.30mm
     - STD_SIG (ADX_P03..P11, LED_5V_ANODE, LED_3V3_ANODE): min=0.25mm / default=0.25mm, routing clr=0.20mm
     - GND: plane / 0.40mm default, via drill 0.30mm / OD 0.60mm
  2. ALL NetClasses enforce min via drill >= 0.30 mm (JLCPCB 2-layer free tier).
  3. 100% coverage of all 19 nets from 3_nets/net_inventory.json + R9 source_sheets_sha256 lock.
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
    assert len(all_nets) == 19, f"Expected 19 nets, got {len(all_nets)}"

    net_classes = [
        {
            "name": "GND",
            "color": "#2E7D32",
            "trace_width_mm": {"min": 0.25, "default": 0.40, "max": 3.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["GND"],
            "rationale": "2-layer Bottom continuous solid GND reference plane (with clean clearance around universal THT holes) + Top GND coplanar guard for CN0101 Pins 1/3/5 & Pin 16 firewall + wide thermal GND copper and thermal vias at U0301.2 (TPS70933DBVR)."
        },
        {
            "name": "POWER_2A",
            "color": "#D32F2F",
            "trace_width_mm": {"min": 1.20, "default": 1.50, "max": 5.00},
            "via_mm": {"od": 0.70, "drill": 0.35},
            "routing_clearance_mm": 0.25,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS"],
            "rationale": "TRUE One-Net-One-Rule 2A-3A bidirectional 5V (4.5-5.5V) VBUS trunk on 1oz 2-layer (min=1.20mm, default=1.50mm + solid Top 2x2 copper pour uniting CN0101.17-20 and J0201.33-40). ZERO Constraint Regions: 5V LED branch isolated via NT0201 (ADX_RED_150_025) and LDO input isolated via NT0301 (ADX_RED_150_040)."
        },
        {
            "name": "POWER_LOGIC",
            "color": "#F57C00",
            "trace_width_mm": {"min": 0.40, "default": 0.50, "max": 1.50},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS_LDO_IN", "3V3_LDO_OUT", "3V3"],
            "rationale": "TRUE One-Net-One-Rule 3.3V Smart Zone LDO path (min=0.40mm, default=0.50mm; >=1.0A capacity for TPS70933 150mA rated / 200-500mA I_CL). Every connected pad (NT0301.2=0.400mm, U0301.1/5=0.599mm, R0201/02/0401=0.808mm, N_C0301..03>=0.800mm, R0301=1.133mm, J0401=1.801mm) is >=0.40mm."
        },
        {
            "name": "POWER_BRANCH",
            "color": "#FB8C00",
            "trace_width_mm": {"min": 0.25, "default": 0.30, "max": 1.00},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["VBUS_LED_5V"],
            "rationale": "Low-current (~1mA) 5V LED indicator branch downstream of NT0201 (ADX_RED_150_025, Pin 2 width=0.250mm) to R0204.1 (0.808mm)."
        },
        {
            "name": "COPLANAR_SIG",
            "color": "#00838F",
            "trace_width_mm": {"min": 0.25, "default": 0.30, "max": 0.60},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.30,
            "pad_fanout_clearance_mm": 0.15,
            "nets": ["ADX_P01_AIN", "ADX_P02_EXTCLK"],
            "rationale": "ADX-BUS-SPEC-v5.0 coplanar-guarded analog/clock lines (CN0101 Pins 2 & 4 flanked by GND Pins 1, 3, 5). Short straight top-layer routing to J0201.{3,4} & {7,8} with 0.30mm routing clearance and continuous GND shielding."
        },
        {
            "name": "STD_SIG",
            "color": "#1976D2",
            "trace_width_mm": {"min": 0.25, "default": 0.25, "max": 0.60},
            "via_mm": {"od": 0.60, "drill": 0.30},
            "routing_clearance_mm": 0.20,
            "pad_fanout_clearance_mm": 0.15,
            "nets": [
                "ADX_P03_DE",
                "ADX_P04_TX",
                "ADX_P05_RX",
                "ADX_P06_SCL",
                "ADX_P07_SDA",
                "ADX_P08_CS",
                "ADX_P09_MOSI",
                "ADX_P10_MISO",
                "ADX_P11_SCK",
                "LED_5V_ANODE",
                "LED_3V3_ANODE"
            ],
            "rationale": "Standard 3.3V ADX-BUS v5.0 digital breakout signals (P03..P11) and LED series anode nodes (LED_5V_ANODE, LED_3V3_ANODE). Every pad is >=0.808mm."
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
            "mode": "bare_pcb",
            "add_into_bom_policy": "ALL_FALSE (0 manufacturing BOM rows; hand-solder reference_bom.csv provided separately)"
        },
        "pcb_stackup": {
            "layers": 2,
            "material": "FR4-TG155",
            "thickness_mm": 1.6,
            "copper_oz": {"top": 1.0, "bottom": 1.0},
            "surface_finish": "ENIG",
            "layer_plan": {
                "L1_Top": "Single-side component footprints (15 reference + 2 NT* Reducer Pads) + Top-only SMD wings (260 free pads) + primary short straight routing + VBUS 2x2 solid pour + Top coplanar GND guard",
                "L2_Bottom": "Near-continuous solid GND reference plane in Smart Zone & Bus region (clean solder-friendly clearance around independent universal THT pads; zero splits under CN0101->J0201 coplanar bus and U0301 thermal area)"
            }
        },
        "board_mechanical_ref": {
            "form_factor": "8858 (88.0 x 58.0 mm, C0 corners, origin bottom-left (0,0))",
            "mounting_holes": "4x M3 NPTH Phi3.30mm at (6,6), (6,52), (82,6), (82,52) mm with R=5.0mm keepout (non-electrical per 8858_formfactor.md)",
            "optical_markers": "OMITTED (M1-M4 omitted per approved concept.md to maximize left/right Top SMD wings 260 pads)",
            "edge_keepout_mm": {"top_bottom_long_edges": 0.508, "left_right_card_guide": 3.1},
            "universal_zones": {
                "io_edge_large_pads": "52 independent THT pads (2x26, Y=2.90/5.44mm, X=12.25..75.75mm, drill Phi1.25mm / pad Phi1.95mm, 2.54mm/5.08mm dual compatible)",
                "main_tht_grid": "Independent 2.54mm THT pads (drill Phi0.91mm / pad Phi1.52mm) excluding Smart Zone & CN0101/J0201",
                "top_smd_wings": "260 independent Top-only SMD pads (26x5x2, 1.27mm pitch, 0.89x0.89mm)"
            }
        },
        "global_drc_defaults_mm": {
            "min_trace_width": 0.20,
            "default_trace_width": 0.25,
            "min_clearance": 0.20,
            "min_via_od": 0.60,
            "min_via_drill": 0.30,
            "copper_to_board_outline": 0.508
        },
        "net_classes": net_classes,
        "differential_pairs": [],
        "net_by_net_clearances": [
            {
                "rule_name": "CLR_POWER_2A_TO_ALL",
                "from_class": "POWER_2A",
                "to_class": "ALL_OTHER",
                "clearance_mm": 0.25,
                "cad_enforcement": "Bound via NetClass POWER_2A Safe Spacing = CLR_POWER_2A (0.25mm Track / 0.15mm Pad).",
                "rationale": "Electrical & thermal separation between 2A-3A 5V VBUS trunk and 3.3V logic/bus lines (with Pin 16 GND firewall)."
            },
            {
                "rule_name": "CLR_COPLANAR_TO_ALL",
                "from_class": "COPLANAR_SIG",
                "to_class": "ALL_OTHER",
                "clearance_mm": 0.30,
                "cad_enforcement": "Bound via NetClass COPLANAR_SIG Safe Spacing = CLR_COPLANAR_SIG (0.30mm Track / 0.15mm Pad).",
                "rationale": "Protect ADX_P01_AIN and ADX_P02_EXTCLK inside CN0101 Pins 1/3/5 coplanar GND guard."
            }
        ],
        "per_net_clearance_overrides": [],
        "region_rules_phase4_5": [],
        "reducer_pad_rules": [
            {
                "ref": "NT0201",
                "device": "ADX_RED_150_025",
                "wide_net": "VBUS",
                "thin_net": "VBUS_LED_5V",
                "placement": "Directly between VBUS trunk/pour and R0204.1 (5V Green LED branch in Smart Zone)"
            },
            {
                "ref": "NT0301",
                "device": "ADX_RED_150_040",
                "wide_net": "VBUS",
                "thin_net": "VBUS_LDO_IN",
                "placement": "Directly between VBUS trunk/pour and N_C0301.1 / U0301.1 (TPS70933 LDO input in Smart Zone)"
            }
        ],
        "topology_and_dfm_constraints": [
            {
                "id": "TOPO-01",
                "title": "CN0101 -> J0201 Zero-Crossing Direct Breakout & Coplanar Guard",
                "requirement": "CN0101 Hard Lock at (44.0, 51.0) mm, J0201 aligned at (44.0, 42.27) mm. All 20 columns route straight Top-layer without crossing. Pins 1, 3, 5 form continuous GND coplanar shield around P01_AIN (Pin 2) & P02_EXTCLK (Pin 4); Pin 16 GND firewall separates P11_SCK from VBUS Pins 17-20."
            },
            {
                "id": "TOPO-02",
                "title": "VBUS 2x2 Solid Copper Pour & NT0201/NT0301 Branch Isolation",
                "requirement": "Unite CN0101.17-20 and J0201.33-40 with wide >=1.50mm solid Top copper pour. Tap VBUS_LDO_IN exclusively via NT0301 (ADX_RED_150_040) and VBUS_LED_5V exclusively via NT0201 (ADX_RED_150_025)."
            },
            {
                "id": "TOPO-03",
                "title": "U0301 (TPS70933DBVR) Pin 3 (EN) Strict Isolation & Thermal/Decoupling",
                "requirement": "U0301.3 (EN) and U0301.4 (NC) MUST remain 100% isolated (zero stubs, vias, or test pads). N_C0301 (IN) and N_C0302/N_C0303 (OUT) <=2mm from U0301 pins with shortest direct return to U0301.2 (GND). Provide wide GND copper + thermal vias (>=0.30mm drill) at U0301.2."
            },
            {
                "id": "TOPO-04",
                "title": "U0301 3V3 Output Total Capacitance & R0301 Isolation Jumper",
                "requirement": "Onboard 3V3 total capacitance is 4.8uF (N_C0302 4.7uF + N_C0303 100nF), safely inside TPS70933 stable range 2.2-47uF. Route U0301.5 -> N_C0302/03 -> R0301 (0R 0805 jumper) -> 3V3 rail (J0401, R0401, R0201/R0202) at >=0.40mm."
            },
            {
                "id": "TOPO-05",
                "title": "Zero Microdrills & Bare PCB Solderability",
                "requirement": "All vias strictly >=0.30mm drill (0.60mm OD; POWER_2A 0.35/0.70mm). NT0201/NT0301 synchronized via sync_reducer_pads.mjs with 0 solder mask / paste openings."
            }
        ]
    }

    OUT_PATH.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(net_classes)} NetClasses covering {len(assigned)}/19 nets, Constraint Region=0, all via drills >=0.30mm)")


if __name__ == "__main__":
    main()
