<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP Independent Adversarial Audit Playbook (`pbp_audit_playbook.md` v3.0)

- **Version**: **v3.0** (2026-12-01)
- **Audience**: **Separate-context, read-only independent audit AIs** (Phase 2 / Phase 3 / Phase 5B), isolated from the design AI, and design AIs performing pre-audit self-checks
- **Parent Rules**: [pbp_rules.md](pbp_rules.md) (R1 Andon, R3 Role Boundaries, R9 SHA-256 Freshness)

> [!CAUTION]
> **An independent audit AI must never trust the design AI's summaries, claims, or justifications.**  
> Every pass/fail judgment must be derived strictly from primary evidence that the auditor reads and recomputes directly: **original manufacturer PDFs, raw JSON, on-disk `sheet.json` files, raw Gerber / Drill / CPL / BOM binaries, and rendered PNG images**. The auditor must never modify files or circuits.

---

## 1. Common Principles & Verdict Taxonomy

### 1.1 Context Isolation & Primary-Source Discipline
1. **Clean Context Launch**: Launch as a fresh read-only subagent with zero inherited conversation history from the design thread.
2. **Direct Visual Reading of Scanned / Drawing PDFs**: Text extraction (`fitz`, etc.) on connector, LED, and TVS datasheet drawings is often empty or garbled. Always use multimodal image reading to inspect pin numbering, mechanical dimensions, chamfer locations, and polarity directly.
3. **Zero-Regression Verification**: On re-audits (Rev 2 and later), do not check only previously `FAIL` items. Re-verify all previously `PASS` items to confirm no regressions, and place a **Remediation Closure Table** at the top of the report.

### 1.2 Unified Verdict Taxonomy

| Verdict | Meaning | Gate Clearance |
| :---: | :--- | :---: |
| **`PASS`** | Zero defects found in primary data; all criteria satisfied | **Cleared** |
| **`PASS WITH NOTES`** | **`FAIL = 0`**. Only minor findings (`WARN` / `NOTE`) remain that do not impair electrical, thermal, mechanical, safety, or manufacturing yield | **Cleared** (human may freeze after acknowledging `WARN` items) |
| **`FAIL`** | **One or more** critical defects exist in electrical design, ratings, transients, safety, standards compliance, manufacturing, data consistency, or R9 freshness | **Blocked (trigger Andon immediately)** |

- **Required Footer**: Every audit report must end with the **Overall Verdict (`FAIL / WARN / PASS` counts)**, **Gate Clearance (`CLEARED` / `BLOCKED`)**, and an **Independent Audit Sign-Off Statement**.

---

## 2. Gate 1: Phase 2 Single-Page Independent PDF Audit (`2_pages/SXX/audit.md`)

