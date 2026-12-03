<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Independent Gate 2 (Phase 2) PDF Schematic Audit Report — `S06_LVL_SN74LVC1T45`

## 1. Audit Metadata & Executive Verdict

| Field | Value |
| :--- | :--- |
| **Page ID / Folder** | `S06` / `2_pages/S06_LVL_SN74LVC1T45` |
| **Architecture Revision** | `v2.1` (Updated: `NT0601` removed/moved to `S16` as `NT1601`; `VBUS_LED` changed to `IN` port fed by `S16` regulated 5.0V LDO) |
| **3M Parent Component** | `U0601` — Texas Instruments `SN74LVC1T45DBVR` (`C7843`, SOT-23-6 DBV) |
| **Child Components** | `N_C0601` (`100 nF 50V X7R`, `C14663`), `N_C0602` (`100 nF 50V X7R`, `C14663`), `C0603` (`10 µF 25V X5R`, `C15850`), `R0601` (`10 kΩ 1%`, `C25804`), `R0603` (`10 kΩ 1%`, `C25804`), `R0602` (`150 Ω 1%`, `C22808`) |
| **Reducer Pads (`NT*`)** | **`0`** (verified removed from `S06`) |
| **Intentional N.C. Pins** | `0` (all 6 pins of `U0601` connected) |
| **R9 `sheet.json` SHA-256** | `4bd9c73f37e9fc9d4492c7cfd650cb927c4a59641e93f0995bd261c7329c769a` (**`[FRESH]`** vs `project_ref.json`) |
| **Audit Rubric** | `pbp_audit_playbook.md` v3.0 (Phase 2 / P2-01..P2-07), `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `ADX-BUS-SPEC-v5.0` |
| **Primary PDFs Audited** | `C7843_SN74LVC1T45DBVR.pdf`, `C14663_CC0603KRX7R9BB104.pdf`, `C15850_CL21A106KAYNNNE.pdf`, `C25804_0603WAF1002T5E.pdf`, `C22808_0603WAF1500T5E.pdf`, `C2843785_XL-5050RGBC-2812B.pdf`, `C174327_TPS7B6950DBVR.pdf` |
| **Summary Counts** | **`FAIL: 0` / `WARN: 0` / `PASS: 7`** (across P2-01..P2-07) |
| **Overall Verdict** | **`PASS`** |
| **Gate Status** | **`CLEARED`** |

### Remediation / Delta Verification Table (v2.0 → v2.1)

| Change Item | v2.1 Requirement | Primary Verification Evidence | Status |
| :--- | :--- | :--- | :---: |
| **`NT0601` Removal** | Move Reducer Pad from `S06` to `S16` (`NT1601`) | `sheet.json`, `netlist.json`, `bom.csv`, and `schematic.png` confirm **`0` `NT*` components** on `S06`. | **VERIFIED** |
| **`VBUS_LED` Port Direction** | Change `VBUS_LED` from `OUT` to `IN` fed by `S16` `U1601.5` | `sheet.json` defines `P_VBUS_LED_IN` with `"dir": "IN"`, `"net": "VBUS_LED"`, matching `S16` (`OUT`) and `architecture_contract.md` §5. | **VERIFIED** |
| **`VCCB` Surge Margin** | Eliminate `SMF12A` `19.9 V` exposure on `U0601.6` (`6.5 V` AMR) | `U0601.6 (VCCB)` now connects exclusively to regulated `VBUS_LED` (`<= 5.15 V`), providing **`>= +1.35 V` margin to `6.5 V` AMR** (`+0.35 V` to `5.5 V` rec op). | **VERIFIED** |

---

## 2. Detailed Audit Findings (P2-01 to P2-07)

### P2-01: Pinout, Package & Chirality Verification — **`PASS`**
- **`U0601` (`C7843`, TI `SN74LVC1T45DBVR`, `SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR`)**:
  - Verified pin-by-pin against `C7843_SN74LVC1T45DBVR.pdf` (SCES515I, p.1 `DBV PACKAGE TOP VIEW`):
    - `Pin 1 (VCCA)` → `3V3` (matches PDF `1 = VCCA`)
    - `Pin 2 (GND)` → `GND` (matches PDF `2 = GND`)
    - `Pin 3 (A)` → `ADX_P03_LED_DATA` (matches PDF `3 = A`)
    - `Pin 4 (B)` → `LED_DIN_5V_RAW` (matches PDF `4 = B`)
    - `Pin 5 (DIR)` → `3V3` (matches PDF `5 = DIR`; p.1 explicitly confirms `DIR` input is powered/referenced to `VCCA`; `DIR = HIGH` activates `A → B` non-inverting translation)
    - `Pin 6 (VCCB)` → `VBUS_LED` (matches PDF `6 = VCCB`)
  - PCB Chirality (`parts.sqlite`, standard Y-up top view): `Pin 1 (+1.351, -0.95)` → `2 (+1.351, 0)` → `3 (+1.351, +0.95)` → `4 (-1.349, +0.95)` → `5 (-1.349, 0)` → `6 (-1.349, -0.95)` = **Counter-Clockwise (CCW)**, matching TI DBV SOT-23-6 top view 100%.
  - Pad dimensions (`parts.sqlite`): `1.100 × 0.599 mm` (`0.95 mm` pitch); narrow dimension `0.599 mm >= 0.40 mm` (`POWER_3V3` minWidth).
- **2-Pin Child Components & Zero `NT*` Check**:
  - `N_C0601` (`C14663`, `3V3–GND`), `N_C0602` (`C14663`, `VBUS_LED–GND`), `C0603` (`C15850`, `VBUS_LED–GND`), `R0601` (`C25804`, `ADX_P03_LED_DATA–GND`), `R0603` (`C25804`, `LED_DIN_5V_RAW–GND`), `R0602` (`C22808`, `LED_DIN_5V_RAW–LED_DIN_5V`).
  - `NT*` count on `S06` = **`0`**.

### P2-02: Electrical Stress, `I_off` Isolation, Logic Levels & Timing — **`PASS`**
- **Supply Voltage & AMR Margins (`C7843_SN74LVC1T45DBVR.pdf` p.3–4)**:
  - `VCCA = 3V3`: `3.17–3.44 V` (`TPS54202` worst-case) ∈ `[1.65, 5.5] V` rec op; **`+3.06 V` margin** to `6.5 V` AMR.
  - `VCCB = VBUS_LED` (from `S16` `TPS7B6950`): spans `3.63 V` (worst-case `VBUS = 4.5 V` full-white dropout) to **`5.15 V`** (`5.0 V + 3%` max regulated at `VBUS = 5.5 V` or `19.9 V` surge) ∈ `[1.65, 5.5] V` rec op; **`+0.35 V` margin to `5.5 V` rec op** and **`+1.35 V` margin to `6.5 V` AMR**.
- **Partial-Power-Down (`I_off`) & Multi-Domain Power Sequencing (SCES515I p.1, p.5)**:
  - `I_off <= ±2 µA` (`-40..+85°C`) on both A and B ports when either rail is `0 V`; `V_CC` isolation places both ports in Hi-Z (`I_OZ <= ±2 µA`). Zero back-feeding between `CORE-U 3V3`, `Card 3V3`, and `VBUS_LED` regardless of power-up/down sequence or `TPS54202` `5 ms` soft-start delay.
- **Pull-Down Resistors (`R0601`, `R0603` — `0603WAF1002T5E` `C25804`, p.4–5)**:
  - `R0601 = 10 kΩ ±1%` on `ADX_P03_LED_DATA`: satisfies `ADX-BUS-SPEC-v5.0` §4.3.2 mandatory Card-side PD (`10–100 kΩ`) on `P03` and TI SCES515I p.4 footnote 3 (no floating CMOS inputs). Max dissipation at `3.45 V`: `1.19 mW` (`1.2%` of `100 mW` rating).
  - `R0603 = 10 kΩ ±1%` on `LED_DIN_5V_RAW` (placed **upstream** of `R0602` so it creates zero resistive divider loss on `LED_DIN_5V` during active drive): clamps `LED_DIN_5V` to `<= 2 µA × 10 kΩ = 20 mV` (`<< V_IL_min = 1.09 V`) while `U0601.B` is Hi-Z during Buck startup, ensuring deterministic `RESET/OFF` state at `LED0701.DI`. Max dissipation at `5.15 V`: `2.65 mW` (`2.7%` of `100 mW`).
- **Series Damping Resistor (`R0602` — `0603WAF1500T5E` `C22808`, `150 Ω ±1%`) & Timing vs `XL-5050RGBC-2812B`**:
  - Short-circuit current limit at `VCCB = 5.15 V`: `5.15 V / 150 Ω = 34.3 mA` (`~29.9 mA` including `U0601` `~22 Ω` output impedance), strictly below `U0601` `±50 mA` AMR (`I_O`, p.3) and `±32 mA` rec op (`4.5–5.5 V`, p.4). Normal dynamic dissipation `< 0.3 mW` (`< 0.3%` of `100 mW`).
  - Signal integrity & timing (`C7843` p.7, `C2843785` p.7):
    - `U0601` `A → B` propagation delay (`3.3V→5V`): `t_PLH = 0.7–4.4 ns`, `t_PHL = 0.7–4.0 ns` (max pulse-width distortion `<= 3.7 ns`).
    - RC time constant (`R0602 = 150 Ω` × `C_in ≈ 15 pF`): `τ = 2.25 ns` (including `22 Ω` driver + `20 pF` total load: `τ = 3.44 ns`, `t_r(10–90%) = 7.6 ns`). Compared against `XL-5050` `T0H = 200–350 ns` (table) / `200–410 ns` (Note a) and `T1H = 550–1200 ns` / `640–1000 ns` (`ATtiny1616` 10 MHz: `300 ns` / `700 ns`), total edge/skew budget (`< 12 ns`) consumes `< 8%` of timing margin.
- **Logic Threshold Compatibility Across All `VBUS_LED` Corners (`3.63 V`–`5.15 V`)**:
  - Input side (`VCCA = 3.3 V ± 4.2%`): `U0601` `V_IH <= 2.0 V`, `V_IL >= 0.8 V` (p.4) vs `ADX-BUS` `V_OH >= 2.4 V` (`+0.4 V` min margin), `V_OL <= 0.4 V` (`+0.4 V` min margin).
  - Output side (`VCCB = VBUS_LED` shared with `LED0701.VDD`): `U0601` `V_OH(B) >= VBUS_LED - 0.10 V` (`~VBUS_LED - 0.01 V` at `0.5 mA`), `V_OL(B) <= 0.10 V` (p.5) vs `XL-5050` `V_IH = 0.7 × VDD`, `V_IL = 0.3 × VDD` (`C2843785` p.5):
    - At `VBUS_LED = 3.63 V`: `V_OH >= 3.53 V` vs `V_IH = 2.54 V` (**`+0.99 V` margin**); `V_OL <= 0.10 V` vs `V_IL = 1.09 V` (**`+0.99 V` margin**).
    - At `VBUS_LED = 5.15 V`: `V_OH >= 5.05 V` vs `V_IH = 3.60 V` (**`+1.45 V` margin**); `V_OL <= 0.10 V` vs `V_IL = 1.55 V` (**`+1.45 V` margin**).

### P2-03: Micro-Gate Artifacts & Integrity — **`PASS`**
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 6`, `actualNetCount: 6`, `errors: []`.
- `drc.json`: `0` errors, `0` floating pins. The single `SHOWDANDLING` warning (`$1N13`) corresponds to `LED_DIN_5V` (only `R0602.2` + `PORT:P_LED_DIN_5V` on this standalone sheet) — expected and resolves at Phase 3 integration.
- `bom.csv`: `7` parts across `5` BOM lines (`C0603`, `N_C0601/02`, `R0601/03`, `R0602`, `U0601`), **`0` `NT*` leaks**, 100% consistent with `sheet.json` and `parts.sqlite`.
- R9 SHA-256 freshness: Live SHA-256 (`4bd9c73f37e9fc9d4492c7cfd650cb927c4a59641e93f0995bd261c7329c769a`) matches `project_ref.json` (`[FRESH]`).

