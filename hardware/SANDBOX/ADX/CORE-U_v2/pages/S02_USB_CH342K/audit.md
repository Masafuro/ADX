<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Independent Adversarial Audit Report — `S02_USB_CH342K` (ADX CORE-U v2, Dual-Supply Rev)

- **Audit Date**: 2026-11-30
- **Auditor**: Independent Clean-Context Subagent (`82e89840-78f4-4eeb-af4e-82f8da7173eb`)
- **VERDICT**: **`PASS WITH NOTES`** (`FAIL`: 0 / `NOTES`: 8)

## Primary Evidence Audited
- EasyEDA Netlist: [netlist.json](netlist.json) (5 components, 19/19 pins connected across 10 nets — 100% match with [sheet.json](sheet.json))
- EasyEDA BOM: [bom.csv](bom.csv) (4 unique line items, 5 total parts — 100% MPN/LCSC/footprint match)
- SCH DRC Report: [drc.json](drc.json) (0 errors, 0 float pins, 0 grid warnings; 4 expected standalone-sheet `SHOWDANDLING` warnings on the 4 single-pin boundary NetPorts)
- Manufacturer Datasheets: WCH `CH342` Manual Ver. 1E (`C2826608_CH342K.pdf`), Diodes Inc `BAT54WS` `DS30098` Rev. 14-2 (`C124205_BAT54WS-7-F.pdf`), Samsung `CL21B105KBFNNNE`, YAGEO `CC0603KRX7R9BB104`, Microchip `ATtiny1616` `DS40001997C` (`C507118_ATTINY1616-MNR.pdf`)

---

## Verification Checklist Table

