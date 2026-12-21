<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# EasyEDA Pro × PBP Operational Guide (`pbp_easyeda_guide.md` v3.0)

- **Version**: **v3.0** (2026-12-01 — verified on EasyEDA Pro V4.1.105)
- **Role**: Tool-specific rules, verified API behaviors, and pitfall workarounds for implementing [pbp_rules.md](pbp_rules.md) safely and deterministically with **EasyEDA Pro + MCP CLI**.
- **Prerequisite Safety Rules**: Always apply alongside `agent/easyeda/agent_rules.md` in the ADX repository (`doctor` connectivity check, forward-slash paths, measured pin coordinates, batching, settle waits, and session cleanup).

---

## 1. Phase 2: Schematic Drafting, Display & Verification Rules

1. **Offline Static Check with Zero Errors First (MUST)**:
   - Always run the static checker before drawing in EasyEDA to confirm **3M Parent compliance, 0 diagonal wires, 0 shorts, 0 unsplit T-junctions, 0 disconnections, and cross-page NetPort closure**.
2. **Coordinate Grid & Title-Block Avoidance (MUST)**:
   - Snap all components, wire vertices, NetFlags, and NetPorts to a **5 / 10 grid**, and place them at **`Y >= 225`** to avoid collisions with the EasyEDA A4 title block.
3. **Vertical Orientation for 2-Terminal Passives (`rot = 90`)**:
   - Horizontal (`rot = 0`) 0603/0805 resistors, MLCCs, and diodes tend to have native EasyEDA attribute text collide with the right-hand pin wire. Using **vertical orientation (`rot = 90`)** pushes attributes cleanly into right-hand whitespace and sharply improves first-pass render success (validated in v2).
4. **Unified Font Size & Pattern-2 Native Attribute Display (MUST)**:
   - Set all text except the page header title to **`fontSize = 8`**.
   - Never manually transcribe values, voltage ratings, or temperature characteristics from the DB as free text (source of typos and DRC drift). Instead, enable **`valueVisible = true, keyVisible = false`** on EasyEDA native attributes (`Designator`, `Name`, voltage rating, thermal/temperature rating, `Supplier Part`, `JLCPCB Part Class`, and `Tolerance` for resistors only).
5. **Native `×` Flag for Intentional N.C. Pins (MUST)**:
   - Record the justification in `sheet.json` under `intentional_nc`, and apply the green `×` flag in EasyEDA as follows (**passing measured `x, y` is mandatory to avoid shifting pin coordinates**):
     ```js
     await eda.sch_PrimitivePin.modify(pinId, {
       x: pin.x,
       y: pin.y,
       noConnected: true,
     });
     ```
6. **PNG Capture Timing & Session Isolation (MUST)**:
   - **Always export `schematic.png` before running `eda.sch_Drc.check()`** (error/warning markers may linger on the canvas after DRC).
   - Always close CLI-opened sessions inside `try { ... } finally { session.close(destroy: true); }`.

---

## 2. Phase 3: PCB Rule Injection, `Safe Spacing` & Region Rules

### 2.1 Separating Pad / Track Clearances in the 13×13 `Safe Spacing` Matrix (`AUD-01` Solution)
To support fine-pitch packages (QFN `0.40 mm`, VQFN `0.45 mm`, USB-C `0.50 mm` — physical pad gap ≈ `0.198 mm`) alongside wide clearances (`0.25–0.35 mm`) for high-voltage, analog, and high-current nets, explicitly separate the EasyEDA Pro 13×13 `Safe Spacing` matrix:
- **`SMD Pad ↔ SMD Pad` and `Track ↔ SMD Pad`**: **`0.15 mm`** (JLCPCB 1 oz minimum is `0.127 mm`; guarantees `0` unrouted pad DRC errors on fine-pitch footprints)
- **`Track ↔ Track`, `Copper`, and `Via`**: strict per-NetClass values (e.g., general `0.18 mm`, power/GND `0.20–0.25 mm`, USB differential `0.30 mm`, analog sense `0.35 mm`)

### 2.2 Verified EasyEDA API Behavior for Clearance & Differential Pair Injection
1. **`overwriteNetByNetRules()` (Beta API) Does Not Persist Payloads**:
   - Observed behavior keeps an empty array after passing a payload. Enforce critical inter-net clearances via native **`overwriteNetRules()`** NetClass / per-net `Safe Spacing` bindings, which EasyEDA reliably enforces using `max(ruleA, ruleB)`.
2. **Dual Sync for Differential Pairs (`Differential Pair`)**:
   - After calling `createDifferentialPair("DIFF_...", netP, netN)`, note that `overwriteNetRules()` retains `"default"` in the `"Differential Pair"` column of individual net rows. **Sync identical parameters into both the active default rule (`isSetDefault: true`) and the named rule** to guarantee DRC enforcement.
