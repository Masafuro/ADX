<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 アーキテクチャ契約書（`ADX Andon CARD` / ANDON 開発 v0.4）

- **作成日**: 2026-12-03（**v2.1 同期**：G2 独立監査アンドンに基づく人間承認のもと、v2.0 の **`SN74LVC1T45DBVR` (`C7843`) ＋ 1 列 3 段パトライト `XL-5050RGBC-2812B` (`C2843785` × 3)** に加え、`S01` `SMF12A` (`Vc=19.9V`) との完全保護協調および `5.5V` 時の AMR 余裕確保のため `VBUS_LED` 専用 40V/45V 耐圧 5.0V LDO **`TPS7B6950DBVR` (`C174327`, `S16_LDO_LED5V`)** を独立 1 頁追加［全 16 頁 `S01`–`S16` 連番・78 実部品・4 `NT*`・`W5500` SPI 完全専有］＆ `KAQY212A` `+70℃` 連続定格 `MAX DC 30V / 250mA` 整合）
- **ステータス**: **`v2.1 Synced`（G1 凍結済 [approval.md](approval.md) ＋ v2.0 3 段パトライト ＋ v2.1 `S16_LDO_LED5V` 保護協調同期）**
- **適用フレームワーク**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](../plan/development_plan.md)
- **ターゲット仕様（SSOT）**: [concept.md](../concept.md)（v2.1 同期済）・[8858 Form Factor](../../../../../docs/ja/8858_formfactor.md)・[ADX-BUS-SPEC-v5.0](../../../../../docs/spec/ADX_PINOUT.md)
- **部品棚（SSOT）**: [parts_db/parts.sqlite](../parts_db/parts.sqlite)（42 品番・原本 PDF 42/42 SHA 一致・EasyEDA ピン/フットプリント/3D 42/42 実測済・異常 0）
- **共通ライブラリ**: [ADX Reducer Pad Library](../../../../library/reducer_pad/README.md)（`adx_reducer_pad.elibz` v1.1.0 / `76cc94e4`）
- **参照公式一次回路**: WIZnet `W5500` Datasheet v1.1.0 ＋ WIZnet 公式 `W5500-EVB-Pico` / `W5500-io` リファレンス回路図、TI `TPS54202` Datasheet Table 2、TI `TPS7B6950` Datasheet (SLVSDI2 Fig.19)、TI `SN74LVC1T45` Datasheet (SCES515I)、XINGLIGHT `XL-5050RGBC-WS2812B` Datasheet、HanRun `HR911105A`・Cosmo `KAQY212A`・Dorabo `DB142R-5.08-2P-GN`・HNDZ `MLT-8530` 原本 PDF

---

## 1. 基板基本仕様 ＆ PCBA 製造契約

