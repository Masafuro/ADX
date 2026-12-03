<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 Independent PDF Schematic Audit Report — `S10_BUZZER_MLT8530`

## Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (v2.0 Architecture / ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S10` / `2_pages/S10_BUZZER_MLT8530` |
| **3M Parent Component** | `BZ1001` — `MLT-8530` (`C94599`, Jiangsu Huaneng Electronics, SMD 8.5×8.5mm, 4P) |
| **Child Components** | `N_D1001` (`BAT54WS-7-F`, `C124205`, SOD-323), `C1001` (`CL21A106KAYNNNE`, `C15850`, 0805) |
| **Sheet Revision / Status** | `v1.1` / `Draft` (`parent_pages_manifest.json` v2.0) |
| **`sheet.json` SHA-256** | `a673202682ad90ce2dec4e6c37dee68e9b60af56a260c7e786b01898c02d6ad7` (`[FRESH]` — 100% match with `project_ref.json`) |
| **Primary PDFs Audited** | `C94599_MLT-8530.pdf` (HNDZ Spec 5/22/2017, 6 pp.)<br>`C124205_BAT54WS-7-F.pdf` (Diodes Inc. DS30098 Rev. 14-2, Jul 2022, 5 pp.)<br>`C15850_CL21A106KAYNNNE.pdf` (Samsung MLCC Catalog Nov 2015, pp. 4–5, 21) |
| **Audit Date / Role** | 2026-12-03 / Independent Read-Only Hardware Audit Engineer (PBP v3.0) |
| **Overall Verdict** | **`PASS WITH NOTES`** (`FAIL: 0` / `WARN: 2` / `PASS: 5`) |
| **Gate Status** | **`CLEARED`** (Human acknowledgement of 2 `WARN`s required before freeze) |

---

## Audit Findings (`P2-01` – `P2-07`)

### P2-01: Pinout & Chirality Verification — **`PASS`**
1. **`BZ1001` (`MLT-8530`, `C94599`, `BUZ-SMD_4P-L8.5-W8.5-P8.50-BR`)**:
   - **Primary PDF (`C94599_MLT-8530.pdf` p.2 §2 Dimensions & p.4 §5.2 Soldering Pattern, PCB Top View)**:
     - 4 corner pads (`2.3 × 2.3 mm`, inner spacing `4.8 mm`, center-to-center `7.1 mm`).
     - Tracing counter-clockwise (CCW) on Top View starting from `+ Lead` (Top-Left): `+ Lead` → `- Lead` (Bottom-Left) → `Dummy Pad` (Bottom-Right) → `Dummy Pad` (Top-Right), with `Sound Port` triangle facing Right.
   - **EasyEDA Netlist & `parts.sqlite` `part_pins` (Top View, `+X` Right / `+Y` Up)**:
     - Pin `1` (`+`, net `3V3`): `dx = -3.599, dy = -3.599` (Bottom-Left, `2.4 × 2.4 mm`)
     - Pin `2` (`2`, net `BUZZER_N`): `dx = +3.599, dy = -3.599` (Bottom-Right, `2.4 × 2.4 mm`)
     - Pin `3` (`3`, Intentional N.C.): `dx = +3.599, dy = +3.599` (Top-Right, `2.4 × 2.4 mm`)
     - Pin `4` (`4`, Intentional N.C.): `dx = -3.599, dy = +3.599` (Top-Left, `2.4 × 2.4 mm`)
     - Rotating the PDF p.4 land pattern 90° CCW maps `+ Lead` → `(-3.599, -3.599)` (Pin 1), `- Lead` → `(+3.599, -3.599)` (Pin 2), `Dummy` → Pin 3 & Pin 4, and `Sound Port` → `+Y` (Top edge). **Pinout and chirality match 100%.**
     - Intentional N.C. on Pins 3 & 4 is justified by PDF p.2/p.4 (`Dummy Pad` — mechanical solder pads only) and verified with native green `×` markers in `schematic.png`.
