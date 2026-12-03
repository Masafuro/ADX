<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 (Phase 2) Independent PDF Schematic Audit — `S08_LED2_MID`

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project / Architecture** | `ADX Andon CARD` (v2.0 — 1×3 Classic Patlite Serial RGB LED Column) |
| **Page ID / Folder** | `S08` / `2_pages/S08_LED2_MID` |
| **3M Parent Component** | `LED0801` — XINGLIGHT `XL-5050RGBC-2812B` (`LCSC: C2843785`, `SMD5050-4P`) |
| **Companion Components** | `N_C0801` — YAGEO `CC0603KRX7R9BB104` (`LCSC: C14663`, `100nF ±10% 50V X7R 0603`) |
| **Upstream Context Checked** | `S07_LED1_TOP` (`LED0701.2 → LED1_TO_LED2`) & `S06_LVL_SN74LVC1T45` (`NT0601 → VBUS_LED`, `C0603 10µF`) |
| **Audit Standard** | PBP v3.0 (`pbp_audit_playbook.md` §2 `P2-01`–`P2-07`, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0) |
| **Audit Date** | 2026-12-03 |
| **Auditor Role** | Isolated Read-Only Independent Hardware Audit Engineer |
| **`sheet.json` SHA-256** | `d415069812c945a52a391cbc239f0dd4f5df8b83491a12bc0a076c6044e790d6` (**`[FRESH]`** vs `project_ref.json`) |
| **Primary PDFs Audited** | `C2843785_XL-5050RGBC-2812B.pdf` (18 pp., SHA `424ead56…1c5c`), `C14663_CC0603KRX7R9BB104.pdf` (29 pp., SHA `61a60682…a648`), `C7843_SN74LVC1T45DBVR.pdf` (29 pp., SHA `6a7bccf0…9ab4`) |
| **Overall Verdict** | **`PASS WITH NOTES`** |
| **Gate Status** | **`CLEARED`** |
| **Scorecard (`P2-01`–`P2-07`)** | **`FAIL: 0 / WARN: 4 / PASS: 3`** |

---

## 2. Executive Summary Table (`P2-01` – `P2-07`)

| Check ID | Category | Result | Key Primary-Source Evidence |
| :---: | :--- | :---: | :--- |
| **P2-01** | Pinout & Chirality | **PASS** | 4/4 pins (`1=VDD, 2=DOU, 3=GND, 4=DIN`) & CCW PCB chirality (`+90°` rotation of PDF p.11 Top View) verified 100%; mid-chain `LED1_TO_LED2 → LED0801.4`, `LED0801.2 → LED2_TO_LED3` exact. |
| **P2-02** | Electrical Stress, Logic Levels & Power Budget | **WARN** | Operating `VBUS_LED 4.5–5.5V`, rail-matched regenerated CMOS `LED1_TO_LED2` from `LED0701.DOU`, `N_C0801` 9.1× voltage derating, direct inter-LED cascade per PDF p.6/p.8/p.17 all PASS. **WARN**: PDF p.4 AMR `VDD max = 5.5V` leaves `0 V` headroom above `VBUS` max (`5.5V`). |
| **P2-03** | Micro-Gate Artifacts | **PASS** | `netlist_verify.json` `ok=true` (`0` errors), `bom.csv` 2/2 exact (`NT* = 0`), R9 SHA-256 `[FRESH]`, `drc.json` `0` errors / `0` floating pins (2 expected single-sheet NetPort `SHOWDANDLING` warnings to clear at Phase 3). |
| **P2-04** | Visual & Schematic Quality | **WARN** | `schematic.png` clean, orthogonal, zero text overlap, crisp junction dot. **WARN**: EasyEDA symbol displays `-20℃~+85℃` (LCSC catalog metadata) vs subtitle/PDF `-40~+85℃` (both exceed `0~+70℃` system spec). |
| **P2-05** | Architecture & Naming Contract | **PASS** | Strict 3M Parent (`max(4,4)=4 ≥ 3`), 1 LED + 1 MLCC, `LED0801` / `N_C0801` v1.0 compliant, NetPorts (`VBUS_LED`, `LED1_TO_LED2`, `LED2_TO_LED3`) 100% symmetric with `architecture_contract.md` §5. |
| **P2-06** | Thermal, Derating & Environmental | **WARN** | `P_LED = 181.5 mW @ 5.0V` (`199.7 mW @ 5.5V`) Full White (`61.5–67.7 mW` single-color); `-40~+85℃` LED & `-55~+125℃` MLCC exceed `0~+70℃` spec. **WARN**: Center tier (`LED0801`) experiences worst thermal coupling between `LED0701` and `LED0901` (`6.2 mm` pitch) inside 3D light-pipe; PDF omits `R_θJA`. |
| **P2-07** | Downstream Handoffs (G3–G9) | **WARN** | Critical PDF landmines: **MSL-5 (24h floor life, `60±5°C/24h` bake)**, **tight Pb-free reflow peak (`240±5°C/6s` rec, `260°C/6s` max)** vs SAC305, mandatory **`rot=0°`** at center `X=20.2mm` (`6.50mm > 6.20mm` collision guard), Pin 3 chamfer polarity, and FW Index 1 GRB/timing rules. |

