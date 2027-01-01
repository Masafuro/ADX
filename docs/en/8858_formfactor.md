<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 8858 Form Factor Specification

[ **English** | [日本語](../ja/8858_formfactor.md) ]

- **Specification Status**: **`v0.2` (Current Standard — Right-Angle IDC, `R = 4.0 mm` Corners, Standard Slot-In Enclosure)**
- **Revision Date**: 2026-12-20
- **Reference Implementation (`v0.2` Compliant)**:
  - PCB Master Template: [ADX Reference CARD v1 Plan & Verification Record (JA)](../../hardware/CARD/Reference/v1/plan.md) (EasyEDA Pro strict DRC `0/0` PASS / [`Gerber_ADX_RefCARD_v1.zip`](../../hardware/CARD/Reference/v1/data/Gerber_ADX_RefCARD_v1.zip))
  - Standard Slot-In Enclosure: [ADX 8858 v1 Enclosure Concept (JA)](../../hardware/CARD/Reference/v1/enclosure/concept.md) (`build123d` Phase 1, `0.0000 mm³` interference verified, STEP/STL exported)
- **Legacy Baseline (`v0.1-alpha`)**: [Reference CARD v0 Spec (JA)](../../hardware/CARD/Reference/v0/concept.md) / [8858 Form Factor Study (JA)](../../hardware/CARD/Reference/v0/8858ff_plan.md) (proven in silicon on `CORE-U v3` and `Prototype CARD`)

---

## Overview

The **8858 Form Factor** is the standard physical and mechanical profile for the ADX modular hardware ecosystem. It unifies microcontrollers (ATtiny / ESP32 / RP2040), compact Linux compute modules (Raspberry Pi CM0 / Pi Zero, and CM4 / CM5 via rear-side mounting), and industrial expansion cards (isolated power, isolated RS-485/CAN, motor drivers, 24V I/O) under a single mechanical footprint.

**Revision `v0.2` (2026-12-20)** incorporates lessons from `CORE-U v3` hardware bring-up and enclosure prototyping. While remaining **100% compatible** with the core `88.0 × 58.0 mm` grid, `76.0 × 46.0 mm` M3 pitch, `ADX-BUS-SPEC-v5.0` electrical pinout, and `M1–M4` optical markers, `v0.2` introduces four major improvements:

1. **`R = 4.0 mm` Corner Fillets**: Yields exact integer straight edges (`80.0 × 50.0 mm`) for smooth slide-in enclosure insertion and safe handling.
2. **Right-Angle Eject Header Standard (Plan B: `(44.0, 47.0) mm`)**: Halves board height (`17.3 → 8.3 mm`), adds vibration-resistant ejector latches, and aligns 20P ribbon cables straight out the rear.
3. **Cable-Enclosed Standard Slot-In Enclosure (`96.0 × 90.0 × H24.0 mm`)**: Houses the entire 20P ribbon cable bend inside a PLC-standard `90 mm` depth envelope with interchangeable front faceplates and a removable rear cover.
4. **Vendor-Neutral DFM & PCB Typography Standardization**: Defines `2×3` back-to-back tab-routed panelization for standard Shenzhen factories, a vendor-neutral `FAB ID ZONE`, and the [ADX PCB Silkscreen & Typography Rules](pcb_typography_rules.md).

---

## 1. Evolution & Compatibility Matrix (`v0.1-alpha` → `v0.2`)

Existing `CORE-U v3` and `Prototype CARD` boards were manufactured to **`v0.1-alpha`** (`C0` corners + vertical IDC). Because `v0.2` preserves the **`ADX-BUS-SPEC-v5.0` pinout, `76.0 × 46.0 mm` M3 pitch, `3.0 mm` card guides, and `76.0 × 30.0 mm` optical marker grid**, `v0.1-alpha` and `v0.2` boards interconnect seamlessly via standard 20P IDC ribbon cables.

