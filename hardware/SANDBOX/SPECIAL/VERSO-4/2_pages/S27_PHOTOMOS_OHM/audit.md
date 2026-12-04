# Independent PDF Audit — `S27_PHOTOMOS_OHM` (`#27 Tier B`, Rev v1.2)

- **Auditor**: Read-Only `research` subagent (`831a9f06-4c9d-44a3-b4be-a169174044a5`)
- **Date**: 2026-12-04
- **Parent**: `U2701` `AQY210SX` (`C126989`)
- **Primary PDFs**: `C126989_AQY210SX.pdf` (Panasonic GU SOP-4 1a), `C5947_74HC595D_118.pdf`, `C95204_RT0603BRD0710KL.pdf`, `C22962_0603WAF2200T5E.pdf`
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`) — Prior `FAIL-1` (`60 V` load voltage violation) completely resolved via Panasonic `350 V` `AQY210SX`.

## (A) Electrical & Original PDF Verification
- **Prior `FAIL-1` Resolved (`U2701` Load Voltage Margin — `C126989_AQY210SX.pdf` p.1–2)**:
  - `U2701` upgraded to Panasonic `AQY210SX` (`C126989`, SOP-4 1 Form A PhotoMOS): **`Load Voltage VL = 350 V AC/DC`**, `120 mA`, `1500 V AC` isolation, `<= 1 µA` off-state leakage.
  - Worst-case OFF voltage across pins 4–3 at `-60.0 V DC` input (`62.5 V DC`) -> **`5.60×` margin** (`17.9%` of `350 V`). **PASS**
- **SOP-4 Pinout & LED Drive (`C126989_AQY210SX.pdf` p.1–3)**:
  - `Pin 1=Anode`, `Pin 2=Cathode (GND_ISO)`, `Pins 3/4=MOS` (`CH1_OHM_INJ` / `OHM_MOS_IN`).
  - `R2701 = 220 Ω` drives `IF_typ ≈ 7.6 mA` / `IF_wc ≈ 5.7 mA` (`>= 1.6×` above `IF_on(max) = 3.0 mA`); `Ron = 17 Ω typ` (`0.17%` of `10.0 kΩ`, FW-calibrated). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `6/6` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` off-sheet port notices only). **PASS**
- `bom.csv`: `3/3` real components exact (`U2701 = AQY210SX / C126989`), `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1..3**: Minor label proximity on `R2701`/`R2702` metadata and title block wrapping.
- **WARN-4 (Engineering Note)**: `AQY210SX` off-state `C_out = 45 pF` typ in series with `10.0 kΩ` (`f_c ≈ 354 kHz`) on `CH1_OHM_INJ`; verify `10×` probe compensation on bring-up (negligible for `50 Ω` sources).
