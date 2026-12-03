<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3 ネットルール・優先度ティア・制約レビュー書（`net_review.md`）

- **対象プロジェクト**: `Sandbox_ADX_Andon_Card_INTEGRATED`（全 16 頁 `Frozen`・R9 `[FRESH]`）
- **規模**: **50 ネット** / **82 PCB フットプリント**（実部品 **78 点** ＋ `NT*` Reducer Pad **4 点**） / **22 意図的 N.C. ピン**
- **One Net, One Rule 宣言**: **11 NetClass ＋ 2 差動ペア（`ETH_TX` / `ETH_RX`）・Constraint Region `0`・全ビア穴径 `>= 0.30 mm`**

## 1. 全 11 NetClass ＆ Priority Tier 一覧（50/50 ネット完全網羅）

| Priority Tier | NetClass | 幅 min / def / max (mm) | 離隔 Track / Pad (mm) | ビア OD / Drill (mm) | ネット数 | 所属ネット |
| :--- | :--- | :---: | :---: | :---: | :-: | :--- |
| `T0_PLANE_AND_SANCTUARY` | **`GND`** | `0.25 / 0.40 / 3.00` | `0.20 / 0.15` | `0.60 / 0.30` | 1 | `GND` |
| `T2_POWER_TRUNK` | **`POWER_2A`** | `1.00 / 1.50 / 5.00` | `0.25 / 0.15` | `0.70 / 0.35` | 1 | `VBUS` |
| `T2_POWER_BRANCH` | **`POWER_3V3`** | `0.40 / 0.50 / 2.00` | `0.20 / 0.15` | `0.60 / 0.30` | 6 | `VBUS_BUCK_IN`, `BUCK_SW`, `3V3`, `3V3_AVDD`, `VBUS_LED_IN`, `VBUS_LED` |
| `T2_POWER_W5500` | **`POWER_W5500`** | `0.20 / 0.25 / 0.80` | `0.18 / 0.15` | `0.60 / 0.30` | 4 | `3V3_W5500_VDD`, `3V3_W5500_AVDD`, `W5500_TOCAP`, `W5500_1V2O` |
| `T1_CRITICAL_HS_AND_ISO` | **`ETH_DIFF`** | `0.20 / 0.22 / 0.35` | `0.30 / 0.15` | `0.60 / 0.30` | 4 | `ETH_TXP`, `ETH_TXN`, `ETH_RXP`, `ETH_RXN` |
| `T1_CRITICAL_HS_AND_ISO` | **`XTAL_25M`** | `0.20 / 0.22 / 0.35` | `0.30 / 0.15` | `0.60 / 0.30` | 3 | `W5500_XI`, `W5500_XO`, `XTAL_XO_PIN` |
| `T1_CRITICAL_HS_AND_ISO` | **`BMC_ISO`** | `0.40 / 0.50 / 1.20` | `0.40 / 0.25` | `0.60 / 0.30` | 2 | `BMC_ISO_A`, `BMC_ISO_B` |
| `T3_SHIELD_AND_COPLANAR` | **`ETH_SHIELD`** | `0.50 / 0.80 / 2.00` | `0.30 / 0.20` | `0.70 / 0.35` | 1 | `ETH_SHIELD` |
| `T3_SHIELD_AND_COPLANAR` | **`COPLANAR_SIG`** | `0.25 / 0.25 / 0.50` | `0.25 / 0.15` | `0.60 / 0.30` | 2 | `ADX_P01_EXT_SW`, `ADX_P02_BUZZER` |
| `T4_SPI_BUS` | **`SPI_5MHZ`** | `0.20 / 0.25 / 0.45` | `0.20 / 0.15` | `0.60 / 0.30` | 4 | `ADX_P08_W5500_CS`, `ADX_P09_SPI_MOSI`, `ADX_P10_SPI_MISO`, `ADX_P11_SPI_SCK` |
| `T5_STD_IO_AND_LOCAL` | **`STD_SIG`** | `0.20 / 0.25 / 0.50` | `0.18 / 0.15` | `0.60 / 0.30` | 22 | `ADX_P03_LED_DATA`, `ADX_P04_BMC_CTRL`, `ADX_P05_W5500_RST`, `BMC_GATE`, `BMC_LED_A`, `BMC_LED_K`, `BUCK_BOOT`, `BUCK_FB`, `BUZZER_GATE`, `BUZZER_N`, `ETH_RX_CT`, `EXT_SW_TERM`, `LED1_TO_LED2`, `LED2_TO_LED3`, `LED_DIN_5V`, `LED_DIN_5V_RAW`, `RJ45_LED_GRN_A`, `RJ45_LED_YEL_A`, `W5500_ACTLED`, `W5500_EXRES1`, `W5500_LINKLED`, `W5500_PMODE_HI` |

## 2. 100BASE-TX 差動ペア契約（2 ペア）

| ペア名 | Positive | Negative | 線幅 / ペア内間隔 | 等長許容 | 目標インピーダンス |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **`ETH_TX`** | `ETH_TXP` | `ETH_TXN` | `0.22 / 0.20 mm` | `<= 0.50 mm` | `100 Ω` |
| **`ETH_RX`** | `ETH_RXP` | `ETH_RXN` | `0.22 / 0.20 mm` | `<= 0.50 mm` | `100 Ω` |

