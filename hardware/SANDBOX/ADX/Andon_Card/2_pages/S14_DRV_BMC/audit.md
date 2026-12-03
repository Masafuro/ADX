<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 Independent PDF Schematic Audit Report — `S14_DRV_BMC`

## 1. Audit Metadata

| Field | Value |
| :--- | :--- |
| **Project** | ADX Andon CARD (`v2.0` architecture, ANDON v0.4 Full PCBA) |
| **Page ID / Folder** | `S14` / `2_pages/S14_DRV_BMC/` |
| **3M Parent Component** | `Q1401` — Alpha & Omega Semiconductor `AO3400A` (`C20917`, `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`) |
| **Child Components** | `R1401` — UNI-ROYAL `0603WAF1000T5E` (`C22775`, `100 Ω ±1% 100 mW 0603`)<br>`R1402` — UNI-ROYAL `0603WAF1002T5E` (`C25804`, `10 kΩ ±1% 100 mW 0603`) |
| **Sheet SSOT SHA-256** | `77642283f63f5994aac4c0ade6dc9acb6aef23efd9a23330c994a68c08cd9965` |
| **Primary PDFs Audited** | `C20917_AO3400A.pdf` (AOS Rev 3 Dec 2011, 5 pp., SHA `e5bfeef6cd3a`, verified match)<br>`C22775_0603WAF1000T5E.pdf` & `C25804_0603WAF1002T5E.pdf` (UNI-ROYAL V.3, 9 pp., SHA `11cd644d5d8a`, verified match) |
| **Cross-Ref Specs** | `pbp_audit_playbook.md` v3.0, `pbp_rules.md` v3.0, `pbp_naming_convention.md` v1.0, `ADX_PINOUT.md` v5.0, `concept.md` v2.0, `architecture_contract.md` v2.0, `parent_pages_manifest.json` |
| **Audit Role / Date** | Independent Isolated Read-Only Hardware Audit Engineer / 2026-12-03 |
| **Overall Verdict** | **`PASS`** (`FAIL: 0 / WARN: 0 / PASS: 7`) |
| **Gate Status** | **`CLEARED`** |

---

## 2. Checklist Verification (`P2-01` – `P2-07`)

| ID | Category | Status | Summary |
| :-: | :--- | :-: | :--- |
| **P2-01** | Pinout & Chirality | **PASS** | `Q1401` (`1=G -> BMC_GATE`, `2=S -> GND`, `3=D -> BMC_LED_K`) matches `C20917_AO3400A.pdf` p.1 SOT-23 Top/Bottom View and verified PCB pad coordinates; zero secondary-domain contact. |
| **P2-02** | Electrical Stress, Fail-Safe & Drive Coordination | **PASS** | `R1402` (10 kΩ PD upstream of `R1401`) guarantees fail-safe OPEN during MCU reset/UPDI (`VGS ≤ 1.01 mV << 0.65 V`) with zero gate voltage-divider loss; full 3.3V LVCMOS drive margin; Core `3V3` load `0 mA OFF / 0.33 mA ON`. |
| **P2-03** | Micro-Gate Artifacts | **PASS** | `netlist_verify.json` `ok: true` (`4/4` nets, `0` errors); `bom.csv` exact match (`3` parts, `0` `NT*`); `drc.json` has `0` errors and `1` expected single-sheet `SHOWDANDLING` warning on cross-page net `BMC_LED_K`. |
| **P2-04** | Visual & Schematic Quality | **PASS** | Clean left-to-right flow, title block `S14_DRV_BMC` fits cleanly on 1 line, fail-safe note legible. Minor non-blocking note: `R1401` `±200ppm/°C` grazes `BMC_GATE` wire. |
| **P2-05** | Architecture & Naming Contract | **PASS** | Strict 3M Parent (`Q1401` 3P/3P, `EE=01`), 2-pin children `R1401`/`R1402`, regex `PP=14` compliant; `ADX_P04_BMC_CTRL` (`CN0101.7` on `S01`) and `BMC_LED_K` (`S13`) match contract. |
| **P2-06** | Thermal, Derating & Environmental | **PASS** | All parts rated `-55~+150/155°C` vs `0~+70°C` system; `Q1401` conduction power `15.2 µW` (`0.0017%` of `0.9 W @ 70°C`), `R1402` max `1.22 mW` (`1.2%` of `100 mW`). |
| **P2-07** | Downstream Handoffs (G3–G9) | **PASS** | Primary-side placement (`>= 2.0 mm` from isolated domain), `R1401` proximity to `Q1401.1`, `STD_SIG` routing, and glitch-free active-HIGH FW initialization documented. |

---

## 3. Detailed Findings & Primary PDF Evidence