| # | Audit Item | Status | Observed Design / Calculated Worst-Case | Datasheet Spec & Citation |
|---|---|---|---|---|
| **1** | **Pinout & Package (`U402` CH342K)** | **PASS** | All 11 pins verified in `netlist.json` & `bom.csv`: `1:UD+->USB_COM_DP`, `2:UD-->USB_COM_DN`, `3:GND->GND`, `4:VDD5->USB_COM_VBUS`, `5:TXD1->MCU_USB_RX`, `6:RXD1->MCU_USB_TX`, `7:VIO->3V3`, `8:TXD0->CH342_UPDI_TX`, `9:RXD0->MCU_UPDI`, `10:V3->CH342_V3`, `11(0# EP):GND->GND`. | WCH Ver. 1E §3–§4 (pp.1–2): ESSOP10 (3.9 mm, 1.00 mm pitch, 0# EP=GND). 11/11 exact match. |
| **2a** | **Dual-Supply Rails & Decoupling** | **PASS** | `VDD5 = 4.5–5.25V` + `C402 (1µF 50V X7R)`; `CH342_V3` decoupled ONLY to GND via `C403 (100nF 50V X7R)`; `VIO = 3V3 ±1%` + `C404 (100nF 50V X7R)`. | WCH Ver. 1E §5.2 (pp.3–4), §6.1/§6.2 (p.5), §7.1/§7.4 (pp.6, 8): `VDD5=4.0–5.5V` (Abs Max `6.0V`), `VIO=1.7–5.5V`, `V3` cap-only `0.1µF`, `VIO` `0.1µF`. |
| **2b** | **Asymmetry: Mode 1/2 (`VDD5=0V, V3=0V, VIO=3.3V`)** | **PASS** *(Notes 1–3)* | Core off (`V3=0V < VRV3`), zero `VIO -> VDD5/V3` backfeed. `ISLP(VIO) = 2 µA` typ / `50 µA` max (`25°C`). `TXD0/TXD1` do not actively drive `VOH` in reset (`非复位态`). | WCH Ver. 1E §5.2 (pp.3–4), §5.4 (p.5: `VRV3=2.5–2.9V`), §6.2 (pp.5–6), §7.4 (p.8). |
| **2c** | **Asymmetry: Board Unpowered (`VDD5=5V, VIO=0V`)** | **PASS** *(Note 5)* | `VIO = 0V < VRVIO (0.8–1.15V)` holds CH342K in hardware reset; UART I/O & `IPUP` reference `VIO=0V`, preventing drive/backfeed into unpowered `ATtiny1616`. | WCH Ver. 1E §5.1, §5.4, §6.1, §6.2 (`VRVIO=0.8–1.15V`), §7.4. |
| **3** | **USB Diff Pair (`UD+`, `UD-`)** | **PASS** *(Note 8)* | Direct connection to BI NetPorts; zero series resistors. | WCH Ver. 1E §3 Note, §4, §5.4 (series R explicitly forbidden); `VESD = 5–6 kV` HBM. |
| **4a** | **Direct SerialUPDI DC Margins (`D402 = BAT54WS-7-F`)** | **PASS** *(Notes 4, 6)* | `D402` Pin 1 (K) -> `TXD0`, Pin 2 (A) -> `MCU_UPDI` + `RXD0`. Zero rail delta (`VIO=VDD=3V3`).<br>• **`TXD0 LOW -> PA0`**: `IF_max = 0.304 mA`, `V_UPDI_LOW <= 0.35V @ 0°C` (`+630 mV` margin vs `VIL2=0.980V`, `+303 mV` vs stricter `VRST_VIL=0.653V`, `+550 mV` vs `RXD0 VIL`).<br>• **`PA0 LOW -> RXD0`**: `D402` reverse-blocks; `IOL_PA0_max = 171 µA < 250 µA` spec; `VOL2 <= 0.60V` (`~0.41V` actual) vs `RXD0 VIL=0.90V` (`+300 mV` worst / `+490 mV` actual). | BAT54WS DS30098 pp.2–3; WCH §6.2 pp.5–6; ATtiny1616 Table 37-13 p.559 & Table 37-18 p.562. |
| **4b** | **Direct SerialUPDI Rise Time (`57.6–115.2 kbps`)** | **PASS** *(Note 6)* | `C_bus ≈ 25–40 pF`, `R_eff_max = 23.5 kΩ` (`47 kΩ` w/o int PUs). `t_r` to `VIH2 = 1.03 µs` (`2.05 µs` w/o int PUs) → `5.9%` of `57.6 kbps` bit / `11.9%` of `115.2 kbps` bit. | ATtiny1616 §33.3.1.1 (p.512, max 225 kbps @ 4 MHz UPDI clk), Table 37-18 (`Cpin=3pF`). |
| **5** | **Port 1 Direct UART (`PB2/PB3`)** | **PASS** *(Notes 2, 7)* | `TXD1 -> MCU_USB_RX -> PB3 (RxD)`, `PB2 (TxD) -> MCU_USB_TX -> RXD1`. Exact `3V3` match; margins `+300 mV` to `+580 mV` worst-case (`> 800 mV` actual). | ATtiny1616 Table 5-1 p.17 & Table 37-18 p.561; WCH §6.2 pp.5–6. |
| **6** | **Thermal & Component Ratings** | **PASS** | `U402` Oper `-40..+85°C` (Stor `-55..+125°C`, Mode 1 `<0.2 mW`, Mode 3 `<=82 mW`, `TJ ≈ 76°C @ 70°C`). `D402` `-65..+150°C`, `30V`. `C402/C403/C404` `50V X7R -55..+125°C`. | WCH §6.1/§6.2; DS30098 pp.2–3; Samsung/YAGEO MLCC specs. |
| **7** | **DRC (`drc.json`)** | **PASS** | 0 errors, 0 float pins, 0 grid warnings. Exactly 4 standalone-sheet `SHOWDANDLING` warnings (`USB_COM_DP`, `USB_COM_DN`, `MCU_USB_TX`, `MCU_USB_RX`). | `drc.json`, `netlist.json`, `sheet.json`. |

---

## Blocking FAIL Items
- **None.**

---

## NOTES / WARNINGS (Non-Blocking Engineering Cautions)

1. **[Bench Bring-Up — Mandatory]** Verify on prototype silicon that `TXD0`/`MCU_UPDI` stays `~3.3V` (does not glitch LOW through `D402`) under `VDD5=0V, VIO=3.3V` and during USB-COM hot-plug/unplug.
2. **[Firmware — Mode 1/2 Sleep Power]** Keep `PB2 (MCU_USB_TX)` **Output HIGH** or **Input-Disabled/Hi-Z** during Mode 1/2 sleep (do NOT drive LOW against `CH342K RXD1` internal `15–90 µA` pull-up). Never configure `PB3` as output.
3. **[Power Budget — Mode 1 High Temp]** `ISLP(VIO) = 2 µA typ / 50 µA max` is specified at `25°C`; measure at `+85°C` during thermal bench testing if standby budget is tight.
4. **[Firmware / Fuse Lock-In]** **12V HV-UPDI in-circuit is strictly prohibited** (`CH342K RXD0` Abs Max `3.8V` is direct on `PA0`). Keep `FUSE.SYSCFG0.RSTPINCFG = 0x1` (UPDI enabled; never fuse `PA0` as GPIO/RESET).
5. **[System / UX Behavior]** Board `3V3` must be powered (`> 1.15V`) before PC enumerates `CH342K` (`VRVIO` holds chip in reset when `3V3=0V`).
6. **[Neighbor Page — MCU `47 kΩ` PU & Bus Cap]** Do **not** stiffen `MCU_UPDI` `47 kΩ` pull-up (stiffer pull-up exceeds `PA0` `250 µA` weak sink rating). Keep total `MCU_UPDI` capacitance `<= 40–50 pF`.
7. **[Firmware — UART Baud Accuracy]** Use factory 3V `OSC20M` calibration (or baud tuning) on `ATtiny1616` for reliable Port 1 UART against `CH342K` `±1.0–1.5%` clock (`<= 2%` RX error limit).
8. **[PCB Layout & Upstream Protection]** Place `C402`, `C403`, `C404` immediately adjacent to Pins `4`, `10`, `7`; solder Pin 11 EP to solid GND pour; route `USB_COM_DP`/`USB_COM_DN` as `90 Ω` diff pair with GND guard and zero series resistors; clamp USB hot-plug ringing below `6.0V` Abs Max at `U402.4`.
