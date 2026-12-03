<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD G2 全 16 頁 バッチ人間検収パッケージ

- **トップブロック図**: [top_block_diagram.md](top_block_diagram.md)
- **集計**: 全 **16 頁** / 実部品 **78 点** / `NT*` Reducer Pad **4 点**（BOM 混入 `0`） / 意図的 NC **22 ピン** / 100 枚時パーツ原価計 **`$6.1112`**

## 全 16 頁ダッシュボード

| Page | フォルダ / 回路図 PNG | 親部品 | 実部品 | `NT*` | DRC | Netlist | BOM `NT*` | 独立監査 | 100pc 単価 | SHA8 |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | --: | :-: |
| **S01** | [`S01_BUS_IDC20P`](../2_pages/S01_BUS_IDC20P/README.md) ([PNG](../2_pages/S01_BUS_IDC20P/schematic.png)) | `CN0101` 2.54-2*10PStraight Header | 3 | — | E:0 / W:9 | OK (11/11) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S01_BUS_IDC20P/audit.md) | `$0.3543` | `ac0d3ead` |
| **S02** | [`S02_BUCK_TPS54202`](../2_pages/S02_BUCK_TPS54202/README.md) ([PNG](../2_pages/S02_BUCK_TPS54202/schematic.png)) | `U0201` TPS54202DDCR | 11 | NT0201(150_040) | E:0 / W:1 | OK (7/7) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S02_BUCK_TPS54202/audit.md) | `$0.4335` | `804cd114` |
| **S03** | [`S03_ETH_W5500`](../2_pages/S03_ETH_W5500/README.md) ([PNG](../2_pages/S03_ETH_W5500/schematic.png)) | `U0301` W5500 | 15 | N_NT0302(040_020), N_NT0301(040_020) | E:0 / W:11 | OK (22/22) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S03_ETH_W5500/audit.md) | `$2.0035` | `a22a6fe0` |
| **S04** | [`S04_XTAL_25MHZ`](../2_pages/S04_XTAL_25MHZ/README.md) ([PNG](../2_pages/S04_XTAL_25MHZ/schematic.png)) | `Y0401` X322525MOB4SI | 5 | — | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S04_XTAL_25MHZ/audit.md) | `$0.1075` | `12ff2d55` |
| **S05** | [`S05_RJ45_HR911105A`](../2_pages/S05_RJ45_HR911105A/README.md) ([PNG](../2_pages/S05_RJ45_HR911105A/schematic.png)) | `J0501` HR911105A | 10 | — | E:0 / W:2 | OK (13/13) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S05_RJ45_HR911105A/audit.md) | `$1.0556` | `31932075` |
| **S06** | [`S06_LVL_SN74LVC1T45`](../2_pages/S06_LVL_SN74LVC1T45/README.md) ([PNG](../2_pages/S06_LVL_SN74LVC1T45/schematic.png)) | `U0601` SN74LVC1T45DBVR | 7 | — | E:0 / W:1 | OK (6/6) | 0 (OK) | [`PASS` (F:0/W:0)](../2_pages/S06_LVL_SN74LVC1T45/audit.md) | `$0.1111` | `4bd9c73f` |
| **S07** | [`S07_LED1_TOP`](../2_pages/S07_LED1_TOP/README.md) ([PNG](../2_pages/S07_LED1_TOP/schematic.png)) | `LED0701` XL-5050RGBC-2812B | 2 | — | E:0 / W:2 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:4)](../2_pages/S07_LED1_TOP/audit.md) | `$0.0483` | `a272e67f` |
| **S08** | [`S08_LED2_MID`](../2_pages/S08_LED2_MID/README.md) ([PNG](../2_pages/S08_LED2_MID/schematic.png)) | `LED0801` XL-5050RGBC-2812B | 2 | — | E:0 / W:2 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:4)](../2_pages/S08_LED2_MID/audit.md) | `$0.0483` | `d4150698` |
| **S09** | [`S09_LED3_BTM`](../2_pages/S09_LED3_BTM/README.md) ([PNG](../2_pages/S09_LED3_BTM/schematic.png)) | `LED0901` XL-5050RGBC-2812B | 2 | — | E:0 / W:1 | OK (3/3) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:4)](../2_pages/S09_LED3_BTM/audit.md) | `$0.0483` | `8093a41c` |
| **S10** | [`S10_BUZZER_MLT8530`](../2_pages/S10_BUZZER_MLT8530/README.md) ([PNG](../2_pages/S10_BUZZER_MLT8530/schematic.png)) | `BZ1001` MLT-8530 | 3 | — | E:0 / W:1 | OK (3/3) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S10_BUZZER_MLT8530/audit.md) | `$0.2700` | `a6732026` |
| **S11** | [`S11_DRV_BUZZER`](../2_pages/S11_DRV_BUZZER/README.md) ([PNG](../2_pages/S11_DRV_BUZZER/schematic.png)) | `Q1101` AO3400A | 3 | — | E:0 / W:1 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S11_DRV_BUZZER/audit.md) | `$0.0647` | `46b19c58` |
| **S12** | [`S12_IO_EXT_SW`](../2_pages/S12_IO_EXT_SW/README.md) ([PNG](../2_pages/S12_IO_EXT_SW/schematic.png)) | `J1201` DB142R-5.08-2P-GN | 5 | — | E:0 / W:1 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S12_IO_EXT_SW/audit.md) | `$0.3486` | `8fec271c` |
| **S13** | [`S13_BMC_PHOTOMOS`](../2_pages/S13_BMC_PHOTOMOS/README.md) ([PNG](../2_pages/S13_BMC_PHOTOMOS/schematic.png)) | `U1301` KAQY212A | 2 | — | E:0 / W:4 | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S13_BMC_PHOTOMOS/audit.md) | `$0.5735` | `911d7786` |
| **S14** | [`S14_DRV_BMC`](../2_pages/S14_DRV_BMC/README.md) ([PNG](../2_pages/S14_DRV_BMC/schematic.png)) | `Q1401` AO3400A | 3 | — | E:0 / W:1 | OK (4/4) | 0 (OK) | [`PASS` (F:0/W:0)](../2_pages/S14_DRV_BMC/audit.md) | `$0.0647` | `77642283` |
| **S15** | [`S15_IO_BMC_OUT`](../2_pages/S15_IO_BMC_OUT/README.md) ([PNG](../2_pages/S15_IO_BMC_OUT/schematic.png)) | `J1501` DB142R-5.08-2P-GN | 2 | — | strictPass (0/0) | OK (2/2) | 0 (OK) | [`PASS` (F:0/W:0)](../2_pages/S15_IO_BMC_OUT/audit.md) | `$0.1672` | `7d91762f` |
| **S16** | [`S16_LDO_LED5V`](../2_pages/S16_LDO_LED5V/README.md) ([PNG](../2_pages/S16_LDO_LED5V/schematic.png)) | `U1601` TPS7B6950DBVR | 3 | NT1601(150_040) | E:0 / W:1 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S16_LDO_LED5V/audit.md) | `$0.4121` | `d5137df2` |
