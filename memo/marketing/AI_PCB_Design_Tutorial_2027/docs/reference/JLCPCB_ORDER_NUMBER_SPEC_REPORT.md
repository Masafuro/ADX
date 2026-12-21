<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB Manufacturing Order Number (`JLCJLCJLCJLC`) Specification Report

- **Date**: 2026-12-20
- **Purpose**: Establish vendor-neutral **`FAB ID ZONE`** conventions and concrete **JLCPCB ordering procedures** from primary sources for ADX-ecosystem boards (`8858 Form Factor v0.2`, expansion `CARD`s, and `CORE-U` controller boards).
- **Related Report**: [JLCPCB_MARK_ON_PCB_REPORT.md](JLCPCB_MARK_ON_PCB_REPORT.md) (separate feature: 2D barcode / incremental serial number)
- **Scope**: Current official JLCPCB specifications (`Order Number` / `Mark on PCB` / `Remove Order Number` / `Specify a location` / panel behavior) and comparison with other major Shenzhen PCB fabs.
- **Live Order UI Observation (2026-12-20)**: During an actual `Prototype CARD v1` order, the JLCPCB order form **did not display a `Remove Order Number` option** and showed only `Mark on PCB: 2D barcode (Serial Number)` (the UI may have been updated to retire or consolidate the option; always verify on each order).

---

## 1. Executive Summary

1. **Default behavior**: For production tracking, JLCPCB automatically silkscreens an order number (alphanumeric / barcode) onto an open area on the top or bottom side if left unspecified.
2. **Official control is the 3-way `Remove Order Number` option** *(do not confuse with the separate `Mark on PCB` option — see §2.2)*:
   - **`No` (default)**: The factory picks an arbitrary open location (risk of landing in a visible area or over UI silkscreen).
   - **`Specify a location` (free)**: Place the exact string **`JLCJLCJLCJLC`** on the Gerber silkscreen layer and **explicitly select `Specify a location` under `Remove Order Number` on the order page**.
   - **`Yes` (complete removal)**: Omits order-number printing entirely (pricing varies by layer count and policy changes — from free on standard 2-layer boards to roughly \$1.50 on multilayer boards; verify the live cart quote every time).
3. **Panelization exception**: When **`Panel by JLCPCB`** is selected, the order number is normally printed on the **tooling strip / edge rail**, leaving the individual product boards clean.
4. **ADX recommendation**: Never bake `JLCJLCJLCJLC` into canonical repository Gerbers. Reserve a blank **`FAB ID ZONE` (recommended `14.0 × 3.0–3.5 mm`)**, then handle order numbers at order time (`Remove Order Number` preferred, or insert `JLCJLCJLCJLC` / `WayWayWay` into a vendor-specific Gerber copy with `Specify a location`).

---

## 2. Two Distinct JLCPCB Order Options (`Remove Order Number` vs. `Mark on PCB`)

### 2.1 `Remove Order Number` (Controls Factory Order Number `JLCJLCJLCJLC`)

| Order Option | Behavior | Typical Cost | Notes |
| :--- | :--- | :---: | :--- |
| **`No`** *(Default)* | Factory automatically places the number in an open spot | Free | Risk of printing near logos or pinout labels. Not recommended beyond prototypes. |
| **`Specify a location`** | Replaces the **`JLCJLCJLCJLC`** placeholder in the Gerber | **Free** | **Must be explicitly selected under `Remove Order Number`.** Placing the text without selecting this option causes the factory to miss it and print elsewhere. |
| **`Yes`** *(Full removal)* | Removes the order number from the board completely | Policy/layer-dependent<br>*(est.: 2L free to multilayer ~\$1.50/batch)* | Free vs. paid status changes with layer count (1–2L vs. 4–6L+) and policy revisions; verify at checkout. |
| **`Panel by JLCPCB`** *(Reference)* | JLCPCB panelizes the design and puts the number on the edge rail | — | One of the most reliable ways to keep board faces clean (edge rail width `>= 5 mm` recommended). |

