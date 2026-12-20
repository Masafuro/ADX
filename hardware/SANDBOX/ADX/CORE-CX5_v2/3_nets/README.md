<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3（`3_nets/`）サマリー — ADX CORE-CX5 v2

- **ステータス**: **`REVIEW_READY`**（`3_nets/approval.md` 承認待ち）
- **EasyEDA 統合プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`
- **回路規模**: **11 親頁 / 34 実部品 / 7 `NT*`（4 種 Reducer Pad）/ 40 ネット / 158 ピン**
- **BOM**: [`final_bom.csv`](final_bom.csv)（20 行 / 34 点 / **`NT*` リーク 0 件** / SHA-256 先頭 16: `067f0af6ed29166c`）

## 検証結果

- **統合 SCH DRC**（[`integrated/sch_drc_report.json`](integrated/sch_drc_report.json)）: **`strictPass: true` / 0 件**
- **統合 Netlist 照合**（[`integrated/sch_netlist_verify.json`](integrated/sch_netlist_verify.json)）: **`40 / 40` ネット `errors = 0`**
- **`One Net, One Rule` パッド幅全数監査**（[`pad_width_audit.json`](pad_width_audit.json)）: **`PASS`（40 ネット / 158 ピン / `blockers = 0`、`min`・`default` 両方クリア、Constraint Region 0）**
- **R9 ハッシュ鮮度**: `project_ref.json` / `net_inventory.json` / `net_rules.json` **全 3 件 `[FRESH]`**

## NetClass 一覧（9 クラス / 40 ネット — 例外ゼロ）

| NetClass | `min` / `default` (mm) | ビア (OD/Drill) | 主なネット |
| :--- | :---: | :---: | :--- |
| `GND` | `0.25 / 0.40` (ベタ) | `0.60 / 0.30` | `GND` |
| `POWER_2A` | **`1.20 / 1.20`** | `0.70 / 0.35` | `USB_POW_VBUS`, `VBUS` |
| `POWER_1A_PIN` | **`0.70 / 0.70`** | `0.60 / 0.30` | `USB_POW_VBUS_PINA`, `USB_POW_VBUS_PINB` |
| `POWER_IC_PIN` | **`0.40 / 0.40`** | `0.60 / 0.30` | `USB_POW_VBUS_IN_IC`, `VBUS_OUT_IC`, `VBUS_LDO_IN` |
| `POWER_LOGIC` | **`0.40 / 0.40`** | `0.60 / 0.30` | `3V3` |
| `MCU_VDD_FINE` | **`0.20 / 0.20`** | `0.60 / 0.30` | `3V3_MCU` |
| `USB_DIFF` | **`0.20 / 0.20`** | `0.60 / 0.30` | `USB_DP`, `USB_DN` |
| `COPLANAR_SIG` | **`0.20 / 0.20`** | `0.60 / 0.30` | `ADX_P01_AIN`, `ADX_P02_EXTCLK` |
| `STD_SIG` | **`0.20 / 0.20`** | `0.60 / 0.30` | 残り 26 信号（バス `P03`–`P11`・LED・CC・SW・SDI・`USB_COM_VBUS`） |