| Item | Legacy `v0.1-alpha` (2026-12-01) | **Current `v0.2` (2026-12-20)** | Compatibility & Rationale |
| :--- | :--- | :--- | :--- |
| **Board Outline** | `88.0 × 58.0 mm` (`1.52 : 1`) | **`88.0 × 58.0 mm`** (`1.52 : 1`) | **Fully compatible** |
| **Corner Treatment** | `C0` (sharp 90°, V-scoring) | **`R = 4.0 mm` fillets** (`80.0 × 50.0 mm` straight edges) | Smooth slide-in lead-in and edge safety; CNC tab-routing. |
| **M3 Mounting Pitch** | `76.0 × 46.0 mm` (`Φ3.30` / `Φ10.0` keep-out) | **`76.0 × 46.0 mm`** + **`Φ7.0 mm` washer silk** | **Fully compatible**; visually indicates washer boundary. |
| **20P IDC Header** | Vertical `(44.0, 51.0) mm` | **Right-Angle Eject Header `(44.0, 47.0) mm`, `180°`** | **100% `ADX-BUS v5.0` compatible**. Half height, latched, straight rear cable exit. |
| **Top/Bottom Edge Keep-Out** | All prohibited (components + copper) | **Copper-only prohibited (overhang allowed)** | Cleanly permits `C221002` (`+3.48 mm`) and front USB-C (`+1.0–+1.5 mm`) overhang without DRC errors. |
| **Standard Enclosure** | `70 mm` depth / Takachi `MB7-5-10` | **Cable-enclosed `96.0 × 90.0 × H24.0 mm` Slot-In** | Matches `90 mm` PLC depth class; halves DIN slot pitch (`18–20 mm`). |
| **Panelization** | `2×3` V-cut (`186 × 184 mm`) | **`2×3` Back-to-Back Tab-Routed (`120 × 278 mm`)** | Outward-facing IDC overhang yields near-zero FR-4 waste; vendor-neutral. |
| **Silkscreen Rules** | Unspecified | **[PCB Typography Rules](pcb_typography_rules.md)** | 4 discrete tokens (`2.70 / 2.00 / 1.50 / 1.10 mm`), `90°` pinout strip, `FAB ID ZONE`. |
| **Representative Boards** | `CORE-U v3`, `Prototype CARD` | `Reference CARD v1`, `CORE-U v4`+ | Electrically interchangeable via ribbon cable; `v0.2` is recommended for all new designs. |

---

## 2. Mechanical Specification

Absolute metric dimensions for mechanical designers (3D CAD, PLC vertical slide-in racks, sheet metal, CNC, and 3D printing).

### 2.1 Board Outline & Keep-Out Geometry
* **Board Outline:** `88.0 mm × 58.0 mm` (`1.6 mm` thickness, aspect ratio `1.52 : 1`)
* **Corner Treatment:** **`R = 4.0 mm` corner fillets** on all four corners (exact straight edges `80.0 mm × 50.0 mm`: `X = 4.0–84.0`, `Y = 4.0–54.0`)
* **Origin:** Bottom-left virtual corner intersection `(0.0, 0.0) mm`
* **Board Center:** `(44.0, 29.0) mm`
* **Mounting Hole Pitch:** `76.0 mm × 46.0 mm` (`6.0 mm` inset from virtual edges)
* **Mounting Hole Diameter:** `Φ3.30 mm` NPTH (M3 clearance)
* **Mounting Keep-Out:** `R = 5.0 mm` (`Φ10.0 mm`) centered on each hole (no traces/components/copper), plus **`Φ7.0 mm` (`0.15 mm` stroke) washer circles** on Top and Bottom silkscreen.
  * Minimum wall from `R = 4.0 mm` corner arc to M3 hole edge is `5.18 mm` diagonally (`4.35 mm` to straight edge), with `+1.83 mm` clear margin outside the `Φ10.0 mm` keep-out.
* **Effective I/O Edge:** `66.0 mm` along bottom edge (`X = 11.0 mm – 77.0 mm`)
  * **Front Connector Protrusion ([SHOULD])**: Front-edge connectors such as USB Type-C should protrude **`+1.0 to +1.5 mm`** past `Y = 0.0` so plug boots clear the `1.0 mm` internal gap + `2.0 mm` faceplate thickness cleanly.
