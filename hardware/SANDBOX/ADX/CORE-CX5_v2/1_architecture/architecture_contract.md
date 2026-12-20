<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 アーキテクチャ契約書（`CORE-CX5_v2` / ANDON 開発 v0.5）

- **作成日**: 2026-12-20
- **ステータス**: **`REVIEW_READY`（人間レビュー・`1_architecture/approval.md` 承認待ち）**
- **上位フレームワーク**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md) ＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.5**）
- **適用規約**: [`pbp_rules.md`](../../../../archive/memo/pbp/pbp_rules.md) ＋ [`pbp_naming_convention.md`](../../../../archive/memo/pbp/pbp_naming_convention.md)（`[<Tag>_]<Prefix><PP><EE>`）
- **ターゲット仕様（SSOT）**: [`hardware/CORE-CX5/rev2/concept.md`](../../../../CORE-CX5/rev2/concept.md)・[8858 Form Factor (`v0.2`)](../../../../../docs/ja/8858_formfactor.md)・[`ADX-BUS-SPEC-v5.0`](../../../../../docs/spec/ADX_PINOUT.md)・[`ch32x035.md`](../../../../../docs/spec/mcu_mapping/ch32x035.md)
- **部品棚（G0 凍結済）**: [`parts_db/parts.sqlite`](../parts_db/parts.sqlite)（21 active / 22 total, SHA-256 先頭 16: `fb48765cd625337a`）
- **共通ライブラリ**: [`adx_reducer_pad.elibz`](../../../../library/reducer_pad/easyeda/adx_reducer_pad.elibz)（v1.1.0 / `76cc94e4`）

---

## 1. 基板基本仕様 ＆ 製造契約

| 項目 | 確定仕様 | 備考 |
| :--- | :--- | :--- |
| **フォームファクタ** | **`8858 Form Factor v0.2`** | `88.0 × 58.0 mm`, 四隅 **`R = 4.0 mm`**, M3 `76.0 × 46.0 mm`（`Φ7.0` ワッシャ円） |
| **拡張バス規格** | **`ADX-BUS-SPEC-v5.0`** | 20P Right-Angle Box Header **`C9144`** at `(44.0, 47.0) mm`, `rot=180°` |
| **スタックアップ** | 2 層 `FR4` `1.6 mm` `1 oz` **OSP** | コスト最優先。むき出しテストパッド禁止（SDI は `1×4P` ヘッダ `C2905435` 実装） |
| **製造形態** | **Full PCBA（JLCPCB 経済型 SMT / 民生グレード）** | 全実部品 `add_into_bom = true`、`NT*` 全 5 点 `add_into_bom = false` |
| **回路構成規模** | **11 親頁 (`S01`–`S11`) / 34 実部品 / 7 点 `NT*`（計 41 要素）** | 全 11 親部品が `max(sch_pin, pcb_pad) >= 3` を満たす（v1.1: `NT0101/0102` 追加） |
| **記名規約** | **`[<Tag>_]<Prefix><PP><EE>`** 完全準拠 | 全親 `EE=01`、`N_` タグ **8 点（20.5% — 推奨 20〜35% ど真ん中）** |
| **`One Net, One Rule`** | **Constraint Region 0**・全ビア最小穴径 `>= 0.30 mm` | `parts.sqlite` 実測パッド幅に基づき `NT*` 5 点を G1 で先置き |

---

## 2. 3M Parent 全 11 頁マニフェスト（`S01` 〜 `S11`）

ページ番号 `S01`〜`S11` は機能ブロック（Zone）の固定住所。G2 での着手順序（`Schematic Ranking #01→#11`）は G2 入口で確定する。

