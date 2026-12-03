<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Independent Gate 2 (Phase 2) PDF Schematic Audit Report — `S16_LDO_LED5V`

## 1. Audit Metadata & Executive Verdict

| Field | Value |
| :--- | :--- |
| **Page ID / Folder** | `S16` / `2_pages/S16_LDO_LED5V` |
| **Architecture Revision** | `v2.1` (NEW 3M Parent: dedicated 40V/45V AMR 5.0V 150 mA protection LDO for `VBUS_LED`) |
| **3M Parent Component** | `U1601` — Texas Instruments `TPS7B6950DBVR` (`C174327`, SOT-23-5 DBV) |
| **Child Components** | `N_C1601` (`1206B475K500NT` 4.7 µF 50V X7R, `C29823`), `N_C1602` (`CL21A106KAYNNNE` 10 µF 25V X5R, `C15850`) |
| **Reducer Pads (`NT*`)** | `1` — `NT1601` (`ADX_RED_150_040`, `1.50 → 0.40 mm`, `add_into_bom = false`, `0` BOM leaks) |
| **Intentional N.C. Pins** | `1` (`U1601.2` [`NC` — No internal connection per TI SLVSDI2 p.3]) |
| **R9 `sheet.json` SHA-256** | `d5137df2d6d2648736278e03b0fc1ac371e0acc1152726333ff688a7ec28a40c` (**`[FRESH]`** vs `project_ref.json`) |
| **Audit Rubric** | `pbp_audit_playbook.md` v3.0 (Phase 2 / P2-01..P2-07), `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `reducer_pad/README.md` |
| **Primary PDFs Audited** | `C174327_TPS7B6950DBVR.pdf` (full text + visual p.1–21), `C29823_1206B475K500NT.pdf`, `C15850_CL21A106KAYNNNE.pdf`, `C178259_SMF12A.pdf`, `C2843785_XL-5050RGBC-2812B.pdf`, `C7843_SN74LVC1T45DBVR.pdf` |
| **Summary Counts** | **`FAIL: 0` / `WARN: 1` / `PASS: 6`** (across P2-01..P2-07) |
| **Overall Verdict** | **`PASS WITH NOTES`** |
| **Gate Status** | **`CLEARED`** |

---

## 2. Detailed Audit Findings (P2-01 to P2-07)

### P2-01: Pinout, Package & Chirality Verification — **`PASS`**
- **`U1601` (`C174327`, TI `TPS7B6950DBVR`, `SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL`)**:
  - Verified pin-by-pin against `C174327_TPS7B6950DBVR.pdf` (SLVSDI2, p.3 `DBV Package 5-Pin SOT-23 Top View` & p.19 `DBV R-PDSO-G5` mechanical drawing, both visually read):
    - `Pin 1 (IN)` → `VBUS_LED_IN` (matches PDF p.3 `1 = IN`)
    - `Pin 2 (NC)` → Unconnected, `net: ""` in `netlist.json`, native green `×` visible in `schematic.png` (matches PDF p.3 `2 = NC — No internal connection`)
    - `Pin 3 (GND)` → `GND` (matches PDF p.3 `3 = GND`)
    - `Pin 4 (GND)` → `GND` (matches PDF p.3 `4 = GND`)
    - `Pin 5 (OUT)` → `VBUS_LED` (matches PDF p.3 `5 = OUT`)
  - PCB Chirality (`parts.sqlite`, standard Y-up top view): `Pin 1 (-0.95, -1.153)` → `2 (0.0, -1.153)` → `3 (+0.95, -1.153)` → `4 (+0.95, +1.153)` → `5 (-0.95, +1.153)` = **Counter-Clockwise (CCW)**, 100% identical to TI SLVSDI2 p.3 & p.19.
  - Footprint vs TI Land Pattern (SLVSDI2 p.19–20): EasyEDA pads are `0.490 × 1.158/1.176 mm` at `0.95 mm` pitch, row center-to-center `2.306 mm`, outer span `3.473 mm` (heel-to-heel `1.15 mm`), fully capturing DBV lead span `2.60–3.00 mm` with `0.46 mm` inter-pad solder-mask web (`>= 0.40 mm` `POWER_3V3` minWidth).
- **`NT1601` (`ADX_RED_150_040`, `ADX_FP_RED_150_040`, `catalog.json`)**:
  - `Pin 1 (W, 1.50 mm)` → `VBUS` (`POWER_2A` trunk); `Pin 2 (T, 0.40 mm)` → `VBUS_LED_IN` (`POWER_3V3` branch). Orientation **100% correct** (`W` on trunk, `T` on branch).
  - `add_into_bom = false` (`"Add into BOM": "no"` in `netlist.json`) and **`0` BOM leaks** verified via regex in `bom.csv`.
- **`N_C1601` (`C29823`, Fenghua `1206B475K500NT`, `C1206`) & `N_C1602` (`C15850`, Samsung `CL21A106KAYNNNE`, `C0805`)**:
  - Non-polarized MLCCs: `N_C1601` across `VBUS_LED_IN–GND`; `N_C1602` across `VBUS_LED–GND`.

### P2-02: Electrical Stress, Dropout, Stability & Protection Coordination — **`WARN`** (`WARN-S16-01`)
- **Input Voltage & `SMF12A` Surge Coordination (SLVSDI2 §6.1, §6.3 p.4)**:
  - `TPS7B6950` `IN`: Recommended `4.0–40 V`, **AMR `-0.3 to 45 V` (`200 ms` transient)**.
  - Steady `VBUS = 4.5–5.5 V` and `SMF12A` peak surge `V_C = 19.9 V` (`10/1000 µs`) sit **`+20.1 V` below continuous 40 V rating** and **`+25.1 V` below 45 V AMR**.
  - `N_C1601` (`4.7 µF ±10% 50 V X7R` 1206): `11.0%` at `5.5 V` steady; `39.8%` at `19.9 V` surge; `47×` above TI §7.3.1/§8.2.2.1 `> 0.1 µF` minimum.
- **UVLO & Low-Voltage Tracking (SLVSDI2 §6.5 p.5, §7.3.4 & §7.4 p.10)**:
  - `V_IN(UVLO)` rising: `3.65 V` min; falling: `3.0 V` max. At `VBUS_min = 4.50 V`, `4.50 V > 4.0 V` (§6.3/§7.4.2) and `> 3.65 V`, guaranteed startup and continuous operation.
  - Per §7.3.4 / §7.4.2, when `4.0 V < V_I < V_O + V_DROP`, the pass FET fully enhances and tracks `V_O = V_I - V_DROP` without tripping UVLO.
- **Load Current & Current Limit (SLVSDI2 §6.5 p.5, `C2843785` p.5)**:
  - 3× `XL-5050RGBC-2812B` Full White = `3 × (3 × 12 mA + 0.3 mA) = 108.9 mA` steady (`109.4 mA` peak with `R0603` HIGH during 90 µs data burst; `U0601` `I_CCB <= 3 µA`).
  - `TPS7B6950` rated `I_O = 150 mA` (`I_OCL = 150–500 mA`): `72.6%` load ratio (`41.1 mA` continuous headroom). Soft-start (§7.3.2 p.9) limits inrush smoothly (Fig. 17/20 p.8/12).
- **Maximum Regulated Output (`VBUS = 5.5 V` or `19.9 V` Surge)**:
  - TI §6.5 p.5: `V_O = 5.0 V ± 3%` = **`4.85 V – 5.15 V`** (`V_I = 6.5–40 V`, `I_O = 1–150 mA`); line transient `9→16 V` overshoot `~10–15 mV` (Fig. 15 p.8).
  - Guarantees `VBUS_LED <= 5.15 V` → **`+0.35 V` margin** to `XL-5050` `5.5 V` AMR (`C2843785` p.4) and **`+1.35 V` margin** to `SN74LVC1T45` `6.5 V` AMR (`C7843` p.3).
- **Worst-Case Dropout Analysis (`VBUS = 4.50 V`, `I_O = 108.9 mA`) & `WARN-S16-01`**:
  - TI §6.5 (p.5) & Fig. 7 (p.6): `V_DROP` (Fixed 5V) = `450 mV typ` / `800 mV max` at `100 mA` (`T_J = -40..+125°C`), linear with `I_O`:
    - `25°C` typical (`4.5 Ω`): `V_DROP = 490 mV` → `VBUS_LED = 4.01 V` (`+0.51 V` above `3.50 V` `XL-5050` min).
    - `105°C` typical (Fig. 7, `~6.4 Ω`): `V_DROP ≈ 697 mV` → `VBUS_LED ≈ 3.80 V` (`+0.30 V` margin).
    - **Absolute Spec Max (`-40..+125°C`, `8.0 Ω`)**: `V_DROP = 871 mV` (`875 mV` peak) → **`VBUS_LED = 3.629 V`** (`+0.129 V` above `XL-5050` `3.50 V` min spec, `C2843785` p.5).
  - **`WARN-S16-01` (Tight Low-VBUS Full-White Headroom & Optical Blue/Green Dimming Note)**: Under simultaneous worst-case corner (`VBUS = 4.50 V` + 100% 3× Full White `108.9 mA` + worst-case `800 mV@100mA` silicon at high temp), `VBUS_LED = 3.63 V` leaves only **`+129 mV`** above `XL-5050` `3.50 V` minimum (`C2843785` p.5), and p.2 note 7 notes `4.5–5.5 V` for 100% nominal full-brightness (blue/green LED `V_F` headroom). While the IC remains fully functional and in spec (`>= 3.50 V`), PCB trace IR drop from `CN0101 → NT1601 → U1601 → LED0901` MUST be held `< 50 mV` (`<= 0.45 Ω` loop), and FW/UX should document that full-white brightness may slightly dim under `4.5 V` brownout.
- **Output Capacitance & ESR Stability (`VBUS_LED` Across `S16 + S06 + S07–S09`)**:
  - Total nominal `C_O` = `10 µF (N_C1602)` + `10 µF (C0603)` + `4 × 100 nF (N_C0602, N_C0701, N_C0801, N_C0901)` = **`20.4 µF`**.
  - Effective capacitance at `5.0 V` DC bias & `0..+70°C` (including ±10% tol, X5R ±15% temp, ~60–70% typ / 55% min DC bias on 0805 25V): **`~12.4–14.4 µF` typ** (`~8.8 µF` worst-case min to `22.4 µF` max; even `N_C1602` alone is `>= 4.2 µF`) — solidly inside TI §6.3/§7.3.3 **`[2.2 µF, 100 µF]` effective**!
  - ESR at `f = 10 kHz` (SLVSDI2 §6.3 footnote 2): `~32 mΩ` (`tan δ ≈ 0.04` for two 10 µF X5R in parallel; `~3–8 mΩ` at `1 MHz`) — solidly inside TI **`[0.001 Ω, 2 Ω]`** stable region (Fig. 10 p.7).
- *(Minor Documentation `NOTE`: `sheet.json` role strings cite "TI SLVSDI2 Fig.19 rec 4.7uF [IN] / 10uF [OUT]", whereas TI SLVSDI2 Fig. 19 p.11 actually shows `10 µF` on `IN` and `4.7 µF` on `OUT`. Electrically, `S16`'s `4.7 µF` IN [`47×` min `0.1 µF`, §8.2.2.1] and `10 µF` OUT [`∈ [2.2, 100] µF`, §8.2.2.2] are fully compliant and better suited for 4 kHz LED PWM load transients per §8.2 text.)*

### P2-03: Micro-Gate Artifacts & Integrity — **`PASS`**
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 4`, `actualNetCount: 4`, `errors: []`.
- `drc.json`: `0` errors, `0` floating pins. The single `SHOWDANDLING` warning (`$1N1`) corresponds to `VBUS` (`NT1601.1` + `FLAG:F_VBUS_LED_LDO` on standalone sheet) — expected and resolves at Phase 3 integration.
- `bom.csv`: `3` rows (`N_C1601`, `N_C1602`, `U1601`), **`0` `NT*` leaks**, 100% match to `sheet.json` and `parts.sqlite`.
- R9 SHA-256 freshness: Live SHA-256 (`d5137df2d6d2648736278e03b0fc1ac371e0acc1152726333ff688a7ec28a40c`) matches `project_ref.json` (`[FRESH]`).
- Intentional NC: `U1601.2 (NC)` documented in `sheet.json`, `net: ""` in `netlist.json`, native green `×` verified in `schematic.png`.

