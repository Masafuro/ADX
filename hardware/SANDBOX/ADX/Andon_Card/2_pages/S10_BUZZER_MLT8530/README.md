<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S10_BUZZER_MLT8530` — Card `3.3V` 駆動 SMD 電磁パッシブブザー（3M Parent）

- **親部品**: `BZ1001` — **`MLT-8530`**（`C94599`）
- **構成部品**: 実部品 **3 点** / 意図的 N.C. **2 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
HNDZ `MLT-8530`（定格 `3.6 Vo-p`, 動作 `2.5〜4.5 Vo-p`, `16Ω`, `2.7kHz`, `-20〜+70℃`）を Card `3V3`（`3.305V`）で駆動。フライバック保護 `N_D1001 (BAT54WS)` と局所バルク `C1001 (10µF 25V)` を直近配置。機械ダミーパッド Pin 3/4 は意図的 N.C.。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **PCBA 厳守 (`250℃` 上限 ＆ 洗浄禁止)**: リフローピーク **`<= 250℃ / 10s`**、**No-Clean フラックス必須（水洗・超音波洗浄厳禁）**。
- **機構 ＆ 配置**: V カット端から離隔（基板撓み割れ防止）、`Sound Port` 方向クリアランス確保、`N_D1001`・`C1001` を `BZ1001` 直近へ配置。
- **FW 安全保護**: 待機・異常停止・WDT リセット時は **必ず `P02 = LOW`**（HIGH 固着時は `0.68–0.91W` DC 焼損リスク）。
