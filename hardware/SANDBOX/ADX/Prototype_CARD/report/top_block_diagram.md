<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD 自動生成トップブロック図（14 親部品 ＋ 8 `NT*` ＋ 26 頁間 NetPort）

全 14 頁の `2_pages/S*/sheet.json` から機械生成した全体結線マップ。

```mermaid
flowchart LR
    S01["S01: BUS_IDC20P"]
    S02["S02: BUS_BREAKOUT_40P\n[NT0201(150_025)]"]
    S03["S03: LDO_TPS70933\n[NT0301(150_040)]"]
    S04["S04: PWR_RAIL_3V3"]
    S01 <-->|"25 bus pins (P01..P11)"| S02
```