* **Card Guide Keep-Out:** `3.0 mm` strip along both left and right edges (`50.0 mm` straight engagement length `Y = 4.0–54.0 mm`)
* **Bottom SMD-Only Zone:** `X = 3.0–11.0 mm` and `X = 77.0–85.0 mm`, `Y = 11.0–47.0 mm` (`8.0 × 36.0 mm × 2`; no protruding THT leads)
* **Usable Top Circuit Area (Below IDC):** `66.0 mm × 44.46 mm` (excluding `11 mm` side M3 strips and `Y > 44.46 mm` IDC footprint; deduct front I/O connector depth as needed)
* **Top/Bottom Edge Copper Margin:** `20 mil` (`0.508 mm`) copper keep-out along top and bottom edges (component body overhang permitted)

### 2.2 Ecosystem Module Fit Compatibility (Plan B: `Y_c = 47.0 mm`)

| Target Module | Fit | Geometric Basis |
| :--- | :---: | :--- |
| **Microcontroller Core (`CORE-U`, etc.)** | **Excellent** | `66.0 × 44.46 mm` top area fits front USB-C and `90°` pinout strip comfortably |
| **PRO Expansion CARD (12–14 mm terminals)** | **Excellent** | Retains `66.0 × 30.5–32.5 mm` central circuit & isolation band |
| **Raspberry Pi Zero (`65 × 30 mm`)** | **Excellent** | `33.46 mm` span between bottom M3 keep-out and IDC rear (`+3.46 mm` margin) |
| **Raspberry Pi CM0 (`41 × 35 mm`)** | **Excellent** | `9.46 mm` remains below IDC rear; front USB-C aligns directly to bottom edge |
| **Raspberry Pi CM4 / CM5 (`55 × 40 mm`)** | **Good (Rear)** | Bottom THT pads end at `Y = 44.83 mm`, leaving `+3.83 mm` for `Y = 1–41 mm` placement (keep bottom edge SMD-focused) |

### 2.3 Standard Enclosure Architecture (Cable-Enclosed, `90 mm` PLC Depth Class)

`v0.2` standardizes **internal 20P ribbon cable routing** inside the enclosure using three parametric package tiers (full CAD source & verified STEP/STL: [`hardware/CARD/Reference/v1/enclosure/`](../../hardware/CARD/Reference/v1/enclosure/concept.md)):

| Package | Outer (`W × D × H` mm) | Inner (`W × D × H` mm) | Wall & Corners | Key Features |
| :--- | :---: | :---: | :---: | :--- |
| **1. Slim Slot-In Single** *(Phase 1 Standard)* | **`96.0 × 90.0 × 24.0`** | `92.0 × 86.0 × 20.0` | `2.0 mm` wall / `C3.0` chamfer | Monocoque shell with `2.0 mm` card guide slots (`2.5 mm` engagement), interchangeable front faceplate (clamps PCB axially—zero PCB screws), and removable rear cover (`27 mm` cable duct). Support-free FDM printing. |
| **2. Dual-Stack Box** | **`96.0 × 90.0 × 40.0`** | `92.0 × 86.0 × 36.0` | `2.0 mm` wall / `C3.0` | `CORE + CARD` pair (`15 mm` board pitch, internal ribbon interconnect). |
| **3. PLC Vertical Rack** | **H `~100` × D `90` × W `(20N + 6)`** | H `94` × D `86` × `18–20/slot` | `2.5–3.0 mm` wall | DIN-rail multi-slot enclosure matching compact industrial PLCs (`CP2E`, `FX5U`, `KV Nano` `90 mm` depth) at half the slot pitch of vertical IDC. |

> [!TIP]
> **Rear Depth Budget (`86.0 mm` internal)**: `1.0 mm` front gap + `58.0 mm` PCB + `14.4 mm` closed latch overhang (`Y = 72.4`) + `12.6 mm` ribbon bend duct (`Y = 83.5` cable envelope → `+1.5 mm` margin to rear cover inner face at `Y = 85.0`). Underneath the PCB, `5.0 mm` vertical clearance leaves `2.0 mm` safety margin below `3.0 mm` THT solder leads.

