# Independent PDF Audit — `S30_AFE_STG2_CH2` (`#16 Tier A`)

- **Auditor**: Read-Only `research` subagent (`409097b3-d430-46eb-b6c6-25aa6ee67037`)
- **Date**: 2026-12-04
- **Parent**: `U3001` `OPA365AIDBVR` (`C96626`)
- **Primary PDF**: `C96626_OPA365AIDBVR.pdf` (TI SBOS365E, Rev Aug 2016)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- SOT-23-5 (`DBV`) pinout (PDF p.3) exact: `Pin 1=VOUT (CH2_STG2_OUT)`, `Pin 2=V- (GND_ISO)`, `Pin 3=+IN (CH2_STG2_VBIAS)`, `Pin 4=-IN (CH2_STG2_SUM)`, `Pin 5=V+ (3V3_ANA)`. **PASS**
- **CRITICAL SINGLE-SUPPLY INVARIANT**: Strictly `+3V3_ANA` single supply (`3.3V <= 5.5V` max operating, `<= 6.0V` abs max, PDF p.4 Sec 6.3); **ZERO `POS_4V0_ANA` or `NEG_4V0_ANA` nets on page**; output inherently bounded within `0..3.3V` protecting `MS9280`. **PASS**
- Transfer Function & Impedance Balance (exact mirror of `S29_AFE_STG2_CH1`):
  - `V_BIAS = 1.000V * 3.0k / (1.0k + 3.0k) = +0.750V` (`R3003=1.0k 0.1%`, `R3004=3.0k 0.1%`, `C3003=100nF`).
  - `R3003 || R3004 = 750Ω = R3001 || R3002`.
  - `V_OUT = 1.000V - (1/3)*V_IN` (`±3.0V -> 0.00V..2.00V`), followed by `R3005=22Ω` SHA kickback isolation resistor (`CH2_ADC_IN`).
  - Overload input current at `±4.0V` rail `< 1.23 mA << 10 mA` abs max. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `8/8` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (3 single-pin port dangling notices only). **PASS**
- `bom.csv`: `9/9` real components exact, `0` `NT*`/`ADX_RED_` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1**: `U3001` Pin 2 (`V-`) `GND_ISO` wire runs directly through `OPA365AIDBVR` metadata text block.
- **WARN-2**: `R3002` `75V` text and `N_C3001` `Basic Part` text touch feedback loop wires.
- **WARN-3**: `CH2_STG2_OUT` net label sits across the `U3001.1`/`R3002.2`/`R3005.1` junction dot.
- **WARN-4**: `CH2_STG2_VBIAS` net label sits over the `R3003`/`R3004` junction.
