<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3 (Phase 3) Adversarial Cross-Page Audit Report — ADX Andon CARD (v2.1 Full PCBA)

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project / Revision** | `ADX Andon CARD` (`Sandbox_ADX_Andon_Card_INTEGRATED` / v2.1 Full PCBA) |
| **Audit Gate & Scope** | **Gate 3 (Phase 3) Cross-Page Audit (`P3-01` – `P3-06`)** per `hardware/pbp/pbp_audit_playbook.md` v3.0 §3 |
| **Audit Date** | 2026-12-03 |
| **Auditor Role** | Isolated Read-Only Hardware Audit Engineer (clean context; zero modifications performed) |
| **Primary Specs Audited** | `pbp_audit_playbook.md` v3.0, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `docs/spec/ADX_PINOUT.md` (`ADX-BUS-SPEC-v5.0`), `docs/ja/8858_formfactor.md`, `hardware/library/reducer_pad/spec/catalog.json` v1.1.0 |
| **Primary Project Artifacts** | `concept.md`, `1_architecture/architecture_contract.md`, `1_architecture/parent_pages_manifest.json`, `2_pages/approval.md`, all 16 `2_pages/S01..S16/sheet.json` & `audit.md`, `parts_db/parts.sqlite` (RO), `3_nets/` (all JSON/CSV/MD), `parts_db/datasheets/` (primary manufacturer PDFs text + visual read) |
| **Integrated Project UUID** | `0be5d8f9940ea0185b08cf008bcf32df6f70cb871bbc783a45a5720d74cc27b3` (PCB UUID: `e579b845eeee1092`) |
| **Overall Verdict** | **`PASS WITH NOTES`** (`FAIL: 0` / `WARN: 3` across 2 checks / `PASS: 4` clean + `2` with notes) |
| **Gate Status** | **`CLEARED`** (Human manager acknowledgment of `WARN-P3-03-A/B` & `WARN-P3-05-A` required for `3_nets/approval.md` freeze) |

---

## 2. Executive Summary (`P3-01` – `P3-06`)

| Audit ID | Verification Category | Status | Primary Evidence Summary |
| :-: | :--- | :-: | :--- |
| **`P3-01`** | **Integrated SCH DRC & Netlist Completeness** | **`PASS`** | `sch_drc_report.json`: `strictPass: true`, `0` errors/warnings/floats. `82` PCB footprints (`78` real + `4` `NT*`), `50/50` nets, `243` connected pins, `22` intentional NC pins match 100% across `16` `sheet.json` × `sch_netlist_easyeda.json` × `sch_netlist_verify.json` × `net_inventory.json`. `4/4` `NT*` have `Add into BOM = no`, `Convert to PCB = yes`; `78/78` real parts `yes/yes`. |
| **`P3-02`** | **Cross-Page Power Domains, Transients, Capacitance Sums & Bus Spec** | **`PASS`** | Zero 5V-class silicon on raw `VBUS` (`TPS54202` `30V` AMR & `TPS7B6950` `45V` AMR vs `SMF12A` `Vc=19.9V`). Independent capacitance sums verified on `VBUS` (`24.80 µF` nom), `3V3` (`64.71 µF` nom), and `VBUS_LED` (`20.40 µF` nom / `~11.4–15.4 µF` eff ∈ `[2.2, 100] µF`). Total `CORE-U` `3V3` bus load `<= 1.65 mA` (`<< 80 mA`). `100%` galvanic isolation proven by full-graph BFS on `BMC_ISO_A/B`. `CN0101` 20/20 pins compliant with `ADX-BUS-SPEC-v5.0`. |
| **`P3-03`** | **True `One Net, One Rule`, Pad Width Audit & Live PCB Rule Injection** | **`PASS WITH NOTES`** (`WARN` × 2) | `50/50` nets covered in `11` NetClasses + `2` DiffPairs (`ETH_TX`, `ETH_RX`), `region_rules_phase4_5: []`, all via drills `>= 0.30 mm`. Independent re-audit of all `243/243` pins against `parts.sqlite` & `catalog.json`: `0` blockers. Live readback `pcb_rules_applied.json`: `82` footprints, `50` nets, `11/11` Track/Via/Spacing rules (`0` mismatches), `50/50` NetColors, **`liveFootprintPadDrcErrorCount: 0`**. **`WARN-P3-03-A`**: `POWER_2A` `min=1.00mm` (`N_D0101` pad `1.001mm`) vs G1 `1.20mm` target — electrically safe (`>2.5A` vs `0.40A`), enforce `>=1.50mm` trunk in G4/G5. **`WARN-P3-03-B`**: `readbackNetByNet` is empty; enforce `BMC_ISO` `>=2.0mm` barrier via G4 L1/L2 keepout voids & Net-by-Net clearance rule. |
| **`P3-04`** | **Package Physical, Footprint & Thermal/Assembly Constraints (`AUD-12`)** | **`PASS`** | All critical footprints in `parts.sqlite` cross-checked against original manufacturer PDFs (including visual inspection of `KAQY212A`, `HR911105A`, `C9039`, `SMF12A`, `MLT-8530`, `DB142R-5.08-2P-GN`): `W5500` LQFP-48 `0.231mm` gap, `XL-5050` `rot=0°` guard (`6.50>6.20mm`), `KAQY212A` `7.953mm` pad isolation span, `CN0101` `220°C` PBT / `MLT-8530` `<=250°C` No-Clean reflow limits. All G2 `P2-07` handoffs preserved in `TOPO-01..08`. |
| **`P3-05`** | **3-Way BOM Lock & Cost/Stock Verification** | **`PASS WITH NOTES`** (`WARN` × 1) | `100%` 3-way match (`sch_bom_easyeda.csv` × `16 sheet.json` × `parts.sqlite` × `final_bom.csv`): `78` real parts, `36` unique LCSC IDs (`17` Basic / `19` Extended), `36/36` 3D models, `36/36` datasheet SHA-256 verified, **ZERO `NT*` / `ADX_RED_` leaks**, lowest stock `7,284` pcs (`C269902`). 5pc (`$8.6605`) & 10pc (`$7.7362`) match `parts.sqlite` tiers exactly. **`WARN-P3-05-A`**: 100pc cost in `bom_lock.md` (`$6.1112`) summed `unit_price_100pc × qty` instead of `tier(qty×100) × qty` (`$5.9420`), conservatively overstating 100pc cost by `+$0.1692/board`. |
| **`P3-06`** | **R9 SHA-256 Freshness Chain** | **`PASS`** | Live SHA-256 recomputed directly from all 16 `2_pages/S*/sheet.json` files on disk matches **`16/16` (`100%`)** across all 5 Gate 3 JSON artifacts (`project_ref.json`, `net_inventory.json`, `net_rules.json`, `pad_width_audit.json`, `pcb_rules_applied.json`). Zero `[STALE]` sheets. |