| 項目 | 確定仕様 | 根拠・狙い |
| :--- | :--- | :--- |
| **フォームファクタ** | **`8858`**（`88.0 × 58.0 mm`, C0 直角, 原点左下 `(0,0)`, M3 4 隅 `76×46 mm`） | 光学マーカー **`M1〜M4`（Official Profile）** 実装 ＋ 3D プリント 3 段光柱固定用 NPTH 穴 × 2（`MH0005/MH0006`, `Φ2.2 mm`） |
| **拡張バス規格** | **`ADX-BUS-SPEC-v5.0`**（20P IDC、`P01`–`P11`、`VBUS 4.5〜5.5V`、Pin 16 GND 防火壁） | `CORE-U v3` と 100% 電気整合。`P06/P07` (I2C) は意図的 N.C. で温存、`P08`–`P11` SPI は `W5500` 完全専有 |
| **スタックアップ** | **2 層 `FR4-TG155` `1.6 mm` `1 oz` OSP**（最小ビア穴径 `>= 0.30 mm`、Bottom テンティング 100%） | `CORE-U v3` と同一コスト帯。2 層 L2 聖域保全で `100BASE-TX` 差動・25MHz 水晶・Buck ループ・絶縁帯を厳格成立 |
| **製造形態** | **JLCPCB Full PCBA（5 枚試作レディ）** | 実部品 78 点 `add_into_bom = true`、`NT*` 4 点 `add_into_bom = false`（BOM/CPL リーク 0 件）。Top 片面 SMT 主体 ＋ 最小 THT 4 点（`CN0101`, `J0501`, `J1201`, `J1501`） |
| **回路構成規模** | **16 親頁 (`S01`–`S16`) / 実部品 78 点（35 使用品番 / 棚 42 品番中） / `NT*` 4 点** | 3M Parent 則厳守（1 頁 1 親）。`VBUS` 直結半導体を 30–45V 耐圧品のみに限定し `SMF12A` と 100% 保護協調 |
| **記名規約** | **`[<Tag>_]<Prefix><PP><EE>`** 100% 準拠（82/82 適合） | 共通フォーマット完全適合。本案件では業界標準に合わせ `Y`（水晶）・`BZ`（ブザー）を公式プレフィックスへ追加宣言 |
| **One Net, One Rule** | **Constraint Region `0`**・全パッド出口幅事前適合証明済 | `NT0201`, `N_NT0301`, `N_NT0302`, `NT1601` の 4 点で `VBUS (1.20mm)`・`3V3/VBUS_LED (0.40mm)`・`W5500 (0.20mm)` を無例外ロック |

---

## 2. 3M Parent 全 16 頁マニフェスト（`S01` 〜 `S16`）

G2（PBP 自律連続生成）は連番（`S01 → S16`）で管理する。全 16 親部品は `parts_db/parts.sqlite` で `max(sch_pin_count, pcb_pad_count) >= 3` を確認済み（`J1201`/`J1501` は SCH 2P / PCB 4P の外部 I/O コネクタ親）。

