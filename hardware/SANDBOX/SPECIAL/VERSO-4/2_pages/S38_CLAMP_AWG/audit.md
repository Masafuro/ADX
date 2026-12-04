# Independent PDF Audit — `S38_CLAMP_AWG` (`#38 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `D3801` `BAV99,215` (`C2500`)
- **Primary PDF**: `C2500_BAV99_215.pdf` (Nexperia Rev 9, p.2 Table 2)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 1`)

## (A) Electrical & Original PDF Verification
- **SOT-23 Pinning & Polarity (`C2500` p.2 Table 2)**: `Pin 1(A1)=NEG_4V0_ANA`, `Pin 2(K2)=POS_4V0_ANA`, `Pin 3(K1/A2)=AWG_OUT_NODE`. Reverse-biased across `±4.0V_ANA` (`±2.86V` AWG swing) — **ZERO rail-to-rail short!** Shunt capacitance `~1.0 pF` typ (`f_-3dB > 1 GHz`). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `3/3` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`3` port notices only). **PASS**
- `bom.csv`: `1/1` real component exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- Visual schematic is completely clean (zero overlaps).
- **WARN-1**: Direct shunt clamp on `AWG_OUT_NODE` (safe for ESD/transients `<= 4A 1µs`; warn against connecting low-Z external DC supplies to active AWG output).