### P2-04: Visual & Schematic Quality (`schematic.png`) — **`PASS`**
- Direct visual inspection of `S16_LDO_LED5V/schematic.png`: clean, balanced left-to-right power flow (`VBUS → NT1601 → N_C1601 → U1601 → N_C1602 → VBUS_LED`), crisp `NT1601` purple reducer bowtie (`W` left, `T` right), clear green `×` on `U1601.2 (NC)`, unobstructed bottom note, clean title block with zero wrapping/clipping.

### P2-05: Architecture & Naming Contract — **`PASS`**
- 3M Parent compliant: 1 parent (`U1601`, 5P >= 3) + 2-pin children only (`NT1601`, `N_C1601`, `N_C1602`).
- `pbp_naming_convention` v1.0 100% compliant (`U1601`, `NT1601`, `N_C1601`, `N_C1602`).
- NetPort `P_VBUS_LED_OUT` (`OUT`, `VBUS_LED`) matches `S06`–`S09` (`IN`) and `architecture_contract.md` §5 100%.
- `One Net, One Rule`: `NT1601` (`ADX_RED_150_040`) cleanly transitions `VBUS` (`POWER_2A`, `1.20 mm` min) to `VBUS_LED_IN` (`POWER_3V3`, `0.40 mm` min); `U1601` pad width `0.490 mm >= 0.40 mm` eliminates pad-exit DRC violations without Constraint Regions.