| Page ID | ページフォルダ | 親部品（`EE=01` / MPN / LCSC） | 実部品 | `NT*` | 意図的 N.C. | 役割（有限区画） |
| :-: | :--- | :--- | :-: | :-: | :--- | :--- |
| **`S01`** | `S01_BUS_IDC20P` | `CN0101` `2.54-2*10P Header` (`C9039`, 20P) | 3 | 0 | `CN0101.9, 10` (I2C 予備) | ADX-BUS v5.0 入口 ＋ `VBUS` TVS (`N_D0101`) ＋ 入口バルク (`C0101`) |
| **`S02`** | `S02_BUCK_TPS54202` | `U0201` `TPS54202DDCR` (`C191884`, 6P) | 11 | **1** (`NT0201`) | `U0201.5` (`EN` 内部 PU) | `VBUS 4.5〜5.5V → Card 3.3V` 2A 同期整流 Buck（TI Table 2 完全準拠） |
| **`S03`** | `S03_ETH_W5500` | `U0301` `W5500` (`C32843`, 48P) | 15 | **2** (`N_NT0301..02`) | `7,12,13,18(VBG),24,26,36,38-42,46,47` | Ethernet コントローラ本体 ＋ `FB0301` AVDD 分離 ＋ `12.4kΩ`/`4.7µF`/`10nF` ＋ `RST` RC |
| **`S04`** | `S04_XTAL_25MHZ` | `Y0401` `X322525MOB4SI` (`C9006`, 4P) | 5 | 0 | なし | `W5500` 25MHz 水晶 ＋ `1MΩ` 帰還 ＋ `0Ω` 直列 ＋ `18pF × 2`（Figure 3 準拠） |
| **`S05`** | `S05_RJ45_HR911105A` | `J0501` `HR911105A` (`C12074`, 14P) | 10 | 0 | `J0501.7` (`NC`) | マグネット内蔵 RJ45 ＋ `49.9Ω × 4` 差動終端 ＋ CT バイパス ＋ LED 制限 ＋ `1nF 2kV` シールド AC 結合 |
| **`S06`** | `S06_LVL_SN74LVC1T45` | `U0601` `SN74LVC1T45DBVR` (`C7843`, 6P) | 7 | 0 | なし | `3.3V→5V` デュアル電源レベルシフタ（両側 `I_off`、電源 `VBUS_LED` は `S16` から受電）＋ `P03`/`B` `10kΩ` PD ＋ `150Ω` ダンピング ＋ `10µF`/`100nF×2` |
| **`S07`** | `S07_LED1_TOP` | `LED0701` `XL-5050RGBC-2812B` (`C2843785`, 4P) | 2 | 0 | なし | 上段パトライト LED1（5050 フルカラー 4kHz PWM）＋ `N_C0701` (`100nF`) |
| **`S08`** | `S08_LED2_MID` | `LED0801` `XL-5050RGBC-2812B` (`C2843785`, 4P) | 2 | 0 | なし | 中段パトライト LED2（5050 フルカラー 4kHz PWM）＋ `N_C0801` (`100nF`) |
| **`S09`** | `S09_LED3_BTM` | `LED0901` `XL-5050RGBC-2812B` (`C2843785`, 4P) | 2 | 0 | `LED0901.2` (`DOU` 終端) | 下段パトライト LED3（5050 フルカラー 4kHz PWM）＋ `N_C0901` (`100nF`) |
| **`S10`** | `S10_BUZZER_MLT8530` | `BZ1001` `MLT-8530` (`C94599`, 4P) | 3 | 0 | `BZ1001.3, 4` (Dummy) | Card `3.3V` 駆動 SMD 電磁パッシブブザー ＋ `BAT54WS` フライバック ＋ `10µF` 局所バイパス |
| **`S11`** | `S11_DRV_BUZZER` | `Q1101` `AO3400A` (`C20917`, 3P) | 3 | 0 | なし | `P02` PWM ブザー駆動 MOSFET ＋ `100Ω` ゲート制限 ＋ `10kΩ` PD |
| **`S12`** | `S12_IO_EXT_SW` | `J1201` `DB142R-5.08-2P-GN` (`C2898709`, 4P) | 5 | 0 | なし | 外部応答／非常停止 SW 2P 端子台 ＋ `PESD3V3L1BA` ＋ `10kΩ` PU ＋ `1kΩ/100nF` RC (`P01/AIN`) |
| **`S13`** | `S13_BMC_PHOTOMOS` | `U1301` `KAQY212A` (`C194713`, 4P) | 2 | 0 | なし | 絶縁 BMC 出力フォトMOS (`3.75kV`) ＋ `150Ω` LED 制限 |
| **`S14`** | `S14_DRV_BMC` | `Q1401` `AO3400A` (`C20917`, 3P) | 3 | 0 | なし | `P04` BMC 駆動 MOSFET（`CORE-U` `3V3` 負荷 `0mA OFF / 0.33mA ON`）＋ `100Ω` 制限 ＋ `10kΩ` 初期 OFF PD |
| **`S15`** | `S15_IO_BMC_OUT` | `J1501` `DB142R-5.08-2P-GN` (`C2898709`, 4P) | 2 | 0 | なし | 絶縁 BMC 出力 2P 端子台（`MAX DC 30V / 250mA`）＋ `SMF33CA` 双方向 TVS 保護 (`BMC_ISO_A/B`) |
| **`S16`** | `S16_LDO_LED5V` | `U1601` `TPS7B6950DBVR` (`C174327`, 5P) | 3 | **1** (`NT1601`) | `U1601.2` (`NC`) | `VBUS_LED` 専用 40V/45V 耐圧 5.0V/150mA 保護 LDO（`SMF12A` 保護協調）＋ `NT1601` (`1.50→0.40mm`) ＋ `4.7µF 50V` / `10µF 25V` |
| **合計** | **全 16 頁** | **35 使用品番（棚 42 品番中）** | **78** | **4** | **22 ピン** | **総配置要素 82 点** |

---

