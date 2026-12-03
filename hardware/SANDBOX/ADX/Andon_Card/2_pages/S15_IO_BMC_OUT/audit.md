<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 Independent PDF Schematic Audit Report — `S15_IO_BMC_OUT`

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (`v2.0` architecture, ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S15` / `2_pages/S15_IO_BMC_OUT/` |
| **3M Parent Component** | `J1501` — Ningbo Dorabo `DB142R-5.08-2P-GN` (`C2898709`, `CONN-TH_2P-P5.08_DIBO_DB142R-5.08-2P`, SCH 2P / PCB 4P) |
| **Child Components** | `N_D1501` — Jingdao Microelectronics `SMF33CA` (`C353287`, `SOD-123FL_L2.8-W1.8-LS3.7-BI`, Bidirectional 33V TVS) |
| **Sheet SSOT SHA-256** | `7d91762fc59945a43366f6873fbccbedd01fe8016ff8309593affb0612e5fcdc` |
| **Primary PDFs Audited** | `C2898709_DB142R-5.08-2P-GN.pdf` (Dorabo Rev T0-1 2023.04.12, 1 p., SHA `9c218ce85c3a`, verified match)<br>`C353287_SMF33CA.pdf` (Jingdao 2020.10, 4 pp., SHA `815402489fb3`, verified match)<br>`C194713_KAQY212A.pdf` (cross-page breakdown/derating coordination) |
| **Cross-Ref Specs** | `pbp_audit_playbook.md` v3.0, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `concept.md` v2.0, `architecture_contract.md` v2.0, `parent_pages_manifest.json` |
| **Audit Role / Date** | Independent Isolated Read-Only Hardware Audit Engineer / 2026-12-03 |
| **Overall Verdict** | **`PASS`** (`FAIL: 0 / WARN: 0 / PASS: 7`) |
| **Gate Status** | **`CLEARED`** |

---

## 2. Checklist Verification (`P2-01` – `P2-07`)

| ID | Category | Status | Summary |
| :-: | :--- | :-: | :--- |
| **P2-01** | Pinout & Chirality | **PASS** | `J1501` (4 THT pads: `5.08 × 7.62 mm`) and `N_D1501` (`SMF33CA` bidirectional TVS across `BMC_ISO_A`/`BMC_ISO_B`) match original PDFs; **ZERO** connection to primary `GND` or `3V3`. |
| **P2-02** | Electrical Stress, Isolation & Protection Coordination | **PASS** | `SMF33CA` (`VRWM=33V > 30V DC`, `VBR=36.7–40.6V`, `VC=53.3V < 60V KAQY212A`) cleanly coordinates with `KAQY212A` and `J1501` (`300V / 10A`); `MAX DC 30V / 250mA @ +70°C` resistive rating consistent across all specs. |
| **P2-03** | Micro-Gate Artifacts | **PASS** | `netlist_verify.json` `ok: true` (`2/2` nets, `0` errors); **`drc.json` `strictPass: true` (`0` errors, `0` warnings)**; `bom.csv` exact match (`2` parts, `0` `NT*`). |
| **P2-04** | Visual & Schematic Quality | **PASS** | Crisp, overlap-free schematic; title block `S15_IO_BMC_OUT` fits cleanly on 1 line; bidirectional TVS symbol, terminal pins, and isolation/rating note clearly legible. |
| **P2-05** | Architecture & Naming Contract | **PASS** | Strict 3M Parent (`J1501` SCH 2P / PCB 4P, `max=4 >= 3`, `EE=01`), `N_` Near tag appropriately applied to entry surge TVS (`N_D1501`), `PP=15` regex & NetPorts (`BMC_ISO_A`, `BMC_ISO_B`) compliant. |
| **P2-06** | Thermal, Derating & Environmental | **PASS** | `J1501` `-40~+105°C`, `N_D1501` `-55~+150°C` exceed `0~+70°C`; TVS steady-state dissipation `≤ 30 µW`; `+70°C` surge derating `64%` (`128 W / 2.43 A`) verified per Fig. 2. |
| **P2-07** | Downstream Handoffs (G3–G9) | **PASS** | `J1501 → N_D1501 → U1301` surge ordering, `>= 2.0 mm` L1/L2 isolation void, `1.8 mm` gap from `J1201`, THT wave/hand solder (`PA66`, `Φ1.40 mm` holes), and G8 `MAX DC 30V / 250mA` silkscreen handoffs documented. |

---

## 3. Detailed Findings & Primary PDF Evidence

### P2-01 — Pinout & Chirality (`PASS`)
- **`J1501` (`DB142R-5.08-2P-GN`, `C2898709`)**:
  - **PDF Evidence (`C2898709_DB142R-5.08-2P-GN.pdf`, Page 1 Mechanical Drawing & PCB Layout)**:
    - 2-pole right-angle spring-clamp terminal block (`5.08 mm` pitch, `2 × 5.08 + 2.54 = 12.70 mm` width, `14.20 mm` depth, `13.60 mm` height), **2 THT pins per pole** (`7.62 mm` front-to-back row spacing, `Φ1.40 mm` PCB hole).
    - `netlist.json`: Pin `1` → `BMC_ISO_A`, Pin `2` → `BMC_ISO_B`.
  - **Footprint (`CONN-TH_2P-P5.08_DIBO_DB142R-5.08-2P`, verified in `parts.sqlite`)**:
    - 4 THT pads: Pin 1 `(-2.54, ±3.81)`, Pin 2 `(+2.54, ±3.81)` mm, pad `2.301 × 2.301 mm` → pitch `5.08 mm`, row depth `7.62 mm`, pole-to-pole pad gap `2.779 mm`. Exact match to PDF.
- **`N_D1501` (`SMF33CA`, `C353287`)**:
  - **PDF Evidence (`C353287_SMF33CA.pdf`, Page 1 Pinning/Bipolar Symbol, Page 2 Table 1 `SMF33CA` Marking `CCM`, Page 4 `SOD-123FL` Outline)**:
    - Bidirectional (bipolar, symmetric, no polarity band) TVS in `SOD-123FL` (`HE = 3.5–3.8 mm`, recommended pad gap `2.0 mm`, outer span `4.4 mm`).
    - `netlist.json`: Pin `2 (A1)` → `BMC_ISO_A`, Pin `1 (A2)` → `BMC_ISO_B`.
  - **Footprint (`SOD-123FL_L2.8-W1.8-LS3.7-BI`, verified in `parts.sqlite`)**:
    - Pads at `(±1.699, 0.0)` mm, size `1.199 × 1.400 mm` → inner edge-to-edge gap `2.199 mm`, outer span `4.597 mm`. Matches PDF Page 4 recommended land pattern.
- **Galvanic Isolation Verification**: `sheet.json` (`net_flags: []`), `netlist.json`, and `schematic.png` confirm **ZERO** connection to primary `GND`, `3V3`, `VBUS`, or any primary signal. Only isolated nets `BMC_ISO_A` and `BMC_ISO_B` exist on `S15`.

### P2-02 — Electrical Stress, Isolation & Protection Coordination (`PASS`)
- **TVS vs Operating Spec & PhotoMOS Breakdown Coordination (`C353287_SMF33CA.pdf` p.1–2 Table 1 vs `C194713_KAQY212A.pdf` p.1)**:
  - `SMF33CA` Reverse Stand-Off Voltage: **`VRWM = 33 V`** → **`+10%`** margin above rated **`MAX DC 30 V`** (satisfies PDF p.1 Note 6: `VRWM >= DC or continuous peak operating voltage`).
  - Breakdown Voltage: **`VBR = 36.7 V (min) – 40.6 V (max)`** `@ IT = 1 mA, 25°C`. At `0°C` (`+0.1%/°C` tempco), `VBR_min ≈ 35.8 V` (at `-40°C`, `~34.3 V`), still safely above `30 V DC`.
  - Max Clamping Voltage: **`VC = 53.3 V`** `@ IPP = 3.8 A (10/1000 µs)` vs `U1301 (KAQY212A)` Output Breakdown **`VB_min = ±60 V`** → **`6.7 V (11.2%)`** protection headroom!
  - Reverse Leakage Current: **`IR ≤ 1 µA @ 33 V, 25°C`**. Combined with `KAQY212A` off-state leakage (`ITOFF ≤ 1 µA @ 60 V`), total terminal off-state leakage is **`≤ 2 µA @ 25°C`** — negligible for PC/server BMC `PWR_SW` or PLC inputs.
  - **DC-Only & Resistive-Load Scope Verification**:
    - `30 VAC rms` has a peak of `42.4 V > VRWM (33 V)` and `> VBR_min (36.7 V)`, which would continuously conduct and exceed `SMF33CA` `PM(AV) = 1 W`. All project specs (`concept.md` §3.4/§6, `architecture_contract.md` §2/§3.4, `S13/sheet.json`, `S15/sheet.json`) properly specify **`MAX DC 30V / 250mA resistive`** (DC only; AC peak must stay `<= 33 Vpeak`, i.e., `<= 23 Vrms`).
    - Un-snubbed inductive loads producing flyback currents `> 3.8 A` (or `> 2.43 A @ +70°C`) could drive `VC > 53.3 V`; resistive-load restriction is technically sound and must be mirrored in G8 user docs.
- **`J1501` Terminal Block Margin (`C2898709_DB142R-5.08-2P-GN.pdf` p.1)**:
  - UL/cUL: **`300 V / 10 A`** (`10×` voltage margin, `40×` current margin over `30 V / 250 mA`), Withstanding Voltage **`1600 V / 1 min`**; IEC Impulse Withstand **`4 kV`**, `PA66 UL94V-0`, `24–14 AWG` (`1.5 mm²`), strip length `10 mm`.

### P2-03 — Micro-Gate Artifacts (`PASS`)
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 2`, `actualNetCount: 2`, `errors: []`. Exact pin-net match: `BMC_ISO_A: [J1501.1, N_D1501.2]`, `BMC_ISO_B: [J1501.2, N_D1501.1]`.
- `drc.json`: **`strictPass: true`**, `verbose: []` (`0` errors, `0` warnings).
- `bom.csv`: 2 rows (`J1501 = C2898709 DB142R-5.08-2P-GN`, `N_D1501 = C353287 SMF33CA`), quantities `1` each, 100% match to `sheet.json` and `netlist.json`, `0` `NT*` entries.

### P2-04 — Visual & Schematic Quality (`PASS`)
Direct visual inspection of `2_pages/S15_IO_BMC_OUT/schematic.png`:
- Clean, symmetrical layout with zero text overlap; title block `Page` cell (`S15_IO_BMC_OUT`) fits cleanly on 1 line with zero wrapping or clipping.
- Bidirectional TVS symbol (`N_D1501`), junction dots, terminal pin numbers (`1`, `2`, Pin 1 dot), LCSC IDs, and the isolated domain / `MAX DC 30V / 250mA` note are crisp and legible.

### P2-05 — Architecture & Naming Contract (`PASS`)
- 3M Parent rule (`pbp_rules.md` §4.2): `J1501` has `sch_pin_count = 2`, `pcb_pad_count = 4` → `max(2, 4) = 4 >= 3` (qualifies as 3M Parent, `EE = 01`, untagged).
- Naming convention (`pbp_naming_convention.md` §2.2 & §3): `N_D1501` correctly applies the official `N_` (Near) tag for primary connector-entry surge TVS (`<= 1–3 mm` from `J1501` pads). Both `J1501` and `N_D1501` match `PP = 15` regex and tag-stripped base uniqueness (`D1501`).
- Cross-page NetPort contract: `BMC_ISO_A (IN)`, `BMC_ISO_B (IN)` ← `S13 (OUT)`. Matches `architecture_contract.md` §5 and `parent_pages_manifest.json` (`real_comps = 2`, `nt_count = 0`).

### P2-06 — Thermal, Derating & Environmental (`PASS`)
- `J1501`: Operating temp **`-40°C to +105°C`** (`C2898709_DB142R-5.08-2P-GN.pdf` p.1) — exceeds `0°C to +70°C`.
- `N_D1501`: `TJ, TSTG = -55°C to +150°C`, `RθJA = 180 °C/W` (`C353287_SMF33CA.pdf` p.1).
  - Steady-state dissipation at `30 V DC`: `≤ 30 V × 1 µA = 30 µW` (negligible).
  - Peak pulse derating at `+70°C` (`C353287_SMF33CA.pdf` p.3 Fig. 2): `(150 - 70) / (150 - 25) = 64.0%` → `PPPM(70°C) = 128.0 W`, `IPP(70°C) = 2.43 A` (`10/1000 µs`).

### P2-07 — Downstream Handoffs (G3–G9) (`PASS`)
1. **G4/G6 Surge Entry Topology (`N_` Constraint)**: Place `N_D1501` immediately adjacent to `J1501` THT pads (`<= 1–3 mm` trace stub) in strict surge-diversion order: **`J1501` → `N_D1501` → `U1301.3/4`**.
2. **G3/G4/G6/G7 Isolation Barrier & NetClass**: Keep the entire isolated domain (`J1501`, `N_D1501`, `BMC_ISO_A/B`, `U1301.3/4`) separated by **`>= 2.0 mm` copper/GND void on BOTH L1 (Top) and L2 (Bottom)** from primary `GND` and signals. Maintain `>= 1.8 mm` body gap between `J1201 (EXT_SW)` and `J1501 (BMC_OUT)` (`~7.1 mm` pad-to-pad clearance). Route `BMC_ISO_A/B` in `BMC_ISO` NetClass (`0.40 mm` min / `0.50 mm` target width, `0.40 mm` intra-pair clearance).
3. **G4/G9 THT Assembly & Mechanical**: `J1501` (`PA66` housing) is **THT wave/selective/hand solder ONLY** (do NOT put through `260°C` SMD reflow). Verify `4 × Φ1.40 mm` drill holes (`5.08 × 7.62 mm` grid), `13.60 mm` body height, and `>= 1.1 mm` lever clearance to `J0501 (RJ45)`.
4. **G8 UX Silkscreen & User Guide**: Print **`BMC OUT (ISO)`** and **`MAX DC 30V / 250mA`** (resistive load, polarity-free, DC only) on silkscreen. Document `24–14 AWG` / `10 mm` wire strip length and note that inductive loads (e.g., 24V relay/solenoid coils) require an external freewheeling diode across the load.

---

## 4. Independent Audit Sign-Off

- **Counts**: `FAIL: 0` | `WARN: 0` | `PASS: 7`
- **Overall Verdict**: **`PASS`**
- **Gate Passage**: **`CLEARED`**
- **Sign-Off Declaration**: Audited independently in read-only isolation directly from primary files (`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `parts.sqlite`) and original manufacturer PDFs (`C2898709_DB142R-5.08-2P-GN.pdf`, `C353287_SMF33CA.pdf`, `C194713_KAQY212A.pdf`). All criteria pass with zero defects.
