<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 自動生成トップブロック図（14 親部品 ＋ 8 `NT*` ＋ 26 頁間 NetPort）

全 14 頁の `2_pages/S*/sheet.json` から機械生成した全体結線マップ。

```mermaid
flowchart LR
    S01["S01: EFUSE_TPS259470\n[NT0103(150_025), N_NT0101(150_030), N_NT0102(150_030)]"]
    S02["S02: USB_CH342K"]
    S03["S03: USB_COM_16P"]
    S04["S04: USB_COM_ESD"]
    S05["S05: USB_COM_DET"]
    S06["S06: USB_POW_6P\n[N_NT0601(150_070), N_NT0602(150_070)]"]
    S07["S07: LDO_TPS70933\n[NT0701(150_040)]"]
    S08["S08: SENSE_TP181A2\n[K_NT0801(150_020), K_NT0802(150_020), N_NT0803(040_020), NT0804(150_025)]"]
    S09["S09: MCU_ATTINY1616\n[N_NT0901(040_020)]"]
    S10["S10: BUS_IDC20P"]
    S11["S11: LED_SYS\n[NT1102(150_025), NT1101(150_025)]"]
    S12["S12: LED_DRV_Q501"]
    S13["S13: LED_MCU\n[NT1301(150_025)]"]
    S14["S14: LED_DRV_Q502"]
    S01 -->|"VBUS_EFUSE"| S08
    S01 -->|"EFUSE_FLT_N"| S11
    S02 <-->|"USB_COM_DN / USB_COM_DP"| S03
    S02 <-->|"USB_COM_DN / USB_COM_DP"| S04
    S02 -->|"MCU_USB_RX"| S09
    S02 <-->|"MCU_UPDI"| S09
    S03 -->|"USB_COM_VBUS"| S02
    S03 -->|"USB_COM_VBUS"| S04
    S03 -->|"USB_COM_VBUS"| S05
    S05 -->|"USB_COM_DET"| S09
    S05 -->|"USB_COM_DET"| S12
    S06 -->|"USB_POW_VBUS"| S01
    S06 -->|"USB_POW_VBUS"| S11
    S08 -->|"VBUS_ISENSE / VBUS_VSENSE"| S09
    S09 -->|"MCU_USB_TX"| S02
    S09 <-->|"11 bus pins (P01..P11)"| S10
    S09 -->|"MCU_LED_PWM"| S14
    S11 -->|"LED_SYS_B_K"| S12
    S13 -->|"LED_MCU_K"| S14
```