3. **Standardized Minimum Via Drill Diameter**:
   - Set via drill diameter `>= 0.30 mm` across **all NetClasses**, including `USB_DIFF_FS` (e.g., `OD 0.55–0.70 mm / drill 0.30–0.35 mm`). Do not define `0.25 mm` vias, as they fall outside the JLCPCB standard 2-layer free tier.

### 2.3 Local Fanout Region Rules & Preserving Rules Across `setDocumentSource()`
- To escape `0.35 mm`-clearance nets cleanly from a QFN, define a tight local Region Rule around the component (e.g., `U301_FANOUT`, `CLR_SIG_STD`) and verify with positive/negative control checks (0 errors inside, violation detected outside).
- **Critical Pitfall**: Calling `eda.sys_FileManager.setDocumentSource()` can reset Region Rule `Safe Spacing` inside EasyEDA. **Any script that calls `setDocumentSource()` must back up and automatically restore `getCurrentRuleConfiguration`, `getNetRules`, and `getRegionRules` around the call, and finish with `rebuildAllCopperRegions()`** (already implemented in `hardware/library/reducer_pad/tools/sync_reducer_pads.mjs`).

---

## 3. Phase 4: Human × AI GUI Collaborative Pre-Place Protocol

Verified workflow from `CORE-U_v2` Phase 4 allowing the EasyEDA Pro GUI (`origin: "user"`) and AI scripts to iterate without exclusive-lock collisions:

1. **Never Double-Open the Same Project**:
   - Opening a `projectUuid` via a separate CLI session while the human has it open in the GUI causes an exclusive-lock collision (`Cannot destructure property 'message'`).
   - **Rule**: During GUI collaboration, **perform readback → update unlocked components → `pcb_Document.save()` → `pcb_Drc.check()` directly on the active PCB tab (`documentType: 3`) of the human's `origin: "user"` session**.
   - **Strictly Prohibited**: **Never call `session.close` and never alter zoom/pan** on an `origin: "user"` session.
   - *Note*: If another tab (e.g., schematic) is active, `pcb_PrimitiveComponent.getAll()` returns empty. Ask the human to switch to the PCB tab, or have them save and close before reading from an isolated CLI session.
2. **Deterministic Parsing & Guard for Human `Lock` Attributes**:
   - Parse `"locked": true/false` directly from `COMPONENT` records in the `.epcb` JSON returned by `eda.sys_FileManager.getDocumentSource()`.
   - Always place **`if (isLocked) continue;`** at the top of AI placement loops to mechanically guarantee `0.000 mm` / `0.0°` drift on locked parts.
3. **`GND`-Hidden, Color-Coded Ratsnest Diagram for Human Review**:
   - Default ratsnests are visually flooded by `GND` airwires. Automatically render a **NetClass-color-coded MST (minimum spanning tree) ratsnest with `GND` hidden plus zoomed views of key blocks** from live readback coordinates for human review.

---

## 4. `ADX Reducer Pad` Operational Protocol (Mandatory in v3.0)

Authoritative specification: `hardware/library/reducer_pad/spec/reducer_pad_spec.md` and `hardware/library/reducer_pad/README.md` in the ADX repository.

### 4.1 One-Time Setup & 5 Standard Devices
- Import `adx_reducer_pad.elibz` (`hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz`) into the local EasyEDA Pro library via **File → Import → EasyEDA (Professional)**.

| Device Name | Use Case | Pin 1 (Wide) | Pin 2 (Thin) | Pitch |
| :--- | :--- | :---: | :---: | :---: |
| **`ADX_RED_150_020`** | 2A trunk → Kelvin sense / fine pin | `1.50 mm` | `0.20 mm` | `1.40 mm` |
| **`ADX_RED_150_025`** | 2A trunk → divider / LED / standard branch | `1.50 mm` | `0.25 mm` | `1.40 mm` |
| **`ADX_RED_150_040`** | 2A trunk → LDO input / medium-current branch | `1.50 mm` | `0.40 mm` | `1.40 mm` |
| **`ADX_RED_040_020`** | `3V3` trunk → fine signal / tight pin | `0.40 mm` | `0.20 mm` | `1.00 mm` |
| **`ADX_STAR_TIE_2P`** | `AGND ↔ DGND` single-point / star tie | `0.50 mm` | `0.50 mm` | `1.00 mm` |

### 4.2 Three-Step Schematic, PCB & Audit Workflow
1. **Phase 2 (Mandatory on Schematic Placement)**:
   - Passing `addIntoBom = undefined` to `sch_PrimitiveComponent.create()` via CLI lets the JS API default `true` override `device.json`'s `"no"`, leaking `NT*` into the BOM. **Always pass `addIntoBom = false` explicitly when placing via CLI.**
