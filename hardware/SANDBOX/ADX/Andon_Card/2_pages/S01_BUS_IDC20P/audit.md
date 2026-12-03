<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Independent Gate 2 (Phase 2) PDF Schematic Audit Report — `S01_BUS_IDC20P`

## 1. Audit Metadata & Executive Verdict

| Field | Value |
| :--- | :--- |
| **Page ID / Folder** | `S01` / `2_pages/S01_BUS_IDC20P` |
| **Architecture Revision** | `v2.1` (Updated: `VBUS` isolated to 30V–45V silicon only; `F_GND_LEFT` visual fix) |
| **3M Parent Component** | `CN0101` — BOOMELE `2.54-2*10PStraight Header` (`C9039`, 20P THT) |
| **Child Components** | `N_D0101` (`SMF12A`, `C178259`), `C0101` (`CL21A106KAYNNNE` 10 µF 25V X5R, `C15850`) |
| **Reducer Pads (`NT*`)** | `0` |
| **Intentional N.C. Pins** | `2` (`CN0101.9` [`P06/I2C_SCL`], `CN0101.10` [`P07/I2C_SDA`]) |
| **R9 `sheet.json` SHA-256** | `ac0d3ead41e6da95588cb7d117c855aeca8f43854628bd8d23dba20972c31956` (**`[FRESH]`** vs `project_ref.json`) |
| **Audit Rubric** | `pbp_audit_playbook.md` v3.0 (Phase 2 / P2-01..P2-07), `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `ADX-BUS-SPEC-v5.0` |
| **Primary PDFs Audited** | `C9039_2.54-2_10PStraight_Header.pdf` (visual), `C178259_SMF12A.pdf` (visual), `C15850_CL21A106KAYNNNE.pdf`, `C191884_TPS54202DDCR.pdf`, `C174327_TPS7B6950DBVR.pdf` |
| **Summary Counts** | **`FAIL: 0` / `WARN: 1` / `PASS: 6`** (across P2-01..P2-07) |
| **Overall Verdict** | **`PASS WITH NOTES`** |
| **Gate Status** | **`CLEARED`** |

### Remediation Closure Table (v2.0 → v2.1)

| Tracking ID | Prior Finding | v2.1 Verification Evidence (Primary Files & PDFs) | Closure Status |
| :--- | :--- | :--- | :---: |
| **`FAIL-S01-01`** | `SMF12A` (`V_C = 19.9 V`) overstressed 5V-class silicon previously on `VBUS` | Exhaustive 16-page `sheet.json` scan confirms **only** `U0201` (`TPS54202DDCR`, `30 V` AMR, SLVSD26A §6.1 p.4) and `U1601` (`TPS7B6950DBVR`, `45 V` AMR / `40 V` op, SLVSDI2 §6.1 p.4) plus 25V/50V MLCCs (`C0101`, `N_C0201`, `N_C0202`, `N_C1601`) connect to `VBUS` / `VBUS_BUCK_IN` / `VBUS_LED_IN`. `U0601` (`6.5 V` AMR) and `LED0701–0901` (`5.5 V` AMR) are strictly downstream of `U1601` on regulated `VBUS_LED` (`<= 5.15 V`). | **CLOSED** |
| **Visual Fix (`F_GND_LEFT`)** | `F_GND_LEFT` flag overlap near left bus signals | Verified directly in `S01_BUS_IDC20P/schematic.png`: `F_GND_LEFT` at `(375, 535)` is cleanly separated above `ADX_P04_BMC_CTRL` with zero collision. *(Note: a separate new overlap on the bottom note vs `F_GND_N_D0101_2` is logged as `WARN-S01-01` below.)* | **CLOSED** |

---

## 2. Detailed Audit Findings (P2-01 to P2-07)

### P2-01: Pinout, Package & Chirality Verification — **`PASS`**
- **`CN0101` (`C9039`, `2.54-2*10PStraight Header`, `IDC-TH_HORNBUCKLE-2.54MM-20`)**:
  - Verified all 20 pins in `netlist.json` and `netlist_verify.json` against `docs/spec/ADX_PINOUT.md` (ADX-BUS-SPEC-v5.0 §2–3) and `C9039_2.54-2_10PStraight_Header.pdf` p.1 (visual read):
    - Odd Row (`dy = -1.27 mm`): `1=GND`, `3=GND`, `5=GND`, `7=ADX_P04_BMC_CTRL` (`P04/UART_TX`), `9=NC` (`P06/I2C_SCL`), `11=GND`, `13=ADX_P09_SPI_MOSI` (`P09/SPI_MOSI`), `15=ADX_P11_SPI_SCK` (`P11/SPI_SCK`), `17=VBUS`, `19=VBUS`.
    - Even Row (`dy = +1.27 mm`): `2=ADX_P01_EXT_SW` (`P01/AIN`), `4=ADX_P02_BUZZER` (`P02/EXTCLK`), `6=ADX_P03_LED_DATA` (`P03/UART_DE`), `8=ADX_P05_W5500_RST` (`P05/UART_RX`), `10=NC` (`P07/I2C_SDA`), `12=ADX_P08_W5500_CS` (`P08/SPI_CS`), `14=ADX_P10_SPI_MISO` (`P10/SPI_MISO`), `16=GND` (VBUS short-circuit barrier wall), `18=VBUS`, `20=VBUS`.
  - PCB pad geometry (`parts.sqlite`): 20 THT pads (`1.524 × 1.524 mm`), `2.54 mm` pitch (`X = -11.43 .. +11.43 mm`, span `B = 22.86 mm`, matching `C9039` PDF p.1 `PIN=20: B = 22.86 ± 0.2 mm`, `A = 44.46 ± 0.4 mm`, `A1 = 34.66 mm`, drill `Φ1.00 mm`).
- **`N_D0101` (`C178259`, Jingdao `SMF12A`, `SOD-123F_L2.8-W1.8-LS3.7-RD`)**:
  - `C178259_SMF12A.pdf` p.1 Pinning Table (visual read): **`Pin 1 = Cathode` (cathode band)**, **`Pin 2 = Anode`**.
  - `netlist.json`: `Pin 1 (C) -> VBUS`, `Pin 2 (A) -> GND`. Unidirectional polarity is **100% correct** (reverse-biased in normal positive `VBUS` operation; forward-clamps negative transients).
  - Footprint pads (`parts.sqlite`): `1.001 × 1.199 mm` at `dx = ±1.651 mm` (center-to-center `3.302 mm`, span `4.303 mm`), well aligned to `C178259_SMF12A.pdf` p.4 SOD-123FL package (`HE = 3.5–3.8 mm`, `e = 0.8–1.1 mm`, `g = 0.7–0.9 mm`, rec pad `1.2 × 1.2 mm`, gap `2.0 mm`).
- **`C0101` (`C15850`, Samsung `CL21A106KAYNNNE`, `C0805`)**:
  - Non-polarized MLCC (`Pin 1 -> VBUS`, `Pin 2 -> GND`). Pads `1.410 × 1.349 mm` at `dx = ±1.001 mm` (`parts.sqlite`).

### P2-02: Electrical Stress, Protection Coordination & Transient Analysis — **`PASS`**
- **Cross-Page `VBUS` Protection Coordination (`FAIL-S01-01` Verification)**:
  - `N_D0101` (`SMF12A`, `C178259_SMF12A.pdf` p.1–2 Table 1): `V_RWM = 12 V`, `V_BR = 13.3–14.7 V` (`@ 1 mA`), `I_R <= 2.5 µA` (`@ 12 V`), **`V_C = 19.9 V max` (`@ I_PP = 10.1 A`, `10/1000 µs`)**, `P_PPM = 200 W` (`T_A = 25°C`), `I_FSM = 20 A` (`8.3 ms` half-sine).
  - Exhaustive audit of **all 16 sheets (`S01`–`S16`)** confirms EVERY device exposed to `VBUS` (directly or via `NT0201`/`NT1601`) survives `V_C = 19.9 V`:
    - **Active Silicon #1 (`S02` `U0201`, TI `TPS54202DDCR`)**: `V_IN` rec op `4.5–28 V`, **AMR `-0.3 to 30 V`** (`C191884_TPS54202DDCR.pdf` §6.1 p.4) → **`+10.1 V` margin** (`66.3%` of AMR during peak 10/1000 µs surge).
    - **Active Silicon #2 (`S16` `U1601`, TI `TPS7B6950DBVR`)**: `IN` rec op `4.0–40 V`, **AMR `-0.3 to 45 V` (`200 ms`)** (`C174327_TPS7B6950DBVR.pdf` §6.1/§6.3 p.4) → **`+20.1 V` margin to continuous 40V op**, **`+25.1 V` margin to 45V AMR** (`44.2%` of AMR).
    - **Zero 5V/6.5V-class silicon on `VBUS`**: `U0601` (`6.5 V` AMR) and `LED0701–0901` (`5.5 V` AMR) are strictly downstream of `U1601` on regulated `VBUS_LED` (`<= 5.15 V`).
    - **Passives on `VBUS` / `VBUS_BUCK_IN` / `VBUS_LED_IN`**:
      - `C0101` (`S01`, `10 µF 25 V X5R`): `22.0%` at `5.5 V` steady; `79.6%` at `19.9 V` transient clamp (`< 100%`).
      - `N_C0201` (`S02`, `10 µF 25 V X5R`): `22.0%` steady; `79.6%` peak clamp.
      - `N_C0202` (`S02`, `100 nF 50 V X7R`): `11.0%` steady; `39.8%` peak clamp.
      - `N_C1601` (`S16`, `4.7 µF 50 V X7R`): `11.0%` steady; `39.8%` peak clamp.
- **Connector Current & Contact Resistance (`CN0101`, `C9039` PDF p.1)**:
  - Rated `3 A AC/DC` per pin, contact resistance `<= 20 mΩ`, insulation `>= 1000 MΩ`, dielectric withstanding `550 V AC/min`.
  - 4 parallel `VBUS` pins (17–20) provide `12 A` combined rating (`4×–6×` margin over `2.0–3.0 A` ADX-BUS max; `30×` over `~0.40 A` Card draw). Parallel resistance `<= 5 mΩ` → `<= 2.0 mV` drop / `0.8 mW` loss at `0.40 A` (`<= 15 mV` / `45 mW` at `3.0 A`).
- **Reverse-Polarity & Hot-Plug Transient**:
  - Unidirectional `SMF12A` clamps negative transients to `~-1 V` (`I_FSM = 20 A`), while `C0101` (`10 µF`) + `N_C0201` (`10 µF`) + `N_C1601` (`4.7 µF`) damp ribbon-cable hot-plug LC ringing well below `SMF12A` breakdown (`13.3 V min`).

### P2-03: Micro-Gate Artifacts & Integrity — **`PASS`**
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 11`, `actualNetCount: 11`, `errors: []`.
- `drc.json`: `0` errors, `0` floating pins. The `9` `SHOWDANDLING` warnings (`$1N6`..`$1N14`) correspond 1:1 to the 9 standalone cross-page NetPorts on `S01` (`ADX_P01..P05`, `ADX_P08..P11`) — expected on an isolated single sheet and verified to close at Phase 3 integration.
- `bom.csv`: Exactly `3` rows (`C0101`, `CN0101`, `N_D0101`), `0` `NT*` leaks, 100% match to `sheet.json` and `parts.sqlite`.
- R9 SHA-256 freshness: Live SHA-256 of `2_pages/S01_BUS_IDC20P/sheet.json` (`ac0d3ead41e6da95588cb7d117c855aeca8f43854628bd8d23dba20972c31956`) matches `project_ref.json` (`[FRESH]`).
- Intentional NC: `CN0101.9` and `CN0101.10` documented in `sheet.json`, `net: ""` in `netlist.json`, native green `×` verified in `schematic.png`.

