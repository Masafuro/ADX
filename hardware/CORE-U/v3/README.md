<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3

**ADX Flagship Core Board (8-bit AVR / Dual USB Type-C / 5V 2A eFuse / Onboard Power Telemetry)**

`ADX CORE-U v3` (Rev 1.3) is the first silicon reference implementation of the **ADX (`8858` Form Factor + `ADX-BUS v5.0`)** modular hardware standard. By placing power protection, voltage/current sensing, and physically separated UPDI/UART channels directly on the board, `CORE-U v3` stays inspectable, programmable, and recoverable without opening an enclosure or pressing physical reset buttons.

- **Status**: First silicon received (`5 pcs` PCBA), **Exp 01–07 Hardware Bring-Up & MCP v2 Verification PASS**
- **Target Pricing**: **\$27** retail / **\$6.8** estimated unit cost at 120-pc batch ([price.md](price.md))

---

## 1. Key Hardware Specifications

| Subsystem | Implementation | Details |
| :--- | :--- | :--- |
| **MCU** | Microchip `ATtiny1616-MNR` | 8-bit AVR, `3.3 V / 10 MHz`, `16 KB` Flash, `2 KB` SRAM, `-40°C ~ +105°C` silicon |
| **Form Factor** | `8858 Form Factor` | `88.0 × 58.0 mm`, corner M3 holes (`Φ10.0 mm` clearances), single-edge I/O |
| **Expansion Bus** | `ADX-BUS-SPEC-v5.0` (`CN1001`) | 2×10-pin latched vertical IDC (`P01`–`P11`, `3.3 V` LVCMOS, bottom `VBUS 5V`) |
| **USB Interface** | Dual Type-C + WCH `CH342K` | `USB-POW` (`5V / 2A` power input) + `USB-COM` (`DATA ONLY`: `CH0` SerialUPDI / `CH1` UART physically separated; `0 mW` draw when unplugged) |
| **Power Protection** | TI `TPS259470` eFuse | True reverse-current blocking, OVLO (`5.9 V` typ), current limit (`~2.78 A`), hardware FAULT red LED |
| **Power Telemetry** | `PA5` (`VBUS`) + `PA7` (`IBUS`) | `1/2` VBUS divider (`0.50 V/V`, $f_c \approx 318\text{ Hz}$) + `10 mΩ` shunt & `TP181A2-CR` (`1.00 V/A`) |
| **Mode Detection & LED** | `PB5` + `PB4` (`TCA0` PWM) | `PB5` USB-COM detection & sleep wake-up; amber MCU LED + hardware green/blue/red SYS LED |

---

## 2. Official Documentation & Assets

| Category | Document / Directory | Description |
| :--- | :--- | :--- |
| **Quick Start & Safety** | [USER_GUIDE.md](USER_GUIDE.md) | 3-Mode operation, first 5-minute setup, LED status table, eFuse fault recovery, FAQ |
| **Firmware & Pinout Ref** | [DEVELOPER_REFERENCE.md](DEVELOPER_REFERENCE.md) | `CH342K` COM port mapping (`CH0` UPDI / `CH1` UART), full 21-pin table, ADC conversion formulas, C snippets |
| **Hardware Bring-Up Log** | [hands_on_review/experiment_log.md](hands_on_review/experiment_log.md) | Real-hardware test log (`Exp 01`–`Exp 07`: first power-on, latch-up catch, servo/fan, Gate 1 direct power, MCP v2 recovery) |
| **Open Control (MCP / Bridge)** | [firmware/sandbox/CORE-U_MCP/](../../../firmware/sandbox/CORE-U_MCP/README.md) | 600-byte SRAM mini power oscilloscope (`v1`), zero-touch UPDI self-recovery (`v2`), and 3-tier [Field Bridge](../../../firmware/sandbox/CORE-U_MCP/FIELD_BRIDGE.md) |
| **Manufacturing Data** | [manufacturing/](manufacturing/) | Gerber ZIP, BOM CSV, and CPL files for `CORE-U v3` |
| **Cost & Ordering Notes** | [price.md](price.md) | Target pricing and initial PCBA batch record |

---

## 3. Verified Hardware Highlights (Exp 01–07)

All results below are measured on `ADX CORE-U v3` unit `#1/5` (detailed logs in [experiment_log.md](hands_on_review/experiment_log.md)):

- **First-Try Bring-Up (`Exp 01`)**: `VDD = 3290 mV` (`-0.3%`), uncalibrated `VBUS` matching handheld multimeter, single-digit mA resolution on `IBUS`.
- **Standard Isolation Wiring (`Exp 06` / Gate 1)**: Feeding straight 5V into `USB-POW` while placing a USB isolator on `USB-COM` achieved effective path resistance **`R_eff = 0.070 Ω`**, **`0` UVLO hiccups**, and `VDD` stability within **`≤ 4 mV`** during a `700 mA` fan inrush spike.
- **Zero-Touch Self-Recovery (`Exp 07` / MCP `v2`)**: Because `CH0 (UPDI)` and `CH1 (UART)` are physically separated by `CH342K`, the host recovered the board from an intentional `cli(); while(1);` hang in **`7.47 s`** with zero physical button presses or cable swaps (`11/11 ALL PASS`).
