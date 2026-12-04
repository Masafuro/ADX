# Independent PDF Audit — `S21_RLY_ACDC` (`#23 Tier B`)

- **Auditor**: Read-Only `research` subagent (`7d011672-89cf-48c2-a737-d2b3da6cc471`)
- **Date**: 2026-12-04
- **Parent**: `K2101` `G6KU-2F-Y-TR DC5` (`C2153173`)
- **Primary PDFs**: `C2153173_G6KU-2F-Y-TR_DC5.pdf` (Omron Cat. K106-E1-11), `C106243_CC0805KKX7R0BB104.pdf` (YAGEO X7R V.26), `C81276_2.54-1_1PPin.pdf` (BOOMELE)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- **Relay Pinout & Function (Omron PDF p.3, p.7 `G6KU-2F-Y` TOP VIEW)**: Verified 1:1 — Coil `1/8` -> `RLY4_COIL_P/N`; Pole A (CH1) `3=COM` (`CH1_OHM_INJ`), `2=NC(RESET)` (`CH1_ACDC_OUT`), `4=NO(SET)` (`C2101`); Pole B (CH2) `6=COM` (`CH2_INPUT_RAW`), `7=NC(RESET)` (`CH2_ACDC_OUT`), `5=NO(SET)` (`C2102`). **PASS**
- **AC-Coupling Capacitors (`C2101`/`C2102` `C106243`)**: `100nF 100V X7R` (`60% Ur` @ ±60V, `1.59 Hz` HPF). **PASS**
- **Banana Pads (`J2101`/`J2102` `C81276`)**: `3A`, `550V AC/min` withstand. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `9/9` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` port notices only). **PASS**
- `bom.csv`: `5/5` real components exact, `0` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: `J2101`/`J2102` metadata crosses pin wires (no short).
- **WARN-2**: `CH1_AC_NODE` label grazes `K2101` pins 4/5 outline.