#### Board-to-Board Pitch Guidelines (Flexible / Non-Binding)
Because switching to a Right-Angle IDC removes strict vertical height constraints, **actual board-to-board pitch is completely flexible** and can be chosen freely for each enclosure or stack. The three tiers below serve only as practical reference guidelines (same-orientation stacking: mated top IDC `~10.0 mm` + bottom THT leads `≤ 3.0 mm` + PCB `1.6 mm`; 2D reference drawing & DXF: [`hardware/CARD/Reference/v1/drawing/`](../../hardware/CARD/Reference/v1/drawing/README.md)):

| Tier | Guide Pitch `P` | Clearance (`P - 1.6`) | Typical Use |
| :--- | :---: | :---: | :--- |
| **Slim** | **`18 mm`** | `16.4 mm` | Low-profile MCUs and slim expansion cards (physical floor is roughly `16 mm`) |
| **Standard** | **`20 mm`** | `18.4 mm` | Matches the Phase 1 single-enclosure inner height (`5.0 + 1.6 + 13.4 = 20.0 mm`); comfortable room for terminal blocks and airflow |
| **Wide** | **`40 mm`** *(2 Slot)* | `38.4 mm` | Tall relays, heatsinks, or CM4/CM5 assemblies (2× Standard pitch for clean rack alignment) |

> These tiers are guidelines rather than hard restrictions—adjust freely to match component heights, thermal needs, or standard M3 standoff lengths.

---

## 3. Electrical & CAD Specification

Exact CAD reference coordinates for KiCad, Altium Designer, and EasyEDA Pro.

* **Board Outline (`Edge.Cuts`):** `3465 mil × 2283 mil` (`88.0 mm × 58.0 mm`)
* **Corner Fillets:** **`R = 4.000 mm`** (`157.5 mil`), arc centers at `(4.0, 4.0)`, `(4.0, 54.0)`, `(84.0, 4.0)`, `(84.0, 54.0) mm`
* **Origin:** Bottom-left virtual corner `(0, 0) mil` / `(0.0, 0.0) mm`
* **Mounting Holes (`Φ3.30 mm` / `130 mil` NPTH):**
  * Bottom-Left: `[236, 236] mil` (`(6.0, 6.0) mm`)
  * Top-Left: `[236, 2047] mil` (`(6.0, 52.0) mm`)
  * Bottom-Right: `[3228, 236] mil` (`(82.0, 6.0) mm`)
  * Top-Right: `[3228, 2047] mil` (`(82.0, 52.0) mm`)
* **Mounting Hole Pitch:** `2992 mil × 1811 mil` (`76.0 mm × 46.0 mm`)
* **20-Pin Right-Angle Eject Header (Plan B Standard):**
  * **Reference Part**: Nextron `Z-230011020209` (LCSC **`C221002`**, `-40 to +105 °C`, `3 A`, `8.3 mm` height) or equivalent MIL-DTL-83503 right-angle eject header
  * **Pin-Field Center**: **`(44.000, 47.000) mm`** / `[1732, 1850] mil`, rotated **`180°`** (`+Y` rear opening)
  * **Pin Coordinates**: `X = 32.570–55.430 mm` (`2.540 mm` pitch), odd bottom row (Pin 1 bottom-left) `Y = 45.730 mm` / even top row `Y = 48.270 mm`, drill `Φ1.100 mm` (`43 mil`) PTH
  * **Locating Boss Holes (`C221002`)**: `Φ2.800 mm` NPTH × 2 at **`(26.730, 46.470) mm`** and **`(61.270, 46.470) mm`**
  * **Mechanical Envelope**:
    * X span: `21.52–66.48 mm` (`44.96 mm` wide; `10.52 mm` per side to M3 keep-out, `12.52 mm` per side to optical markers `M1/M2`)
    * Y span: rear body `44.46 mm` / front shroud `61.48 mm` (`+3.48 mm` overhang) / closed latches `72.40 mm` (`+14.40 mm`) / cable bend envelope `83.50 mm`
    * Z height: `8.3 mm` body (`~8.9 mm` with latches, `~10.0 mm` mated), bottom THT lead protrusion `≤ 3.0 mm`
