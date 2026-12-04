# Independent PDF Audit — `S32_ADC_CH2` (`#15 Tier A`)

- **Auditor**: Read-Only `research` subagent (`409097b3-d430-46eb-b6c6-25aa6ee67037`)
- **Date**: 2026-12-04
- **Parent**: `U3201` `MS9280` (`C1509021`)
- **Primary PDF**: `C1509021_MS9280.pdf` (Relmon V1.3, 2023.04.17)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- Exact symmetric mirror of audited `S31_ADC_CH1` (`SSOP-28` pinout verified 1-to-1 against PDF p.2–3). **PASS**
- Supplies & Grounds (PDF p.5–6): `AVDD (28)` & `DRVDD (2)` -> `+3V3_ANA` (`2.7V–5.5V`, bypassed with `N_C3201`/`N_C3202` `100nF` + `C3203` `10µF`); `AVSS (1)` & `DRVSS (14)` -> `GND_ISO`. **PASS**
- Internal 2V Ref (PDF p.11 Fig 4, `0.00–2.00V` span): `MODE (23)=3V3_ANA`, `REFSENSE (18)=GND_ISO`, `VREF (26)=REFTS (21)` (`N_C3204` `1µF 50V` + `N_C3205` `100nF`), `REFBS (25)=GND_ISO`. **PASS**
- Reference Decoupling (PDF p.11 Fig 3): `REFTF (22)–REFBF (24)` bridged by `N_C3206` (`10µF`) + `N_C3207` (`100nF`), plus `N_C3208` (`100nF` `REFTF->GND_ISO`) and `N_C3209` (`100nF` `REFBF->GND_ISO`). **PASS**
- Control/Data/CLK: `THREE_STATE (16)=CLAMP (19)=CLAMPIN (20)=GND_ISO`, `STBY (17)=ADC_PWDN`, `CLK (15)` via `R3201` (`22Ω 1%`) from `ADC_CLK`, `D0..D9 (3..12)` -> `ADC2_D0..ADC2_D9`, `AIN (27)=CH2_ADC_IN`, `OTR (13)` intentional NC. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `19/19` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (13 single-pin port dangling notices only). **PASS**
- `bom.csv`: `11/11` real components exact, `0` `NT*`/`ADX_RED_` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: Right-side `F_MODE_AVDD` (`3V3_ANA`) and `F_GND_REFBS` flags overlap `ADC2_REFBF`/`ADC2_REFTF` net labels.
- **WARN-2**: Stacked `GND_ISO` flags on pins 16, 18, 19, 20 overlap each other and cross the `ADC_PWDN` horizontal wire.
- **WARN-3**: `N_C3205` `GND_ISO` flag touches `ADC_PWDN` wire; `R3201` text touches `ADC_CLK` wire.
- **WARN-4**: `N_C3207` metadata text is crossed by the vertical `ADC2_REFTF` wire.
