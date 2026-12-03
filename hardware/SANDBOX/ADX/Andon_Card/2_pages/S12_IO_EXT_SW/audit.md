<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 Independent PDF Schematic Audit Report — `S12_IO_EXT_SW`

## Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (v2.0 Architecture / ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S12` / `2_pages/S12_IO_EXT_SW` |
| **3M Parent Component** | `J1201` — `DB142R-5.08-2P-GN` (`C2898709`, DORABO, 5.08mm 2P Spring Terminal, 2P SCH / 4P THT PCB) |
| **Child Components** | `N_D1201` (`PESD3V3L1BA,115`, `C51450`, SOD-323), `R1201` (`0603WAF1002T5E`, `C25804`, `10 kΩ 1%` PU), `R1202` (`0603WAF1001T5E`, `C21190`, `1 kΩ 1%` series), `C1201` (`CC0603KRX7R9BB104`, `C14663`, `100 nF 50 V X7R` 0603) |
| **Sheet Revision / Status** | `v1.1` / `Draft` (`parent_pages_manifest.json` v2.0) |
| **`sheet.json` SHA-256** | `8fec271cc38205ec424f1b0d9c23ce812c7da32d8535df7c0320df281e8661a7` (`[FRESH]` — 100% match with `project_ref.json`) |
| **Primary PDFs Audited** | `C2898709_DB142R-5.08-2P-GN.pdf` (DORABO Rev T0-1, 2023.04.12, 1 p.)<br>`C51450_PESD3V3L1BA_115.pdf` (NXP/Nexperia Rev. 02, Aug 2009, 15 pp.)<br>`C25804_0603WAF1002T5E.pdf` / `C21190_0603WAF1001T5E.pdf` (UNI-ROYAL V.3 Feb 2019, 9 pp.)<br>`C14663_CC0603KRX7R9BB104.pdf` (Yageo V.26 Nov 2024, pp. 1–6, 14–15, 25)<br>Cross-referenced host PDFs: `C507118_ATTINY1616-MNR.pdf` (p.474, p.552), `C89347_TPS70933DBVR.pdf` (p.6, p.14), `C191884_TPS54202DDCR.pdf` (p.1, p.8, p.10) |
| **Audit Date / Role** | 2026-12-03 / Independent Read-Only Hardware Audit Engineer (PBP v3.0) |
| **Overall Verdict** | **`PASS WITH NOTES`** (`FAIL: 0` / `WARN: 2` / `PASS: 5`) |
| **Gate Status** | **`CLEARED`** (Human acknowledgement of 2 `WARN`s required before freeze) |

---

## Audit Findings (`P2-01` – `P2-07`)

### P2-01: Pinout & Chirality Verification — **`PASS`**
1. **`J1201` (`DB142R-5.08-2P-GN`, `C2898709`, `CONN-TH_2P-P5.08_DIBO_DB142R-5.08-2P`)**:
   - **Primary PDF (`C2898709_DB142R-5.08-2P-GN.pdf` p.1 PCB Layout & Side View)**:
     - 2 poles at `5.08 mm` pitch, **2 THT pins per pole (4 THT pins total)** spaced **`7.62 mm`** front-to-back, recommended PCB hole diameter **`Φ1.40 mm`** (pin cross-section `0.50 × 1.00 mm`). Body width `2 × 5.08 + 2.54 = 12.70 mm`, depth `14.20 mm`, height `13.60 mm Ref.`.
   - **EasyEDA Netlist & `parts.sqlite` `part_pins`**:
     - Pole `1` (`EXT_SW_TERM`): two THT pads at `dx = -2.54, dy = ±3.81` (`Δy = 7.62 mm`, `2.301 mm` pad).
     - Pole `2` (`GND`): two THT pads at `dx = +2.54, dy = ±3.81` (`Δy = 7.62 mm`, `2.301 mm` pad).
     - Pole pitch `Δx = 5.08 mm`, row pitch `Δy = 7.62 mm`. **100% geometric and electrical match.**
2. **`N_D1201` (`PESD3V3L1BA,115`, `C51450`, `SOD-323_L1.7-W1.3-LS2.5-BI-1`)**:
   - **Primary PDF (`C51450_PESD3V3L1BA_115.pdf` p.2 Table 2 Pinning & p.10 Fig. 9)**:
     - Bidirectional single-line ESD diode: `Pin 1 = cathode 1`, `Pin 2 = cathode 2` (back-to-back Zener/TVS symbol `sym045`, symmetric bidirectional I-V).
   - **EasyEDA Netlist**: `Pin 1 -> EXT_SW_TERM`, `Pin 2 -> GND`. Orientation is electrically symmetric and matches Fig. 9. **PASS.**