### P2-04: Visual & Schematic Quality (`schematic.png`) — **`WARN`** (`WARN-S01-01`)
- `F_GND_LEFT` at `(375, 535)` is cleanly placed and completely unobstructed — v2.1 fix verified.
- All pin numbers, NetPort directions, component designators, values, LCSC IDs, green `×` NC flags on Pins 9/10, and `N_D0101` cathode-up polarity are clear and readable.
- **`WARN-S01-01` (Minor Text/Symbol Overlap)**: The bottom note placed at `(150, 260)` (`ADX-BUS v5.0: Pin 16 GND barrier wall, Pins 17-20 VBUS (4.5~5.5V, 2A). SMF12A (Vc=19.9V) coordinates w/ 30V Buck (S02) & 45V LED LDO (S16). P06/P07 NC.`) extends across `X ≈ 640` and **directly overlaps the ground bars of `F_GND_N_D0101_2` (`GND` flag at `(640, 275)`)**, crossing through `P06/P07`. Non-electrical cosmetic defect only; recommend moving the note down to `y = 230` (or wrapping into 2 lines) at next editorial opportunity.

### P2-05: Architecture & Naming Contract — **`PASS`**
- 3M Parent compliant: 1 parent (`CN0101`, 20P >= 3) + two 2-pin children (`N_D0101`, `C0101`).
- `pbp_naming_convention` v1.0 compliant: `CN0101` (untagged parent `EE=01`), `N_D0101` (`N_` near-entry surge TVS), `C0101` (`PP=01`, unique tag-stripped base).
- NetPorts (`P_ADX_P01_EXT_SW` IN, `P_ADX_P10_SPI_MISO` IN, 7× OUT) match `architecture_contract.md` §5 100%.
- `One Net, One Rule`: `VBUS` (`POWER_2A` min `1.20 mm`) pads: `CN0101` `1.524 mm`, `C0101` `1.349 mm`, `N_D0101` `1.199 mm` (`1.20 mm` nom; note `0.001 mm` EasyEDA rounding recorded for G3 check).

