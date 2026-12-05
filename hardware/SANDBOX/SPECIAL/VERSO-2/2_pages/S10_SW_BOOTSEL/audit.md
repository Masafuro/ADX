> **Auditor**: Independent Read-Only Subagent (`a2d7c8a0-812d-4dcb-b838-a7c527104ba5`)

# AUDIT REPORT 2: S10_SW_BOOTSEL

- **Verdict**: **PASS WITH WARNINGS** (`FAIL: 0, WARN: 2`)
- **Page / Parent**: `S10_SW_BOOTSEL` (`#18 / Tier C`) — `SW1001` (`TS-1187A-B-A-B`, LCSC `C318884`, `SMD-4P`)

## 1. Electrical & Datasheet Verification
- **Internal Pairing (`C318884` PDF)**: **PASS** — `(1=A, 2=B)` and `(3=C, 4=D)` are opposite switched rails; `SW1001.1 -> BOOTSEL_SW`, `SW1001.2 -> NC`, `SW1001.3/4 -> GND_ISO` (**NOT permanently shorted**).
- **`1kΩ` Series Protection (`R1001`)**: **PASS** — Pressed `V_OL = 0.300 V` nom (`0.354 V` max) `< V_IL = 0.8 V`; active QSPI fault current `3.3 mA << 50 mA`.
- **Netlist / Naming / BOM / Isolation**: **PASS** (`3/3` nets `ok: true`, `0` `NT*` leaks, strict `GND_ISO`).

## 2. Findings (`FAIL: 0, WARN: 2`)
- **`WARN-1` (Visual)**: `BOOTSEL_SW` label overlaps `SW1001` Pin 1 / designator; `SW1001` text crosses `GND_ISO` wire; `R1001` text touches `BOOTSEL_SW` wire (0 electrical shorts).
- **`WARN-2` (DRC)**: 1 expected standalone `SHOWDANDLING` warning on single-pin off-sheet port `QSPI_SS_N`; verify 0 at G3 merge.
