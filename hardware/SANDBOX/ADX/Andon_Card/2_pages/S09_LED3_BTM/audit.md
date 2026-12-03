<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 (Phase 2) Independent PDF Schematic Audit — `S09_LED3_BTM`

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project / Architecture** | `ADX Andon CARD` (v2.0 — 1×3 Classic Patlite Serial RGB LED Column) |
| **Page ID / Folder** | `S09` / `2_pages/S09_LED3_BTM` |
| **3M Parent Component** | `LED0901` — XINGLIGHT `XL-5050RGBC-2812B` (`LCSC: C2843785`, `SMD5050-4P`) |
| **Companion Components** | `N_C0901` — YAGEO `CC0603KRX7R9BB104` (`LCSC: C14663`, `100nF ±10% 50V X7R 0603`) |
| **Intentional N.C. Pin** | `LED0901.2` (`DOU` — end of 3-tier daisy chain, native EasyEDA green `×` flag verified) |
| **Upstream Context Checked** | `S08_LED2_MID` (`LED0801.2 → LED2_TO_LED3`) & `S06_LVL_SN74LVC1T45` (`NT0601 → VBUS_LED`, `C0603 10µF`) |
| **Audit Standard** | PBP v3.0 (`pbp_audit_playbook.md` §2 `P2-01`–`P2-07`, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0) |
| **Audit Date** | 2026-12-03 |
| **Auditor Role** | Isolated Read-Only Independent Hardware Audit Engineer |
| **`sheet.json` SHA-256** | `8093a41c09c1d333d389c2a7fdb8797ed3747ebd95f128104f5d76e36b4201ee` (**`[FRESH]`** vs `project_ref.json`) |
| **Primary PDFs Audited** | `C2843785_XL-5050RGBC-2812B.pdf` (18 pp., SHA `424ead56…1c5c`), `C14663_CC0603KRX7R9BB104.pdf` (29 pp., SHA `61a60682…a648`), `C7843_SN74LVC1T45DBVR.pdf` (29 pp., SHA `6a7bccf0…9ab4`) |
| **Overall Verdict** | **`PASS WITH NOTES`** |
| **Gate Status** | **`CLEARED`** |
| **Scorecard (`P2-01`–`P2-07`)** | **`FAIL: 0 / WARN: 4 / PASS: 3`** |

---

## 2. Executive Summary Table (`P2-01` – `P2-07`)

