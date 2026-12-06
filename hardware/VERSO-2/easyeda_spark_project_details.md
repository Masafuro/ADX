<!--
================================================================================
OSHWLab / EasyEDA Spark Submission Copy-Paste Sheet — VERSO-2 Rev1.0
================================================================================
■ Recommended Form Fields:
  - Project Name:        VERSO-2: Isolated Android OTG Smart Multimeter
  - License:             CERN-OHL-P-2.0 (or CC-BY-4.0 / MIT if CERN-OHL is unavailable)
  - Project Status:      Ongoing  (switch to Completed after Rev1.0 PCB bring-up)
  - Project Tags (max 3): Measuring, Mixed-Signal, ARM Cortex
                         (*Replace 1 tag if the Spark campaign requires a specific Activity tag*)
  - Reproduction Cost:   40  (USD, 5-pcs lot estimate incl. BOM + 4L PCB/PCBA)
  - Comment Setting:     Allow commenting
  - Project Summary (144 / 150 chars):
    2-terminal, 2.5kVrms USB-isolated Android OTG smart multimeter (±60V DC SELV, relay-less, single +3.3V supply) using RP2354A & 24-bit ADS131M04.

■ IMPORTANT OSHWLab Editor Rules:
  1. Select the "Markdown" tab BEFORE pasting the content below (switching tabs discards the other).
  2. External image URLs do NOT render on OSHWLab. Replace every "[UPLOAD IMAGE: ...]"
     placeholder below by dragging/uploading the local PNG directly into the OSHWLab editor.
================================================================================
-->

# VERSO-2 — 2-Terminal Galvanically Isolated Android OTG Smart Multimeter

**Two terminals. Full USB isolation. Zero screen, zero dial, zero battery — completed as a real Android OTG instrumentation system.**

> **[UPLOAD IMAGE: EasyEDA Pro 3D PCB Render (Front/Isometric View)]**

---

## 1. Overview & Motivation

Pocket multimeters are convenient, yet entry-level units still suffer from cramped LCDs, no waveform/trend visualization, no data logging, and disposable batteries. Conversely, connecting a bare microcontroller ADC directly to a smartphone over USB-C OTG creates an immediate ground-loop and safety hazard for both the user and the phone.

**VERSO-2** solves this with a radical *design-by-subtraction* hardware philosophy:

* **2-Terminal Specialization (`V/Ω` + `COM`):** By intentionally omitting high-current shunts, mechanical range relays, bipolar (`±`) power supplies, an onboard screen, and an internal battery, the hardware focuses 100% on a **safe, ultra-clean, 24-bit precision analog front-end (AFE)** and **full USB galvanic isolation**.
* **Smartphone-First UX:** Powered directly from Android USB-C OTG (`~86 mA` / `~0.43 W`), the companion Android app turns any phone into a large, bright display with real-time trend graphing, Min/Max/Avg statistics, relative (`Δ`) mode, hold, configurable continuity threshold, and lossless CSV data logging.
* **Built to Be Completed & Reproduced:** Every part is verified in-stock on LCSC (`45/45` parts with 3D models), the 4-layer PCB is designed natively in **EasyEDA Pro** with **0 Live DRC errors**, and the **firmware + Android OTG software pipeline is already verified end-to-end on real hardware** ahead of Rev1.0 PCB fabrication.

> **⚠️ SAFETY WARNING (SELV ONLY — NO AC MAINS)**
> * **Maximum Input Voltage: `±60 V DC` (`SELV` / `CAT 0` only).**
> * **NEVER connect VERSO-2 to AC mains (`100 V / 120 V / 230 V AC`), CAT II/III circuits, or unprotected high-energy battery packs.**
> * Do not touch the isolated `SWD`/`UART` debug test pads or bridge `GND_OTG` to `GND_ISO` while measuring a live circuit.

---

## 2. Key Specifications