3. **`R1201` (`10 kΩ` PU, `C25804`), `R1202` (`1 kΩ` series, `C21190`), `C1201` (`100 nF`, `C14663`)**:
   - Non-polarized 0603 passives, verified in `netlist.json` (`3V3 → R1201 → EXT_SW_TERM → R1202 → ADX_P01_EXT_SW`, `C1201` to `GND`). **PASS.**

### P2-02: Electrical Stress, Ratings & Timing — **`WARN`**
1. **Back-Powering & Power-Sequencing Analysis (`Card 3V3` → `ADX_P01_EXT_SW` → `CORE-U` `ATtiny1616 PA6`) — `PASS`**:
   - **Startup sequence**: Both `CORE-U` `TPS70933` LDO and Card `TPS54202` Buck are supplied by `VBUS` originating from `CORE-U`. `TPS70933` start-up time is **`200 µs` typ / `600 µs` max** (`C89347` p.6), whereas `TPS54202` internal soft-start is **`5 ms` typ** (`C191884` p.1/8/10). Thus **`CORE-U 3V3` always powers up ~4.4 ms BEFORE `Card 3V3`** — zero startup back-powering.
   - **Steady-state rail mismatch**: Worst-case `Card 3V3` (`3.444 V`) minus `CORE-U 3V3` (`3.234 V` @ ±2% over temp) = **`+0.210 V`**, well below `ATtiny1616` `V_PIN(max) = VDD + 0.5 V` (`C507118` Table 37-1 p.552). Zero clamp conduction in steady state.
   - **Abnormal/unpowered `CORE-U` (`V_DD = 0 V`) fault case**: Series path is `R1201 (10 kΩ) + R1202 (1 kΩ) = 11 kΩ`. Maximum ESD-diode injection current into `ATtiny1616 PA6` is `(3.444 - 0.6) / 11 kΩ = 0.259 mA` (`1.7%` of `ATtiny1616` `I_c2 = ±15 mA` max injection rating for `VDD <= 4.9 V`, `C507118` p.552). Moreover, `TPS70933` integrates reverse-current protection up to `3.6 V` (`I_REV = 100 nA` into OUT, `C89347` p.6/14). **Completely safe against back-powering and latch-up.**
2. **ESD / Surge Coordination (`N_D1201` + `R1202` + `C1201`) — `PASS`**:
   - `PESD3V3L1BA` (`C51450` p.3 Table 5–6, p.5 Table 8): `±30 kV` contact ESD (IEC 61000-4-2), `P_pp = 500 W` / `I_pp = 18 A` (`8/20 µs`), `V_(CL)R <= 8 V @ 1 A`, `<= 26 V @ 18 A`.
   - Under a `60 ns` ESD pulse clamped at `26 V`, `R1202 (1 kΩ)` + `C1201 (100 nF)` (`τ = 100 µs`) restricts the voltage perturbation at `ADX_P01_EXT_SW` to `ΔV ≈ (26 V / 1 kΩ) × (60 ns / 100 nF) = 15.6 mV`. Under an `8/20 µs` `18 A` surge (`26 V` clamp), `R1202` limits peak current into `C1201` + MCU clamp to `~22.1 mA` for `~20 µs` (`13.5 µJ` pulse energy in `R1202`).