2. **`N_D1001` (`BAT54WS-7-F`, `C124205`, `SOD-323_L1.8-W1.3-LS2.5-RD`)**:
   - **Primary PDF (`C124205_BAT54WS-7-F.pdf` p.1 Mechanical Data & Marking)**: SOD-323 single Schottky diode with cathode band (standard Pin 1 = Cathode, Pin 2 = Anode).
   - **Schematic & Netlist (`netlist.json`, `placed_pins`, `schematic.png`)**: Pin 1 (`x=460, y=500`, cathode bar UP) → `3V3`; Pin 2 (`x=460, y=460`, anode DOWN) → `BUZZER_N`. Reverse-biased during ON-state (`BUZZER_N ≈ 0 V`), forward-biased during turn-OFF inductive kick (`BUZZER_N > 3V3`), clamping `V_DS(Q1101)` safely to `3V3 + V_F`. **Orientation 100% correct.**
3. **`C1001` (`CL21A106KAYNNNE`, `C15850`, `C0805`)**:
   - Non-polarized MLCC: Pin 1 → `3V3`, Pin 2 → `GND`. **PASS.**

### P2-02: Electrical Stress, Ratings & Timing — **`WARN`**
1. **`BZ1001` (`MLT-8530`) Voltage & Current (`C94599_MLT-8530.pdf` p.2 §1, p.3 §3–4)**:
   - Rated Voltage: `3.6 Vo-p`; Operating Voltage: `2.5 ~ 4.5 Vo-p`; Coil Resistance: `16 ± 3 Ω` (`13 Ω` min to `19 Ω` max); Resonant Frequency: `2700 Hz`; Rated Current: `Max. 95 mA` (50% duty square wave; note PDF p.2 rows 3–4 contain a vendor typo writing `5Vo-p` while row 1 specifies `3.6 Vo-p`, row 2 limits operating voltage to `4.5 Vo-p`, and p.3 §4 frequency response plots `3.6Vo-p 50% duty Square wave, 10cm`).
   - Card `3V3` from `S02` (`TPS54202DDCR`, `100k/22k 1%`, `V_REF = 0.596 V`): `3.305 V` nominal (`3.170 ~ 3.444 V` worst-case). Squarely inside `2.5 ~ 4.5 Vo-p` (whereas `VBUS 4.5–5.5 V` would violate the `4.5 Vo-p` maximum). SPL drop at `3.305 V` vs `3.6 V` is only `~0.76 dB` (`~80–85 dB @ 10 cm`).
   - **WARN-10A (Stuck-HIGH DC Overcurrent Hazard in Coil & Tight `BAT54WS` Flyback Peak Margin)**:
     - Under **normal 2.7 kHz 50% duty drive**, coil inductance + back-EMF limits average current to `<= 95 mA` (scaled at `3.3 V`, `~63–87 mA` avg, inductive peak `~130–190 mA`). However, at worst-case minimum coil resistance (`13 Ω`) and maximum rail (`3.444 V`), the purely resistive peak current ceiling is **`264.1 mA`** (`206.6 mA` nominal at `16 Ω, 3.305 V`).
     - **`N_D1001` (`BAT54WS-7-F`, `C124205` p.2)**: `V_RRM = 30 V` (8.7× margin), `I_O = 100 mA` (avg rectified), `I_F = 200 mA` (continuous), `I_FRM = 300 mA` (repetitive peak), `I_FSM = 600 mA` (`t < 1.0 s`), `V_FM <= 1.0 V @ 100 mA` (`~0.6 V` typ @ `75 °C`, Fig. 1 p.3), `P_D = 200 mW @ 25 °C` (`128 mW @ 70 °C`, `R_θJA = 625 °C/W`).
       - Freewheeling average current in `N_D1001` during 50% duty exponential decay is `~35–65 mA < I_O (100 mA)`.
       - Repetitive peak current (`~130–190 mA` inductive; `264 mA` resistive ceiling at `13 Ω`) remains below `I_FRM = 300 mA`, leaving `12%` margin at the worst-case resistive ceiling (`> 37%` under actual inductive drive).
       - Worst-case continuous-tone dissipation at `+70 °C`: `~30 mW` typical (`T_J ≈ 89 °C`), `<= 65 mW` absolute worst-case (`50.8%` of `128 mW` derated limit, `T_J ≈ 111 °C < 150 °C`). Passes all ratings, but margin is tight if driven continuously at `+70 °C` with a `13 Ω` coil.
     - **Stuck-HIGH Fault (100% DC ON)**: If firmware leaves `ADX_P02_BUZZER = HIGH`, `BZ1001` carries **`206.6 mA` (nom) to `264.1 mA` (min `13 Ω`) DC**, dissipating **`0.683 ~ 0.910 W` continuously** in a tiny `8.5 × 8.5 × 3.0 mm` LCP body rated to `+70 °C` (`2.2–2.8×` rated current) — risking coil burnout. Hardware fail-safe (`R1102 = 10 kΩ` PD on `S11`) prevents this during reset, and **firmware MUST guarantee `P02 = LOW` when idle / on WDT reset**.