| Check ID | Category | Result | Key Primary-Source Evidence |
| :---: | :--- | :---: | :--- |
| **P2-01** | Pinout & Chirality | **PASS** | 4/4 pins (`1=VDD, 2=DOU [NC], 3=GND, 4=DIN`) & CCW PCB chirality (`+90°` rotation of PDF p.11 Top View) verified 100%; chain termination `LED2_TO_LED3 → LED0901.4`, `LED0901.2 = intentional NC` exact. |
| **P2-02** | Electrical Stress, Logic Levels & Power Budget | **WARN** | Operating `VBUS_LED 4.5–5.5V`, rail-matched regenerated `LED2_TO_LED3`, `N_C0901` 9.1× derating, and leaving internal push-pull output `LED0901.2 (DOU)` N.C. (PDF p.17 `R2` only for exposed hot-plug strips) all PASS. **WARN**: PDF p.4 AMR `VDD max = 5.5V` leaves `0 V` headroom above `VBUS` max (`5.5V`). |
| **P2-03** | Micro-Gate Artifacts | **PASS** | `netlist_verify.json` `ok=true` (`0` errors, `3/3` nets), `LED0901.2` cleanly marked NC (`"net": ""` & `0` float warnings in `drc.json`), `bom.csv` 2/2 exact (`NT* = 0`), R9 SHA-256 `[FRESH]`, `drc.json` `0` errors (1 expected single-sheet `SHOWDANDLING` warning on `LED2_TO_LED3`). |
| **P2-04** | Visual & Schematic Quality | **WARN** | `schematic.png` clean, orthogonal, crisp green `×` NC flag visibly attached to `LED0901.2 (DOU)`, zero text overlap. **WARN**: EasyEDA symbol displays `-20℃~+85℃` (LCSC catalog metadata) vs subtitle/PDF `-40~+85℃` (both exceed `0~+70℃` system spec). |
| **P2-05** | Architecture & Naming Contract | **PASS** | Strict 3M Parent (`max(4,4)=4 ≥ 3`), 1 LED + 1 MLCC, `LED0901` / `N_C0901` v1.0 compliant, NetPorts (`VBUS_LED`, `LED2_TO_LED3`) & `intentional_nc` (`LED0901.2`) match `architecture_contract.md` §2 & §5 100%. |
| **P2-06** | Thermal, Derating & Environmental | **WARN** | `P_LED = 181.5 mW @ 5.0V` (`199.7 mW @ 5.5V`) Full White (`61.5–67.7 mW` single-color Green tier); `-40~+85℃` LED & `-55~+125℃` MLCC exceed `0~+70℃` spec. **WARN**: PDF omits `R_θJA`; sustained 100% Full White across 3 LEDs under 3D light-pipe at `+70°C` requires copper spreading & FW brightness guard. |
| **P2-07** | Downstream Handoffs (G3–G9) | **WARN** | Critical PDF landmines: **MSL-5 (24h floor life, `60±5°C/24h` bake)**, **tight Pb-free reflow peak (`240±5°C/6s` rec, `260°C/6s` max)** vs SAC305, mandatory **`rot=0°`** at `X=26.4mm` (`6.50mm > 6.20mm` collision guard + `SPACE` band clearance), Pin 3 chamfer polarity, isolated `DOU` pad, and FW Index 2 GRB/timing rules. |

---

## 3. Detailed Audit Findings

### P2-01 — Pinout & Chirality (**PASS**)
- **Primary PDF Pin Definition (`C2843785_XL-5050RGBC-2812B.pdf`, Page 11)**:
  - Pin 1 = `VDD`, Pin 2 = `DO` (output), Pin 3 = `GND` (**chamfered corner**), Pin 4 = `DI`; CCW pin numbering in Top View.
- **EasyEDA Symbol & Netlist Verification (`S09_LED3_BTM/netlist.json` & `placed_pins/S09_LED3_BTM.json`)**:
  - `LED0901.1` (`VDD`) → `VBUS_LED` (`N_C0901.1`, `PORT:P_VBUS_LED_IN`) ✓
  - `LED0901.2` (`DOU`) → `""` (**Intentional N.C.**, `sheet.json` `intentional_nc` populated) ✓
  - `LED0901.3` (`GND`) → `GND` (`N_C0901.2`, `F_GND_LED0901`) ✓
  - `LED0901.4` (`DIN`) → `LED2_TO_LED3` (`PORT:P_LED2_TO_LED3`) ✓
  - `N_C0901.1` → `VBUS_LED`, `N_C0901.2` → `GND` ✓
- **PCB Footprint Chirality (`LED-SMD_4P-L5.0-W5.0-BL_XL-5050RGBC`)**:
  - Pads `1 (-1.499,-2.499) → 2 (+1.499,-2.499) → 3 (+1.499,+2.499, chamfer) → 4 (-1.499,+2.499)` form exact CCW `+90°` match to PDF p.11 Top View.

### P2-02 — Electrical Stress, Logic Levels & Power Budget (**WARN**)
- **Supply Voltage (`VBUS_LED = 4.5–5.5 V`)**:
  - `C2843785` PDF p.5: `VDD = 3.5–5.5 V` (`5.0 V` typ), p.2 Item 7: `4.5–5.5 V` 100% functional. Matches `VBUS_LED`.
  - **[WARN — Zero AMR Headroom Above 5.5 V]**: `C2843785` PDF p.4 AMR caps `VDD` at `3.5–5.5 V` (`0 V` headroom above `5.5 V` bus max). Relies on `CORE-U` upstream regulation/eFuse and `S01`/`S06` transient protection/bulk decoupling.
