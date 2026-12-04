# Independent PDF Audit — `S17_HBR_RLY2` (`#31 Tier B`)

- **Auditor**: Read-Only `research` subagent (`9fc66440-c981-4996-9fd7-dec44cd69d17`)
- **Date**: 2026-12-04
- **Parent**: `U1701` `DRV8837DSGR` (`C39159`)
- **Primary PDF**: `C39159_DRV8837DSGR.pdf` (TI SLVSBA4C)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`)

## (A) Electrical & Original PDF Verification
- **WSON-8-EP Pinout 1-to-1 (TI PDF p.3/p.13)**: All 9 pins exact; `VM=5V_ISO` (`100nF+10µF`), `VCC=nSLEEP=3V3_DIG` (`100nF`), `100kΩ` IN1/2 PDs; drives `S23 K2301` (`237Ω/21.1mA`). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `7/7` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`2` port notices only). **PASS**
- `bom.csv`: `6/6` real components exact, `0` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1..3**: `F_GND_EP`/`C1702` minor label proximity; upstream EasyEDA Pin 7 symbol typo `nSPLEEP` (electrically exact).
