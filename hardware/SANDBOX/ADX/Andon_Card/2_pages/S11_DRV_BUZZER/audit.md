<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 Independent PDF Schematic Audit Report — `S11_DRV_BUZZER`

## Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (v2.0 Architecture / ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S11` / `2_pages/S11_DRV_BUZZER` |
| **3M Parent Component** | `Q1101` — `AO3400A` (`C20917`, Alpha & Omega Semiconductor, SOT-23, 3P) |
| **Child Components** | `R1101` (`0603WAF1000T5E`, `C22775`, `100 Ω 1%`), `R1102` (`0603WAF1002T5E`, `C25804`, `10 kΩ 1%`) |
| **Sheet Revision / Status** | `v1.1` / `Draft` (`parent_pages_manifest.json` v2.0) |
| **`sheet.json` SHA-256** | `46b19c58eedfb97944bf954d0f7e68e62bc3f499bc5421067a6d60ef6cfe37c9` (`[FRESH]` — 100% match with `project_ref.json`) |
| **Primary PDFs Audited** | `C20917_AO3400A.pdf` (AOS Rev 3 Dec 2011, 5 pp.)<br>`C22775_0603WAF1000T5E.pdf` / `C25804_0603WAF1002T5E.pdf` (UNI-ROYAL V.3 Feb 2019, 9 pp.) |
| **Audit Date / Role** | 2026-12-03 / Independent Read-Only Hardware Audit Engineer (PBP v3.0) |
| **Overall Verdict** | **`PASS WITH NOTES`** (`FAIL: 0` / `WARN: 1` / `PASS: 6`) |
| **Gate Status** | **`CLEARED`** (Human acknowledgement of 1 minor visual `WARN` required before freeze) |

---

## Audit Findings (`P2-01` – `P2-07`)

### P2-01: Pinout & Chirality Verification — **`PASS`**
1. **`Q1101` (`AO3400A`, `C20917`, `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`)**:
   - **Primary PDF (`C20917_AO3400A.pdf` p.1 SOT23 Top View & Schematic Symbol)**:
     - Pin `1` = Gate (`G`), Pin `2` = Source (`S`), Pin `3` = Drain (`D`); internal body diode anode at `S`, cathode at `D`.
   - **EasyEDA Netlist, `placed_pins`, & `parts.sqlite` `part_pins` (Top View, `+X` Right / `+Y` Up)**:
     - Pin `1` (`G`, net `BUZZER_GATE`): PCB `dx = +1.001, dy = -0.95` (Bottom-Right)
     - Pin `2` (`S`, net `GND`): PCB `dx = +1.001, dy = +0.95` (Top-Right)
     - Pin `3` (`D`, net `BUZZER_N`): PCB `dx = -1.001, dy = 0.0` (Left)
     - Rotating standard JEDEC SOT-23 Top View (Pin 3 Top, Pin 1 Bottom-Left, Pin 2 Bottom-Right) by 90° CCW yields exact pad coordinates `(+1.001, -0.95)`, `(+1.001, +0.95)`, `(-1.001, 0.0)`.
     - Schematic symbol in `schematic.png` shows N-channel MOSFET with body diode pointing from `S` (`GND`) up to `D` (`BUZZER_N`). **Pinout and chirality match 100%.**
2. **`R1101` (`100 Ω`, `C22775`) & `R1102` (`10 kΩ`, `C25804`)**:
   - Non-polarized 0603 thick film resistors (`R0603`). `R1102` is placed on the `ADX_P02_BUZZER` input node (upstream of `R1101`) so it does **not** form a voltage divider on `V_GS`. **PASS.**