* **Long-Edge Copper Margin:** `≥ 20 mil` (`0.508 mm`) from top and bottom edges
* **Card-Guide Copper Margin:** `≥ 3.0 mm` from left and right edges
* **Recommended Component Grid:** `100 mil` or `50 mil`

### 3.1 Standard Multi-Layer Prohibited Areas

Place and lock the following **8 `Multi-Layer` Prohibited Areas** during PCB pre-placement. In `v0.2`, `EDGE_T` and `EDGE_B` prohibit copper only so overhanging `C221002` and USB-C bodies pass strict DRC cleanly.

| Region ID | Target | Geometry (`mm`, origin `(0, 0)`) | Prohibited Scope | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| **`ADX_8858_CARD_GUIDE_L`** | Left Card Guide | Rect `X = 0.000–3.000, Y = 4.000–54.000` | All *(Comp + Copper)* | Prevents rail contact; auto-clears planes |
| **`ADX_8858_CARD_GUIDE_R`** | Right Card Guide | Rect `X = 85.000–88.000, Y = 4.000–54.000` | All *(Comp + Copper)* | Same as above |
| **`ADX_8858_EDGE_B`** | Bottom Router Margin | Rect `X = 4.000–84.000, Y = 0.000–0.508` (`20 mil`) | **Copper Only** *(Comp OK)* | Protects routed edge while allowing USB-C overhang (`+1.0–+1.5 mm`) |
| **`ADX_8858_EDGE_T`** | Top Router Margin | Rect `X = 4.000–84.000, Y = 57.492–58.000` (`20 mil`) | **Copper Only** *(Comp OK)* | Protects routed edge while allowing Right-Angle IDC overhang (`+3.48 mm`) |
| **`ADX_8858_CORNER_BL`** | Bottom-Left M3 | Unified polygon: outer `R = 4.0 mm` + inner `R = 5.0 mm` arc at `(6.0, 6.0)` | All *(Comp + Copper)* | Protects `Φ10 mm` M3 keep-out & eliminates corner copper slivers |
| **`ADX_8858_CORNER_TL`** | Top-Left M3 | Outer `R = 4.0 mm` + inner `R = 5.0 mm` arc at `(6.0, 52.0)` | All | Same as above |
| **`ADX_8858_CORNER_BR`** | Bottom-Right M3 | Outer `R = 4.0 mm` + inner `R = 5.0 mm` arc at `(82.0, 6.0)` | All | Same as above |
| **`ADX_8858_CORNER_TR`** | Top-Right M3 | Outer `R = 4.0 mm` + inner `R = 5.0 mm` arc at `(82.0, 52.0)` | All | Same as above |

> [!NOTE]
> - Optional optical marker zones `M1–M4` (§5.1) are not added to Prohibited Areas because a uniform underlying GND plane improves optical contrast.

---

## 4. 20-Pin IDC Expansion Header, Power & Silkscreen

This form factor carries a 2×10-pin (`2.54 mm` pitch) Right-Angle Eject Header strictly compliant with the [ADX 20-Pin Bus Specification (SSOT)](../spec/ADX_PINOUT.md) (`ADX-BUS-SPEC-v5.0`).

### 4.1 Pin Assignment (Top View / `ADX-BUS-SPEC-v5.0`)
```text
[Top Row (Even Pins / Y = 48.27 mm / AIN Side: Pins 2, 4, ..., 20)]
P01/AIN  | P02/EXTCLK | P03/DE   | P05/RX   | P07/SDA  | P08/CS   | P10/MISO | GND      | VBUS | VBUS

[Bottom Row (Odd Pins / Y = 45.73 mm / Pin 1 & GND Side: Pins 1, 3, ..., 19)]
GND      | GND        | GND      | P04/TX   | P06/SCL  | GND      | P09/MOSI | P11/SCK  | VBUS | VBUS
```

