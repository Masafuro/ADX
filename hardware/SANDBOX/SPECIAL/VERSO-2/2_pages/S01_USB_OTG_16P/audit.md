> **Auditor**: Independent Read-Only Subagent (`83c196c7-d10c-4964-b5a4-929c4d2ec015`)

# AUDIT REPORT 1: S01_USB_OTG_16P

- **Target**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S01_USB_OTG_16P` (`J0101`: `UC09-0B16F00P11`, `C36936538`)
- **Primary Datasheet**: `parts_db/datasheets/C36936538_UC09-0B16F00P11.pdf` (BXCONN, 2p)
- **Verdict**: **PASS WITH WARNINGS** (`FAIL: 0, WARN: 3`)

## Verification Matrix
- **Pinout (20/20 vs BXCONN PDF p.1)**: **PASS** (`A1/A12/B1/B12+17..20=GND_OTG`, `A4/A9/B4/B9=USB_VBUS_PIN`, `A5=USB_CC1`, `B5=USB_CC2`, `A6/B6=USB_OTG_DP`, `A7/B7=USB_OTG_DM`, `A8/B8=SBU1/2 NC`).
- **VBUS Reducer Pad (`N_NT0101`)**: **PASS** (`ADX_RED_150_030`: Pin 1 `5V_OTG_RAW` ↔ Pin 2 `USB_VBUS_PIN`; `add_into_bom: false`, **0 `NT*` BOM leaks**).
- **CC1 / CC2 Pull-downs**: **PASS** (separate `5.1kΩ ±1%` `R0101`/`R0102` `C23186` to `GND_OTG`).
- **`netlist_verify.json`**: **PASS** (`ok: true`, `7/7` nets, `0` errors). **v1.3 Naming & Strict `GND_OTG`**: **PASS**.

## Findings (`FAIL: 0, WARN: 3`)
- **[WARN-1 | Visual]**: `F_GND_BOT` overlaps `J0101` property block; `F_GND_TOP` cuts `y=580` bus; `USB_VBUS_PIN` label overlaps `A4` text; `R0101` text crosses `USB_OTG_DM/DP` wires (0 electrical shorts).
- **[WARN-2 | DRC]**: 1 expected standalone `SHOWDANDLING` warning on single-pin off-sheet port `5V_OTG_RAW`; verify 0 at G3 merge.
- **[WARN-3 | Mechanical/DFM]**: BXCONN `UC09-0B16F00P11` shell legs (`0.7 / 1.2 mm`) vs 1.6 mm PCB — verify paste-in-hole solder fill at PCBA/G4.