3. **WARN-12A (`PESD3V3L1BA` `V_RWM = 3.3 V` Zero-Headroom Margin vs Card `3V3` + Short RC Debounce Time Constant)**:
   - **`V_RWM` vs Card `3V3`**: `PESD3V3L1BA` specifies **`V_RWM = 3.3 V max`** (`C51450` p.5 Table 8), whereas Card `3V3` is `3.305 V` nominal (`+5 mV` above `V_RWM`) and `3.444 V` worst-case (`+144 mV` above `V_RWM`).
     - *Breakdown safety*: `V_(BR) = 5.8 V min / 6.4 V typ / 6.9 V max @ 5 mA` — `3.444 V` remains `2.36 V` below minimum breakdown, so no avalanche clamping occurs.
     - *Leakage vs `10 kΩ` PU*: At `3.3 V, 25 °C`, `I_RM = 0.09 µA` typ / `2 µA` max (`ΔV = 0.9 mV` typ / `20 mV` max across `R1201`). Per `C51450` Fig. 7 (p.8), `I_RM` scales `~2.2×` at `+70 °C` (`~4.4 µA` max @ 3.3 V, conservatively `~5–10 µA` at `3.444 V, +70 °C`), producing `~44–100 mV` drop across `10 kΩ` (`1.3–3.0%` error on open-circuit ADC readings, still `> 3.2 V >> V_IH = 2.0 V` for digital switch inputs). Acceptable for dry-contact / coarse resistor-ladder sensing, but noteworthy for precision ADC users (a `5.0 V` `V_RWM` TVS like `PESD5V0L1BA` would eliminate `V_RWM` overshoot at slightly higher clamping `10 V @ 1 A`).
   - **RC Debounce vs Mechanical Bounce**:
     - Switch close (discharge through `R1202 = 1 kΩ`): `τ_fall = 100 µs` (`f_c = 1.592 kHz`, matches subtitle `fc=1.6kHz`), `t(3.3 V → 0.8 V) = 142 µs`.
     - Switch open (charge through `R1201 + R1202 = 11 kΩ`): `τ_rise = 1.10 ms` (`f_c = 144.7 Hz`), `t(0 V → 2.0 V) = 1.025 ms`.
     - Both `0.1 ms` and `1.1 ms` are shorter than typical mechanical pushbutton / E-stop bounce (`5–20 ms`), so `R1202/C1201` provides RF/ESD filtering rather than complete hardware debounce — **firmware MUST implement `>= 20–50 ms` software debounce**.
   - **ADC Source Impedance & Contact Wetting**: DC Thevenin resistance `R_th = 11 kΩ` (open) / `<= 6 kΩ` (with `<= 10 kΩ` ladder) slightly exceeds `ATtiny1616`'s `10 kΩ` nominal guideline (`C507118` p.474), but `C1201 = 100 nF` (`>> C_S/H ≈ 5 pF`, `20,000:1`) supplies the sample-and-hold charge locally with `< 0.05 LSB` droop. Steady-state NC switch current is `0.331 mA` (`3.305 V / 10 kΩ`), suitable for gold/microswitch contacts (verify minimum wetting current for heavy industrial silver-oxide switches).

