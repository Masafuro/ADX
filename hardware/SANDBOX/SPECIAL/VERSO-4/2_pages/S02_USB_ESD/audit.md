# Independent PDF Audit — `S02_USB_ESD` (`#40 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `U0201` `USBLC6-2SC6` (`C2827654`)
- **Primary PDF**: `C2827654_USBLC6-2SC6.pdf` (TECH PUBLIC, p.1–4)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- **Isolation Domain (`GND_OTG` HOST ONLY)**: Strictly zero `GND_ISO` connections! **PASS**
- **SOT-23-6 Flow-Through Pinout (PDF p.1)**: `Pin 1 -> Pin 6` (`I/O1` flow-through `DP`), `Pin 3 -> Pin 4` (`I/O2` flow-through `DM`), `Pin 2 = GND_OTG`, `Pin 5 = 5V_OTG_RAW` (`N_C0201` `100nF`). `C_J = 0.35pF typ`, `±30kV` ESD. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `6/6` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` port notices only). **PASS**
- `bom.csv`: `2/2` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1**: `USB_OTG_DP` horizontal wire visually crosses `N_C0201` GND stub (verified unshorted in `netlist.json`).
- **WARN-2**: TECH PUBLIC `USBLC6-2SC6` (`C2827654`) is pin-for-pin flow-through compatible with ST `USBLC6-2SC6`.