### P2-01 — Pinout & Chirality (`PASS`)
- **`Q1401` (`AO3400A`, `C20917`)**:
  - **PDF Evidence (`C20917_AO3400A.pdf`, Page 1 SOT23 Top View & Bottom View)**:
    - Pin `1` (`G`, Gate) → `BMC_GATE` (`netlist.json` `Q1401.1`, from `R1401.2`)
    - Pin `2` (`S`, Source) → `GND` (`netlist.json` `Q1401.2`)
    - Pin `3` (`D`, Drain) → `BMC_LED_K` (`netlist.json` `Q1401.3`, NetPort `IN` ← `S13` `U1301.2`)
  - **Footprint & Chirality (`SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`, verified in `parts.sqlite`)**:
    - PCB pads: Pin 1 `(+1.001, -0.95)`, Pin 2 `(+1.001, +0.95)`, Pin 3 `(-1.001, 0.0)` mm, each `1.001 × 0.650 mm`. Rotating 90° CCW yields Pin 3 (`D`) top-center, Pin 1 (`G`) bottom-left, Pin 2 (`S`) bottom-right — exact match to `AO3400A.pdf` Page 1 SOT23 Top View.
- **`R1401` (`0603WAF1000T5E`, `C22775`)**: Pin `1` → `ADX_P04_BMC_CTRL`, Pin `2` → `BMC_GATE`.
- **`R1402` (`0603WAF1002T5E`, `C25804`)**: Pin `1` → `ADX_P04_BMC_CTRL`, Pin `2` → `GND`.
- **Isolation Check**: Strictly primary-side (`GND` referenced); zero contact with `BMC_ISO_A` / `BMC_ISO_B`.

### P2-02 — Electrical Stress, Fail-Safe & Drive Coordination (`PASS`)
- **Fail-Safe OPEN Behavior (MCU Reset / UPDI Flashing / Unpowered Core)**:
  - `R1402 (10 kΩ ±1%)` is placed **upstream** of `R1401 (100 Ω ±1%)` (directly on `ADX_P04_BMC_CTRL` → `GND`), establishing a `10.1 kΩ` gate-to-source discharge path while causing **zero** voltage-divider attenuation of `VGS` during HIGH drive.
  - When `P04` is Hi-Z: `VGS_leak_max = IGSS_max × (R1401 + R1402) = 100 nA × 10.1 kΩ = 1.01 mV` (`C20917_AO3400A.pdf` p.2 `IGSS ≤ 100 nA @ ±12 V`), orders of magnitude below `VGS(th)_min = 0.65 V`. Guarantees `Q1401 = OFF` and BMC contact strictly **OPEN**.
  - Cross-domain sequencing: If `CORE-U 3V3` is ON while `Card 3V3` is OFF (Buck unpowered), `Q1401` gate oxide isolates `P04` from `BMC_LED_K` (`0 V`) — zero back-feed. If `Card 3V3` is ON while `CORE-U 3V3` is OFF, `R1402` holds `Q1401` OFF — zero sneak path.
- **3.3V LVCMOS Compatibility (`ADX-BUS-SPEC-v5.0` §4.5 vs `C20917_AO3400A.pdf` p.2)**:
  - Logic HIGH (`VOH ≥ 2.4 V` bus spec; `~3.25–3.30 V` typ on ATtiny1616 at `0.33 mA`): exceeds `VGS(th)_max = 1.45 V`; `RDS(on) < 48 mΩ @ VGS = 2.5 V` and `< 32 mΩ @ VGS = 4.5 V`.
  - Logic LOW (`VOL ≤ 0.4 V` bus spec; `~0.0 V` typ): strictly below `VGS(th)_min = 0.65 V` (`~0.56 V` at `+70°C`).
- **Component Stress & Core `3V3` Budget**:
  - `Q1401`: `VDS_max_op = 3.444 V` vs `30 V` abs max (`11.5%`); `VGS_max_op = 3.47 V` vs `±12 V` (`28.9%`); `ID_max_op = 16.19 mA` vs `4.7 A @ 70°C` (`0.34%`); `IDSS ≤ 1 µA @ 25°C / 5 µA @ 55°C << KAQY212A IFOFF_min = 200 µA`.
  - `R1401 (100 Ω 1%)`: limits transient MCU gate-charge peak to `I_peak ≈ 3.3 V / (100 + 3 + ~35 Ω_MCU) ≈ 24 mA` (theoretical max `32.5 mA` ignoring MCU `Ron`, `τ ≈ 103 Ω × 630 pF ≈ 65 ns` per `Ciss = 630 pF`, `Rg = 3 Ω` typ on `AO3400A.pdf` p.2), suppressing gate ringing and keeping ATtiny1616 I/O within `40 mA` abs max. Steady-state DC power `≈ 1 pW` (`<< 100 mW`).
  - `R1402 (10 kΩ 1%)`: draws **`0 mA`** when BMC OPEN and `3.3 V / 10 kΩ = 0.33 mA` typ (`3.47 V / 9.9 kΩ = 0.35 mA` max) from `CORE-U 3V3` when BMC CLOSED (`0.44%` of `TPS70933` `80 mA` limit). Power: `1.09 mW` nom, `1.22 mW` max (`1.22%` of `100 mW`).