---

## 3. Detailed Primary-Evidence Audit Findings

### P3-01: Integrated SCH DRC & Netlist Completeness — **`PASS`**
1. **Integrated SCH DRC (`3_nets/integrated/sch_drc_report.json`)**:
   - Verified directly: `{"strictPass": true, "verbose": []}` → `0` errors, `0` warnings, `0` floating pins, `0` `SHOWDANDLING` violations across all 16 integrated schematic sheets.
2. **Independent Netlist & Sheet Cross-Check**:
   - Independently parsed `3_nets/integrated/sch_netlist_easyeda.json` (82 component entries), `3_nets/integrated/sch_netlist_verify.json`, `3_nets/net_inventory.json`, and all 16 `2_pages/S01..S16/sheet.json` files:
     - **Components**: **`82` PCB footprints** = **`78` real components** + **`4` `NT*` Reducer Pads** (`NT0201`, `NT1601`, `N_NT0301`, `N_NT0302`). Set difference between EasyEDA netlist and 16 `sheet.json` files = `∅`.
     - **Nets**: **`50/50` nets** (`4` global flags: `GND`, `VBUS`, `3V3`, `3V3_AVDD`; `25` cross-page NetPorts; `21` intra-page nets). `sch_netlist_verify.json` reports `ok: true`, `expectedNetCount: 50`, `actualNetCount: 50`, `errors: []`. Independent pin-set comparison across EasyEDA netlist vs `sch_netlist_verify.json` vs `net_inventory.json` vs 16 `sheet.json` `connections`: **`0` discrepancies**.
     - **Connected Pins**: **`243`** connected pins across the 50 nets (`100%` exact match).
     - **Intentional NC Pins**: **`22`** unconnected pins in EasyEDA netlist (`CN0101.9,10`, `U0201.5`, `U0301.7,12,13,18,24,26,36,38–42,46,47`, `J0501.7`, `LED0901.2`, `BZ1001.3,4`, `U1601.2`), matching the 16 `sheet.json` `intentional_nc` lists with **`0` differences**.
     - **Cross-Page Port Symmetry**: All `25/25` cross-page NetPorts have valid symmetric `OUT↔IN` or `BI↔BI` pairings across pages (`0` dangling/unmatched ports).