### P2-02: Electrical Stress, Ratings & Timing — **`PASS`**
1. **`Q1101` (`AO3400A`, `C20917_AO3400A.pdf` p.1–4)**:
   - **Drain-Source Voltage (`V_DS`)**: Max rating `30 V` (p.1). Max operating `V_DS` during flyback clamp (via `S10` `N_D1001` `BAT54WS`) = `3.444 V + 1.0 V = 4.444 V` (`14.8%` of `30 V`, `6.75×` margin).
   - **Gate Drive (`V_GS` vs `V_GS(th)`)**: Max rating `±12 V` (p.1). `V_GS(th)` = `0.65 V` min / `1.05 V` typ / `1.45 V` max (`I_D = 250 µA`, p.2). Driven from `CORE-U` `ATtiny1616` `PA3` (`3.3 V` LVCMOS, `V_OH >= 3.15 V` at `0.33 mA` into `R1102`, zero gate voltage division since `R1102` is upstream of `R1101`), giving `V_GS = 3.15–3.30 V` (`> 2.17× V_GS(th),max`).
   - **On-Resistance (`R_DS(on)`)**: Guaranteed `< 48 mΩ @ V_GS = 2.5 V, I_D = 3 A` (typ `24 mΩ`) and `< 32 mΩ @ V_GS = 4.5 V` (p.2). Conservatively `< 48 mΩ` @ 25 °C and `< 60 mΩ` @ 70 °C (`×1.25` from Fig. 4 p.3).
   - **Drain Current & Power**: `I_D(max) = 5.7 A @ 25 °C`, **`4.7 A @ T_A = 70 °C`** (p.1). Worst-case stuck-HIGH coil current (`264.1 mA`) is only `5.6%` of the `+70 °C` continuous rating.
     - Conduction loss (worst-case 100% DC): `0.264² × 0.060 = 4.18 mW`.
     - Switching loss (`2.7 kHz`, `Q_g ≈ 4.2 nC @ 3.3 V` from Fig. 7 p.4, `t_sw ≈ 210 ns`): `0.5 × 3.3 V × 0.2 A × 420 ns × 2700 Hz = 0.37 mW`.
     - Total `P_D < 4.6 mW` vs `P_D(70 °C) = 0.9 W` (`0.5%` of rating!).
2. **Gate Resistor `R1101` (`100 Ω 1%`, `C22775` p.4–5)**:
   - Peak transient MCU pin current (including `ATtiny1616` `~30 Ω` output resistance): `3.3 V / (100 + 30) = 25.4 mA` (or `33 mA` ideal source for `~150 ns`, within `ATtiny1616` `±40 mA` abs max per `C507118` p.552).
   - Gate RC time constant: `τ = (100 + 4.5 Ω) × 630 pF = 65.8 ns` (`t_sw ≈ 210 ns << 185 µs` half-period of `2.7 kHz`, `0.11%` transition fraction — crisp switching with damped ringing).
   - Dynamic power: `C_iss × V² × f = 630 pF × 3.3² × 2700 = 18.5 µW` (`0.02%` of `100 mW`).
3. **Fail-Safe Pull-Down `R1102` (`10 kΩ 1%`, `C25804` p.4–5) & `ADX-BUS-SPEC-v5.0` Compliance**:
   - Guarantees `V_GS = 0 V` (`Q1101` OFF, buzzer silent & coil protected) during MCU reset, unprogrammed Hi-Z, or cable disconnect.
   - Steady-state load on `CORE-U` `P02` (`PA3`) when HIGH: `3.3 V / 10 kΩ = 0.33 mA` (`0.165 mA` avg at 50% duty — negligible `0.2%` of `CORE-U` `TPS70933` `80 mA` budget). Power = `1.09 mW` (`1.1%` of `100 mW @ 70 °C`).
   - `ADX_PINOUT.md` §3 & §4.4: `P02 (EXTCLK)` is guaranteed for Timer PWM / 3.3V GPIO and is dual-GND coplanar-shielded by Pins 3 & 5, isolating 2.7 kHz PWM edges from `P01 (AIN)` and UART. Full compliance.