### P2-03 — Micro-Gate Artifacts (`PASS`)
- `netlist_verify.json`: `ok: true`, `expectedNetCount: 4`, `actualNetCount: 4`, `errors: []`. Exact pin-net match: `ADX_P04_BMC_CTRL: [R1401.1, R1402.1]`, `BMC_GATE: [Q1401.1, R1401.2]`, `BMC_LED_K: [Q1401.3]`, `GND: [Q1401.2, R1402.2]`.
- `bom.csv`: 3 rows (`Q1401 = C20917 AO3400A`, `R1401 = C22775 0603WAF1000T5E`, `R1402 = C25804 0603WAF1002T5E`), quantities `1` each, 100% match to `sheet.json` and `netlist.json`, `0` `NT*` entries.
- `drc.json`: `strictPass: false`, `0` errors, `1` warning (`SHOWDANDLING` on `$1N5`).
  - *Verification*: Corresponds to the sole single-pin cross-page net on `S14` (`BMC_LED_K`, connecting `Q1401.3` to `S13` `U1301.2`). Expected single-sheet artifact; verify `strictPass: true` (`0` warnings) in Phase 3 integrated DRC.

### P2-04 — Visual & Schematic Quality (`PASS`)
Direct visual inspection of `2_pages/S14_DRV_BMC/schematic.png`:
- Title block `Page` cell (`S14_DRV_BMC`) fits cleanly on a single line with zero wrapping or clipping.
- Clean signal flow left-to-right, clear junction dot at `ADX_P04_BMC_CTRL`/`R1402`/`R1401`, unambiguous N-MOSFET symbol with body diode orientation, clear fail-safe note at bottom left.
- *[NOTE-S14-01]*: `R1401` parameter text `±200ppm/°C` sits immediately beneath and barely touches the `BMC_GATE` horizontal wire (fully legible). Note also that EasyEDA library metadata for `C22775` prints `±200ppm/°C`, whereas the actual UNI-ROYAL PDF (`C22808_0603WAF1500T5E.pdf` p.6 §11) guarantees a tighter `±100ppm/°C` for all `0603 > 10 Ω` (harmless/conservative).

### P2-05 — Architecture & Naming Contract (`PASS`)
- 3M Parent rule: `Q1401` (`sch_pin_count = 3, pcb_pad_count = 3, max = 3 >= 3`), `EE = 01`, untagged; `R1401`/`R1402` are 2-pin children.
- Naming convention: `Q1401`, `R1401`, `R1402` match `PP = 14` regex cleanly.
- Cross-page NetPort contract: `ADX_P04_BMC_CTRL (IN)` ← `S01` (`CN0101.7` / `P04`, `OUT`), `BMC_LED_K (IN)` ← `S13` (`U1301.2`, `OUT`). Complies with `ADX-BUS-SPEC-v5.0` §3 & §5.3 (`P04` GPIO repurposing) and `parent_pages_manifest.json` (`real_comps = 3`, `nt_count = 0`).

### P2-06 — Thermal, Derating & Environmental (`PASS`)
- `Q1401` (`AO3400A`): `TJ = -55°C to +150°C`, `PD = 0.9 W @ TA = 70°C`, `RθJA = 125 °C/W` max (`C20917_AO3400A.pdf` p.1). At `IF_max = 16.19 mA` and `+70°C` (`RDS(on)_max(2.5V, 70°C) ≈ 48 mΩ × 1.20 = 58 mΩ` per Fig. 4): `P_cond = (0.01619)^2 × 0.058 = 15.21 µW` (`0.0017%` of `0.9 W`, `ΔT < 0.002°C`).
- `R1401`, `R1402` (`0603WAF`): `-55°C to +155°C`, `100 mW` up to `+70°C`; actual max `1.22 mW` (`1.22%`).

### P2-07 — Downstream Handoffs (G3–G9) (`PASS`)
1. **G4/G6 Placement**: Keep `Q1401`, `R1401`, `R1402` strictly on the **primary (`GND`) side** of `U1301`, maintaining `>= 2.0 mm` L1/L2 clearance from the isolated `BMC_ISO_A/B` zone. Place `R1401` close to `Q1401.1 (G)`.
2. **G3 NetClass**: Route `ADX_P04_BMC_CTRL`, `BMC_GATE`, `BMC_LED_K` in `STD_SIG` (`0.20 mm` min / `0.25 mm` target; `Q1401` pad width `0.650 mm` clears easily).
3. **FW Contract**: Active-HIGH drive (`P04 = HIGH` → BMC CLOSED; `P04 = LOW` / Hi-Z → BMC OPEN). Write output latch `LOW` prior to enabling `P04` as output at boot, and never enable internal MCU pull-up on `P04` while configured as input.

---

## 4. Independent Audit Sign-Off

- **Counts**: `FAIL: 0` | `WARN: 0` | `PASS: 7`
- **Overall Verdict**: **`PASS`**
- **Gate Passage**: **`CLEARED`** (Verify standalone `SHOWDANDLING` on `BMC_LED_K` clears to `0` in Phase 3 integrated DRC.)
- **Sign-Off Declaration**: Audited independently in read-only isolation directly from primary files (`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `parts.sqlite`) and original manufacturer PDFs (`C20917_AO3400A.pdf`, `C22775_0603WAF1000T5E.pdf`, `C25804_0603WAF1002T5E.pdf`). All criteria pass with zero defects.
