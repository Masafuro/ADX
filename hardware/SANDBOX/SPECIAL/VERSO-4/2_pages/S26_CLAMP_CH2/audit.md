# Independent PDF Audit — `S26_CLAMP_CH2` (`#37 Tier C`)

- **Auditor**: Read-Only `research` subagent (`dc4beb01-4f10-4c03-8a18-b40c02cf7902`)
- **Date**: 2026-12-04
- **Parent**: `D2601` `BAV99,215` (`C2500`)
- **Primary PDFs**: `C2500_BAV99_215.pdf` (Nexperia Rev 9, p.2 Table 2), `C95204_RT0603BRD0710KL.pdf` (Yageo RT V.16)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 2`)

## (A) Electrical & Original PDF Verification
- **SOT-23 Pinning & Polarity (`C2500` p.2 Table 2)**: `Pin 1(A1)=NEG_4V0_ANA`, `Pin 2(K2)=POS_4V0_ANA`, `Pin 3(K1/A2)=CH2_CLAMP_OUT`. Reverse-biased across `±4.0V_ANA` — **ZERO rail-to-rail short!** **PASS**
- **Current-Limiting (`R2601 = 10.0kΩ 0.1%`, `75V` max working)**: Limits accidental `±60V` 1:1 fault to `5.53 mA <= 6 mA`. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `4/4` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`3` port notices only). **PASS**
- `bom.csv`: `2/2` real components exact, `0` leaks. **PASS**

## (C) Visual & Engineering Observations (Non-Fatal)
- **WARN-1**: `R2601` `75V` text slightly intersects `CH2_CLAMP_OUT` wire.
- **WARN-2**: FW must auto-revert `K2301` to safe `1:20` within `< 5 s` on sustained `±60V` overload in `1:1` mode.
