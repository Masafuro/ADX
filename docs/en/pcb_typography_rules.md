<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PCB Silkscreen & Typography Rules

[ **English** | [日本語](../ja/pcb_typography_rules.md) ]

- **Specification Version**: **`v1.0`** (Aligned with `8858 Form Factor v0.2`)
- **Date**: 2026-12-20
- **Scope**: Top and Bottom silkscreen design across all ADX ecosystem PCBs (`CORE`, `CARD`, `PWR`, `BASE`, and reference templates)
- **Related Specifications**: [8858 Form Factor Specification](8858_formfactor.md) | [ADX Hardware & FormFactor Design Guidelines](adx_formfactor_guidelines.md) | [`ADX-BUS-SPEC-v5.0` (SSOT)](../spec/ADX_PINOUT.md)

---

## 1. Design Philosophy

PCB silkscreen is not merely "cramming `0.8–1.0 mm` fab-limit glyphs into spare gaps." It is a **product UI and hands-on field manual printed on a business-card-sized (`91 × 55 mm`) physical medium**.

1. **Do not confuse "threshold legibility" with "working readability."**
   * A `1.00 mm` capital height corresponds to roughly **`4 pt`** print type—below the psychophysical Critical Print Size (`0.2°` x-height visual angle). Using `1.00 mm` for operational labels causes slow reading, fatigue, and wiring mistakes.
2. **Map UX Zones (reader and viewing distance) 1:1 to discrete font tokens.**
   * Clearly separate information meant for end users, hands-on technicians, and close-up rework engineers so hierarchy is instantly visible from size alone.
3. **Restrict all text to 4 fixed tokens; forbid ad-hoc intermediate sizes.**
   * Eliminate arbitrary sizes such as `1.05 mm` or `1.15 mm`. Use only 4 tokens (`H1`, `H2`, `Body`, `Caption`) built on a **Perfect Fourth modular scale ($r \approx 1.333$)**.
4. **Balance ergonomics with standard Shenzhen fab capabilities (Vendor-Neutral DFM).**
   * Satisfy both the MIL-STD-1472 dark-background white-stroke halation guideline (`H / W ≈ 7–8`) and the safe silkscreen stroke floor of standard PCB fabs (**`W ≥ 0.15 mm`** / `6 mil`).

---

## 2. UX Zones (Reader & Viewing Distance)

| UX Zone | Target Reader & Scenario | Viewing Distance | Token | Purpose |
| :---: | :--- | :---: | :---: | :--- |
| **Zone A** | **End User (Identification & Setup)** | `40 – 50 cm+` | **`H1` / `H2`** | Board identification, external port selection, preventing power/data misconnection |
| **Zone B** | **Operator / Technician (Wiring & Debug)** | `30 – 35 cm` | **`Body` (Base)** | 20P IDC pinout reading, jumper settings, LED status reading |
| **Zone C** | **Developer / Service (Probing & Rework)** | `20 – 25 cm` | **`Caption`** | Test pads, electrical fine print, version/credits, major component designators |
| **Zone D** | **Manufacturing / Assembly Only** | — | **Omit (Assembly Layer)** | Generic passive designators (`R*`, `C*`). Eliminates visual clutter on the board face |

---

## 3. Discrete 4-Token Font Scale

Anchor **`Body` at `1.50 mm`** (equivalent to `6 pt` print cap height at `30 cm` working distance) and scale by a Perfect Fourth ($r \approx 1.333$) to define the 4 official tokens.

### 3.1 Official Token Table (Metric mm)

