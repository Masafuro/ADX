<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD Phase 2 全 14 頁 バッチ人間検収パッケージ

- **トップブロック図**: [top_block_diagram.md](top_block_diagram.md)
- **集計**: 全 **4 頁** / 実部品 **15 点** / `NT*` Reducer Pad **2 点**（BOM 混入 `0`） / 意図的 NC **2 ピン** / 100 枚時パーツ原価計 **`$0.9788`**

## 全 14 頁ダッシュボード

| Page | フォルダ / 回路図 PNG | 親部品 | 実部品 | `NT*` | DRC | Netlist | BOM `NT*` | 独立監査 | 100pc 単価 | SHA8 |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | --: | :-: |
| **S01** | [`S01_BUS_IDC20P`](../2_pages/S01_BUS_IDC20P/README.md) ([PNG](../2_pages/S01_BUS_IDC20P/schematic.png)) | `CN0101` 2.54-2*10PStraight Header | 1 | — | E:0 / W:11 | OK (13/13) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S01_BUS_IDC20P/audit.md) | `$0.2981` | `9beadc8b` |
| **S02** | [`S02_BUS_BREAKOUT_40P`](../2_pages/S02_BUS_BREAKOUT_40P/README.md) ([PNG](../2_pages/S02_BUS_BREAKOUT_40P/schematic.png)) | `J0201` 2.54mm 2*20PStraight Pin Header | 6 | NT0201(150_025) | strictPass (0/0) | OK (16/16) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S02_BUS_BREAKOUT_40P/audit.md) | `$0.1941` | `6ff4b4f5` |
| **S03** | [`S03_LDO_TPS70933`](../2_pages/S03_LDO_TPS70933/README.md) ([PNG](../2_pages/S03_LDO_TPS70933/schematic.png)) | `U0301` TPS70933DBVR | 5 | NT0301(150_040) | E:0 / W:2 | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S03_LDO_TPS70933/audit.md) | `$0.3278` | `8508ad77` |
| **S04** | [`S04_PWR_RAIL_3V3`](../2_pages/S04_PWR_RAIL_3V3/README.md) ([PNG](../2_pages/S04_PWR_RAIL_3V3/schematic.png)) | `J0401` A2541WV-2x5P | 3 | — | strictPass (0/0) | OK (3/3) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S04_PWR_RAIL_3V3/audit.md) | `$0.1588` | `7f18908b` |
