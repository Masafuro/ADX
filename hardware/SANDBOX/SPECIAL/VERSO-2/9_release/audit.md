<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Gate 9 (`9_release`) Independent Binary/DFM Audit Report

**Auditor:** Independent Read-Only Binary/DFM Auditor (ANDON v0.5)
**Subagent Conversation ID:** `3e7ddebd-a7d2-4b4e-8a12-1626276bb79a`
**Audit Date:** 2026-12-05 (UTC `06:54:35Z`)
**Target:** `/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/SPECIAL/VERSO-2/9_release/release_jlcpcb/`
**Method:** Direct Python binary parsing of raw ZIP, RS-274X Gerbers (`100%` line coverage, `0` unparsed commands), Excellon drill files, BOM/CPL files, and cryptographic SHA-256 verification.

---

## Audit Summary Table

| # | Audit Check | Status | Quantitative Binary Evidence |
|---|---|---|---|
| 1 | **G8 Freeze, R9 Freshness, Copper Lock & Live DRC** | **PASS** | `8_ux_silk/approval.md` present (`masafuro`, 2026/12/05 15:48); `source_sheets_sha256` 3-way match **18/18** (`pcb_drc_report.json` == `project_ref.json` == live `2_pages/*/sheet.json`); `copper_lock_unchanged=true` & 3-way hash exact match `286f9352...e063` (incl. `7_total_finish/copper_verification.json`); DRC `total=0, conn=0, nonConn=0`. |
| 2 | **SHA256SUMS.txt Cryptographic Integrity** | **PASS** | **4/4** exact SHA-256 match + exact byte match vs `pcb_drc_report.json`; both archives have valid `PK\x03\x04` headers & pass ZIP CRC `testzip()==None` (`gerber.zip`: 302,305 B / 18 entries; `.epro`: 522,054 B / 3 entries; `bom`: 4,467 B; `cpl`: 21,320 B). |
| 3 | **Gerber ZIP Layer Completeness & Board Outline (`GKO`)** | **PASS** | All 12 required 4L JLCPCB layers present (`GTL, G1, G2, GBL, GTS, GBS, GTO, GBO, GTP, GKO, Drill_PTH_Through.DRL, Drill_NPTH_Through.DRL` + `Drill_PTH_Through_Via.DRL`, 18 entries total). Raw `GKO` (`%FSLAX45Y45*%`, `%MOMM*%`, 4 segs): **`64.00000 × 110.00001 mm`** (`ΔW=0.00000 mm`, `ΔH=0.00001 mm ≤ 0.05 mm`). |
| 4 | **4-Layer Galvanic Isolation Barrier & HV Zone (`Y > 80.5 mm`)** | **PASS** | Across all 4 copper layers (`GTL, G1, G2, GBL`, `0` unparsed lines, checking both centerlines and aperture-inflated copper extents + polygon-rect intersections): **0** draws, **0** flashes, **0** regions inside `LEFT`, `RIGHT`, and `PS_SLOT`. Top (`GTL`, 38 pours) & Bottom (`GBL`, 4 pours) GND pours terminate at `Y_max = 80.398 mm` (**0** pour regions north of `Y = 80.5 mm`). |
| 5 | **Excellon Drill Verification (`PTH` & `NPTH`)** | **PASS** | `Drill_PTH_Through.DRL`: **298** hits (`294` drills + `4` Ø0.60 mm USB-C slots; includes exact **288/288** vias from `Drill_PTH_Through_Via.DRL` + `10` THT pads). Min PTH drill = **`0.30000 mm`** (`≥ 0.295 mm`, JLCPCB 4L free tier). `Drill_NPTH_Through.DRL`: **6** drills (`0` slots), including **4/4** M2.5 corner mounting holes `Ø2.69999 mm` within `0.001 mm` of `(4.5/59.5, 4.5/105.5)`. |
| 6 | **Raw BOM, Clean CPL & `reducer_pad_audit.json`** | **PASS** | BOM: **45** unique rows, **124** expanded designators (`0` dups, `0` qty mismatches), **0** `NT*`/`N_NT*`/`K_NT*`, **45/45** valid LCSC `C\d+`. CPL: **124** rows (`0` dups), **0** `NT*`/`N_NT*`/`K_NT*`, **1:1 exact set match** with BOM (`124 == 124`, `0` missing, `0` extra), all coords in `[6.0, 55.0] × [6.4, 104.5] ⊂ [0, 64] × [0, 110] mm`, `Layer='T'` (Top, 124/124), `Rotation` numeric (124/124). `reducer_pad_audit.json`: `PASS=6, FAIL=0`, independently confirmed **0** openings in raw `GTS`/`GTP` and **3/3** `POLYGON_MODEL` bridges in raw `GTL`. |

---

## Detailed Quantitative Breakdown

### 1. G8 Freeze, R9 Freshness, Copper Lock & Live DRC
- `8_ux_silk/approval.md`: Present, signed by `masafuro` (`2026/12/05 15:48`, target `SANDBOX/SPECIAL/VERSO-2/8_ux_silk`).
- **R9 Sheet Freshness:** `18/18` identical SHA-256 across `9_release/pcb_drc_report.json`, `3_nets/integrated/project_ref.json`, `7_total_finish/copper_verification.json`, and live on-disk `2_pages/S01..S18/sheet.json`.
- **Copper Lock:** `copper_lock_unchanged = true`; `current_copper_lock_sha256 == expected_copper_lock_sha256 == 7_total_finish/copper_verification.json["copper_lock_sha256"] == 286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063`.
- **DRC (`9_release/pcb_drc_report.json`):** `totalDrcCount = 0`, `connDrcCount = 0`, `nonConnDrcCount = 0`.

