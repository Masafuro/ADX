<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB `Mark on PCB` (2D Barcode / Serial Number) Official Specification Report

- **Date**: 2026-12-20
- **Official Reference**: https://jlcpcb.com/help/article/how-to-mark-on-pcb
- **Related Report**: [JLCPCB_ORDER_NUMBER_SPEC_REPORT.md](JLCPCB_ORDER_NUMBER_SPEC_REPORT.md) (**completely separate feature** from the factory order number `JLCJLCJLCJLC` / `Remove Order Number`)
- **ADX Application Context**: `8858 Form Factor Specification v0.2` §5 (`M4`) and prior prototype expansion boards (e.g., `Prototype CARD v1`)

---

## 1. Overview and Default Behavior

`Mark on PCB` is an optional JLCPCB manufacturing feature that **prints a 2D barcode and/or incremental serial number onto the PCB for user traceability (AOI, ICT, unit tracking, and ERP integration)**.

- **Default setting**: Off (no extra mark is printed unless requested).
- **Additional cost**: Per official documentation, the standard 2D barcode / serial number option carries **no service fee (free)**. *(Always verify the live quote in the checkout cart when ordering.)*
- **Difference from the factory order number (`JLCJLCJLCJLC`)**:
  - `Remove Order Number` / `Remove Mark` controls the internal tracking number JLCPCB prints for factory management.
  - **`Mark on PCB` (this report)** adds an optional **user-facing QR / Data Matrix / incremental serial number**.

---

## 2. Selectable Marking Options

| Parameter | Options / Specification | Notes |
| :--- | :--- | :--- |
| **Marking Type** | 1. `2D Barcode only`<br>2. `Serial Number only`<br>3. `Both 2D Barcode & Serial Number` | Even when both are combined, the Gerber reservation box only needs to match the **barcode square** (the serial number is placed automatically below it). |
| **2D Code Format** | **QR Code** or **Data Matrix** | ADX's own optical marker standard `M4` uses `DataMatrix ECC200` (`4.0 × 4.0 mm`). |
| **2D Code Size** | **`5 × 5 mm`** / **`8 × 8 mm`** / **`10 × 10 mm`** | Minimum size is `5 × 5 mm`. |
| **Positioning Mode** | Default (factory-chosen open area) / **`Specify Position`** | To specify placement, draw a **solid filled block** of the matching size on the silkscreen layer. |

### Serial Number Components
1. **Prefix**: Optional string (e.g., `ADX`, `2026`, etc.).
   - *Note*: When using `2D Barcode & Serial Number` together, space constraints omit the Prefix from the **printed text on the board surface, though it remains encoded inside the scanned 2D barcode payload**.
2. **Unique Code**: Random string preventing duplicates across multiple orders (selectable `Remove` if not needed).
3. **Incremental Number**: Starting value (**4–6 digits**), incremented by +1 per PCB.
   - *Note*: Due to panelization and yield handling, delivered units may contain occasional skipped numbers. Logging the actual scanned serial numbers upon receipt is recommended for strict unit traceability.

---

## 3. Strict Rules for `Specify Position`

Summary of the official guidelines:

### 1. Creating the Reserved Space (Silkscreen Layer)
- **`2D Barcode only` or `2D Barcode & Number`**:
  - Place a **solid filled square** matching the selected barcode size **exactly** (`5×5`, `8×8`, or `10×10 mm`) on the silkscreen layer (`Top` or `Bottom`).
  - **No separate reservation box is required for the serial number** (it is placed automatically **directly beneath** the barcode).
- **`Serial Number only` (Number-only)**:
  - Place a **`2 × 10 mm` solid filled rectangle** on the silkscreen layer.
- **Behavior when no matching solid block is found**:
  - Even if `Specify Position` is selected, marking will **not** be placed at the intended spot if a matching-size solid block is not detected. If there is insufficient open space anywhere on the board, **marking is skipped entirely and is not eligible for claims**.

### 2. Placement Considerations
- Keep the reserved area **clear of traces, drill holes, and other silkscreen elements** to maintain scan reliability and text legibility.
- Preferred substrate beneath the mark: **solder mask over a wide copper pour**, or **flat bare FR-4**.

---

## 4. Pre-Production Check (`Confirm Production File`)

- Selecting **`Confirm Production File`** during ordering lets you review the barcode and serial number placement in the engineer-prepared 2D preview / Gerber files.
- Markings added by JLCPCB are output on dedicated layers named **`qrt` (top)** or **`qrb` (bottom)**.

---

## 5. Applicability to ADX Boards

| Target | `Mark on PCB` Fit | Recommended Placement & Caveats |
| :--- | :---: | :--- |
| **`8858 v0.2` Standard Boards (e.g., `CORE-U v4`)** | **Good (`M4` reusable)** | The `M4` reservation box **`6.0 × 6.0 mm`** (centered at `(82.0, 14.0)`) fits a **`5×5 mm` `2D Barcode only`** mark with `0.5 mm` margin per side. However, **`2D Barcode & Number` is incompatible** because the serial text beneath it collides with the M3 washer seat. |
| **`Prototype CARD v1` (prior test board)** | **Limited (`M4` unavailable)** | Left/right SMD wings (`260 pads`) block the `M4` position. If used, place a **`5×5 mm` solid square** (or `2×10 mm` solid rectangle) on the **bottom left-wing lower flat zone (`X_cad = 3.5–10.5 mm, Y = 11.5–25.5 mm`)**. |
| **Vendor Neutrality** | **Caution (JLCPCB-specific)** | Leaving a solid white square in canonical repository Gerbers causes other fabricators to print a plain white box. Output it **only to JLCPCB-targeted order Gerbers via a build flag such as `FAB_ID_MODE`**. |

> [!NOTE]
> `Mark on PCB` makes **auto-incrementing serial numbers** convenient, but it is **vendor-specific and requires at least `5×5 mm`**. For an **open-source, fixed Board ID (`4.0 × 4.0 mm` DataMatrix)**, self-generation (e.g., via `gen_adx_datamatrix.py`) remains preferable. Choose between the two based on purpose (volume production traceability vs. vendor-neutral automated optical inspection).

---

## 6. Sources & Notes

- [JLCPCB Help: How to mark on PCB](https://jlcpcb.com/help/article/how-to-mark-on-pcb)
- *Note*: At the time of this investigation, Chrome remote debugging was unavailable, so official page details were compiled from direct excerpts and web search indices. Always verify current option names and pricing in the live order UI.
