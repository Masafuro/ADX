# Independent PDF Audit — `S28_AFE_STAGE1` (`#12 Tier A`)

- **Auditor**: Read-Only `research` subagent (`409097b3-d430-46eb-b6c6-25aa6ee67037`)
- **Date**: 2026-12-04
- **Parent**: `U2801` `OPA2197IDR` (`C139363`)
- **Primary PDF**: `C139363_OPA2197IDR.pdf` (TI ZHCSEI8B / SBOS737, Rev Oct 2016)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 4`)

## (A) Electrical & Original PDF Verification
- SOIC-8 (`D`) pinout (PDF p.4) exact: `Pin 1=OUT A`, `Pin 2=-IN A`, `Pin 3=+IN A`, `Pin 4=V- (NEG_4V0_ANA)`, `Pin 5=+IN B`, `Pin 6=-IN B`, `Pin 7=OUT B`, `Pin 8=V+ (POS_4V0_ANA)`. **PASS**
- Supply & Decoupling (PDF p.5 Sec 6.3, p.31 Sec 9/10.1): `±4.0V_ANA` (`VS = 8.0V`) well within `±2.25V..±18V` (`4.5V..36V`); `N_C2801`/`N_C2802` (`100nF 50V` X7R) bypass both rails to `GND_ISO`. **PASS**
- Unity-Gain Buffers & DMM Dividers:
  - ChA: `CH1_CLAMP_OUT -> U2801.3`, `U2801.1=U2801.2=CH1_BUF_OUT`, divided by `R2801 (15k 0.1%, C318137)` / `R2802 (10k 0.1%, C95204)` -> `CH1_DMM_IN` (`10k/25k = 0.400`, `±3.0V -> ±1.200V`). **PASS**
  - ChB: `CH2_CLAMP_OUT -> U2801.5`, `U2801.7=U2801.6=CH2_BUF_OUT`, divided by `R2803 (15k 0.1%)` / `R2804 (10k 0.1%)` -> `CH2_DMM_IN` (`±3.0V -> ±1.200V`). **PASS**
- Headroom: True RRIO (`VCM = -4.1V..+4.1V`, output swing within `500mV` of rails at `2kΩ` per PDF p.9–10); combined load `25k || 3k = 2.68kΩ`, `±3.0V` full-scale swing has `>0.5V` margin. **PASS**
- **WARN-1 (Subtitle Spec Typo)**: Subtitle states `2pA, 25uV`; OPA2197 PDF p.1/p.9 specifies `IB = ±5pA typ (±20pA max)` and `VOS = ±25µV typ` at `±18V` (`±5µV typ / ±250µV max` at `±4V`). Cosmetic documentation mismatch only.

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `errors == []`, `9/9` nets. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (2 single-pin port dangling notices only). **PASS**
- `bom.csv`: `7/7` real components exact, `0` `NT*`/`ADX_RED_` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- **WARN-2**: `N_C2802` top `GND_ISO` flag overlaps `N_C2802` `100nF`/`50V` label text.
- **WARN-3**: `CH1_CLAMP_OUT` and `CH2_CLAMP_OUT` horizontal wires cross through `R2802` and `R2804` metadata text (`C95204`).
- **WARN-4**: `R2801` `-55°C~+155°C` text touches the `CH1_DMM_IN` wire.
