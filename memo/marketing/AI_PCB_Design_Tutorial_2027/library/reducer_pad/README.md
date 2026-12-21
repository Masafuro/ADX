<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad Library (`hardware/library/reducer_pad`)

**Reusable standard Reducer Pad (tapered transition / logical net-tie) library and batch synchronization/audit toolkit for enforcing true `One Net, One Rule` in EasyEDA Pro.**

- **Status**: **`Production Ready`** (Phases 0–4 live E2E verification PASS)
- **Specification (SSOT)**: [spec/reducer_pad_spec.md](spec/reducer_pad_spec.md) / [spec/catalog.json](spec/catalog.json)
- **Release Library (EasyEDA Pro)**: [easyeda/adx_reducer_pad.elibz](easyeda/adx_reducer_pad.elibz) (Manifest: [easyeda/manifest.json](easyeda/manifest.json))
- **Verification Report**: [report/reducer_pad_library_report.md](report/reducer_pad_library_report.md)
- **R&D Evidence Archive**: Internal `SANDBOX/Reducer_Pad` archive (historical spike and E2E artifacts, not bundled in this package)

---

## Standard 7-Device Lineup (`easyeda/adx_reducer_pad.elibz` v1.1.0)

| Device Name | Symbol | Intended Use | Pin 1 (Wide) | Pin 2 (Thin) | Center Pitch | BOM |
| :--- | :--- | :--- | :---: | :---: | :---: | :-: |
| **`ADX_RED_150_020`** | `ADX_SYM_REDUCER_2P` | 2A trunk → Kelvin sense / fine-pitch pin | `1.50 mm` | `0.20 mm` | `1.40 mm` | No |
| **`ADX_RED_150_025`** | `ADX_SYM_REDUCER_2P` | 2A trunk → voltage divider / LED / standard branch | `1.50 mm` | `0.25 mm` | `1.40 mm` | No |
| **`ADX_RED_150_030`** | `ADX_SYM_REDUCER_2P` | 2A trunk → HotRod QFN or `0.30 mm` high-current IC pin | `1.50 mm` | `0.30 mm` | `1.40 mm` | No |
| **`ADX_RED_150_040`** | `ADX_SYM_REDUCER_2P` | 2A trunk → LDO input / medium-current branch | `1.50 mm` | `0.40 mm` | `1.40 mm` | No |
| **`ADX_RED_150_070`** | `ADX_SYM_REDUCER_2P` | 2A trunk → Type-C VBUS (`0.70 mm` parallel 1A pin) | `1.50 mm` | `0.70 mm` | `1.40 mm` | No |
| **`ADX_RED_040_020`** | `ADX_SYM_REDUCER_2P` | `3V3` trunk → fine signal / narrow pin | `0.40 mm` | `0.20 mm` | `1.00 mm` | No |
| **`ADX_STAR_TIE_2P`** | `ADX_SYM_STARTIE_2P` | `AGND ↔ DGND` single-point ground / star tie | `0.50 mm` | `0.50 mm` | `1.00 mm` | No |

---

## Quick Start (Reuse Workflow)

### 1. One-Time Setup
In the EasyEDA Pro GUI, open **File → Import → EasyEDA (Professional)** and import [easyeda/adx_reducer_pad.elibz](easyeda/adx_reducer_pad.elibz) into your local library.

*(To rebuild `.elibz` after modifying the catalog specification)*:
```bash
python3 hardware/library/reducer_pad/tools/build_library_elibz.py
```

### 2. Schematic & PCB Placement (Human GUI & AI PBP Compatible)
- Place `ADX_RED_*` / `ADX_STAR_TIE_2P` (`NT*`) on the schematic. Connect the wide-trace net to Pin 1 and the thin-trace net to Pin 2.
  - **Note (AI/CLI placement)**: Always pass `addIntoBom = false` explicitly to `sch_PrimitiveComponent.create()`.
- Freely place, rotate, flip to Bottom Layer, and route on the PCB.

### 3. Batch Bridging-Copper Sync (Idempotent, Re-runnable Anytime)
After placement, routing, moving, or rotating, run this single command to generate or update trapezoidal bridging copper (`isBridgingCopper: true`) for all `NT*` instances:
```bash
node hardware/library/reducer_pad/tools/sync_reducer_pads.mjs \
  --session <sessionId> \
  --report sync_report.json
```
- Dry-run check only: `--dry-run`
- Remove tool-generated bridging copper only: `--clean-only`

### 4. Fail-Safe Audit & Clean Production CPL Generation
Always run before releasing manufacturing outputs to programmatically verify **missing bridges, BOM leakage, CPL leakage, and solder/paste mask openings**:
```bash
python3 hardware/library/reducer_pad/tools/verify_reducer_pads.py \
  --sync-report sync_report.json \
  --bom bom.csv \
  --cpl cpl_raw.xlsx \
  --out-clean-cpl cpl_clean.csv \
  --gerber gerber.zip \
  --out-json audit_report.json
```

---

## Directory Structure

```text
hardware/library/reducer_pad/
├── README.md                           # This file (quick start)
├── spec/
│   ├── reducer_pad_spec.md             # Standard specification (SSOT)
│   └── catalog.json                    # Nominal size catalog (SSOT)
├── easyeda/
│   ├── adx_reducer_pad.elibz           # Release EasyEDA Pro library (7 devices)
│   └── manifest.json                   # Deterministic UUID & SHA-256 manifest
├── tools/
│   ├── build_library_elibz.py          # Deterministic .elibz builder (MIT)
│   ├── sync_reducer_pads.mjs           # Batch bridging-copper sync CLI (MIT)
│   └── verify_reducer_pads.py          # Open-circuit FAIL audit, Gerber geometry check, CPL filter (MIT)
└── report/
    └── reducer_pad_library_report.md   # Final verification report & PBP integration guide
```