3. **BOM / PCB Inclusion Attributes**:
   - Verified on every component object in `sch_netlist_easyeda.json`:
     - All **`4/4`** `NT*` Reducer Pads (`NT0201`, `N_NT0301`, `N_NT0302`, `NT1601`): `"Add into BOM": "no"` and `"Convert to PCB": "yes"`.
     - All **`78/78`** real components: `"Add into BOM": "yes"` and `"Convert to PCB": "yes"`.
4. **Naming Convention & G2 Freeze Integrity**:
   - All `82/82` designators match `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT|Y|BZ)(\d{2})(\d{2})$` with `<PP>` matching parent page `S<PP>`, `EE=01` untagged on all 16 3M Parents, and `0` tag-stripped base collisions. *(Informational note: `38/82 = 46.3%` carry `N_` tags vs the advisory `20–35%` tip in `pbp_naming_convention.md` §3; non-blocking.)*
   - All `16/16` G2 `2_pages/S*/audit.md` files report `FAIL = 0` (`3` `PASS`, `13` `PASS WITH NOTES`, all `CLEARED`), and batch human freeze approval exists at `2_pages/approval.md` (`masafuro`, `2026/12/03 22:01`).

---

### P3-02: Cross-Page Power Domains, Transients, Capacitance Sums & Bus Spec — **`PASS`**
1. **`VBUS` Domain High-Voltage Protection Coordination (`SMF12A` `Vc = 19.9 V`)**:
   - Exhaustive enumeration of every pin connected to `VBUS`, `VBUS_BUCK_IN`, and `VBUS_LED_IN` in `sch_netlist_easyeda.json`:
     - `CN0101.17–20` (`C9039` 20P IDC, 3A/pin, `550 V` dielectric withstand)
     - `N_D0101.1` (`C178259` `SMF12A`, visual PDF p.2: `VRWM = 12 V`, `VBR = 13.3–14.7 V`, **`Vc = 19.9 V @ 10.1 A`**)
     - `U0201.3` (`C191884` `TPS54202DDCR`, TI SLVSD26A p.4: **`VIN AMR = 30 V`**, Rec `4.5–28 V`) → `+10.1 V` margin above `19.9 V`
     - `U1601.1` (`C174327` `TPS7B6950DBVR`, TI SLVSDI2 p.4: **`IN AMR = 45 V` (200 ms)**, Rec `4–40 V`) → `+25.1 V` margin above `19.9 V`
     - Passives: `C0101` & `N_C0201` (`10 µF 25 V X5R`), `N_C0202` (`100 nF 50 V X7R`), `N_C1601` (`4.7 µF 50 V X7R`), plus `NT0201`/`NT1601` copper ties.
   - **Confirmed: ZERO 5V-class silicon connects directly to raw `VBUS`.** All 5V logic/LED silicon (`U0601` `6.5 V` AMR, `LED0701..0901` `5.5 V` AMR) resides strictly downstream of `U1601` on `VBUS_LED`.

