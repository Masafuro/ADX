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
| **S01** | [`S01_EFUSE_TPS259470`](../2_pages/S01_EFUSE_TPS259470/README.md) ([PNG](../2_pages/S01_EFUSE_TPS259470/schematic.png)) | `U101` TPS259470ARPWR | 10 | NT101(150_025), NT105(150_030), NT106(150_030) | strictPass (0/0) | OK (9/9) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S01_EFUSE_TPS259470/audit.md) | `$0.9893` | `8c67ca66` |
| **S02** | [`S02_USB_CH342K`](../2_pages/S02_USB_CH342K/README.md) ([PNG](../2_pages/S02_USB_CH342K/schematic.png)) | `U402` CH342K | 5 | — | E:0 / W:4 | OK (10/10) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S02_USB_CH342K/audit.md) | `$1.0450` | `1cc20330` |
| **S03** | [`S03_USB_COM_16P`](../2_pages/S03_USB_COM_16P/README.md) ([PNG](../2_pages/S03_USB_COM_16P/schematic.png)) | `J401` UC09-0B16F00P11 | 3 | — | strictPass (0/0) | OK (6/6) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S03_USB_COM_16P/audit.md) | `$0.0483` | `d7d6a462` |
| **S04** | [`S04_USB_COM_ESD`](../2_pages/S04_USB_COM_ESD/README.md) ([PNG](../2_pages/S04_USB_COM_ESD/schematic.png)) | `U401` USBLC6-2SC6 | 2 | — | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S04_USB_COM_ESD/audit.md) | `$0.0406` | `d0714a5f` |
| **S05** | [`S05_USB_COM_DET`](../2_pages/S05_USB_COM_DET/README.md) ([PNG](../2_pages/S05_USB_COM_DET/schematic.png)) | `U404` SN74LVC1G17DBVR(UMW) | 4 | — | E:0 / W:2 | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S05_USB_COM_DET/audit.md) | `$0.0435` | `7ec007a2` |
| **S06** | [`S06_USB_POW_6P`](../2_pages/S06_USB_POW_6P/README.md) ([PNG](../2_pages/S06_USB_POW_6P/schematic.png)) | `J101` HH 6P TYPE-C (Y026X) | 5 | NT103(150_070), NT104(150_070) | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:3)](../2_pages/S06_USB_POW_6P/audit.md) | `$0.1101` | `6fbd818e` |
| **S07** | [`S07_LDO_TPS70933`](../2_pages/S07_LDO_TPS70933/README.md) ([PNG](../2_pages/S07_LDO_TPS70933/schematic.png)) | `U102` TPS70933DBVR | 4 | NT102(150_040) | strictPass (0/0) | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S07_LDO_TPS70933/audit.md) | `$0.3459` | `bb940db5` |
| **S08** | [`S08_SENSE_TP181A2`](../2_pages/S08_SENSE_TP181A2/README.md) ([PNG](../2_pages/S08_SENSE_TP181A2/schematic.png)) | `U201` TP181A2-CR | 6 | NT201(150_020), NT202(150_020), NT204(040_020), NT203(150_025) | E:0 / W:1 | OK (10/10) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S08_SENSE_TP181A2/audit.md) | `$0.2652` | `950adb8d` |
| **S09** | [`S09_MCU_ATTINY1616`](../2_pages/S09_MCU_ATTINY1616/README.md) ([PNG](../2_pages/S09_MCU_ATTINY1616/schematic.png)) | `U301` ATTINY1616-MNR | 7 | NT301(040_020) | E:0 / W:15 | OK (22/22) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S09_MCU_ATTINY1616/audit.md) | `$0.7791` | `b3801f66` |
| **S10** | [`S10_BUS_IDC20P`](../2_pages/S10_BUS_IDC20P/README.md) ([PNG](../2_pages/S10_BUS_IDC20P/schematic.png)) | `CN301` 2.54-2*10PStraight Header | 1 | — | E:0 / W:11 | OK (13/13) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S10_BUS_IDC20P/audit.md) | `$0.2981` | `064386a1` |
| **S11** | [`S11_LED_SYS`](../2_pages/S11_LED_SYS/README.md) ([PNG](../2_pages/S11_LED_SYS/schematic.png)) | `LED501` HVRTB-3433EPX | 6 | NT502(150_025), NT501(150_025) | E:0 / W:4 | OK (11/11) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:2)](../2_pages/S11_LED_SYS/audit.md) | `$0.2582` | `347e5120` |
| **S12** | [`S12_LED_DRV_Q501`](../2_pages/S12_LED_DRV_Q501/README.md) ([PNG](../2_pages/S12_LED_DRV_Q501/schematic.png)) | `Q501` AO3400A | 2 | — | E:0 / W:1 | OK (3/3) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S12_LED_DRV_Q501/audit.md) | `$0.0640` | `a5d9f56e` |
| **S13** | [`S13_LED_MCU`](../2_pages/S13_LED_MCU/README.md) ([PNG](../2_pages/S13_LED_MCU/schematic.png)) | `LED502` HVRTB-3433EPX | 3 | NT503(150_025) | E:0 / W:1 | OK (5/5) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S13_LED_MCU/audit.md) | `$0.2519` | `6f132726` |
| **S14** | [`S14_LED_DRV_Q502`](../2_pages/S14_LED_DRV_Q502/README.md) ([PNG](../2_pages/S14_LED_DRV_Q502/schematic.png)) | `Q502` AO3400A | 2 | — | E:0 / W:3 | OK (4/4) | 0 (OK) | [`PASS WITH NOTES` (F:0/W:1)](../2_pages/S14_LED_DRV_Q502/audit.md) | `$0.0629` | `9fbc152f` |
