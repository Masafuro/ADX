# Independent PDF Audit — `S09_VREF_2V5` (`#13 Tier A`)

- **Auditor**: Read-Only `research` subagent (`409097b3-d430-46eb-b6c6-25aa6ee67037`)
- **Date**: 2026-12-04
- **Parent**: `U0901` `REF5025AIDGKR` (`C2156492`, VSSOP-8 DGK, ±0.1%, 8 ppm/°C max)
- **Primary PDF**: `C2156492_REF5025AIDGKR.pdf` (TI ZHCSKU6J / SBOS410, Rev July 2022)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`)

## (A) Electrical & Original PDF Verification
- VSSOP-8 (`DGK`) pinout (PDF p.3 Table 6-1) 1-to-1 exact: `Pin 1=DNC (open)`, `Pin 2=VIN (5V_ISO)`, `Pin 3=TEMP (open)`, `Pin 4=GND (GND_ISO)`, `Pin 5=TRIM/NR (VREF_NR)`, `Pin 6=VOUT (2V5_REF)`, `Pin 7=NC (open)`, `Pin 8=DNC (open)`. **PASS**
- Supply & Headroom (PDF p.4 Sec 7.3, p.18 Sec 9.4.1): `VIN = 5V_ISO (5.0V)` well within `VOUT+0.2V (2.7V)` to `18V` recommended range; input bypass `N_C0901 (1µF)` + `N_C0902 (100nF)` = `1.1µF` inside recommended `1µF–10µF`. **PASS**
- Output & Noise-Reduction Capacitors (PDF p.16 Fig 9-2, p.18 Sec 9.4.1, p.21 Sec 12.1):
  - `VOUT`: `N_C0903 (1µF)` + `C0904 (10µF)` = `11µF` (within mandatory `1µF–50µF`; MLCC `ESR << 1.5Ω` stability limit).
  - `TRIM/NR`: `N_C0905 (1µF)` to `GND_ISO` forms 10–20Hz LPF halving output noise. **PASS**
- **CRITICAL CROSS-SHEET INVARIANT**: Verified across all `sheet.json` files that `2V5_REF` connects ONLY to `S10_OPA_REF_OHM` and NEVER to `S33_DMM_ADS131M04`. **PASS**
- **WARN-1 (Optional ESR Damping Resistor)**: PDF p.18 Sec 9.4.1, p.19 Sec 10.2.1.2, and p.21 Sec 12.1 note that pure low-ESR MLCC on `VOUT` is stable (`ESR <= 1.5Ω`) and a series resistor is explicitly optional, but `1Ω–1.5Ω` ESR is recommended to suppress HF gain peaking for optimal noise floor.
- **WARN-2 (`sheet.json` Voltage Label vs BOM)**: `N_C0901`, `N_C0903`, `N_C0905` labels state `1uF 25V` while BOM `C28323` (`CL21B105KBFNNNE`) is `50V` rated (higher margin, safe).

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `4/4` nets. **PASS**
- `drc.json`: `strictPass == true`, `verbose == []` (`0` errors, `0` warnings). **PASS**
- `bom.csv`: `6/6` real components exact, `0` `NT*`/`ADX_RED_` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-3**: Schematic is very clean; minor proximity only where `N_C0905` designator kisses `F_GND_C3` `GND_ISO` text and `VREF_NR` label touches the vertical drop wire.