## 3. Reducer Pad（`NT*` 4 点）幹線／支線分離契約

| Ref | デバイス | Wide (`Pin 1`) | Thin (`Pin 2`) | 配置目的 |
| :--- | :--- | :--- | :--- | :--- |
| **`NT0201`** | `ADX_RED_150_040` | `VBUS` | `VBUS_BUCK_IN` | Between VBUS trunk/C0101 and S02 TPS54202 input caps (N_C0201/N_C0202) |
| **`N_NT0301`** | `ADX_RED_040_020` | `3V3` | `3V3_W5500_VDD` | [NEAR] Between 3V3 rail and W5500 Pin 28 (VDD) + N_C0306 (100nF) |
| **`N_NT0302`** | `ADX_RED_040_020` | `3V3_AVDD` | `3V3_W5500_AVDD` | [NEAR] Between FB0301/C0301 (3V3_AVDD) and W5500 AVDD pins (4,8,11,15,17,21) + N_C0302..05 |
| **`NT1601`** | `ADX_RED_150_040` | `VBUS` | `VBUS_LED_IN` | Between VBUS trunk/C0101 and S16 TPS7B6950 input cap (N_C1601 4.7uF 50V) |

## 4. 下流トポロジ・EMC・絶縁・PCBA 契約（`TOPO-01` 〜 `TOPO-08`）

- **`TOPO-01` — VBUS Entry Surge Sequence & 2x2 Island (S01)**: CN0101 Hard Lock at (44.0, 51.0) mm. Strict series surge order: CN0101.17-20 (2x2 solid copper island) -> N_D0101 (SMF12A) -> C0101 (10uF) -> NT0201 / NT1601. CN0101 PBT max 220C (post-reflow THT); open latch swing ~58mm.
- **`TOPO-02` — TPS54202 Buck High-di/dt Loop & FB Isolation (S02)**: Minimize U0201/N_C0201/N_C0202/N_L0201/N_C0204/N_C0205 loop on Top over unbroken L2 GND. Keep BUCK_FB (R0201/R0202/N_C0207) short & shielded away from BUCK_SW. U0201.5 (EN) strictly isolated (zero stubs/vias).
- **`TOPO-03` — W5500 100BASE-TX Differential Pairs & 25MHz Crystal Sanctuary (S03-S05)**: Unbroken L2 GND beneath W5500, Y0401 (<=10mm from U0301.30/31), ETH_TX+/-, ETH_RX+/- (0.22/0.20mm, P2P <=0.5mm). J0501 (HR911105A) center X <= 67.5mm to clear M3 BR. W5500 MSL-3; HR911105A THT.
- **`TOPO-04` — 1x3 Classic Patlite Column (rot=0 Mandatory) & Low-IR VBUS_LED (S06-S09, S16)**: LED0701/0801/0901 at X=14.0/20.2/26.4mm (pitch 6.2mm, 1.2mm baffle ribs) strictly rot=0 deg (90/270 causes 6.50>6.20mm pad collision!). Pin 3 chamfer = GND. U1601 (TPS7B6950) same-side caps <=3mm + thermal GND vias; total VBUS_LED IR drop <50mV (<0.45R). XL-5050 MSL-5 & 240+/-5C peak reflow.
- **`TOPO-05` — 3.75kVrms BMC Galvanic Isolation Sanctuary (S13-S15)**: Strictly enforce >=2.0mm copper/GND void on BOTH L1 and L2 between primary domain and BMC secondary (U1301.3/4, N_D1501, J1501, BMC_ISO_A/B). Strict surge order J1501 -> N_D1501 (<=3mm) -> U1301.3/4. Gap >=1.8mm between J1201 and J1501. G8 silk: MAX DC 30V / 250mA.
- **`TOPO-06` — Buzzer PWM Loop & EXT_SW Entry ESD Order (S10-S12)**: Tightly group BZ1001, N_D1001, C1001, Q1101 (route BUZZER_N 0.30-0.40mm); keep BZ1001 away from V-cut & clear Sound Port (+Y); reflow <=250C / No-Clean only. Strict ESD order J1201.1 -> N_D1201 (<=2mm, own GND via) -> R1201/R1202 -> C1201.
- **`TOPO-07` — Zero Microdrills, 100% Bottom Tenting & NT* Net-Tie Sync**: All vias strictly >=0.30mm drill (0.60mm OD; POWER_2A/ETH_SHIELD 0.35/0.70mm), 100% Bottom solder-mask tented. All 4 NT* synchronized via sync_reducer_pads.mjs with 0 mask/paste openings and 0 BOM/CPL leaks; add JLCPCB CAM remark.
- **`TOPO-08` — Firmware Hard Safety Contracts (G8 DEVELOPER_REFERENCE.md)**: W5500: drive P05 LOW >=1ms (rec 2ms) + wait >=1ms on boot. Buzzer: force P02 LOW when idle/WDT. LEDs: 10MHz T0H=300ns/T1H=700ns/Trst>=120us, IRQ off during 72-bit frame, warm-reset clear (0,0,0)x3. EXT_SW: >=20-50ms SW debounce.
