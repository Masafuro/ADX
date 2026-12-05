> **Auditor**: Independent Read-Only Subagent (`4a3e4895-13da-40a4-875f-eb65d024b6a6`)

# AUDIT REPORT 2: S15_CLAMP_VCLAMP

- **Target**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S15_CLAMP_VCLAMP` (`#07 / Tier A`, Parent `D1501` `BAV199,215` `C40919`)
- **Verdict**: **PASS WITH WARNINGS**
- **Counts**: **`FAIL: 0, WARN: 3`**

---

## 1. Datasheet Pinout, Polarity & Clamp Behavior (`BAV199,215` `C40919`)

| Check | Requirement (Nexperia `BAV199` PDF Table 2 + `spec.md` v0.3) | Observed (`netlist.json`, `placed_pins`, `schematic.png`) | Result |
| :--- | :--- | :--- | :---: |
| **Pinout & Polarity (`D1501`)** | Pin 1 (`A1`) -> `GND_ISO`, Pin 3 (`K1,A2`) -> `V_CLAMP`, Pin 2 (`K2`) -> `5V_ISO` | `netlist.json`: `1->GND_ISO`, `2->5V_ISO`, `3->V_CLAMP`. Visually in `schematic.png` (`rot=90`), both diodes point **upward** (`GND_ISO -> V_CLAMP -> 5V_ISO`). | **PASS** |
| **Normal Range (`0 .. +2.54V`)** | Both diodes strictly reverse-biased (`< 5pA` typ) | Reverse-biased across full `0..2.54V` range (`IR = 3pA` typ / `5nA` max @ 75V). | **PASS** |
| **`+60V` Continuous Fault** | Clamps `V_CLAMP` to `5V_ISO + Vf`; current limited by `S14` `4.0kΩ` | `I_fault ≈ 13.4mA` (8.4% of `160mA` max; `P ≈ 11.4mW`). Sunk by `~62mA` load + `D0501` (`SMAZ5V6-13-F`, 5.6V 1W). | **PASS** |
| **`-60V` Continuous Fault** | Clamps `V_CLAMP` to `GND_ISO - Vf` | `I_fault ≈ 14.7mA` (9.2% of `160mA` max), clamping `V_CLAMP` to `-0.8..-1.0V`. | **PASS** |

---

## 2. OPA365 Input Protection (`R1501`) Rating & Fault Current

- **`R1501`** (`0603WAF1002T5E` / `C25804`, `10kΩ ±1%`, `100mW`, `75V`): Even at worst-case `V_CLAMP = +6.9V` (`5.88V` Zener ceiling + `1.0V` `Vf_max`), `I_OPA_IN = (6.9 - 3.3 - 0.5) / 10kΩ = 0.31mA` (3.1% of TI `OPA365` `±10mA` input clamp max). At `-1.0V`, `I_OPA_IN = 0.05mA`. **PASS.**

---

## 3. Automated Checks, Naming, BOM & Isolation

- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 4`, `actualNetCount: 4`, `errors: []`.
- **`drc.json`**: 0 errors; 3 expected standalone single-sheet `SHOWDANDLING` warnings (`GND_ISO`, `5V_ISO`, `V_CLAMP_PROT`).
- **v1.3 Naming & 3M Parent**: Parent `D1501`; children `R1501`, `TP1501` — 100% compliant. **0 `NT*` leaks.**

---

## 4. Findings (`FAIL: 0, WARN: 3`)

1. **[WARN-1 | DRC — 3× Standalone `SHOWDANDLING` Warnings]**: Expected single-pin off-sheet NetPort/flag warnings on standalone sheet; verify 0 warnings after G3 merge.
2. **[WARN-2 | Visual Quality — Wire Routed Through `TP1501` Symbol Body]**: Wire from `(380,480)` to `(380,550)` passes through `TP1501` origin to Pin 1 at `(360,550)`; shift `TP1501` to `(400,550)` or rotate `270°`.
3. **[WARN-3 | Note Accuracy — Peak Clamped `V_CLAMP` Ceiling]**: Green note cites `+5.8V`; actual worst-case with `5.88V` Zener + `1.0V` `Vf` is `+6.9V` (downstream `OPA365` still `<= 0.31mA << 10mA`, completely safe).