### P2-04: Visual & Schematic Quality (`schematic.png`) — **`PASS`**
- Clean left-to-right signal flow (`ADX_P03_LED_DATA → U0601 → R0602 → LED_DIN_5V`), clear `VBUS_LED` `IN` port at top feeding `U0601.6`, `N_C0602`, and `C0603`, unobstructed bottom note, zero missing labels.
- *(Minor editorial `NOTE` only: `R0602`'s `±100ppm/℃` text slightly touches the green wire at `R0602.1`, `LED_DIN_5V_RAW` label touches the junction dot above `R0603`, and the title block wraps `S06_LVL_SN74LVC1T45` across two lines — all text remains 100% legible.)*

### P2-05: Architecture & Naming Contract — **`PASS`**
- 3M Parent compliant (`U0601`, 6P >= 3; 6× 2-pin passives; `0` `NT*`).
- `pbp_naming_convention` v1.0 100% compliant (`U0601`, `N_C0601`, `N_C0602`, `C0603`, `R0601`, `R0602`, `R0603`).
- NetPorts (`ADX_P03_LED_DATA` IN, `VBUS_LED` IN, `LED_DIN_5V` OUT) match `architecture_contract.md` §5 100%.
- `One Net, One Rule`: `VBUS_LED` (`POWER_3V3` min `0.40 mm`) pad widths: `U0601` `0.599 mm`, `N_C0602` `0.800 mm`, `C0603` `1.349 mm` — all `>= 0.40 mm`.

### P2-06: Thermal, Derating & Environmental — **`PASS`**
- `U0601` (`C7843` p.3–4, p.15): `-40°C ~ +85°C`, `θ_JA = 165 °C/W` (DBV), static `I_CCA + I_CCB <= 4 µA` (`P_D < 1 mW` dynamic → `ΔT_J < 0.2°C`).
- `N_C0601 / N_C0602` (`C14663` p.2–5): `50 V X7R` (`-55..+125°C`), `6.9%` (`3V3`) / `10.3%` (`VBUS_LED`) voltage stress.
- `C0603` (`C15850` p.5): `25 V X5R` (`-55..+85°C`), `20.6%` stress at `5.15 V`.
- `R0601 / R0602 / R0603` (`C25804/C22808` p.4–5): `75 V`, `100 mW` (`@ 70°C`), `-55..+155°C`, `< 3%` power stress.

### P2-07: Downstream Handoffs (G3–G9) — **`PASS`**
1. **Decoupling Proximity**: Place `N_C0601` (`100 nF`) within `1–3 mm` of `U0601.1 (VCCA)` and `N_C0602` (`100 nF`) within `1–3 mm` of `U0601.6 (VCCB)`.
2. **Source Termination Placement**: Place `R0602` (`150 Ω`) close to `U0601.4 (B)` and keep `LED_DIN_5V` short and well-referenced to L2 GND toward `LED0701.4 (DIN)`.
3. **LDO Output Cap Accounting**: `C0603` (`10 µF 25 V X5R`) + `N_C0602` (`100 nF`) sit on `VBUS_LED` and contribute to `U1601` (`TPS7B6950`) total load capacitance (`20.4 µF` nom / `~12.4–14.4 µF` eff ⊂ `[2.2, 100] µF`).
4. **MSL & Mechanical**: `SN74LVC1T45DBVR` is **MSL Level 1 (`260°C` unlimited floor life, Marking `CT15/CT1F/CT1R`)** per SCES515I p.15. `C0603` max physical height is `1.45 mm` (vs 3D model `1.3 mm`).

---

## 3. Verification Calculations Summary
- **Input/Output Logic Margins**:
  - `A` input (`3.3 V`): `V_OH(2.4 V) - V_IH(2.0 V) = +0.40 V`, `V_IL(0.8 V) - V_OL(0.4 V) = +0.40 V`.
  - `B` output (`3.63 V .. 5.15 V`): `V_OH - 0.7·VBUS_LED = +0.99 V .. +1.45 V`; `0.3·VBUS_LED - V_OL = +0.99 V .. +1.45 V`.
- **Hi-Z Startup Floor**: `V(LED_DIN_5V) <= I_off(2 µA) × R0603(10 kΩ) = 20 mV` (`<< 1.09 V` `V_IL_min`).
- **Damping & Fault**: `I_short(5.15 V) = 5.15 / 150 = 34.3 mA` (`~29.9 mA` w/ `22 Ω` `R_out` `< 50 mA` AMR); `τ(150 Ω × 15 pF) = 2.25 ns` (`t_r(10–90%, 172 Ω × 20 pF) = 7.6 ns << 200 ns` `T0H_min`).
- **Resistor Power**: `P(R0601) = 3.45²/10k = 1.19 mW`; `P(R0603) = 5.15²/10k = 2.65 mW` (`< 3%` of `100 mW`).

---

## 4. Independent Audit Sign-Off Declaration
- **Counts**: `FAIL: 0` | `WARN: 0` | `PASS: 7`
- **Overall Verdict**: **`PASS`**
- **Gate 2 Status**: **`CLEARED`**
- **Sign-Off**: Independently audited from primary `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `project_ref.json`, `schematic.png`, `parts.sqlite`, and original manufacturer PDF datasheets on disk. Zero defects found.
