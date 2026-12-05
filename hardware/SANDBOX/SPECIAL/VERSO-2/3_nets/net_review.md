<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3 ネット分類・配線ルール設計書（`One Net, One Rule` / `net_review.md`）

- **対象プロジェクト**: `Sandbox_VERSO2_INTEGRATED`（全 **18 頁**・全 **73 ネット**・**16 NetClass**・Constraint Region **`0`**）
- **基板スタックアップ**: 4 層 `JLC04161H-7628` `1.6 mm` `1 oz`（最小ビア穴径 `>= 0.30 mm`）
- **ガルバニック絶縁 BFS 証明**: **`PASS`**（HOST `14` ネット ⊥ ISO `59` ネット、バリア跨ぎは `U0401`・`PS0501` の 2 部品のみ）

## 1. NetClass 一覧（電気的優先度 Tier 順）

| Priority Tier | NetClass | ネット数 | 最小幅 / 目標幅 (mm) | 配線離隔 (mm) | Via OD/Drill | 所属ネット |
| :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| `T0_PLANE_AND_SANCTUARY` | **`GND_ISO`** | 1 | `0.20` / `0.40` | `0.20` | `0.60/0.30` | `GND_ISO` |
| `T0_PLANE_AND_SANCTUARY` | **`GND_OTG`** | 1 | `0.25` / `0.50` | `0.20` | `0.60/0.30` | `GND_OTG` |
| `T1_CRITICAL_HV_ISO_TIMING` | **`ANA_HV_60V`** | 4 | `0.25` / `0.35` | `0.50` | `0.60/0.30` | `J1_V_OHM`, `OHM_PROT_MID`, `OHM_SW_HV`, `VDIV_HV_MID` |
| `T1_CRITICAL_HV_ISO_TIMING` | **`USB_DIFF_HOST`** | 4 | `0.20` / `0.22` | `0.25` | `0.60/0.30` | `USB_OTG_DM`, `USB_OTG_DP`, `USB_UDM_ISO`, `USB_UDP_ISO` |
| `T1_CRITICAL_HV_ISO_TIMING` | **`USB_DIFF_ISO`** | 4 | `0.20` / `0.22` | `0.25` | `0.60/0.30` | `USB_DDM_ISO`, `USB_DDP_ISO`, `USB_ISO_DM`, `USB_ISO_DP` |
| `T1_CRITICAL_HV_ISO_TIMING` | **`XTAL_12M`** | 3 | `0.20` / `0.22` | `0.30` | `0.60/0.30` | `XTAL_XIN`, `XTAL_XOUT`, `XTAL_XOUT_RAW` |
| `T2_PRECISION_ANALOG` | **`ANA_HI_Z`** | 12 | `0.18` / `0.25` | `0.40` | `0.60/0.30` | `ADC_AIN0N`, `ADC_AIN0P`, `ADC_AIN1P`, `ADC_AIN2P`, `ADC_CAP_1V8`, `OHM_SW_HI`, `OHM_SW_LO`, `V_CLAMP`, `V_CLAMP_BUF`, `V_CLAMP_PROT`, `V_DIV`, `V_EX_DIV` |
| `T3_POWER_RAILS` | **`PWR_5V_HOST`** | 3 | `0.45` / `0.50` | `0.25` | `0.70/0.35` | `5V_OTG_LIM`, `5V_OTG_RAW`, `USB_ISO_VDD1` |
| `T3_POWER_RAILS` | **`PWR_VBUS_HOST`** | 1 | `0.25` / `0.30` | `0.20` | `0.60/0.30` | `USB_VBUS_PIN` |
| `T3_POWER_RAILS` | **`PWR_5V_ISO`** | 2 | `0.45` / `0.50` | `0.25` | `0.70/0.35` | `5V_ISO`, `5V_ISO_FILT` |
| `T3_POWER_RAILS` | **`PWR_3V3_DIG`** | 1 | `0.35` / `0.40` | `0.20` | `0.65/0.30` | `3V3_DIG` |
| `T3_POWER_RAILS` | **`PWR_3V3_ANA`** | 2 | `0.30` / `0.35` | `0.25` | `0.65/0.30` | `3V3_ANA`, `V_EX` |
| `T3_POWER_RAILS` | **`PWR_MCU_FIN`** | 5 | `0.18` / `0.20` | `0.15` | `0.60/0.30` | `MCU_DVDD_1V1`, `MCU_IOVDD`, `MCU_VREG_AVDD`, `MCU_VREG_LX`, `MCU_VREG_VIN` |
| `T4_DIGITAL_SPI_AND_CTRL` | **`SPI_ADC`** | 7 | `0.18` / `0.20` | `0.20` | `0.60/0.30` | `ADC_CLKIN`, `ADC_CS_N`, `ADC_DRDY_N`, `ADC_MISO`, `ADC_MOSI`, `ADC_RST_N`, `ADC_SCK` |
| `T4_DIGITAL_SPI_AND_CTRL` | **`STD_SIG_HOST`** | 5 | `0.18` / `0.20` | `0.18` | `0.60/0.30` | `OTG_EFUSE_EN`, `OTG_EFUSE_FAULT`, `OTG_EFUSE_ILIM`, `USB_CC1`, `USB_CC2` |
| `T4_DIGITAL_SPI_AND_CTRL` | **`STD_SIG_ISO`** | 18 | `0.18` / `0.20` | `0.18` | `0.60/0.30` | `BOOTSEL_SW`, `BUZZ_DRV_N`, `BUZZ_DRV_P`, `BUZZ_N`, `BUZZ_P`, `DBG_RX`, `DBG_TX`, `LED_ALERT`, `LED_ALERT_A`, `LED_STAT`, `LED_STAT_A`, `MCU_RUN`, `OHM_EN`, `OHM_LED_A`, `OHM_RANGE_HI`, `QSPI_SS_N`, `SWD_CLK`, `SWD_DIO` |