## 3. 主要回路の電気設計根拠（一次 PDF 根拠）

### 3.1 ローカル `3.3V` PoL Buck（`S02`: `TPS54202DDCR`）
- **出力電圧計算（$V_{\text{REF}} = 0.596\,\text{V}$）**: `R0201 = 100 kΩ 1%` (`C25803` Basic)、`R0202 = 22 kΩ 1%` (`C31850` Basic) → $V_{\text{OUT}} = 3.305\,\text{V}$ (`+0.15%`, 最悪 `3.170〜3.444 V`)。
- **TI Datasheet Table 2（3.3 V 推奨値）完全整合**: `N_L0201 = 10 µH` (`WPN4020H100MT` `Isat min 2.80A / Irms min 2.00A`)、`N_C0204 + N_C0205 = 22 µF × 2 = 44 µF`、`N_C0207 = 56 pF C0G`、`N_C0203 = 100 nF` (BOOT)、`U0201.5 (EN)` は内部プルアップ（TI §7.3.5）のため意図的 N.C.。

### 3.2 `W5500` ＋ `HR911105A` 有線 Ethernet（`S03`–`S05`）
- **W5500 必須ピン契約（Datasheet v1.1.0 Page 8–11）**: `Pin 10 (EXRES1) = 12.4 kΩ 1%`、`Pin 18 (VBG) = FLOAT (NC)`、`Pin 20 (TOCAP) = 4.7 µF`、`Pin 22 (1V2O) = 10 nF`、`Pin 23 (RSVD) = GND`、`PMODE[2:0] = 111`、`Pin 37 (RSTn) = ADX_P05_W5500_RST`（FW 起動時 `>= 1 ms` LOW 駆動必須）。
- **100BASE-TX Separate-CT 差動終端**: `HR911105A` は `TCT (P4) = 3V3_AVDD`・`RCT (P5) = ETH_RX_CT (100nF→GND)` 独立、`P8 (CHS GND) = GND`、`SH1/SH2` は `C0503 (1nF 2kV)` で AC 結合、LED は `P9=GrnA / P10=GrnK (LINKLED)`・`P12=YelA / P11=YelK (ACTLED)`。

### 3.3 1 列 3 段フルカラーパトライト LED・レベルシフタ・保護 5.0V LDO（`S06`–`S09`, `S16`）
- **LED 系統専用 40V/45V 耐圧 5.0V LDO（`S16`: TI `TPS7B6950DBVR` `C174327`, SLVSDI2 Fig.19 準拠）**:
  - `VBUS`（`POWER_2A`）→ `NT1601 (ADX_RED_150_040)` → `VBUS_LED_IN`（`N_C1601 = 4.7 µF 50V X7R`, `19.9V/50V = 39.8%`）→ `U1601 (TPS7B6950DBVR)` → `VBUS_LED`（`N_C1602 = 10 µF 25V X5R`、出力総実効容量 `~12.3 µF ∈ [2.2, 100] µF`）。Pin 2 (`NC`) は意図的 N.C.（緑 `×`）、Pin 3 & 4 は両方 `GND`。
  - **`S01` `SMF12A` との完全保護協調**: `VBUS` に直結する半導体は `TPS54202`（`30V` AMR）と `TPS7B6950`（`45V` AMR）のみとなり、`SMF12A` クランプ `19.9V` および活線挿抜 LC リンギング（`7.5–8.8V`）を完全吸収。
  - **動作電圧・熱余裕**: `VBUS = 5.5V` 時も `VBUS_LED <= 5.15V`（`XL-5050` `5.5V` AMR へ `+0.35V` 余裕、`SN74LVC1T45` `6.5V` AMR へ `+1.35V` 余裕）。`VBUS = 4.5V`・全白 `108.9 mA` 最悪ドロップアウト時（`<= 871 mV`）も `VBUS_LED >= 3.63V >= 3.50V`。全白連続発熱は `(5.5-5.0)×0.109 = 54.5 mW`（`ΔTJ ≈ +11.5℃`）。
