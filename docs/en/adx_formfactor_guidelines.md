<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Hardware & FormFactor Design Guidelines

[ **English** | [日本語](../ja/adx_formfactor_guidelines.md) ]

- **Applicable Standards**: [8858 Form Factor `v0.2`](8858_formfactor.md) | [`ADX-BUS-SPEC-v5.0` (SSOT)](../spec/ADX_PINOUT.md) | [PCB Typography Rules `v1.0`](pcb_typography_rules.md)
- **Last Updated**: 2026-12-20

---

## 1. Overview & Philosophy

These guidelines define standard engineering practices for designing Core boards (such as the flagship **ADX CORE-U**) and expansion cards (**CARD series**) within the ADX ecosystem.

The architecture balances two core values:
1. **Open-Source Accessibility**: Hobbyists, researchers, and makers can build custom expansion cards affordably and freely.
2. **Equipment-Grade Safety**: Regardless of which expansion card is attached, severe hazards (fire, battery rupture, PC USB port damage, power shorts) are prevented by design.

Requirements are classified using **RFC 2119** levels.

---

## 2. Requirement Levels

| Level | Keyword | Definition & Scope |
| :--- | :---: | :--- |
| **Level 1** | **[MUST]**<br>*(Shall / Mandatory)* | **Safety and physical-protection constraints.** Every ADX board—official, third-party, or DIY—must comply without exception. |
| **Level 2** | **[SHOULD]**<br>*(Recommended)* | **Official ADX product reliability standard.** DIY or specialized cards may deviate when appropriate. |
| **Level 3** | **[MAY]**<br>*(Optional)* | **Free design choice** based on application, cost, and creativity. |

---

## 3. Power & Electrical Safety Rules

### 3.1 Shared `VBUS` Power Trunk
- **Mandatory Operating Voltage Range (All Core / CARD Boards) [MUST]**: **`4.5 V – 5.5 V DC`** (nominal `5.0 V ±10%`), covering both USB Type-C `vSafe5V` (`5.50 V`) and voltage drop at `2 A` (`~4.5 V`). Every Core and CARD must operate safely across this entire range without damage or false protection trips.
- **Sourcing Output Range (Core / Power CARD)**:
  - **Permitted Output [MUST]**: `4.5 V – 5.5 V DC` (OVLO must not nuisance-trip at steady `5.5 V` while reliably blocking abnormal overvoltage).
  - **Recommended Sourcing Accuracy [SHOULD]**: Dedicated Power CARDs (e.g., isolated 24V/48V→5V) should target **`4.75 V – 5.25 V DC` (`5.0 V ±5%`)**; USB-C pass-through up to `5.50 V` remains within spec.
- **No Direct Connection of Narrow-Range 5V Parts [MUST]**: If a 5V IC or isolated module cannot tolerate the full `4.5–5.5 V` range, regulate it locally on the CARD rather than connecting it directly to `VBUS`.
- **Current Rating**: **Up to `2.0 A – 3.0 A`** continuous via the `2×2` pin cluster (Pins 17–20).
- **Bidirectional Power & Point-of-Load (PoL) 3.3V**: `3.3 V` logic power is not carried on the 20P bus; each CARD regulates `3.3 V` locally from `VBUS`. **[SHOULD]** Select regulators with operating input ratings **`≥ 10 V`** (recommended `12–30 V`) to survive hot-plug ringing; prefer buck DC-DC converters above `150–200 mA`.

### 3.2 Power CARD Rules (Dual Check-Valve Architecture)

```text
                [ Dual Check-Valve Isolation Architecture ]

  [ Core Board (USB Type-C / External Input) ]
         │
    [ Reverse-Current & Overcurrent Protection (eFuse / Ideal Diode) ] ──► Protects Host PC
         │
         ▼
  ┌────────────────────────────────────────────────────────┐
  │  Shared 5V VBUS Trunk (Pins 17–20 / 2×2 Cluster)       │
  └────────────────────────────────────────────────────────┘
         ▲
         │
    [ Reverse-Current Blocking (Diode / FET) ] ──► [MUST] Mandatory on every Power CARD!
         │                                         (Blocks 5V backfeed into external PSU/batteries)
  [ Input Protection, Surge Suppression & Regulation ]
         │
  [ External Power (Batteries / Adapter / Industrial 24V DC) ]
```

