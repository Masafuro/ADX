<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S11_LED_SYS` — システムステータス RGB LED ＆ 異常表示（3M Parent ＋ `NT1101`/`NT1102`）

- **親部品**: `LED1101` — HONGLITRONIC **`HVRTB-3433EPX`**（`C5246356`, 3433 PLCC-6, `-40〜+110℃`）
- **実部品数**: 6 点（親 1 ＋ `R1101 0Ω 0805` ＋ `R1102 2.2k` ＋ `R1103 1k` ＋ `R1104 5.1k` ＋ `R1105 10k`）＋ **`NT1101`/`NT1102` (`ADX_RED_150_025`, `add_into_bom=false`)**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ v3 変更点（`NT1101`/`NT1102`）
3 モード動作および 12V OVLO / 過電流異常をハードウェア単独で視覚表示するシステム RGB LED。v3 では 2A 幹線 `USB_POW_VBUS` / `VBUS_PROT` からの LED 細線分岐を **`NT1101` / `NT1102` (`ADX_RED_150_025`)** で完全分離（`bom.csv` 0 件）。
- **緑 (G)**: `VBUS_PROT` → `NT1102` → `R1101 (0Ω 0805 JP_PWR_LED)` → `R1102 (2.2kΩ)` → `LED1101.6/1` → `GND`（公称 `1.11 mA`、Mode 1/2/3 常時点灯、省電力時は `R1101` 除去可）
- **青 (B)**: `VBUS_PROT` → `NT1102` → `R1103 (1kΩ)` → `LED1101.2/3` → `LED_SYS_B_K`（`S12 Q1201` 経由で Mode 3 シアン点灯）
- **赤 (R)**: `USB_POW_VBUS` → `NT1101` → `R1104 (5.1kΩ)` → `[LED1101.5/4 || R1105 (10kΩ)]` → `EFUSE_FLT_N`（5.5V 正常時 `R1105` ブリードによりゴースト点灯ゼロ、12V OVLO 時 `~1.96 mA` シンクで赤単独点灯）

## 2. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **極性厳守（CRITICAL）**: 本体面取り（Chamfer）は **Pin 3 (`B-`)**（180° 誤実装で逆バイアス破損、CPL 目視確認必須）。**MSL-2**、**超音波洗浄厳禁**。
- **PCB ＆ Reducer Pad**: `R1101 (0805 0Ω)` ははんだごてアクセス良好な基板端寄り配置（シルク `JP_PWR_LED`）。`NT1101`/`NT1102` の橋接銅同期・CPL 除外・JLCPCB 備考記載。
- **Bring-Up (`WARN-03` / `S01 WARN-01`)**: 5.5V 常温/+85℃ 赤ゴーストゼロ、12.0–12.6V OVLO 時 `EFUSE_FLT_N` $V_{OL}$ 実測確認。軽微美観（`WARN-01`：`LED_SYS_G_JP` 縦ラベルが `R1101` 下端に接触）。
