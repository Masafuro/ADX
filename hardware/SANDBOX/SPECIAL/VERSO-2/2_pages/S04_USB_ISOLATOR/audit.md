> **Auditor**: Independent Read-Only Subagent (`4e6c7011-994a-4814-867e-b67123f88b4d`) — **Round 2 Re-Audit (Post G2 Tier-S ANDON)**

# AUDIT REPORT 2: `S04_USB_ISOLATOR` (Round 2)

- **Verdict**: **`PASS WITH WARNINGS`**
- **Counts**: **`FAIL: 0, WARN: 2`**
- **Target Path**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S04_USB_ISOLATOR`
- **Round 1 Closure Summary**:
  - **`R0401..R0404` (`24 Ω ± 1%`, `C4198`) — RESOLVED**: Exact match to ADI `ADUM3160` PDF p.10 (`Z_OUTH 4–20 Ω + 24 Ω = 28–44 Ω` USB 2.0 FS spec).
  - **Cross-Page Single-Stage Verification (`S08_MCU_RP2354A/sheet.json`) — PASS**: `USB_ISO_DP` = `['PORT:P_USB_DP', 'U0801.52']`, `USB_ISO_DM` = `['PORT:P_USB_DM', 'U0801.51']` (duplicate resistors removed).
  - **`N_C0404` (`1 µF X7R`, `C28323`) — RESOLVED**: Matches ADI Fig. 5 guidance for fast `VDD1` ramp.
  - **Visual Collisions — MOSTLY RESOLVED**: Widening D−/D+ pitch to 70 units cleared all severe resistor and red-note collisions.

## 1. Contract, Netlist, DRC & BOM Gate Checks
| Check | Result | Evidence |
| :--- | :---: | :--- |
| v1.3 Naming | **PASS** | 11 unique tag-stripped bases (`U0401`, `N_C0401..06`, `R0401..04`); all `PP=04`. |
| Zero `NT*` leaks in `bom.csv` | **PASS** | 5 BOM rows / 11 components; 0 `NT*` leaks. |
| `netlist_verify.json` | **PASS** | `ok: true`, `expectedNetCount: 13`, `actualNetCount: 13`, `errors: []`. |
| `drc.json` | **PASS** | 0 non-`SHOWDANDLING` errors; 4 standalone boundary NetPort `SHOWDANDLING` warnings. |
| `GND_OTG` vs `GND_ISO` Isolation | **PASS** | Strict separation verified; only `U0401` crosses the 2.5 kVrms barrier. |

## 2. Pin-by-Pin Verification (`ADUM3160BRWZ-RL`, 16/16 Pins)
- All 16 pins (`1=VBUS1`, `2/8=GND1`, `3=VDD1`, `4=PDEN`, `5=SPU`, `6=UD-`, `7=UD+`, `9/15=GND2`, `10=DD+`, `11=DD-`, `12=PIN`, `13=SPD`, `14=VDD2`, `16=VBUS2`) verified **16/16 PASS** against ADI PDF Rev. C pp. 7–10.

## 3. Remaining Warnings (Non-Blocking)
- **[WARN-1]** Minor residual visual text touches on `USB_ISO_VDD1` label, `N_C0406` `"Basic Part"`, and `USB_DDM_ISO`/`USB_DDP_ISO` labels (all severe Round 1 collisions cleared).
- **[WARN-2]** Bring-up & G4/G5 layout note: verify Android OTG enumeration timing with `PIN = 3V3_DIG`, enforce `<= 10 mm` bypass cap loop length, and place `R0401..R0404` close to `U0401`.
