<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD 自動生成トップブロック図（16 親部品 ＋ 4 `NT*` ＋ 25 頁間 NetPort）

全 16 頁の `2_pages/S*/sheet.json` から機械生成した全体結線マップ。

```mermaid
flowchart LR
    S01["S01: BUS_IDC20P"]
    S02["S02: BUCK_TPS54202\n[NT0201(150_040)]"]
    S03["S03: ETH_W5500\n[N_NT0302(040_020), N_NT0301(040_020)]"]
    S04["S04: XTAL_25MHZ"]
    S05["S05: RJ45_HR911105A"]
    S06["S06: LVL_SN74LVC1T45"]
    S07["S07: LED1_TOP"]
    S08["S08: LED2_MID"]
    S09["S09: LED3_BTM"]
    S10["S10: BUZZER_MLT8530"]
    S11["S11: DRV_BUZZER"]
    S12["S12: IO_EXT_SW"]
    S13["S13: BMC_PHOTOMOS"]
    S14["S14: DRV_BMC"]
    S15["S15: IO_BMC_OUT"]
    S16["S16: LDO_LED5V\n[NT1601(150_040)]"]
    S01 -->|"ADX_P05_W5500_RST / ADX_P08_W5500_CS / ADX_P09_SPI_MOSI / ADX_P11_SPI_SCK"| S03
    S01 -->|"ADX_P03_LED_DATA"| S06
    S01 -->|"ADX_P02_BUZZER"| S11
    S01 -->|"ADX_P04_BMC_CTRL"| S14
    S03 -->|"ADX_P10_SPI_MISO"| S01
    S03 <-->|"W5500_XI / W5500_XO"| S04
    S03 -->|"ETH_TXN / ETH_TXP / W5500_ACTLED / W5500_LINKLED"| S05
    S05 -->|"ETH_RXN / ETH_RXP"| S03
    S06 -->|"LED_DIN_5V"| S07
    S07 -->|"LED1_TO_LED2"| S08
    S08 -->|"LED2_TO_LED3"| S09
    S10 -->|"BUZZER_N"| S11
    S12 -->|"ADX_P01_EXT_SW"| S01
    S13 -->|"BMC_LED_K"| S14
    S13 -->|"BMC_ISO_A / BMC_ISO_B"| S15
    S16 -->|"VBUS_LED"| S06
    S16 -->|"VBUS_LED"| S07
    S16 -->|"VBUS_LED"| S08
    S16 -->|"VBUS_LED"| S09
```