---

## 3. Detailed Audit Findings

### P2-01 — Pinout & Chirality (**PASS**)
- **Primary PDF Pin Definition (`C2843785_XL-5050RGBC-2812B.pdf`, Page 11)**:
  - Pin 1 = `VDD`, Pin 2 = `DO`, Pin 3 = `GND` (**chamfered corner**), Pin 4 = `DI`; CCW pin numbering in Top View.
- **EasyEDA Symbol & Netlist Verification (`S08_LED2_MID/netlist.json` & `placed_pins/S08_LED2_MID.json`)**:
  - `LED0801.1` (`VDD`) → `VBUS_LED` (`N_C0801.1`, `PORT:P_VBUS_LED_IN`) ✓
  - `LED0801.2` (`DOU`) → `LED2_TO_LED3` (`PORT:P_LED2_TO_LED3`) ✓
  - `LED0801.3` (`GND`) → `GND` (`N_C0801.2`, `F_GND_LED0801`) ✓
  - `LED0801.4` (`DIN`) → `LED1_TO_LED2` (`PORT:P_LED1_TO_LED2`) ✓
  - `N_C0801.1` → `VBUS_LED`, `N_C0801.2` → `GND` ✓
- **PCB Footprint Chirality (`LED-SMD_4P-L5.0-W5.0-BL_XL-5050RGBC`)**:
  - Pads `1 (-1.499,-2.499) → 2 (+1.499,-2.499) → 3 (+1.499,+2.499, chamfer) → 4 (-1.499,+2.499)` form exact CCW `+90°` match to PDF p.11 Top View. At `rot = 0°`, `DIN` (Top-Left) receives `LED1_TO_LED2` from `LED0701.2` (Bottom-Right) and `DOU` (Bottom-Right) feeds `LED2_TO_LED3` to `LED0901.4` (Top-Left) without trace crossover.

### P2-02 — Electrical Stress, Logic Levels & Power Budget (**WARN**)
- **Supply Voltage (`VBUS_LED = 4.5–5.5 V`)**:
  - `C2843785` PDF p.5: `VDD = 3.5–5.5 V` (`5.0 V` typ), p.2 Item 7: 100% functional `4.5–5.5 V`. Matches `VBUS_LED`.
  - **[WARN — Zero AMR Headroom Above 5.5 V]**: `C2843785` PDF p.4 AMR limits `VDD` to `3.5–5.5 V` (`0 V` headroom above `5.5 V` bus max). Relies on `CORE-U` upstream voltage regulation/eFuse and `S01`/`S06` transient protection/bulk decoupling.