### 2.2 `Mark on PCB` (Separate Feature: Adding 2D Barcodes / Serial Numbers)

> [!CAUTION]
> **Correction (2026-12-20)**: Earlier drafts conflated these features.  
> **`Mark on PCB`**, documented in JLCPCB's [How to mark on PCB](https://jlcpcb.com/help/article/how-to-mark-on-pcb), is **completely separate from `JLCJLCJLCJLC` (the order number)** and defaults to off.

- **Purpose**: Adds a **2D barcode (QR / DataMatrix) and/or incremental serial number** for product traceability.
- **Positioning**: Select `Specify Position` during ordering and draw a **solid filled block** on the silkscreen layer (not the text `JLCJLCJLCJLC`):
  - **2D barcode (with or without serial number)**: **`5 × 5 mm` / `8 × 8 mm` / `10 × 10 mm` solid filled square**
  - **Serial number only**: **`2 × 10 mm` solid filled rectangle**
- **Verification**: Selecting `Confirm Production File` exposes the added marking on the `qrt` / `qrb` layer.

> [!WARNING]
> **Most common mistake**:  
> Adding `JLCJLCJLCJLC` to the Gerber and **forgetting to select `Specify a location` under `Remove Order Number`** prints both the literal placeholder string and a second real order number elsewhere (double marking). Always keep this on the ordering checklist.

---

## 3. Technical Rules for `JLCJLCJLCJLC` Placement (Official Guidelines & DFM)

| Parameter | Official Requirement / Recommendation | ADX Safe Baseline |
| :--- | :--- | :--- |
| **Exact String** | **`JLCJLCJLCJLC`** (all caps, 12 characters, exact match) | No extra prefix, suffix, spaces, or quotes. |
| **Layer** | `Top Silkscreen (*.GTO)` or `Bottom Silkscreen (*.GBO)` | **Default to `Bottom Silkscreen` (inside `FAB ID ZONE`)**. Hiding under ICs/connectors is also allowed. |
| **Height (`H`)** | Help-article minimum **`>= 0.8 mm`** (`32 mil`)<br>Standard silkscreen capability **`>= 1.0 mm`** (`40 mil`) | Use **`H = 1.0–1.1 mm`** (`40–43 mil`) for safe rendering across all standard lines. |
| **Stroke Width (`W`)** | Standard minimum **`>= 0.15 mm`** (`6 mil`)<br>*(0.10 mm only on high-precision options)* | Strictly enforce **`W >= 0.15 mm` (`6 mil`)**. |
| **Stroke-to-Height Ratio** | Recommended **`1 : 6`** | `H = 1.0 mm / W = 0.15 mm` (`1 : 6.67`) or `H = 1.1 mm / W = 0.15 mm` matches well. |
| **Pad / Mask Clearance** | **`>= 0.15 mm` (`6 mil`)** from exposed copper / solder mask openings | Overlap with exposed copper or pads is **automatically clipped/removed** in CAM. Place over solder mask or bare FR-4. |
| **Estimated Width** | 12 characters × pitch (~`10–14 mm` at `H = 0.8–1.0 mm`) | A **`14.0 × 3.0–3.5 mm`** zone provides comfortable margin. |
| **Character Spacing** | **`>= 0.15 mm`** to avoid ink bridging | Use a standard vector stroke font (e.g., EasyEDA `default`). |

> [!NOTE]
> **Reconciling `0.8 mm` vs. `1.0 mm`**:  
> JLCPCB's `JLCJLCJLCJLC` help article cites `0.8 mm` as the lower bound, whereas the general PCB Capabilities page lists `1.0 mm` as the standard minimum (`0.8 mm` as high-precision). Because [ADX PCB Silkscreen & Typography Rules](pcb_typography_rules.md) also sets a hard floor of `1.00 mm`, standardizing on **`H = 1.0 mm` (or `CAPTION 1.10 mm`) / `W = 0.15 mm`** is the most robust choice.