### P2-06: Thermal, Derating & Environmental — **`PASS`**
- **`U1601` Thermal Analysis (`T_A = +70°C`, `T_Jmax = 125°C`, `T_Amax = 105°C`, SLVSDI2 §6.1/§6.3/§6.4 p.4 & §8.2.2.3 p.12)**:
  - Note: TI `R_θJA = 210.4 °C/W` (DBV) is measured on a JEDEC JESD51-7 **4-layer 2s2p 2-oz** PCB (§6.4 footnote 1). On our **2-layer 1-oz** board, real `R_θJA` is conservatively estimated at `~280 °C/W` (with good GND copper pour & vias).
  - Case 1 (`VBUS = 5.5 V → 5.00 V`, `108.9 mA`): `P_D = 55.1 mW` → `ΔT_J = +11.6°C` (`T_J = 81.6°C` JEDEC) / `+15.4°C` (`T_J = 85.4°C` 2L est).
  - Case 2 (`VBUS = 5.5 V → 4.85 V [-3%]`, `108.9 mA`): `P_D = 71.5 mW` → `ΔT_J = +15.0°C` (`T_J = 85.0°C` JEDEC) / `+20.0°C` (`T_J = 90.0°C` 2L est).
  - **Case 3 (True Worst-Case Steady Power: `VBUS = 4.5 V` in `871 mV` worst-case dropout, `108.9 mA`)**: **`P_D = 95.4 mW`** → `ΔT_J = +20.1°C` (`T_J = 90.1°C` JEDEC, `34.9°C` margin) / `+26.7°C` (`T_J = 96.7°C` 2L est, **`28.3°C` margin to `125°C` `T_Jmax`**!).
  - Sustained short-circuit (`I_OCL <= 500 mA`): protected by internal thermal shutdown (`T_sd = 175°C`, `T_hys = 25°C`, §7.3.5 p.10).
