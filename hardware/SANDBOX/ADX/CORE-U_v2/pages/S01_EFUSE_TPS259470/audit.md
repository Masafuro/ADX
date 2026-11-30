<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Independent Hardware Circuit Audit Report — `S01_EFUSE_TPS259470` (ADX CORE-U v2)

- **Audit Date**: 2026-11-30
- **Auditor**: Independent Clean-Context Subagent (`5d36bbde-9b75-4741-90bd-8f97f19f2ee0`)
- **VERDICT**: **`PASS WITH NOTES`** (`FAIL`: 0 / `NOTES`: 6)

## Primary Evidence Audited
- EasyEDA Netlist: [netlist.json](netlist.json) (10 components, 8 nets + 1 intentional NC — 100% match with [sheet.json](sheet.json))
- EasyEDA BOM: [bom.csv](bom.csv) (9 unique line items, 10 total parts — 100% MPN/LCSC/footprint match)
- SCH DRC Report: [drc.json](drc.json) (0 errors; 1 expected `CHECKFLOATPIN` on `U101.10` `ITIMER`)
- Manufacturer Datasheets: TI `TPS25947` (`ZHCSL91B` / `SLVSFC9`), onsemi `MMSZ52xxxT1G` (`MMSZ5221BT1/D` Rev. 14), YAGEO `CC0603KRX7R9BB104`, Fenghua `0603B222K500NT` / `1206B475K500NT`, UNI-ROYAL `0603WAF*T5E`, Jingdao `SMF12A`

---

## Verification Checklist Table

| # | Audit Item | Netlist / BOM Implementation | Calculated / Worst-Case Values | Datasheet Limit & Citation | Status |
|---|---|---|---|---|---|
| **1** | **Pinout & Variant** (`TPS259470ARPWR`) | `U101` = `TPS259470ARPWR` (`C3662799`, VQFN-HR 10-pin RPW). Pins 1–10: `1:EN/UVLO`, `2:OVLO`, `3:AUXOFF`, `4:FLT#`, `5:IN`, `6:OUT`, `7:DVDT`, `8:GND`, `9:ILM`, `10:ITIMER(NC)`. | Variant `0A` = Adjustable OVLO, Active Current Limit, `AUXOFF` (Pin 3), `FLT` (Pin 4), Auto-Retry (`tRST = 110 ms` typ). | TI §5 Device Comparison Table (p.3), Fig 6-1 & Table 6-1 (pp.4–5), RPW0010A (p.69). | **PASS** |
| **2** | **EN/UVLO Divider** (`R103=47k 1%`, `R104=20k 1%`) | `USB_VBUS` → `R103` → `EFUSE_EN (U101.1)` → `R104` → `GND`. `K = 3.350` (`3.3035–3.3975`). | **UVLO Rising**: `3.903 V` min / `4.020 V` typ / **`4.160 V` max** (`0.340 V` margin `< 4.5 V`). **UVLO Falling**: `3.550–3.796 V`. **Pin V**: `1.665 V` max @ 5.5 V; `3.633 V` max @ 12 V; **`6.024 V` max @ 19.9 V surge** (`< 6.5 V` Abs Max). | `VUVLO(R)=1.183/1.20/1.223 V`, `IENLKG=±0.1 µA` (Table 7.5, p.8); `VEN/UVLO` Abs Max `6.5 V` (§7.1, p.6); Eq. 1 (§8.3.2, p.25). | **PASS** *(Note 4)* |
| **3** | **OVLO Divider** (`R105=47k 1%`, `R106=12k 1%`) | `USB_VBUS` → `R105` → `EFUSE_OVLO (U101.2)` → `R106` → `GND`. `K = 4.9167` (`4.8391–4.9958`). | **OVLO Rising**: **`5.720 V` min** / `5.900 V` typ / `6.115 V` max (`0.220 V` margin `> 5.5 V`; trips on 12 V in `1.2 µs` typ). **OVLO Falling**: `5.202–5.580 V`. **Pin V**: `0.915–1.137 V` @ 4.5–5.5 V; `2.480 V` max @ 12 V; **`4.112 V` max @ 19.9 V** (`<< 6.5 V`). | `VOV(R)=1.183/1.20/1.223 V`, `tOVLO=1.2 µs` (Tables 7.5–7.6, pp.8–10); `VOVLO` Abs Max `6.5 V` (§7.1, p.6); Eq. 2 (§8.3.3, p.26). | **PASS** *(Note 5)* |
| **4** | **ILM Current Limit** (`R107=1.2k 1%`) | `U101.9 (ILM)` → `R107` → `GND` (`1200 Ω ±1%`). | `ILIM = 3334/1200 =` **`2.778 A` typ** (`2.445–3.087 A` worst-case, **>22% above 2.0 A**). Fast-trip (`201%`): `~5.58 A` typ. Thermal @ 2.0 A, `85°C`: `P=0.18 W` → `TJ ≤ 98.4°C << 125°C` (`< 105°C` derated). | Eq. 7 (§8.3.5.3, p.31); `RILM=549..6650 Ω` (§7.3, p.7); `RON≤45 mΩ` (Table 7.5, p.8); `RθJA=41.7/74.5°C/W` (§7.4, p.7). | **PASS** *(Note 6)* |
| **5** | **ITIMER Pin** (`U101.10`) | `U101.10` = Open / NC (`CHECKFLOATPIN` expected). | Fastest OC response (`tITIMER ≈ 0`; `tLIM = 400 µs` typ). Open is TI-recommended. | Table 6-1 (p.5), §8.3.5.2 Notes 1–2 (p.30). | **PASS** |
| **6** | **DVDT Soft-Start** (`C106=2.2nF 50V X7R`) | `U101.7 (DVDT)` → `C106` (`0603B222K500NT`) → `GND`. | `SR = 0.909 V/ms` typ (`0.26–2.05 V/ms`). 0→5 V ramp: `5.50 ms` typ (`2.4–19.0 ms`). Inrush into `10–15 µF`: `9.1–13.6 mA` typ (`≤ 30.8 mA` max). Rating `50 V >> VIN + 5 V`. | Eq. 3–4 (§8.3.5.1, pp.28–29); `VdVdT ≥ VIN+5 V` (§7.3, p.7); Fenghua spec pp.4–5. | **PASS** |
| **7** | **Wired-OR `AUXOFF(3) \|\| FLT#(4)` + `D102`** | `U101.3` & `U101.4` tied to `EFUSE_FLT_N`; `D102` (`MMSZ5231BT1G`) Pin 1 (K) → `EFUSE_FLT_N`, Pin 2 (A) → `GND`. | Both Pins 3 & 4 are **Open-Drain** on `TPS259470A` (no contention). Captures OVLO/UVLO (`AUXOFF`) + OC/TSD/RCB (`FLT#`). `D102` clamps `≤ 5.72 V` hot/30 mA `< 6.5 V` Abs Max. Polarity verified. | TI Table 6-1 (p.4), §7.1 `6.5 V` (p.6), Tables 8-3 & 8-4 (pp.36–37); onsemi `MMSZ5221BT1/D` pp.1, 3, 5, 7. | **PASS WITH NOTES** *(Notes 1–3)* |
| **8** | **IN/OUT Decoupling** (`C101=100nF`, `C103=4.7uF`) | `C101` (`CC0603KRX7R9BB104`), `C103` (`1206B475K500NT`). | `C101 ≥ 0.1 µF`, `C103 = 4.7 µF > 1 µF`, both `50 V X7R -55..+125°C`. All 10 parts rated `≥ +125°C`. | TI §10–11.1 (pp.58–60); YAGEO/Fenghua/UNI-ROYAL specs. | **PASS** *(Note 6)* |
| **9** | **Reverse Current Blocking (Mode 1)** | `VBUS_EFUSE = 4.5–5.5 V`, `USB_VBUS = 0 V`. | `VOUT - VIN = 5.5 V << 20 V` Rec Op. `IREVLKG(OFF) = 4.86 µA` typ bled by `31.4 kΩ` dividers (`< 0.31 V`). Dynamic RCB `tRCB = 1 µs` typ at `-29.3 mV`. | TI §7.1, §7.3, Table 7.5–7.6, §8.3.7 (pp.6–10, 34–35). | **PASS** |

