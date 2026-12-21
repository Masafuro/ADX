<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad Library Standard Specification (SSOT v1.1)

- **Version**: `v1.1` (2026-12-01: added `ADX_RED_150_030` and `ADX_RED_150_070`, 7 devices total)
- **Machine-Readable Catalog (SSOT)**: [catalog.json](catalog.json)
- **Adopted Approach**: **Option A (`SYNC`-type `.elibz` library + batch sync CLI `sync_reducer_pads.mjs` + open-bridge `FAIL` audit `verify_reducer_pads.py`)**
- **Technical Validation Archive**: Internal Phase 0 spike report (`phase0_spike_report.md`, validated in prior test boards)

---

## 1. Design Philosophy (`One Net, One Rule` & Fail-Safe Operation)

1. **Decoupling electrical continuity from physical routing rules**:
   - Do not mix different trace widths, current tiers, or noise domains (e.g., a `2A` trunk at `1.50 mm` vs. a Kelvin sense branch at `0.20 mm`) under a single net name. Explicitly split nets on the schematic using a logical `NT*` component (Reducer Pad).
   - On the PCB, apply uncompromising `NetClass` rules to each side independently (e.g., `POWER_2A min=1.20 mm`), and bridge only the two pads of each `NT*` using EasyEDA Pro's native **bridging copper (`isBridgingCopper: true, networkList: [Net1, Net2]`)**.
2. **Zero physical footprint cost, zero BOM/CPL cost**:
   - On the fabricated board, the structure is pure copper covered by **full solder mask, zero paste mask openings, and zero silkscreen outline**.
   - Component count does not increase (`Add into BOM = no`), and `NT*` parts are stripped from CPL files by the manufacturing export and audit pipeline.
3. **Structural prevention of unbridged open circuits**:
   - Due to an EasyEDA Pro platform limitation, bridging copper cannot be embedded inside a footprint definition (documented in internal Phase 0 spike `phase0_spike_report.md`, Finding 6).
   - Therefore, the PCB batch sync CLI ([sync_reducer_pads.mjs](../tools/sync_reducer_pads.mjs)) and the audit CLI that immediately returns `FAIL` for any unbridged instance ([verify_reducer_pads.py](../tools/verify_reducer_pads.py)) are operated as an **inseparable toolkit** with the library.

---

## 2. Standard Lineup (Nominal Size Catalog)

All 7 devices are provided as the standard catalog. UUIDs are generated deterministically via `uuid5` from the namespace in `catalog.json`, so rebuilding never changes the UUIDs of existing devices.

| Device Name | Footprint Name | Symbol | Wide Width `W1` (Pin 1) | Thin Width `W2` (Pin 2) | Pad Length `L1 / L2` | Center `Pitch` | Raw Pad Gap | Primary Use |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`ADX_RED_150_020`** | `ADX_FP_RED_150_020` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.20 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A trunk → Kelvin sense / fine-pitch pin |
| **`ADX_RED_150_025`** | `ADX_FP_RED_150_025` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.25 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A trunk → voltage divider / LED / standard branch |
| **`ADX_RED_150_030`** | `ADX_FP_RED_150_030` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.30 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A trunk → HotRod QFN or `0.30 mm` high-current IC pin direct feed |
| **`ADX_RED_150_040`** | `ADX_FP_RED_150_040` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.40 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A trunk → LDO input / medium-current branch |
| **`ADX_RED_150_070`** | `ADX_FP_RED_150_070` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.70 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A trunk → Type-C VBUS (`0.70 mm` parallel 1A pin) breakout |
| **`ADX_RED_040_020`** | `ADX_FP_RED_040_020` | `ADX_SYM_REDUCER_2P` | `0.40 mm` | `0.20 mm` | `0.40 / 0.35 mm` | `1.00 mm` | `0.625 mm` | `3V3` trunk → fine signal / narrow pin |
| **`ADX_STAR_TIE_2P`** | `ADX_FP_STAR_TIE_2P` | `ADX_SYM_STARTIE_2P` | `0.50 mm` | `0.50 mm` | `0.45 / 0.45 mm` | `1.00 mm` | `0.55 mm` | `AGND ↔ DGND` single-point ground / star tie |

### Geometric Design Rationale
- **Raw pad gap `>= 0.55 mm`**: Provides sufficient clearance prior to bridging-copper sync (during pre-placement and manual routing) so pads do not violate `POWER_2A` or `ANALOG_SENSE` clearances (`0.25–0.30 mm`).
- **Smooth trapezoidal taper**: Transitioning `1.50 → 0.20 mm` over `Pitch = 1.40 mm` yields a single-side taper angle of approximately `24.9°`, avoiding abrupt step transitions or current crowding.
- **Compact overall footprint**: Maximum outer envelope is `1.85 × 1.50 mm` (roughly 0603–0805 class), allowing placement directly beneath shunt resistors or adjacent to IC pins.

---

## 3. Symbol, Footprint, and Device Conventions

### 3.1 Pin Numbering Convention (Mandatory)
- **Pin 1 (Left, `x = -20` / PCB `x = -Pitch/2`)**: Always **Wide (trunk side)** (symbol pin name `W`; `A` for Star-Tie).
- **Pin 2 (Right, `x = +20` / PCB `x = +Pitch/2`)**: Always **Thin (branch side)** (symbol pin name `T`; `B` for Star-Tie).

