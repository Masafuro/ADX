# Independent PDF Audit — `S04_USB_ISOLATOR` (`#02 Tier S`, Rev `v1.2`)

- **Auditor**: Read-Only `research` subagent (`126cde0d-6f87-421f-9614-0f50fde5b9bd`)
- **Date**: 2026-12-04
- **Parent**: `U0401` `ADUM3160BRWZ-RL` (`C284149`)
- **Primary PDFs**: `C284149_ADUM3160BRWZ-RL.pdf` (Rev. C), `C4198_0603WAF240JT5E.pdf`
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- `U0401` (`ADUM3160BRWZ-RL`, PDF p.7 Fig 3/Table 9, p.8 Table 10, p.10 Fig 5):
  - Side 1 (`GND_OTG`): `VBUS1` (Pin 1) = `5V_OTG_LIM` (`N_C0401` 100nF + `N_C0402` 10uF), `GND1` (Pins 2 & 8) -> `GND_OTG`, `VDD1` (Pin 3) = internal 3.3V LDO out (`N_C0403` 100nF + `N_C0404` 10uF), `PDEN` (Pin 4) = `SPU` (Pin 5) = `VDD1` (Full-Speed 12Mbps), `UD-/UD+` (Pins 6/7) via 24Ω ±1% (`R0401`/`R0402`, `C4198`). **PASS**
  - Side 2 (`GND_ISO`): `VBUS2` (Pin 16) = `VDD2` (Pin 14) = `SPD` (Pin 13) = `PIN` (Pin 12) = `3V3_DIG` (`N_C0405` 100nF + `N_C0406` 10uF, 3.3V bypass mode per Fig 5), `GND2` (Pins 9 & 15) -> `GND_ISO`, `DD-/DD+` (Pins 11/10) via 24Ω ±1% (`R0403`/`R0404`, `C4198`). **PASS**
- Isolation Barrier: Zero net overlap between `GND_OTG` (Side 1) and `GND_ISO` (Side 2); wide-body `SOIC-16_L10.3-W7.5-P1.27-LS10.3-BL` footprint exact. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `13/13` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` single-pin port dangling notices only). **PASS**
- `bom.csv`: `11/11` real components exact, `0` non-BOM leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- Bottom `GND_OTG` flag vs red `ISOLATION BARRIER` note overlap from prior revision is resolved.
- **WARN-1**: `R0402` (`x=290, y=405`) property block overlaps `N_C0404` (`x=320, y=380`), and `USB_ISO_UDP` wire (`y=405`) crosses `N_C0404`/`N_C0403` leads with its net label overlapping `N_C0403` (electrically verified clean in `netlist_verify.json`, no junction dot).
- **WARN-2**: `R0401` bottom text (`Extended Part`) touches `R0402` designator.
- **WARN-3**: `R0403` bottom text (`Extended Part`) touches `R0404` designator.
- **WARN-4**: Net label `USB_ISO_VDD1` overlaps `U0401` Pin 2 (`GND1`) / Pin 3 (`VDD1`) text.
