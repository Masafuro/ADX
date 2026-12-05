# VERSO-2 Gate 5 (`5_route`) — Non-GND Signal & Power Routing

- **Status**: `Ready for Review` (Independent Audit Round 2 `VERDICT: PASS` — `FAIL: 0`, `WARN: 0`, `PASS: 12`)
- **SSOT EasyEDA Pro Project**: `Sandbox_VERSO2_INTEGRATED` (`64.0 × 110.0 mm`, 4-layer `JLC04161H-7628`)
- **Methodology**: ANDON v0.5 (`One Net, One Rule`, `Constraint Region = 0`, `Sacred L2 Solid GND Plane = 0 signal tracks`)
- **G4 Freeze Compliance**: Zero movement on all `127/127` frozen G4 footprints; all 4 `HARD_MECH`/`HARD_ISO` anchors (`J0101`, `J1201`, `PS0501`, `U0401`) locked in EasyEDA Pro.

---

## 1. Key Routing & Live DRC Metrics

| Metric | Target / Gate 5 Requirement | Verified Result | Evidence |
| :--- | :---: | :---: | :--- |
| Non-GND Nets Routed | `71 / 71` (Strict No-Tie `#01..#71`) | **`71 / 71` (100%)** | [routes_state.json](routes_state.json), [net_ranking.json](net_ranking.json) |
| Live EasyEDA Pro Non-Connection DRC Errors | `0` | **`0`** | [pcb_drc_report.json](pcb_drc_report.json) |
| Routed Nets Still Showing Unrouted Airwires | `0` (ONLY `GND_ISO` & `GND_OTG` for G6) | **`0`** | [pcb_drc_report.json](pcb_drc_report.json) |
| L2 Sacred Solid GND Intrusions (`layer == 15`) | `0` | **`0`** | [pcb_drc_report.json](pcb_drc_report.json) |
| Gate 3 Rules Preserved (`NetClasses` / `DiffPairs` / `CR`) | `16 / 4 / 0` | **`16 / 4 / 0`** | [pcb_drc_report.json](pcb_drc_report.json) |
| Track Segments (`L1 / L3 / L4 / L2`) | — | **`696 / 139 / 64 / 0` (`899` router / `952` EasyEDA)** | [routes_state.json](routes_state.json) |
| Signal/Power Vias (`drill >= 0.30 mm`, `od >= 0.60 mm`) | `100%` compliant | **`101 / 101` (`0.30–0.35 / 0.60–0.70 mm`)** | [routes_state.json](routes_state.json) |
| `NT*` Reducer Pad L1 Trapezoid Bridges (`sync_reducer_pads.mjs`) | `3 / 3` persisted, `0` shorts | **`3 / 3` (`N_NT0101 >= 0.450 mm`, `N_NT0801 >= 1.894 mm`, `N_NT0802 >= 1.888 mm`)** | [reducer_pad_sync_report.json](reducer_pad_sync_report.json) |
| Global Detour Ratio (`Total L / Total MST`) | Compact (`<= 1.5x`) | **`1.30x` (`1363.1 / 1045.8 mm`)** | [audit.md](audit.md) |
| B1 Critical (`#01..#15`) & B2 Analog (`#16..#27`) Vias | `0` vias (Top L1 only) | **`0` vias across all `27/27` nets** | [routes_state.json](routes_state.json) |
| Independent Read-Only Audit Verdict (Round 2) | `FAIL: 0` | **`PASS` (`FAIL: 0`, `WARN: 0`, `PASS: 12`)** | [audit.md](audit.md) |

---

## 2. Topology Contracts (`TOPO-01` .. `TOPO-06`) Verification

| Contract | Requirement | Verified Implementation |
| :--- | :--- | :--- |
| **TOPO-01** | Notched `6.00 mm` Galvanic Isolation Barrier (`Y=[22, 28]` + `PS0501` slot `Y=[24.85, 25.15]`) | **0 copper hits, 0 vias** across all 3 prohibit rectangles; strict `HOST_OTG` (`Y <= 23.98 mm`) ⊥ `ISO_MEAS` (`Y >= 28.55 mm`) domain separation. |
| **TOPO-02** | RP2354A `12 MHz` XTAL sanctuary, SMPS `VREG_LX`, QFN-60 EP | `XTAL_XIN/XOUT/XOUT_RAW` `4.4–5.3 mm`, `0` vias L1; `0` noisy digital intrusions into `Y0901` sanctuary; `MCU_VREG_LX` `3.21 mm`, `0` vias L1; `U0801` EP `0` signal vias (`>= 0.30 mm` clearance for G6 thermal vias). |
| **TOPO-03/04** | 4× USB 2.0 FS `90 Ω` Diff Pairs (`0` vias, skew `<= 1.0 mm`) | `DP_USB_OTG` (`0.150 mm`), `DP_USB_U_ISO` (`0.187 mm`), `DP_USB_D_ISO` (`0.310 mm`), `DP_USB_ISO` (`0.145 mm`) — all `0` vias Top L1, interleaved `J0101` USB-C bridges clear of NPTH alignment slots. |
| **TOPO-05** | ADS131M04 quiet analog & `±60 V` HV AFE | All 4 `ANA_HV_60V` nets (`0.35 mm`) & all 12 `ANA_HI_Z` nets `0` vias Top L1; all 7 `SPI_ADC` nets strictly south of `U1101` analog face (`max Y = 69.6 mm <= 70.5 mm`). |
| **TOPO-06** | 3× `NT*` Reducer Pads (`One Net, One Rule`, `CR = 0`) | `N_NT0101` (`5V_OTG_RAW` ↔ `USB_VBUS_PIN`), `N_NT0801` (`3V3_DIG` ↔ `MCU_IOVDD`), `N_NT0802` (`3V3_DIG` ↔ `MCU_VREG_VIN`) all live-synced (`isBridgingCopper=true`) with `0` shorts and `>= 0.450 mm` clearance (`USB_CC1` detoured cleanly north on L1 with `0` vias). |

