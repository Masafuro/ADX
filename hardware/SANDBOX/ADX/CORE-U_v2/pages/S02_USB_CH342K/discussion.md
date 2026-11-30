<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S02 USB CH342K 議論メモ（アーキテクチャ引き算・確定記録）

- **決定日**: 2026-11-30
- **承認者**: `masafuro`（人間マネージャー）

## 1. 前提の見直し（引き算の決定）
1. **`USB-COM` は PC 通信専用（`USB-POW` は事前接続前提）** であるため、`USB-COM` 側の 12 V 誤挿し耐性はオミットする（12 V 保護は `USB-POW` 側 `S01` の責務）。
2. **`CH342K` は WCH 原本データシート（Ver. 1E §5.2, §7.4）の最推奨「デュアル電源（USB + 自供 双供电）」を採用する**：
   - `VDD5 (Pin 4)` ← `USB_COM_VBUS`（USB-COM 5 V）＋ `C402 (1 µF)`
   - `V3 (Pin 10)` → **`C403 (100 nF)` 対 GND のみ**（内蔵 3.3 V レギュレータ出力）
   - `VIO (Pin 7)` ← **`3V3`（MCU と共通の本体 LDO 3.3 V）** ＋ `C404 (100 nF)`
   - これにより `USB-COM` 抜去時は `CH342K` コアが自動停止し、`VIO` から `VDD5/V3` への逆流ゼロ（`2 µA` typ）、かつ本体無通電時の先挿しでも `VIO < 1.0 V` で自動ハードウェアリセットに留まる。
3. **Mode 1（`-40〜+85℃`）での `VIO = 3V3` 印加を許容する**（コア停止・消費 `2 µA`・発熱 `0.007 mW` で `+85℃` 動作定格内）。
4. **`74HC4066D`（信号隔離スイッチ）をオミットし、MCU へ直結する**（`MCU_UPDI`, `MCU_USB_TX`, `MCU_USB_RX`）。
5. **電源・GND 共通の扱い**：基板上は `USB-POW GND = IDC 20P GND = USB-COM GND` の共通 GND とし、`USB_COM_VBUS (5 V)` と `USB_VBUS / VBUS_PROT (5 V)` は完全に分離する（PCB で `USB-POW ↔ IDC` 2 A 帰還経路を太く最短直結し `USB-COM` 差動部へ跨がせない）。

## 2. 連動してオミット確定した部品（`USB-COM` 全体：8 親 → 4 親へ半減）
- **オミット確定**：
  - `Q402`（`AO3401A` P-MOS パワーゲート ＋ `R407` / `C405` / `R406`）
  - `Q403`（抜去シーケンサ FET ＋ `R409` / `C408`）
  - `U403`（`74HC4066D,653` ＋ `C404`）
  - `Q401`（`AO3400A` VBUS 検知 FET → `U404` `SN74LVC1G17DBVR` 5 V トレラント入力 1 個へ一本化）
  - `D401`（`USB-COM` 12 V 用 `SMF12A` → `USBLC6-2SC6` 本来の 5 V 正規接続へ戻す）
  - `D403`（RC 高速放電ショットキー ＋ `R408` / `C406`）
  - `R304`（`PB5` 直列 `10 kΩ` → 同一 `3V3` ドメインの `U404` 出力から直結可）
- **残る `USB-COM` 4 親ページ**：`J401`（16P Type-C）、`U401`（`USBLC6-2SC6`）、`U402`（`CH342K`＝本ページ `S02`）、`U404`（`SN74LVC1G17DBVR` Mode 3 検知）
- **残すべき保護部品**：`D402`（SerialUPDI `BAT54WS-7-F`）、`PA0` `47 kΩ` PU、`PB3` `100 kΩ` PU、`Q501`/`Q502`（5 V LED ローサイド FET）。