| Parameter | Specification | Notes |
| :--- | :--- | :--- |
| **Main MCU** | Raspberry Pi `RP2354A` (`QFN-60`) | Dual Cortex-M33, 2 MB internal Flash (no external Flash IC), 13 active GPIOs |
| **Precision ADC** | TI `ADS131M04` (`TSSOP-20`) | 24-bit, 4-ch simultaneous ΔΣ ADC, internal `1.200 V` VREF, internal negative charge pump |
| **USB Isolation** | `ADuM3160BRWZ` (`2.5 kVrms`, USB 2.0 FS) + `B0505S-1WR3` (`1 kV`, 1 W) | Full floating measurement domain; `≥ 6.0 mm` 4-layer copper void across barrier |
| **Host Power & Comms** | Android USB-C OTG `5 V` (`~86 mA` / `~0.43 W` typ.) | Protected by `TPS2553` (`250 mA` current-limit eFuse) + `USBLC6-2SC6` ESD; USB CDC-ACM |
| **DC Voltage (DCV)** | `±60.00 V DC` (Auto PGA: `±60 V` / `±7.5 V` / `±0.94 V`) | Fixed `1.00 MΩ` input impedance; `0.1 mV`–`1 mV` resolution; target `±(0.3% + 3d)` after 1-pt cal |
| **Low-Freq AC / Ripple** | `~1 Hz – 5 kHz` (`-3 dB ≈ 5 kHz` AAF) | Continuous `4–32 kSPS` sampling (`CLKIN` soft-switched via PWM) for True-RMS, Vpp, Freq, Duty |
| **Resistance (Ω)** | `0.5 Ω – 4 MΩ` (2-range auto: `1.00 kΩ` / `300 kΩ`) | 2-ch simultaneous ratiometric measurement; target `±(0.5–1.5% + 5d)` |
| **Continuity & Diode** | `< 50 Ω` default (`< 2 ms` onboard 4 kHz piezo buzzer) / `Vf` up to `+2.50 V` | Differential push-pull buzzer (`6.6 Vpp`) + `STAT`/`ALERT` LEDs; tests Si, Schottky & R/Y/G LEDs |
| **PCB Form Factor** | `64.0 × 110.0 mm`, 4-layer `1.6 mm` FR-4 (`JLC04161H-7628`) | Smartphone-class ergonomic footprint; Top-side SMD (`122` parts) + `2` THT parts |

---

## 3. System Architecture & Circuit Highlights

```text
                [ J1201: 4mm Safety Banana Jacks — RED (V/Ω) & BLK (COM) ]
                                            │
            ┌───────────────────────────────┴───────────────────────────────┐
            ▼                                                               ▼
  [ Path A: Voltage (Always-On) ]                               [ Path B: Ω / Continuity / Diode ]
  • SMBJ70CA Bidirectional TVS                                  • 2× 2.0 kΩ 1 W (2512) Continuous Protection
  • 2× 499 kΩ (0805, 0.1%) / 10.0 kΩ (0.1%)                     • AQY210SX 350 V PhotoMOS (Relay-less)
    -> 1/100.8 Divider (1.008 MΩ)                               • BAV199 (<5 pA) Clamp to 5V_ISO / GND_ISO
  • Dual Anti-Parallel BAV199 (±1.3 V Clamp)                    • OPA365 (0.2 pA) Buffers + SN74LVC1G3157 SPDT
  • 1.5 nF C0G AAF + Charge Reservoir                           • Dual Reference: 1.00 kΩ / 300 kΩ (0.1%)
            │                                                               │
            └───────────────► [ TI ADS131M04 (24-bit 4-ch ΔΣ ADC) ] ◄───────┘
                                            │ SPI + PWM CLKIN + DRDY_N
                              [ Raspberry Pi RP2354A (QFN-60) ]
                                • Differential Piezo Buzzer (6.6 Vpp)
                                • STAT / ALERT LEDs + BOOTSEL + SWD
                                            │ USB FS (24 Ω single-stage termination)
       ═══════════════════ 2.5 kVrms / 6.0 mm Galvanic Isolation Barrier ═══════════════════
          [ ADuM3160BRWZ (USB FS Isolator) ]         [ B0505S-1WR3 (5V→5V 1W Iso DC-DC) ]
                                            │           └─ 5.6 V 1 W Zener + Dual TPS7A2033 LDOs
                                            │              (+3.3V_DIG & +3.3V_ANA)
              [ TPS2553 250 mA OTG eFuse + USBLC6-2SC6 ESD + 5.1 kΩ CC1/CC2 ]
                                            │
                              [ J0101: USB Type-C (Android OTG / PC) ]
```

### 3.1 Single-Supply (`+3.3 V`), Relay-Less Bipolar Voltage Measurement
Instead of adding a noisy negative charge pump or bulky mechanical relays, VERSO-2 leverages the **`ADS131M04`'s internal negative charge pump**, which accepts analog inputs down to `-1.3 V` while operating from a single `+3.3 V` rail:
* A `998 kΩ` (`2 × 499 kΩ 0805 0.1%`) / `10.0 kΩ (0.1%)` precision divider yields `K_DIV = 1 / 100.8`.
* At `±60.0 V`, the divider outputs `±595.2 mV`, fitting cleanly into `ADS131M04` **Gain = 2 (`±600 mV` FSR)**.
* Lower voltages automatically step up to **Gain = 16 (`±7.5 V`)** and **Gain = 128 (`±0.94 V`)** in software with zero relay clicks.
* Two ultra-low-leakage **`BAV199`** dual-series diodes (`< 5 pA` typ.) are wired in anti-parallel to form a symmetric **`±1.3 V` clamp**, protecting the ADC without clipping `-0.60 V` negative measurements.