- **デュアル電源レベルシフタ（`S06`: TI `SN74LVC1T45DBVR` `C7843`）**:
  - `VCCA = 3V3`（`N_C0601 = 100 nF`）、`VCCB = VBUS_LED`（`S16` から受電、`N_C0602 = 100 nF` ＋ `C0603 = 10 µF` 局所バルク）、`DIR = 3V3`（`A → B` 固定）。
  - `A`（`ADX_P03_LED_DATA`）へ **`R0601 = 10 kΩ` PD**（`ADX-BUS v5.0` §4.3.2 必須・リセット時 LOW 固定）。
  - `B`（`LED_DIN_5V_RAW`）へ **`R0603 = 10 kΩ` PD**（`TPS54202` ソフトスタート中の `VCCA=0V` / `U0601` `I_off` Hi-Z 期間にも下流 `LED0701.DI` を確実に `0 V`＝RESET 状態へ固定）＋ **`R0602 = 150 Ω` 直列ダンピング**（`5.5V / 150Ω = 36.7 mA < 50 mA` 出力保護、`τ ≈ 2.3 ns << 300 ns`）→ `LED_DIN_5V`。
  - 両側 `I_off <= ±2 µA` により、`CORE-U 3V3` / `Card 3V3` / `VBUS` のいかなる電源投入順序・片側無給電でも逆流ゼロ。
- **1 列 3 段 5050 フルカラー LED（`S07`–`S09`: XINGLIGHT `XL-5050RGBC-2812B` `C2843785`）**:
  - `VDD = 3.5〜5.5 V`（`VBUS 4.5〜5.5 V` 完全適合）、`-40〜+85℃`、`12 mA/ch`（1 個最大 `36 mA`、3 段全白でも **`108 mA / 0.55 W`**）、`4 kHz` PWM（フリッカーレス）、内蔵 POR（電源投入時完全消灯）。
  - 各 LED に `100 nF 50V X7R` バイパス（`N_C0701 / N_C0801 / N_C0901`）を直近配置。
  - デイジーチェーン：`LED_DIN_5V → LED0701 (TOP) → LED1_TO_LED2 → LED0801 (MID) → LED2_TO_LED3 → LED0901 (BTM)`、`LED0901.2 (DOU)` は意図的 N.C.（緑 `×`）。
  - `ATtiny1616` 10 MHz（100 ns/clk）適合：`0` コード = 3 clk (`300 ns`, 規格 `200–410 ns` 中央)、`1` コード = 7 clk (`700 ns`, 規格 `640–1000 ns` 中央)、`RESET >= 100 µs` LOW。3 個＝72 bit＝送信時間わずか **`90 µs`**。

### 3.4 ブザー・外部スイッチ入力・絶縁 BMC 出力（`S10`–`S15`）
- **ブザー (`S10`–`S11`: `BZ1001` `MLT-8530` ＋ `Q1101` `AO3400A`)**: Card `3V3` 駆動（`2.5〜4.5 Vo-p` 適合）＋ `N_D1001 (BAT54WS)` フライバック ＋ `C1001 (10 µF)` ＋ `R1102 (10 kΩ PD 前段)` ＋ `R1101 (100 Ω)`（`ADX_P02_BUZZER`, `TCB1 WO 2.7 kHz`）。
- **外部応答スイッチ (`S12`: `J1201` `DB142R-5.08-2P-GN`)**: `R1201 (10 kΩ PU)` ＋ `N_D1201 (PESD3V3L1BA)` ＋ `R1202 (1 kΩ)` ＋ `C1201 (100 nF)` → `ADX_P01_EXT_SW`（`AIN`）。
- **絶縁 BMC 出力 (`S13`–`S15`: `U1301` `KAQY212A` ＋ `Q1401` `AO3400A` ＋ `J1501` `DB142R-5.08-2P-GN`)**:
  - 一次側：`3V3 → R1301 (150 Ω) → U1301.1/2 → Q1401 → GND`（`IF ≈ 14 mA`、`CORE-U 3V3` 負荷 `0 mA OFF / 0.33 mA ON`）。`R1402 (10 kΩ PD)` でリセット時フェイルセーフ OPEN。
  - 二次側：`U1301.4/3 → J1501.1/2`（`N_D1501 = SMF33CA` 並列、`Vc = 53.3 V < 60 V`）。`KAQY212A` Fig.1 の `+70℃` 連続定格（`~275 mA`）に整合させ、シルク連続定格表記を **`MAX DC 30V / 250mA`** とする。

