# Independent PDF Audit — `S34_HBR_RLY5` (`#06 Tier S`)

- **Auditor**: Read-Only `research` subagent (`770f6433-bc82-446c-a493-f32470918a64`)
- **Date**: 2026-12-04
- **Parent**: `U3401` `DRV8837DSGR` (`C39159`)
- **Primary PDF**: `C39159_DRV8837DSGR.pdf` (TI SLVSBA4C)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`)

## (A) Electrical & Original PDF Verification
- All 9 pins (WSON-8 + EP) verified vs TI PDF p3/p11: `VM=5V_ISO` (`100nF+10µF`), `VCC=nSLEEP=3V3_DIG` (`100nF`), `IN1`/`IN2` with `100kΩ` safe startup pull-downs (Coast/0mA), `OUT1`/`OUT2` -> `RLY5_COIL_P/N`, `GND` + `EP` -> `GND_ISO`. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `7/7` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (2 port dangling notices only). **PASS**
- `bom.csv`: `6/6` real components exact, `0` `NT*` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1..3**: `F_GND_C3` visually straddles `RLY5_IN1/2` (no short), `F_GND_EP`/`R3401` text touch, upstream LCSC symbol typo `nSPLEEP`.
