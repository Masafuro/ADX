# Independent Read-Only Audit Report — VERSO-2 Gate 5.1 & Gate 6 (`6_finish`)

- **Audit Timestamp**: `2026-12-05T06:12Z`
- **Auditor Subagent**: `Independent Auditor G5.1 + G6` (Read-Only `research`, Conversation `cb145324-6b8a-4577-8611-77c049a4fc1b`)
- **Methodology**: ANDON v0.5 (Independent quantitative verification directly from on-disk JSON/Markdown/PNG artifacts; zero edits made)
- **Project Root**: `/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/SPECIAL/VERSO-2/`
- **Audited Artifacts**: `6_finish/{pcb_drc_report.json, g6_gnd_plan.json, reducer_pad_sync_report.json, g6_full.png, g6_layers.png}`, `5_route/{routes_state.json, net_ranking.json, route_layers.png}`, `3_nets/{net_rules.json, integrated/project_ref.json}`, `4_preplace/{preplace_plan.json, preplace_report.json, footprint_metrics.json}`, `plan/freeze_ledger.md`

---

## Audit Summary Table

| # | Audit Item | Status | Quantitative Evidence |
| :-: | :--- | :-: | :--- |
| **1a** | R9 Freshness (`source_sheets_sha256`) | **PASS** | **18/18** exact SHA-256 match across `6_finish/pcb_drc_report.json`, `3_nets/integrated/project_ref.json`, `4_preplace/preplace_report.json` (plus `preplace_plan.json`, `net_rules.json`, `net_ranking.json`). |
| **1b** | G4 Freeze & G5.1 Unfreeze Ledger | **PASS** | `lockedAnchors == ["J0101", "J1201", "PS0501", "U0401"]`; `0` placement diffs vs G4 readback; G4 `Frozen` (`masafuro`) and human-approved G5 `ANDON / UNFREEZE` (`Unfrozen (G5.1)`, `masafuro`) logged in `plan/freeze_ledger.md`. |
| **2a** | Live EasyEDA Pro Total PCB DRC (73/73 Nets) | **PASS** | `totalDrcCount=0`, `nonConnDrcCount=0`, `connDrcCount=0`, `unroutedByNet={}`, `totalNetCount=73` (`71` non-GND + `2` GND). |
| **2b** | L2 Sacred Plane Policy & Transparent L1/L4 | **PASS** | `l2SignalTrackCount=0`; independently verified **0** `layer==15` tracks in `routes_state.json` (`935` tracks) AND **0** `layer==15` tracks in `g6_gnd_plan.json` (`172` tracks). `savedPourCount=2` (both `layer==15`: `GND_OTG`, `GND_ISO`), **0** L1 pours, **0** L4 pours. (`savedTrackCount=1120` reflects EasyEDA T-junction splitting of `935+172=1107` copper segments; `savedViaCount=199` = `103+96`.) |
| **2c** | Preserved Rules & Zero Constraint Regions | **PASS** | `preservedNetClassCount=16`, `preservedDiffPairCount=4`, `constraintRegionCount=0` (`savedRegionCount=9` = 7 G4 prohibit regions + 2 L2 cutouts `ruleType=[7,8]`). |
| **3a** | Zero Capacitor Via Sharing | **PASS** | **46/46** capacitor GND pads (`N_C*`/`C*`) verified end-to-end (`pad -> stub track -> dedicated via in gnd_vias`) with **46 unique** via `(x, y)` coordinates; **0** shared capacitor vias (**0** shared vias across all 96 G6 vias / all 99 GND pad assignments). |
| **3b** | Zero 0603/SMD Via-in-Pad (excl. `U0801.61`) | **PASS** | **0** G6 GND via centers (and **0** via drills) inside any non-`U0801.61` SMD pad bbox; **0** G5 signal vias inside any SMD pad bbox. |
| **3c** | `U0801` QFN-60 EP 3×3 Thermal Via Array | **PASS** | Exactly **9** `GND_ISO` vias (`0.60/0.30 mm`) on symmetric 3×3 grid `X∈{35.0,36.0,37.0}, Y∈{47.0,48.0,49.0}`, 100% OD enclosed within EP `[34.298,37.700]×[46.300,49.702]`; **0** signal vias inside EP. |
| **3d** | `CFILT` (`N_C0812`) Dedicated GND Via | **PASS** | `N_C0812.2` `(27.501, 45.700)` routed via dedicated unshared `CFILT_DEDICATED` via at **`(26.4, 45.7)`** (`0.60/0.30 mm`), exact stub length **`1.101 mm`** (`w=0.25 mm`). |
| **3e** | Via DFM (All 199 Vias) | **PASS** | **199/199** vias (`103` G5.1 + `96` G6): `min_drill = 0.30 mm >= 0.30 mm`, `min_od = 0.60 mm >= 0.60 mm` (`0` violations). |
| **3f** | SMD GND Stub Lengths (92 SMD Pads) | **PASS** | 86 `DEDICATED_VIA` pads: avg **`1.039 mm`**, max **`2.838 mm`** (`U0201.2`); all 91 non-EP SMD GND pads (incl. `U0801.47` inward gutter `0.730 mm` + 4× `J0101` `SHELL_THT_TIE` `0.720–2.420 mm`): avg **`1.059 mm`** (`1.048 mm` across all 92 incl. EP=0), max **`2.838 mm`** (`U0201.2`). **0** stubs `> 3.0 mm`. |
| **3g** | L2 Planes & 2 Mandatory L2 Cutouts | **PASS** | **0** barrier overlap: `VERSO2_L2_GND_OTG` (`Y<=21.75`) min clearance to `LEFT=0.250 mm`, `RIGHT=0.250 mm`, `PS_SLOT=3.100 mm`; `VERSO2_L2_GND_ISO` (`Y>=28.25` + `PS0501.3` tab `[12.45,15.55]×[25.55,28.25]`) min clearance to `LEFT=0.250 mm`, `RIGHT=0.250 mm`, `PS_SLOT=0.400 mm`. **16/16** `GND_OTG` vias strictly inside `GND_OTG` pour (min edge `1.550 mm`), **80/80** `GND_ISO` vias strictly inside `GND_ISO` pour (min edge `1.550 mm`), **7/7** THT GND pads inside respective pours. **0** GND vias in either cutout (`VREG_LX` min OD gap `1.150 mm`, `HV_499K` min OD gap `1.200 mm`). `VREG_LX` cutout `[33.2,34.5]×[40.4,44.1]` covers 100% of `L0801.1` & `MCU_VREG_LX`; `HV_499K` cutout `[40.8,51.0]×[91.3,93.7]` encloses 100% of `R1201.1/2`, `R1202.1/2`, and `VDIV_HV_MID`. |
| **4a** | G5.1 Regression — **TOPO-01** (Isolation Barrier) | **PASS** | **0** track hits & **0** via hits across G5.1+G6 on all 3 barrier rects (`LEFT`: track `1.550 mm` / via `5.300 mm`; `RIGHT`: track `0.150 mm` / via `0.950 mm`; `PS_SLOT`: track `0.869 mm` / via `7.466 mm`). Strict `HOST_OTG` ⊥ `ISO_MEAS` separation (**0** violations; outside `PS0501` notch `HOST_OTG max Y = 21.050 mm <= 22.0`, `ISO_MEAS min Y = 28.550 mm >= 28.0`; inside notch `HOST_OTG max Y = 23.981 mm <= 24.85`, `ISO_MEAS min Y = 28.550 mm >= 25.15`). |
| **4b** | G5.1 Regression — **TOPO-02** (`XTAL_12M`, `Y0901`, `VREG_LX`) | **PASS** | `XTAL_XIN` (`5.346 mm`), `XTAL_XOUT` (`4.605 mm`), `XTAL_XOUT_RAW` (`4.362 mm`) all **0-via L1**; **0** foreign signal intrusions into `Y0901` sanctuary (`[37.051,39.949]×[55.299,58.899]`, all layers); `MCU_VREG_LX` **`3.208 mm <= 5.0 mm`**, **0-via L1**. |
| **4c** | G5.1 Regression — **TOPO-03/04** (4 USB Diff Pairs) | **PASS** | All 4/4 USB diff pairs **0-via L1**, all skews **`<= 0.310 mm <= 1.0 mm`**: `DP_USB_OTG` `13.211/13.061 mm` (skew **`0.150 mm`**), `DP_USB_U_ISO` `2.803/2.990 mm` (skew **`0.187 mm`**), `DP_USB_D_ISO` `3.650/3.340 mm` (skew **`0.310 mm`**), `DP_USB_ISO` `11.502/11.357 mm` (skew **`0.145 mm`**). |
| **4d** | G5.1 Regression — **TOPO-05** (`ANA_HV_60V`, `ANA_HI_Z`, `SPI_ADC`) | **PASS** | **4/4** `ANA_HV_60V` nets and **12/12** `ANA_HI_Z` nets (incl. all **4/4** `ADC_AIN0N/0P/1P/2P`) **0-via L1**; all **7/7** `SPI_ADC` nets strictly `Y <= 69.600 mm <= 70.5 mm` (`ADC_SCK` max copper `69.600 mm`, center `69.300 mm`); min same-layer gap between sensitive `ANA_HI_Z` and `SPI_ADC`/`BUZZ` = **`3.780 mm >= 0.40 mm`**. |
| **4e** | G5.1 Regression — **TOPO-06** (`NT*` Bridges) | **PASS** | `reducer_pad_sync_report.json` confirms **3/3** persisted `isBridgingCopper=true` fills (`N_NT0101`, `N_NT0801`, `N_NT0802`), `0` warnings. Independent L1 clearance vs ALL G5.1+G6 tracks, vias & pads: **0** shorts / **0** violations — `N_NT0101` min gap **`0.449 mm`** (`USB_CC1`), `N_NT0801` min gap **`1.440 mm`** (G6 `GND_ISO` via), `N_NT0802` min gap **`1.726 mm`** (`N_C0812.1`). |
| **5** | Visual Audit (`g6_full.png` & `g6_layers.png`) | **PASS** | Both images inspected via `read_file`: transparent L1/L4 view with 0 Top/Bottom copper floods, sharp 6.0 mm notched L2 isolation barrier (`PS0501.3` tab cleanly separated from `PS_SLOT`), both L2 cutouts (`VREG_LX`, `499kΩ`) unobstructed, crisp symmetric `U0801` 3×3 EP thermal via array, clean `CFILT` dedicated via & `Y0901` sanctuary, and clean `N_NT0101` bridge with generous clearance to `USB_CC1`. |

---

## Audit Counts & Final Verdict

- **PASS**: `18`
- **WARN**: `0`
- **FAIL**: `0`

**`VERDICT: PASS`**
