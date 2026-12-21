<!--
Copyright (c) 2026 AI-PCB-Design-Tutorial-2027 Contributors
SPDX-License-Identifier: CERN-OHL-P-2.0
-->

# AT32 UNO — Design Specification (`v0.1` Draft)

**AI-Ready 5V Arduino UNO-Compatible Development Board**

- **Status**: `v0.1 Draft` (G0/G1 baseline — ready for G1 parts shelf freeze & datasheet verification)
- **Board Name**: `AT32 UNO` *(independent UNO-compatible board; not affiliated with or endorsed by Arduino S.r.l.)*
- **Target Fabrication / Assembly**: JLCPCB 2-layer PCB + PCBA (single-sided SMD preferred for tutorial simplicity & cost)
- **Methodology**: ANDON Development / PBP ([docs/andon/pbp/README.md](../../docs/andon/pbp/README.md))
- **Silkscreen & Typography**: [docs/reference/pcb_typography_rules.md](../../docs/reference/pcb_typography_rules.md)

---

## 1. Concept & Design Goals

`AT32 UNO` keeps the universally recognized **Arduino UNO form factor (`68.6 × 53.4 mm`)** and **5V logic level**, while replacing the legacy two-MCU architecture with a modern single-chip AVR (`ATTINY3217-MFR`) and a dual-UART USB bridge (`CH342K`) designed for safe, buttonless AI-assisted development:

1. **Buttonless Self-Recovery & Programming**: Physically separated `CH342K` channels dedicate `CH0` to **SerialUPDI** programming and `CH1` to **UART** communication—no reset-button dance required.
2. **Safe Dual USB Type-C Power Architecture**:
   - **`USB-COM` (Data + ~500 mA power)**: Works with a single USB cable for everyday coding and bench debugging.
   - **`USB-POW` (Power-only, ~2 A / 10 W class)**: Supplies clean 5V for high-load shields, servos, LEDs, and actuators.
   - **Mandatory anti-backfeed / OR-ing**: Plugging both ports in simultaneously must never backfeed the host PC or collide rails.
3. **Observable & Protected Power**: Integrated eFuse protection plus onboard 5V rail voltage/current sensing (`VBUS` / `IBUS`) lets firmware and AI agents detect brownouts, shorts, and abnormal loads directly.
4. **No Wasted Empty PCB**: Because the `ATtiny3217` + `CH342K` core is compact, remaining UNO board area is put to work as a **2.54 mm mini prototyping area** and **clear top-side silkscreen block diagram & pin map**.
5. **Single-Board Simplicity**: No DC barrel jack (`VIN` 7–12V regulator omitted) and no external crystal (uses internal 16 MHz RC oscillator).

---

## 2. Core System Specifications

| Subsystem | Target Specification | Notes / Verification Gate |
| :--- | :--- | :--- |
| **Form Factor** | **UNO-Compatible (`68.6 × 53.4 mm`)** | Standard 4× M3 mounting holes & standard 2.54 mm header positions (including the classic `160 mil` offset between `D7` and `D8`) |
| **MCU** | Microchip **`ATTINY3217-MFR`** (`VQFN-24-EP`, 4×4 mm) | **32 KB Flash / 2 KB SRAM / 256 B EEPROM**, `2.7–5.5 V`, `-40°C to +125°C`, **max `16 MHz`**. *(Same footprint as `-MNR` 20 MHz for drop-in fallback.)* |
| **System Logic / Clock** | **`5 V` / `16 MHz` internal oscillator** | Matches classic UNO R3 specs (`5 V / 16 MHz / 32 KB / 2 KB`) with zero external crystal. Confirm BOD fusion settings (`>= 4.2 V` recommended for 5V operation) in G2. |
| **USB Bridge** | WCH **`CH342K`** (`ESSOP-10-EP`) | `VDD5 = USB_COM_VBUS`, **`VIO = 5V`** (true 5V CMOS UART, no level shifters). `CH0` = SerialUPDI, `CH1` = UART (`D0/D1`). |
| **USB-C #1 (`USB-COM`)** | **Data + Power (500 mA class)** | Dual `5.1 kΩ` CC pull-downs (UFP), ESD protection on `D+/D-` & `VBUS`, **500 mA class current limiting** (PTC or eFuse), reverse-current blocking. |
| **USB-C #2 (`USB-POW`)** | **Power-only (2 A / 10 W class)** | Dual `5.1 kΩ` CC pull-downs, **`TPS259470`** eFuse (true reverse-current blocking, OVLO ~5.9V, current limit ~2 A–2.5 A class; verify ILIM resistor in G2), red hardware `FAULT` LED. |
| **Power OR-ing** | Safe dual-source 5V rail (`VBUS_SYS`) | Zero host-PC backfeed; prefer `USB-POW` when both ports are connected (ideal diode / eFuse priority OR-ing to keep `VBUS_SYS` near `4.8–5.0 V` at load). Verify topology in G1/G2. |
| **3.3V Aux Rail** | Local 3.3V LDO for UNO `3.3V` header pin | Recommend `>= 150–300 mA` low-dropout 3.3V LDO (thermal limits must be verified for 5V → 3.3V drop). `IOREF` connects to `5V`. |
| **Power Telemetry** | `VBUS` voltage + `IBUS` current sensing | `1/2` resistor divider (`0.50 V/V`) for `VBUS_VSENSE`; `10 mΩ` shunt (1W, 4-wire Kelvin `K_`) + `TP181A2` (`100 V/V` → `1.00 V/A`) for `VBUS_ISENSE`. Verify exact input range against ADC reference (`VDD = 5V` or internal `4.3V`). |
| **Onboard Indicators** | `PWR` (green), `FAULT` (red), `TX`/`RX` (optional), `LED_BUILTIN` (`D13`) | Keep `LED_BUILTIN` on `D13` (`SCK`) or driven via transistor/LED resistor consistent with UNO conventions. |
| **Reset / Programming** | **No external HV-UPDI**; `PA0` fixed to UPDI | Add optional tactile Reset button? *(TBD: `ATtiny3217` UPDI pin `PA0` should stay fixed to `UPDI` mode (`RSTPINCFG = 0x1`) for reliable zero-touch recovery; if a button is added, wire it to a `BOOT/USER` button or power-cycle instead.)* |
| **Prototyping Area** | `2.54 mm` PTH grid on spare PCB area | Include labeled `5V`, `3.3V`, and `GND` helper rails if space permits. |

