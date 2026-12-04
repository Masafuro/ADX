# Independent PDF Audit — `S06_DUAL_LDO_ANA` (`#03 Tier S`)

- **Auditor**: Read-Only `research` subagent (`60d64ec8-e66d-4466-971c-0209d8a1f4d9`)
- **Date**: 2026-12-04
- **Parent**: `U0601` `LM27762DSSR` (`C473398`)
- **Primary PDF**: `C473398_LM27762DSSR.pdf` (TI SNVSAF7B)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 5`)

## (A) Electrical & Original PDF Verification
- `Pin 1 (PGOOD)` -> `GND_ISO` (compliant with PDF p.3/p.8/p.13 unused-PGOOD rule). **PASS**
- `Pin 2 (FB+)` divider: `R0601=232k` / `R0602=100k` (>=50k min) -> $V_{\text{OUT+}} = 1.2 \times 332/100 = +3.984\,\text{V}$ (PDF Eq. 1). **PASS**
- `Pin 7 (FB-)` divider: `R0603=226k` / `R0604=100k` (>=50k min) -> $V_{\text{OUT-}} = -1.22 \times 326/100 = -3.9772\,\text{V}$ (PDF Eq. 3). **PASS**
- `Pin 8 (EN-)` & `Pin 12 (EN+)` tied to `LM27762_VIN`; `C1=1uF`, `CIN/CP/COUT+/COUT-=4.7uF` X7R; `Pin 4 (GND)` & `Pin 13 (EP)` -> `GND_ISO`. **PASS**
- `N_NT0601` (`5V_ISO -> LM27762_VIN`) & `N_NT0602` (`POS_4V0_ANA -> LM27762_VOUTP`): proper trunk/branch separation, `add_into_bom=false`. **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `11/11` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (2 single-pin port dangling notices only). **PASS**
- `bom.csv`: `10/10` real components exact, `0` `NT*` or `ADX_RED_` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-1..5**: Minor wire/label crossings (`LM27762_CP`, `LM27762_FBP` across `N_C0604` text, `N_C0602`/`N_C0603` label touch).
