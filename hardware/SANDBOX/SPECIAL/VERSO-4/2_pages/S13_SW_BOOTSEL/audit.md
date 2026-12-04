# Independent PDF Audit — `S13_SW_BOOTSEL` (`#44 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `SW1301` `TS-1187A-B-A-B` (`C318884`)
- **Primary PDF**: `C318884_TS-1187A-B-A-B.pdf` (XKB Industrial Precision, p.1)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`)

## (A) Electrical & Original PDF Verification
- **Tactile Switch Internal Shorting Pairs (PDF p.1)**: `1(A)–2(B)` internally shorted, `3(C)–4(D)` internally shorted; pressing closes `A/B <-> C/D`. Wired `SW1301.1 = BOOTSEL_SW` (`R1301 1kΩ -> BOOTSEL_N`) and `SW1301.3 = GND_ISO`, `Pins 2 & 4 = intentional_nc` — **ZERO permanent-short bug!** Pressed voltage = `0.30V << 0.8V V_IL(max)`. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `3/3` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`2` port notices only). **PASS**
- `bom.csv`: `2/2` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1..2**: `BOOTSEL_SW` label overlaps `SW1301` designator; `R1301` `75V` touches wire.
- **WARN-3 (DFM)**: Keep unrelated copper clear of NC pins `2`/`4` (internally bridged to `1`/`3`).
