> **Auditor**: Independent Read-Only Subagent (`dc8a5ad2-a1d7-4403-a913-4b880dfc33f1`)

# AUDIT REPORT 1: S16_OPA_VEX

- **Target**: `hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/S16_OPA_VEX`
- **Parent IC**: `U1601` — `OPA365AIDBVR` (`C96626`, TI, SOT-23-5 `DBV`)
- **Verdict**: **`PASS WITH WARNINGS`**
- **Counts**: **`FAIL: 0, WARN: 1`**

### 1. Datasheet Pinout Verification (`OPA365AIDBVR`, TI `SBOS365E` p.3)
| Pin | TI Datasheet (DBV) | EasyEDA Symbol | Net (`netlist.json`) | Status |
| :-: | :--- | :--- | :--- | :-: |
| 1 | `VOUT` | `OUT` | `V_EX` | **PASS** |
| 2 | `V–` | `VS-` | `GND_ISO` | **PASS** |
| 3 | `+IN` | `IN+` | `V_EX_DIV` | **PASS** |
| 4 | `–IN` | `IN-` | `V_EX` | **PASS** |
| 5 | `V+` | `VS+` | `3V3_ANA` | **PASS** |

### 2. Electrical, Operating Point, Stability & Fault Verification
- **Supply**: Single supply `3V3_ANA` (`+3.3 V`) to `GND_ISO` (within `2.2–5.5 V`; Invariant #1). `N_C1601 = 100 nF` bypass.
- **Unity-Gain & Divider**: `R1601 = 3.00 kΩ 0.1%`, `R1602 = 10.0 kΩ 0.1%` -> $V_{\text{EX}} = 2.5385\text{ V}$; `C1602 = 100 nF` LPF (`f_-3dB ≈ 690 Hz`). Headroom `0.76 V` below rail; max fault current `<= 3.31 mA << ±65 mA` ISC.
- **Capacitive Load Stability**: Direct load on `U1601.1` is `~25–40 pF` (`S11 R1105` & `S18 R1801/02` isolate downstream caps) vs TI `~1 nF` unity-gain stability limit (**>20× margin**).

### 3. Netlist, DRC, Naming & BOM
- `netlist_verify.json`: `ok: true` (`4/4` nets, 0 errors). `drc.json`: `strictPass: true`, `verbose: []`. 0 `NT*` leaks. v1.3 naming & BOM 100% compliant.

### 4. Findings (`FAIL: 0, WARN: 1`)
- **[WARN-1] Visual Collisions (`schematic.png`)**: `V_EX` feedback wire crosses Pin 5 stub; `U1601` text bisected by `GND_ISO` wire; `N_C1601` text touches `F_GND_BYP`; `V_EX_DIV` overlaps `R1601`; wire passes through `TP1601` graphic (all electrically verified clean in `netlist.json`).
