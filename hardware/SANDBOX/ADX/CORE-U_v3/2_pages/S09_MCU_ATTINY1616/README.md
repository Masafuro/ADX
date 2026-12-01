<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S09_MCU_ATTINY1616` — メイン MCU ＆ 保護受動群（3M Parent ＋ `NT301`・`AUD-05` 解消）

- **親部品**: `U301` — Microchip **`ATTINY1616-MNR`**（`C507118`, `VQFN-20-EP 3×3mm`, パッド幅 `0.201 mm`, `-40〜+105℃`）
- **実部品数**: 7 点（親 1 ＋ 2 端子受動 6）＋ **`NT301` (`ADX_RED_040_020`, `add_into_bom=false`)**
- **独立監査**: [audit.md](audit.md) — **Rev 1.1 `PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ v3 変更点（`NT301` ＆ `AUD-05` 完全解消）
`CORE-U` の中核 MCU（16 KB Flash / 2 KB SRAM、`10 MHz @ 3.3V` + `BODLEVEL2`）。全 21 ピン（18 I/O + VDD + GND + EP）を無駄なく使用し、`ADX-BUS-SPEC-v5.0`（11 信号）、`CH342K`（UPDI / UART）、`VBUS` 電圧・電流監視 ADC、`LED_MCU` PWM を司る。
1. **`NT301` (`ADX_RED_040_020`) 追加（v1.1 `3V3` `0.40 mm` 厳格ロック）**:
   - `3V3`（`0.40 mm` 幹線）→ `C302 (1µF)` → `C301 (100nF)` → **`NT301`** → `3V3_MCU_VDD`（`0.20 mm` × 最短 `~1 mm`）→ `U301.4 (VDD)`。
   - `NT301 + 1 mm` 銅箔の `+85℃` 合計抵抗は **`5.31 mΩ`**（`200 mA` 最大時でも降下 **`1.06 mV`**、IPC-2221 許容 **`0.74 A >> 200 mA`**）、`bom.csv` 混入 **0 件** 実証済。
2. **`AUD-05` 解消（`R304 = 10 kΩ ±1%`, `C25804`）**:
   - `USB_COM_DET` → `R304` → `MCU_USB_COM_DET` → `U301.9 (PB5)`。FW 誤出力衝突電流 `<= 0.343 mA`、`τ = 50 ns`、Power-Down 復帰適合。

## 2. クロスページ NetPort 契約（18 本）
- `ADX_P01_AIN`〜`ADX_P11_SCK`（11 本 `BI` ↔ `S10`）
- `MCU_UPDI`（`BI` ↔ `S02`、`PA0` オンボード専用・IDC 非露出、`R301 47kΩ` PU で `<= 0.25 mA` 適合）
- `MCU_USB_RX`（`IN` ← `S02`、`R302 100kΩ` PU）、`MCU_USB_TX`（`OUT` → `S02`）
- `VBUS_VSENSE` / `VBUS_ISENSE`（`IN` ← `S08`、`PA5`/`PA7` `ADC0`）
- `MCU_LED_PWM`（`OUT` → `S14`、`PB4` `R303 100kΩ` PD）、`USB_COM_DET`（`IN` ← `S05` via `R304`）

## 3. 下流への申し送り事項（PCB / PCBA / FW）
- **電源物理配置順**: `C302 → C301 → NT301 → ~1 mm 0.20 mm → U301.4` 厳守。`NT301` 橋接銅同期 ＆ CPL 除外。
- **QFN-20 EP ビア制約**: JLCPCB 標準 `>= 0.30 mm` ドリル、中心 `|x|, |y| <= 0.42 mm` 厳守 ＆ Bottom 100% テンティング必須。**MSL 3**。
- **上流 `TPS70933` 熱ガイドライン**: `+85℃` 連続時の `3V3` 総負荷 `<= 80 mA` 目安（熱限界 `85.7 mA`、`4.5V` 非ドロップアウト `~120 mA`）。
- **FW 必須設定**: 12V HV-UPDI 厳禁（`RSTPINCFG=0x1` 固定）、`10 MHz @ 3.3V` + `BODLEVEL2`、`PB5` 復帰は `BOTHEDGES`/`LEVEL` 限定、`OSC20M ±5%` 温度校正留意。
