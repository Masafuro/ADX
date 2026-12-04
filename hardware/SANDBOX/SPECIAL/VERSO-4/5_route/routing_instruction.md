<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 5（`5_route/`）厳密 Net Ranking（`#01 → #214`）＆ 4 層配線指針

- **対象プロジェクト**: `Sandbox_VERSO4_INTEGRATED_87021`（`92.0 × 100.0 mm`・4 層 `JLC04161H-7628`）
- **4 層スタック配線方針（厳守）**:
  - **`L1 Top (ID=1)`**: 重要ネット（`SHUNT_4A`, `XTAL_12M`, `USB_DIFF_90R`, `KELVIN_SENSE`, `HV_60V_AFE`）および SMD 局所配線
  - **`L2 Inner1 (ID=15)`**: **連続ソリッド GND 基準プレーン聖域（信号配線 `0` 本厳守）**
  - **`L3 Inner2 (ID=16)`**: 電源幹線および水平（X 優先）高速バス幹線
  - **`L4 Bottom (ID=2)`**: 垂直（Y 優先）高速バス・制御幹線
- **不変条件**: 絶縁バリア（`Y = 15.5 .. 20.5 mm`）銅箔侵入 **`0`**・Constraint Region **`0`**・全ビア `>= 0.30 mm`・全 10 点 `NT*`/`K_NT*` 橋接同期。

## バッチ構成サマリー

| Batch | Rank 範囲 | ネット数 | 主対象 NetClass |
| :--- | :-: | :-: | :--- |
| **`B1_CRITICAL`** | `#001 .. #040` | **40** | SHUNT_4A, SHUNT_MID_4A, XTAL_12M, USB_DIFF_90R (6対), KELVIN_SENSE, HV_60V_AFE |
| **`B2_ANALOG`** | `#041 .. #073` | **33** | AFE_AWG_ANALOG (33本: CH1/CH2 AFE & 125MSPS AWG) |
| **`B3_POWER`** | `#074 .. #101` | **28** | POWER_FINE_MCU, POWER_OTG_IN, POWER_5V_TRUNK, POWER_ANA_3V3, POWER_ISO_BUS (28本) |
| **`B4_HS_BUS`** | `#102 .. #168` | **67** | HS_ADC_DAC_LA (67本: 35M ADC×2, 125M DAC, 100M 8ch LA, SPI1, DMM) |
| **`B5_CTRL`** | `#169 .. #214` | **46** | CTRL_RELAY_STD (46本: リレーコイル, 74HC595, SWD, BOOTSEL, ブザー) |

## 全 214 非 GND ネット厳密序列（同率なし `#01 → #214`）

