# VERSO-2 Gate 5 (`5_route`) — Independent Read-Only Audit Report (Round 2)

- **Audit Timestamp**: `2026-12-05T05:27Z`
- **Auditor Subagent**: `Independent Auditor G5 R2 NT-Sync` (Read-Only `research`, Conversation `47e1209a-8e63-49e1-99dd-b0c712594f63`)
- **Scope**: Quantitative on-disk verification after the `N_NT0101` bridge-copper `USB_CC1` detour fix and live `sync_reducer_pads.mjs` integration (`3/3 NT*` L1 trapezoidal bridging coppers persisted before Live DRC).
- **Artifact Timestamps (UTC, monotonic)**: `routes_state.json` `05:21:43Z` → `reducer_pad_sync_report.json` `05:22:08Z` → `pcb_drc_report.json` & `route_full.png` `05:22:17Z` → `route_layers.png` `05:23:12Z`.

---

## Audit Summary Table (Round 2)

| # | Check Item | Status | Quantitative Evidence (On-Disk) |
| :-: | :--- | :-: | :--- |
| **1a** | **R9 Freshness (`source_sheets_sha256`)** | **PASS** | `18/18` SHA-256 exact match across `pcb_drc_report.json`, `project_ref.json`, `preplace_report.json` (and `18/18` across `net_rules.json`, `net_ranking.json`, `preplace_plan.json`). |
| **1b** | **R9 Anchor Freeze (`lockedAnchors`)** | **PASS** | `pcb_drc_report.json["lockedAnchors"] == ["J0101", "J1201", "PS0501", "U0401"]`. |
| **2a** | **Routing State & Sacred L2 (`routes_state.json`)** | **PASS** | `routed_count = 71/71` non-GND nets; `899` tracks: **L1 (ID 1) = 696**, **L2 (ID 15) = 0**, **L3 (ID 16) = 139**, **L4 (ID 2) = 64**; `101` vias; `0` global track-to-track shorts. |
| **2b** | **Live PCB DRC (`pcb_drc_report.json`)** | **PASS** | `routedNetCount = 71`, `nonConnDrcCount = 0`, `l2SignalTrackCount = 0`, `preservedNetClassCount = 16`, `preservedDiffPairCount = 4`, `savedViaCount = 101`, `savedTrackCount = 952` (EasyEDA save splits), `unroutedByNet = {"GND_ISO": 74, "GND_OTG": 23}` (`0` routed nets unrouted). |
| **2c** | **Via DFM (`drill >= 0.30`, `od >= 0.60 mm`)** | **PASS** | `101/101` (100%) compliant: `69`× `(0.30 / 0.60 mm)`, `24`× `(0.30 / 0.65 mm)`, `8`× `(0.35 / 0.70 mm)` (`min drill = 0.30 mm`, `min od = 0.60 mm`). |
| **3a** | **TOPO-06 Live Reducer Sync (`NT*`)** | **PASS** | `reducer_pad_sync_report.json`: `mode="sync"`, `detectedCount=3`, `readyCount=3`, `createdCount=3`, `patchedCount=3`, `persistedManagedCount=3`, `warnings=[]`. All 3 fills persisted on L1 with `isBridgingCopper=true` & exact net pairs (`N_NT0101`: `5V_OTG_RAW`/`USB_VBUS_PIN`, `N_NT0801`: `3V3_DIG`/`MCU_IOVDD`, `N_NT0802`: `3V3_DIG`/`MCU_VREG_VIN`). `pcb_drc_report.json["reducerPadSync"]`: `detectedCount=3`, `patchedCount=3`. |
| **3b** | **TOPO-06 Exact Trapezoid Bridge Clearance** | **PASS** | **0 shorts, 0 clearance violations** across all 3 `NT*` L1 trapezoids (and pad rects) vs all foreign L1 tracks, vias, and L1/THT pads:<br>• `N_NT0101` (`req=0.25 mm`): min gap = **`0.4504 mm`** (L1 `USB_CC1`; pad-rect min `0.4498 mm`)<br>• `N_NT0801` (`req=0.20 mm`): min gap = **`1.8939 mm`** (`N_C0812.2` `GND_ISO`)<br>• `N_NT0802` (`req=0.20 mm`): min gap = **`1.8882 mm`** (`N_C0812.1` `MCU_VREG_AVDD`) |
| **4a** | **TOPO-01 Notched Isolation Barrier & Domains** | **PASS** | `0` track/via copper hits on all 3 prohibit rects (`LEFT` min `1.5500 mm`, `RIGHT` min `0.1500 mm`, `PS_SLOT` min `0.8690 mm`). Strict domain split: `HOST_OTG` max copper `Y = 23.9810 mm` (`5V_OTG_LIM`), `ISO_MEAS` min copper `Y = 28.5500 mm` (`5V_ISO`); outside PS0501: `20.7500 mm` vs `29.5710 mm` (`8.8210 mm` gap). |
| **4b** | **TOPO-02 XTAL_12M, Y0901, VREG_LX, U0801 EP** | **PASS** | `XTAL_12M`: 0-via L1 (`XIN=5.346`, `XOUT=4.605`, `XOUT_RAW=4.362 mm`). `Y0901` sanctuary: `0` foreign intrusions on all layers (min gap `0.5610 mm` `ADC_CS_N`). `MCU_VREG_LX`: 0-via L1, `3.208 mm <= 5.0 mm`. `U0801` EP (`3.401×3.401 mm`): `0` signal vias inside EP (closest via `MCU_DVDD_1V1` at `0.3005 mm` outside). |
| **4c** | **TOPO-03/04 USB Diff Pairs (4 Pairs)** | **PASS** | All 4 pairs 0-via L1, skew `<= 1.0 mm`:<br>• `DP_USB_OTG`: `13.211 / 13.061 mm`, skew = **`0.150 mm`**<br>• `DP_USB_U_ISO`: `2.803 / 2.990 mm`, skew = **`0.187 mm`**<br>• `DP_USB_D_ISO`: `3.650 / 3.340 mm`, skew = **`0.310 mm`**<br>• `DP_USB_ISO`: `11.502 / 11.357 mm`, skew = **`0.145 mm`** |
| **4d** | **TOPO-05 ANA_HV_60V, ADC ANA_HI_Z & SPI_ADC** | **PASS** | All 4 `ANA_HV_60V` nets 0-via L1 (`4.500–27.863 mm`); all 4 ADC `ANA_HI_Z` nets 0-via L1 (`7.808–25.922 mm`); all 7 `SPI_ADC` nets strictly `Y <= 70.5 mm` (`max Y center = 69.300 mm`, `max Y copper edge = 69.600 mm` on `ADC_SCK`; all other 6 nets `<= 68.218 mm`). |
| **5** | **Visual Verification (`route_full.png` & `route_layers.png`)** | **PASS** | Confirmed via `read_file`: Zoom A shows `N_NT0101` L1 tapered bridge copper completely clear of the detoured red L1 `USB_CC1` trace arching above at `Y=13.5–14.2 mm` (gold trace in XY projection is `5V_OTG_RAW` on L3/ID16). `route_full.png` confirms notched barrier intact and airwires solely on unpoured GND nets. |