- **Data Input & Intentional N.C. Output (`LED0901.2 = DOU`)**:
  - `LED2_TO_LED3` is driven by `LED0801.2 (DOU)` on the identical `VBUS_LED`/`GND` domain with full waveform regeneration (`C2843785` PDF p.2/p.6), yielding full CMOS `~1.3–1.6 V` noise margins (`VIH = 0.7×VDD`, `VIL = 0.3×VDD`). No inter-LED series resistor needed (PDF p.8/p.17).
  - **Justification for `LED0901.2 (DOU)` Intentional N.C.**: Pin 2 (`DO`) is a CMOS push-pull digital cascade **output** (PDF p.11). While PDF p.17 mentions an output protection resistor `R2` ("R2 可接地") specifically to protect exposed LED-strip connectors against live hot-plug transients ("防止产品在测试时带电插拔产生的瞬间高压损伤"), `LED0901.2` is an unexposed on-board terminal at the end of a 3-LED chain. Leaving a CMOS output open (N.C.) is electrically ideal (zero load current, zero floating-input shoot-through risk, zero risk of output short).
- **Decoupling & Bulk Capacitance**:
  - `N_C0901` (`C14663`, YAGEO `CC0603KRX7R9BB104`, `100 nF ±10% 50V X7R 0603`, `C14663` PDF p.2/p.5/p.14/p.26): `11.0%` voltage stress (**9.1× derating**), `C_eff ≥ ~76 nF` at `5.5 V / +70°C`, matching PDF p.8 & p.17 per-LED `104` decoupling. Shared `C0603 (10 µF)` bulk cap on `S06` supports all 3 LEDs (`108.9 mA` max total).

### P2-03 — Micro-Gate Artifacts (**PASS**)
- `netlist_verify.json`: `"ok": true`, `expectedNetCount = 3`, `actualNetCount = 3`, `"errors": []`.
- `drc.json`: `0` errors, `0` floating-pin warnings. Crucially, **`LED0901.2 (DOU)` generates ZERO DRC warnings/errors** because the native EasyEDA NC flag is applied. `strictPass: false` is due solely to 1 expected standalone-sheet `SHOWDANDLING` warning (`$1N4` on single-pin NetPort `LED2_TO_LED3`). *NOTE*: Confirm `strictPass: true` (`SHOWDANDLING = 0`) at Phase 3 multi-sheet integration.
- `bom.csv`: Exact 2-line match (`LED0901` `C2843785` Qty 1; `N_C0901` `C14663` Qty 1); `NT*` count = `0`.
- `project_ref.json` R9 Hash Lock: Disk `sheet.json` SHA-256 `8093a41c…01ee` matches `source_sheets_sha256.S09_LED3_BTM` (`[FRESH]`).

### P2-04 — Visual & Schematic Quality (**WARN**)
- Direct inspection of `2_pages/S09_LED3_BTM/schematic.png`:
  - Crisp, clean A4 layout, orthogonal wires, zero crossings, red T-junction dot on `VBUS_LED`, clear NetPorts (`VBUS_LED`, `LED2_TO_LED3`), clean vertical `N_C0901` attribute stack, and a **clearly visible native green `×` NC marker on `LED0901.2 (DOU)`** with zero dangling wire stub.
  - **[WARN — Symbol vs Datasheet/Subtitle Temperature Label Discrepancy]**: EasyEDA symbol prints **`-20℃~+85℃`** (LCSC catalog property in `netlist.json`) vs subtitle/PDF **`-40~+85℃`** (`C2843785` p.4/p.5); non-blocking as both exceed `0~+70℃`. Same LCSC metadata `W/H` swap (`1.6mm`/`5mm`) and PDF internal PWM frequency inconsistency (`1.5 kHz` p.2 vs `4 kHz` p.5) noted.
  - *Minor Cosmetic Note*: Mirrored symbol places Pin 1 circle close to `VDD` text and `LED0901` label against top box border; cleanly legible.

