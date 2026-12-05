# VERSO-2 Gate 8 (`8_ux_silk`) — UX Silkscreen & User/Service Documentation

- **Status**: `Ready for Review` (Independent Read-Only Audit **`VERDICT: PASS` — `PASS: 11 / WARN: 1 (resolved) / FAIL: 0`**)
- **SSOT EasyEDA Pro Project**: `Sandbox_VERSO2_INTEGRATED` (`64.0 × 110.0 mm`, 4-layer `JLC04161H-7628`)
- **Copper Immutability Proof (`copper_lock_sha256`)**:
  - Expected (G7 Frozen): `286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063`
  - Actual (Post-G8 Live): `286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063`
  - **`copper_lock_unchanged == true`** (`100%` bit-for-bit match!)

---

## 1. Key Gate 8 UX Silkscreen & Verification Metrics

| Metric | Requirement | Verified Result | Evidence |
| :--- | :---: | :---: | :--- |
| **`copper_lock_sha256` Match** | `100%` unchanged vs G7 | **`true` (`286f93525e6f...`)** | [ux_silk_report.json](ux_silk_report.json) |
| **Live EasyEDA Pro Total PCB DRC** | `0` (`Non-Conn = 0` + `Conn = 0`) | **`0` (`0` + `0`)** | [ux_silk_report.json](ux_silk_report.json) |
| **Hero / Assembly Designator Triage** | Hero on L3, passive/`NT*` on L9 | **`12` Hero (L3) + `115` Asm (L9) = `127/127`** | [ux_silk_report.json](ux_silk_report.json) |
| **Gerber-Safe Pure ASCII Strings** | `0` non-ASCII stroke glyphs | **`55 / 55` pure ASCII (`0` violations)** | [audit.md](audit.md) |
| **Silk-on-Pad Bbox Overlaps** | `0` across all `386` pads | **`0` (`min gap >= 0.225 mm`)** | [audit.md](audit.md) |
| **`J1201` Physical Polarity (Top & Bottom)** | `0` polarity inversions | **Top: `BLK COM(-)` L / `RED V/OHM(+)` R; Bottom: mirrored match** | [audit.md](audit.md) |
| **12/12 Test Pads 3-Way Truth** | `preplace` == Silk == `USER_GUIDE` | **`12 / 12` exact match** | [audit.md](audit.md) |
| **Logos & `JLCJLCJLCJLC` Quarantine Box** | `ADX` + `ARLE.cc` + order box | **Upright non-mirrored on Bottom Silk** | [ux_bottom.png](ux_bottom.png) |
| **Independent Read-Only Audit Verdict** | `FAIL: 0` | **`PASS` (`PASS: 11 / WARN: 1 [fixed] / FAIL: 0`)** | [audit.md](audit.md) |

---

## 2. Visual Verification Renders & User Guide

- **Top Silk + Copper (Hero/Asm Hierarchy)**: [`8_ux_silk/ux_top.png`](ux_top.png)
- **Bottom Silk + Copper (Physical Backplate View — Upright `ADX` & `ARLE.cc` Logos, Safety/Spec Card, `JLCJLCJLCJLC` Box, Backside 2.5kV Barrier)**: [`8_ux_silk/ux_bottom.png`](ux_bottom.png)
- **Top Assembly Layer (Layer 9 — All 115 Non-Hero Designators Preserved)**: [`8_ux_silk/ux_assembly.png`](ux_assembly.png)
- **User & Service Guide**: [`8_ux_silk/USER_GUIDE.md`](USER_GUIDE.md)

---

## 3. Gate 8 Deliverables & Script

- [ux_silk_report.json](ux_silk_report.json) — Live copper lock verification, DRC `0`, silk inventory
- [USER_GUIDE.md](USER_GUIDE.md) — Complete operator, safety, firmware flashing, test-pad, and bring-up manual
- [audit.md](audit.md) — Independent Read-Only Gate 8 Audit (`VERDICT: PASS`)
- [../scripts/apply_g8_ux_silk.mjs](../scripts/apply_g8_ux_silk.mjs) — Idempotent UX Silk applier & copper-lock verifier

---

## 4. Carry-Forward Checklist for Gate 9 (`9_release/`)

1. Export complete JLCPCB manufacturing package (`Gerber`, `Excellon Drill`, `BOM`, `CPL`, `.epro` backup) into `9_release/release_jlcpcb/`.
2. Run `verify_reducer_pads.py` (confirm `0` `NT*` BOM leaks, `0` `NT*` CPL leaks, `3/3` Gerber copper bridges verified!).
3. Re-verify `copper_lock_sha256 == 286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063` & Live Total DRC = `0`.
4. Run **Independent Read-Only Binary/DFM Audit** on the raw exported Gerber/Drill/BOM/CPL binaries (`FAIL: 0`) and generate `SHA256SUMS.txt`!