### P2-06: Thermal, Derating & Environmental — **`PASS`**
- System ambient `0~+70°C` comfortably covered by all parts:
  - `CN0101` (`C9039` PDF p.1): `-55°C ~ +105°C`.
  - `N_D0101` (`C178259_SMF12A.pdf` p.1 & Fig. 2 p.3): `-55°C ~ +150°C`, `R_θJA = 180 °C/W`. Linear surge derating at `T_A = 70°C`: `(150 - 70) / (150 - 25) = 64.0%` → `P_PPM(70°C) = 128.0 W`, `I_PP(70°C) = 6.46 A` (ample for ribbon-cable EFT/surge).
  - `C0101` (`C15850_CL21A106KAYNNNE.pdf` p.5): `-55°C ~ +85°C` (X5R, ±15%), `15°C` margin above `+70°C`.

### P2-07: Downstream Handoffs (G3–G9) — **`PASS`**
1. **CRITICAL PCBA / Reflow Constraint (`C9039` PDF p.1)**: `CN0101` PBT UL94V-0 housing is rated **`+220°C, 10 s max` soldering temperature** — it **CANNOT** survive standard `245–260°C` Pb-free SMT reflow! Must be assembled via post-reflow wave/selective or hand soldering (THT).
2. **Mechanical Keepout (`C9039` PDF p.1 & `parts.sqlite`)**: Body `44.46 × 8.0 mm` (H `17.0 / 21.6 mm` closed/latch); open ejector latches swing to **`~58 mm` width** (`±29 mm` from center `(44.0, 51.0)`). Keep tall parts and silkscreen clear of latch swing zone.
3. **ADX-BUS v5.0 Surge & Power Topology**:
   - Place `CN0101 → N_D0101 → C0101` in strict series order along the `VBUS` entry path with minimal inductance to L2 GND.
   - Bond `CN0101` Pins `17, 18, 19, 20` into a solid `2 × 2` copper island (`ADX_PINOUT.md` §4.1); bond `Pins 1, 3, 5` into a solid coplanar GND guard pour (§4.4).
   - Silkscreen MUST print **`ADX-BUS v5.0`** (v4.x incompatibility warning) and **`4.5V~5.5V`** (§1, §5.5).