2. **Phase 5A (Batch Bridging-Copper Sync — Idempotent)**:
   - After human placement, rotation, bottom-side flip, and routing (or during intermediate checks), run the following to generate/update tapered bridging copper (`isBridgingCopper: true`) on all `NT*` devices without disturbing manual bridging copper or pours:
     ```bash
     node hardware/library/reducer_pad/tools/sync_reducer_pads.mjs \
       --session <sessionId> \
       --report 5_route/sync_report.json
     ```
3. **Phase 5B (Open-Circuit `FAIL` Audit & Clean CPL Generation)**:
   - Even with `addIntoBom: false`, EasyEDA's `getPickAndPlaceFile()` still outputs `NT*`. Always run the verifier before release to confirm **all 7 checks PASS (`0` unbridged opens, `0` mask/paste openings, `0` BOM leaks)** and produce the **`NT*`-filtered UTF-8 clean CPL CSV**:
     ```bash
     python3 hardware/library/reducer_pad/tools/verify_reducer_pads.py \
       --sync-report 5_route/sync_report.json \
       --bom 5_route/manufacturing/<board>_bom.csv \
       --cpl 5_route/manufacturing/<board>_cpl_raw.xlsx \
       --out-clean-cpl 5_route/manufacturing/<board>_cpl.csv \
       --gerber 5_route/manufacturing/<board>_gerber.zip \
       --out-json 5_route/reducer_pad_audit.json
     ```
4. **JLCPCB Order CAM Note (Avoiding EQ Holds)**:
   - `FlyingProbeTesting.json` inside the Gerber ZIP lists the two pads of each `NT*` under different net names. Add an order remark for JLCPCB: **"`NT*` (Reducer Pad) bridging copper is an intentional copper short (Net-Tie)."**

---

## 5. Verified EasyEDA Pro / JLCPCB Pitfall Catalog

Known pitfalls encountered during `CORE-U_v2` and `Reducer Pad` R&D. Account for all items in new scripts and audits.

| No | Observed Pitfall / Undocumented Behavior | PBP v3.0 Workaround |
| :-: | :--- | :--- |
| **1** | `getPickAndPlaceFile()` outputs an **`.xlsx` binary** even when saved with a `.csv` extension | Save raw output as `*_cpl_raw.xlsx`, then parse, strip `NT*`, and normalize to UTF-8 `*_cpl.csv` via `verify_reducer_pads.py` |
| **2** | Omitting `addIntoBom` in `sch_PrimitiveComponent.create()` defaults to **`true`** | Always pass `addIntoBom = false` explicitly for `NT*`, and verify `0` `NT*` rows in Phase 2 / 3 / 5B BOMs |
| **3** | `FILL` primitives embedded inside a footprint cannot retain `isBridgingCopper` (causes persistent intra-footprint short errors) | Always use the `SYNC`-type `.elibz` together with `sync_reducer_pads.mjs` and `verify_reducer_pads.py` |
| **4** | Calling `setDocumentSource()` can reset Region Rule `Safe Spacing` | Back up and restore DRC/Net/Region rules around the call, and run `rebuildAllCopperRegions()` afterward |
| **5** | Connectivity graph updates lag immediately after `pcb_PrimitiveVia.create` | Apply the settle wait (5–10 s) and `save()` from `agent_rules.md` before running DRC |
| **6** | Omitting `x, y` in `sch_PrimitivePin.modify(pinId, { noConnected: true })` shifts pin coordinates | Always pass the measured `pin.x` and `pin.y` alongside `noConnected: true` |
| **7** | Via drills `<= 0.25 mm` fall outside JLCPCB's 2-layer standard free tier (extra cost) | Standardize all NetClass minimum via drills to **`>= 0.30 mm`** in Phase 3 and verify `0` smaller drills directly from `.DRL` in Phase 5B |
| **8** | Scanned / drawing PDFs (connectors, LEDs, etc.) yield empty text extraction | Inspect directly via multimodal image reading (Pin 1 location, LED chamfer, THT thermal limit, MLCC actual height) |
| **9** | Reusing stock 0805 footprints for virtual parts leaks Layer 7 paste shapes into `.GTP`/`.GBP` | Always use `adx_reducer_pad.elibz` with dedicated `.efoo` footprints (zero paste shapes, zero silkscreen, mask/paste expansion `-3937`) |
| **10** | Opening a GUI-open project from a second CLI session triggers an exclusive-lock collision | Reuse the existing `origin: "user"` session during GUI collaboration; never close it or alter zoom/pan |
