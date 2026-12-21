<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad Reusable Library — Development & Verification Report

- **Completion Date**: 2026-12-01
- **Official Location**: `hardware/library/reducer_pad/` (promoted from internal `SANDBOX/Reducer_Pad/`)
- **Specifications & Deliverables**:
  - Standard specification & catalog: [reducer_pad_spec.md](../spec/reducer_pad_spec.md) / [catalog.json](../spec/catalog.json)
  - Release `.elibz` library: [adx_reducer_pad.elibz](../easyeda/adx_reducer_pad.elibz) ([manifest.json](../easyeda/manifest.json))
  - Tools: [build_library_elibz.py](../tools/build_library_elibz.py) / [sync_reducer_pads.mjs](../tools/sync_reducer_pads.mjs) / [verify_reducer_pads.py](../tools/verify_reducer_pads.py)
  - R&D & live E2E evidence (internal archive, not bundled in this package): `phase0_spike_report.md`, `run_e2e_verification.mjs`, `e2e_verification_summary.json`

---

## 1. Technical Constraints Discovered & Design Resolutions

| Finding / Andon Issue | Primary Evidence | Adopted Resolution |
| :--- | :--- | :--- |
| **1. EasyEDA Pro cannot embed bridging copper inside footprints** | `s0_6b_embed_epcb_anatomy.json` / S0-6C: an embedded `FILL` is forced to `FOOTPRINT_NET` (single net only); `isBridgingCopper` is stripped on import, leaving a permanent `Clearance Error in the same footprint`. | Officially adopted **Option A (`SYNC`-type `.elibz` + batch sync CLI + unbridged `FAIL` audit)**. |
| **2. Paste mask leakage when reusing off-the-shelf 0805 footprints** | `s0_4_gerber.zip`: stock R0805 footprints contain manually drawn paste polygons on Layer 7, so even a `-3937` pad expansion leaves openings in `.GTP`/`.GBP`. | Authored dedicated `.efoo` footprints from scratch (zero Layer 7/8 paste polygons, zero silkscreen, Assembly outline only), achieving `0` openings on both Top and Bottom. |
| **3. `addIntoBom: false` still appears in CPL exports** | `s0_4_cpl.xlsx`: excluded cleanly from the BOM, but `getPickAndPlaceFile()` still emits `NT*` rows. | Built CPL exclusion filtering, 100% BOM cross-checking, and clean UTF-8 CPL CSV output directly into [verify_reducer_pads.py](../tools/verify_reducer_pads.py). |
| **4. `FILL.width` sentinel values are normalized on EasyEDA save** | Caught immediately during the Phase 4 Pass 1 self-check (`0.197` was normalized, halting automatically with `persistedManagedCount: 0`). | Removed the sentinel hack; tool-managed bridging copper is identified by **matching the `[Pad1Net, Pad2Net]` net pair of detected `NT*` instances** (EasyEDA version-invariant and fully preserves manual bridging copper). |
| **5. CLI `sch_PrimitiveComponent.create` `addIntoBom` default trap** | `s0_6_embed_proof.json`: passing `undefined` for `addIntoBom` lets the JS API default (`true`) override `"no"` in `device.json`. | Standardized explicit `addIntoBom = false` for all CLI placements, plus automated BOM-leak detection in `CHK-04`. |

---

## 2. Phase 4 Live End-to-End Verification Results (All 7 Scenarios Passed)

All 7 scenarios were executed end-to-end in an isolated fresh EasyEDA Pro project using the internal verification harness (`run_e2e_verification.mjs`, recorded in `e2e_verification_summary.json`):

| Scenario | Test Scope | Measured Result | Verdict |
| :---: | :--- | :--- | :-: |
| **T1** | EasyEDA `extractLibInfo()` recognition of release `adx_reducer_pad.elibz` (initial v1.0.0 test run) | **5 devices / 2 symbols / 5 footprints** recognized with zero errors | **PASS** |
| **T2–T3** | In a separate project, placed 3 instances of `ADX_RED_150_020_SYNC` (Top 0° / Top 90° / Bottom 180°), 4 real components, Top/Bottom GND pours, and 1 human-drawn manual bridging copper; ran `sync_reducer_pads.mjs` Pass 1 | `Detected: 3`, `Created/Patched/Persisted: 3/3/3`, `Manual preserved: 1`, **Live PCB DRC Errors: `0`** | **PASS** |
| **T4** | Simulated human GUI edit (moved `NT1`) and re-ran `sync_reducer_pads.mjs` Pass 2 (idempotency check) | `Removed stale: 3`, `Manual preserved: 1`, `Created/Patched/Persisted: 3/3/3`, **Live PCB DRC Errors: `0`** | **PASS** |
| **T5** | Ran `verify_reducer_pads.py` against exported BOM, CPL, and Gerber files | **All 7 audit checks `PASS` (`FAIL: 0`)**: `CHK-01` through `CHK-07` passed. Clean output `e2e_cpl_clean.csv` contained only real parts `R1..R4` and matched the BOM exactly. `.GTS/.GBS/.GTP/.GBP` showed **`0`** openings at Reducer Pad locations; `.GTL/.GBL` confirmed **3/3 continuous copper polygons**. | **PASS** |
| **T6** | **[Negative Control: Open Detection]** Stripped bridging copper with `--clean-only` and ran `verify_reducer_pads.py` on the unbridged PCB | **Exit Code `1` (`FAIL`)** — `CHK-02` and `CHK-07` immediately flagged all 3 unbridged instances (`NT1, NT2, NT3`) with exact coordinates. | **PASS** |
| **T7a** | **[Negative Control: `One Net, One Rule` Enforcement]** Temporarily routed an illegal `0.20 mm` trace on `NET_W1` (`TRK_WIDE min=1.20 mm`) | EasyEDA Live DRC immediately raised `Physical Error (TRK_WIDE)`. | **PASS** |
| **T7b** | **[Negative Control: Bottom-Layer Safety]** Connected a third net (`GND`) to Bottom-layer `NT3` bridging copper | EasyEDA Live DRC immediately raised `Clearance Error (Fill Region to Track)`. | **PASS** |

---

## 3. Integration Checklist for Future PBP Revisions (v2.1 / v3.0)

When reusing this library on future ADX boards (e.g., next-generation `CORE-U` and expansion `CARD` designs), incorporate these 4 steps into the PBP workflow:

1. **Environment Setup**: Import [easyeda/adx_reducer_pad.elibz](../easyeda/adx_reducer_pad.elibz) once into EasyEDA Pro on the workstation.
2. **Phase 2 (Schematic)**: Place `ADX_RED_*` (or `ADX_STAR_TIE_2P` for single-point ties) as `NT*` at the branch-side page entry wherever a thin branch splits off a wide trunk (always pass `addIntoBom: false` explicitly during CLI placement).
3. **Phase 3–5A (Rule Injection & Human Routing)**: Enforce strict `One Net, One Rule` net classes on every net. After human GUI placement and routing (or at any intermediate checkpoint), run `sync_reducer_pads.mjs` to synchronize bridging copper for all `NT*` instances.
4. **Phase 5B (AI Final Audit & Release)**: Run `verify_reducer_pads.py` as a mandatory release gate and confirm all 7 checks report `PASS` with a clean CPL generated before approving manufacturing output.