- **Cascaded Data Signal Integrity (`LED1_TO_LED2` → `LED0801.DIN` → `LED0801.DOU` → `LED2_TO_LED3`)**:
  - `C2843785` PDF p.2 Item 3 & 8 ("整形转发强化技术 / Super data shaping ability") and p.5 (`TPLH/TPHL ≤ 500 ns`, `fDIN = 800 kHz`): `LED0701.DOU` actively reshapes and forwards remaining bitstream at full CMOS `VBUS_LED` rail levels (same `VBUS_LED` domain and shared L2 GND plane as `LED0801`), guaranteeing `VOH ≈ VBUS_LED > 0.7 × VBUS_LED` and `VOL ≈ 0 V < 0.3 × VBUS_LED` across `4.5–5.5 V` (noise margin `~1.3–1.6 V`).
  - **Inter-LED Series Resistor Assessment**: `C2843785` PDF p.6, p.8 (Diagrams 2–3), and p.17 explicitly depict direct `DO → DI` wiring between cascaded LEDs on the same PCB (`~6.2 mm` trace, no hot-plugging); series resistor `R1` is only required at chain entry (fulfilled by `R0602 = 150 Ω` on `S06`). No inter-LED series resistor is required on `S08`.
- **Decoupling & Bulk Capacitance**:
  - `N_C0801` (`C14663`, YAGEO `CC0603KRX7R9BB104`, `100 nF ±10% 50V X7R 0603`, `C14663` PDF p.2/p.5/p.14/p.26): `11.0%` voltage stress (**9.1× derating**), `C_eff ≥ ~76 nF` at `5.5 V / +70°C`, satisfying `C2843785` PDF p.8 & p.17 per-LED `104` decoupling mandate. Shared `C0603 (10 µF)` bulk cap on `S06` stabilizes `VBUS_LED` across all 3 tiers.

### P2-03 — Micro-Gate Artifacts (**PASS**)
- `netlist_verify.json`: `"ok": true`, `expectedNetCount = 4`, `actualNetCount = 4`, `"errors": []`.
- `drc.json`: `0` errors, `0` floating/unconnected pin warnings. `strictPass: false` is solely due to 2 expected standalone-sheet `SHOWDANDLING` warnings (`$1N4`, `$1N5` on single-pin NetPorts `LED1_TO_LED2` and `LED2_TO_LED3`). *NOTE*: Confirm `strictPass: true` (`SHOWDANDLING = 0`) at Phase 3 integration.
- `bom.csv`: Exact 2-line match (`LED0801` `C2843785` Qty 1; `N_C0801` `C14663` Qty 1); `NT*` count = `0`.
- `project_ref.json` R9 Hash Lock: Disk `sheet.json` SHA-256 `d4150698…90d6` matches `source_sheets_sha256.S08_LED2_MID` (`[FRESH]`).

### P2-04 — Visual & Schematic Quality (**WARN**)
- Direct inspection of `2_pages/S08_LED2_MID/schematic.png`:
  - Crisp, clean A4 layout identical in structure to `S07`, orthogonal wires, zero diagonals/crossings, red T-junction dot on `VBUS_LED`, clear NetPorts (`VBUS_LED`, `LED1_TO_LED2`, `LED2_TO_LED3`), clean vertical `N_C0801` attribute stack, legible title/subtitle and bottom engineering note.
  - **[WARN — Symbol vs Datasheet/Subtitle Temperature Label Discrepancy]**: EasyEDA symbol prints **`-20℃~+85℃`** (LCSC catalog property in `netlist.json`) vs subtitle/PDF **`-40~+85℃`** (`C2843785` p.4/p.5); non-blocking as both exceed `0~+70℃`. Same LCSC metadata `W/H` swap (`1.6mm`/`5mm`) and PDF internal PWM frequency inconsistency (`1.5 kHz` p.2 vs `4 kHz` p.5) noted.
  - *Minor Cosmetic Note*: Mirrored symbol places Pin 1 circle close to `VDD` text and `LED0801` label against top box border; cleanly legible.