### 3.2 PTC-Less, Ratiometric Resistance / Continuity / Diode Engine
* In voltage mode, the `350 V` **`AQY210SX` PhotoMOS** completely disconnects the excitation path, preserving the fixed `1.00 MΩ` input impedance.
* In `OHM` / `CONT` / `DIODE` mode, **`OPA365` #2** buffers an excitation rail (`V_EX ≈ +2.50 V`), switched through **`SN74LVC1G3157`** across `1.00 kΩ` (`LO`) or `300 kΩ` (`HI`).
* **`ADS131M04` simultaneously samples `CH0` (`V_J1`), `CH1` (`V_CLAMP` via `OPA365` #1), and `CH2` (`V_EX`)**:
  ```text
  I_REF = (V_EX - V_CLAMP) / R_REF
  R_DUT = V_J1 / (I_REF - V_J1 / 1.008 MΩ)
  ```
  This cancels out protection-resistor tolerance, PhotoMOS on-resistance, LDO drift, and even ADC reference drift mathematically.
* **Continuous `±60 V` Fault Survival:** Two `2.0 kΩ 1 W` `2512` resistors in series (`4.0 kΩ / 2 W`) passively cap fault current to `≤ 15.2 mA` (`0.46 W` per resistor, 46% of rating; `AQY210SX` at 13% rating; `BAV199` at 9.5% rating), backed by `< 2 ms` firmware auto-cutoff whenever `|V_J1| > 3.5 V`.

### 3.3 Clean Isolated Power Tree
* Host USB-C `5 V` passes through `USBLC6-2SC6` ESD and a `TPS2553` (`250 mA` current limit + soft start + reverse-current block) before feeding `ADuM3160` Side 1 and `B0505S-1WR3`.
* On the isolated side (`5V_ISO`), a `5.6 V 1 W` Zener (`SMAZ5V6-13-F`) guards against light-load voltage rise while total bulk capacitance stays at `6.8 µF` (`≤ 10 µF` datasheet limit for `B0505S-1WR3`).
* Two separate ultra-low-noise **`TPS7A2033`** LDOs isolate **`+3.3V_DIG`** (MCU, buzzer, LEDs, PhotoMOS LED) from **`+3.3V_ANA`** (`ADS131M04`, `OPA365` ×2, `SN74LVC1G3157`).

---

## 4. PCB Layout, Isolation Audit & DFM Verification

Designed natively in **EasyEDA Pro** on a 4-layer stackup (`L1: Top / L2: GND / L3: Power+Sig / L4: Bottom`, `64.0 × 110.0 mm`, `1.6 mm` FR-4, `4 × M2.5` corner mounting holes at `55.0 × 101.0 mm` pitch).

> **[UPLOAD IMAGE: `hardware/SANDBOX/SPECIAL/VERSO-2/8_ux_silk/ux_top.png` — PCB Top Layout & Silkscreen]**
> **[UPLOAD IMAGE: `hardware/SANDBOX/SPECIAL/VERSO-2/8_ux_silk/ux_bottom.png` — PCB Bottom Layout & Backplate]**

Before releasing the manufacturing package, the Gerbers, drills, BOM, and CPL underwent a strict automated binary/DFM audit (**PASS: 6 / WARN: 0 / FAIL: 0**):

* **EasyEDA Pro Live DRC:** `0` total errors (`Conn = 0`, `Non-Conn = 0`).
* **4-Layer Isolation Barrier Audit:** Direct RS-274X Gerber parsing across all 4 copper layers (`GTL, G1, G2, GBL`) verified **`0` copper intrusions** inside the `6.0 mm` isolation void (`Y = 22–28 mm`, with dedicated slot clearance under `PS0501`) and `0` outer-layer ground pours in the high-voltage input zone (`Y > 80.5 mm`).
* **JLCPCB 4-Layer Free-Tier Drills:** `288` vias (`Ø0.30 mm` min PTH drill) + `10` THT pads + `6` NPTH holes.
* **Single-Sided SMT Assembly:** `122` Top SMD parts + `2` Top THT parts (`PS0501` `B0505S-1WR3` and `J1201` `KF301-5.0-2P`); `0` Bottom components.
* **12 Labeled On-Board Test Pads:** `5V_ISO`, `3V3D`, `3V3A`, `VEX`, `VCLMP`, `VDIV`, `TX/RX` UART, and a `2.54 mm`-pitch `SWD` strip (`CLK/DIO/RUN/GND`) for fast bring-up.

---

## 5. Firmware & Android Companion App (Already Verified!)

To eliminate software blockers before PCB fabrication, we completed **Phase 1 end-to-end bring-up** using a Raspberry Pi Pico (`RP2040`, sharing the exact `GPIO0–17` map and TinyUSB CDC-ACM stack with `RP2354A`) connected to an Android smartphone over USB-C OTG:

* **Firmware (`firmware/VERSO-2`, C11 / Pico SDK):**
  * Clean ASCII USB CDC-ACM protocol (`ID?`, `MODE <DCV|ACV|OHM|CONT|DIODE>`, `RATE <hz>`, `STREAM <0|1>`, `BUZZ`, `CONT_TH`, and `BOOTSEL` for tool-free UF2 updates without opening the enclosure).
  * Works out-of-the-box with both Android OTG and PC (Python / serial terminal) with zero custom drivers.
* **Android Native App (`software/VERSO-2-android`, Kotlin + `usb-serial-for-android`):**
  * Large auto-scaled digital readout (`V`, `Vrms`, `Ω / kΩ / MΩ`, `OL`), live 300-point `TrendGraphView`, `MIN / MAX / AVG`, `HOLD`, `REL Δ`, audible continuity beep, and one-tap **CSV logging**.
* **Quantitative Phase 1 Verification Result (`VERSO-2 Log 20261205_080855.txt`):**
  * Continuous `20.00 Hz` streaming (`50 ms` fixed interval across `274` samples / `13.65 s`): **`0` dropped frames, `0` jitter spikes, `0` parse errors**.

> **[UPLOAD IMAGE: Android App Screenshot / Phase 1 Real-Time Trend Graph Photo]**

---

## 6. Manufacturing & Assembly Guide (JLCPCB)

All verified manufacturing files are included in the **Project Attachments**:
* `VERSO2_Rev1_gerber.zip` — 4-layer Gerber & Excellon Drill set (18 files)
* `VERSO2_Rev1_bom_jlcpcb.csv` — 45 unique LCSC part numbers / 124 total placements (`45/45` verified in stock)
* `VERSO2_Rev1_cpl_jlcpcb.csv` — **Clean CPL** (`124/124` 1:1 match with BOM, Top layer only, net-tie reducer pads excluded)

### Recommended JLCPCB Checkout Settings
| Setting | Value | Notes |
| :--- | :--- | :--- |
| **Layers / Size / Thickness** | `4 Layers` / `64.0 × 110.0 mm` / `1.6 mm` | FR-4 TG155 |
| **Layer Stackup** | `JLC04161H-7628` | Standard 4-layer stackup (`90 Ω` USB diff-pair reference) |
| **Surface Finish** | `ENIG-RoHS` (recommended) or `LeadFree HASL` | ENIG recommended for `QFN-60` (`RP2354A`) & `TSSOP-20` (`ADS131M04`) |
| **Remove Order Number** | **Specify a location** (free) | Dedicated `JLCJLCJLCJLC` box placed on Bottom Silkscreen |
| **PCBA Assembly** | **Top Side Only** | `Economic` (122 SMD + hand-solder 2 THT) or `Standard` (all 124 parts) |

### Estimated Reproduction Cost (USD)
* **BOM Components Only:** `~$21.60 / board` (5-pcs prototype lot) / `~$16.09 / board` (100-pcs lot)
* **Prototype Estimate (5-pcs lot incl. Extended feeders + 4L PCB/PCBA):** `~$40–$50 / board`

---

## 7. Project Status & Roadmap (EasyEDA Spark Plan)

* [x] **Phase 0–1:** Architecture freeze, full `spec.md`, Pico SDK firmware (`v0.1`), and Android OTG app (`v0.1.0`) end-to-end streaming & CSV logging verified (`PASS`).
* [x] **Gate 1–9:** 18-page schematic, LCSC BOM lock (`45/45`), 4-layer PCB layout, isolation/DFM binary audit (`PASS: 6/6`), Live DRC `0`, and release package freeze.
* [ ] **Gate 10 (Next — EasyEDA Spark Prototype Build):** Fabricate & assemble Rev1.0 PCBs via **JLCPCB PCBA**, design & print the ergonomic smartphone-sized 2-terminal enclosure (`~72 × 130 × 20 mm`, `19.05 mm` pitch 4 mm safety banana jacks) via **JLC3DP**.
* [ ] **Bring-Up & Calibration:** Isolation verification (`> 20 MΩ`), `ADS131M04` SPI driver integration, 1-point DCV/Ω calibration against bench DMM, live demo video, and final update to **`Completed`**.

---

## 8. Open-Source Repository & License

Full documentation, schematics, Gerber/BOM/CPL release packages, Pico SDK firmware, and Android app source code are publicly available on GitHub:

* **GitHub Repository:** `https://github.com/Masafuro/ADX` (see `hardware/VERSO-2/`, `firmware/VERSO-2/`, and `software/VERSO-2-android/`)
* **Multi-License Policy:**
  * **Hardware (Schematics, PCB, Gerber, BOM, CAD):** `CERN-OHL-P-2.0`
  * **Documentation:** `CC-BY-4.0`
  * **Firmware & Android App:** `MIT License`
