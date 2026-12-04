# Independent PDF Audit — `S15_SR2_SYS_CTRL` (`#29 Tier B`, Rev v1.2)

- **Auditor**: Read-Only `research` subagent (`831a9f06-4c9d-44a3-b4be-a169174044a5`)
- **Date**: 2026-12-04
- **Parent**: `U1501` `74HC595D,118` (`C5947`)
- **Primary PDFs**: `C5947_74HC595D_118.pdf` (Nexperia Rev. 12), `C1509022_MS9708.pdf`, `C1509021_MS9280.pdf`, `C25804_0603WAF1002T5E.pdf`, `C12624_KT-0603G.pdf`
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`) — Prior `FAIL-1` (`100 kΩ` weak boot pull-ups on `DAC_SLEEP`/`ADC_PWDN`) completely resolved with `10 kΩ 1%` (`C25804`).

## (A) Electrical & Original PDF Verification
- **SO-16 Pinout 1-to-1 & `LED1501` Polarity**: All 16 pins exact (`Pin 9 Q7S` NC); `LED1501` (`KT-0603G` `C12624`) `Pin 2(A)` -> `PWR_LED_A`, `Pin 1(K)` -> `GND_ISO` (forward-biased). **PASS**
- **Prior `FAIL-1` Resolved (`R1503` & `R1504` Upgraded to `10 kΩ 1%` `C25804` — Zero New BOM Parts)**:
  - Even under conservative `55 µA` combined leakage/internal-PD current during boot Hi-Z, `V(DAC_SLEEP)` and `V(ADC_PWDN)` remain `>= 2.74 V` (`> 2.1 V` `MS9708` and `> 2.4 V` `MS9280` `VIH(min)`), guaranteeing boot sleep/standby for low OTG inrush; active sink load is only `0.33 mA` each. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `15/15` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`9` off-sheet port notices only). **PASS**
- `bom.csv`: `7/7` real components exact (`R1503,R1504` = `10 kΩ` `C25804`), `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- Prior `R1501`/`LED1501` overlap resolved cleanly.
- **WARN-1..3**: Minor text proximity on `PWR_LED_A` and `F_3V3_DAC_PU`/`ADC_PU`; confirm `KT-0603G` cathode mark in JLCPCB 3D/CPL preview.
