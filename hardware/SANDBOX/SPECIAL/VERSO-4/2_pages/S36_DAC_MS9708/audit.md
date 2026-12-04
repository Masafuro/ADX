# Independent PDF Audit — `S36_DAC_MS9708` (`#10 Tier S`, Rev `v1.2`)

- **Auditor**: Read-Only `research` subagent (`126cde0d-6f87-421f-9614-0f50fde5b9bd`)
- **Date**: 2026-12-04
- **Parent**: `U3601` `MS9708` (`C1509022`)
- **Primary PDF**: `C1509022_MS9708.pdf` (Relmon V1.0)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`)

## (A) Electrical & Original PDF Verification
- MSB-first `Pin 1=DB7 .. Pin 8=DB0` exact per PDF p.6 diagram & p.14; mandatory `NC` pins `9..14 & 25` ALL grounded (`GND_ISO`) per PDF p.6 (`NC 管脚需接地`). **PASS**
- `REFLO` (Pin 16) = `GND_ISO`, `REFIO` (Pin 17) = `220nF` (`N_C3606` `C21120`, PDF p.7 `0.2µF`), `FS ADJ` (Pin 18) = `3.9kΩ 0.1%` (`R3602` `C728592`, `IOUTFS = 9.85mA` < 12mA 3V rec), `COMP1` (Pin 19) = `100nF -> AVDD` (`N_C3605`), `COMP2` (Pin 23) = `100nF -> ACOM` (`N_C3604`), `AVDD`/`DVDD` (Pins 24/27) = `3V3_ANA` (`100nF+100nF+10uF`), `ACOM`/`DCOM` (Pins 20/26) = `GND_ISO`, `CLOCK` (Pin 28) = `22Ω` (`R3601`), `SLEEP` (Pin 15) = `DAC_SLEEP`. **PASS**
- `IOUTA`/`IOUTB` (Pins 22/21): `100Ω 0.1%` (`R3603`/`R3604`, `0.985V` nom / `1.083V` max @ `VREFIO=1.32V` < `1.25V` compliance) + `1µH`/`82pF C0G` LC LPF (`fc = 17.6 MHz`, `Z0 = 110Ω`). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `21/21` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`10` single-pin port dangling notices only). **PASS**
- `bom.csv`: `15/15` real components exact, `0` non-BOM leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- Mid-right passive/flag stack (`R3601`, `N_C3604`, `N_C3605`, `N_C3606`, `R3602`) is now cleanly spread and clearly legible.
- **WARN-1**: `F_GND_C3` (`GND_ISO` below `C3603`) touches `U3601` top-left border near Pin 1.
- **WARN-2**: Right-side power/GND flags on `U3601` Pins 16–17, 20, and 24–27 have minor label crowding near the IC edge.
- **WARN-3**: `R3602` bottom line (`Extended Part`) slightly touches `F_3V3_COMP1` (`3V3_ANA`) text.