### P2-05 — Architecture & Naming Contract (**PASS**)
- **3M Parent Compliance (`pbp_rules.md` R4 §4.2)**: `LED0801` (`4P ≥ 3`) is the sole parent on `S08`, paired only with 2-pin `N_C0801`.
- **Naming Convention (`pbp_naming_convention.md` v1.0)**: `LED0801` (`PP=08, EE=01`) and `N_C0801` (`N_`, `PP=08, EE=01`) 100% compliant; folder `S08_LED2_MID` compliant.
- **NetPort Contract (`architecture_contract.md` §5)**: Global `GND` only; explicit `VBUS_LED (IN)`, `LED1_TO_LED2 (IN)`, `LED2_TO_LED3 (OUT)` 100% symmetric with `S06`, `S07`, `S09`. No `NT*` needed or present.

### P2-06 — Thermal, Derating & Environmental (**WARN**)
- **Operating Temperature**: `-40~+85℃` LED (PDF p.4/p.5) & `-55~+125℃` MLCC (PDF p.14) exceed `0~+70℃` system spec.
- **Power Dissipation & Center-Tier Thermal Coupling**:
  - `LED0801` dissipates `163.4 / 181.5 / 199.7 mW` at Full White (`4.5 / 5.0 / 5.5 V`), or `61.5–67.7 mW` in single-color Patlite mode (typical Yellow = R+G = `24.3 mA` → `121.5 mW @ 5.0V`, `133.7 mW @ 5.5V`).
  - **[WARN — Center-Tier Thermal Concentration & Missing `R_θJA`]**: Because `LED0801` sits in the **center** (`X = 20.2 mm`) flanked on BOTH sides at `6.2 mm` pitch by `LED0701` (`14.0 mm`) and `LED0901` (`26.4 mm`) with `1.2 mm` opaque baffle ribs on both sides, `LED0801` has the highest mutual thermal resistance in the column. At `+70°C` ambient with all 3 tiers continuously at 100% Full White (`0.60 W` total), local micro-ambient can approach `+85°C`. Maximize `GND`/`VBUS_LED` copper heat-spreading around `LED0801` and apply FW brightness limiting for continuous all-white operation at high ambient.

### P2-07 — Downstream Handoffs (G3–G9) (**WARN**)
1. **PCBA / SMT Assembly (G9 / JLCPCB — `[WARN]`)**:
   - **MSL-5 (`C2843785` PDF p.1, p.16)**: 24h floor life (`≤30°C/40%RH`); bake `(60±5)°C / 24h` if exposed/expired.
   - **Reflow Limit (`C2843785` PDF p.4, p.14)**: Recommended max **`240±5°C / 6s`**, Abs Max `260°C / 6s`, ≤2 passes within `8h`. Tight margin vs standard SAC305 (`245–250°C`) — enforce single-pass Top-side SMT.
   - **Handling/Cleaning/ESD (`C2843785` PDF p.14–18)**: Hand-solder repair only (`≤30W`, `<300°C`, `≤3s/pad`, 1×); no mechanical pressure/tweezers on epoxy resin; alcohol clean (`≤30°C/3min`, ultrasonic `≤300W` pre-tested); `2000V HBM` ESD.
2. **PCB Layout & Mechanical (G3–G8)**:
   - **Mandatory `rot = 0°` (or `180°`) at `X = 20.2 mm`**: `pad_bbox = 3.998 mm (X) × 6.500 mm (Y)` leaves `2.20 mm` clearance on BOTH sides to `LED0701` & `LED0901` (`1.2 mm` baffle ribs at `X = 17.1` & `23.3 mm`). **`90°/270°` causes direct pad shorting (`6.50 mm > 6.20 mm`)!**
   - **Chamfer Polarity**: Pin 3 (`GND`) is the chamfered corner (Top-Right at `rot = 0°`); verify silkscreen & JLCPCB CPL 3D preview.
   - **Decoupling & Routing**: Place `N_C0801` (`100 nF 0603`) within `≤ 1.5–3.0 mm` of `LED0801.1/3` outside baffle ribs with direct `≥ 0.30 mm` GND via; `VBUS_LED ≥ 0.40 mm` (`0.50 mm` target); short direct `0.20–0.25 mm` traces for `LED1_TO_LED2` and `LED2_TO_LED3` over solid L2 GND.
