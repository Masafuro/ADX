# Independent PDF Audit — `S05_ISO_DCDC_2W` (`#01 Tier S`)

- **Auditor**: Read-Only `research` subagent (`60d64ec8-e66d-4466-971c-0209d8a1f4d9`)
- **Date**: 2026-12-04
- **Parent**: `PS0501` `F0505S-2WR3` (`C7465184`)
- **Primary PDFs**: `C7465184_F0505S-2WR3.pdf`, `C66198_MMSZ5231BT1G.pdf`
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- `PS0501` (`F0505S-2WR3`, EVISUN, PDF p.5 Single Output): Pin 1 (`VIN`) -> `5V_OTG_LIM` (`Cin = 4.7uF + 100nF`), Pin 2 (`GND`) -> `GND_OTG`, Pin 5 (`0V`) -> `GND_ISO`, Pin 7 (`+VO`) -> `5V_ISO_RAW` (`Cout = 10uF + 100nF`, post-FB `C0505 = 10uF`, total `20.1uF << 2400uF` max). **PASS**
- Isolation Barrier: Zero electrical connection between `GND_OTG` and `GND_ISO` across all 5 nets. **PASS**
- Zener `D0501` (`MMSZ5231BT1G`, PDF p.1/p.7): Pin 1 (`K`) -> `5V_ISO_RAW`, Pin 2 (`A`) -> `GND_ISO`. Correct reverse-biased 5.1V overvoltage clamp. **PASS**
- Ferrite Bead `FB0501` (`PZ1608U221-1R4TF`, 1.4A >> 400mA). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `5/5` nets. **PASS**
- `drc.json`: `strictPass == true`, `0` errors / `0` warnings. **PASS**
- `bom.csv`: `8/8` real components exact, `0` `NT*` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: Net label `5V_ISO_RAW` overlaps `PS0501` Pin 5/7 text.
- **WARN-2**: `FB0501` property text touches horizontal wire.