---

## 4. 真の `One Net, One Rule` ＆ パッド幅事前適合証明（Constraint Region 0）

全ネットの目標幅と `parts_db/parts.sqlite` 実測最小パッド幅を事前突合した結果、**`NT*` 4 点の設置により全ネットの出口幅ブロッカーは 0 件** である。

| NetClass | 最小幅 / 目標幅 | 離隔 (`Track-Track`) | 最小ビア穴径 | 主な所属ネット | 接続パッド最小実測幅 | 判定 |
| :--- | :---: | :---: | :---: | :--- | :---: | :-: |
| **`POWER_2A`** | `1.20 mm` / `1.50 mm` | `0.25 mm` | `0.30 mm` | `VBUS` | `1.199` (`N_D0101` 長辺) / `1.349` (`C0101`) / `1.500` (`NT*`) | **PASS** |
| **`POWER_3V3`** | `0.40 mm` / `0.50 mm` | `0.20 mm` | `0.30 mm` | `VBUS_BUCK_IN`, `BUCK_SW`, `3V3`, `3V3_AVDD`, `VBUS_LED_IN`, `VBUS_LED` | **`0.400 mm`** (`NT*.2` `0.400`, **`U1601` `0.490`**, `U0201` `0.531`, `U0601` `0.599`, `LED*` `1.001`, `R*/C*` `>=0.800`) | **PASS** |
| **`POWER_W5500`** | `0.20 mm` / `0.25 mm` | `0.18 mm` | `0.30 mm` | `3V3_W5500_VDD`, `3V3_W5500_AVDD`, `W5500_TOCAP`, `W5500_1V2O` | **`0.200 mm`** (`N_NT0301/02.2` `0.200`, `U0301` `0.269`) | **PASS** |
| **`ETH_DIFF`** | `0.20 mm` / `0.22 mm` | `0.20 mm` *(ペア内)* / `0.30 mm` *(他線)* | `0.30 mm` | `ETH_TXP`, `ETH_TXN`, `ETH_RXP`, `ETH_RXN` | **`0.269 mm`** (`U0301`), `0.808` (`R*`), `1.600` (`J0501`) | **PASS** |
| **`XTAL_25M`** | `0.20 mm` / `0.22 mm` | `0.30 mm` | `0.30 mm` | `W5500_XI`, `W5500_XO`, `XTAL_XO_PIN` | **`0.269 mm`** (`U0301`), `1.199` (`Y0401`) | **PASS** |
| **`COPLANAR_SIG`** | `0.25 mm` / `0.25 mm` | `0.25 mm` | `0.30 mm` | `ADX_P01_EXT_SW`, `ADX_P02_BUZZER` | **`0.808 mm`** (`R*`), `1.524` (`CN0101`) | **PASS** |
| **`SPI_5MHZ`** | `0.20 mm` / `0.25 mm` | `0.20 mm` | `0.30 mm` | `ADX_P08_W5500_CS`, `ADX_P09_SPI_MOSI`, `ADX_P10_SPI_MISO`, `ADX_P11_SPI_SCK` | **`0.269 mm`** (`U0301`), `1.524` (`CN0101`) | **PASS** |
| **`STD_SIG`** | `0.20 mm` / `0.25 mm` | `0.18 mm` | `0.30 mm` | `ADX_P03_LED_DATA`, `LED_DIN_5V`, `LED1_TO_LED2`, `LED2_TO_LED3`, `BUZZER_*`, `BMC_*`, `RST`, `FB`, RJ45 LED 等 | **`0.269 mm`** (`U0301`), `0.599` (`U0601`), `0.650` (`Q*`), `1.001` (`LED*`) | **PASS** |
| **`BMC_ISO`** | `0.40 mm` / `0.50 mm` | **`0.40 mm`** *(一次側へは `>= 2.0 mm` 聖域)* | `0.30 mm` | `BMC_ISO_A`, `BMC_ISO_B` | **`1.199 mm`** (`N_D1501`), `1.600` (`U1301`), `2.301` (`J1501`) | **PASS** |
| **`ETH_SHIELD`** | `0.50 mm` / `0.80 mm` | `0.30 mm` | `0.30 mm` | `ETH_SHIELD` | **`1.486 mm`** (`C0503`), `1.600+` (`J0501.SH*`) | **PASS** |
| **`GND`** | ベタ / `0.40 mm` | `0.20 mm` | `0.30 mm` | `GND`（L2 基準全面ベタ、絶縁帯・禁止帯くり抜き） | — | **PASS** |