* **Top-Side Pinout Silkscreen ([SHOULD])**: Place a **`90°` vertical `Body` (`1.50 mm`) pinout strip** (or horizontal legend grid) directly below the IDC rear (`Y = 39.0–44.0 mm`) along with `P1▲` and `ADX-BUS v5.0` per the [ADX PCB Silkscreen & Typography Rules](pcb_typography_rules.md).
* **3D Polarity & Key Verification ([MUST])**: Because right-angle IDC pin numbering can invert depending on whether the keying notch faces up or down, always verify on the 3D model and datasheet that **Top View bottom-left `(32.570, 45.730) = Pin 1 (GND)`** matches the red stripe of a standard 20P ribbon cable.

### 4.2 Power Requirements (`VBUS`)
* **Mandatory Operating Tolerance (All Boards [MUST]):** **`4.5 V – 5.5 V DC`** (nominal `5.0 V ±10%`, covering USB-C `vSafe5V` max and `2 A` voltage drop)
* **Recommended Sourcing Accuracy ([SHOULD]):** `4.75 V – 5.25 V DC` (`5.0 V ±5%`, never exceeding `5.5 V`)
* **Mandatory Sourcing Protection ([MUST]):** Over-current (`≈ 2 A`), short-circuit, and reverse-current blocking (Schottky / ideal diode / eFuse)

---

## 5. Optical Alignment & Board ID Markers (Optional Marker Zone)

Unchanged from `v0.1-alpha`, this two-layer silkscreen optical standard enables reliable open-source automated inspection under OSP finishes and low-cost USB cameras.

### 5.1 Layer 1: Spatial Standard — Optional Marker Zone ([MAY])

| Zone ID | Center `(X, Y)` | `mil` Equiv. | Reserved Area (`6.0 × 6.0 mm`) | Official Profile |
| :---: | :---: | :---: | :---: | :--- |
| **`M1` (Top-Left)** | `(6.0, 44.0) mm` | `[236, 1732] mil` | `X = 3.0–9.0, Y = 41.0–47.0` | Bullseye (`◎`) |
| **`M2` (Top-Right)** | `(82.0, 44.0) mm` | `[3228, 1732] mil` | `X = 79.0–85.0, Y = 41.0–47.0` | Bullseye (`◎`) |
| **`M3` (Bottom-Left)** | `(6.0, 14.0) mm` | `[236, 551] mil` | `X = 3.0–9.0, Y = 11.0–17.0` | Bullseye (`◎`) |
| **`M4` (Bottom-Right)** | `(82.0, 14.0) mm` | `[3228, 551] mil` | `X = 79.0–85.0, Y = 11.0–17.0` | DataMatrix ECC200 `10×10` |

* **Symmetric Grid (`76.0 × 30.0 mm` pitch)**: X coordinates match M3 holes (`6.0 / 82.0 mm`), keeping **`12.52 mm` lateral clearance** from `C221002` and `1.00 mm` Quiet Zone to card guides and M3 keep-outs.

### 5.2 Layer 2: Official Optical Profile ([SHOULD])
1. **Bullseyes (`M1–M3`, `Φ4.0 mm` body + `1.0 mm` QZ)**: Center white dot `Φ1.20 mm`, dark ring `0.90 mm`, outer white ring `OD Φ4.00 mm / ID Φ3.00 mm` (`0.50 mm` stroke).
2. **Board ID DataMatrix (`M4`, `4.0 × 4.0 mm` body + `1.0 mm` QZ)**: ECC200 `10×10` numeric (6-digit Board ID `000000–999999`), `0.40 mm` cell size, inverted white-on-dark polarity, L-finder on left & bottom edges.
   * **6-Digit Board ID Rule**: Compute `uint32_be(SHA-256(board_key)[0:4]) % 1_000_000` zero-padded to 6 digits from the UTF-8 canonical release base name (`board_key`, e.g., `ADX_Carrier_for_QT_Py_v1`). If a collision is detected when registering in the board table, rename `board_key` and recompute.
   * Generator: [`software/tools/gen_adx_datamatrix.py`](../../software/tools/gen_adx_datamatrix.py).