## 2. 差動ペア契約（`USB_DIFF_90` / `90 Ω`）

| Pair Name | P (+) | N (-) | Domain | Zdiff | Max Skew |
| :--- | :--- | :--- | :-: | :-: | :-: |
| `DP_USB_OTG` | `USB_OTG_DP` | `USB_OTG_DM` | `HOST_OTG` | `90 Ω` | `<= 1.0 mm` |
| `DP_USB_U_ISO` | `USB_UDP_ISO` | `USB_UDM_ISO` | `HOST_OTG` | `90 Ω` | `<= 1.0 mm` |
| `DP_USB_D_ISO` | `USB_DDP_ISO` | `USB_DDM_ISO` | `ISO_MEAS` | `90 Ω` | `<= 1.0 mm` |
| `DP_USB_ISO` | `USB_ISO_DP` | `USB_ISO_DM` | `ISO_MEAS` | `90 Ω` | `<= 1.0 mm` |

## 3. 下流 PCB トポロジ契約（`TOPO-01..06`）

- **`TOPO-01`**: Galvanic Isolation Barrier: >=6.0mm 4-layer copper void (milled slot optional) between HOST_OTG (S01..S05) and ISO_MEAS (S04..S18); 2.54mm SIP-4 pitch under PS0501 only. Zero non-barrier crossings.
- **`TOPO-02`**: RP2354A SMPS Sanctuary (S08): Layer-2 copper cutout directly under VREG_LX; L0801 white polarity dot -> VREG_LX; Kelvin VREG_FB tapped at N_C0806 (COUT); N_C0811 placed at DVDD Pin 23; dedicated CFILT (N_C0812) GND via to EP (not shared with CIN/COUT PGND).
- **`TOPO-03`**: USB-C ESD Flow-Through (S01/S02/S04): Zero-stub sequential routing J0101 -> U0201 (Pin 1/6 & Pin 3/4) -> R0401/02 -> U0401; N_C0201 immediately adjacent to U0201 Pin 5-2.
- **`TOPO-04`**: ADuM3160 Bypass & Single-Stage Termination (S04): Keep VBUS1/VDD1/VDD2 bypass loops <=10mm; place R0401..04 (24R+-1%) directly adjacent to U0401 pins.
- **`TOPO-05`**: ADS131M04 Analog Quiet Zone (S11/S12/S13/S15..S18): Place C1106/C1107/C1108 (1.5nF C0G) right at U1101 pins 3-7; route V_DIV, V_CLAMP, V_CLAMP_PROT, ADC_AIN* >=0.40mm away from SPI_ADC/PWM; void L2 under 499k HV divider nodes.
- **`TOPO-06`**: Reducer Pad Integrity: N_NT0101, N_NT0801, N_NT0802 placed cleanly on PCB with 0 BOM/CPL leaks; Constraint Region count = 0.
