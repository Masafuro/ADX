> **Auditor**: Independent Read-Only Subagent (`5cc5e972-9b53-49a4-88b4-5a33e397a463`) — **Round 3 Final G2 Verification**

# ANDON Independent Hardware Audit Report — `S08_MCU_RP2354A` (Round 3)

- **Target Page**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S08_MCU_RP2354A`
- **Verdict**: **`PASS WITH WARNINGS`**
- **Counts**: **`FAIL: 0, WARN: 2`**

---

## 1. Round-3 Gate Verification Summary

| Gate Check | Result | Verified Evidence |
| :--- | :---: | :--- |
| **Title-Block Keep-Out (`schematic.png`)** | **PASS** | **100% clear.** `TP0803..TP0806`, `R0803`, and the 3-line green `PCB SMPS / FW RULES` note sit cleanly outside the A4 title block with clear margin. |
| **Major Block Separation (`schematic.png`)** | **PASS** | Subtitle, Row-1/Row-2 `MCU_IOVDD` decoupling banks, `TP0801/02`, `N_C0805/R0801/N_C0812`, `L0801`, `N_C0806/11/07/08`, `R0806/07` + `LED0801/02`, `BZ0801` + `R0804/05`, and `XTAL_XIN/XOUT` all clearly separated and readable. |
| **Electrical / Datasheet Compliance** | **PASS** | All 61 RP2354A pins verified; `COUT = 4.7 µF` (`N_C0806`) + 2nd `4.7 µF` (`N_C0811`) for Pin 23; `VREG_AVDD` `33 Ω` (`R0801`) + `4.7 µF` (`N_C0812`); single-stage `24 Ω ±1%` USB on `S04`; `470 Ω` LED resistors (`R0806/07`) with verified `LED0603-RD` polarity (`1=K->GND`, `2=A->R`); `MCU_IOVDD` `6×100 nF + 1×4.7 µF`. |
| **Netlist (`netlist_verify.json`)** | **PASS** | `ok: true`, `expectedNetCount: 34`, `actualNetCount: 34`, `errors: []`. |
| **DRC (`drc.json`)** | **PASS** | **0 non-`SHOWDANDLING` errors** (`13` expected single-pin off-sheet `SHOWDANDLING` warnings). |
| **BOM Hygiene (`bom.csv`)** | **PASS** | `12` lines, `31` BOM parts, **0 `NT*` leaks** (`N_NT0801`/`N_NT0802` absent), v1.3 naming intact. |

---

## 2. Remaining Warnings (Non-Blocking)
1. **`[WARN-01]` Buzzer Series R (`100 Ω × 2`)**: Acknowledged spec deviation from Murata Sec 12-4 `1–2 kΩ` drop-surge guidance (matches `spec.md` for SPL; zero-DC idle rule documented on sheet).
2. **`[WARN-02]` Minor Cosmetic Polish**: Four minor local text touches (`F_GND_ISO_N_C0813_2`/`F_VREG_SRC`, `F_IOVDD_TOP`/`C25804`, `F_GND_SWD`/`TP0806`, bottom 10-mil pin cluster; zero connectivity or title-block impact).
- **G3/G4 Carry-Forward**: Confirm `KT-0603G` cathode T-mark orientation in JLCPCB 3D preview; enforce L2 cutout under `VREG_LX`, `L0801` dot→`VREG_LX`, Kelvin `VREG_FB`, and dedicated `CFILT` GND via to EP.
