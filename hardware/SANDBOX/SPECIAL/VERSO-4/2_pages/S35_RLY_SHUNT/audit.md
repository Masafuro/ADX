# Independent PDF Audit — `S35_RLY_SHUNT` (`#07 Tier S`)

- **Auditor**: Read-Only `research` subagent (`770f6433-bc82-446c-a493-f32470918a64`)
- **Date**: 2026-12-04
- **Parent**: `K3501` `G6KU-2F-Y-TR DC5` (`C2153173`)
- **Primary PDF**: `C2153173_G6KU-2F-Y-TR_DC5.pdf` (Omron Cat. K106-E1-11)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- Omron PDF p7 (`G6KU-2F-Y` TOP VIEW) verified 1:1: Coil `1/8` -> `RLY5_COIL_P/N`, COM `3/6` paralleled -> `I_SHUNT_MID` (4A carry), NC @ RESET `2/7` -> `GND_ISO` (safe default 50mΩ bypass), NO `4/5` intentional NC (0nA open isolation in 10Ω µA range). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `4/4` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (2 port dangling notices only). **PASS**
- `bom.csv`: `1/1` real component exact, `0` `NT*` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1..2**: `F_GND_NC_B` label touches `RLY5_COIL_N` wire (no short); `K3501` MPN touches junction dot.