---

## 5. クロスページ NetPort 契約表（全 25 信号ポート ＋ 4 グローバル電源）

グローバル電源フラグは **`GND`・`VBUS`・`3V3`・`3V3_AVDD`** の 4 本に限定し、その他の跨ぎ信号はすべて明示的 NetPort で 100% 対称閉合させる。

| ネット名 | 送出頁 (`OUT` / `BI`) | 受取頁 (`IN` / `BI`) | 機能・NetClass |
| :--- | :--- | :--- | :--- |
| `ADX_P01_EXT_SW` | `S12` (`OUT`) | `S01` (`IN`) | 外部応答/非常停止 SW 入力 (`P01 / AIN`, `COPLANAR_SIG`) |
| `ADX_P02_BUZZER` | `S01` (`OUT`) | `S11` (`IN`) | ブザー PWM 駆動 (`P02 / TCB1`, `COPLANAR_SIG`) |
| `ADX_P03_LED_DATA` | `S01` (`OUT`) | `S06` (`IN`) | 1 線シリアル RGB データ (`P03`, 10kΩ PD 必須, `STD_SIG`) |
| `ADX_P04_BMC_CTRL` | `S01` (`OUT`) | `S14` (`IN`) | 絶縁 BMC 出力制御 (`P04`, 10kΩ PD 必須, `STD_SIG`) |
| `ADX_P05_W5500_RST` | `S01` (`OUT`) | `S03` (`IN`) | `W5500` ハードウェアリセット (`P05` 直結, `STD_SIG`) |
| `ADX_P08_W5500_CS` | `S01` (`OUT`) | `S03` (`IN`) | `W5500` SPI CS (`P08`, `SPI_5MHZ`) |
| `ADX_P09_SPI_MOSI` | `S01` (`OUT`) | `S03` (`IN`) | SPI MOSI (`W5500` 完全専有, `SPI_5MHZ`) |
| `ADX_P10_SPI_MISO` | `S03` (`OUT`) | `S01` (`IN`) | SPI MISO (`W5500` 完全専有, `SPI_5MHZ`) |
| `ADX_P11_SPI_SCK` | `S01` (`OUT`) | `S03` (`IN`) | SPI SCK (`W5500` 完全専有, `SPI_5MHZ`) |
| `W5500_XI`, `W5500_XO` | `S04` (`BI`) | `S03` (`BI`) | 25MHz 水晶発振線 (`XTAL_25M`) |
| `ETH_TXP`, `ETH_TXN` | `S03` (`OUT`) | `S05` (`IN`) | 100BASE-TX 送信差動ペア (`ETH_DIFF`) |
| `ETH_RXP`, `ETH_RXN` | `S05` (`OUT`) | `S03` (`IN`) | 100BASE-TX 受信差動ペア (`ETH_DIFF`) |
| `W5500_LINKLED`, `W5500_ACTLED` | `S03` (`OUT`) | `S05` (`IN`) | RJ45 Green/Yellow LED カソード駆動 (`STD_SIG`) |
| `VBUS_LED` | `S16` (`OUT`, `U1601.5`) | `S06`, `S07`, `S08`, `S09` (`IN`) | 3 段パトライト LED ＋ レベルシフタ共通 5.0V 安定化電源幹線 (`POWER_3V3`) |
| `LED_DIN_5V` | `S06` (`OUT`) | `S07` (`IN`) | レベル変換済 5V 800kbps データ入力 (`STD_SIG`) |
| `LED1_TO_LED2` | `S07` (`OUT`) | `S08` (`IN`) | デイジーチェーン LED1 → LED2 (`STD_SIG`) |
| `LED2_TO_LED3` | `S08` (`OUT`) | `S09` (`IN`) | デイジーチェーン LED2 → LED3 (`STD_SIG`) |
| `BUZZER_N` | `S10` (`OUT`) | `S11` (`IN`) | `MLT-8530` ローサイド駆動 (`STD_SIG`) |
| `BMC_LED_K` | `S13` (`OUT`) | `S14` (`IN`) | `KAQY212A` 一次側 LED ローサイド駆動 (`STD_SIG`) |
| `BMC_ISO_A`, `BMC_ISO_B` | `S13` (`OUT`) | `S15` (`IN`) | `KAQY212A` 3.75kV 絶縁出力 → `J1501` 端子台 (`BMC_ISO`) |