### P2-03: Micro-Gate Artifacts — **`PASS`**
- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 4`, `actualNetCount: 4`, `errors: []`. All pins (`EXT_SW_TERM`: `J1201.1, N_D1201.1, R1201.2, R1202.1`; `GND`: `J1201.2, N_D1201.2, C1201.2`; `3V3`: `R1201.1`; `ADX_P01_EXT_SW`: `R1202.2, C1201.1`) match `sheet.json` 100%.
- **`drc.json`**: `0` errors, `0` floating pins. `strictPass: false` is solely due to 1 expected standalone single-pin `SHOWDANDLING` warning (`$1N2` = `3V3`, which has only `R1201.1` + `F_3V3_R1201_1` on this isolated page and resolves to `0` in Phase 3 integration).
- **`bom.csv`**: 5 lines matching `sheet.json` 1:1 (`C1201`/`C14663`, `J1201`/`C2898709`, `N_D1201`/`C51450`, `R1201`/`C25804`, `R1202`/`C21190`, Qty=1 each). `0` `NT*` leaks.
- **R9 SHA-256 Freshness**: Disk `sheet.json` SHA-256 = `8fec271cc38205ec424f1b0d9c23ce812c7da32d8535df7c0320df281e8661a7` matches `project_ref.json` 100%.

### P2-04: Visual & Schematic Quality — **`WARN`**
- Direct visual inspection of `S12_IO_EXT_SW/schematic.png`:
  - **WARN-12B (Attribute Text Overlap on `J1201` and `R1202`)**:
    1. On **`J1201`** (`mirror: true`), EasyEDA's right-aligned native attribute block sits directly on top of red pin numbers `1` and `2` and the horizontal green exit wires: `-40℃~+105℃` collides with Pin `1` and `EXT_SW_TERM` (visually obscuring the minus sign so it resembles `140℃~+105℃`), and `C2898709` collides with Pin `2` and `GND` (`2C2898709`).
    2. On horizontal **`R1202`** (`rot = 0`), native attribute **`75V`** sits directly on top of the horizontal green wire `ADX_P01_EXT_SW`.
  - All other components (`N_D1201`, `R1201`, `C1201`), NetPort `ADX_P01_EXT_SW`, flags, title block, and notes are clean and legible. Recommend Class-A cosmetic text repositioning on `J1201` (move text block above/left of symbol) and `R1202` before final documentation freeze.

### P2-05: Architecture & Naming Contract — **`PASS`**
- **3M Parent Rule**: `J1201` has `sch_pin_count = 2, pcb_pad_count = 4` (`max = 4 >= 3`) — formally qualifies as 3M Parent; all 4 child components (`N_D1201`, `R1201`, `R1202`, `C1201`) are strictly 2-terminal.
- **Naming Convention (`pbp_naming_convention.md` v1.0)**: `J1201` (Parent `EE=01`), `N_D1201` (`N_` Near tag appropriately assigned to connector-entrance primary ESD TVS), `R1201` (`10 kΩ` PU), `R1202` (`1 kΩ` series), `C1201` (`100 nF`). Matches `architecture_contract.md` v2.0 §3.4 100%. *(Note: informal prompt swapped `R1201`/`R1202` and wrote `N_C1201`; primary `sheet.json` and `architecture_contract.md` SSOT are internally consistent with `R1201=10kΩ`, `R1202=1kΩ`, `C1201=100nF`.)*
- **Cross-Page NetPort Symmetry**: `P_ADX_P01_EXT_SW` (`dir: OUT`, net `ADX_P01_EXT_SW`) symmetrically closes with `S01_BUS_IDC20P` (`dir: IN`, `CN0101.2`) and `architecture_contract.md` v2.0 §5.

### P2-06: Thermal, Derating & Environmental — **`PASS`**
- All 5 components exceed the `0 °C ~ +70 °C` system operating range with generous margins:
  - `J1201` (`DB142R-5.08-2P-GN`, `C2898709` p.1): `-40 °C ~ +105 °C`, `300 V / 10 A` UL (`PA66` UL94V-0).
  - `N_D1201` (`PESD3V3L1BA`, `C51450` p.3/7): `-65 °C ~ +150 °C` (`T_amb` / `T_j`). Surge power derated at `70 °C` (Fig. 4 p.7): `~0.64 × 500 W = 320 W (8/20 µs)`.
  - `R1201`, `R1202` (`0603WAF*`, `C25804`/`C21190` p.4–5): `-55 °C ~ +155 °C`, full `100 mW` to `+70 °C`, `75 V` max working voltage. Max steady-state power: `R1201 = 1.20 mW` (`1.2%`), `R1202 = 0 mW`.
  - `C1201` (`CC0603KRX7R9BB104`, `C14663` p.2/14/25): X7R `-55 °C ~ +125 °C` (`±15%` ΔC), `50 V` rated (`6.9%` voltage stress → `14.5×` margin, negligible DC bias loss), MSL Level 1, `R_ins >= 5 GΩ` (`< 0.7 nA` leakage).
- **Assembly Thermal Constraint**: `J1201` uses `PA66` thermoplastic housing (THT) — **not SMT reflow oven compatible**; requires post-reflow wave/selective/hand soldering.

### P2-07: Downstream Handoffs (G3 – G9) — **`PASS`**
1. **G3 (Phase 3 Integration)**: Confirm `SHOWDANDLING` warning on `3V3` (`$1N2`) clears to `strictPass: true`. Assign `ADX_P01_EXT_SW` to `COPLANAR_SIG` (`0.25 mm`, `0.25 mm` clearance) and `EXT_SW_TERM` to `STD_SIG`.
2. **G4 / G5 (PCB Placement & Surge Topology per `C51450` p.10 §7)**:
   - Enforce strict serial ESD path: **`J1201.1` → `N_D1201.1` (`[NEAR]`, `<= 2 mm` from terminal pad) → `R1201`/`R1202` → `C1201` → `CN0101.2`**. Keep `N_D1201.2` return path to L2 `GND` plane ultra-short with a dedicated ground via (do not share return stub with `C1201.2` or sensitive analog ground).
   - Maintain `>= 1.8 mm` physical body gap between `J1201` (`EXT_SW`, primary GND-referenced) and `J1501` (`BMC_OUT`, `3.75 kV` isolated secondary), keeping `J1201` / `N_D1201` outside the `>= 2.0 mm` BMC isolation keepout.
   - Verify EasyEDA footprint `CONN-TH_2P-P5.08_DIBO_DB142R-5.08-2P` THT finished drill diameter is **`>= 1.40 mm`** per `C2898709` p.1 (`Φ1.40 mm`), and ensure front-panel wire entry faces `Y = 0` I/O Edge without violating the `0.508 mm` V-cut copper keepout.
3. **G8 / G9 (UX Silkscreen & PCBA Assembly)**:
   - Label `J1201` clearly on Top Silkscreen: **`EXT SW (DRY CONTACT / NO-NC)`** with pin markings **`SW` / `GND`** and a warning **`NO EXT VOLTAGE`** (applying 24V active PLC voltage directly will overload `N_D1201`).
   - Flag `J1201` (`PA66` THT) for **post-reflow wave / selective / hand soldering** in PCBA instructions.
4. **Firmware Handoff**:
   - Implement **`>= 20–50 ms` software debounce** on `ADX_P01` (`PA6`).
   - When using `ADC0 AIN6` for resistor-ladder / wire-break detection, configure `ADC0.SAMPCTRL` (`SAMPLEN >= 4–16`) and account for `R1201 (10 kΩ ±1%)` pull-up tolerance + up to `~1–3%` open-circuit leakage offset from `N_D1201` at `+70 °C`.
5. **Optional Class-A Polish**: Reposition `J1201` and `R1202` attribute blocks to clear pin/wire overlaps (`WARN-12B`).

---

## Calculations Summary

| Parameter | Formula / Primary PDF Basis | Result | Rating / Limit | Margin / Status |
| :--- | :--- | :---: | :---: | :---: |
| `N_D1201` `V_RWM` vs Card `3V3` | `3.305 V` nom (`3.444 V` max) vs `V_RWM = 3.3 V` | `+5 mV` nom / `+144 mV` max over `V_RWM` | `V_RWM = 3.3 V`, `V_(BR,min) = 5.8 V` (`C51450` p.5) | **WARN** (no breakdown; `2.36 V` below `V_BR`) |
| `N_D1201` leakage drop on `R1201` | `I_RM(0.09–2 µA @ 25°C; ~4.4–10 µA @ 70°C) × 10 kΩ` | `0.9–20 mV` (25 °C) / `44–100 mV` (70 °C) | `V_IH = 2.0 V` (`ADX_PINOUT` §4.5) | **WARN** (`< 3%` ADC err, `> 1.2 V` digital margin) |
| Back-powering `I_inj` (`CORE-U` OFF) | `(3.444 V - 0.6 V) / (10 kΩ + 1 kΩ)` | `0.259 mA` | `±15 mA` (`ATtiny1616` p.552) | **PASS** (`1.7%` of rating; `TPS709` starts 4.4 ms earlier) |
| RC fall / rise time & cutoff | `1 kΩ × 100 nF` ; `11 kΩ × 100 nF` | `τ_fall = 100 µs (1.59 kHz)` / `τ_rise = 1.10 ms (145 Hz)` | Mech. bounce `5–20 ms` | **WARN** (RF/ESD filter only; FW debounce req.) |
| ESD residual ΔV at `ADX_P01` | `(26 V / 1 kΩ) × (60 ns / 100 nF)` | `15.6 mV` | `V_PIN <= VDD + 0.5 V` | **PASS** (`±30 kV` contact rated) |
| `R1201` NC switch current & power | `3.444 V / 9.9 kΩ`; `3.444² / 9.9 kΩ` | `0.348 mA` / `1.20 mW` | `100 mW @ 70 °C` (`C25804` p.4–5) | **PASS** (`1.2%` of power rating) |
| `C1201` voltage stress | `3.444 V / 50 V` | `6.9%` | `50 V` X7R (`C14663` p.14) | **PASS** (`14.5×` margin) |
| `N_D1201` surge power @ `+70 °C` | `0.64 × 500 W` (`C51450` Fig. 4 p.7) | `320 W` (`8/20 µs`) | `P_pp = 500 W @ 25 °C` | **PASS** |

---

## Overall Verdict & Sign-Off (`S12_IO_EXT_SW`)
- **Verdict**: **`PASS WITH NOTES`**
- **Counts**: **`FAIL: 0` / `WARN: 2` / `PASS: 5`**
- **Gate Status**: **`CLEARED`**
- **Independent Audit Sign-Off Declaration**: *Audited independently in a read-only clean context solely from primary manufacturer PDFs (`C2898709`, `C51450`, `C25804`, `C21190`, `C14663`, plus host/power cross-checks `C507118`, `C89347`, `C191884`), `ADX_PINOUT.md`, `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins`, `parts.sqlite`, and `schematic.png`. Zero `FAIL` conditions exist; `S12_IO_EXT_SW` is `CLEARED` for human manager review and freeze subject to acknowledging `WARN-12A` (`PESD3V3L1BA` `V_RWM = 3.3 V` zero nominal headroom + mandatory FW software debounce) and `WARN-12B` (`J1201` & `R1202` schematic text-on-pin/wire overlap).*