### 3.2 Symbol Design (`.esym`)
- `ADX_SYM_REDUCER_2P`: Trapezoidal body with purple outline (`#8800AA`) and fill (`#F3E5F5`), wider on the left and narrower on the right, making the wide-to-thin direction immediately clear.
- `ADX_SYM_STARTIE_2P`: Symmetric body with a pinched center/diamond (`#00695C` outline / `#E0F2F1` fill), visually representing a single-point star tie.
- Default `Designator` is `NT?`.

### 3.3 Footprint Design (`.efoo`)
- **Layer 1 (Top Layer)**: Contains only Pad 1 (`RECT`, `L1 × W1`) and Pad 2 (`RECT`, `L2 × W2`), with no embedded copper `FILL`.
- **Solder Mask & Paste Mask**: Both pads set `topSolderExpansion = bottomSolderExpansion = topPasteExpansion = bottomPasteExpansion = -3937.008` mil, with **zero manually drawn paste polygons on Layer 7/8** (guaranteeing `0` openings in Gerber `.GTS`/`.GBS`/`.GTP`/`.GBP`).
- **Silkscreen (Layer 3/4)**: Completely empty (zero interference with solder mask or legends).
- **Assembly Layer (Layer 9)**: Includes a trapezoidal (or star-tie) outline guide and a hidden `Designator` so human designers can immediately read orientation and width transition in the PCB GUI.

### 3.4 Device Attributes (`device.json`)
All devices carry these standard attributes:
- `"Add into BOM": "no"` (Note: when calling `sch_PrimitiveComponent.create()` via CLI, always pass `addIntoBom = false` explicitly to override the API default of `true`.)
- `"Convert to PCB": "yes"`
- `"Designator": "NT?"`
- `"ADX_Type": "ReducerPad"`
- `"ADX_Category": "reducer" | "star_tie"`
- `"ADX_Wide_mm": "<W1>"` / `"ADX_Thin_mm": "<W2>"`

---

## 4. Bridging-Copper Sync & Idempotency Rules (`sync_reducer_pads.mjs`)

1. **Target identification**: Selects all PCB component instances whose footprint name matches `ADX_FP_RED_*` / `ADX_FP_STAR_*` or whose device name/attribute matches `ADX_RED_*` / `ADX_STAR_TIE_*` / `ADX_Type=ReducerPad`.
2. **Trapezoid polygon computation**: Reads each instance's live layer (Top=`1` / Bottom=`2`) and actual Pad 1 / Pad 2 center coordinates `(x1, y1)`, `(x2, y2)` from the active PCB. Computes a 4-vertex trapezoid along the unit normal `(nx, ny)` perpendicular to the pad axis using half-width `W1/2` at Pad 1 and `W2/2` at Pad 2 (automatically handles arbitrary rotation angles and bottom-layer flips).
3. **Identifying tool-generated bridging copper (protecting manual drawings, version-invariant)**:
   - `sync_reducer_pads.mjs` collects the set of connected net pairs `{ {Pad1Net, Pad2Net} }` across all detected `NT*` instances and deletes/regenerates only those `FILL` objects where `isBridgingCopper === true` and `networkList` matches that set. This avoids relying on custom properties or sentinel stroke widths that EasyEDA may normalize on save.
   - Regular copper fills, ground pours, and manually placed bridging copper for other nets are never modified, allowing safe repeated re-synchronization after edits.
4. **DRC / Region Rule preservation**: Backs up and automatically restores the active DRC configuration (`getCurrentRuleConfiguration`, `getNetRules`, `getRegionRules`) around `setDocumentSource()`, then invokes `rebuildAllCopperRegions()`.

---

## 5. PBP Schematic, Net Naming, and Audit Conventions

- **Reference designator**: `NT` prefix (e.g., `NT201`, `NT202`, numbered within the owning page's range).
- **Page ownership rule**: Treated as a 2-terminal logical part (not a 3M Parent) and placed at the **entry of the branch-side schematic page that uses the thinner trace**.
- **Recommended branch net suffixes**:
  - Kelvin sensing: `*_SNS` (e.g., `VBUS_EFUSE_SNS`)
  - Voltage dividers: `*_DIV` (e.g., `VBUS_PROT_DIV`)
  - LDO / power branches: `*_LDO` / `*_BR` (e.g., `VBUS_PROT_LDO`)
  - LED power branches: `*_LED`
- **Mandatory audit gates (`verify_reducer_pads.py`)**:
  1. Every `NT*` on the PCB must have bridging copper on the same layer with `isBridgingCopper: true` and `networkList` matching `[Pad1Net, Pad2Net]` (any missing bridge immediately triggers `FAIL`).
  2. Gerber `.GTL`/`.GBL` must contain the bridging-copper polygon, and `.GTS`/`.GBS`/`.GTP`/`.GBP` must have `0` openings at `NT*` locations.
  3. No `NT*` may appear in the BOM, and a clean production CPL CSV excluding `NT*` must be generated and cross-checked against the BOM.
