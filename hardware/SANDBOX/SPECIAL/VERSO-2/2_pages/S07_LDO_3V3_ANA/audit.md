> **Auditor**: Independent Read-Only Subagent (`257c76e4-34ce-4c58-95f4-399649bbdb74`)

# AUDIT REPORT 2: S07_LDO_3V3_ANA

- **Target Page**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S07_LDO_3V3_ANA`
- **3M Parent**: `U0701` — TI `TPS7A2033PDBVR` (`C2862740`, SOT-23-5 / DBV)
- **References Audited**: `sheet.json`, `schematic.png`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins/S07_LDO_3V3_ANA.json`, TI `TPS7A20` datasheet excerpt (`SBVS338H`, Rev. July 2024), `hardware/VERSO-2/spec.md` (v0.3), `architecture_contract.md` (v1.1), `parts_db/parts.sqlite`.
- **Verdict**: **`PASS WITH WARNINGS`**
- **Counts**: **`FAIL: 0, WARN: 2`**

---

### 1. Pin-by-Pin Verification (`U0701`: SOT-23-5 DBV)

| Pin # | Datasheet Name (DBV) | Symbol Pin (`placed_pins`) | PCB Pad (`parts.sqlite`) | Actual Net (`netlist.json`) | Status |
| :-: | :--- | :--- | :--- | :--- | :-: |
| **1** | `IN` (Input Supply) | `1: IN` (`485, 490`) | `(1.1, -0.95)`, `0.599×1.001 mm` | `5V_ISO_FILT` | **PASS** |
| **2** | `GND` (Common Ground) | `2: GND` (`485, 480`) | `(1.1, 0.00)`, `0.599×1.001 mm` | `GND_ISO` | **PASS** |
| **3** | `EN` (Enable, active high) | `3: EN` (`485, 470`) | `(1.1, +0.95)`, `0.599×1.001 mm` | `5V_ISO_FILT` | **PASS** |
| **4** | `N/C` (No Internal Conn.) | `4: NC` (`555, 475`) | `(-1.1, +0.95)`, `0.599×1.001 mm` | `""` (Intentional NC + `X` marker) | **PASS** |
| **5** | `OUT` (3.3V Regulated Out) | `5: OUT` (`555, 485`) | `(-1.1, -0.95)`, `0.599×1.001 mm` | `3V3_ANA` | **PASS** |

- **Footprint Geometry Check**: `SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BR` CCW 1→2→3→4→5 pad layout matches TI DBV top view; pad width `0.599 mm` satisfies `PWR_OTG_ISO` (`0.50 mm`) and `PWR_3V3_ANA` (`0.35 mm`) without any `NT*` reducer pad.

---

### 2. Electrical Ratings, Stability, Noise & Thermal Audit

| Check | Design Value | Datasheet Limit (`SBVS338H`) | Margin / Assessment | Status |
| :--- | :--- | :--- | :--- | :-: |
| **Input Voltage (`VIN`)** | `5V_ISO_FILT`: `5.25 V` typ (`5.5 V` max load var; `D0501` `SMAZ5V6-13-F` clamps at `5.6 V` nom / `5.88 V` max) | Rec: `1.6–6.0 V`<br>Abs Max: `6.5 V` | `<= 5.88 V <= 6.0 V` rec max (`>= 0.62 V` below abs max) | **PASS** |
| **Enable (`EN`)** | Tied directly to `5V_ISO_FILT` | Rec: `0–6.0 V`, `VEN(HI) >= 0.9 V`, `IEN <= 250 nA` | Always-on; smart 500 kΩ pulldown disconnects when `VEN > 0.9 V` | **PASS** |
| **Dropout & Analog PSRR / Noise** | `5.25 - 3.30 = 1.95 V` typ headroom | `VDO <= 145 mV` @ `300 mA`; `PSRR = 95 dB @ 1 kHz`, `75 dB @ 100 kHz`, `45 dB @ 1 MHz`; `VN = 7–10 µVRMS` | `~1.95 V` headroom preserves full PSRR to reject `B0505S-1WR3` switching ripple; ultra-low noise well suited to `ADS131M04` + `OPA365`×2 | **PASS** |
| **Input Cap (`CIN`)** | `N_C0701`: `1 µF ±10% 50V X7R 0805` (`C28323`) | Rec: `1 µF` nom (`>= 0.47 µF` eff. min) | `~0.85–0.9 µF` eff. @ `5.3 V`; keeps `B0505S` bus total at `6.8 µF <= 10 µF` | **PASS** |
| **Output Cap (`COUT`) & ESR** | Local: `N_C0702` (`10 µF 25V X5R 0805`, `C15850`) + `N_C0703` (`100 nF 50V X7R 0603`, `C14663`) = `10.1 µF`. System-wide `3V3_ANA` total (`S07+S11+S16+S17+S18`): `11.5 µF` | Effective `0.47 µF` min to `200 µF` max; `ESR <= 100 mΩ` | Local eff. `~7.6–8.6 µF >> 0.47 µF`; system total `11.5 µF <= 200 µF` (~5.8% of max); MLCC ESR `< 15 mΩ << 100 mΩ` | **PASS** |
| **Load Current (`IOUT`)** | `~13–14 mA` typ (`ADS131M04` `4 mA` + `OPA365`×2 `9.2 mA` + `SN74LVC1G3157`/`V_EX` `< 1 mA`) | `0–300 mA` (`ICL min = 360 mA`) | `< 5%` of rated current | **PASS** |
| **Thermal Dissipation** | Typ (`5.3 V, 13 mA`): `PD = 26.0 mW`<br>Worst (`5.88 V, 15 mA`): `PD = 38.7 mW` | `RθJA = 187.1 °C/W` (DBV)<br>`TJ_rec <= 125 °C` (`TSD = 165 °C`) | `ΔT = 4.9 °C` typ / `7.2 °C` worst -> `TJ <= 57.2 °C` @ `TA = 50 °C` (`> 67 °C` margin) | **PASS** |
| **Isolation & Analog Rail Separation** | Domain `ISO_MEAS` (`GND_ISO` only); output strictly isolated to `3V3_ANA` (separate from `3V3_DIG`) | Zero coupling to `GND_OTG` or `3V3_DIG` | Clean analog rail partitioning | **PASS** |

---

### 3. Automated Checks, Naming v1.3 & BOM Audit

- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 3`, `actualNetCount: 3`, `errors: []`.
- **`drc.json`**: `strictPass: true`, `verbose: []` (0 total DRC violations).
- **v1.3 Naming Convention**: 5/5 compliant (`U0701`, `N_C0701..03`, `TP0701`).
- **`bom.csv` & `NT*` Leak Check**: 5 components, **0 `NT*` leaks**, 100% LCSC/MPN match.

---

### 4. Findings (`schematic.png` Visual & Drafting Inspection)

- **FAIL (0)**: None.
- **WARN-1 (Visual Drafting — Wire Piercing `TP0701` Symbol Body)**: `3V3_ANA` wire runs vertically through `TP0701` origin `(720, 540)` to `TP0701.1` `(700, 540)`. Electrically valid; recommend shifting `TP0701` to `(740, 540)` or `rot=90`.
- **WARN-2 (Visual Clarity — Tight Non-Junction Crossing Adjacent to `U0701` Pins 1–3)**: `GND_ISO` wire crosses vertical `5V_ISO_FILT` `IN`-to-`EN` jumper at `(450, 480)` without junction dot. Electrically separate and verified in `netlist.json`.