| Page ID | ページフォルダ | 親部品（`EE=01` / MPN / LCSC） | 実部品 | `NT*` | 役割（有限区画） |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S01`** | `S01_USB_POW_6P` | `J0101` `HH 6P TYPE-C` (`C52711237`) | 3 | **2** (`NT0101`, `NT0102`) | 電源 6P Type-C 入力 ＋ 独立 `CC1/CC2` `5.1kΩ` ＋ `A9/B9` `NT*` 分離 |
| **`S02`** | `S02_EFUSE_SY6280` | `U0201` `SY6280AAAC` (`C207620`) | 5 | **2** (`NT0201`, `NT0202`) | `5V/2A` 過電流制限＆逆流阻止 ＋ `RSET 3.3kΩ` ＋ `10µF` IN/OUT ＋ `EN` PD `10kΩ` |
| **`S03`** | `S03_SW_POW` | `SW0301` `MSK12C02` (`C431540`) | 1 | **1** (`NT0301`) | 前面電源スライド SW（`RESET` 兼用：`EN` を `SW_POW_VIN` / `GND` 切替） |
| **`S04`** | `S04_LDO_ME6211` | `U0401` `ME6211C33M5G-N` (`C82942`) | 6 | **1** (`NT0401`) | 最安 `3.3V/500mA` LDO（`CE→VIN`, `1µF` IN/OUT, `100nF` OUT）＋ `PWR` 緑 LED (`R0401`, `LED0401`) |
| **`S05`** | `S05_USB_COM_16P` | `J0501` `UC09-0B16F00P11` (`C36936538`) | 3 | 0 | 通信 16P Type-C（**`USB_COM_VBUS` は本体電源と完全絶縁**）＋ 独立 `CC1/CC2` `5.1kΩ` |
| **`S06`** | `S06_USB_COM_ESD` | `U0601` `USBLC6-2SC6` (`C2827654`) | 2 | 0 | **案 A**：`Pin 5` へ `USB_COM_VBUS` ＋ 直近 `N_C0601 (100nF)` のみ接続 |
| **`S07`** | `S07_MCU_CH32X035` | `U0701` `CH32X035G8U6` (`C7437027`, 29P) | 8 | **1** (`NT0701`) | メイン MCU（`100nF`＋`4.7µF`、`USER1/2` 黄 LED×2＋`1kΩ`×2、`SWDIO` `10kΩ` PU） |
| **`S08`** | `S08_SW_UF2_BOOT` | `SW0801` `TS-1086EV-AR03526` (`C720474`) | 2 | 0 | 前面 `UF2 BOOT` SW（`PC0`→`GND`, `10kΩ` PU `R0801`） |
| **`S09`** | `S09_SW_ROM_BOOT` | `SW0901` `TS-1086EV-AR03526` (`C720474`) | 2 | 0 | 前面 `ROM ISP BOOT` SW（`PC17/UDP`←`1kΩ` `R0901`←`3V3`） |
| **`S10`** | `S10_BUS_IDC20P` | `CN1001` `2.54-2*10PBent Header` (`C9144`) | 1 | 0 | `ADX-BUS-SPEC-v5.0` 20P Right-Angle Box Header |
| **`S11`** | `S11_DBG_SDI_4P` | `J1101` `KH-2.54PH180-1X4P-L11.5` (`C2905435`) | 1 | 0 | OSP 対応オンボード `1×4P` ストレート SDI ヘッダ（`3V3 / GND / SWDIO / SWCLK`） |
| **合計** | **全 11 頁** | **全 21 active 品番のうち 19 使用** *(予備: `C4190`, `C28323`→使用)* | **34** | **7** | 総要素 **41**（実部品 34 ＋ `NT*` 7） |

*(v1.1 更新：G3 パッド幅全数監査のブロッカー検出に基づき、`S01` の `J0101.A9/B9` [`0.701 mm`] へ `NT0101/NT0102` [`ADX_RED_150_070`] を追加。BOM・実部品数は 34 のまま不変。)*

---

## 3. 全 39 要素リスト（初期記名規約 `[<Tag>_]<Prefix><PP><EE>` 100% 適合）

正規表現：`^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$`（タグ除去ベース `<Prefix><PP><EE>` は全 39 要素で一意）。

| Ref | 頁 | LCSC | 値 / MPN | BOM | 接続要点 / 配置制約 |
| :---: | :-: | :---: | :--- | :-: | :--- |
| **`J0101`** | `S01` | `C52711237` | `HH 6P TYPE-C` | Y | `A9`=`USB_POW_VBUS_PINA`, `B9`=`USB_POW_VBUS_PINB`, `A5`=`USB_POW_CC1`, `B5`=`USB_POW_CC2`, `A12/B12/7`=`GND` |
| **`NT0101`** | `S01` | *(Lib)* | `ADX_RED_150_070` | **N** | `USB_POW_VBUS` (`1.50`) → `USB_POW_VBUS_PINA` (`0.70`) ⇒ `J0101.A9`（v1.1 追加） |
| **`NT0102`** | `S01` | *(Lib)* | `ADX_RED_150_070` | **N** | `USB_POW_VBUS` (`1.50`) → `USB_POW_VBUS_PINB` (`0.70`) ⇒ `J0101.B9`（v1.1 追加） |
| **`R0101`** | `S01` | `C23186` | `5.1kΩ 1%` (0603, Basic) | Y | `USB_POW_CC1` ↔ `GND`（独立 Rd） |
| **`R0102`** | `S01` | `C23186` | `5.1kΩ 1%` (0603, Basic) | Y | `USB_POW_CC2` ↔ `GND`（独立 Rd） |
| **`U0201`** | `S02` | `C207620` | `SY6280AAAC` | Y | `1=OUT`, `2=GND`, `3=ISET`, `4=EN`, `5=IN`（**放熱銅箔必須**） |
| **`R0201`** | `S02` | `C22978` | `3.3kΩ 1%` (0603, Basic) | Y | `U0201.3 (ISET)` ↔ `GND`（`I_LIM = 6800/3300 = 2.06A` typ） |
| **`R0202`** | `S02` | `C25804` | `10kΩ 1%` (0603, Basic) | Y | `POW_SW_EN` ↔ `GND`（切替中フローティング防止） |
| **`N_C0201`** | `S02` | `C15850` | `10µF 25V` (0805, Basic) | Y | `USB_POW_VBUS` ↔ `GND`（`U0201.5` 直近推奨） |
| **`N_C0202`** | `S02` | `C15850` | `10µF 25V` (0805, Basic) | Y | `VBUS` ↔ `GND`（`U0201.1` 直近推奨） |
| **`NT0201`** | `S02` | *(Lib)* | `ADX_RED_150_040` | **N** | `USB_POW_VBUS` (`1.50`) → `USB_POW_VBUS_IN_IC` (`0.40`) ⇒ `U0201.5` |
| **`NT0202`** | `S02` | *(Lib)* | `ADX_RED_150_040` | **N** | `VBUS` (`1.50`) → `VBUS_OUT_IC` (`0.40`) ⇒ `U0201.1` |
| **`SW0301`** | `S03` | `C431540` | `MSK12C02` | Y | `1=SW_POW_VIN` (ON), `2=POW_SW_EN`, `3=GND` (OFF), `4=GND` (シェル) |
| **`NT0301`** | `S03` | *(Lib)* | `ADX_RED_150_025` | **N** | `USB_POW_VBUS` (`1.50`) → `SW_POW_VIN` (`0.25`) ⇒ `SW0301.1` |
| **`U0401`** | `S04` | `C82942` | `ME6211C33M5G-N` | Y | `1=VIN`, `2=VSS`, `3=CE` (`VIN` 直結), `4=NC` (緑 `×`), `5=VOUT` |
| **`N_C0401`** | `S04` | `C28323` | `1µF 50V` (0805, Basic) | Y | `VBUS_LDO_IN` ↔ `GND`（`U0401.1` 直近） |
| **`N_C0402`** | `S04` | `C28323` | `1µF 50V` (0805, Basic) | Y | `3V3` ↔ `GND`（`U0401.5` 直近） |
| **`N_C0403`** | `S04` | `C14663` | `100nF 50V` (0603, Basic) | Y | `3V3` ↔ `GND`（`U0401.5` 直近 HF バイパス） |
| **`R0401`** | `S04` | `C21190` | `1kΩ 1%` (0603, Basic) | Y | `3V3` ↔ `LED_PWR_A` |
| **`LED0401`** | `S04` | `C2297` | `KT-0805G` (緑, Basic) | Y | `1(A)=LED_PWR_A`, `2(K)=GND`（通電表示） |
| **`NT0401`** | `S04` | *(Lib)* | `ADX_RED_150_040` | **N** | `VBUS` (`1.50`) → `VBUS_LDO_IN` (`0.40`) ⇒ `U0401.1/3`, `N_C0401.1` |
| **`J0501`** | `S05` | `C36936538` | `UC09-0B16F00P11` | Y | `A4/A9/B4/B9`=`USB_COM_VBUS`（**絶縁**）, `A6/B6`=`USB_DP`, `A7/B7`=`USB_DN`, `A5/B5`=CC, `A8/B8`=NC, `A1/A12/B1/B12/17-20`=`GND` |
| **`R0501`** | `S05` | `C23186` | `5.1kΩ 1%` (0603, Basic) | Y | `USB_COM_CC1` ↔ `GND`（独立 Rd） |
| **`R0502`** | `S05` | `C23186` | `5.1kΩ 1%` (0603, Basic) | Y | `USB_COM_CC2` ↔ `GND`（独立 Rd） |
| **`U0601`** | `S06` | `C2827654` | `USBLC6-2SC6` | Y | `1/6=USB_DN (I/O1)`, `3/4=USB_DP (I/O2)`, `2=GND`, **`5=USB_COM_VBUS`（案 A）**（※保護配置順 `J0501 → U0601 → U0701`） |
| **`N_C0601`** | `S06` | `C14663` | `100nF 50V` (0603, Basic) | Y | `USB_COM_VBUS` ↔ `GND`（`U0601.5` 直近・本体電源とは完全絶縁） |
| **`U0701`** | `S07` | `C7437027` | `CH32X035G8U6` | Y | `2=VDD (3V3_MCU)`, **`29=EPAD (GND)`**, `16(PB1/PB5)` および未使用ピン = NC |
| **`N_C0701`** | `S07` | `C14663` | `100nF 50V` (0603, Basic) | Y | `3V3_MCU` ↔ `GND`（`U0701.2` 直近） |
| **`N_C0702`** | `S07` | `C29823` | `4.7µF 50V` (1206, Basic) | Y | `3V3` ↔ `GND`（`NT0701` 手前・`U0701` バルク） |
| **`R0701`** | `S07` | `C21190` | `1kΩ 1%` (0603, Basic) | Y | `MCU_LED1 (PB6)` ↔ `LED_USER1_A` |
| **`LED0701`** | `S07` | `C2296` | `KT-0805Y` (黄, Basic) | Y | `1(+)=LED_USER1_A`, `2(-)=GND`（Active-HIGH, PWM 可） |
| **`R0702`** | `S07` | `C21190` | `1kΩ 1%` (0603, Basic) | Y | `MCU_LED2 (PB7)` ↔ `LED_USER2_A` |
| **`LED0702`** | `S07` | `C2296` | `KT-0805Y` (黄, Basic) | Y | `1(+)=LED_USER2_A`, `2(-)=GND`（Active-HIGH, PWM 可） |
| **`R0703`** | `S07` | `C25804` | `10kΩ 1%` (0603, Basic) | Y | `SDI_SWDIO (PC18)` ↔ `3V3`（弱プルアップ） |
| **`NT0701`** | `S07` | *(Lib)* | `ADX_RED_040_020` | **N** | `3V3` (`0.40`) → `3V3_MCU` (`0.20`) ⇒ `U0701.2`, `N_C0701.1` (QFN-28 `0.201mm` パッド整合) |
| **`SW0801`** | `S08` | `C720474` | `TS-1086EV-AR03526` | Y | `1=UF2_BOOT (PC0)`, `2=GND`, `3/4/5=GND`（シェル固定） |
| **`R0801`** | `S08` | `C25804` | `10kΩ 1%` (0603, Basic) | Y | `UF2_BOOT (PC0)` ↔ `3V3`（プルアップ） |
| **`SW0901`** | `S09` | `C720474` | `TS-1086EV-AR03526` | Y | `1=3V3`, `2=ROM_BOOT_SW`, `3/4/5=GND`（シェル固定・F-02 反映） |
| **`R0901`** | `S09` | `C21190` | `1kΩ 1%` (0603, Basic) | Y | `ROM_BOOT_SW` ↔ `USB_DP (PC17)`（**`U0701.27` 直近配置**・SW 容量/ESD 隔離） |
| **`CN1001`** | `S10` | `C9144` | `2.54-2*10PBent Header` | Y | `ADX-BUS-SPEC-v5.0` 全 20 ピン（[`ch32x035.md`](../../../../../docs/spec/mcu_mapping/ch32x035.md) 準拠） |
| **`J1101`** | `S11` | `C2905435` | `KH-2.54PH180-1X4P-L11.5` | Y | `1=3V3`, `2=GND`, `3=SDI_SWDIO (PC18)`, `4=SDI_SWCLK (PC19)` |

> **注記（G2 入口確認事項）**:
> - `U0601` (`USBLC6-2SC6`): `J0501` から `U0601`（`I/O1 = 1/6`, `I/O2 = 3/4`）を通過して `U0701.26 (PC16/UDM)`・`U0701.27 (PC17/UDP)` へ繋ぐ。`USB_RAW_DP`/`DN` を `U0601` でパススルー接続する（1 ネットでも可だが `One Net, One Rule` 上は `USB_DP`・`USB_DN` のまま保護配置順 `J0501 → U0601 → U0701` を厳守する）。
> - `N_C0701`/`N_C0702` は `3V3_MCU`（`0.20 mm`）または `3V3` 側のどちらでも可。**推奨：`NT0701` の手前（`3V3`）に `N_C0702 (4.7µF 1206)` を置き、直後（`3V3_MCU`）に `N_C0701 (100nF 0603)` を `U0701.2` 直近配置する**と、`1206` の太いパッドと `QFN-28` の細いピンが美しく両立する！
> - `C720474` の EasyEDA シンボル／フットプリント上の `1〜5` と実接触ピン (`1-2` 接点, `3/4/5` シェル) の対応は、**G2 `S08` 着手時に最終確認**する。
> - `U0701` の `PC16`/`PC17` は **1 つの USBFS ポート** なので、`ROM_BOOT_SW`（`R0901 = 1kΩ` to `3V3`）は電源投入時のみ押下される前提（`PC17` の `3.3V` 絶対最大 `3.6V` 以下で完全安全）。

---

## 4. 真の `One Net, One Rule` ＆ パッド幅事前適合表（Constraint Region 0）

| NetClass | 最小幅 / 目標幅 | 最小ビア | 主な所属ネット | 接続パッド最小幅（実測） | 判定 |
| :--- | :---: | :---: | :--- | :---: | :-: |
| **`POWER_2A`** | `1.20 / 1.50 mm` | `0.30 mm` | `USB_POW_VBUS`, `VBUS` | `1.349 mm` (`C15850`), `1.500 mm` (`NT*`), `1.801 mm` (`C9144`) | **PASS** |
| **`POWER_IC_PIN`** | `0.40 / 0.40 mm` | `0.30 mm` | `USB_POW_VBUS_IN_IC`, `VBUS_OUT_IC`, `VBUS_LDO_IN` | `0.490 mm` (`ME6211`), `0.531 mm` (`SY6280`), `0.400 mm` (`NT*`) | **PASS** |
| **`POWER_LOGIC`** | `0.40 / 0.50 mm` | `0.30 mm` | `3V3` | `0.400 mm` (`NT0701`), `0.490 mm` (`ME6211`), `0.808 mm` (`0603`) | **PASS** |
| **`MCU_VDD_FINE`** | `0.20 / 0.20 mm` | `0.30 mm` | `3V3_MCU`（`U0701.2` 極短直結） | `0.201 mm` (`QFN-28`) | **PASS** |
| **`USB_DIFF`** | `0.20 / 0.20 mm` | `0.30 mm` | `USB_DP`, `USB_DN`（差動近接・`U0601` 経由） | `0.201 mm` (`QFN-28`) | **PASS** |
| **`COPLANAR_SIG`** | `0.20 / 0.25 mm` | `0.30 mm` | `ADX_P01_AIN`, `ADX_P02_EXTCLK` | `0.201 mm` (`QFN-28`) / `1.801 mm` (`C9144`) | **PASS** |
| **`STD_SIG`** | `0.20 / 0.25 mm` | `0.30 mm` | `ADX_P03`–`P11`, `SDI_*`, `USB_COM_VBUS`, `*_CC*`, `POW_SW_*`, `UF2_*`, `ROM_*`, `LED_*`, `SY6280_ISET` | `0.201 mm` (`QFN-28`) 以上 | **PASS** |
| **`GND`** | ベタ / `0.40 mm` | `0.30 mm` | `GND`（両面ベタプレーン＋EPAD サーマルビア） | — | **PASS** |

---

## 5. `ADX-BUS-SPEC-v5.0` 信号対応 ＆ 意図的 N.C. 契約

- **20P バス信号（`S07 U0701` ↔ `S10 CN1001`）**：[`docs/spec/mcu_mapping/ch32x035.md`](../../../../../docs/spec/mcu_mapping/ch32x035.md) と完全一致（`P01=PA1`, `P02=PA2`, `P03=PB12`, `P04=PB10`, `P05=PB11`, `P06=PB8`, `P07=PB9`, `P08=PA4`, `P09=PA7`, `P10=PA6`, `P11=PA5`, `Pins 1/3/5/11/16=GND`, `Pins 17–20=VBUS`）。
- **意図的 N.C.（ネイティブ緑 `×`）**：
  - `U0401.4 (NC)`
  - `J0501.A8 (SBU1)`, `J0501.B8 (SBU2)`
  - `U0701`: `1(PC15)`, `4(PC3)`, `5(PA0)`, `8(PA3)`, `13(PB0)`, `14(PB3)`, `15(PB4)`, **`16(PB1/PB5 内部短絡)`**, `28(PC14)`
