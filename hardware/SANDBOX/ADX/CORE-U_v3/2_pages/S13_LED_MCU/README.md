<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S13_LED_MCU` — MCU ステータス RGB LED（アンバー合成 ＋ `NT1301`）

- **親部品**: `LED1301` — HONGLITRONIC **`HVRTB-3433EPX`**（`C5246356`, 3433 PLCC-6, `-40〜+110℃`）
- **実部品数**: 3 点（親 1 ＋ `R1301 1kΩ` ＋ `R1302 2.2kΩ`）＋ **`NT1301` (`ADX_RED_150_025`, `add_into_bom=false`)**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ v3 変更点（`NT1301`）
`VBUS_PROT` から **`NT1301` (`ADX_RED_150_025`)** を介して細線支線 `VBUS_PROT_LED_MCU` を分離し、`R1301 (1kΩ)`（Red）と `R1302 (2.2kΩ)`（Green）で 1 ピンアンバー合成駆動する（公称 `4.26 mA`、`19.9V` サージでも `< 50 mA` 定格内）。未使用の青ダイ（Pins 2/3）は独立素子のため意図的 N.C.（緑 `×`）。カソード `LED_MCU_K` は `S14` `Q1401` で PWM 調光する。

## 2. 下流への申し送り事項（PCB / PCBA / FW）
- **極性厳守（`WARN`）**: 本体面取り（Chamfer）は **Pin 3 (`B-`)**（Pin 1 ではない）。逆電圧非対応 LED のため 180° 誤実装で即破損。CPL 回転角の 100% 目視確認必須。
- **PCBA 制約**: **MSL-2**、**超音波洗浄厳禁**、軟質シリコンレンズ押圧禁止、リフローピーク `<= 260℃`。
- **Reducer Pad**: `NT1301` の橋接銅同期（`sync_reducer_pads.mjs`）・CPL 除外・JLCPCB 備考記載。
