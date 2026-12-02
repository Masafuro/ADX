<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 Phase 2 全 14 頁 バッチ人間検収パッケージ

- **トップブロック図**: [top_block_diagram.md](top_block_diagram.md)
- **集計**: 全 **14 頁** / 実部品 **60 点** / `NT*` Reducer Pad **14 点**（BOM 混入 `0`） / 意図的 NC **8 ピン** / 100 枚時パーツ原価計 **`$4.6021`**

## 全 14 頁ダッシュボード

| Page | フォルダ / 回路図 PNG | 親部品 | 実部品 | `NT*` | DRC | Netlist | BOM `NT*` | 独立監査 | 100pc 単価 | SHA8 |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | --: | :-: |
| **S01** | [`S01_EFUSE_TPS259470`](../2_pages/S01_EFUSE_TPS259470/README.md) ([PNG](../2_pages/S01_EFUSE_TPS259470/schematic.png)) | `U0101` TPS259470ARPWR | 10 | NT0103(150_025), N_NT0101(150_030), N_NT0102(150_030) | strictPass (0/0) | OK (11/11) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S01_EFUSE_TPS259470/audit.md) | `$0.9893` | `fbc1dfba` |
| **S02** | [`S02_USB_CH342K`](../2_pages/S02_USB_CH342K/README.md) ([PNG](../2_pages/S02_USB_CH342K/schematic.png)) | `U0201` CH342K | 5 | — | strictPass (0/0) | OK (10/10) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S02_USB_CH342K/audit.md) | `$1.0450` | `70adc869` |
| **S03** | [`S03_USB_COM_16P`](../2_pages/S03_USB_COM_16P/README.md) ([PNG](../2_pages/S03_USB_COM_16P/schematic.png)) | `J0301` UC09-0B16F00P11 | 3 | — | strictPass (0/0) | OK (6/6) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S03_USB_COM_16P/audit.md) | `$0.0483` | `4fb45f90` |
| **S04** | [`S04_USB_COM_ESD`](../2_pages/S04_USB_COM_ESD/README.md) ([PNG](../2_pages/S04_USB_COM_ESD/schematic.png)) | `U0401` USBLC6-2SC6 | 2 | — | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S04_USB_COM_ESD/audit.md) | `$0.0406` | `62253ebb` |
| **S05** | [`S05_USB_COM_DET`](../2_pages/S05_USB_COM_DET/README.md) ([PNG](../2_pages/S05_USB_COM_DET/schematic.png)) | `U0501` SN74LVC1G17DBVR(UMW) | 4 | — | strictPass (0/0) | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S05_USB_COM_DET/audit.md) | `$0.0435` | `79903629` |
| **S06** | [`S06_USB_POW_6P`](../2_pages/S06_USB_POW_6P/README.md) ([PNG](../2_pages/S06_USB_POW_6P/schematic.png)) | `J0601` HH 6P TYPE-C (Y026X) | 5 | N_NT0601(150_070), N_NT0602(150_070) | strictPass (0/0) | OK (6/6) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:3)](../2_pages/S06_USB_POW_6P/audit.md) | `$0.1101` | `fd59089d` |
| **S07** | [`S07_LDO_TPS70933`](../2_pages/S07_LDO_TPS70933/README.md) ([PNG](../2_pages/S07_LDO_TPS70933/schematic.png)) | `U0701` TPS70933DBVR | 4 | NT0701(150_040) | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S07_LDO_TPS70933/audit.md) | `$0.3459` | `9682f863` |
| **S08** | [`S08_SENSE_TP181A2`](../2_pages/S08_SENSE_TP181A2/README.md) ([PNG](../2_pages/S08_SENSE_TP181A2/schematic.png)) | `U0801` TP181A2-CR | 6 | K_NT0801(150_020), K_NT0802(150_020), N_NT0803(040_020), NT0804(150_025) | strictPass (0/0) | OK (10/10) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S08_SENSE_TP181A2/audit.md) | `$0.2652` | `a6e533bf` |
| **S09** | [`S09_MCU_ATTINY1616`](../2_pages/S09_MCU_ATTINY1616/README.md) ([PNG](../2_pages/S09_MCU_ATTINY1616/schematic.png)) | `U0901` ATTINY1616-MNR | 7 | N_NT0901(040_020) | strictPass (0/0) | OK (22/22) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S09_MCU_ATTINY1616/audit.md) | `$0.7791` | `6eadcfd9` |
| **S10** | [`S10_BUS_IDC20P`](../2_pages/S10_BUS_IDC20P/README.md) ([PNG](../2_pages/S10_BUS_IDC20P/schematic.png)) | `CN1001` 2.54-2*10PStraight Header | 1 | — | strictPass (0/0) | OK (13/13) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S10_BUS_IDC20P/audit.md) | `$0.2981` | `f2b34c27` |
| **S11** | [`S11_LED_SYS`](../2_pages/S11_LED_SYS/README.md) ([PNG](../2_pages/S11_LED_SYS/schematic.png)) | `LED1101` HVRTB-3433EPX | 6 | NT1102(150_025), NT1101(150_025) | strictPass (0/0) | OK (11/11) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S11_LED_SYS/audit.md) | `$0.2582` | `72fd4c48` |
| **S12** | [`S12_LED_DRV_Q501`](../2_pages/S12_LED_DRV_Q501/README.md) ([PNG](../2_pages/S12_LED_DRV_Q501/schematic.png)) | `Q1201` AO3400A | 2 | — | strictPass (0/0) | OK (3/3) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S12_LED_DRV_Q501/audit.md) | `$0.0640` | `dc868f59` |
| **S13** | [`S13_LED_MCU`](../2_pages/S13_LED_MCU/README.md) ([PNG](../2_pages/S13_LED_MCU/schematic.png)) | `LED1301` HVRTB-3433EPX | 3 | NT1301(150_025) | strictPass (0/0) | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S13_LED_MCU/audit.md) | `$0.2519` | `8f4cf7cf` |
| **S14** | [`S14_LED_DRV_Q502`](../2_pages/S14_LED_DRV_Q502/README.md) ([PNG](../2_pages/S14_LED_DRV_Q502/schematic.png)) | `Q1401` AO3400A | 2 | — | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S14_LED_DRV_Q502/audit.md) | `$0.0629` | `e0bcffaa` |
