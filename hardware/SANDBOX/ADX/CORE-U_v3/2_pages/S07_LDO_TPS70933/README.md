<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S07_LDO_TPS70933` — 高耐圧 3.3V 超低 $I_Q$ LDO ＆ 下流 TVS（3M Parent ＋ `NT0701`）

- **親部品**: `U0701` — TI **`TPS70933DBVR`**（`C89347`, SOT-23-5, 30V 動作 / 32V 絶対最大, 150mA, 1µA $I_Q$, `-40〜+125℃`）
- **実部品数**: 4 点（親 1 ＋ `D0701` `SMF12A` ＋ `N_C0701`/`N_C0702` `4.7µF 50V X7R` ×2）＋ **`NT0701` (`ADX_RED_150_040`, `add_into_bom=false`)**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`VBUS_PROT`（4.5〜5.5 V 双方向幹線）からオンボード 3.3 V ロジック電源（`3V3`）を生成する。Mode 1（IDC 外部受電）時のサージ対策として単方向 TVS `D0701 (SMF12A)`（$V_C \le 19.9\text{V} \ll 30\text{V}$）を 2A 幹線直結で配置し、その下流で **`NT0701` (`ADX_RED_150_040`)** により `0.40 mm` 支線 `VBUS_PROT_LDO` を分離して `N_C0701`・`U0701.1` へ供給する。

## 2. 親部品 `U0701` 全 5 ピン根拠
- **Pin 1 (`IN`)**: `VBUS_PROT_LDO`（`NT0701` 経由）＋ `N_C0701 4.7µF 50V`
- **Pin 2 (`GND`)**: 共通 GND（`N_C0702` GND と最短接続）
- **Pin 3 (`EN`)**: **意図的 N.C.（ネイティブ緑 `×`）** — 7V 絶対最大・内部 300 nA プルアップのため `VIN` 接続厳禁（TI SBVS186G §7.4）
- **Pin 4 (`NC`)**: 意図的 N.C.（ネイティブ緑 `×`）
- **Pin 5 (`OUT`)**: `3V3` ＋ `N_C0702 4.7µF 50V`（実効 `~3.06 µF >> 1.5 µF` 安定下限）

## 3. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **3D 実厚 (`WARN-01`)**: `N_C0701`/`N_C0702` 実厚最大 `1.90 mm`、`U0701` 最大 `1.45 mm` を筐体基準とする。
- **Phase 3 確認**: `3V3` 累計容量 `<= 47 µF` 確認。`3V3` 実用連続負荷上限 `<= 50 mA`（実負荷 `~6–10 mA`）。
- **PCB/PCBA**: `U0701.3 (EN)` 完全孤立（テストパッド禁止）。`TPS709A/B` 代替厳禁（正品 Marking `SDG`）。`NT0701` 橋接銅同期＆発注備考明記。