3. **Chiral Top/Bottom Detection**: Place Bottom-side markers at the **exact same physical coordinates** on `BottomSilkscreen` (never mirror manually). Viewing the flipped board reverses the scalene triangle winding from **CW (Top)** to **CCW (Bottom)**, uniquely resolving side, `0°–360°` rotation, and affine transform from the 3 bullseyes alone.

---

## 6. Unit Conversion & Theoretical Tolerances

All mil-to-mm conversions remain within **`±12 μm`**, fully absorbed by PCB fab tolerances (`±0.1–0.2 mm`) and M3 clearance holes (`~0.3 mm`).

| Dimension | Metric Nominal | `mil` Value | Exact Metric | Error | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **X Board Outline** | `88.0 mm` | `3465 mil` | `88.011 mm` | `+0.011 mm` (+11 μm) | Negligible |
| **Y Board Outline** | `58.0 mm` | `2283 mil` | `57.988 mm` | `-0.012 mm` (-12 μm) | Clearance-favorable |
| **Corner Fillet `R`** | `4.0 mm` | `157.5 mil` | `4.001 mm` | `+0.001 mm` (+1 μm) | `80.0 × 50.0 mm` straight edges |
| **X Pitch (M3 / Marker)** | `76.0 mm` | `2992 mil` | `75.997 mm` | `-0.003 mm` (-3 μm) | Absorbed by M3 hole |
| **Y Pitch (M3)** | `46.0 mm` | `1811 mil` | `45.999 mm` | `-0.001 mm` (-0.6 μm) | Virtually exact |
| **Hole Margin** | `6.0 mm` | `236 mil` | `5.994 mm` | `-0.006 mm` (-6 μm) | Edge-referenced |
| **IDC Center Y (`v0.2`)** | `47.0 mm` | `1850 mil` | `46.990 mm` | `-0.010 mm` (-10 μm) | Right-Angle Eject Header Plan B |
| **Y Pitch (Marker)** | `30.0 mm` | `1181 mil` | `29.997 mm` | `-0.003 mm` (-3 μm) | Chiral triangle short leg |

---

## 7. Vendor-Neutral DFM, Panelization & Order Number Policy

ADX is engineered to be manufacturable at any average standard PCB/PCBA factory (not locked to a single vendor).

### 7.1 Standard Panelization (`2×3 = 6 pcs` Back-to-Back Tab-Routed)

To support `R = 4.0 mm` corners and the `+3.48 mm` rear IDC overhang with near-zero FR-4 material loss:

* **Array**: 2 columns × 3 rows (**6 pcs / panel**)
* **Orientation**:
  * **Front I/O edges (`Y = 0`, USB-C) face inward back-to-back** across a **`4.0 mm` center gap** (safely clears `+1.0–+1.5 mm` overhang on both sides).
  * **Rear IDC edges (`Y = 58`) face outward into free air**, eliminating FR-4 waste from connector overhang.
* **Edge Rails**: `5.0 mm` rails along the two connector-free short ends (`Φ1.0 / Φ2.0 mm` fiducials and `Φ2.0 mm` tooling holes).
* **Finished Panel Size**: **`120.0 mm × 278.0 mm`** (`58×2 + 4 = 120`, `88×3 + 2×2 + 5×2 = 278 mm`).
* **Depaneling**: CNC contour routing + **mouse-bite tabs** (supports SMT-in-panel followed by post-depanel THT, or wave/selective soldering in panel).

```text
   ┌──────────[ Short-Side Edge Rail 5 mm ]──────────┐
   │                                                 │
◄═[IDC]  Board 1  [USB-C] │ 4 mm │ [USB-C]  Board 2  [IDC]═►
◄═[IDC]  Board 3  [USB-C] │ Gap  │ [USB-C]  Board 4  [IDC]═►
◄═[IDC]  Board 5  [USB-C] │      │ [USB-C]  Board 6  [IDC]═►
   │                                                 │
   └──────────[ Short-Side Edge Rail 5 mm ]──────────┘
       Panel Outline: 120.0 × 278.0 mm (2×3 = 6 pcs)
```

