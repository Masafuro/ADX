<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 5（`5_route/`）厳密 Net Ranking（`#01 → #71`）＆ 4 層配線指針

- **対象プロジェクト**: `Sandbox_VERSO2_INTEGRATED`（`64.0 × 110.0 mm`・4 層 `JLC04161H-7628`）
- **4 層スタック配線方針（厳守）**:
  - **`L1 Top (ID=1)`**: 最重要ネット（`XTAL_12M`, `USB_DIFF_HOST/ISO`, `ANA_HV_60V`, `MCU_VREG_LX`）および SMD 局所配線
  - **`L2 Inner1 (ID=15)`**: **連続ソリッド GND 基準プレーン聖域（信号配線 `0` 本厳守）**
  - **`L3 Inner2 (ID=16)`**: 電源幹線および水平（X 優先）幹線
  - **`L4 Bottom (ID=2)`**: 垂直（Y 優先）幹線・制御配線
- **不変条件**: 絶縁バリア（`Y = 22.0 .. 28.0 mm`、`PS0501` ノッチ `Y = 24.85 .. 25.15 mm`）銅箔侵入 **`0`**・Constraint Region **`0`**・全ビア `>= 0.30 mm`・全 3 点 `NT*` 橋接同期。

## バッチ構成サマリー

| Batch | Rank 範囲 | ネット数 | 主対象 NetClass |
| :--- | :-: | :-: | :--- |
| **`B1_CRITICAL`** | `#01 .. #15` | **15** | XTAL_12M (3), USB_DIFF_HOST/ISO (4対=8), ANA_HV_60V (4) |
| **`B2_ANALOG`** | `#16 .. #27` | **12** | ANA_HI_Z (12本: 24-bit ADC 入力, V_DIV, V_CLAMP, 抵抗レンジ) |
| **`B3_DIGITAL`** | `#28 .. #58` | **31** | PWR_VBUS_HOST (1), SPI_ADC (7), STD_SIG_HOST (5), STD_SIG_ISO (18) — QFN-60 信号ファンアウト優先 |
| **`B4_POWER`** | `#59 .. #71` | **13** | PWR_MCU_FIN (5), PWR_5V_HOST (3), PWR_5V_ISO (2), PWR_3V3_ANA (2), PWR_3V3_DIG (1) — L3 電源幹線 |

## 全 71 非 GND ネット厳密序列（同率なし `#01 → #71`）