---

## Non-Blocking `NOTES / WARNINGS` (for Downstream Pages & Future PCB)

1. **`AUXOFF` (Pin 3) Unspecified Sink Current Limit at 12 V OVLO (External LED Page)**: During 12 V misconnection, `FLT#` is Hi-Z and `AUXOFF` alone pulls `EFUSE_FLT_N` LOW, with no datasheet-specified continuous sink current rating. On the external LED page, size the series resistor conservatively (`≤ 2–3 mA` at 12 V DC) or buffer via a small-signal MOSFET.
2. **`D102` (5.1 V Zener) Soft-Knee Leakage & `5.0 V` Rec Op Max (External LED Page)**: Keep a parallel bleed resistor (e.g. `10 kΩ`) across the fault LED to prevent faint ghost glow at `5.5 V / +85°C`, and rely on LED `Vf` drop (avoid bare resistive pull-up to `5.5 V` above `5.0 V` Rec Op Max).
3. **`EFUSE_FLT_N` Startup Blink & Unpowered State**: `AUXOFF` is LOW during soft-start (`~5.5 ms` typ); when `VIN < VUVP(F)`, `AUXOFF` sits at `0.67–1.0 V` (`VPGD`).
4. **`EN/UVLO` Surge Margin (`6.024 V` vs `6.5 V` Abs Max)**: Minimize trace inductance between upstream `SMF12A` and `U101`/`R103` so surge cannot exceed `21.4 V`; upstream unidirectional `SMF12A` provides negative-voltage protection.
5. **OVLO Hysteresis Recovery (`5.202–5.359 V`)**: After an OVLO trip on a `5.4–5.5 V` supply, recovery requires `USB_VBUS` to drop below `5.20–5.36 V` (power cycle).
6. **PCB Layout & Upstream `CIN` Reminders**: Keep `ILM` (`U101.9` ↔ `R107`) trace capacitance `< 50 pF`; pour copper + thermal vias on Pins 5 (`IN`) & 6 (`OUT`); ensure upstream `USB_VBUS` page provides `≥ 1 µF` bulk `CIN` (`≤ 10 µF` USB-IF max) close to `U101.5`.