### 7.2 Vendor-Neutral Order Number Management (`FAB ID ZONE`)

Vendor-specific order placeholders (`JLCJLCJLCJLC` / `WayWayWay`, etc.) and traceability reservation blocks (such as JLCPCB `Mark on PCB` solid squares) are **not prohibited**. However, because their syntax, behavior, and checkout options **differ by PCB manufacturer**, they **must be switched per target factory** rather than treated as universal—separating generic distribution Gerbers from manufacturer-specific order packages (references: [JLCPCB `Remove Order Number`](../../memo/REPORT/development/JLCPCB_ORDER_NUMBER_SPEC_REPORT.md) / [JLCPCB `Mark on PCB`](../../memo/REPORT/development/JLCPCB_MARK_ON_PCB_REPORT.md)):

1. **Generic Distribution Gerbers (Layer A — Any Factory)**: When publishing vendor-neutral Gerbers intended for any manufacturer, reserve a completely blank **`14.0 × 3.0–3.5 mm` `FAB ID ZONE`** on `BottomSilkscreen` (do not put placeholder text like `"FAB ID"` inside the box) and keep single-vendor strings or solid reservation blocks out of the generic distribution set.
2. **Manufacturer-Specific Order Packages (Layer B — Target Factory, e.g., `release_jlcpcb/`)**: When preparing a release for a specific PCB factory, **adapt the vendor-specific placeholders or reservation blocks to that manufacturer's rules**, and explicitly document the **target factory and required checkout options** in the release notes / ordering checklist (strip or replace those markings when switching to another factory):
   * **General Fabs (Elecrow / NextPCB / EMS)**: Submit generic Gerbers (Layer A) directly.
   * **Primary Option (`Remove Order Number = Yes`)**: When available and free/acceptable at checkout, remove the factory order number without modifying Gerbers.
   * **Secondary Option (Free Location Override)**: According to the target fab's specification, place `JLCJLCJLCJLC` (JLCPCB) or `WayWayWay` (PCBWay / Seeed Fusion) at `H = 1.0–1.1 mm / W ≥ 0.15 mm` inside `FAB ID ZONE`, and explicitly select **`Specify a location`** at checkout (omitting the option causes double printing).
   * **Panel Ordering**: Use `Panel by JLCPCB` or a custom panel with **`≥ 5 mm` edge rails** so order numbers land on breakaway rails rather than product boards.
   * **Optional Traceability (e.g., JLCPCB `Mark on PCB`)**: Separate from `Remove Order Number`. When using factory 2D barcode / serial marking, emit the target fab's solid reservation block (`5×5 mm` square / `2×10 mm` rectangle for JLCPCB) in the fab-specific Gerber set, select **`Specify Position`**, and enable `Confirm Production File` (`qrt`/`qrb` layers). On the `M4` slot, only **`5×5 mm` `2D Barcode only`** fits (`Both` collides with the M3 keep-out below).
     * **ADX Standard 2D Barcode Payload (JLCPCB `5×5 mm` Data Matrix)**: **`Prefix = 6-digit Board ID`** (per §5.2 `SHA-256` rule) + **`Unique Code = Remove`** + **`Incremental Number = 4 digits`** (`0001–9999`), forming a **10-digit numeric-only payload**. This fits **`12 × 12` ECC200** exactly (`0.36–0.42 mm` cell pitch) while keeping `code[:6]` 100% compatible with static 6-digit `M4` Board IDs.

> [!NOTE]
> **Checkout UI Note (2026-12-20)**: During the `Prototype CARD v1` order, `Remove Order Number` was not shown in JLCPCB's UI (only `Mark on PCB: 2D barcode (Serial Number)` appeared). Always verify current checkout options and fees per order.

---

## 8. License

This specification is released under the **Creative Commons Attribution 4.0 International License (CC-BY-4.0)**.