| Rank | Batch | Net | Domain | NetClass | Pins | MST (mm) | Width Min/Def (mm) | Clr (mm) |
| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: |
| `#001` | `B1_CRITICAL` | `I_IN_RAW` | `ISO_MEAS` | `SHUNT_4A` | 2 | 8.7 | `1.00/2.00` | `0.30` |
| `#002` | `B1_CRITICAL` | `I_SHUNT_HI_P` | `ISO_MEAS` | `SHUNT_4A` | 3 | 9.2 | `1.00/2.00` | `0.30` |
| `#003` | `B1_CRITICAL` | `I_SHUNT_MID` | `ISO_MEAS` | `SHUNT_MID_4A` | 8 | 37.0 | `0.80/1.50` | `0.25` |
| `#004` | `B1_CRITICAL` | `XTAL_XIN` | `ISO_MEAS` | `XTAL_12M` | 3 | 7.4 | `0.20/0.22` | `0.30` |
| `#005` | `B1_CRITICAL` | `XTAL_XOUT` | `ISO_MEAS` | `XTAL_12M` | 2 | 7.4 | `0.20/0.22` | `0.30` |
| `#006` | `B1_CRITICAL` | `XTAL_OSC2` | `ISO_MEAS` | `XTAL_12M` | 3 | 5.4 | `0.20/0.22` | `0.30` |
| `#007` | `B1_CRITICAL` | `USB_OTG_DP_RAW` | `HOST_OTG` | `USB_DIFF_90R` | 3 | 8.8 | `0.20/0.22` | `0.25` |
| `#008` | `B1_CRITICAL` | `USB_OTG_DM_RAW` | `HOST_OTG` | `USB_DIFF_90R` | 3 | 11.1 | `0.20/0.22` | `0.25` |
| `#009` | `B1_CRITICAL` | `USB_OTG_DP` | `HOST_OTG` | `USB_DIFF_90R` | 2 | 2.9 | `0.20/0.22` | `0.25` |
| `#010` | `B1_CRITICAL` | `USB_OTG_DM` | `HOST_OTG` | `USB_DIFF_90R` | 2 | 4.5 | `0.20/0.22` | `0.25` |
| `#011` | `B1_CRITICAL` | `USB_ISO_UDP` | `HOST_OTG` | `USB_DIFF_90R` | 2 | 3.6 | `0.20/0.22` | `0.25` |
| `#012` | `B1_CRITICAL` | `USB_ISO_UDM` | `HOST_OTG` | `USB_DIFF_90R` | 2 | 2.8 | `0.20/0.22` | `0.25` |
| `#013` | `B1_CRITICAL` | `USB_ISO_DDP` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 2.9 | `0.20/0.22` | `0.25` |
| `#014` | `B1_CRITICAL` | `USB_ISO_DDM` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 3.1 | `0.20/0.22` | `0.25` |
| `#015` | `B1_CRITICAL` | `USB_ISO_DP` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 12.6 | `0.20/0.22` | `0.25` |
| `#016` | `B1_CRITICAL` | `USB_ISO_DM` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 18.6 | `0.20/0.22` | `0.25` |
| `#017` | `B1_CRITICAL` | `MCU_USB_DP` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 17.1 | `0.20/0.22` | `0.25` |
| `#018` | `B1_CRITICAL` | `MCU_USB_DM` | `ISO_MEAS` | `USB_DIFF_90R` | 2 | 12.0 | `0.20/0.22` | `0.25` |
| `#019` | `B1_CRITICAL` | `I_SENSE_HI_P` | `ISO_MEAS` | `KELVIN_SENSE` | 2 | 16.6 | `0.18/0.20` | `0.25` |
| `#020` | `B1_CRITICAL` | `I_SENSE_HI_N` | `ISO_MEAS` | `KELVIN_SENSE` | 2 | 20.0 | `0.18/0.20` | `0.25` |
| `#021` | `B1_CRITICAL` | `I_SENSE_LO_P` | `ISO_MEAS` | `KELVIN_SENSE` | 2 | 5.5 | `0.18/0.20` | `0.25` |
| `#022` | `B1_CRITICAL` | `I_SENSE_LO_N` | `ISO_MEAS` | `KELVIN_SENSE` | 2 | 8.4 | `0.18/0.20` | `0.25` |
| `#023` | `B1_CRITICAL` | `CH1_DMM_IN` | `ISO_MEAS` | `KELVIN_SENSE` | 3 | 27.0 | `0.18/0.20` | `0.25` |
| `#024` | `B1_CRITICAL` | `CH2_DMM_IN` | `ISO_MEAS` | `KELVIN_SENSE` | 3 | 26.9 | `0.18/0.20` | `0.25` |
| `#025` | `B1_CRITICAL` | `DMM_LDO_CAP` | `ISO_MEAS` | `KELVIN_SENSE` | 2 | 2.6 | `0.18/0.20` | `0.25` |
| `#026` | `B1_CRITICAL` | `CH2_AC_NODE` | `ISO_MEAS` | `HV_60V_AFE` | 2 | 5.1 | `0.25/0.35` | `0.50` |
| `#027` | `B1_CRITICAL` | `CH1_ATT1_DIRECT` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 9.8 | `0.25/0.35` | `0.50` |
| `#028` | `B1_CRITICAL` | `CH2_ATT1_DIRECT` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 9.8 | `0.25/0.35` | `0.50` |
| `#029` | `B1_CRITICAL` | `CH1_AC_NODE` | `ISO_MEAS` | `HV_60V_AFE` | 2 | 10.4 | `0.25/0.35` | `0.50` |
| `#030` | `B1_CRITICAL` | `CH1_ATT20_MID` | `ISO_MEAS` | `HV_60V_AFE` | 5 | 10.6 | `0.25/0.35` | `0.50` |
| `#031` | `B1_CRITICAL` | `CH1_ATT_OUT` | `ISO_MEAS` | `HV_60V_AFE` | 2 | 10.8 | `0.25/0.35` | `0.50` |
| `#032` | `B1_CRITICAL` | `CH2_ATT20_MID` | `ISO_MEAS` | `HV_60V_AFE` | 5 | 11.2 | `0.25/0.35` | `0.50` |
| `#033` | `B1_CRITICAL` | `CH2_ATT_OUT` | `ISO_MEAS` | `HV_60V_AFE` | 2 | 11.8 | `0.25/0.35` | `0.50` |
| `#034` | `B1_CRITICAL` | `CH2_ATT20_IN` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 11.9 | `0.25/0.35` | `0.50` |
| `#035` | `B1_CRITICAL` | `CH1_ACDC_OUT` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 12.3 | `0.25/0.35` | `0.50` |
| `#036` | `B1_CRITICAL` | `CH2_GEN_BANANA` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 12.9 | `0.25/0.35` | `0.50` |
| `#037` | `B1_CRITICAL` | `CH1_ATT20_IN` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 15.0 | `0.25/0.35` | `0.50` |
| `#038` | `B1_CRITICAL` | `CH2_ACDC_OUT` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 20.9 | `0.25/0.35` | `0.50` |
| `#039` | `B1_CRITICAL` | `CH1_OHM_INJ` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 24.6 | `0.25/0.35` | `0.50` |
| `#040` | `B1_CRITICAL` | `CH2_INPUT_RAW` | `ISO_MEAS` | `HV_60V_AFE` | 3 | 33.8 | `0.25/0.35` | `0.50` |
| `#041` | `B2_ANALOG` | `DAC_REFIO` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 3.6 | `0.20/0.25` | `0.25` |
| `#042` | `B2_ANALOG` | `OHM_MOS_IN` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 4.6 | `0.20/0.25` | `0.25` |
| `#043` | `B2_ANALOG` | `AWG_INB_N` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 5.0 | `0.20/0.25` | `0.25` |
| `#044` | `B2_ANALOG` | `DAC_COMP2` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 5.5 | `0.20/0.25` | `0.25` |
| `#045` | `B2_ANALOG` | `CH1_STG2_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 5.6 | `0.20/0.25` | `0.25` |
| `#046` | `B2_ANALOG` | `CH1_STG2_SUM` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 5.7 | `0.20/0.25` | `0.25` |
| `#047` | `B2_ANALOG` | `CH2_STG2_SUM` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 6.8 | `0.20/0.25` | `0.25` |
| `#048` | `B2_ANALOG` | `DAC_FSADJ` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 7.3 | `0.20/0.25` | `0.25` |
| `#049` | `B2_ANALOG` | `AWG_DIFF_N` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 8.0 | `0.20/0.25` | `0.25` |
| `#050` | `B2_ANALOG` | `AWG_INA_N` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 8.3 | `0.20/0.25` | `0.25` |
| `#051` | `B2_ANALOG` | `ADC1_REFTF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 8.7 | `0.20/0.25` | `0.25` |
| `#052` | `B2_ANALOG` | `ADC2_REFTF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 8.7 | `0.20/0.25` | `0.25` |
| `#053` | `B2_ANALOG` | `ADC2_VREF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 9.4 | `0.20/0.25` | `0.25` |
| `#054` | `B2_ANALOG` | `ADC1_VREF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 9.4 | `0.20/0.25` | `0.25` |
| `#055` | `B2_ANALOG` | `CH2_CLAMP_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 9.8 | `0.20/0.25` | `0.25` |
| `#056` | `B2_ANALOG` | `AWG_DIFF_P` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 10.0 | `0.20/0.25` | `0.25` |
| `#057` | `B2_ANALOG` | `ADC1_REFBF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 10.1 | `0.20/0.25` | `0.25` |
| `#058` | `B2_ANALOG` | `ADC2_REFBF` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 10.1 | `0.20/0.25` | `0.25` |
| `#059` | `B2_ANALOG` | `DAC_COMP1` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 10.3 | `0.20/0.25` | `0.25` |
| `#060` | `B2_ANALOG` | `CH2_STG2_VBIAS` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 10.7 | `0.20/0.25` | `0.25` |
| `#061` | `B2_ANALOG` | `AWG_STG1_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 11.4 | `0.20/0.25` | `0.25` |
| `#062` | `B2_ANALOG` | `CH1_STG2_VBIAS` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 11.6 | `0.20/0.25` | `0.25` |
| `#063` | `B2_ANALOG` | `AWG_INA_P` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 11.7 | `0.20/0.25` | `0.25` |
| `#064` | `B2_ANALOG` | `CH2_STG2_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 12.3 | `0.20/0.25` | `0.25` |
| `#065` | `B2_ANALOG` | `DAC_IOUTA` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 12.7 | `0.20/0.25` | `0.25` |
| `#066` | `B2_ANALOG` | `AWG_BUF_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 13.2 | `0.20/0.25` | `0.25` |
| `#067` | `B2_ANALOG` | `DAC_IOUTB` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 14.1 | `0.20/0.25` | `0.25` |
| `#068` | `B2_ANALOG` | `CH1_ADC_IN` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 14.5 | `0.20/0.25` | `0.25` |
| `#069` | `B2_ANALOG` | `CH2_BUF_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 15.9 | `0.20/0.25` | `0.25` |
| `#070` | `B2_ANALOG` | `AWG_OUT_NODE` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 5 | 17.7 | `0.20/0.25` | `0.25` |
| `#071` | `B2_ANALOG` | `CH1_BUF_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 4 | 19.9 | `0.20/0.25` | `0.25` |
| `#072` | `B2_ANALOG` | `CH1_CLAMP_OUT` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 3 | 21.1 | `0.20/0.25` | `0.25` |
| `#073` | `B2_ANALOG` | `CH2_ADC_IN` | `ISO_MEAS` | `AFE_AWG_ANALOG` | 2 | 25.1 | `0.20/0.25` | `0.25` |
| `#074` | `B3_POWER` | `MCU_VREG_LX` | `ISO_MEAS` | `POWER_FINE_MCU` | 2 | 2.6 | `0.20/0.25` | `0.18` |
| `#075` | `B3_POWER` | `1V1_DVDD` | `ISO_MEAS` | `POWER_FINE_MCU` | 9 | 38.1 | `0.20/0.25` | `0.18` |
| `#076` | `B3_POWER` | `MCU_VREG_VIN` | `ISO_MEAS` | `POWER_FINE_MCU` | 4 | 7.3 | `0.20/0.25` | `0.18` |
| `#077` | `B3_POWER` | `LM27762_C1P` | `ISO_MEAS` | `POWER_FINE_MCU` | 2 | 2.1 | `0.20/0.25` | `0.18` |
| `#078` | `B3_POWER` | `LM27762_C1N` | `ISO_MEAS` | `POWER_FINE_MCU` | 2 | 2.4 | `0.20/0.25` | `0.18` |
| `#079` | `B3_POWER` | `LM27762_CP` | `ISO_MEAS` | `POWER_FINE_MCU` | 2 | 2.3 | `0.20/0.25` | `0.18` |
| `#080` | `B3_POWER` | `LM27762_FBP` | `ISO_MEAS` | `POWER_FINE_MCU` | 3 | 9.0 | `0.20/0.25` | `0.18` |
| `#081` | `B3_POWER` | `LM27762_FBN` | `ISO_MEAS` | `POWER_FINE_MCU` | 3 | 14.6 | `0.20/0.25` | `0.18` |
| `#082` | `B3_POWER` | `LM27762_VIN` | `ISO_MEAS` | `POWER_FINE_MCU` | 5 | 9.1 | `0.20/0.25` | `0.18` |
| `#083` | `B3_POWER` | `LM27762_VOUTP` | `ISO_MEAS` | `POWER_FINE_MCU` | 4 | 8.8 | `0.20/0.25` | `0.18` |
| `#084` | `B3_POWER` | `OTG_EFUSE_IN` | `HOST_OTG` | `POWER_FINE_MCU` | 5 | 10.6 | `0.20/0.25` | `0.18` |
| `#085` | `B3_POWER` | `OTG_EFUSE_OUT` | `HOST_OTG` | `POWER_FINE_MCU` | 5 | 13.2 | `0.20/0.25` | `0.18` |
| `#086` | `B3_POWER` | `MCU_IOVDD` | `ISO_MEAS` | `POWER_FINE_MCU` | 18 | 43.7 | `0.20/0.25` | `0.18` |
| `#087` | `B3_POWER` | `USB_ISO_VDD1` | `HOST_OTG` | `POWER_OTG_IN` | 5 | 11.6 | `0.30/0.80` | `0.25` |
| `#088` | `B3_POWER` | `5V_OTG_RAW` | `HOST_OTG` | `POWER_OTG_IN` | 8 | 23.4 | `0.30/0.80` | `0.25` |
| `#089` | `B3_POWER` | `5V_ISO_RAW` | `ISO_MEAS` | `POWER_5V_TRUNK` | 5 | 15.8 | `0.50/0.80` | `0.25` |
| `#090` | `B3_POWER` | `5V_OTG_LIM` | `HOST_OTG` | `POWER_5V_TRUNK` | 7 | 26.6 | `0.50/0.80` | `0.25` |
| `#091` | `B3_POWER` | `POS_4V0_ANA` | `ISO_MEAS` | `POWER_5V_TRUNK` | 11 | 101.3 | `0.50/0.80` | `0.25` |
| `#092` | `B3_POWER` | `VREF_NR` | `ISO_MEAS` | `POWER_ANA_3V3` | 2 | 2.8 | `0.30/0.50` | `0.25` |
| `#093` | `B3_POWER` | `REF_1V0_DIV` | `ISO_MEAS` | `POWER_ANA_3V3` | 4 | 9.4 | `0.30/0.50` | `0.25` |
| `#094` | `B3_POWER` | `OHM_REF_SRC` | `ISO_MEAS` | `POWER_ANA_3V3` | 3 | 10.5 | `0.30/0.50` | `0.25` |
| `#095` | `B3_POWER` | `2V5_REF` | `ISO_MEAS` | `POWER_ANA_3V3` | 5 | 14.7 | `0.30/0.50` | `0.25` |
| `#096` | `B3_POWER` | `1V0_MID` | `ISO_MEAS` | `POWER_ANA_3V3` | 4 | 24.1 | `0.30/0.50` | `0.25` |
| `#097` | `B3_POWER` | `3V3_ANA` | `ISO_MEAS` | `POWER_ANA_3V3` | 32 | 156.8 | `0.30/0.50` | `0.25` |
| `#098` | `B3_POWER` | `3V3_POD` | `ISO_MEAS` | `POWER_ISO_BUS` | 6 | 26.0 | `0.24/0.50` | `0.20` |
| `#099` | `B3_POWER` | `NEG_4V0_ANA` | `ISO_MEAS` | `POWER_ISO_BUS` | 13 | 117.4 | `0.24/0.50` | `0.20` |
| `#100` | `B3_POWER` | `5V_ISO` | `ISO_MEAS` | `POWER_ISO_BUS` | 29 | 189.4 | `0.24/0.50` | `0.20` |
| `#101` | `B3_POWER` | `3V3_DIG` | `ISO_MEAS` | `POWER_ISO_BUS` | 52 | 239.4 | `0.24/0.50` | `0.20` |
| `#102` | `B4_HS_BUS` | `ADC_CLK` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 12.5 | `0.18/0.20` | `0.20` |
| `#103` | `B4_HS_BUS` | `ADC1_CLK_DAMP` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.4 | `0.18/0.20` | `0.20` |
| `#104` | `B4_HS_BUS` | `ADC2_CLK_DAMP` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 9.3 | `0.18/0.20` | `0.20` |
| `#105` | `B4_HS_BUS` | `DAC_CLK` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 16.2 | `0.18/0.20` | `0.20` |
| `#106` | `B4_HS_BUS` | `DAC_CLK_DAMP` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 10.4 | `0.18/0.20` | `0.20` |
| `#107` | `B4_HS_BUS` | `DMM_CLKIN` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 24.9 | `0.18/0.20` | `0.20` |
| `#108` | `B4_HS_BUS` | `SPI1_SCK` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 4 | 50.4 | `0.18/0.20` | `0.20` |
| `#109` | `B4_HS_BUS` | `SPI1_MOSI` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 45.4 | `0.18/0.20` | `0.20` |
| `#110` | `B4_HS_BUS` | `SPI1_MISO` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 23.4 | `0.18/0.20` | `0.20` |
| `#111` | `B4_HS_BUS` | `LA_PIN_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#112` | `B4_HS_BUS` | `LA_PIN_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#113` | `B4_HS_BUS` | `LA_PIN_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#114` | `B4_HS_BUS` | `LA_PIN_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#115` | `B4_HS_BUS` | `LA_PIN_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#116` | `B4_HS_BUS` | `LA_PIN_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#117` | `B4_HS_BUS` | `LA_PIN_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#118` | `B4_HS_BUS` | `LA_PIN_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 5.5 | `0.18/0.20` | `0.20` |
| `#119` | `B4_HS_BUS` | `TRIG_ESD_NODE` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 6.8 | `0.18/0.20` | `0.20` |
| `#120` | `B4_HS_BUS` | `TRIG_AUX_EXT` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 7.0 | `0.18/0.20` | `0.20` |
| `#121` | `B4_HS_BUS` | `ADC2_D9` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 11.7 | `0.18/0.20` | `0.20` |
| `#122` | `B4_HS_BUS` | `ADC2_D8` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 11.8 | `0.18/0.20` | `0.20` |
| `#123` | `B4_HS_BUS` | `ADC2_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.0 | `0.18/0.20` | `0.20` |
| `#124` | `B4_HS_BUS` | `ADC1_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.0 | `0.18/0.20` | `0.20` |
| `#125` | `B4_HS_BUS` | `ADC2_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.2 | `0.18/0.20` | `0.20` |
| `#126` | `B4_HS_BUS` | `ADC1_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.3 | `0.18/0.20` | `0.20` |
| `#127` | `B4_HS_BUS` | `DAC_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.3 | `0.18/0.20` | `0.20` |
| `#128` | `B4_HS_BUS` | `ADC1_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.7 | `0.18/0.20` | `0.20` |
| `#129` | `B4_HS_BUS` | `DAC_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.7 | `0.18/0.20` | `0.20` |
| `#130` | `B4_HS_BUS` | `ADC2_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.8 | `0.18/0.20` | `0.20` |
| `#131` | `B4_HS_BUS` | `ADC1_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 12.8 | `0.18/0.20` | `0.20` |
| `#132` | `B4_HS_BUS` | `ADC1_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.1 | `0.18/0.20` | `0.20` |
| `#133` | `B4_HS_BUS` | `ADC1_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.2 | `0.18/0.20` | `0.20` |
| `#134` | `B4_HS_BUS` | `DAC_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.2 | `0.18/0.20` | `0.20` |
| `#135` | `B4_HS_BUS` | `ADC2_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.2 | `0.18/0.20` | `0.20` |
| `#136` | `B4_HS_BUS` | `ADC1_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.5 | `0.18/0.20` | `0.20` |
| `#137` | `B4_HS_BUS` | `DAC_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.8 | `0.18/0.20` | `0.20` |
| `#138` | `B4_HS_BUS` | `ADC2_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.8 | `0.18/0.20` | `0.20` |
| `#139` | `B4_HS_BUS` | `ADC1_D8` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 13.8 | `0.18/0.20` | `0.20` |
| `#140` | `B4_HS_BUS` | `ADC1_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 14.0 | `0.18/0.20` | `0.20` |
| `#141` | `B4_HS_BUS` | `ADC2_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 14.4 | `0.18/0.20` | `0.20` |
| `#142` | `B4_HS_BUS` | `ADC1_D9` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 14.4 | `0.18/0.20` | `0.20` |
| `#143` | `B4_HS_BUS` | `LA_EXT_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 14.6 | `0.18/0.20` | `0.20` |
| `#144` | `B4_HS_BUS` | `LA_EXT_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 14.9 | `0.18/0.20` | `0.20` |
| `#145` | `B4_HS_BUS` | `ADC2_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 15.3 | `0.18/0.20` | `0.20` |
| `#146` | `B4_HS_BUS` | `LA_EXT_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 15.8 | `0.18/0.20` | `0.20` |
| `#147` | `B4_HS_BUS` | `DAC_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 15.9 | `0.18/0.20` | `0.20` |
| `#148` | `B4_HS_BUS` | `ADC2_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 16.0 | `0.18/0.20` | `0.20` |
| `#149` | `B4_HS_BUS` | `DAC_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 16.6 | `0.18/0.20` | `0.20` |
| `#150` | `B4_HS_BUS` | `LA_EXT_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 16.7 | `0.18/0.20` | `0.20` |
| `#151` | `B4_HS_BUS` | `DAC_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 17.4 | `0.18/0.20` | `0.20` |
| `#152` | `B4_HS_BUS` | `LA_EXT_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 17.4 | `0.18/0.20` | `0.20` |
| `#153` | `B4_HS_BUS` | `LA_EXT_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 17.4 | `0.18/0.20` | `0.20` |
| `#154` | `B4_HS_BUS` | `LA_EXT_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 17.9 | `0.18/0.20` | `0.20` |
| `#155` | `B4_HS_BUS` | `DAC_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 18.1 | `0.18/0.20` | `0.20` |
| `#156` | `B4_HS_BUS` | `LA_EXT_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 18.5 | `0.18/0.20` | `0.20` |
| `#157` | `B4_HS_BUS` | `LA_D7` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 19.9 | `0.18/0.20` | `0.20` |
| `#158` | `B4_HS_BUS` | `LA_DIR` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 3 | 20.4 | `0.18/0.20` | `0.20` |
| `#159` | `B4_HS_BUS` | `DMM_CS_N` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 21.1 | `0.18/0.20` | `0.20` |
| `#160` | `B4_HS_BUS` | `DMM_DRDY_N` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 22.4 | `0.18/0.20` | `0.20` |
| `#161` | `B4_HS_BUS` | `LA_D6` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 23.1 | `0.18/0.20` | `0.20` |
| `#162` | `B4_HS_BUS` | `LA_D5` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 23.4 | `0.18/0.20` | `0.20` |
| `#163` | `B4_HS_BUS` | `LA_D4` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 23.8 | `0.18/0.20` | `0.20` |
| `#164` | `B4_HS_BUS` | `LA_D3` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 24.2 | `0.18/0.20` | `0.20` |
| `#165` | `B4_HS_BUS` | `LA_D2` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 25.1 | `0.18/0.20` | `0.20` |
| `#166` | `B4_HS_BUS` | `LA_D1` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 25.5 | `0.18/0.20` | `0.20` |
| `#167` | `B4_HS_BUS` | `LA_D0` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 25.9 | `0.18/0.20` | `0.20` |
| `#168` | `B4_HS_BUS` | `TRIG_AUX` | `ISO_MEAS` | `HS_ADC_DAC_LA` | 2 | 27.2 | `0.18/0.20` | `0.20` |
| `#169` | `B5_CTRL` | `POD_ILIM` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 1.9 | `0.18/0.22` | `0.20` |
| `#170` | `B5_CTRL` | `OTG_EFUSE_ILIM` | `HOST_OTG` | `CTRL_RELAY_STD` | 2 | 1.9 | `0.18/0.22` | `0.20` |
| `#171` | `B5_CTRL` | `BOOTSEL_SW` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 2.3 | `0.18/0.22` | `0.20` |
| `#172` | `B5_CTRL` | `OTG_EFUSE_EN` | `HOST_OTG` | `CTRL_RELAY_STD` | 2 | 3.6 | `0.18/0.22` | `0.20` |
| `#173` | `B5_CTRL` | `OTG_EFUSE_FAULT` | `HOST_OTG` | `CTRL_RELAY_STD` | 2 | 4.2 | `0.18/0.22` | `0.20` |
| `#174` | `B5_CTRL` | `MCU_SWCLK` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 4.4 | `0.18/0.22` | `0.20` |
| `#175` | `B5_CTRL` | `RLY5_COIL_P` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 4.7 | `0.18/0.22` | `0.20` |
| `#176` | `B5_CTRL` | `USB_CC2` | `HOST_OTG` | `CTRL_RELAY_STD` | 2 | 4.8 | `0.18/0.22` | `0.20` |
| `#177` | `B5_CTRL` | `POD_FAULT_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 4.9 | `0.18/0.22` | `0.20` |
| `#178` | `B5_CTRL` | `MCU_SWDIO` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 5.3 | `0.18/0.22` | `0.20` |
| `#179` | `B5_CTRL` | `RLY3_COIL_P` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 5.3 | `0.18/0.22` | `0.20` |
| `#180` | `B5_CTRL` | `PWR_LED_A` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 5.3 | `0.18/0.22` | `0.20` |
| `#181` | `B5_CTRL` | `USB_CC1` | `HOST_OTG` | `CTRL_RELAY_STD` | 2 | 5.5 | `0.18/0.22` | `0.20` |
| `#182` | `B5_CTRL` | `SR_CHAIN_DATA` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 5.7 | `0.18/0.22` | `0.20` |
| `#183` | `B5_CTRL` | `RLY1_COIL_P` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 6.4 | `0.18/0.22` | `0.20` |
| `#184` | `B5_CTRL` | `RLY5_COIL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 8.2 | `0.18/0.22` | `0.20` |
| `#185` | `B5_CTRL` | `DMM_SYNC_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 8.3 | `0.18/0.22` | `0.20` |
| `#186` | `B5_CTRL` | `BUZZER_PWM` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 9.0 | `0.18/0.22` | `0.20` |
| `#187` | `B5_CTRL` | `RLY2_COIL_P` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 9.8 | `0.18/0.22` | `0.20` |
| `#188` | `B5_CTRL` | `BUZ_GATE` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 10.2 | `0.18/0.22` | `0.20` |
| `#189` | `B5_CTRL` | `RLY4_COIL_P` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 11.3 | `0.18/0.22` | `0.20` |
| `#190` | `B5_CTRL` | `RLY2_COIL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 12.2 | `0.18/0.22` | `0.20` |
| `#191` | `B5_CTRL` | `RLY1_COIL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 12.4 | `0.18/0.22` | `0.20` |
| `#192` | `B5_CTRL` | `RLY4_COIL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 12.4 | `0.18/0.22` | `0.20` |
| `#193` | `B5_CTRL` | `BOOTSEL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 12.7 | `0.18/0.22` | `0.20` |
| `#194` | `B5_CTRL` | `RLY3_COIL_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 12.8 | `0.18/0.22` | `0.20` |
| `#195` | `B5_CTRL` | `BUZ_DRAIN` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 15.6 | `0.18/0.22` | `0.20` |
| `#196` | `B5_CTRL` | `OHM_LED_A` | `ISO_MEAS` | `CTRL_RELAY_STD` | 2 | 20.2 | `0.18/0.22` | `0.20` |
| `#197` | `B5_CTRL` | `MCU_RUN` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 20.4 | `0.18/0.22` | `0.20` |
| `#198` | `B5_CTRL` | `LA_OE_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 26.7 | `0.18/0.22` | `0.20` |
| `#199` | `B5_CTRL` | `POD_3V3_EN` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 26.9 | `0.18/0.22` | `0.20` |
| `#200` | `B5_CTRL` | `SR_LATCH` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 29.1 | `0.18/0.22` | `0.20` |
| `#201` | `B5_CTRL` | `OHM_SRC_EN` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 34.1 | `0.18/0.22` | `0.20` |
| `#202` | `B5_CTRL` | `SR_OE_N` | `ISO_MEAS` | `CTRL_RELAY_STD` | 4 | 36.1 | `0.18/0.22` | `0.20` |
| `#203` | `B5_CTRL` | `DAC_SLEEP` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 37.1 | `0.18/0.22` | `0.20` |
| `#204` | `B5_CTRL` | `RLY5_IN1` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 47.8 | `0.18/0.22` | `0.20` |
| `#205` | `B5_CTRL` | `RLY3_IN2` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 51.3 | `0.18/0.22` | `0.20` |
| `#206` | `B5_CTRL` | `RLY3_IN1` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 52.1 | `0.18/0.22` | `0.20` |
| `#207` | `B5_CTRL` | `RLY1_IN1` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 52.6 | `0.18/0.22` | `0.20` |
| `#208` | `B5_CTRL` | `RLY5_IN2` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 52.9 | `0.18/0.22` | `0.20` |
| `#209` | `B5_CTRL` | `RLY2_IN2` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 56.1 | `0.18/0.22` | `0.20` |
| `#210` | `B5_CTRL` | `RLY1_IN2` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 56.5 | `0.18/0.22` | `0.20` |
| `#211` | `B5_CTRL` | `RLY2_IN1` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 56.7 | `0.18/0.22` | `0.20` |
| `#212` | `B5_CTRL` | `RLY4_IN2` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 59.4 | `0.18/0.22` | `0.20` |
| `#213` | `B5_CTRL` | `RLY4_IN1` | `ISO_MEAS` | `CTRL_RELAY_STD` | 3 | 59.6 | `0.18/0.22` | `0.20` |
| `#214` | `B5_CTRL` | `ADC_PWDN` | `ISO_MEAS` | `CTRL_RELAY_STD` | 4 | 62.5 | `0.18/0.22` | `0.20` |
