<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 Independent PDF Schematic Audit Report — `S13_BMC_PHOTOMOS`

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (`v2.0` architecture, ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S13` / `2_pages/S13_BMC_PHOTOMOS/` |
| **3M Parent Component** | `U1301` — Cosmo Electronics `KAQY212A` (`C194713`, `SMD-4_L4.6-W6.4-P2.54-LS10.0-BR`) |
| **Child Components** | `R1301` — UNI-ROYAL `0603WAF1500T5E` (`C22808`, `150 Ω ±1% 100 mW 0603`) |
| **Sheet SSOT SHA-256** | `911d77865b5c5c5a94760777d59accceaecd5b4e17af937408f9168055c1b0d5` |
| **Primary PDFs Audited** | `C194713_KAQY212A.pdf` (Cosmo, 2 pp., SHA `233718f0db92`, verified match)<br>`C22808_0603WAF1500T5E.pdf` (UNI-ROYAL V.3, 9 pp., SHA `11cd644d5d8a`, verified match) |
| **Cross-Ref Specs** | `pbp_audit_playbook.md` v3.0, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `ADX_PINOUT.md` v5.0, `concept.md` v2.0, `architecture_contract.md` v2.0, `parent_pages_manifest.json` |
| **Audit Role / Date** | Independent Isolated Read-Only Hardware Audit Engineer / 2026-12-03 |
| **Overall Verdict** | **`PASS WITH NOTES`** (`FAIL: 0 / WARN: 1 / PASS: 6`) |
| **Gate Status** | **`CLEARED`** |

---

## 2. Checklist Verification (`P2-01` – `P2-07`)

| ID | Category | Status | Summary |
| :-: | :--- | :-: | :--- |
| **P2-01** | Pinout & Chirality | **PASS** | `U1301` pins 1–4 and PCB SMD-4 pad chirality match `C194713_KAQY212A.pdf` p.1; zero galvanic bridge between primary (`3V3`/`BMC_LED_*`) and secondary (`BMC_ISO_A`/`BMC_ISO_B`). |
| **P2-02** | Electrical Stress, Isolation & Protection Coordination | **PASS** | `IF = 10.67–16.19 mA` (nom `14.03 mA`) guarantees turn-on across `0..+70°C` (`IFON_max = 5 mA @ 25°C`, Fig. 5 scaled `~8.1 mA @ 70°C`); `R1301` max `38.77 mW` (`38.8%` of `100 mW`); `SMF33CA` `VC = 53.3 V < 60 V` breakdown; `MAX DC 30V / 250mA @ +70°C` aligned across specs/schematics. |
| **P2-03** | Micro-Gate Artifacts | **PASS** | `netlist_verify.json` `ok: true` (`5/5` nets, `0` errors); `bom.csv` exact match (`2` parts, `0` `NT*`); `drc.json` has `0` errors and `4` expected single-sheet `SHOWDANDLING` warnings on cross-page nets (`3V3`, `BMC_LED_K`, `BMC_ISO_A`, `BMC_ISO_B`). |
| **P2-04** | Visual & Schematic Quality | **WARN** | Bottom-right title block `Page` cell wraps and clips `S13_BMC_PHOTOMOS` onto two lines (`S13_BMC_PHOTOMO` / `S`). Minor text proximity on `R1301` (`±100ppm/°C` grazes `BMC_LED_A` wire). Circuit remains unambiguous. |
| **P2-05** | Architecture & Naming Contract | **PASS** | Strict 3M Parent (`U1301` 4P/4P, `EE=01`), child `R1301` (2P), regex `PP=13` compliant, NetPorts (`BMC_LED_K`, `BMC_ISO_A`, `BMC_ISO_B`) and `3V3` flag match `architecture_contract.md` §5. |
| **P2-06** | Thermal, Derating & Environmental | **PASS** | `KAQY212A` `-40~+85°C` exceeds `0~+70°C` system grade; Fig. 1 `+70°C` limit `~271 mA` > `250 mA` rated; worst-case total `Pd = 222.5 mW < 437.5 mW` derated limit at `+70°C`. |
| **P2-07** | Downstream Handoffs (G3–G9) | **PASS** | Isolation barrier (`>= 2.0 mm` L1/L2 void), `260°C / 10s` reflow profile limit, G8 silkscreen (`MAX DC 30V / 250mA`), DB note sync (`300mA → 250mA`), and FW timing handoffs documented. |

---

## 3. Detailed Findings & Primary PDF Evidence

### P2-01 — Pinout & Chirality (`PASS`)
- **`U1301` (`KAQY212A`, `C194713`)**:
  - **PDF Evidence (`C194713_KAQY212A.pdf`, Page 1 "Mos Relay Schematic and Wiring Diagrams" & Package Outline `KAQY212A`)**:
    - Pin `1`: Emitter LED Anode → Net `BMC_LED_A` (`netlist.json` `U1301.1`, connected to `R1301.2`)
    - Pin `2`: Emitter LED Cathode → Net `BMC_LED_K` (`netlist.json` `U1301.2`, NetPort `OUT` → `S14`)
    - Pin `3`: Detector MOSFET Drain/Output → Net `BMC_ISO_B` (`netlist.json` `U1301.3`, NetPort `OUT` → `S15`)
    - Pin `4`: Detector MOSFET Drain/Output → Net `BMC_ISO_A` (`netlist.json` `U1301.4`, NetPort `OUT` → `S15`)
    - Output stage consists of back-to-back source-tied N-MOSFETs (1 Form A / SPST-NO, polarity-free AC/DC).
  - **Footprint & Chirality (`SMD-4_L4.6-W6.4-P2.54-LS10.0-BR`, verified in `parts.sqlite`)**:
    - PCB pads: Pin 1 `(+4.877, -1.27)`, Pin 2 `(+4.877, +1.27)`, Pin 3 `(-4.877, +1.27)`, Pin 4 `(-4.877, -1.27)` mm, each `1.801 × 1.600 mm`.
    - Counter-clockwise JEDEC 4-pin SMD chirality verified; pitch `2.54 mm` and overall pad outer span `11.555 mm` match `KAQY212A` gull-wing outline (`10.00 ± 0.4 mm` span, `1.00 mm` foot, `2.54 mm` pitch).
    - Physical inner edge-to-edge pad separation across isolation barrier: `2 × 4.877 - 1.801 = 7.953 mm`.
  - **Galvanic Isolation Integrity**: `netlist.json` and `sheet.json` confirm **zero** connection between secondary nets (`BMC_ISO_A`, `BMC_ISO_B`) and primary nets (`3V3`, `BMC_LED_A`, `BMC_LED_K`, `GND`). No `GND` flag exists on `S13`.
- **`R1301` (`0603WAF1500T5E`, `C22808`)**:
  - Pin `1` → `3V3`, Pin `2` → `BMC_LED_A`. Non-polarized 0603 thick-film resistor (`R0603`).

### P2-02 — Electrical Stress, Isolation & Protection Coordination (`PASS`)
- **Primary LED Drive Current (`IF`) & Margin (`C194713_KAQY212A.pdf` p.1 Electro-optical Characteristics & p.2 Fig. 5, Fig. 7)**:
  - Inputs: Card `3V3` from `S02` `TPS54202` (`3.305 V` nom, `3.170–3.444 V` worst-case); `R1301 = 150 Ω ±1%` (`±100 ppm/°C` per `C22808_0603WAF1500T5E.pdf` p.6 §11); `U1301` `VF = 1.2 V` typ / `1.5 V` max (`@ 10 mA, 25°C`, tempco `≈ -2 mV/°C` per Fig. 7); `Q1401` `Vds ≈ 0.001 V` (negligible).
  - Nominal (`25°C`): `IF_nom = (3.305 - 1.20) / 150 = 14.03 mA`.
  - Worst-case minimum (`25°C`, `V_3V3 = 3.170 V`, `VF_max = 1.50 V`, `R_max = 151.5 Ω`): `IF_min(25°C) = 11.02 mA` (**`2.20×`** guaranteed `IFON_max = 5.0 mA`).
  - Worst-case minimum (`0°C`, `VF_max ≈ 1.55 V`, `R_max = 151.9 Ω`): `IF_min(0°C) = 10.67 mA` (**`2.13×`** of `5.0 mA`; Fig. 5 shows `IFON` decreases at cold temp).
  - Worst-case minimum (`+70°C`, `VF_max ≈ 1.41 V`, `R_max = 152.2 Ω`): `IF_min(70°C) = 11.57 mA`. Per Fig. 5, `IFON` increases by `~1.62×` from `25°C` (`~2.1 mA`) to `+70°C` (`~3.4 mA`), scaling the worst-case `5.0 mA` limit to `~8.1 mA`; `11.57 mA` retains **`1.43×`** turn-on margin at `+70°C` worst-case!
  - Worst-case maximum (`+70°C`, `V_3V3 = 3.444 V`, `VF_min ≈ 1.05 V`, `R_min = 147.8 Ω`): `IF_max_op = 16.19 mA` (**`32.4%`** of Absolute Max `50 mA`, `3.09×` margin).
- **Primary LED Reverse Voltage & Off-State Leakage**:
  - When `Q1401` is OFF (`S14`), `BMC_LED_A = BMC_LED_K = 3V3` → `VR = 0 V` (`<< 5.0 V` abs max).
  - Off-state sneak current via `Q1401` `IDSS ≤ 1 µA @ 25°C / 5 µA @ 55°C` (`<< IFOFF_min = 0.2 mA = 200 µA`, `C194713_KAQY212A.pdf` p.1) → zero risk of unintended turn-on.
- **Emitter LED Power Dissipation (`C194713_KAQY212A.pdf` p.1 Absolute Max Ratings)**:
  - Rated `100 mW @ 25°C`, linear derating `1.3 mW/°C` above `25°C` → **`41.5 mW @ +70°C`** (`22.0 mW @ +85°C`).
  - Actual: `16.84 mW` nom, `19.64 mW` worst-case (`@ 25°C`, `VF=1.5V, V_3V3=3.444V`), `19.40 mW` worst-case (`@ +70°C`, `VF=1.41V`) → **`46.7%`** of `+70°C` derated limit (`> 2.1×` margin).
- **`R1301` (`0603WAF1500T5E`) Stress (`C22808_0603WAF1500T5E.pdf` p.4 §6, p.5 §7 & §9)**:
  - Power rating: `100 mW` continuous up to `+70°C` (100% load per Fig. 1 Derating Curve); Max Working Voltage `75 V`; `RCWV = sqrt(0.1 × 150) = 3.87 V`.
  - Nominal power: `(3.305 - 1.20)^2 / 150 = 29.54 mW` (`29.5%`).
  - Worst-case max power (`+70°C`): `(3.444 - 1.05)^2 / 147.8 = 38.77 mW` (**`38.8%`**, `2.58×` margin, strictly `< 50%`).
  - Shorted-LED fault case (`VF = 0 V`): `3.444^2 / 147.8 = 80.23 mW < 100 mW` (survives continuous fault without resistor burnout).
  - Working voltage across `R1301`: `≤ 2.394 V < RCWV = 3.87 V`.
- **Secondary Isolation & Protection Coordination**:
  - Isolation rating: `3750 VACrms` (`UL 1577 / UL 508 / EN 60950`), `R_iso ≥ 10^10 Ω`, `C_iso = 6 pF` typ (`C194713_KAQY212A.pdf` p.1).
  - Output breakdown `VB_min = ±60 V` coordinated with `S15` `N_D1501 (SMF33CA)` (`C353287_SMF33CA.pdf` p.2 Table 1): `VRWM = 33 V` (`> 30 V DC`), `VBR = 36.7–40.6 V`, `VC_max = 53.3 V @ 3.8 A (10/1000 µs)` < `60 V` (**`6.7 V / 11.2%`** margin).
  - **Rating Alignment Check**: `concept.md` (§3.4, §6), `architecture_contract.md` (§2, §3.4), `S13/sheet.json` (subtitle & component role), and `S15/sheet.json` (subtitle & note) are 100% aligned on **`MAX DC 30V / 250mA @ +70°C`**.
  - *(NOTE — DB Metadata Hygiene)*: `parts_db/review_export.yaml` (`C194713.notes`) still carries an outdated note (`70C derated ~300mA -> silk rating MAX DC 30V / 300mA`). Does not affect BOM/schematic/contract, but should be updated to `250mA` for SSOT cleanliness.

### P2-03 — Micro-Gate Artifacts (`PASS`)
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 5`, `actualNetCount: 5`, `errors: []`. Exact pin-net match: `3V3: [R1301.1]`, `BMC_LED_A: [R1301.2, U1301.1]`, `BMC_LED_K: [U1301.2]`, `BMC_ISO_A: [U1301.4]`, `BMC_ISO_B: [U1301.3]`.
- `bom.csv`: 2 rows (`R1301 = C22808 0603WAF1500T5E`, `U1301 = C194713 KAQY212A`), quantities `1` each, 100% match to `sheet.json` and `netlist.json`, `0` `NT*` entries.
- `drc.json`: `strictPass: false`, `0` errors, `4` warnings (`SHOWDANDLING` on `$1N1`, `$1N3`, `$1N4`, `$1N5`).
  - *Verification*: S13 has exactly 4 single-pin cross-page interface nets (`3V3`, `BMC_LED_K`, `BMC_ISO_A`, `BMC_ISO_B`), each terminated on `S02` (`3V3`), `S14` (`BMC_LED_K`), or `S15` (`BMC_ISO_A/B`). These are expected standalone single-sheet DRC artifacts with zero floating pins (`errors = 0`); must resolve to `strictPass: true` (`0` warnings) in Phase 3 integrated DRC.

### P2-04 — Visual & Schematic Quality (`WARN`)
Direct visual inspection of `2_pages/S13_BMC_PHOTOMOS/schematic.png`:
- **[WARN-S13-01] Title Block Page Name Wrap/Clip**: In the bottom-right title block `Page` cell, `S13_BMC_PHOTOMOS` (16 chars) wraps across two lines (`S13_BMC_PHOTOMO` clipped against the upper cell rule, `S` alone on the second line). Cosmetic only — full page name is clearly readable in the top header and the project title box (`Sandbox_ADX_Andon_Card_S13_BMC_PHOTOMOS`).
- **[NOTE-S13-01] Minor Label Proximity**: On `R1301`, the attribute line `±100ppm/°C` sits immediately beneath and slightly grazes the horizontal green `BMC_LED_A` wire; text remains fully legible.
- All pin numbers (`1, 2, 3, 4`), LED anode/cathode and back-to-back MOSFET symbols, NetPort names, LCSC IDs, and the green isolation barrier note are clear and unobstructed.

### P2-05 — Architecture & Naming Contract (`PASS`)
- 3M Parent rule (`pbp_rules.md` §4.2): `U1301` has `max(sch_pin_count=4, pcb_pad_count=4) = 4 >= 3`, single parent (`EE=01`, untagged); `R1301` is 2-pin child.
- Naming convention (`pbp_naming_convention.md` §2.2): `U1301`, `R1301` strictly match `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$` with `PP = 13`.
- Cross-page NetPort contract (`architecture_contract.md` §5): `BMC_LED_K (OUT)` → `S14 (IN)`, `BMC_ISO_A (OUT)` & `BMC_ISO_B (OUT)` → `S15 (IN)`, global power flag `3V3`. Consistent with `parent_pages_manifest.json` (`real_comps = 2`, `nt_count = 0`).

### P2-06 — Thermal, Derating & Environmental (`PASS`)
- **Ambient Temp Range**: `U1301` (`-40°C to +85°C`, `TJ_max = 100°C`, `C194713_KAQY212A.pdf` p.1) and `R1301` (`-55°C to +155°C`, `C22808_0603WAF1500T5E.pdf` p.5) both exceed the `0°C to +70°C` system operating range.
- **Output Load Current Derating (`C194713_KAQY212A.pdf` p.2 Fig. 1)**:
  - Curve is flat at `400 mA` (`-40°C` to `+25°C`), then derates linearly through `300 mA @ +60°C` (`-2.857 mA/°C`) to **`~271.4 mA @ +70°C`** (`~228.6 mA @ +85°C`).
  - System rating **`250 mA @ +70°C`** remains below the Fig. 1 derating envelope (`~21 mA / 7.9%` margin at `+70°C`, `62.5%` of `25°C` rating).
- **Output Conduction & Total Package Power (`C194713_KAQY212A.pdf` p.1 & p.2 Fig. 2)**:
  - `RON` at `25°C`: `0.83 Ω` typ, `2.5 Ω` max (`IL=100mA, IF=10mA`). Per Fig. 2, `RON` rises `~1.30×` at `+70°C` (`~1.10 Ω` typ, `~3.25 Ω` worst-case max).
  - At `IL = 250 mA, Ta = +70°C`:
    - `P_out_typ = (0.25)^2 × 1.10 = 68.75 mW`
    - `P_out_max = (0.25)^2 × 3.25 = 203.12 mW`
  - Total package dissipation limit: `550 mW @ 25°C`, derate `2.5 mW/°C` → **`437.5 mW @ +70°C`**.
  - Total actual at `+70°C`: `P_total_typ = 16.8 + 68.8 = 85.6 mW` (`19.6%`); `P_total_max = 19.4 + 203.1 = 222.5 mW` (`50.9%` even at datasheet absolute maximum `RON`).

### P2-07 — Downstream Handoffs (G3–G9) (`PASS`)
1. **G3/G4/G6/G7 Isolation Sanctuary (CRITICAL)**: Enforce **`>= 2.0 mm` copper/GND void on BOTH L1 (Top) and L2 (Bottom)** between primary (`U1301.1/2`, `3V3`, `BMC_LED_A/K`, `GND`) and secondary (`U1301.3/4`, `BMC_ISO_A/B`, `N_D1501`, `J1501`). `U1301`'s `7.953 mm` inner pad gap easily supports `>= 3.0–4.0 mm` copper/GND clearance across the barrier centerline.
2. **G3/G9 Reflow Profile**: `C194713_KAQY212A.pdf` p.1 specifies `Soldering Temperature: 260°C (2 mm from case, 10 sec.)`. Confirm JLCPCB lead-free reflow profile does not exceed `260°C` peak / `10 s` dwell.
3. **G8 Silkscreen**: Clearly mark the isolation boundary and print **`MAX DC 30V / 250mA`** (resistive load, DC only — not AC 30Vrms).
4. **G3 DB Hygiene**: Sync `parts_db/parts.sqlite` (`C194713.notes`) from stale `300mA` text to `250mA @ +70°C`.
5. **FW Timing**: `TON ≤ 1.5 ms` (typ `0.2 ms`), `TOFF ≤ 1.5 ms` (typ `0.3 ms`); BMC `PWR_SW` pulse timing (`200 ms`–`5 s`) has `> 100×` margin.

---

## 4. Independent Audit Sign-Off

- **Counts**: `FAIL: 0` | `WARN: 1` | `PASS: 6`
- **Overall Verdict**: **`PASS WITH NOTES`**
- **Gate Passage**: **`CLEARED`** (Human reviewer only needs to acknowledge the cosmetic title block wrapping warning `WARN-S13-01` and verify `SHOWDANDLING` clears to `0` in Phase 3 integrated DRC.)
- **Sign-Off Declaration**: Audited independently in read-only isolation directly from primary files (`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `parts.sqlite`) and original manufacturer PDFs (`C194713_KAQY212A.pdf`, `C22808_0603WAF1500T5E.pdf`). Zero electrical, thermal, isolation, or BOM defects found.