---

## Detailed TOPO-06 Bridge Polygon Clearance Breakdown

| Ref | Net Pair (`w1 -> w2`) | Persisted Fill ID (L1) | Req Clr (mm) | Min Foreign L1 Track Gap (mm) | Min Foreign Via Gap (mm) | Min Foreign L1/THT Pad Gap (mm) | **Overall Min Copper Gap (mm)** | Shorts / Viols |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | :-: |
| `N_NT0101` | `5V_OTG_RAW` ↔ `USB_VBUS_PIN` (`1.50 -> 0.30 mm`) | `689c258433e71c65` | `0.25` | `0.4504` (`USB_CC1`) | `6.7618` (`USB_CC2`) | `2.3148` (`J0101.20`) | **`0.4504`** | `0 / 0` |
| `N_NT0801` | `3V3_DIG` ↔ `MCU_IOVDD` (`0.40 -> 0.20 mm`) | `3e45932871654162` | `0.20` | `2.9331` (`MCU_DVDD_1V1`) | `2.9187` (`MCU_VREG_AVDD`) | `1.8939` (`N_C0812.2`) | **`1.8939`** | `0 / 0` |
| `N_NT0802` | `3V3_DIG` ↔ `MCU_VREG_VIN` (`0.40 -> 0.20 mm`) | `26ba5371d079ec7b` | `0.20` | `2.7415` (`MCU_VREG_AVDD`) | `5.1050` (`MCU_VREG_AVDD`) | `1.8882` (`N_C0812.1`) | **`1.8882`** | `0 / 0` |

*(Additional check: detoured `USB_CC1` also maintains `>= 0.2910 mm` gap to all other foreign L1 tracks, closest being `USB_OTG_DM` with `req = 0.25 mm`.)*

---

## Final Counts & Verdict (Round 2)

- `FAIL: 0`
- `WARN: 0`
- `PASS: 12`

**`VERDICT: PASS`**

---

## Audit Revision History
- **Round 1 (`04:58Z`, `a32ff033`)**: `PASS` (`FAIL: 0 / WARN: 2 / PASS: 16`) — Human Director (`masafuro`) subsequently caught `USB_CC1` passing through the unpoured `N_NT0101` bridge gap (ANDON catch!).
- **Round 2 (`05:27Z`, `47e1209a`)**: Added automatic `NT*` L1 bridge keepout to `verso2_router.py`, integrated live `sync_reducer_pads.mjs` into `apply_route_batch.mjs` (`3/3 NT*` bridges persisted BEFORE Live DRC), verified `0` Live DRC errors and `>= 0.4504 mm` clearance on `N_NT0101` → **`PASS` (`FAIL: 0 / WARN: 0 / PASS: 12`)**.