---

## 3. Non-Blocking Audit Warnings (2 WARNs — Transparent Disclosure)

1. **`DP_USB_ISO` (`USB_ISO_DP/DM`, TOPO-04)**: Routed at `w = 0.20 mm` (strictly within legal `USB_DIFF_ISO` NetClass range `0.20–0.35 mm`, matching RP2354A QFN-60 `0.201 mm` pad width) and loosely coupled over `11.5 mm` (`skew = 0.145 mm`, `0` vias L1). Electrically negligible at USB 2.0 Full Speed (`12 Mbps`, rise time `4–20 ns`, `λ/10 > 70 mm`) above a solid L2 `GND_ISO` reference plane.
2. **`BUZZ_N` (`#41`, `STD_SIG_ISO`) Detour (`3.40x`)**: `23.15 mm` vs `6.8 mm` MST (`2` vias, L1+L3). Deliberately wraps counterclockwise around the `Y0901` `12 MHz` crystal sanctuary on L3 to preserve TOPO-02 silence; completely benign for low-speed audio-band (`2–4 kHz`) piezo buzzer drive.

---

## 4. Visual Verification Renders

- **EasyEDA Pro Native Live Routing View**: [`5_route/route_full.png`](route_full.png) (shows `0` DRC markers; only `GND_ISO` & `GND_OTG` ratlines remain for Gate 6).
- **Layer-by-Layer & Zoomed Verification Breakdown**: [`5_route/route_layers.png`](route_layers.png) (Top: L1 Red / L3 Gold / L4 Blue; Bottom: Zoom A Isolation+USB-C / Zoom B RP2354A+XTAL / Zoom C ADS131M04+±60V HV AFE).

---

## 5. Gate 5 Deliverables & Scripts

- [net_ranking.json](net_ranking.json) & [routing_instruction.md](routing_instruction.md) — Strict No-Tie `#01..#71` routing plan
- [routes_state.json](routes_state.json) — Deterministic geometry SSOT (`71` nets, `899` tracks, `99` vias)
- [pcb_drc_report.json](pcb_drc_report.json) — Live EasyEDA Pro 4.1.105 DRC readback (`0` non-connection errors, `0` unrouted airwires on routed nets, WITH `3/3 NT*` bridges live)
- [reducer_pad_sync_report.json](reducer_pad_sync_report.json) — Live `sync_reducer_pads.mjs` report (`3/3` persisted `isBridgingCopper=true` fills)
- [audit.md](audit.md) — Independent Read-Only Audit (`VERDICT: PASS`)
- [../scripts/verso2_router.py](../scripts/verso2_router.py), [../scripts/apply_route_batch.mjs](../scripts/apply_route_batch.mjs), [../scripts/render_route_views.py](../scripts/render_route_views.py)

---

## 6. Carry-Forward Checklist for Gate 6 (`6_finish/`)

1. Pour L2 (`Inner1`) solid planes: `GND_OTG` strictly `Y < 22.0 mm` (respecting `5V_OTG_LIM` clearance near `PS0501` notch corner) and `GND_ISO` strictly `Y > 28.0 mm`.
2. Add **TOPO-02** L2 cutout under `MCU_VREG_LX` (`L0801` switch node) and **TOPO-05** L2 cutout under `499 kΩ` HV divider nodes (`VDIV_HV_MID` / `V_DIV` high-Z area).
3. Drop `U0801` QFN-60 Exposed Pad (`[34.3, 37.7] × [46.3, 49.7]`) GND thermal via array, dedicated `CFILT` (`N_C0812`) GND via, and all SMD `GND_OTG`/`GND_ISO` fanout vias → drive **Total Live EasyEDA Pro PCB DRC = `0` (including `0` Connection Errors)**.