---

## 3. Architecture Block Diagram

```text
  [ USB-COM: Data + 500mA ]                     [ USB-POW: Power-only 2A ]
      │             │                                       │
      │ D+/D-       │ 5V (500mA limit + reverse block)      │ 5V (TPS259470 eFuse ~2A,
      ▼             └──────────────┬────────────────────────┤     OVLO + reverse block + FAULT LED)
  [ CH342K ]                       ▼                        ▼
  VIO = 5V                 [ Dual-Source Power OR / Priority Control ]
   ├─ CH0 (UPDI) ──► PA0                    │
   └─ CH1 (UART) ──► D0/D1 (RX/TX)          ▼
                                    [ Shunt 10mΩ + TP181A2 ] ──► IBUS_ISENSE (ADC)
                                    [ 1/2 VBUS Divider     ] ──► VBUS_VSENSE (ADC)
                                            │
                       ┌────────────────────┼────────────────────┐
                       ▼                    ▼                    ▼
               [ VBUS_SYS (5V) ]    [ 3.3V LDO ]        [ Prototyping Area ]
                ├─ MCU VDD (5V)     └─ UNO 3.3V pin      (2.54 mm PTH grid)
                ├─ UNO 5V / IOREF
                └─ ATTINY3217-MFR (16 MHz internal, 22 GPIO)
                    ├─ 19 GPIO ──► Arduino UNO-Compatible Headers (1 pin NC — TBD)
                    ├─ PA0     ──► UPDI (internal only, NOT exposed on headers)
                    ├─ VSENSE  ──► VBUS divider (internal only)
                    └─ ISENSE  ──► IBUS current amp (internal only)
```

---

## 4. GPIO Budget & UNO Header Allocation Strategy

- **Standard Arduino UNO I/O count**: **20 signals** (`D0–D13` = 14, `A0–A5` = 6; R3 `SDA/SCL` pins duplicate `A4/A5`).
- **`ATTINY3217-MFR` (`VQFN-24-EP`) total GPIO**: **22 pins** (`PA0–PA7` = 8, `PB0–PB7` = 8, `PC0–PC5` = 6).
- **Internal reservations (3 pins)**:
  - `PA0`: **UPDI** (dedicated to `CH342K CH0`; **must not** be exposed as general GPIO)
  - 1× ADC-capable pin: **`VBUS_VSENSE`** (onboard 5V bus voltage divider)
  - 1× ADC-capable pin: **`VBUS_ISENSE`** (onboard current sense amplifier output)
- **Remaining external GPIO for UNO headers**: **`22 - 3 = 19 pins`**.

