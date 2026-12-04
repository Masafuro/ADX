# Independent PDF Audit — `S37_AWG_AMP` (`#11 Tier A`, Rev v1.2)

- **Auditor**: Read-Only `research` subagent (`70b08dc6-855c-4b14-b088-1680a3f28242`)
- **Date**: 2026-12-04
- **Parent**: `U3701` `LMH6643MAX/NOPB` (`C44880`)
- **Primary PDFs**: `C44880_LMH6643MAX_NOPB.pdf` (TI SNOS966Q, Rev Sept 2014), `C122970_RT0603BRD07100RL.pdf` (YAGEO RT V.16, May 2025)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`) — Prior `FAIL-1` (ChB CMVR violation) completely resolved.

## (A) Electrical & Original PDF Verification
- **Pinout 1-to-1 (`C44880_LMH6643MAX_NOPB.pdf` p.4 Sec 6, `LMH6643` SOIC-8 `D08A` Top View)**:
  `1=OUTA (AWG_STG1_OUT)`, `2=-INA (AWG_INA_N)`, `3=+INA (AWG_INA_P)`, `4=V- (NEG_4V0_ANA)`, `5=+INB (GND_ISO)`, `6=-INB (AWG_INB_N)`, `7=OUTB (AWG_BUF_OUT)`, `8=V+ (POS_4V0_ANA)`. **PASS**
- **Supply & Decoupling (PDF p.5 Sec 7.1 & 7.3)**: `±4.0V_ANA` (`VS = 8.0 V`) is strictly within Recommended Operating Conditions (`2.7–12.8 V`) and Abs Max (`13.5 V`). Dual-tier bypass `N_C3701`/`N_C3703` (`100 nF 50V X7R`, `C14663`) + `C3702`/`C3704` (`1 µF 50V X7R`, `C28323`) on both rails to `GND_ISO`. **PASS**
- **CMVR & Output Swing Compliance (Prior `FAIL-1` Resolved — PDF p.10–11 `±5V` Table)**:
  - Guaranteed over-temp (`-40°C..+85°C`) CMVR (`CMRR ≥ 50 dB`): `[V- - 0.1 V, V+ - 1.4 V]` = **`[-4.10 V, +2.60 V]`** on nominal `±4.00 V_ANA`.
  - **ChA (`G = +1` Diff-to-SE, `R3701–R3704 = 3.0 kΩ 0.1%`, `C136963`)**: Loaded differential gain `3.0k / 3.1k = 0.9677`; ChA `V_CM` spans `0.00 V` to `+0.484 V` (`+2.12 V` margin below guaranteed `+2.60 V`), `AWG_STG1_OUT` swings `±0.953 V`. **PASS**
  - **ChB (INVERTING `G = -3.0`, `+INB = GND_ISO`, `R3706 = 1.0 kΩ 0.1% C110776`, `R3707 = 3.0 kΩ 0.1% C136963`)**: `V_CM(ChB)` locked at **`0.000 V`** (dead-center of CMVR). Output `AWG_BUF_OUT` swings `±2.859 V` (`5.72 Vpp` open-circuit, `2.86 Vpp` into `50 Ω`), strictly inside guaranteed RRO swing (`±3.65 V` min / `±3.80 V` typ at `RL = 150 Ω`, PDF p.11). **PASS**
- **50 Ω Termination & Continuous DC Short Safety (`R3705 || R3708 = 2× 100 Ω 0.1% C122970`)**:
  - Equivalent output impedance = `50.0 Ω ±0.1%`. Normal `50 Ω` load dissipation = `20.4 mW` per resistor (`40.9 mW` total).
  - Continuous DC short of `AWG_OUT_NODE` to `GND_ISO` at `|V_OUTB| = 2.859 V`: `I_short = 57.2 mA`; power per resistor = `81.7 mW` each (`163.4 mW` total), within `100 mW` each (`200 mW` total) rating at `TA ≤ 70°C`. **PASS** (see `WARN-1`).

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `11/11` nets exact. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`2` single-pin port notices). **PASS**
- `bom.csv`: `13/13` real components exact, `0` leaks. **PASS**

## (C) Engineering & Visual Observations (Non-Fatal)
- **WARN-1 (Actual RT0603 Rating Is `200 mW` Total, Not `250 mW`)**: Per `C122970_RT0603BRD07100RL.pdf` (p.5 Table 2), `RT0603` is rated `1/10 W` (`100 mW`) each -> `200 mW` combined (notes say `250 mW`). Still safe under continuous DC short (`163.4 mW < 200 mW` at `≤70°C`).
- **WARN-2 (Inverting Polarity & `-3.2%` Gain Factor)**: Overall gain `-2.903 × (V_P - V_N)` (invert in AWG FW LUT).
- **WARN-3**: Vertical `AWG_STG1_OUT` wire at `x=585` passes visually through right edge of `U3701` symbol box (electrically clean, zero shorts).
- **WARN-4**: Minor text collisions on `R3708`/`R3705`, `F_GND_CP2`/`R3707`, `AWG_STG1_OUT`/`OUTA`, and `C3704`/`N_C3703` GND flags.
