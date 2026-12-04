# Independent PDF Audit — `S29_AFE_STG2_CH1` (`#09 Tier S`)

- **Auditor**: Read-Only `research` subagent (`60d64ec8-e66d-4466-971c-0209d8a1f4d9`)
- **Date**: 2026-12-04
- **Parent**: `U2901` `OPA365AIDBVR` (`C96626`)
- **Primary PDF**: `C96626_OPA365AIDBVR.pdf` (TI SBOS365E)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- SOT-23-5 DBV pinout (PDF p.3) exact: `Pin 1=VOUT`, `Pin 2=V- (GND_ISO)`, `Pin 3=+IN`, `Pin 4=-IN`, `Pin 5=V+ (+3V3_ANA)`. **PASS**
- **CRITICAL SINGLE-SUPPLY INVARIANT**: Strictly `+3V3_ANA` single supply (`<= 5.5V` abs max); **ZERO `POS_4V0_ANA` or `NEG_4V0_ANA` nets on page**. **PASS**
- Transfer function & impedance balance verified: $V_{\text{BIAS}} = +0.750\,\text{V}$, $R_{2903}\parallel R_{2904} = 750\,\Omega = R_{2901}\parallel R_{2902}$, $V_{\text{OUT}} = 1.000 - \frac{1}{3}V_{\text{IN}}$ ($\pm 3.0\,\text{V} \to 0.00\text{–}2.00\,\text{V}$), overload current `< 1.17 mA << 10 mA` abs max. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `8/8` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (3 single-pin port dangling notices only). **PASS**
- `bom.csv`: `9/9` real components exact, `0` `NT*` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1..4**: Minor text/wire overlap at `U2901` Pin 2 GND flag, `N_C2901` label, `R2904` label, `CH1_STG2_OUT` net label.