2. **Independent Rail Capacitance & Current/Thermal Budgets**:
   - **Rail 1 — `VBUS` (`VBUS` + `VBUS_BUCK_IN` + `VBUS_LED_IN`)**:
     - Nominal to `GND`: `C0101 (10 µF)` + `N_C0201 (10 µF)` + `N_C0202 (0.1 µF)` + `N_C1601 (4.7 µF)` = **`24.80 µF` nom** (`~14.9–19.4 µF` effective at `5.0–5.5 V` DC bias).
     - `CORE-U` `TPS259470` (`2.0 A` eFuse with slew-rate-controlled inrush) easily charges `< 20 µF` effective capacitance with negligible surge energy.
   - **Rail 2 — `3V3` Card Buck (`3V3` + `3V3_W5500_VDD` + `3V3_AVDD` + `3V3_W5500_AVDD`)**:
     - Direct on `3V3`/`3V3_W5500_VDD`: `N_C0204 (22 µF)` + `N_C0205 (22 µF)` + `N_C0206 (0.1 µF)` + `N_C0601 (0.1 µF)` + `C1001 (10 µF)` + `N_C0306 (0.1 µF)` = `54.30 µF`. *(Note: `N_C0207 = 56 pF` is feedforward to `BUCK_FB`, and `C1201 = 100 nF` is behind `R1201+R1202 = 11 kΩ` on `ADX_P01_EXT_SW`, not a direct `3V3` rail cap.)*
     - Downstream of `FB0301` (`3V3_AVDD`/`3V3_W5500_AVDD`): `C0301 (10 µF)` + `N_C0501 (0.1 µF)` + `N_C0302..04 (3×0.1 µF)` + `N_C0305 (0.01 µF)` = `10.41 µF`.
     - **Total `3V3` nominal = `64.71 µF`** (`~38.9–49.4 µF` effective at `3.305 V`). Matches TI SLVSD26A Table 2 (`3.3 V`: `L = 10 µH`, `COUT >= 44 µF`, `R2 = 100 kΩ`, `R3 ≈ 22 kΩ`, `Cff = 56 pF`).
     - **Current budget**: `W5500` (`132 mA` typ per PDF p.59, `150–180 mA` max) + `MLT-8530` (`<= 95 mA` avg at 50% duty / `206.6 mA` nom–`254.2 mA` worst min-13Ω peak) + `KAQY212A` LED (`(3.305-1.2)/150 = 14.0 mA` typ / `15.4 mA` hot) + `HR911105A` LEDs (`2 × (3.305-1.8..2.2)/150 = 15–20 mA`) + pull-ups (`< 2 mA`) = **`~277 mA` all-ON average / `~472 mA` worst peak** — **`23.6%`** of `TPS54202` `2.0 A` limit (`> 4×` headroom).
   - **Rail 3 — `VBUS_LED` (`U1601` `TPS7B6950DBVR`)**:
     - Nominal to `GND`: `N_C1602 (10 µF)` + `C0603 (10 µF)` + `N_C0602 (0.1 µF)` + `N_C0701 (0.1 µF)` + `N_C0801 (0.1 µF)` + `N_C0901 (0.1 µF)` = **`20.40 µF` nom** (`~11.4–15.4 µF` effective at `5.0 V`).
     - TI SLVSDI2 p.4 stability requirement: `CO = 2.2 – 100 µF` effective, `ESR = 1 mΩ – 2 Ω` (MLCCs ~5–20 mΩ). Squarely within stable bounds (`> 5×` margin above min, `> 6×` below max).
     - **Current, Dropout & Thermal**: Full White max = `3 × (3 × 12 mA + 0.3 mA) + 0.5 mA (U0601)` = **`109.4 mA`** (`72.9%` of `150 mA` limit). At `VBUS = 4.5 V` worst-case dropout (`<= 800 mV @ 100 mA` → `~875 mV @ 109.4 mA`), `VBUS_LED >= 3.625 V >= 3.50 V` (`XL-5050` min VDD). At `VBUS = 5.5 V` and worst `-3%` `VOUT = 4.85 V`, `Pdiss = (5.5 - 4.85) × 0.1094 = 71.1 mW` (`54.7 mW` at `5.0 V`), `ΔTJ = 0.0711 × 210.4 °C/W = +15.0 °C` → `TJ <= 85.0 °C` at `+70 °C` ambient (`<< 125 °C` max).
   - **Total `VBUS` Draw**: At `5.0 V` (`η = 88%` Buck): `~208 mA (Buck) + 109 mA (LED) = 318 mA` (`341 mA` at `4.5 V`) — `< 18%` of the `2.0 A` ADX-BUS limit.

3. **Back-Powering, `CORE-U` `3V3` (`<= 80 mA`) & `ADX-BUS-SPEC-v5.0` Compliance**:
   - `CN0101` Pins 1–20 verified 1:1 against `docs/spec/ADX_PINOUT.md` §2–3: `1/3/5/11/16 = GND`, `17–20 = VBUS`, `2 = P01 (EXT_SW)`, `4 = P02 (BUZZER)`, `6 = P03 (LED_DATA, with mandatory 10 kΩ PD R0601)`, `7 = P04 (BMC_CTRL, 10 kΩ PD R1402)`, `8 = P05 (W5500_RST)`, `9/10 = P06/P07 (NC I2C reserve)`, `12–15 = P08–P11 (W5500 dedicated SPI)`.
   - Back-powering: `U0601` (`SN74LVC1T45`) features dual-side `I_off` (`<= ±2 µA`), `W5500` inputs are `5V`-tolerant (`VIN max 6.0 V`) with `SCSn` pull-up putting `MISO` Hi-Z, and `R1201+R1202` (`11 kΩ`) / `R0302`/`R0303` (`10 kΩ`) bound any unpowered leakage to `<= 0.33 mA`.
   - Total `CORE-U` `3V3` (`TPS70933` `<= 80 mA`) DC bus signal load across all 9 active lines (`P01..P05`, `P08..P11`): absolute simultaneous worst-case = `5 × 0.33 mA = 1.65 mA` (steady typical `<= 0.66 mA`, **`< 2.1%`** of `80 mA` limit).

