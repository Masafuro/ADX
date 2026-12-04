# Independent PDF Audit — `S14_SR1_RLY_CTRL` (`#28 Tier B`)

- **Auditor**: Read-Only `research` subagent (`9fc66440-c981-4996-9fd7-dec44cd69d17`)
- **Date**: 2026-12-04
- **Parent**: `U1401` `74HC595D,118` (`C5947`)
- **Primary PDF**: `C5947_74HC595D_118.pdf` (Nexperia Rev. 12)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- **SO-16 Pinout 1-to-1 (`C5947` p.4–5)**: All 16 pins exact; `Q7S (9) -> SR_CHAIN_DATA -> S15 DS (14)`; `R1401 = 10kΩ` PU on `SR_OE_N` guarantees `2.75V > 2.31V VIH` even against worst-case RP2354B `50kΩ` boot PD. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `15/15` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`12` port notices only). **PASS**
- `bom.csv`: `3/3` real components exact, `0` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: `F_GND_C1` visually straddles `RLY1_IN2`/`RLY2_IN1` wires (no electrical short).
- **WARN-2**: `F_MR_HIGH` touches `SPI1_SCK` wire.