- **Passives Environmental & Voltage Derating**:
  - `N_C1601` (`C29823` PDF p.5): `50 V X7R` (`-55..+125°C`), `11.0%` steady / `39.8%` surge.
  - `N_C1602` (`C15850` PDF p.5): `25 V X5R` (`-55..+85°C`), `20.6%` steady (`5.15/25`).

### P2-07: Downstream Handoffs (G3–G9) — **`PASS`**
1. **Same-Side Capacitor Placement (TI SLVSDI2 §10.1 p.13)**: `N_C1601` and `N_C1602` MUST be placed on the **same PCB side (Top)** as `U1601` and as close as possible (`<= 1–3 mm`) with short traces to minimize ESL/ESR and guarantee loop stability.
2. **Thermal Copper Pour & Vias (TI Fig. 22 p.14)**: Tie `U1601` Pin 3 & Pin 4 (`GND`) directly into a solid Top GND copper island with surrounding stitched thermal vias (`>= 0.30 mm` drill) to L2 GND plane to minimize 2-layer 1-oz `R_θJA`.
3. **Low-IR `VBUS_LED` Trunk Routing**: Keep total `VBUS → NT1601 → U1601 → VBUS_LED → LED0701..0901` resistance `< 0.45 Ω` (`0.50 mm` target trace width → `< 50 mV` drop at `108.9 mA`) to preserve `VBUS = 4.5 V` dropout margin (`WARN-S16-01`).
4. **Reducer Pad (`NT1601`) Flow**: Run `sync_reducer_pads.mjs` (trapezoidal bridging copper on same layer) and `verify_reducer_pads.py` (`CHK-01..07`: bridged copper verified in Gerber, `0` solder-mask/paste openings, `0` BOM/CPL leaks); add JLCPCB CAM note stating `NT*` are intentional Net-Tie shorts.
5. **Assembly / MSL & 3D Heights**:
   - `TPS7B6950DBVR` (SLVSDI2 p.15/17): **JEDEC MSL Level 2 (`260°C`, 1-year floor life)**, Marking **`ZAZT`**, Tape Pin-1 Quadrant **`Q3`** — verify CPL rotation in G9.
   - `N_C1601` (`1206B475K500NT`, Fenghua code `FC`, PDF p.5 & p.12): max physical thickness **`1.90 mm`** (`1.60 ± 0.30 mm`) vs EasyEDA 3D model `1.3 mm`. `N_C1602` (`CL21A106KAYNNNE`, Samsung code `Y`): max **`1.45 mm`** vs 3D model `1.3 mm`.

