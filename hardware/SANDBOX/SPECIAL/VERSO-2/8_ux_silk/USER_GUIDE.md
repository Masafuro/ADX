# VERSO-2 Rev1.0 — User & Service Guide

**2-Terminal Galvanically Isolated Android OTG Smart Multimeter (`±60 V DC SELV`, Relay-less)**

---

## 1. Safety Warnings (Read First)

> [!CAUTION]
> - **MAXIMUM INPUT VOLTAGE: `±60 V DC` (`SELV` ONLY — `CAT 0` / No AC Mains!)**
> - **NEVER connect VERSO-2 to AC mains (`100 V / 120 V / 230 V AC`), high-energy batteries without current limiting, or inductive kickback circuits exceeding `±60 V`.**
> - **Galvanic Isolation (`2.5 kVrms` rated barrier, `6.00 mm` copper void)**: The measurement front-end (`ISO MEAS`) is galvanically isolated from the smartphone/PC USB-C port (`HOST OTG`) across `PS0501` (`B0505S-1WR3`) and `U0401` (`ADuM3160BRWZ`). **NEVER bridge `GND_OTG` to `GND_ISO` or touch `SWD`/`UART` debug pads while measuring live circuits!**

---

## 2. Hardware Overview & Interface

| Interface | Designator | Silkscreen Label | Function / Wiring |
| :--- | :---: | :--- | :--- |
| **Measurement Input (+)** | `J1201` Pin 1 (Right on Top) | `RED V/OHM(+)` | Red test lead (`+V`, `Ω`, Continuity, Diode anode). Protected by `2 × 499 kΩ` (`1 MΩ` divider) + `2 × 2.0 kΩ 1 W` Ohm protection + `AQY210SX` PhotoMOS (`400 V`). |
| **Common Return (-)** | `J1201` Pin 2 (Left on Top) | `BLK COM(-)` | Black test lead (`GND_ISO` reference). |
| **Android OTG / Host** | `J0101` (Bottom edge) | `USB-C OTG 5V` | Connects directly to an Android smartphone (USB-C OTG) or PC via standard USB-C cable (`5 V`, `~80 mA` typical; protected by `TPS2553` current-limit eFuse + `USBLC6-2SC6` ESD). |
| **Bootloader Button** | `SW1001` (Right mid) | `BOOTSEL` | Hold while plugging in USB-C to enter RP2354A USB UF2 Mass-Storage bootloader. |
| **Status LED** | `LED0801` | `STAT` | Green LED (`KT-0603G`, cathode bar `-` on left): heart-beat / OTG active status. |
| **Alert / Continuity LED** | `LED0802` | `ALERT` | Green/alert LED (`KT-0603G`, cathode bar `-` on left): over-range (`|V| > 60 V`) or continuity alert. |
| **Piezo Buzzer** | `BZ0801` (Right) | `BUZZ` (`+` Pin 1) | Differential push-pull (`BUZZ_P`/`BUZZ_N` via `R0805/R0806`) audible continuity & warning beeper. |

### Measurement Modes
- **DCV (`±60 V` SELV)**: `1 MΩ` (`2 × 499 kΩ` 1206) / `20 kΩ` precision `0.1%` divider (`1/51`), buffered into `ADS131M04` 24-bit ΔΣ ADC (`±1.2 V` internal VREF).
- **ACV (RMS)**: Software True-RMS over synchronous `ADS131M04` sampling.
- **OHM (`Ω`) / Continuity / Diode**: Relay-less `AQY210SX` PhotoMOS enables isolated `V_EX` (`OPA365`) ratiometric excitation via `SN74LVC1G3157` dual-range switch (`HI`/`LO`), continuously monitored by `ADS131M04` CH1/CH2.

---

## 3. Firmware Flashing & Developer Debug Test Pads

> [!WARNING]
> All `SWD` and `UART` test pads reside on the **Isolated Measurement Domain (`GND_ISO`, `3.3 V`)**. Disconnect `J1201` test leads from external circuits before attaching an SWD probe or USB-UART adapter!