3. **Firmware (`ATtiny1616` @ `10 MHz`)**:
   - **Chain Position**: `LED0801` is **Index 1 (second 24 bits: bits 24..47)**, **GRB MSB-first** (`C2843785` PDF p.6).
   - **Timing**: `T0H = 300 ns (3 clk)`, `T0L = 700–900 ns`, `T1H = 700 ns (7 clk)`, `T1L = 300 ns (3 clk)`, `Trst ≥ 120–150 µs` LOW, interrupts disabled during 72-bit frame (`< 35 µs` max gap), boot clear `(0,0,0) × 3` for warm-reset safety, yellow (`R+G`) color-balance calibration (`G` is ~2.5× brighter than `R`).

---

## 4. Verification Calculations

| Parameter | Formula / Primary PDF Basis | Result | Spec / Limit | Margin |
| :--- | :--- | :---: | :---: | :---: |
| Cascaded `VIH(min)` / `VIL(max)` | `0.7 / 0.3 × VDD` (`C2843785` p.5) | `3.15–3.85 V` / `1.35–1.65 V` | Rail-matched `LED0701.DOU` (`~VDD / ~0V`) | `~1.3–1.6 V` noise margin |
| Cascade Propagation Delay | `TPLH / TPHL` (`C2843785` p.5) | `≤ 500 ns` per hop | Auto-reshaped per LED (no pulse shrinking) | Compliant (`≥1024` LEDs @ 30fps) |
| `LED0801` Max Current (Full White) | `3 × 12 mA + 0.3 mA` (`C2843785` p.5) | `36.3 mA` (`24.3 mA` Yellow) | `VBUS_LED 0.40mm > 1.0 A` | `> 9×` trace margin |
| `LED0801` Power (Full White / Yellow) | `5.0V (5.5V) × 36.3mA` / `× 24.3mA` | `181.5 (199.7) mW` / `121.5 (133.7) mW` | Single-color: `61.5–67.7 mW` | Thermal WARN @ `+70°C` center tier |
| `N_C0801` Voltage Stress & `C_eff` | `5.5 V / 50 V`; `100nF × 0.90 × 0.90 × 0.94` | `11.0%` / `~76 nF` | `≤ 50%` / `100 nF` nominal | `9.1×` derating |
| Bilateral Pad Clearance (`X=20.2mm`) | `6.20 mm − 3.998 mm` (both sides) | `2.202 mm` left & right (`rot=0°`) | `1.20 mm` baffle ribs | `+1.00 mm` both sides |

---

## 5. Independent Audit Sign-Off

- **Overall Verdict**: **`PASS WITH NOTES`**
- **Counts**: **`FAIL: 0 / WARN: 4 / PASS: 3`**
- **Gate Passage**: **`CLEARED`** (Human manager may freeze `S08_LED2_MID` acknowledging the 4 non-blocking `WARN`s: `5.5V` AMR zero-headroom reliance, EasyEDA symbol `-20℃` label discrepancy, center-tier `+70°C` enclosed thermal coupling, and `MSL-5` / `240±5°C` reflow PCBA controls).
- **Independent Audit Sign-Off Statement**: *I certify as an isolated, read-only independent hardware audit engineer that all findings above were verified directly from on-disk primary artifacts (`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `parts.sqlite`) and original manufacturer PDF datasheets (`C2843785`, `C14663`, `C7843`). Zero `FAIL` conditions exist; `S08_LED2_MID` is **CLEARED** for Gate 2 progression.*
