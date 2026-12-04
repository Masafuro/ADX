# Independent PDF Audit — `S41_LA_ESD_LO` (`#41 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `U4101` `SRV05-4` (`C558418`)
- **Primary PDF**: `C558418_SRV05-4.pdf` (TECH PUBLIC, p.1–4)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- **SOT-23-6 Pinout (PDF p.1)**: `Pin 2 = GND_ISO`, `Pin 5 = 3V3_DIG` (`N_C4101` `100nF`), `Pins 1/6/3/4 = LA_EXT_D0..D3`; `C_J = 0.3pF typ / <=0.8pF max` (100MSPS safe). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `6/6` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` port notices only). **PASS**
- `bom.csv`: `2/2` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1**: `F_GND_C1` label overlaps `LA_EXT_D1` wire (verified unshorted).
- **WARN-2**: `5.0V` logic targets clamp softly to `~4.0V` into `3V3_DIG` (`~4.5mA/ch` limited by `S39` `220Ω`, still valid HIGH for `SN74LVC8T245`).