### P2-03: Micro-Gate Artifacts — **`PASS`**
- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 4`, `actualNetCount: 4`, `errors: []`. All pins (`BUZZER_GATE`: `Q1101.1, R1101.2`; `GND`: `Q1101.2, R1102.2`; `BUZZER_N`: `Q1101.3`; `ADX_P02_BUZZER`: `R1101.1, R1102.1`) match `sheet.json` 100%.
- **`drc.json`**: `0` errors, `0` floating pins. `strictPass: false` is solely due to 1 expected standalone single-pin `SHOWDANDLING` warning (`$1N5` = `BUZZER_N`, which has only `Q1101.3` + `P_BUZZER_N` on this isolated page and resolves to `0` in Phase 3 integration).
- **`bom.csv`**: 3 lines matching `sheet.json` 1:1 (`Q1101`/`C20917`, `R1101`/`C22775`, `R1102`/`C25804`, Qty=1 each). `0` `NT*` leaks.
- **R9 SHA-256 Freshness**: Disk `sheet.json` SHA-256 = `46b19c58eedfb97944bf954d0f7e68e62bc3f499bc5421067a6d60ef6cfe37c9` matches `project_ref.json` 100%.

### P2-04: Visual & Schematic Quality — **`WARN`**
- Direct visual inspection of `S11_DRV_BUZZER/schematic.png`:
  - **WARN-11A (Minor Text-on-Wire Overlap on Horizontal `R1101`)**: Because `R1101` is placed horizontally (`rot = 0` at `x=460, y=480`), its native attribute line **`±200ppm/℃`** sits directly across the horizontal green wire `BUZZER_GATE` exiting `R1101.2`. (All critical fields — `R1101`, `100Ω`, `±1%`, `C22775`, `Basic Part`, `BUZZER_GATE`, `Q1101`, `R1102` — remain completely legible, so this is a non-blocking visual `WARN`; recommend hiding TCR or adjusting text offset in Class-A polish).
  - *Minor metadata `NOTE`*: EasyEDA LCSC property for `C22775` displays `±200ppm/℃`, whereas UNI-ROYAL `C22775_0603WAF1000T5E.pdf` p.6 §11 specifies **`±100 ppm/°C`** for `0603 > 10 Ω`. Title block `Reviewed` field displays auto-suffixed project name `Sandbox_ADX_Andon_Card_S11_DRV_BUZZER_26263` (harmless).

### P2-05: Architecture & Naming Contract — **`PASS`**
- **3M Parent Rule**: `Q1101` has `sch_pin_count = 3, pcb_pad_count = 3` (`>= 3`) — single Parent on page; child parts (`R1101`, `R1102`) are strictly 2-terminal.
- **Naming Convention (`pbp_naming_convention.md` v1.0)**: `Q1101` (Parent `EE=01`), `R1101`, `R1102` (`PP=11`, sequential `EE=01, 02`, zero tag overuse) — 100% compliant.
- **Cross-Page NetPort Symmetry**:
  - `P_ADX_P02_BUZZER` (`dir: IN`, net `ADX_P02_BUZZER`) symmetrically matches `S01_BUS_IDC20P` (`dir: OUT`, `CN0101.4`) and `architecture_contract.md` v2.0 §5. *(Note: informal prompt referenced `ADX_P02_BUZZER_PWM` and `BUZZER_DRV`, whereas G1 Frozen `architecture_contract.md` §5 SSOT and `S01`/`S10`/`S11` `sheet.json` consistently use `ADX_P02_BUZZER` and `BUZZER_N`.)*
  - `P_BUZZER_N` (`dir: IN`, net `BUZZER_N`) symmetrically matches `S10_BUZZER_MLT8530` (`dir: OUT`).

### P2-06: Thermal, Derating & Environmental — **`PASS`**
- `Q1101` (`AO3400A`, `C20917` p.1): `T_J = -55 °C ~ +150 °C`, `R_θJA = 125 °C/W` steady-state, `P_D(70 °C) = 0.9 W`. Actual worst-case `P_D <= 4.6 mW` → `ΔT_J <= 0.58 °C` (`T_J <= 70.6 °C` at `T_A = +70 °C`).
- `R1101`, `R1102` (`0603WAF*`, `C22775`/`C25804` p.4–5): Operating temp `-55 °C ~ +155 °C`, full `100 mW` rating up to `+70 °C` (Fig. 1 p.5), Max Working Voltage `75 V`. Actual load `<= 1.09 mW` (`1.1%`) and `<= 3.44 V` (`4.6%`).
- All parts exceed `0 ~ +70 °C` system range by wide margins and are standard Pb-free reflow compatible (`260 °C`).

### P2-07: Downstream Handoffs (G3 – G9) — **`PASS`**
1. **G3 (Phase 3 Integration)**: Confirm `SHOWDANDLING` warning on `BUZZER_N` (`$1N5`) clears to `strictPass: true`. Assign `ADX_P02_BUZZER` to `COPLANAR_SIG` (`0.25 mm`, `0.25 mm` clearance) and `BUZZER_GATE` / `BUZZER_N` to `STD_SIG` (`0.20 mm` min; route `BUZZER_N` at `0.30–0.40 mm`).
2. **G4 / G5 (PCB Layout)**:
   - Place `Q1101`, `R1101`, `R1102` directly adjacent to `S10` (`BZ1001`/`C1001`) so the `BUZZER_N` drain switching loop and `Q1101.2` return to `C1001.2 (GND)` are as short as possible (minimizing `2.7 kHz` harmonic EMI).
   - Keep `R1101` close to `Q1101.1 (G)` to damp gate trace inductance.
   - Route `ADX_P02_BUZZER` from `CN0101.4` over unbroken L2 GND, separated from `ADX_P01_EXT_SW` (`CN0101.2`).
3. **Firmware Handoff**:
   - Configure `PORTMUX.CTRLD` default (`TCB1 WO` on `PA3` / `ADX_P02`) at `2.7 kHz`, `50%` duty.
   - **MUST drive `ADX_P02` LOW when buzzer is OFF** (never leave HIGH idle; enable WDT so hung firmware resets `PA3` to Hi-Z where `R1102` pulls gate to `0 V`).
4. **Optional Class-A Polish**: Offset `R1101` attribute block (or rotate/hide TCR) to eliminate `±200ppm/℃` wire crossing before Phase 3 freeze.

---

## Calculations Summary

| Parameter | Formula / Primary PDF Basis | Result | Rating / Limit | Margin / Status |
| :--- | :--- | :---: | :---: | :---: |
| `Q1101` max `V_DS` (clamped) | `V_3V3(max) + V_F(BAT54WS,max) = 3.444 + 1.0` | `4.444 V` | `30 V` (`C20917` p.1) | **PASS** (`6.75×` margin) |
| `Q1101` `V_GS` overdrive | `V_OH(3.15–3.30 V) / V_GS(th,max)(1.45 V)` | `2.17–2.28×` | `V_GS(max) = ±12 V` (`C20917` p.1–2) | **PASS** (full enhancement) |
| `Q1101` worst-case `I_D` | `3.444 V / 13.04 Ω` (stuck-HIGH ceiling) | `264.1 mA` | `4.7 A @ 70 °C` (`C20917` p.1) | **PASS** (`5.6%` of limit) |
| `Q1101` total `P_D` & `ΔT_J` | `0.264² × 0.060 + 0.37 mW`; `× 125 °C/W` | `4.55 mW` / `+0.57 °C` | `0.9 W @ 70 °C` / `T_J <= 150 °C` | **PASS** (`0.5%` of limit) |
| Peak MCU gate current | `3.3 V / (100 Ω + 30 Ω_MCU)` | `25.4 mA` (ideal `33 mA`) | `±40 mA` (`ATtiny1616` p.552) | **PASS** (`~150 ns` pulse) |
| Gate switching time `t_sw` | `Q_g(4.2 nC) / I_G(20 mA)` (`C20917` Fig. 7) | `~210 ns` | `185 µs` half-period (`2.7 kHz`) | **PASS** (`0.11%` of half-period) |
| `R1102` steady-state load & power | `3.3 V / 10 kΩ`; `3.3² / 10 kΩ` | `0.33 mA` / `1.09 mW` | `100 mW @ 70 °C` (`C25804` p.4–5) | **PASS** (`1.1%` of limit) |

---

## Overall Verdict & Sign-Off (`S11_DRV_BUZZER`)
- **Verdict**: **`PASS WITH NOTES`**
- **Counts**: **`FAIL: 0` / `WARN: 1` / `PASS: 6`**
- **Gate Status**: **`CLEARED`**
- **Independent Audit Sign-Off Declaration**: *Audited independently in a read-only clean context solely from primary manufacturer PDFs (`C20917`, `C22775`, `C25804`), `ADX_PINOUT.md`, `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins`, `parts.sqlite`, and `schematic.png`. Zero `FAIL` conditions exist; `S11_DRV_BUZZER` is `CLEARED` for human manager review and freeze subject to acknowledging `WARN-11A` (minor `R1101` `±200ppm/℃` text crossing `BUZZER_GATE` wire).*

---