---

## 3. Verification Calculations Summary
- **Load Budget (`VBUS_LED`)**: `I_load = 3 × (36.0 + 0.3) mA + 3 µA = 108.90 mA` steady (`109.42 mA` peak w/ `R0603` HIGH) → `72.6%` of `150 mA` rating (`41.1 mA` margin).
- **Dropout Corners (`VBUS = 4.50 V`, `I_O = 108.9 mA`)**:
  - `25°C` typ (`450 mV @ 100 mA`): `V_DROP = 490 mV` → `VBUS_LED = 4.010 V` (`+0.510 V` above `3.50 V`)
  - `105°C` typ (Fig. 7, `~640 mV @ 100 mA`): `V_DROP = 697 mV` → `VBUS_LED = 3.803 V` (`+0.303 V` above `3.50 V`)
  - `-40..+125°C` spec max (`800 mV @ 100 mA`): `V_DROP = 871 mV` → `VBUS_LED = 3.629 V` (`+0.129 V` above `3.50 V`)
- **Thermal (`T_A = +70°C`, `I_Q ≈ 120 µA` at `109 mA` per Fig. 5)**:
  - `5.5 V → 5.0 V`: `P_D = (5.5 - 5.0)×0.1089 + 5.5×0.00012 = 55.1 mW` → `ΔT_J = 11.6°C` (`210.4 °C/W`) / `15.4°C` (`280 °C/W`)
  - `5.5 V → 4.85 V`: `P_D = 71.5 mW` → `ΔT_J = 15.0°C` / `20.0°C`
  - `4.5 V` max dropout (`871 mV`): `P_D = 0.8712×0.1089 + 4.5×0.00012 = 95.4 mW` → `ΔT_J = 20.1°C` (`T_J = 90.1°C`) / `26.7°C` (`T_J = 96.7°C` `< 125°C`)
- **Output Cap & ESR**: `C_nom = 20.4 µF`, `C_eff ≈ 8.8–22.4 µF` (`typ 12.4–14.4 µF`) ⊂ `[2.2, 100] µF`; `ESR(10 kHz) ≈ 32 mΩ` ⊂ `[1 mΩ, 2 Ω]`.

---

## 4. Independent Audit Sign-Off Declaration
- **Counts**: `FAIL: 0` | `WARN: 1` (`WARN-S16-01` tight `+129 mV` headroom & potential mild blue/green dimming at extreme `VBUS = 4.5 V` + full-white + spec-max dropout corner; keep trace IR `< 50 mV`) | `PASS: 6`
- **Overall Verdict**: **`PASS WITH NOTES`**
- **Gate 2 Status**: **`CLEARED`**
- **Sign-Off**: Independently audited from primary `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `project_ref.json`, `schematic.png`, `parts.sqlite`, `catalog.json`, cross-page `VBUS`/`VBUS_LED` sheets, and original manufacturer PDF datasheets on disk. Zero `FAIL` defects; cleared for Phase 3 integration.
