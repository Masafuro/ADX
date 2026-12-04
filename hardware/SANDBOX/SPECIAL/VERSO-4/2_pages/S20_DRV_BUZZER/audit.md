# Independent PDF Audit — `S20_DRV_BUZZER` (`#39 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `Q2001` `AO3400A` (`C20917`) + Child `BZ2001` `PKLCS1212E4001-R1` (`C113159`)
- **Primary PDFs**: `C20917_AO3400A.pdf` (AOS Rev 3), `C113159_PKLCS1212E4001-R1.pdf` (Murata JGB40-1584B)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- **`Q2001` `AO3400A` Pinout**: `1(G)=BUZ_GATE` (`R2001 220Ω` + `R2002 100kΩ PD`), `2(S)=GND_ISO`, `3(D)=BUZ_DRAIN`. Saturates cleanly at `3.3V` (`R_DS(ON) < 48mΩ`). **PASS**
- **`BZ2001` Piezo Transducer**: Confirmed **passive 2-pin capacitive piezo sounder** (NO magnetic coil, NO flyback diode needed); parallel `R2003 = 1kΩ` cleanly discharges piezo on PWM OFF and damps mechanical shock surges (Murata PDF p.10 §12-2). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `5/5` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`1` port notice only). **PASS**
- `bom.csv`: `5/5` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1**: `BUZ_DRAIN` label overlaps vertical wire/Pin 2 of `BZ2001`.
- **WARN-2**: FW MUST keep `BUZZER_PWM = LOW` when idle (zero-DC rule, Murata PDF p.10 §12-3).
- **WARN-3**: Murata PDF guarantees `75 dB min` @ `3Vp-p` (`R2003` adds `~1.65mA` avg @ 50% duty).
- **WARN-4 (DFM)**: `PKLCS1212E4001-R1` is unsealed — no-clean flux only, do NOT board-wash.