| Rank | Batch | Net | Domain | NetClass | Pins | MST (mm) | Width Min/Def (mm) | Clr (mm) |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: |
| `#01` | `B1_CRITICAL` | `XTAL_XIN` | `ISO_MEAS` | `XTAL_12M` | 3 | 5.1 | `0.20/0.22` | `0.30` |
| `#02` | `B1_CRITICAL` | `XTAL_XOUT` | `ISO_MEAS` | `XTAL_12M` | 2 | 4.8 | `0.20/0.22` | `0.30` |
| `#03` | `B1_CRITICAL` | `XTAL_XOUT_RAW` | `ISO_MEAS` | `XTAL_12M` | 3 | 4.2 | `0.20/0.22` | `0.30` |
| `#04` | `B1_CRITICAL` | `USB_OTG_DP` | `HOST_OTG` | `USB_DIFF_HOST` | 5 | 10.4 | `0.20/0.22` | `0.25` |
| `#05` | `B1_CRITICAL` | `USB_OTG_DM` | `HOST_OTG` | `USB_DIFF_HOST` | 5 | 9.3 | `0.20/0.22` | `0.25` |
| `#06` | `B1_CRITICAL` | `USB_UDP_ISO` | `HOST_OTG` | `USB_DIFF_HOST` | 2 | 2.7 | `0.20/0.22` | `0.25` |
| `#07` | `B1_CRITICAL` | `USB_UDM_ISO` | `HOST_OTG` | `USB_DIFF_HOST` | 2 | 2.8 | `0.20/0.22` | `0.25` |
| `#08` | `B1_CRITICAL` | `USB_DDP_ISO` | `ISO_MEAS` | `USB_DIFF_ISO` | 2 | 3.4 | `0.20/0.22` | `0.25` |
| `#09` | `B1_CRITICAL` | `USB_DDM_ISO` | `ISO_MEAS` | `USB_DIFF_ISO` | 2 | 3.3 | `0.20/0.22` | `0.25` |
| `#10` | `B1_CRITICAL` | `USB_ISO_DP` | `ISO_MEAS` | `USB_DIFF_ISO` | 2 | 10.2 | `0.20/0.22` | `0.25` |
| `#11` | `B1_CRITICAL` | `USB_ISO_DM` | `ISO_MEAS` | `USB_DIFF_ISO` | 2 | 9.9 | `0.20/0.22` | `0.25` |
| `#12` | `B1_CRITICAL` | `J1_V_OHM` | `ISO_MEAS` | `ANA_HV_60V` | 4 | 26.0 | `0.25/0.35` | `0.50` |
| `#13` | `B1_CRITICAL` | `VDIV_HV_MID` | `ISO_MEAS` | `ANA_HV_60V` | 2 | 4.5 | `0.25/0.35` | `0.50` |
| `#14` | `B1_CRITICAL` | `OHM_PROT_MID` | `ISO_MEAS` | `ANA_HV_60V` | 2 | 7.4 | `0.25/0.35` | `0.50` |
| `#15` | `B1_CRITICAL` | `OHM_SW_HV` | `ISO_MEAS` | `ANA_HV_60V` | 2 | 4.8 | `0.25/0.35` | `0.50` |
| `#16` | `B2_ANALOG` | `ADC_AIN0P` | `ISO_MEAS` | `ANA_HI_Z` | 3 | 7.3 | `0.18/0.25` | `0.40` |
| `#17` | `B2_ANALOG` | `ADC_AIN0N` | `ISO_MEAS` | `ANA_HI_Z` | 3 | 8.6 | `0.18/0.25` | `0.40` |
| `#18` | `B2_ANALOG` | `ADC_AIN1P` | `ISO_MEAS` | `ANA_HI_Z` | 4 | 12.0 | `0.18/0.25` | `0.40` |
| `#19` | `B2_ANALOG` | `ADC_AIN2P` | `ISO_MEAS` | `ANA_HI_Z` | 4 | 13.2 | `0.18/0.25` | `0.40` |
| `#20` | `B2_ANALOG` | `V_DIV` | `ISO_MEAS` | `ANA_HI_Z` | 7 | 23.2 | `0.18/0.25` | `0.40` |
| `#21` | `B2_ANALOG` | `V_CLAMP` | `ISO_MEAS` | `ANA_HI_Z` | 6 | 24.3 | `0.18/0.25` | `0.40` |
| `#22` | `B2_ANALOG` | `V_CLAMP_PROT` | `ISO_MEAS` | `ANA_HI_Z` | 2 | 5.2 | `0.18/0.25` | `0.40` |
| `#23` | `B2_ANALOG` | `V_CLAMP_BUF` | `ISO_MEAS` | `ANA_HI_Z` | 3 | 9.5 | `0.18/0.25` | `0.40` |
| `#24` | `B2_ANALOG` | `OHM_SW_LO` | `ISO_MEAS` | `ANA_HI_Z` | 2 | 6.0 | `0.18/0.25` | `0.40` |
| `#25` | `B2_ANALOG` | `OHM_SW_HI` | `ISO_MEAS` | `ANA_HI_Z` | 2 | 7.0 | `0.18/0.25` | `0.40` |
| `#26` | `B2_ANALOG` | `V_EX_DIV` | `ISO_MEAS` | `ANA_HI_Z` | 4 | 5.6 | `0.18/0.25` | `0.40` |
| `#27` | `B2_ANALOG` | `ADC_CAP_1V8` | `ISO_MEAS` | `ANA_HI_Z` | 2 | 3.6 | `0.18/0.25` | `0.40` |
| `#28` | `B3_DIGITAL` | `USB_VBUS_PIN` | `HOST_OTG` | `PWR_VBUS_HOST` | 5 | 8.7 | `0.25/0.30` | `0.20` |
| `#29` | `B3_DIGITAL` | `ADC_CS_N` | `ISO_MEAS` | `SPI_ADC` | 3 | 20.6 | `0.18/0.20` | `0.20` |
| `#30` | `B3_DIGITAL` | `ADC_MISO` | `ISO_MEAS` | `SPI_ADC` | 2 | 20.6 | `0.18/0.20` | `0.20` |
| `#31` | `B3_DIGITAL` | `ADC_RST_N` | `ISO_MEAS` | `SPI_ADC` | 3 | 17.8 | `0.18/0.20` | `0.20` |
| `#32` | `B3_DIGITAL` | `ADC_DRDY_N` | `ISO_MEAS` | `SPI_ADC` | 2 | 18.1 | `0.18/0.20` | `0.20` |
| `#33` | `B3_DIGITAL` | `ADC_CLKIN` | `ISO_MEAS` | `SPI_ADC` | 2 | 18.8 | `0.18/0.20` | `0.20` |
| `#34` | `B3_DIGITAL` | `ADC_MOSI` | `ISO_MEAS` | `SPI_ADC` | 2 | 19.5 | `0.18/0.20` | `0.20` |
| `#35` | `B3_DIGITAL` | `ADC_SCK` | `ISO_MEAS` | `SPI_ADC` | 2 | 19.8 | `0.18/0.20` | `0.20` |
| `#36` | `B3_DIGITAL` | `OTG_EFUSE_EN` | `HOST_OTG` | `STD_SIG_HOST` | 2 | 2.2 | `0.18/0.20` | `0.18` |
| `#37` | `B3_DIGITAL` | `OTG_EFUSE_ILIM` | `HOST_OTG` | `STD_SIG_HOST` | 2 | 2.5 | `0.18/0.20` | `0.18` |
| `#38` | `B3_DIGITAL` | `OTG_EFUSE_FAULT` | `HOST_OTG` | `STD_SIG_HOST` | 2 | 4.4 | `0.18/0.20` | `0.18` |
| `#39` | `B3_DIGITAL` | `USB_CC2` | `HOST_OTG` | `STD_SIG_HOST` | 2 | 5.0 | `0.18/0.20` | `0.18` |
| `#40` | `B3_DIGITAL` | `USB_CC1` | `HOST_OTG` | `STD_SIG_HOST` | 2 | 7.0 | `0.18/0.20` | `0.18` |
| `#41` | `B3_DIGITAL` | `BUZZ_N` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 6.8 | `0.18/0.20` | `0.18` |
| `#42` | `B3_DIGITAL` | `BUZZ_P` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 7.5 | `0.18/0.20` | `0.18` |
| `#43` | `B3_DIGITAL` | `OHM_RANGE_HI` | `ISO_MEAS` | `STD_SIG_ISO` | 3 | 39.4 | `0.18/0.20` | `0.18` |
| `#44` | `B3_DIGITAL` | `OHM_EN` | `ISO_MEAS` | `STD_SIG_ISO` | 3 | 22.5 | `0.18/0.20` | `0.18` |
| `#45` | `B3_DIGITAL` | `SWD_DIO` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 13.2 | `0.18/0.20` | `0.18` |
| `#46` | `B3_DIGITAL` | `MCU_RUN` | `ISO_MEAS` | `STD_SIG_ISO` | 3 | 12.1 | `0.18/0.20` | `0.18` |
| `#47` | `B3_DIGITAL` | `SWD_CLK` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 15.9 | `0.18/0.20` | `0.18` |
| `#48` | `B3_DIGITAL` | `BOOTSEL_SW` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 4.3 | `0.18/0.20` | `0.18` |
| `#49` | `B3_DIGITAL` | `LED_ALERT` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 4.5 | `0.18/0.20` | `0.18` |
| `#50` | `B3_DIGITAL` | `DBG_RX` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 6.4 | `0.18/0.20` | `0.18` |
| `#51` | `B3_DIGITAL` | `LED_STAT` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 6.9 | `0.18/0.20` | `0.18` |
| `#52` | `B3_DIGITAL` | `DBG_TX` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 6.9 | `0.18/0.20` | `0.18` |
| `#53` | `B3_DIGITAL` | `LED_ALERT_A` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 7.3 | `0.18/0.20` | `0.18` |
| `#54` | `B3_DIGITAL` | `QSPI_SS_N` | `ISO_MEAS` | `STD_SIG_ISO` | 3 | 7.8 | `0.18/0.20` | `0.18` |
| `#55` | `B3_DIGITAL` | `BUZZ_DRV_P` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 9.6 | `0.18/0.20` | `0.18` |
| `#56` | `B3_DIGITAL` | `LED_STAT_A` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 9.8 | `0.18/0.20` | `0.18` |
| `#57` | `B3_DIGITAL` | `BUZZ_DRV_N` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 10.7 | `0.18/0.20` | `0.18` |
| `#58` | `B3_DIGITAL` | `OHM_LED_A` | `ISO_MEAS` | `STD_SIG_ISO` | 2 | 14.7 | `0.18/0.20` | `0.18` |
| `#59` | `B4_POWER` | `MCU_VREG_LX` | `ISO_MEAS` | `PWR_MCU_FIN` | 2 | 3.1 | `0.18/0.20` | `0.15` |
| `#60` | `B4_POWER` | `MCU_VREG_VIN` | `ISO_MEAS` | `PWR_MCU_FIN` | 4 | 15.4 | `0.18/0.20` | `0.15` |
| `#61` | `B4_POWER` | `MCU_DVDD_1V1` | `ISO_MEAS` | `PWR_MCU_FIN` | 9 | 34.4 | `0.18/0.20` | `0.15` |
| `#62` | `B4_POWER` | `MCU_VREG_AVDD` | `ISO_MEAS` | `PWR_MCU_FIN` | 3 | 6.4 | `0.18/0.20` | `0.15` |
| `#63` | `B4_POWER` | `MCU_IOVDD` | `ISO_MEAS` | `PWR_MCU_FIN` | 19 | 44.1 | `0.18/0.20` | `0.15` |
| `#64` | `B4_POWER` | `5V_OTG_RAW` | `HOST_OTG` | `PWR_5V_HOST` | 6 | 18.0 | `0.45/0.50` | `0.25` |
| `#65` | `B4_POWER` | `5V_OTG_LIM` | `HOST_OTG` | `PWR_5V_HOST` | 9 | 28.5 | `0.45/0.50` | `0.25` |
| `#66` | `B4_POWER` | `USB_ISO_VDD1` | `HOST_OTG` | `PWR_5V_HOST` | 5 | 11.7 | `0.45/0.50` | `0.25` |
| `#67` | `B4_POWER` | `5V_ISO` | `ISO_MEAS` | `PWR_5V_ISO` | 6 | 70.9 | `0.45/0.50` | `0.25` |
| `#68` | `B4_POWER` | `5V_ISO_FILT` | `ISO_MEAS` | `PWR_5V_ISO` | 8 | 25.3 | `0.45/0.50` | `0.25` |
| `#69` | `B4_POWER` | `3V3_ANA` | `ISO_MEAS` | `PWR_3V3_ANA` | 14 | 80.8 | `0.30/0.35` | `0.25` |
| `#70` | `B4_POWER` | `V_EX` | `ISO_MEAS` | `PWR_3V3_ANA` | 5 | 34.7 | `0.30/0.35` | `0.25` |
| `#71` | `B4_POWER` | `3V3_DIG` | `ISO_MEAS` | `PWR_3V3_DIG` | 17 | 66.6 | `0.35/0.40` | `0.20` |