### 3.1 USB UF2 Firmware Update (Recommended — Keeps Full Isolation!)
1. Unplug USB-C from `J0101` and disconnect test leads from `J1201`.
2. Hold **`BOOTSEL` (`SW1001`)** and connect `J0101` to a PC via USB-C.
3. Release `BOOTSEL`; the `RP2354A` mounts as a `RP2350` USB mass-storage drive (via `ADuM3160` USB 2.0 FS isolator).
4. Drag-and-drop `verso2_fw.uf2` onto the drive — the board reboots automatically into measurement mode.

### 3.2 On-Board Test Pad Reference (12 Pads — Top Silk Labeled)

| Silkscreen Label | Designator | Net | Domain | Nominal / Function |
| :--- | :---: | :--- | :---: | :--- |
| `5V_ISO` | `TP0501` | `5V_ISO` | `ISO_MEAS` | Post-`PS0501` isolated `+5.0 V` rail |
| `3V3D` | `TP0601` | `3V3_DIG` | `ISO_MEAS` | Digital LDO (`U0601` TPS7A2033) `+3.3 V` |
| `3V3A` | `TP0701` | `3V3_ANA` | `ISO_MEAS` | Analog LDO (`U0701` TPS7A2033) low-noise `+3.3 V` |
| `TX` / `RX` | `TP0801` / `TP0802` | `DBG_TX` / `DBG_RX` | `ISO_MEAS` | RP2354A UART0 (`115200 8N1`, `3.3 V` CMOS) |
| `CLK` / `DIO` / `RUN` / `GND` | `TP0803..TP0806` | `SWD_CLK` / `SWD_DIO` / `MCU_RUN` / `GND_ISO` | `ISO_MEAS` | `2.54 mm` pitch 4-pad SWD debug strip (`SWD` label) |
| `VEX` | `TP1601` | `V_EX` | `ISO_MEAS` | Buffered Ohm excitation voltage (`OPA365` `U1601`) |
| `VCLMP` | `TP1501` | `V_CLAMP` | `ISO_MEAS` | Clamped Ohm return node (`BAV199` `D1501` / `U1701`) |
| `VDIV` | `TP1301` | `V_DIV` | `ISO_MEAS` | `1/51` attenuated voltage divider node (`±1.18 V @ ±60 V`) |

---

## 4. Assembly & Bring-Up Verification Notes

- **PCB Stackup**: 4-layer JLCPCB `JLC04161H-7628`, `64.0 × 110.0 mm`, `1.6 mm` FR-4, `4 × M2.5` NPTH corner mounting holes (`Ø2.70 mm` drill at `(4.5, 4.5)`, `(59.5, 4.5)`, `(4.5, 105.5)`, `(59.5, 105.5)` — `55.0 × 101.0 mm` mounting pitch).
- **Polarity Markers (Top Silk)**:
  - `LED0801` (`STAT`) / `LED0802` (`ALERT`): `KT-0603G` green dot = **Cathode (Pin 1, left)** matching vertical `-` silk bar.
  - `L0801` (`3.3 µH`): Pin-1 diamond dot on east side (`MCU_VREG_LX`).
  - `PS0501`, `U0401`, `U0801`, `U1101`, `U1401`: Pin-1 silk diamond markers placed outside component pads.
- **JLCPCB Order Number**: Dedicated `JLCJLCJLCJLC` silk box located on Bottom Silk (`X_bot = 6..24.5 mm, Y = 11.5..17.2 mm`) — specify *"Specify a location"* during JLCPCB checkout so order numbers never deface the isolation barrier or spec backplate.
- **First-Power Bring-Up Checklist (Gate 10)**:
  1. Resistance check (`POWER OFF`): Verify `GND_OTG` ↔ `GND_ISO` is `OPEN` (`> 20 MΩ`).
  2. Connect USB-C `5 V` via current-limited supply (`200 mA` cap): verify `~80 mA` idle draw, `5V_ISO ≈ 5.0 V`, `3V3D ≈ 3.30 V`, `3V3A ≈ 3.30 V`.
  3. Verify `RP2354A` USB enumeration via `ADuM3160` isolator and connect Android `VERSO-2` app (`v0.1.0+`).
  4. Apply known `10.000 V DC` & `10.00 kΩ` reference to `J1201` (`RED V/OHM(+)` / `BLK COM(-)`) and record 1-point calibration gain/offset.