| Token | Print Equiv.<br>*(Cap Height)* | Height `H` | Regular Stroke `W`<br>*(`H / W ≈ 7.5`)* | Bold Stroke `W`<br>*(`H / W ≈ 6.0`)* | Min Leading<br>*(Baseline Pitch)* | Ratio<br>*(vs. Body)* | Typical Usage |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`H1`** | `11 pt` *(Name)* | **`2.70 mm`** | `0.36 mm` | `0.45 mm` | `3.30 mm` *(1.22×)* | `1.80×` | Brand & product title (`ADX`, `CORE-U v4`) |
| **`H2`** | `8 pt` *(Manual)* | **`2.00 mm`** | `0.26 mm` | `0.33 mm` | `2.40 mm` *(1.20×)* | `1.33×` | Primary port labels (`USB-POW`, `USB-COM`), ratings (`5V 2A IN`, `DATA ONLY`), subtitles |
| **`Body`** | **`6 pt`** *(Card min)* | **`1.50 mm`** | `0.20 mm` | `0.25 mm` | `2.25 mm` *(1.50×)* | **`1.00×` (Base)** | **20P IDC pinout labels**, `P1▲`, LED labels (`SYS`, `MCU`), jumper labels, `NO THT` |
| **`Caption`** | `4.5 pt` *(Close-up)* | **`1.10 mm`** | **`0.15 mm`** *(Floor)* | *(Not permitted)* | `1.65 mm` *(1.50×)* | `0.73×` | Test pads (`3V3`, `5V`, `GND`), spec fine print, credits (`ARLE.cc`), major IC/connector refs (`CN1001`, `U0901`) |

> [!IMPORTANT]
> - **`H < 1.00 mm` and `W < 0.15 mm` (`6 mil`) are strictly forbidden ([MUST NOT]).**
> - Bold stroke on `Caption` fills in closed counters (`0`, `8`, `B`, `E`); **`Caption` is Regular (`0.15 mm`) only**. Promote emphasized information to `Body` or higher.

### 3.2 CAD / Automation Constants (`mil` Conversion)

Standard constants for EasyEDA Pro (`1 unit = 1 mil = 0.0254 mm`) and generator scripts:

```js
export const ADX_SILK_TYPE = {
  H1:      { h_mm: 2.70, w_reg_mm: 0.36, w_bold_mm: 0.45, h_mil: 106.3, w_reg_mil: 14.2, w_bold_mil: 17.7 },
  H2:      { h_mm: 2.00, w_reg_mm: 0.26, w_bold_mm: 0.33, h_mil:  78.7, w_reg_mil: 10.2, w_bold_mil: 13.0 },
  BODY:    { h_mm: 1.50, w_reg_mm: 0.20, w_bold_mm: 0.25, h_mil:  59.1, w_reg_mil:  7.9, w_bold_mil:  9.8 },
  CAPTION: { h_mm: 1.10, w_reg_mm: 0.15, w_bold_mm: 0.15, h_mil:  43.3, w_reg_mil:  5.9, w_bold_mil:  5.9 },
};
```

---

## 4. Typeface, Emphasis & Mechanical Silkscreen Conventions

### 4.1 Typeface & Stroke Ratio (Halation Control)
* **Typeface**: Monoline vector sans-serif (`default` stroke font in EasyEDA Pro / KiCad). Do not use serif or decorative fonts.
* **White-on-Dark Stroke Rule**: White ink on dark solder mask blooms visually (irradiation/halation). Use **Regular (`H / W ≈ 7.5`)** as the default stroke weight per MIL-STD-1472 (`1/7–1/8`).

### 4.2 Emphasis Rules (Without Breaking the Scale)
To emphasize critical labels (voltage warnings, polarity, Pin 1) on monochrome silkscreen without inventing intermediate sizes:
1. **Bold Weight (`H / W ≈ 6.0`)** on `Body` or larger (`5V 2A IN`, `DATA ONLY`, `P1▲`).
2. **Borders & Dividers (`0.15–0.20 mm` stroke)** to group functional zones or warnings.
3. **Symbols**: Pair text with instant visual cues (`▲` for Pin 1, `+ / -` for polarity, `!` for caution).

### 4.3 Orientation, Clearance & Whitespace
* **Orientation**: Strictly **`0°`** (left-to-right when upright) or **`90°` CCW** (reading bottom-to-top). Do not mix `180°` or `270°` text.
* **Pad / Edge Clearance**: Keep all silkscreen **`≥ 0.15 mm`** (recommended `≥ 0.25 mm`) away from exposed pads, via openings, and board edges (including `R = 4.0 mm` corners).
* **Breathing Room**: Maintain **`0.4–0.5×` character height** whitespace between text and borders/adjacent groups (minimum `0.40 mm` inside pinout table cells).

