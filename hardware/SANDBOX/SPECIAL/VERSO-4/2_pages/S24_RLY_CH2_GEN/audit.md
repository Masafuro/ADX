# Independent PDF Audit — `S24_RLY_CH2_GEN` (`#26 Tier B`)

- **Auditor**: Read-Only `research` subagent (`7d011672-89cf-48c2-a737-d2b3da6cc471`)
- **Date**: 2026-12-04
- **Parent**: `K2401` `G6KU-2F-Y-TR DC5` (`C2153173`)
- **Primary PDFs**: `C2153173_G6KU-2F-Y-TR_DC5.pdf` (Omron), `C81276_2.54-1_1PPin.pdf` (BOOMELE)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 1`)

## (A) Electrical & Original PDF Verification
- **Relay Pinout & Fail-Safe Default (Omron PDF p.3, p.7)**: Coil `1/8` -> `RLY3_COIL_P/N`; COM `3/6` paralleled -> `J2401.1`; **RESET(NC) `2/7` paralleled -> `CH2_INPUT_RAW`** (fail-safe High-Z scope default, isolating AWG amp from ±60V); **SET(NO) `4/5` paralleled -> `AWG_OUT_NODE`**. **PASS**
- **Banana Pad (`J2401` `C81276`)**: Rated `3A`, `550V AC/min` withstand. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `5/5` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`2` port notices only). **PASS**
- `bom.csv`: `2/2` real components exact, `0` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: `K2401` MPN text touches `AWG_OUT_NODE` junction dot (cosmetic only).
