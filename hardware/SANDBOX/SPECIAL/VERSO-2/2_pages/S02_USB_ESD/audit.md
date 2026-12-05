> **Auditor**: Independent Read-Only Subagent (`83c196c7-d10c-4964-b5a4-929c4d2ec015`)

# AUDIT REPORT 2: S02_USB_ESD

- **Target**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S02_USB_ESD` (`U0201`: `USBLC6-2SC6`, `C2827654`)
- **Verdict**: **PASS WITH WARNINGS** (`FAIL: 0, WARN: 2`)

## Verification Matrix
- **Pinout (6/6 vs Datasheet p.1)**: **PASS** (`1/6=I/O1 -> USB_OTG_DP`, `3/4=I/O2 -> USB_OTG_DM`, `2=GND -> GND_OTG`, `5=VBUS -> 5V_OTG_RAW`).
- **ESD Capacitance & Bypass**: **PASS** (`C_J = 0.35 pF` typ / `0.5 pF` max; `N_C0201` `100nF 50V X7R` to `GND_OTG`).
- **`netlist_verify.json` / `drc.json` / BOM / v1.3**: **PASS** (`4/4` nets, `drc=0`, 0 `NT*` leaks, strict `GND_OTG`).

## Findings (`FAIL: 0, WARN: 2`)
- **[WARN-1 | Visual]**: Bottom `USB_OTG_DM` wire crosses `U0201` `USBLC6-2SC6` text (0 electrical issues).
- **[WARN-2 | PCB Layout Contract]**: Enforce zero-stub flow-through routing (`J0101 -> U0201 -> U0401`) and place `N_C0201` immediately adjacent to `U0201` Pin 5–Pin 2 (`V_RWM = 5.0V`, `V_BR >= 6.0V`).