### P2-05 — Architecture & Naming Contract (**PASS**)
- **3M Parent Compliance (`pbp_rules.md` R4 §4.2)**: `LED0901` (`4P ≥ 3`) is the sole parent on `S09`, paired only with 2-pin `N_C0901`.
- **Naming Convention (`pbp_naming_convention.md` v1.0)**: `LED0901` (`PP=09, EE=01`) and `N_C0901` (`N_`, `PP=09, EE=01`) 100% compliant; folder `S09_LED3_BTM` compliant.
- **NetPort & NC Contract (`architecture_contract.md` §2 & §5)**: Global `GND` only; explicit `VBUS_LED (IN)` and `LED2_TO_LED3 (IN)` match `S06`/`S08` 100%; `LED0901.2 (DOU)` matches the contracted intentional N.C. entry in §2. No `NT*` needed or present.

### P2-06 — Thermal, Derating & Environmental (**WARN**)
- **Operating Temperature**: `-40~+85℃` LED (PDF p.4/p.5) & `-55~+125℃` MLCC (PDF p.14) exceed `0~+70℃` system spec.
- **Power Dissipation & Thermal Margin**:
  - `LED0901` dissipates `163.4 / 181.5 / 199.7 mW` at Full White (`4.5 / 5.0 / 5.5 V`), or `61.5–67.7 mW` in single-color Green Patlite mode (`12.3 mA`, `ΔT ≈ +10°C`).
  - **[WARN — Unspecified `R_θJA` & Enclosed 100% White Self-Heating at `+70°C`]**: `C2843785` PDF omits `R_θJA`. Under sustained 100% Full White across all 3 tiers (`0.60 W` total at `5.5 V`) inside the 3D-printed light-pipe at `Ta = +70°C`, local micro-ambient can approach `+85°C`. Mitigate via generous `GND`/`VBUS_LED` copper spreading and FW brightness cap for continuous all-white operation at high ambient.

### P2-07 — Downstream Handoffs (G3–G9) (**WARN**)
1. **PCBA / SMT Assembly (G9 / JLCPCB — `[WARN]`)**:
   - **MSL-5 (`C2843785` PDF p.1, p.16)**: 24h floor life (`≤30°C/40%RH`); bake `(60±5)°C / 24h` if exposed/expired.
   - **Reflow Limit (`C2843785` PDF p.4, p.14)**: Recommended max **`240±5°C / 6s`**, Abs Max `260°C / 6s`, ≤2 passes within `8h`. Tight margin vs standard SAC305 (`245–250°C`) — enforce single-pass Top-side SMT.
   - **Handling/Cleaning/ESD (`C2843785` PDF p.14–18)**: Hand-solder repair only (`≤30W`, `<300°C`, `≤3s/pad`, 1×); no tweezers/stress on epoxy resin; alcohol clean (`≤30°C/3min`, ultrasonic `≤300W` pre-tested); `2000V HBM` ESD.
2. **PCB Layout & Mechanical (G3–G8)**:
   - **Mandatory `rot = 0°` (or `180°`) at `X = 26.4 mm`**: `pad_bbox = 3.998 mm (X) × 6.500 mm (Y)` keeps `2.20 mm` clearance to `LED0801` (`1.2 mm` baffle rib at `X = 23.3 mm`) and preserves the `SPACE` separation band (`X = 28.9–31.2 mm`, light-pipe NPTH mounting hole `MH0005/MH0006` zone) before `J1201 (EXT_SW)` at `X = 31.2 mm`. **`90°/270°` causes pad collision (`6.50 mm > 6.20 mm`)!**
   - **Chamfer Polarity & Isolated NC Pad**: Pin 3 (`GND`) is the chamfered corner (Top-Right at `rot = 0°`); verify silkscreen & JLCPCB CPL 3D preview. Keep `LED0901.2 (DOU)` pad completely isolated (no stub trace or antenna-like copper).
   - **Decoupling & Routing**: Place `N_C0901` (`100 nF 0603`) within `≤ 1.5–3.0 mm` of `LED0901.1/3` outside the baffle/NPTH keepouts with direct `≥ 0.30 mm` GND via; `VBUS_LED ≥ 0.40 mm` (`0.50 mm` target); short `0.20–0.25 mm` trace for `LED2_TO_LED3` over solid L2 GND.
