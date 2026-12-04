# Independent PDF Audit — `S40_LA_BUF` (`#20 Tier A`)

- **Auditor**: Read-Only `research` subagent (`044a8037-d5df-4a31-80cc-6138d586a6ae`)
- **Date**: 2026-12-04
- **Parent**: `U4001` `SN74LVC8T245PWR` (`C27643`)
- **Primary PDF**: `C27643_SN74LVC8T245PWR.pdf` (TI SCES584A, Revised Aug 2005)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- **TSSOP-24 (`PW`) Pinout 1-to-1 (`C27643_SN74LVC8T245PWR.pdf` p.1 Top View & p.2 Logic Diagram)**:
  - `Pin 1 (VCCA)=3V3_DIG` (`N_C4001` 100nF), `Pin 2 (DIR)=LA_DIR` (`R4001` 100kΩ PD), `Pins 11–13 (GND)=GND_ISO`, `Pin 22 (OE#)=LA_OE_N` (`R4002` 100kΩ PU), `Pins 23–24 (VCCB)=3V3_DIG` (`N_C4002` 100nF). **PASS**
- **Bit Ordering & Inverted B-Side Pin Verification (`A1..A8 <-> B1..B8`, PDF p.1–2)**:
  - `Pin 3(A1)=LA_D0 <-> Pin 21(B1)=LA_EXT_D0` through `Pin 10(A8)=LA_D7 <-> Pin 14(B8)=LA_EXT_D7` — **ZERO bit-reversal!** **PASS**
- **Function Table & Voltage Tolerance (PDF p.2–4)**: Boot default `OE#=H` (Hi-Z) & `DIR=L` (`B -> A`); B-side 5.5V-tolerant with `I_off`. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `20/20` nets exact. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`16` single-pin port dangling notices). **PASS**
- `bom.csv`: `5/5` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1**: `F_GND_DIR` slightly touches `LA_DIR` wire / `P_LA_D0` outline.
- **WARN-2**: `R4001` `75V` overlaps `R4001` body/wire.
- **WARN-3**: `LA_D0..7` and `LA_EXT_D0..7` ports sit tightly at 10-mil pitch (still legible).
- **WARN-4 (Engineering)**: Enable RP2354B internal pull-downs on `LA_D0..7` when `OE#=H` to prevent floating-input CMOS shoot-through (PDF p.2/p.4 Note 3).
