> **Auditor**: Independent Read-Only Subagent (`dc8a5ad2-a1d7-4403-a913-4b880dfc33f1`)

# AUDIT REPORT 3: S18_SW_OHM_RANGE

- **Target**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S18_SW_OHM_RANGE`
- **Parent IC**: `U1801` — `SN74LVC1G3157DBVR` (`C10426`, TI, SOT-23-6 `DBV`)
- **Verdict**: **`PASS WITH WARNINGS`**
- **Counts**: **`FAIL: 0, WARN: 4`**

### 1. Datasheet Pinout & Truth Table Verification (`SN74LVC1G3157DBVR`, TI `SCES424C` pp. 1–2)
| Pin | TI Datasheet (DBV) | EasyEDA Symbol | Net (`netlist.json`) | Function | Status |
| :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | `B2` | `B2` | `OHM_SW_HI` | `R1802` (`300 kΩ 0.1%`, `S=H`) | **PASS** |
| 2 | `GND` | `GND` | `GND_ISO` | Isolated ground | **PASS** |
| 3 | `B1` | `B1` | `OHM_SW_LO` | `R1801` (`1.00 kΩ 0.1%`, `S=L`) | **PASS** |
| 4 | `A` | `A` | `V_EX` | `+2.538 V` excitation | **PASS** |
| 5 | `VCC` | `VCC` | `3V3_ANA` | `+3.3 V` analog supply + `N_C1801` | **PASS** |
| 6 | `S` | `S` | `OHM_RANGE_HI` | `GPIO12` + `R1803` (`10 kΩ` PD) | **PASS** |

### 2. Electrical, Logic Threshold & Fault Verification
- **Failsafe**: `R1803` (`10 kΩ` PD) guarantees `S=L` (`B1 = 1.00 kΩ`) on reset.
- **Cross-Domain Logic**: `3V3_DIG GPIO12` (`VOH ≈ 3.28 V`) has `~0.95 V` margin above `VIH min = 2.31 V`; `S` is 5.5V-tolerant independent of `VCC` (zero back-powering).
- **±60 V Fault**: `B1` fault current `<= 3.31 mA` (`<= 2.6%` of `±128 mA` `I_I/O`; `<= 4.0%` of `±50 mA` `I_IOK` when OFF); `B2` `<= 19 µA`.

### 3. Netlist, DRC, Naming & BOM
- `netlist_verify.json`: `ok: true` (`7/7` nets, 0 errors). 0 `NT*` leaks. v1.3 naming & BOM 100% compliant.

### 4. Findings (`FAIL: 0, WARN: 4`)
- **[WARN-1] Firmware Calibration (`r_on`)**: Switch `r_on` (`~8–12 Ω typ`, `18 Ω max`) sits in series with `R1801 (1.00 kΩ)` (+0.8%–1.8%); firmware MUST calibrate `R_REF_LO_eff = R1801 + r_on`.
- **[WARN-2] High-Resistance Leakage (`I_off`)**: `SN74LVC1G3157` `I_off = ±50 nA typ / ±1 µA max` (`-40..85°C`) can affect `1–4 MΩ` accuracy at elevated temp; characterize room-temp leakage on prototype bring-up.
- **[WARN-3]** Standalone `SHOWDANDLING` warning on single-pin off-sheet port `V_EX` (`drc.json`); resolves at G3 merge.
- **[WARN-4]** Visual overlaps in `schematic.png` (`R1801` text onto `R1802`, `3V3_ANA` wire through `N_C1801` text, `OHM_SW_LO/HI` labels, title block wrap).