3. **Firmware (`ATtiny1616` @ `10 MHz`)**:
   - **Chain Position**: `LED0901` is **Index 2 (final 24 bits: bits 48..71)**, **GRB MSB-first** (`C2843785` PDF p.6).
   - **Timing**: `T0H = 300 ns (3 clk)`, `T0L = 700–900 ns`, `T1H = 700 ns (7 clk)`, `T1L = 300 ns (3 clk)`, `Trst ≥ 120–150 µs` LOW immediately after bit 71 to latch all 3 LEDs simultaneously; interrupts disabled during 72-bit frame (`< 35 µs` max gap); boot clear `(0,0,0) × 3` for warm-reset safety; green intensity (`1300–1800 mcd`) is ~2.5× red, so apply perceptual brightness equalization across the 3 tiers.

---

## 4. Verification Calculations

| Parameter | Formula / Primary PDF Basis | Result | Spec / Limit | Margin |
| :--- | :--- | :---: | :---: | :---: |
| Cascaded `VIH(min)` / `VIL(max)` | `0.7 / 0.3 × VDD` (`C2843785` p.5) | `3.15–3.85 V` / `1.35–1.65 V` | Rail-matched `LED0801.DOU` (`~VDD / ~0V`) | `~1.3–1.6 V` noise margin |
| Total 3-Tier Column Current | `3 × (3 × 12 mA + 0.3 mA)` (`C2843785` p.5) | `108.9 mA` (Full White) | `VBUS_LED 0.40mm > 1.0 A`, `VBUS 2.0 A` | `> 9×` trace / `18×` bus margin |
| Total 3-Tier Column Power | `(5.0 / 5.5 V) × 108.9 mA` | `544.5 / 599.0 mW` | `LED0901` single-LED: `181.5 / 199.7 mW` | Thermal WARN @ `+70°C` white |
| `VBUS_LED` IR Drop (50mm, 0.40mm, 1oz) | `0.062 Ω × 0.109 A` | `6.8 mV` (`0.14%` of 5V) | `VDD min = 3.5 V` (`VBUS min = 4.5 V`) | Negligible |
| `N_C0901` Voltage Stress & `C_eff` | `5.5 V / 50 V`; `100nF × 0.90 × 0.90 × 0.94` | `11.0%` / `~76 nF` | `≤ 50%` / `100 nF` nominal | `9.1×` derating |
| Left Pad Clearance (`X=26.4mm`) | `6.20 mm − 3.998 mm` (`rot=0°`) | `2.202 mm` to `LED0801` | `1.20 mm` baffle rib (`X=23.3mm`) | `+1.00 mm` clearance |
| 72-bit Frame Transmission Time | `72 bits × ~1.0–1.2 µs + 150 µs RES` | `~222–236 µs` (`~75–90 µs` IRQ-off) | Max intra-frame gap `< 35 µs` (PDF p.7) | `> 4,200 Hz` max refresh |

---

## 5. Independent Audit Sign-Off

- **Overall Verdict**: **`PASS WITH NOTES`**
- **Counts**: **`FAIL: 0 / WARN: 4 / PASS: 3`**
- **Gate Passage**: **`CLEARED`** (Human manager may freeze `S09_LED3_BTM` acknowledging the 4 non-blocking `WARN`s: `5.5V` AMR zero-headroom reliance, EasyEDA symbol `-20℃` label discrepancy, enclosed `+70°C` all-white thermal guard, and `MSL-5` / `240±5°C` reflow PCBA controls).
- **Independent Audit Sign-Off Statement**: *I certify as an isolated, read-only independent hardware audit engineer that all findings above were verified directly from on-disk primary artifacts (`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `parts.sqlite`) and original manufacturer PDF datasheets (`C2843785`, `C14663`, `C7843`). Zero `FAIL` conditions exist; `S09_LED3_BTM` is **CLEARED** for Gate 2 progression.*