### 2. SHA256SUMS.txt Cryptographic Integrity (`4/4` Verified)

| File | Bytes | Computed SHA-256 (first 16 hex) | Matches `SHA256SUMS.txt` | Matches `pcb_drc_report.json` | Archive / Header |
|---|---:|---|---|---|---|
| `VERSO2_Rev1_gerber.zip` | 302,305 | `e1ba57768ff582f8` | Exact | Exact | `PK\x03\x04`, 18 entries, CRC OK |
| `VERSO2_Rev1_bom_jlcpcb.csv` | 4,467 | `dea38c4433995f91` | Exact | Exact | UTF-8 TSV (`No.\tQuantity\t...`) |
| `VERSO2_Rev1_cpl_jlcpcb.csv` | 21,320 | `4ec7dc99f63bf0c2` | Exact | Exact | UTF-8 CSV (`Designator,Device,...`) |
| `Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro` | 522,054 | `2d379c97e8539aa6` | Exact | Exact | `PK\x03\x04`, 3 entries, CRC OK |

### 3. Raw Gerber 4-Layer Galvanic Isolation & HV Zone Audit
All 4 raw copper layers parsed with `0` unparsed lines (including `G03` arc sampling, `G36/G37` region polygon-rectangle intersection, and aperture-inflated `D01` draws / `D03` flashes):

| Layer | Parsed Primitives | `LEFT [0,12.2]×[22,28]` (D/F/R) | `RIGHT [15.8,64]×[22,28]` (D/F/R) | `PS_SLOT [12.2,15.8]×[24.85,25.15]` (D/F/R) | Copper Pour `Y` Span (mm) | Pours North of `Y=80.5` |
|---|---|---|---|---|---|---:|
| `Gerber_TopLayer.GTL` | 3030D / 678F / 41R | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | `[0.902, 80.398]` (38 pours + 3 NT bridges `[11.450, 48.699]`) | **0** |
| `Gerber_InnerLayer1.G1` | 488D / 302F / 2R | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | `[0.702, 21.648]` & `[25.652, 109.298]` (L2 GND_ISO ref) | 1 (L2 ref plane, intended) |
| `Gerber_InnerLayer2.G2` | 154D / 302F / 0R | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | None (0 pours) | **0** |
| `Gerber_BottomLayer.GBL` | 557D / 302F / 4R | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` | `[0.902, 80.398]` (4 pours) | **0** |

- `PS0501` Ø1.80 mm pads at `(14.0, 23.73)` and `(14.0, 26.27)` across all 4 layers clear `PS_SLOT` (`[24.85, 25.15]`) by `0.22 mm` on both sides (`0` copper violations).

### 4. Raw Excellon Drill Audit (`0` Unparsed Lines)
- **`Drill_PTH_Through.DRL` (298 total hits: 294 drills + 4 slots):**
  - `T01` Ø0.30000 mm: 278 (vias)
  - `T02` Ø0.35001 mm: 10 (vias)
  - `T03` Ø0.60000 mm: 4 (`G85` plated slots, USB-C `J0101` shield legs)
  - `T04` Ø1.00000 mm: 4 (`PS0501` SIP-4 pins)
  - `T05` Ø1.40000 mm: 2 (`J1201` 2-pin HV terminal)
  - Minimum PTH drill = **`0.30000 mm`** (`≥ 0.295 mm`).
- **`Drill_PTH_Through_Via.DRL`:** 288 vias (`278` × Ø0.30000 mm + `10` × Ø0.35001 mm) — verified exact 288/288 subset of `Drill_PTH_Through.DRL`.
- **`Drill_NPTH_Through.DRL` (6 drills, 0 slots):**
  - `T01` Ø0.64999 mm: 2 hits (`(34.890, 7.612)` & `(29.110, 7.612)`, USB-C alignment bosses)
  - `T02` Ø2.69999 mm: 4 M2.5 corner mounting holes at `(4.501, 4.501)`, `(59.500, 4.501)`, `(4.501, 105.499)`, `(59.500, 105.499)`.

### 5. BOM, CPL & Reducer Pad Binary Verification
- **BOM (`VERSO2_Rev1_bom_jlcpcb.csv`):** Tab-delimited EasyEDA Pro export; 45 unique part rows, 124 expanded designators (`0` dups, `0` qty mismatches), `0` `NT*`/`N_NT*`/`K_NT*`, `45/45` valid LCSC (`C\d+`, `Supplier=LCSC`).
- **CPL (`VERSO2_Rev1_cpl_jlcpcb.csv`):** Comma-delimited; 124 rows (`0` dups), `0` `NT*`/`N_NT*`/`K_NT*`, exact 1:1 set equality with BOM (`124 == 124`), `Mid X ∈ [6.000, 55.000] mm`, `Mid Y ∈ [6.400, 104.500] mm` (100% within `[0, 64] × [0, 110] mm`), `Layer = 'T'` (Top, 124/124), `Rotation` numeric (124/124).
- **Reducer Pad Audit (`9_release/reducer_pad_audit.json` + direct binary verification):** `overall="PASS"`, `passCount=6`, `failCount=0` (`CHK-01, 02, 04, 05, 06, 07` all `PASS`). Direct check of raw `GTL`/`GTS`/`GTP` confirms 3/3 `POLYGON_MODEL` bridges (`N_NT0101`, `N_NT0801`, `N_NT0802`) in `GTL` with **0** openings in `GTS` and **0** openings in `GTP`.

---

## Audit Counts & Verdict

- **FAIL: 0**
- **WARN: 0**
- **PASS: 6**

**VERDICT: PASS**