4. **3D Height Check (`C15850` PDF p.5)**: `CL21A106KAYNNNE` thickness code `Y` = `1.25 ± 0.20 mm` (**max `1.45 mm`** vs EasyEDA 3D model `1.3 mm`).
5. **Pad-Width Rounding Check (G3)**: `N_D0101` pad long side measures `1.199 mm` vs `POWER_2A` `minWidth = 1.20 mm`; verify EasyEDA pad-exit DRC passes cleanly (or confirm `1.199 mm` tolerance in `net_rules.json`).

---

## 3. Verification Calculations Summary
- **TVS Surge Derating (`70°C`)**: `Derate = (150 - 70)/(150 - 25) = 64.0%` → `P_PPM = 200 × 0.64 = 128.0 W`, `I_PP = 10.1 × 0.64 = 6.46 A`.
- **Protection Coordination Margins (`V_C = 19.9 V`)**:
  - `TPS54202` (`30 V` AMR): `+10.1 V` (`66.3%` stress)
  - `TPS7B6950` (`45 V` AMR / `40 V` op): `+25.1 V` to AMR / `+20.1 V` to op (`44.2%` of AMR)
  - `C0101` (`25 V`): `5.5/25 = 22.0%` steady, `19.9/25 = 79.6%` peak surge
- **VBUS 4-Pin Drop**: `R_par <= 20 mΩ / 4 = 5 mΩ` → `@0.40 A`: `ΔV <= 2.0 mV`, `P <= 0.8 mW`.

---

## 4. Independent Audit Sign-Off Declaration
- **Counts**: `FAIL: 0` | `WARN: 1` (`WARN-S01-01` cosmetic bottom-note overlap on `F_GND_N_D0101_2`) | `PASS: 6`
- **Overall Verdict**: **`PASS WITH NOTES`**
- **Gate 2 Status**: **`CLEARED`**
- **Sign-Off**: Independently audited from primary `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `project_ref.json`, `schematic.png`, `parts.sqlite`, all 16 sheets (`VBUS` cross-check), and original manufacturer PDF datasheets on disk. `FAIL-S01-01` is verified 100% resolved. Zero electrical, thermal, safety, or data-integrity defects remain.