**Primary Inputs**: Original manufacturer PDFs for the 3M Parent Component (`pin_count >= 3`) and all 2-terminal parts, `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, and the target hardware specification.

### Checklist (Cross-Check Every Item Against Primary PDFs)

| ID | Category | Adversarial Check | Example `FAIL` Criteria |
| :-: | :--- | :--- | :--- |
| **P2-01** | **Pinout & Package Match** | Cross-check every pin number, pin name, and function (including EP) of the 3M Parent Component against the exact package drawing in the original PDF (`netlist.json` basis) | Wrong pin number, EP misidentified as GND/VBUS, symbol-to-footprint pin mismatch |
| **P2-02** | **Absolute Maximum Ratings & Derating** | Recompute operating voltage, reverse voltage, OVLO/TVS maximum clamping voltage, current, power dissipation (1/2–1/3 margin), and operating temperature range (e.g., `-40 to +85°C` / `+105°C`) | Max clamping voltage > downstream IC abs max rating, power rating exceeded, insufficient temperature range |
| **P2-03** | **Multi-Mode, Transient & Backfeed Analysis** | Check sneak paths, Hi-Z floating nodes, and ghost illumination via Zener/diode leakage during unpowered, single-sided power, sleep, startup transient, and protection-tripped states | Current leakage during power-off mode, floating gate, wrong choice between bidirectional and unidirectional TVS |
| **P2-04** | **Passive Components & Intentional N.C.** | Check MLCC effective capacitance under DC bias and actual height (3D model delta), resistor tolerance and voltage rating, PDF justification for every intentional N.C. pin (internal pull-up, high-Z, etc.), and green `×` flag presence | Unjustified N.C., low-voltage pin tied directly to rail, SCH DRC error or floating pin > 0 |
| **P2-05** | **Reducer Pad (`NT*`) Compliance** | On pages containing `NT*`: verify Pin 1 (Wide) / Pin 2 (Thin) orientation, separation of trunk and branch net names, and **`0` occurrences of `NT*` in `bom.csv`** | Reversed Wide/Thin orientation, `NT*` leaked into `bom.csv`, trunk and branch left merged |
| **P2-06** | **BOM, Netlist & Visual Quality** | `netlist_verify.json` `errors == 0`, `bom.csv` MPNs/quantities match `sheet.json`, no overlapping text, ambiguity, or missing polarity markers in `schematic.png` | Netlist mismatch, wrong LCSC part number, severe readability defect on schematic |
| **P2-07** | **Downstream Pitfall Extraction** | Record PCB/PCBA/FW pitfalls stated in original PDFs (reflow temperature limits, chamfered pin number, MSL, no ultrasonic cleaning, 4-wire Kelvin, thermal via limits) as `NOTE`/`WARN` for downstream handoff | — (must be logged without omission) |

---

## 3. Gate 2: Phase 3 Cross-Page Audit & 3-Way BOM Lock (`3_nets/cross_page_audit.md`)

**Primary Inputs**: All `2_pages/S*/sheet.json`, integrated `sch_drc_report.json`, `sch_netlist_easyeda.json`, `sch_netlist_verify.json`, `sch_bom_easyeda.csv`, `net_inventory.json`, `net_rules.json`, `pcb_rules_applied.json`, `final_bom.csv`, parts database (`parts.sqlite`), and target specifications (`ADX-BUS-SPEC`, `8858`, etc.).

### Checklist

| ID | Category | Adversarial Check | Example `FAIL` Criteria |
| :-: | :--- | :--- | :--- |
| **P3-01** | **Integrated SCH DRC & Netlist Integrity** | Integrated SCH DRC `strictPass = true` (0 Errors / 0 Warnings / 0 Floating / 0 `SHOWDANDLING`); 100% match across all components, pins, and nets | >= 1 warning, unconnected NetPort, pin count mismatch |
| **P3-02** | **Cross-Domain Power, Transients & Totals** | Cross-page backfeed/sneak paths, total downstream capacitance after LDO/eFuse (inrush and stability), total load current and thermal budget, bus specification pinout (`ADX-BUS-SPEC-v5.0`) | Cross-domain sneak path, LDO max load capacitance exceeded, bus pin definition violation |
| **P3-03** | **True `One Net, One Rule` & Rule Injection** | Every net assigned to a NetClass with no gaps or overlaps; **no thin-trace compromise in `minWidth` on high-current trunks** (branches separated via `NT*`); Pad/Track separation in 13×13 `Safe Spacing`; **all NetClass via drill diameters `>= 0.30 mm`**; 100% readback match after injection and `0` unrouted pad DRC errors | Compromised trunk `minWidth`, `0.25 mm` micro-drill defined, unrouted pad DRC > 0, injected rule readback mismatch |
| **P3-04** | **Package Physical & Thermal Constraints (`AUD-12` Class)** | Verify major IC footprints (VQFN/HotRod/SC-70/Type-C/IDC, etc.) against original PDFs (EP electrical potential, allowed thermal via coordinates, minimum pad spacing) | VBUS HotRod bar mistaken for GND EP, EP vias planned outside allowed zone, footprint dimension mismatch |
| **P3-05** | **3-Way BOM Reconciliation & Cost Check** | Zero part-number or quantity drift across (1) integrated EasyEDA BOM, (2) aggregate of all frozen `sheet.json` files, and (3) parts DB (stock & tier pricing); **`0` `NT*` entries in BOM**; no pricing-tier calculation bug | Any MPN/quantity discrepancy, `NT*` leaked into BOM, unhandled out-of-stock part, cost calculation error |
| **P3-06** | **R9 SHA-256 Freshness Chain** | Independently recompute SHA-256 of every on-disk `2_pages/S*/sheet.json` and verify 100% match with all `3_nets/` JSON files | Any single `[STALE]` page mismatch |

---

## 4. Gate 3: Phase 5B Independent PCB / DFM / Manufacturing Binary Audit (`5_route/pcb_audit.md`)

**Primary Inputs**: `3_nets/net_rules.json`, `3_nets/final_bom.csv`, `4_preplace/preplace_report.json`, `5_route/pcb_drc_report.json`, `5_route/sync_report.json`, `5_route/reducer_pad_audit.json`, `5_route/pcb_rules_verification.json`, all on-disk `2_pages/S*/sheet.json`, **raw manufacturing package** (all Gerber/Drill files inside `gerber.zip`, `cpl.csv`, `cpl_raw.xlsx`, `bom.csv`), and rendered PNG images.

### Standard 12-Item Audit Matrix (`PCB-AUD-01` to `PCB-AUD-12`)

| Audit ID | Category | Independent Verification Method (Raw Binaries / Data) | `FAIL` Criteria |
| :--- | :--- | :--- | :--- |
| **`PCB-AUD-01`** | **Live EasyEDA PCB DRC & Region Rules** | Confirm `totalErrors == 0` (`conn == 0`, `nonConn == 0`) in `pcb_drc_report.json`; verify scope and positive/negative controls of local fanout Region Rules | >= 1 DRC error, >= 1 unrouted net, Region Rule leakage |
| **`PCB-AUD-02`** | **Human `Lock` Immutability & Placement Match** | 3-way check across `4_preplace/preplace_report.json`, live final coordinates, and `cpl.csv` to compute drift of every `Lock` component | `Lock` component position drift `> 0.001 mm` or rotation drift `> 0.0°` |
| **`PCB-AUD-03`** | **Reducer Pad & `One Net, One Rule` Integrity** | Cross-check all 7 `verify_reducer_pads.py` checks (`CHK-01`–`CHK-07`) against raw Gerber: (1) same-layer bridging copper on every `NT*`, (2) continuous copper polygon in `.GTL`/`.GBL`, (3) `0` `NT*` openings in `.GTS`/`.GBS`/`.GTP`/`.GBP`, (4) `0` `NT*` entries in BOM/clean CPL, (5) trunk and thermal copper widths compliant | >= 1 unbridged `NT*`, mask/paste opening > 0, `NT*` in BOM/CPL, trunk necked down |
| **`PCB-AUD-04`** | **Power Trunk, 4-Wire Kelvin & Surge Order (`TOPO`)** | Verify from `.GTL`/raw track coordinates: inner-edge independent 4-wire Kelvin taps (zero shared high-current trunk), series surge protection order (Connector → TVS → Capacitor → Protection IC), and zero unnecessary vias in high-current trunks | Kelvin shares high-current trunk, reversed TVS order, undersized via in series on 2A trunk |
| **`PCB-AUD-05`** | **Differential Pairs & Micro-Drill Exclusion** | Independently compute Dijkstra shortest path lengths from raw track/via graph; check P2P skew, total length, stub length, and underlying GND continuity. Parse `.DRL` directly to count drills `< 0.30 mm` | Skew/length/stub over spec, split reference GND underneath, >= 1 drill `< 0.30 mm` in `.DRL` |
| **`PCB-AUD-06`** | **Reference GND Plane Continuity** | For 2-layer boards, run connected-component analysis on all Bottom L2 tracks to measure jumper lengths (`< 5.00 mm`). Check for L2 intrusions under protection ICs, analog sense nodes, and shunts. Confirm single continuous `G36` copper pour in `.GBL` | L2 connected jumper `>= 5.00 mm`, L2 intrusion under protection IC/shunt, split GND plane |
| **`PCB-AUD-07`** | **Thermal Via Rules & Bottom Tenting** | Verify compliance with original PDF / `AUD-12` (e.g., 0 vias under HotRod, QFN EP via coordinate bounds). Parse `.GBS` (Bottom Solder Mask) directly to compute bottom tenting ratio for all vias | Via in prohibited zone, EP via outside allowed bounds, untented opening under EP |
| **`PCB-AUD-08`** | **Mechanical Spec, Outline, M3, Keepout & V-Cut** | Verify `.GKO` outline dimensions, `.DRL` (NPTH) M3 hole coordinates/diameters, intrusion of copper/vias/parts into card-guide bands, board edges, M3 seatings, or optical marker zones, and V-cut edge overhang (`Y > 0`) | Outline/M3 error, keepout intrusion, copper/component overhang across V-cut edge |
| **`PCB-AUD-09`** | **Routing Geometry Quality (45° / Acute / Stubs)** | Check all track angles (within tolerance of 0°/45°/90°), micro-stubs `< 0.05 mm`, acute acid traps, and unchamfered 90° bends | Non-45° routing or micro-stubs (`FAIL`, or minor corner cases logged as `WARN`) |
| **`PCB-AUD-10`** | **Silkscreen Quality (`.GTO` vs `.GTS`, Upright, Polarity)** | Compute geometric intersection of `.GTO` strokes with `.GTS` mask openings; visually inspect PNGs for upside-down 180° text, polarity/Pin 1 markers, board name, and revision | Wrong/missing polarity or Pin 1 marking (`FAIL`). Minor CAM-clipped overlaps logged as `WARN` with count |
| **`PCB-AUD-11`** | **Manufacturing Package & JLCPCB Capability** | Verify complete Gerber set, `.GTP` stencil openings, 1:1 exact match between clean UTF-8 `cpl.csv` and frozen `final_bom.csv`, SHA-256 match against `manufacturing/*_bom.csv`, and compliance with JLCPCB standard capabilities | Missing file, CPL/BOM count/MPN/rotation mismatch, BOM SHA-256 mismatch |
| **`PCB-AUD-12`** | **R9 SHA-256 Freshness Chain Integrity** | Recompute SHA-256 of every on-disk `2_pages/S*/sheet.json` live and cross-check against all Phase 3 / 4 / 5 logs | Any single `[STALE]` mismatch |

### Required Structure of `pcb_audit.md`
1. **Overall Verdict**: `PASS` / `PASS WITH NOTES` / `FAIL`, with `FAIL / WARN / PASS` counts and summary of remaining `WARN` items
2. **Rev N-1 → Rev N Remediation Closure Table** (mandatory on re-audits)
3. **12-Item Audit Results Table (`PCB-AUD-01`–`12`)**: concrete measured values as evidence for each item
4. **Visual Inspection Findings (4 PNGs)**: observations from rendered view, Top, Bottom, and overlay PNGs
5. **JLCPCB Fabrication & SMT Readiness Checklist** (layer count, outline, min trace/space, min via drill, NPTH/PTH, tenting, single-sided SMT, CAM notes)
6. **Explicit Sign-Off Statement**: `CLEARED` / `BLOCKED` status and rationale