1. **[MUST] Mandatory Reverse-Current Blocking on Power CARDs**: Any CARD injecting power onto `VBUS` (Pins 17–20) must implement output reverse-current blocking (Schottky diode, ideal diode, or reverse-blocking synchronous buck) plus overcurrent/short-circuit protection to prevent USB `5 V` from back-charging batteries or damaging DC-DC output stages.
2. **[MUST] Pin 16 (`GND`) Firewall & RS-485 `P03 (UART_DE)` Pull-Down**:
   - Connect Pin 16 (`GND`) directly above `VBUS` and all shield GNDs (Pins 1, 3, 5, 11) solidly to the GND plane.
   - Any RS-485 CARD using `P03` (Pin 6: `UART_DE`) must include a **`10 kΩ – 100 kΩ` pull-down resistor to GND** so the bus defaults safely to receive mode (`DE = LOW`) during MCU reset.
3. **[SHOULD] Transformer Isolation for High-Voltage Power (`12V / 24V / 48V`)**: Official ADX industrial Power CARDs should use isolated DC-DC converters; non-isolated bucks are permitted **[MAY]** for bench/hobby use.
4. **[SHOULD] External Input Protection**: Provide TVS/varistor surge suppression, fuse/PTC short protection, and reverse-polarity protection on external power inputs.

---

## 4. Connector, Mechanical & Silkscreen Rules

### 4.1 20-Pin Expansion Bus (`ADX-BUS-SPEC-v5.0`)
- **[MUST] Electrical Compliance**: All cards must strictly follow [ADX 20-Pin Bus Specification (`ADX-BUS-SPEC-v5.0`)](../spec/ADX_PINOUT.md) and [Pinout Architecture Guide](ADX_pinout.md). Print `ADX-BUS v5.0` on silkscreen to prevent mixing with legacy `v4.x` boards.
- **[MUST] Right-Angle Connector 3D Polarity Verification**: Right-angle IDC pin numbering can invert depending on key-notch orientation. Always verify on the 3D model and datasheet that **Top View bottom-left `(32.570, 45.730) mm` = Pin 1 (`GND`)** matches the red stripe of a standard 20P ribbon cable.
- **Self-Contained Core Programming**: Because `v5.0` keeps UPDI/SWD off the 20P bus, all 11 user signals (`P01`–`P11`) are unrestricted.
- **Connector Selection**:
  - **Official Standard [SHOULD]**: **MIL-DTL-83503 right-angle latched Eject Header** (reference part `C221002`) for vibration resistance, low profile, and straight rear cable routing.
  - **DIY / General [MAY]**: Vertical eject headers, standard box headers, or pin headers may be used when `v0.1-alpha` compatibility or lowest cost is prioritized.

### 4.2 Mechanical Outline & Enclosure Fit (`8858 Form Factor v0.2`)
- **Official Standard [SHOULD]: 8858 Form Factor `v0.2` (Current Standard)**:
  - Board Outline: **`88.0 mm × 58.0 mm`** (`1.6 mm` thickness)
  - Corner Treatment: **`R = 4.0 mm` fillets** on all four corners (`80.0 × 50.0 mm` straight edges)
  - Mounting Holes: 4× M3 (`Φ3.30 mm` NPTH) at **`76.0 mm × 46.0 mm`** pitch (`6.0 mm` inset, `Φ10.0 mm` keep-out, **`Φ7.0 mm`** Top/Bottom washer silkscreen circles)
  - 20P Right-Angle IDC Center: **`(44.0, 47.0) mm`**, `180°` (`+Y` rear opening; `+3.48 mm` shroud overhang, `+14.40 mm` closed latches)
  - Front I/O Edge (`66.0 mm`) Protrusion: Front connectors such as USB Type-C should protrude **`+1.0 to +1.5 mm`** past `Y = 0` to mate cleanly through the standard `96.0 × 90.0 × H24.0 mm` slot-in enclosure
  - Card Guides & Bottom Zone: **`3.0 mm` side card guides** + bottom SMD-only zones (`36.0 × 8.0 mm × 2`)
  - Optical Markers **[MAY / Official SHOULD]**: `M1–M4` chiral markers at **`76.0 × 30.0 mm`** pitch
  - *(See [8858 Form Factor Specification](8858_formfactor.md); legacy specs: [8854](8854_formfactor.md) / [8748](8748_formfactor.md))*