### Allocation Principle (1-Pin Shortfall Resolution)
- **Must-have buses preserved**:
  - `D0 / D1`: Hardware **UART** (shared with `CH342K CH1` via series resistors so external shields/devices don't fight USB-UART)
  - `A4 / A5` + R3 `SDA / SCL` duplicate pins: Hardware **I2C (TWI0)**
  - `D10 / D11 / D12 / D13`: Hardware **SPI (SPI0)** (`SS`, `MOSI`, `MISO`, `SCK` + `LED_BUILTIN`)
  - Hardware **PWM** mapped onto UNO PWM positions where `TCA0 / TCB / TCD` allow (`D3, D5, D6, D9, D10, D11` best-effort)
  - `A0–A3`: Dedicated analog inputs (`ADC0`)
- **The 1 uncommitted header pin** (`TBD` — finalize in G1 against `ATtiny3217` datasheet pinmux table):
  - Candidate A: Leave **`D8`** or **`D7`** clearly silkscreened as **`NC`** (keeps `A0–A5` + `D0–D6` + `D9–D13` intact).
  - Candidate B: Leave **`A3`** or **`A2`** as **`NC`** (keeps full `D0–D13` digital/PWM header intact).

> **Gate Note (G1/G2)**: Exact `ATtiny3217-MFR` pin numbers, `PORTMUX` alternate functions, `ADC0` channel mappings, and `UPDI` diode/pull-up details **must be verified directly from the official Microchip `ATtiny3216/3217` datasheet PDF** when building `parts/parts.sqlite` and before drawing any schematic page.

---

## 5. Planned PBP Schematic Partition (3M Parent Rule)

Following [ANDON Development — PCB Application](../../docs/andon/ANDON_DEVELOPMENT_PCB_APPLICATION.md), every component with `pin_count >= 3` gets its own schematic page (approximate initial partition — finalize at G1):

| Page | Function Block | Primary 3M Parent |
| :--- | :--- | :--- |
| `S01` | `USB-COM` Type-C Receptacle + CC / ESD | `J0101` (USB-C 16P) |
| `S02` | `USB-COM` 500 mA Limiter & Reverse Block | `U0201` (eFuse / load switch) |
| `S03` | `USB-POW` Type-C Receptacle + CC / ESD | `J0301` (USB-C 16P) |
| `S04` | `USB-POW` 2 A eFuse (`TPS259470`) + FAULT LED | `U0401` (`TPS259470`) |
| `S05` | Dual-Source Power OR / Priority Control | *(if active IC used; merge only if pure passive per PBP rules)* |
| `S06` | `VBUS` / `IBUS` Telemetry (`TP181A2` + Divider) | `U0601` (`TP181A2-CR`) |
| `S07` | Auxiliary `3.3 V` LDO | `U0701` (3.3V LDO) |
| `S08` | USB Dual-UART Bridge (`CH342K`, `VIO=5V`) | `U0801` (`CH342K`) |
| `S09` | Main MCU (`ATTINY3217-MFR`, `5V / 16MHz`) | `U0901` (`ATTINY3217-MFR`) |
| `S10` | UNO Headers (Digital / Analog / Power) & Proto Area | `J1001`–`J1004` (split per PBP parent rule) |
| `S11` | Status LEDs / Optional User Button | Discrete / transistor driver |

*(Optional: keep schematic naming compliant with `[<Tag>_]<Prefix><PP><EE>`, using `N_` for pin-critical bypass/ESD/TVS parts and `K_` for the 4-wire Kelvin shunt sense taps.)*

---

## 6. Silkscreen, DFM & Tutorial Requirements

- **JLCPCB-ready**:
  - Standard 2-layer FR-4, 1.6 mm thickness, HASL or ENIG.
  - Prefer JLCPCB Basic / in-stock Extended parts; verify live stock & pricing at G1 (notably `ATTINY3217-MFR`).
  - Place `JLCJLCJLCJLC` order-number placeholder per [JLCPCB_ORDER_NUMBER_SPEC_REPORT.md](../../docs/reference/JLCPCB_ORDER_NUMBER_SPEC_REPORT.md) (or specify bottom-side placement so top silkscreen stays clean).
- **Top Silkscreen**:
  - Clear labeling for `USB-COM (DATA / 500mA)` vs `USB-POW (PWR ONLY / 2A)`.
  - Explicit `5V LOGIC` and `NC` callouts on headers.
  - Compact functional block diagram on open PCB area.
  - Follow [pcb_typography_rules.md](../../docs/reference/pcb_typography_rules.md) for readability on camera and physical boards.
- **No `ADX` Dependencies**: Board schematics, silkscreen, and BOM must stand completely on their own as an educational UNO-compatible design.

---

## 7. Open Decisions for G1 Freeze

1. **Active 500 mA protection & power OR-ing IC**: Pick exact JLCPCB-stock parts (e.g., second `TPS259470` or `TPS25947x` / ideal diode OR-ing) to keep `VBUS_SYS` drop minimal and prevent PC backfeed.
2. **Which 1 UNO header pin becomes `NC`** (e.g., `D8` vs `A3`) after running full `ATtiny3217` `PORTMUX` mapping.
3. **Optional `USER` button** (since `PA0` stays fixed to UPDI) and whether `TX`/`RX` activity LEDs are included.
4. **3.3 V LDO part selection** (target `>= 200 mA`, sot-23 / sot-223, check thermal dissipation from `5 V`).
5. **Dual USB-C physical placement** along the left edge (matching standard UNO port side) without mechanical interference with shields.