---

## 4. Comparison with Other Major PCB Vendors (Vendor-Neutrality Rationale)

| Vendor | Placeholder String | Order Option | Removal Option |
| :--- | :--- | :--- | :--- |
| **JLCPCB** | **`JLCJLCJLCJLC`** | `Specify a location` (free) | `Yes` / `Remove Mark` (free to small fee depending on layer count/policy) |
| **PCBWay / Seeed Fusion** *(PCBWay-fulfilled)* | **`WayWayWay`** | `Remove product No.` → `Specify a location` (free) | `Yes` (paid option) |
| **Elecrow / NextPCB / ALLPCB & general EMS** | **No shared standard string** | Typically requested via order notes, `ReadMe.txt`, or panel rail | Vendor-specific (small fee or rail placement) |

As shown above, `JLCJLCJLCJLC` is a **JLCPCB-specific convention**. Sending a canonical Gerber containing `JLCJLCJLCJLC` to another fabricator results in the literal string being permanently printed on the PCB.

---

## 5. Practical Application to ADX Boards

### 5.1 Recommended Two-Layer Workflow
1. **Layer A (Public Repository / Canonical Gerbers)**
   - **Never** bake `JLCJLCJLCJLC` or `WayWayWay` into canonical Gerbers.
   - Reserve a **`14.0 × 3.0–3.5 mm` `FAB ID ZONE`** in an open area of `BottomSilkscreen`.
2. **Layer B (Vendor-Specific Order Execution Only)**
   - **First choice (cleanest)**: If **`Remove Order Number` = `Yes`** is free or acceptably priced (~\$1.50), submit the **unmodified canonical Gerbers**.
   - **Second choice (free position control)**: On a temporary order copy only, place **`JLCJLCJLCJLC`** (JLCPCB) or **`WayWayWay`** (PCBWay) inside `FAB ID ZONE` at `H = 1.0–1.1 mm / W = 0.15 mm`, and **always select `Specify a location` on the order form**.
   - **Panelized orders**: Use `Panel by JLCPCB` (or custom panel edge rails) to keep order numbers off the product boards altogether.

### 5.2 Note Observed on Prior Test Board (`Prototype CARD v1`)
- The bottom silkscreen Gerber on `Prototype CARD v1` reserved a `14.0 × 3.5 mm` box on the lower left wing, **with the label `"FAB ID"` printed inside the box**.
- When creating a JLCPCB `Specify a location` copy, **delete `"FAB ID"` inside the box and replace it solely with `JLCJLCJLCJLC`** (or move `"FAB ID"` outside the box so the interior stays completely blank).
- Leaving the interior completely blank (or drawing the outline on a non-printed `DocumentLayer` only) also looks cleaner when ordering with **`Remove Order Number = Yes`** or from other fabs.

---

## 6. Reference Sources

- **JLCPCB Help / Capabilities**:
  - [How to mark on PCB (2D Barcode / Serial Number — separate feature)](https://jlcpcb.com/help/article/how-to-mark-on-pcb)
  - [JLCPCB Help Center (`Remove Order Number` / `JLCJLCJLCJLC` / `Specify a location`)](https://jlcpcb.com/help)
  - [JLCPCB PCB Capabilities — Silkscreen](https://jlcpcb.com/capabilities/pcb-capabilities) (standard min height `1.0 mm` / high-precision `0.8 mm` / stroke `0.15 mm` / recommended ratio `1:6` / pad clearance `0.15 mm`)
- **PCBWay Help**:
  - [Specify a location for product number (`WayWayWay`)](https://www.pcbway.com/helpcenter/)
- **Related ADX Specifications**:
  - `8858 Form Factor Specification v0.2` §7.2 (vendor-neutral `FAB ID ZONE` convention)
  - [ADX PCB Silkscreen & Typography Rules `v1.0`](pcb_typography_rules.md)