- **Third-Party / Custom Outlines [MAY]**: Any custom outline is allowed provided the 20P electrical pinout matches.

### 4.3 Silkscreen Typography & Vendor-Neutral DFM
- **[SHOULD] 4-Token Typography Standard**: Follow the [ADX PCB Silkscreen & Typography Rules](pcb_typography_rules.md) (`H1 2.70 / H2 2.00 / Body 1.50 / Caption 1.10 mm`, min stroke **`0.15 mm`**; never below `1.00 mm` height). Include a `90°` vertical `Body (1.50 mm)` pinout strip (or legend table) and `P1▲` below the IDC header.
- **[SHOULD] Vendor-Neutral DFM & `FAB ID ZONE` (Per-Fab Switching)**: Because order placeholders (`JLCJLCJLCJLC` / `WayWayWay`) and `Mark on PCB` reservation blocks **vary by PCB manufacturer**, reserve a `14.0 × 3.0 mm` blank `FAB ID ZONE` on `BottomSilkscreen` in generic distribution Gerbers and switch vendor-specific markings per target factory in fab-specific order packages (e.g., `release_jlcpcb/`), keeping the base design manufacturable at any standard PCB factory.

---

## 5. Thermal & Environmental Rules

1. **[MUST] Heat Source Isolation**: Place high-dissipation power stages (HV DC-DC, relays, power switching) on the CARD with thermal relief/slots to protect the Core board.
2. **Temperature Grade**:
   - **High-Reliability Official Standard [SHOULD]**: Industrial Grade (`-40 °C to +105 °C`, X7R MLCCs, industrial-rated ICs).
   - **DIY / Prototyping [MAY]**: Commercial Grade (`0 °C to 70 °C` / `-20 °C to 85 °C`).

---

## 6. Optional Signal Usage ([MAY])

Use logical pin IDs (`P01`–`P11` / firmware macros `ADX_P01`–`ADX_P11`):
1. **Battery / Supply Sensing**: Divide external voltage to `≤ 3.3 V` into **`P01` (Pin 2 / `AIN`)**.
2. **General-Purpose GPIO / Enable**: Unused bus pins (e.g., **`P08` / `SPI_CS`**) may be repurposed as `3.3 V` GPIO or DC-DC enable signals.

---

## 7. Developer Self-Checklist

Before releasing Gerbers for fabrication:

- [ ] **[MUST]** Does every sourcing Power CARD implement output reverse-current blocking and overcurrent/short-circuit protection?
- [ ] **[MUST]** Is the entire board rated for the full **`4.5 V – 5.5 V` (`5.0 V ±10%`)** `VBUS` window (no narrow-range 5V parts directly on `VBUS`; adequate regulator input headroom)?
- [ ] **[MUST]** Are `VBUS` (Pins 17–20) joined as a `2×2` copper cluster, with Pin 16 (`GND`) firewall and shield GNDs (Pins 1, 3, 5, 11) tied solidly to GND?
- [ ] **[MUST]** If using `P03` (Pin 6: `UART_DE`) for RS-485, is a `10 kΩ – 100 kΩ` pull-down resistor fitted?
- [ ] **[MUST]** Does the 20P pinout match **`ADX-BUS-SPEC-v5.0`**, have you verified right-angle Pin 1 (bottom-left) and key orientation in 3D, and is `ADX-BUS v5.0` printed on silkscreen?
- [ ] **[SHOULD]** Is transformer isolation used for industrial `24 V / 48 V` supplies?
- [ ] **[SHOULD]** For vibration/enclosure compatibility, does the board use a right-angle latched eject header at `(44.0, 47.0) mm` and `R = 4.0 mm` corner fillets?
- [ ] **[SHOULD]** Does the board satisfy `8858 v0.2` enclosure geometry (`76.0 × 46.0 mm` M3 pitch, `Φ7.0 mm` washer silk, `3.0 mm` card guides, `+1.0–+1.5 mm` front I/O protrusion)?
- [ ] **[SHOULD]** Does silkscreen follow [PCB Typography Rules](pcb_typography_rules.md) (`H ≥ 1.10 mm / W ≥ 0.15 mm`), and do any order placeholders / `Mark on PCB` reservation blocks match the release type (generic vs. fab-specific package) and target manufacturer?

---

## 8. License

These guidelines are published under the **Creative Commons Attribution 4.0 International License (CC-BY-4.0)**.