### 4.4 Mechanical Aid Silkscreen & `FAB ID ZONE` (Vendor-Neutral DFM)
* **M3 Washer Outline Circles ([SHOULD])**: Draw **`Φ7.0 mm` (`R = 3.5 mm`, `0.15 mm` stroke)** circles on both Top and Bottom silkscreen centered on the four M3 mounting holes `(6, 6), (6, 52), (82, 6), (82, 52)` to show JIS/ISO flat washer bounds.
* **`FAB ID ZONE` ([SHOULD])**: Reserve a completely blank **`14.0 × 3.0–3.5 mm` rectangle** on `BottomSilkscreen`. Because order placeholders (`JLCJLCJLCJLC` / `WayWayWay`, etc.) and `Mark on PCB` solid reservation blocks **vary by PCB manufacturer**, keep them out of generic distribution Gerbers (Layer A) and **switch them per target factory in manufacturer-specific order packages (Layer B)** (see [8858 Form Factor Specification §7.2](8858_formfactor.md#72-vendor-neutral-order-number-management-fab-id-zone)).

---

## 5. `2.54 mm` 20-Pin IDC Pinout Strip Patterns

### Pattern A: `90°` Vertical 1:1 Pinout Strip (Standard for Production Boards: CORE-U / CARDs)
* **Layout**: Place each signal name (`GND`, `AIN`, `TX`, `5V`, etc.) rotated `90°` (bottom-to-top) directly below its corresponding `2.54 mm` pin column.
* **Token**: **`Body` (`H = 1.50 mm / W = 0.20 mm`)**.
* **Why it works**: On a `2.54 mm` pitch, `1.50 mm` height yields a **leading ratio of `2.54 / 1.50 = 1.69×` (`1.04 mm` clear gap)**—right in the ideal `1.4–1.7×` typographic sweet spot. With the `8858 v0.2` Right-Angle Eject Header, no tall shroud wall blocks the view, allowing direct 1:1 visual alignment with each pin.

### Pattern B: Horizontal Legend Grid (Reference CARD / Large Open Areas)
* **Layout**: A 2×10 bordered table (minimum `6.0 mm` column width × `4.6 mm` row height) listing logical pin IDs (`P01`–`P11`) and functions.
* **Token**: **`Body` (`1.50 mm`)** for primary functions and **`Caption` (`1.10 mm`)** for secondary pin numbers.

### Mandatory Common Elements
* **Pin 1 Indicator**: Place **`1▲`** or **`P1▲`** (`Body Bold`) at Pin 1, aligned with the square pad and ribbon stripe.
* **Bus Version Mark**: Print **`ADX-BUS v5.0`** (`Caption` or larger) in a visible location to prevent accidental mixing with legacy `v4.x` boards.

---

## 6. Anti-Patterns (Prohibited Practices)

- **Ad-hoc intermediate sizes** (`1.05 / 1.15 / 1.35 / 1.65 mm`) outside the 4 discrete tokens.
- **Silkscreen under `1.00 mm` height** (sub-`4 pt`, blurs on standard fabs and fails field readability).
- **Blanket passive designators (`R*`, `C*`) on Top Silkscreen**: Keep non-critical passives on the Assembly layer so user-facing labels remain crisp.
- **Text overlapping pads, vias, or M3 washer zones (`Φ7.0 mm`)**.
- **Approving silkscreen at 200–400% CAD zoom alone** without a `1:1` physical check.

---

## 7. Pre-Gerber Review Checklist

- [ ] **Token Compliance**: Every silkscreen string uses only `H1 (2.70)`, `H2 (2.00)`, `Body (1.50)`, or `Caption (1.10)`.
- [ ] **Minimums Met**: All glyphs satisfy `H ≥ 1.10 mm` (hard floor `1.00 mm`), `W ≥ 0.15 mm`, and `≥ 0.15 mm` pad/edge clearance.
- [ ] **UX Zone Alignment**: Port names and safety ratings use `H2+`; pinouts, LEDs, and jumpers use `Body+`.
- [ ] **Orientation**: Only `0°` and `90°` CCW text exist; no upside-down labels.
- [ ] **Zero Interference**: Clear of M3 `Φ7.0 mm` washer circles, component bodies, ejector latch sweeps, optical marker Quiet Zones (`M1–M4`), and `FAB ID ZONE`.
- [ ] **`1:1` Paper Print Verification**: Printed at **`100%` scale (`88.0 × 58.0 mm`)** on A4 paper and verified effortlessly legible at `30 cm` (technician) and `40–50 cm` (end user).

---

## 8. License

This specification is released under the **Creative Commons Attribution 4.0 International License (CC-BY-4.0)**.