---

## 6. 2 層 EMC・絶縁聖域・機構契約（G4〜G7 への引継ぎ）

1. **L2（Bottom）基準 GND 聖域 ①（高速・発振・スイッチング）**:
   - `ETH_TX± / ETH_RX±`、`Y0401`（25MHz 水晶）、および `U0201 / N_L0201`（Buck 高 di/dt ループ）の直下 L2 GND プレーンは一切分断しない。
2. **L2/L1 絶縁聖域 ②（`BMC_OUT` 3.75 kV 絶縁境界）**:
   - `U1301 (KAQY212A)` のパッド中央線（一次側 `Pin 1/2` と二次側 `Pin 3/4` の間・スパン `9.76 mm`）を境に、`J1501`・`N_D1501`・`BMC_ISO_A/B` を含む **二次側領域の表裏（L1/L2）から `GND` ベタおよび全一次側信号を `>= 2.0 mm` 以上完全離隔（くり抜き）** する。
3. **機構・I/O Edge 実寸制約（1 列 3 段パトライト確定）**:
   - `8858` §3.1 標準 Prohibited Area 8 領域 100% 保全 ＋ 光学マーカー `M1〜M4`（`(6,44) / (82,44) / (6,14) / (82,14)` 各 `6×6 mm`）。
   - `LED0701 / LED0801 / LED0901`（`XL-5050RGBC-2812B`, `5.0×5.0 mm`, `pad_bbox X=4.0 mm`）を I/O Edge 左側（`X = 11.5 〜 28.9 mm`）に **ピッチ `6.2 mm`（`1.2 mm` 遮光リブ × 2）で 1 列 3 段配置**（`X = 14.0, 20.2, 26.4 mm`）。
   - `J0501 (HR911105A)` は中心 **`X <= 67.5 mm`** で配置し右下 M3 禁止帯（`X = 77.0 mm`）を完全回避。
   - `J1201` / `J1501`（`DB142R-5.08-2P-GN`, 実幅 `12.70 mm`）は間に `>= 1.8 mm` の分離 Gap を確保。
   - 3D プリント 3 段光柱固定用の **NPTH 穴 × 2（`MH0005 / MH0006`, `Φ2.2 mm`）** を光柱周辺・`SPACE` 帯へ配置（G4 にて確定）。