4. **Galvanic Isolation Proof (`BMC_ISO_A` / `BMC_ISO_B`)**:
   - Independent breadth-first graph traversal over the entire 82-component integrated netlist (bridging all non-isolated components' pins, splitting `U1301` primary `{1,2}` from secondary `{3,4}`) starting at `BMC_ISO_A` visits **ONLY**:
     - Nets: `{'BMC_ISO_A', 'BMC_ISO_B'}` (`2` nets)
     - Pins: `{'J1501.1', 'J1501.2', 'N_D1501.1', 'N_D1501.2', 'U1301.3', 'U1301.4'}` (`6` pins)
   - **100% galvanic isolation confirmed** — zero sneak path to `GND`, `3V3`, `VBUS`, or any primary signal.

---

### P3-03: True `One Net, One Rule`, Pad Width Audit & Live PCB Rule Injection — **`PASS WITH NOTES`**
1. **`3_nets/net_rules.json` Completeness**:
   - **`50/50` nets** assigned across **`11` NetClasses** (`0` duplicates, `0` missing, `0` extra), **`2` Differential Pairs** (`ETH_TX`: `ETH_TXP/N`, `ETH_RX`: `ETH_RXP/N`; `0.22 mm` width / `0.20 mm` gap / `<= 0.50 mm` skew), **`region_rules_phase4_5: []`** (`0` Constraint Regions), and **11/11 NetClass via drills `>= 0.30 mm`** (`0.30 mm` drill / `0.60 mm` OD standard; `0.35 mm` drill / `0.70 mm` OD on `POWER_2A` & `ETH_SHIELD`).
2. **Independent Re-Audit of All 243 Pins (`parts.sqlite` × `catalog.json`)**:
   - Independently queried `part_pins (domain='pcb')` for all 78 real components and `catalog.json` `geometry_mm` for all 4 `NT*` Reducer Pads across all `243` connected pins:
     - **Blockers (`eff_pad_width < required_min_width`)**: **`0`** (`0` differences vs `3_nets/pad_width_audit.json`).
     - Tightest non-zero margins: `N_D0101.1` on `VBUS` (`1.001 mm` vs `1.00 mm`, `+0.001 mm`), `U0301` GND pins (`0.269 mm` vs `0.25 mm`, `+0.019 mm`), and `NT*` pads exact-matched (`0.000 mm` margin by design).
3. **Live PCB Rule Injection Readback (`3_nets/integrated/pcb_rules_applied.json`)**:
   - `importOk: true`, `pcbCompCount: 82` (`ntPcbComps: ["NT0201", "NT1601", "N_NT0301", "N_NT0302"]`), `pcbNetCount: 50`, `overwriteCfgOk: true`, `saveCfgOk: true`, `overwriteNetRulesOk: true`.
   - Programmatically verified all `11/11` `TRK_*` widths, `11/11` `VIA_*` sizes, `11/11` `CLR_*` spacing matrices (Pad `0.15–0.25 mm` separated from Track `0.18–0.40 mm`, Board Outline `0.508 mm`), `11/11` NetClass net lists, `50/50` `readbackNetRules` bindings, `2/2` `readbackDiffs`, and `50/50` NetColors (`colorFailList: []`) → **`0` readback mismatches**.
   - **`liveFootprintPadDrcErrorCount: 0`** (`liveFootprintPadDrcErrors: []`).
4. **Advisory Findings (`WARN`)**:
   - **`WARN-P3-03-A` (`POWER_2A` `min = 1.00 mm` vs G1 `1.20 mm` target)**: `architecture_contract.md` §4 listed `POWER_2A min = 1.20 mm`, whereas `net_rules.json` adjusted `min` to `1.00 mm` (`default = 1.50 mm`) because `N_D0101` (`SMF12A`, `SOD-123F`) pads measure `1.001 × 1.199 mm` in `parts.sqlite`. Electrically, a `1.00 mm` 1 oz external trace carries `> 2.5 A` (`ΔT = 10°C`) against a `0.34–0.40 A` max Card load (`> 6×` margin) and eliminates Constraint Regions (`PASS` electrically). **Action for G4/G5**: Route the `VBUS` trunk at `>= 1.50 mm` (+ `2×2` Top pour on `CN0101.17–20`) and use `1.00–1.20 mm` strictly at the `N_D0101.1` pad entry.
   - **`WARN-P3-03-B` (`BMC_ISO` `2.0 mm` Primary-to-Secondary Clearance Not Yet in CAD Net-by-Net DRC)**: `pcb_rules_applied.json` records `readbackNetByNet: {"Safe Spacing": [], "Creepage Distance": []}`, while `CLR_BMC_ISO` enforces `0.40 mm` intra-pair spacing. **Action for G4/G5**: Enforce the `>= 2.0 mm` `BMC_ISO`-to-primary barrier via explicit L1/L2 Keepout Void polygons (`TOPO-05`) and/or inject an EasyEDA Net-by-Net `2.0 mm` clearance rule in G4 so Live PCB DRC guards the isolation moat automatically.

---

### P3-04: Package Physical, Footprint & Thermal/Assembly Constraints (`AUD-12` Class) — **`PASS`**
All critical footprints in `parts.sqlite` (`part_pins` & `part_geometry`) were cross-checked directly against original manufacturer PDFs on disk (including visual inspection of drawing/scanned PDFs):

| Ref / Part (LCSC) | Package / Footprint (`parts.sqlite`) | Primary PDF vs DB Pad Verification | Thermal / Assembly / Collision Guard | Status |
| :--- | :--- | :--- | :--- | :-: |
| **`U0301`** `W5500` (`C32843`) | `LQFP-48_L7.0-W7.0-P0.50-LS9.0-BL` | 48 pins, no EP; `0.500 mm` nom (`0.498 mm` min) pitch; pad `0.269 × 1.501 mm`; pad-to-pad gap **`0.231 mm`** (`0.229 mm` min `> 0.15 mm` Pad DRC). Matches WIZnet v1.1.0 p.2 & p.64. | MSL-3; unbroken L2 GND beneath IC/XTAL/ETH_DIFF. | **PASS** |
| **`U0201`** `TPS54202DDCR` (`C191884`) | `SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL` | 6 pins, no EP; `0.950 mm` pitch; pad `0.531 × 1.072 mm`; gap `0.419 mm`. Matches TI SLVSD26A DDC package. | `RθJA = 89.2 °C/W`; tight Top Buck loop over solid L2 GND; isolate Pin 5 (`EN`). | **PASS** |
| **`U1601`** `TPS7B6950DBVR` (`C174327`) | `SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL` | 5 pins; `0.950 mm` pitch; pad `0.490 × 1.158/1.176 mm`; gap `0.460 mm`. Matches TI SLVSDI2 DBV package. | `RθJA = 210.4 °C/W`; Pins 3 & 4 GND thermal vias (`ΔTJ <= +15 °C`); same-side caps `<= 3 mm`. | **PASS** |
| **`U0601`** `SN74LVC1T45DBVR` (`C7843`) | `SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR` | 6 pins; `0.950 mm` pitch; pad `1.100 × 0.599 mm`; gap `0.351 mm`. Matches TI SCES515I DBV package. | `θJA = 165 °C/W`; negligible dissipation. | **PASS** |
| **`LED0701..0901`** `XL-5050RGBC-2812B` (`C2843785`) | `LED-SMD_4P-L5.0-W5.0-BL_XL-5050RGBC` | Body `5.0 × 5.0 × H1.6 mm`; **`pad_bbox = 3.998 (X) × 6.500 (Y) mm`**. At `6.20 mm` X-pitch: **`rot = 0°` gives `2.202 mm` pad gap** (`1.20 mm` baffle ribs), whereas **`rot = 90°/270°` causes `-0.300 mm` pad collision**! | Strictly **`rot = 0°`** (Pin 3 chamfer = `GND`); **MSL-5**, peak reflow **`240 ± 5 °C / 6s`**. | **PASS** |
| **`U1301`** `KAQY212A` (`C194713`, visual) | `SMD-4_L4.6-W6.4-P2.54-LS10.0-BR` | Body `4.80 × 6.50 × H3.50 mm`, lead span `10.00 ± 0.4 mm` (PDF p.1). Pads `1.801 × 1.600 mm` at `dx = ±4.877 mm` → **`7.953 mm` inner edge-to-edge isolation span** (`>> 2.0 mm`). | `3750 VACrms`; `260 °C / 10s` solder limit; Fig. 1 `+70 °C` derating `~275 mA` → silk `MAX DC 30V / 250mA`. | **PASS** |
| **`CN0101`** `C9039` (visual) | `IDC-TH_HORNBUCKLE-2.54MM-20` | 20 THT pads `1.524 mm` at `2.54 mm` pitch (`B = 22.86 mm`, `A = 44.46 mm` matches PDF). | **PBT `+220 °C / 10s max`** → post-reflow THT only; open latch swing `~58 mm`; Hard Lock `(44.0, 51.0) mm`. | **PASS** |
| **`J0501`** `HR911105A` (`C12074`, visual) | `RJ45-TH_HR911105A` | Body `16.04 × 21.30 × H13.50 mm`; `SH1/SH2` at `dx = ±7.744 mm` (`Ø2.499 mm` pad, outer `±8.994 mm` → span `17.988 mm`, PDF `15.49 mm` spacing). | THT; `0–+70 °C` system grade limiter; center `X <= 67.5 mm` keeps right shield edge at `76.494 < 77.0 mm` M3 BR keepout. | **PASS** |
| **`J1201`/`J1501`** `DB142R-5.08-2P-GN` (`C2898709`, visual) | `CONN-TH_2P-P5.08_DIBO_DB142R-5.08-2P` | Body `12.70 × 14.20 × H13.60 mm`; 4 THT pads (`2.301 mm`) at `5.08 × 7.62 mm` pitch (PDF `Ø1.40 mm` holes). | THT post-reflow (`PA66`, `-40..+105 °C`); `>= 1.8 mm` gap between `J1201` and `J1501`. | **PASS** |
| **`BZ1001`** `MLT-8530` (`C94599`, visual) | `BUZ-SMD_4P-L8.5-W8.5-P8.50-BR` | Body `8.5 × 8.5 × H3.0 mm`; pads `2.400 × 2.400 mm` at `±3.599 mm` (`4.798 mm` gap vs PDF `4.8 mm` / `2.3 mm` pads). | **`<= 250 °C` peak reflow** (PDF p.4); **No-Clean / NO washing solvent** (PDF p.5 unsealed); clear side Sound Port. | **PASS** |

- **G2 `P2-07` Handoff Preservation**: Verified all 16 `2_pages/S*/audit.md` handoffs are captured cleanly in `net_rules.json` **`TOPO-01` – `TOPO-08`** without loss.

---

### P3-05: 3-Way BOM Lock & Cost/Stock Verification — **`PASS WITH NOTES`**
1. **3-Way Exact Reconciliation (`sch_bom_easyeda.csv` × `16 sheet.json` × `parts.sqlite` × `final_bom.csv` × `bom_lock.md`)**:
   - Unique LCSC IDs: **`36`** across all 3 primary sources (`0` mismatches).
   - Total real components: **`78`** across all 3 primary sources (`0` ref or qty mismatches).
   - JLCPCB Class split: **`17` Basic / `19` Extended** (`36/36` verified against `parts.sqlite` `stock_history`).
   - 3D Models & Datasheet Integrity: **`36/36`** have `has_3d_model = 1`, and **`36/36`** local PDF files on disk match their `parts.sqlite` `datasheet_sha256` digests 100%.
2. **Zero `NT*` / Reducer Pad Leaks**:
   - Regex scan `(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_` returned **`0` matches** in both `3_nets/integrated/sch_bom_easyeda.csv` and `3_nets/final_bom.csv`.
3. **Stock Sufficiency**:
   - Lowest JLCPCB stock across all 36 parts is **`7,284` pcs** (`C269902`, `RMC060349.91%N`, `4/board` → sufficient for `1,821` boards; ample for 5pc / 10pc / 100pc lots).
4. **Independent Tier-Pricing Recalculation (`parts.sqlite` `prices_json`)**:
   - **5pc Prototype Lot**: Independent `sum(tier(qty × 5) × qty)` = **`$8.6605`** (exact match with `bom_lock.md` `$8.6605`; + `$11.40` feeder = `$20.06/board`).
   - **10pc Lot**: Independent `sum(tier(qty × 10) × qty)` = **`$7.7362`** (exact match with `bom_lock.md` `$7.7362`; + `$5.70` feeder = `$13.44/board`).
   - **100pc Lot (`WARN-P3-05-A`)**:
     - `bom_lock.md` reports **`$6.1112`** (`+ $0.57` feeder = `$6.68/board`), which equals `sum(unit_price_100pc × qty)` (evaluating each SKU at the 100-piece break rather than the aggregate `qty × 100` order quantity).
     - True aggregate 100-board tier pricing `sum(tier(qty × 100) × qty)` is **`$5.9420`** (`+ $0.57` feeder = `$6.51/board`), `-$0.1692/board` lower because 6 multi-instance parts hit deeper tiers (`C14663` ×16→1600: `$0.0037` vs `$0.0048`; `C15850` ×6→600: `$0.0191` vs `$0.0302`; `C20917` ×2→200: `$0.0529` vs `$0.0614`; `C2843785` ×3→300: `$0.0377` vs `$0.0435`; `C2898709` ×2→200: `$0.1356` vs `$0.1429`; `C45783` ×2→200: `$0.0712` vs `$0.0892`).
     - Because `bom_lock.md` is strictly conservative (overestimates 100pc cost by `$0.17/board` with exact 5pc/10pc prototype numbers), this is classified as a non-blocking **`WARN`**.
   - *(Minor doc-sync note: `1_architecture/architecture_contract.md` still mentions "35 使用品番"; all 3 Gate 3 BOM primary sources agree on **36** unique LCSC IDs.)*

---

### P3-06: R9 SHA-256 Freshness Chain — **`PASS`**
Live SHA-256 hashes were computed directly from all 16 `2_pages/S01..S16/sheet.json` files on disk and compared against all 5 Gate 3 downstream JSON artifacts:

| Artifact | Embedded Sheet Count | Live Disk Match | Status |
| :--- | :-: | :-: | :-: |
| `3_nets/integrated/project_ref.json` | 16 | **16 / 16 (100%)** | **`[FRESH]`** |
| `3_nets/net_inventory.json` | 16 | **16 / 16 (100%)** | **`[FRESH]`** |
| `3_nets/net_rules.json` | 16 | **16 / 16 (100%)** | **`[FRESH]`** |
| `3_nets/pad_width_audit.json` | 16 | **16 / 16 (100%)** | **`[FRESH]`** |
| `3_nets/integrated/pcb_rules_applied.json` | 16 | **16 / 16 (100%)** | **`[FRESH]`** |

- **Zero `[STALE]` sheets detected.**

---

## 4. Overall Verdict & Explicit Sign-Off

- **Overall Verdict**: **`PASS WITH NOTES`**
- **Audit Item Tally (`P3-01` – `P3-06`)**: **`FAIL: 0` / `WARN: 3` (across 2 checks: `P3-03`, `P3-05`) / `PASS: 4` clean + `2` with notes (`6/6` checks cleared)**
  - `WARN-P3-03-A`: `POWER_2A` `min = 1.00 mm` (`N_D0101` pad `1.001 mm`, `default = 1.50 mm`); enforce `>= 1.50 mm` `VBUS` trunk + `2×2` Top pour in G4/G5.
  - `WARN-P3-03-B`: `readbackNetByNet` is empty; enforce `BMC_ISO` `>= 2.0 mm` L1/L2 primary-to-secondary barrier via G4 keepout voids and/or EasyEDA Net-by-Net clearance rule.
  - `WARN-P3-05-A`: `bom_lock.md` 100pc part subtotal (`$6.1112`) is conservatively calculated at 100pc/SKU instead of `qty × 100` aggregate tier (`$5.9420`, `-$0.1692/board`); 5pc (`$8.6605`) & 10pc (`$7.7362`) are exact.
- **Gate Status**: **`CLEARED`**

### Explicit Sign-Off Statement
> As an independent, isolated Read-Only Hardware Audit Engineer, I have verified all Gate 3 (Phase 3) cross-page electrical, physical, CAD-rule, BOM, and R9 SHA-256 freshness artifacts for **ADX Andon CARD (v2.1 Full PCBA)** strictly against primary files on disk (`2_pages/S01..S16/sheet.json`, `3_nets/` live JSON/CSV exports, `parts_db/parts.sqlite`, `catalog.json`, `ADX-BUS-SPEC-v5.0`, `8858_formfactor.md`, and original manufacturer PDFs including visual verification of mechanical/TVS/relay/connector drawings). With **`FAIL = 0`**, zero DRC/netlist/BOM/R9 errors, proven `100%` `BMC_ISO` galvanic isolation, and zero 5V-class silicon on raw `VBUS`, **Gate 3 is `CLEARED` (`PASS WITH NOTES`)**, ready for human manager review of the 3 non-blocking `WARN` items and Phase 3 freeze (`3_nets/approval.md`).