2. **`C1001` (`CL21A106KAYNNNE`, `10 µF 25 V X5R 0805`)**:
   - Applied DC voltage `3.444 V` max = `13.8%` of `25 V` rating (`7.26×` margin). Minimal DC bias derating (~85–90% retained, `~8.5–9 µF` effective), easily supplying the `2.7 kHz` PWM ripple current (`ΔV_pp ≈ 95 mA × 185 µs / 8.5 µF ≈ 2.1 mV` if isolated from Buck). **PASS.**

### P2-03: Micro-Gate Artifacts — **`PASS`**
- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 3`, `actualNetCount: 3`, `errors: []`. All pins (`3V3`: `BZ1001.1, N_D1001.1, C1001.1`; `BUZZER_N`: `BZ1001.2, N_D1001.2`; `GND`: `C1001.2`) match `sheet.json` 100%.
- **`drc.json`**: `0` errors, `0` floating pins (including `BZ1001.3/4` N.C. pins cleanly suppressed). `strictPass: false` is solely due to 1 standalone single-pin `SHOWDANDLING` warning (`$1N2` = `GND`, which has only `C1001.2` + `F_GND_C1001_2` on this isolated sheet and resolves to `0` upon Phase 3 multi-sheet integration).
- **`bom.csv`**: 3 lines matching `sheet.json` 1:1 (`BZ1001`/`C94599`, `C1001`/`C15850`, `N_D1001`/`C124205`, Qty=1 each). `0` `NT*` leaks.
- **R9 SHA-256 Freshness**: Disk `sheet.json` SHA-256 = `a673202682ad90ce2dec4e6c37dee68e9b60af56a260c7e786b01898c02d6ad7` matches `project_ref.json` 100%.

### P2-04: Visual & Schematic Quality — **`PASS`**
- Direct visual inspection of `S10_BUZZER_MLT8530/schematic.png`:
  - All 3 components (`C1001`, `N_D1001`, `BZ1001`), nets (`3V3`, `GND`, `BUZZER_N`), junction dots, polarity `+` mark, Schottky cathode bar, and green `×` N.C. flags on `BZ1001.3/4` are crisp, properly aligned on grid, and have **zero text-on-wire or text-on-symbol overlaps**.
  - Header title, subtitle, and bottom critical note (`CRITICAL: MLT-8530 max operating voltage is 4.5Vo-p — MUST run on Card 3.3V (NOT 5V VBUS). Reflow max 250C, No-Clean.`) are completely legible and clear of the title block (`Y >= 290`).
  - *Minor cosmetic `NOTE`*: In the bottom-right EasyEDA title block `Page` cell, `S10_BUZZER_MLT8530` wraps onto a second line (`S10_BUZZER_MLT853` / `0`), touching the upper cell border. Non-blocking.

### P2-05: Architecture & Naming Contract — **`PASS`**
- **3M Parent Rule**: `BZ1001` has `sch_pin_count = 4, pcb_pad_count = 4` (`max = 4 >= 3`) — single Parent on page; child parts (`N_D1001`, `C1001`) are strictly 2-terminal.
- **Naming Convention (`pbp_naming_convention.md` v1.0 + `architecture_contract.md` §1)**:
  - `BZ1001`: Parent, `EE=01`, no tag (`BZ` prefix explicitly registered in `architecture_contract.md` §1).
  - `N_D1001`: `N_` Near tag appropriately applied to flyback diode.
  - `C1001`: Unprefixed child (`PP=10, EE=01`); matches `architecture_contract.md` §3.4 (note: informal prompt referenced `N_C1001`, whereas G1 SSOT and `sheet.json` consistently use `C1001`).
- **Cross-Page NetPort Symmetry**: `P_BUZZER_N` (`dir: OUT`, net `BUZZER_N`) symmetrically closes with `S11_DRV_BUZZER` (`dir: IN`, net `BUZZER_N`) and matches `architecture_contract.md` §5 (note: G1 SSOT net name is `BUZZER_N`, not `BUZZER_DRV`). Global flags (`3V3`, `GND`) comply with the 4-rail limit.

### P2-06: Thermal, Derating & Environmental — **`WARN`**
- **System Temp Target (`0 °C ~ +70 °C`)**:
  - `BZ1001` (`MLT-8530`, `C94599` p.2 §1.7): **`-20 °C ~ +70 °C`** (storage `-40 ~ +85 °C`). Exact upper-bound system bottleneck (`0 °C` headroom above `+70 °C` ambient; acknowledged in `concept.md` §2.1 & G0 Decision #6).
  - `N_D1001` (`BAT54WS-7-F`, `C124205` p.2): `-65 °C ~ +150 °C` (`T_J`), MSL Level 1, `P_D(70 °C) = 128 mW`.
  - `C1001` (`CL21A106KAYNNNE`, `C15850` p.5): X5R `-55 °C ~ +85 °C` (`±15%` ΔC), Thickness code `Y` = `1.25 ± 0.20 mm` (max `1.45 mm` vs 3D model `1.3 mm`).
- **WARN-10B (Reflow Peak Temperature Limit `250 °C` & No-Wash / Ingress Prohibition)**:
  - `C94599_MLT-8530.pdf` p.4 §5.1 strictly limits reflow peak to **`250 °C max` for `<= 10 s`** (ramp `<= 4 °C/s`, preheat `170–190 °C` for `90 ± 30 s`), leaving minimal margin against standard lead-free SAC305 profiles (`245–250 °C`, JEDEC `260 °C` max).
  - `C94599_MLT-8530.pdf` p.5 Note warns that the device is **not sealed against foreign material ingress** (flux, washing solvent, magnetic dust, corrosive gas) — **aqueous / ultrasonic PCB washing is strictly prohibited** (No-Clean flux only).

### P2-07: Downstream Handoffs (G3 – G9) — **`PASS`**
1. **G3 (Phase 3 Integration)**: Confirm `SHOWDANDLING` warning on `GND` (`$1N2`) clears to `strictPass: true` (`verbose: []`). Assign `3V3` to `POWER_3V3` (`0.40 mm` min) and `BUZZER_N` to `STD_SIG` (`0.20 mm` min / `0.25–0.40 mm` recommended for `264 mA` peak).
2. **G4 / G5 (PCB Placement & Layout)**:
   - Place `N_D1001` (`[NEAR]`) directly across `BZ1001.1` / `BZ1001.2` (`<= 2 mm`) and place `C1001` immediately adjacent to `BZ1001.1` and `Q1101.2 (GND)` to tightly close the `2.7 kHz` `100–200 mA` PWM loop and prevent noise coupling into `W5500` / `25 MHz` crystal / `P01 (AIN)`.
   - **Sound Port Clearance**: Keep the `Sound Port` edge (`+Y` edge of `BUZ-SMD_4P-L8.5-W8.5-P8.50-BR` at `rot=0`) clear of tall components and enclosure ribs.
   - **Mechanical Stress (`C94599` p.4 §5.1 Note 1)**: Keep `BZ1001` well away from V-cut depaneling edges (`Y = 0` / `Y = 58`) to avoid PCB flex cracking/degradation.
   - **3D / CPL Polarity Verification**: Visually inspect EasyEDA 3D model & silkscreen `+` / Sound Port orientation of `BUZ-SMD_4P-L8.5-W8.5-P8.50-BR` against `C94599` p.4 & p.6 carrier tape orientation before JLCPCB CPL freeze.
   - **Dummy Pads (`BZ1001.3, 4`)**: Keep solder pads electrically floating (no copper trace connection, solder-only mechanical anchors).
3. **G8 / G9 (PCBA / JLCPCB Assembly Notes)**:
   - Specify **No-Clean flux ONLY — DO NOT WASH (no aqueous/ultrasonic cleaning)** and **Peak Reflow Temp `<= 250 °C` (`<= 10 s`)** on fabrication/PCBA notes.
4. **Firmware Handoff**:
   - Drive at `2.7 kHz`, `50%` duty square wave (`TCB1 WO`); **MUST force `ADX_P02_BUZZER = LOW` when idle and on watchdog/fault reset** to prevent DC coil burnout (`0.68–0.91 W`). Consider max continuous-alarm duty or intermittent beep pattern at elevated ambient (`> +55 °C`).

---

## Calculations Summary

| Parameter | Formula / Primary PDF Basis | Result | Rating / Limit | Margin / Status |
| :--- | :--- | :---: | :---: | :---: |
| Card `3V3` drive voltage | `0.596 × (1 + 100k/22k)` (`S02` TPS54202) | `3.305 V` nom (`3.170–3.444 V`) | `2.5 ~ 4.5 Vo-p` (`C94599` p.2) | **PASS** (`+1.06 V` max headroom) |
| Coil DC current (stuck-HIGH fault) | `3.305 V / 16 Ω` (nom) ; `3.444 V / 13.04 Ω` (min R) | `206.6 mA` nom / `264.1 mA` max | `95 mA` max (50% AC) (`C94599` p.2) | **WARN** (FW must hold LOW idle) |
| Coil DC power (stuck-HIGH fault) | `3.305² / 16` ; `3.444² / 13` | `0.683 W` nom / `0.912 W` max | Intermittent AC rated | **WARN** (WDT/idle-LOW req.) |
| `N_D1001` reverse voltage `V_R` | `V_3V3(max)` | `3.444 V` | `30 V` (`C124205` p.2) | **PASS** (`8.7×` margin) |
| `N_D1001` peak flyback `I_F(pk)` | `I_L(pk)` inductive (`130–190 mA`), res. ceiling `264 mA` | `<= 190 mA` (ceil `264 mA`) | `I_FRM = 300 mA`, `I_FSM = 600 mA` | **WARN** (`12–37%` margin) |
| `N_D1001` avg flyback `I_F(avg)` | Exponential decay in 50% OFF window | `35 ~ 65 mA` | `I_O = 100 mA` (`C124205` p.2) | **PASS** (`35–65%` of `I_O`) |
| `N_D1001` power @ `+70 °C` | `V_F(0.6–1.0 V) × I_avg(50–65 mA)` vs `(150-70)/625` | `30 mW` typ / `65 mW` max | `P_D(70 °C) = 128 mW` (`C124205` Fig. 5) | **WARN** (`50.8%` max, `T_J <= 111 °C`) |
| `C1001` voltage derating | `3.444 V / 25 V` | `13.8%` | `25 V` (`C15850` p.21) | **PASS** (`7.26×` margin) |

---

## Overall Verdict & Sign-Off (`S10_BUZZER_MLT8530`)
- **Verdict**: **`PASS WITH NOTES`**
- **Counts**: **`FAIL: 0` / `WARN: 2` / `PASS: 5`**
- **Gate Status**: **`CLEARED`**
- **Independent Audit Sign-Off Declaration**: *Audited independently in a read-only clean context solely from primary manufacturer PDFs (`C94599`, `C124205`, `C15850`), `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins`, `parts.sqlite`, and `schematic.png`. Zero `FAIL` conditions exist; `S10_BUZZER_MLT8530` is `CLEARED` for human manager review and freeze subject to acknowledging `WARN-10A` (tight `BAT54WS` flyback margin + mandatory FW idle-LOW protection) and `WARN-10B` (`MLT-8530` `250 °C` reflow ceiling / no-wash constraint).*

---
