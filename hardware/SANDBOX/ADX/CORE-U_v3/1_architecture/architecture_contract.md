<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 1 アーキテクチャ契約書（`CORE-U_v3` / PBP v3.0）

- **作成日**: 2026-12-01
- **ステータス**: **`Draft`（人間マネージャー承認・凍結待ち）**
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [plan/development_plan.md](../plan/development_plan.md)（Phase 2 自律連続生成 ＆ バッチ人間検収特例）
- **ターゲット仕様（SSOT）**: [hardware/CORE-U/rev6/spec.md](../../../../CORE-U/rev6/spec.md)（v0.7 同期済）・[ADX-BUS-SPEC-v5.0](../../../../../docs/spec/ADX_PINOUT.md)・[8858 Form Factor](../../../../../docs/ja/8858_formfactor.md)
- **共通ライブラリ**: [ADX Reducer Pad Library](../../../../library/reducer_pad/README.md)（`adx_reducer_pad.elibz`）

---

## 1. 基板基本仕様 ＆ `v2 → v3` 差分サマリ

| 項目 | `CORE-U_v2` 実績 | `CORE-U_v3` 確定方針 | 狙い・効果 |
| :--- | :--- | :--- | :--- |
| **スタックアップ** | 2 層 `FR4-TG155` 1.6 mm 1oz OSP | **2 層継続**（同仕様） | v2（AI 実配線）と v3（Stage 5A 人間実配線）の直接比較 ＆ 原価上限 `\$6.50` 維持 |
| **実部品 / 品番数** | 59 点 / 30 品番 | **60 点 / 30 品番**（`+R0904` のみ） | 追加ユニーク品番 `0`・追加フィーダ費 `\$0` |
| **Reducer Pad (`NT*`)** | 0 点（`POWER_2A min=0.20 mm` 妥協） | **14 点導入**（`POWER_2A` 細支線 8 点 ＋ `POWER_2A` 狭小大電流ピン 4 点 `N_NT0601/N_NT0602/N_NT0101/N_NT0102` ＋ `3V3` 用 2 点 `N_NT0803`/`N_NT0901`、`addIntoBom=false`） | **真の `One Net, One Rule` ＋ Constraint Region 0**：`POWER_2A >= 1.20 mm` ＆ `3V3 >= 0.40 mm` を全域 CAD DRC ロックしつつ全 62 ネット出口ブロッカー 0 |
| **総ネット数** | 47 ネット | **62 ネット**（`+1` `MCU_USB_COM_DET` / `+14` `NT*` 支線・ピン出口） | 最初から改名済クリーン命名（Class-A リワーク `0` 件目標） |
| **`AUD-05` 対策 (`S09`)** | `USB_COM_DET → PB5` 直結 | **`R0904 = 10 kΩ`**（`C25804`）直列挿入 | FW 誤出力時の `U0501` 衝突電流を `0.33 mA` 以下へ物理制限 |
| **`AUD-07` 対策 (`S05`)** | `R0501 = 47k / R0502 = 100k`（12V 時 `8.30 V`） | **`R0501 = 47k / R0502 = 47k`**（`C25819` ×2） | `12 V` サージ時も `6.14 V < 7.0 V`（絶対最大定格未満へ厳密収束） |
| **標準ビア穴径** | `USB_DIFF_FS` に `0.25 mm` 混入（後是正） | **Phase 3 から全 NetClass `>= 0.30 mm` 統一** | JLCPCB 2 層標準無料枠へ最初から 100% 適合 |

---

## 2. 3M Parent 全 14 頁マニフェスト（`S01` 〜 `S14`）

Phase 2 自律連続生成は上流電源・USB 保護から下流 LED へ **直列順（`S01 → S14`）** に実行する。全 14 親部品は `parts.sqlite` で `max(sch_pin_count, pcb_pad_count) >= 3` を確認済。

| Page ID | ページ名 | 親部品（Ref / MPN / LCSC） | 実部品数 | `NT*` 数 | 意図的 NC | v2 からの変更点 |
| :-: | :--- | :--- | :-: | :-: | :-: | :--- |
| **`S01`** | `S01_EFUSE_TPS259470` | `U0101` `TPS259470ARPWR` (`C3662799`) | 10 | **3** (`NT0103,105,106`) | `U0101.10` | `NT0103`（分圧）＋ v1.2 **`N_NT0101`/`N_NT0102`**（`150_030`、`U0101.5/6` HotRod `0.30 mm` 引出し） |
| **`S02`** | `S02_USB_CH342K` | `U0201` `CH342K` (`C2826608`) | 5 | 0 | なし | v2 確定構成継承（WCH デュアル電源直結） |
| **`S03`** | `S03_USB_COM_16P` | `J0301` `UC09-0B16F00P11` (`C36936538`) | 3 | 0 | `J0301.A8,B8` | v2 確定構成継承 |
| **`S04`** | `S04_USB_COM_ESD` | `U0401` `USBLC6-2SC6` (`C2827654`) | 2 | 0 | なし | v2 確定構成継承 |
| **`S05`** | `S05_USB_COM_DET` | `U0501` `SN74LVC1G17DBVR(UMW)` (`C7394021`) | 4 | 0 | `U0501.1` | **`AUD-07` 解消**：`R0502` を `100k → 47k` (`C25819`) へ変更 |
| **`S06`** | `S06_USB_POW_6P` | `J0601` `HH 6P TYPE-C (Y026X)` (`C52711237`) | 5 | **2** (`N_NT0601,104`) | なし | v1.2 **`N_NT0601`/`N_NT0602`**（`150_070`、`J0601.A9/B9` `0.701 mm` 並列 VBUS 引出し） |
| **`S07`** | `S07_LDO_TPS70933` | `U0701` `TPS70933DBVR` (`C89347`) | 4 | **1** (`NT0701`) | `U0701.3,4` | `NT0701` 追加（`VBUS_PROT → VBUS_PROT_LDO`、`D0701` は幹線直結維持） |
| **`S08`** | `S08_SENSE_TP181A2` | `U0801` `TP181A2-CR` (`C2902350`) | 6 | **4** (`K_NT0801/K_NT0802/N_NT0803/NT0804`) | なし | ケルビン `K_NT0801`/`K_NT0802`・分圧 `NT0804`・`3V3` 用 **`N_NT0803`** (`040_020`) 追加 |
| **`S09`** | `S09_MCU_ATTINY1616` | `U0901` `ATTINY1616-MNR` (`C507118`) | **7** | **1** (`N_NT0901`) | なし | **`AUD-05` 解消**（`R0904 10kΩ`）＋ `3V3` 用 **`N_NT0901`** (`040_020`) 追加 |
| **`S10`** | `S10_BUS_IDC20P` | `CN1001` `2.54-2*10PStraight Header` (`C9039`) | 1 | 0 | なし | v2 確定構成継承（`ADX-BUS-SPEC-v5.0`） |
| **`S11`** | `S11_LED_SYS` | `LED1101` `HVRTB-3433EPX` (`C5246356`) | 6 | **2** (`NT1101,502`) | なし | `NT1101`（上流赤 LED）・`NT1102`（緑/青 LED）追加 |
| **`S12`** | `S12_LED_DRV_Q501` | `Q1201` `AO3400A` (`C20917`) | 2 | 0 | なし | v2 確定構成継承（`R1201 100k` PD 済） |
| **`S13`** | `S13_LED_MCU` | `LED1301` `HVRTB-3433EPX` (`C5246356`) | 3 | **1** (`NT1301`) | `LED1301.2,3` | `NT1301` 追加（`VBUS_PROT → VBUS_PROT_LED_MCU`） |
| **`S14`** | `S14_LED_DRV_Q502` | `Q1401` `AO3400A` (`C20917`) | 2 | 0 | なし | v2 確定構成継承（`R1401 1k` 直列済） |
| **合計** | **全 14 頁** | **30 ユニーク品番** | **60** | **14** *(BOM 非計上)* | **8 ピン** | — |

---

## 3. 真の `One Net, One Rule` — `ADX Reducer Pad (NT*)` 配置契約（全 14 点 / v1.2）

すべての `NT*` は **`Pin 1 (Wide)` = 幹線（`POWER_2A` または `3V3`）、`Pin 2 (Thin)` = 細線支線または狭小大電流ピン、`addIntoBom = false`** を厳守する。

| Ref | 配置頁 | デバイス型番 | Pin 1 (Wide 幹線) | Pin 2 (Thin 支線/ピン) | 接続先 | Pin 2 NetClass（目安幅） |
| :-: | :-: | :--- | :--- | :--- | :--- | :--- |
| **`NT0103`** | `S01` | `ADX_RED_150_025` | `USB_POW_VBUS` | `USB_POW_VBUS_DIV` | `R0101.1`, `R0103.1`（EN/OVLO 分圧, ~160 µA） | `POWER_BRANCH` (`0.25 mm`) |
| **`NT0701`** | `S07` | `ADX_RED_150_040` | `VBUS_PROT` | `VBUS_PROT_LDO` | `N_C0701.1`, `U0701.1`（LDO 入力, ≤150 mA） | `POWER_LOGIC` (`0.40 mm`) |
| **`N_NT0601`** | `S06` | `ADX_RED_150_070` | `USB_POW_VBUS` | `USB_POW_VBUS_A9` | `J0601.A9`（6P Type-C VBUS `0.701 mm`, ~1.0 A 並列） | `POWER_1A_PIN` (`0.70 mm`) |
| **`N_NT0602`** | `S06` | `ADX_RED_150_070` | `USB_POW_VBUS` | `USB_POW_VBUS_B9` | `J0601.B9`（6P Type-C VBUS `0.701 mm`, ~1.0 A 並列） | `POWER_1A_PIN` (`0.70 mm`) |
| **`N_NT0101`** | `S01` | `ADX_RED_150_030` | `USB_POW_VBUS` | `USB_POW_VBUS_U101` | `U0101.5`（HotRod `0.300×2.400 mm` IN バー, 2.0 A, `~0.4 mm` 最短スタブ） | `POWER_U101_PIN` (`0.30 mm`) |
| **`N_NT0102`** | `S01` | `ADX_RED_150_030` | `VBUS_EFUSE` | `VBUS_EFUSE_U101` | `U0101.6`（HotRod `0.300×2.400 mm` OUT バー, 2.0 A, `~0.4 mm` 最短スタブ） | `POWER_U101_PIN` (`0.30 mm`) |
| **`K_NT0801`** | `S08` | `ADX_RED_150_020` | `VBUS_EFUSE` | `VBUS_EFUSE_SNS` | `U0801.4`（4 線ケルビン IN+, ~10 µA） | `ANALOG_SENSE` (`0.20 mm`) |
| **`K_NT0802`** | `S08` | `ADX_RED_150_020` | `VBUS_PROT` | `VBUS_PROT_SNS` | `U0801.5`（4 線ケルビン IN-, ~10 µA） | `ANALOG_SENSE` (`0.20 mm`) |
| **`NT0804`** | `S08` | `ADX_RED_150_025` | `VBUS_PROT` | `VBUS_PROT_DIV` | `R0802.1`（VSENSE 分圧, 250 µA） | `POWER_BRANCH` (`0.25 mm`) |
| **`N_NT0803`** | `S08` | `ADX_RED_040_020` | `3V3` | `3V3_SENSE_V` | `U0801.3`（SC-70-6 パッド `0.351 mm`, ≤150 µA） | `POWER_3V3_PIN` (`0.20 mm`) |
| **`N_NT0901`** | `S09` | `ADX_RED_040_020` | `3V3` | `3V3_MCU_VDD` | `U0901.4`（QFN-20 パッド `0.201 mm`, 80–200 mA ピーク, `N_C0901/N_C0902` 直後 `~1 mm`） | `POWER_3V3_PIN` (`0.20 mm`) |
| **`NT1101`** | `S11` | `ADX_RED_150_025` | `USB_POW_VBUS` | `USB_POW_VBUS_LED` | `R1104.1`（赤異常灯, ≤2.1 mA） | `POWER_BRANCH` (`0.25 mm`) |
| **`NT1102`** | `S11` | `ADX_RED_150_025` | `VBUS_PROT` | `VBUS_PROT_LED_SYS` | `R1101.1`, `R1103.1`（緑/青 LED, ~3.4 mA） | `POWER_BRANCH` (`0.25 mm`) |
| **`NT1301`** | `S13` | `ADX_RED_150_025` | `VBUS_PROT` | `VBUS_PROT_LED_MCU` | `R1301.1`, `R1302.1`（アンバー LED, ~4.3 mA） | `POWER_BRANCH` (`0.25 mm`) |

### 分離後の幹線ネット構成（狭小パッド完全ゼロ・Constraint Region 0 確認）
- **`USB_POW_VBUS` (`POWER_2A`, `minWidth = 1.20 mm`)**: `N_NT0601.1`, `N_NT0602.1`, `N_D0601.1`, `C0601.1`, `N_C0101.1`, `N_NT0101.1`, `NT0103.1`, `NT1101.1`（全パッド出口幅 `>= 1.50 mm`）
- **`VBUS_EFUSE` (`POWER_2A`, `minWidth = 1.20 mm`)**: `N_NT0102.1`, `N_C0102.1`, `R0801.1`, `K_NT0801.1`（全パッド出口幅 `>= 1.50 mm`）
- **`VBUS_PROT` (`POWER_2A`, `minWidth = 1.20 mm`)**: `R0801.2`, `D0701.1`, `CN1001.17–20`, `NT0701.1`, `K_NT0802.1`, `NT0804.1`, `NT1102.1`, `NT1301.1`（全パッド出口幅 `>= 1.50 mm`）
- **`3V3` (`POWER_LOGIC`, `minWidth = 0.40 mm` 厳格ロック)**: `U0701.5` (`0.599 mm`), `N_C0702.1`, `U0201.7` (`0.559 mm`), `N_C0203.1`, `U0501.5` (`0.599 mm`), `N_C0501.1`, `N_C0801.1`, `N_NT0803.1`, `N_C0902.1`, `N_C0901.1`, `R0901.1`, `R0902.1`, `N_NT0901.1`
  - *(注：`U0701` `TPS70933DBVR` は `150 mA` 定格・`I_CL 200–500 mA`・`+85℃/5.5V` 熱限界 `85.7 mA`・`4.5V` 非ドロップアウト上限 `~120 mA`。`0.40 mm` 幹線は `~1.0 A` 許容で十分余裕があり、`U0701` Pin 2 `GND` および IN/OUT は放熱重視で広銅箔接続とする。`N_C0901`/`N_C0902` および `N_C0801` は太い `3V3 (0.40 mm)` 側に残し、直後の `N_NT0901`/`N_NT0803` (`ADX_RED_040_020`, 長さ `1.375 mm`) 経由で `U0901.4`/`U0801.3` パッドへ最短 `~1 mm` で接続する)*

### PCB 設計時の 2 大重要トポロジ契約（Phase 3〜5 引継ぎ）
1. **`U0101` HotRod VQFN-10（`0.30 mm`）＆ `J0601` 6P Type-C（`0.70 mm`）の大電流 Reducer Pad 設計（Constraint Region 0）**:
   - **Constraint Region は一切使用しない**。`POWER_2A` のグローバル `minWidth = 1.20 mm`（推奨 `1.50 mm`）を全域で無例外適用し、`J0601.A9/B9` は `N_NT0601`/`N_NT0602`（`ADX_RED_150_070`）、`U0101.5/6` は `N_NT0101`/`N_NT0102`（`ADX_RED_150_030`）でネット分離する。
   - **熱・抵抗検証（1oz 銅箔 `35 µm`, 85℃ シート抵抗 `0.62 mΩ/sq`）**：`U0101.5/6`（2.0 A 連続）から `N_NT0101/N_NT0102` までの `0.30 mm` 最短スタブ（`L ≈ 0.40 mm`, `1.33 sq`）＋台形テーパ（`L = 0.95 mm`, `0.30 → 1.50 mm`, `1.27 sq`）の合計抵抗は **`1.61 mΩ` @ 85℃**、2.0 A 時の電圧降下 **`3.2 mV`**、自己発熱 **`6.5 mW`**（両端の `2.40 mm` HotRod バーおよび `1.50 mm+` 銅箔へ横方向熱伝導するため局所温度上昇 `ΔT < 0.3 ℃`）。`J0601.A9/B9` は各 `1.0 A` 並列 × `0.70 mm` 幅（`0.70 mm` 1oz 許容 `~1.7 A` @ ΔT=10℃）で完全余裕。
2. **4 線ケルビン（`K_NT0801`/`K_NT0802`）の配置位置**:
   - `K_NT0801`・`K_NT0802` は **`R0801` の両パッド内縁（2A 主電流経路と一切共有しない側面）** に直近配置し、`Pin 1 (Wide)` を `R0801` パッド内側から引き出して `Pin 2 (Thin)` を `0.20 mm` 差動ペアで `U0801.4/5` へ直結する。

---

## 4. `AUD-05` ＆ `AUD-07` 差分技術検証（一次 PDF 定格準拠）

### 4.1 `AUD-07` 解消：`S05` 分圧抵抗 `R0501 = 47 kΩ` / `R0502 = 47 kΩ`（`C25819` ×2）
UMW `SN74LVC1G17DBVR`（`C7394021`）原本 PDF（§6〜§8）に基づく全最悪値条件（抵抗公差 `±1%` ＋ TCR `±100 ppm/℃ × 100℃ = ±1%` の計 `±2%`、入力リーク `I_IN = ±1 µA`、`3V3` 公差 `±2%`）：
- `VCC = 3.366 V` 時 $V_{T+,\max} = 2.120\text{ V}$、`VCC = 3.234 V` 時 $V_{T-,\min} = 0.987\text{ V}$、絶対最大定格 $V_{I,\max} = 7.0\text{ V}$。

| 条件 | v2 (`47k / 100k`) | **v3 (`47k / 47k`)** | 判定基準 | 余裕 |
| :--- | :-: | :-: | :-: | :-: |
| `USB_COM_VBUS = 4.50 V`（下限最悪） | `2.990 V` | **`2.182 V`** | `> 2.120 V` ($V_{T+,\max}$) | **`+62 mV` PASS** |
| `USB_COM_VBUS = 4.75 V`（USB 最小最悪） | `3.158 V` | **`2.304 V`** | `> 2.120 V` ($V_{T+,\max}$) | **`+184 mV` PASS** |
| `USB_COM_VBUS = 5.00 V`（公称） | `3.401 V` | **`2.500 V`** | `53.2 µA`（Mode 1/2 は `0 µA`） | **PASS** |
| `USB_COM_VBUS = 5.50 V`（上限最悪） | `3.821 V` | **`2.829 V`** | `<= 5.50 V`（推奨動作上限） | **`+2.67 V` PASS** |
| **`U0401` `12.0 V` サージクランプ最悪** | `8.299 V` *(WARN)* | **`6.144 V`** | **`< 7.000 V`（絶対最大定格）** | **`+0.856 V` PASS (`AUD-07` 解消)** |
| 未接続 `0 V`（`+1 µA` 最悪） | `0.102 V` | **`0.048 V`** | `< 0.987 V` ($V_{T-,\min}$) | **`+0.939 V` PASS** |

### 4.2 `AUD-05` 解消：`S09` `PB5` 直列保護抵抗 `R0904 = 10 kΩ`（`C25804`）
- 結線：`PORT:P_USB_COM_DET` (`USB_COM_DET`) → `R0904.1` → `R0904.2` (`MCU_USB_COM_DET`) → `U0901.9 (PB5)`。
- **FW 誤出力時保護**：万一 FW が `PB5` を `OUTPUT` 駆動して `U0501.4`（`±24 mA`）と逆極性衝突しても、電流は `3.3 V / 10 kΩ = 0.33 mA` に制限され、MCU・`U0501` 双方とも無傷かつ `Q1201` ゲート電圧への影響ゼロ。
- **応答速度**：`PB5` 入力容量 `~5 pF` に対し `τ = 50 ns` で瞬時応答。`I_OFF` 時は `U0501.4` が Hi-Z・`Q1201` 側 `R1201 (100 kΩ)` で GND 固定のため回り込みゼロ。

---

## 5. クロスページ NetPort 契約表（全 26 ポート・100% 閉合）

グローバル電源フラグは **`GND`・`3V3`・`VBUS_PROT`** の 3 本に限定し、他の全 26 頁間ネットは明示的 NetPort で接続する（`S01..S14` 間で `USB_POW_VBUS` / `USB_COM_DET` のクリーン命名を最初から統一）。

| ネット名 | 送出頁 (`OUT`/`BI`) | 受入頁 (`IN`/`BI`) | 備考 |
| :--- | :--- | :--- | :--- |
| `USB_POW_VBUS` | `S06` (`OUT`) | `S01` (`IN`), `S11` (`IN`) | `POWER_2A` 幹線（`S01`/`S11` 入口で `NT0103`/`NT1101` 分離） |
| `VBUS_EFUSE` | `S01` (`OUT`) | `S08` (`IN`) | `POWER_2A` 幹線（`S08` 入口で `K_NT0801` ケルビン分離） |
| `EFUSE_FLT_N` | `S01` (`OUT`) | `S11` (`IN`) | `AUXOFF\|\|FLT#` + 5.1V ツェナー |
| `USB_COM_VBUS` | `S03` (`OUT`) | `S04` (`IN`), `S02` (`IN`), `S05` (`IN`) | `CH342K` 局所自給 5V + 検知 |
| `USB_COM_DP`, `USB_COM_DN` | `S03` (`BI`) | `S04` (`BI`), `S02` (`BI`) | USB 2.0 Full-Speed 差動対（直列抵抗なし） |
| `USB_COM_DET` | `S05` (`OUT`) | `S09` (`IN`), `S12` (`IN`) | 3.3V Mode 3 検知（`S09` 入口 `R0904 10kΩ` 保護） |
| `MCU_UPDI` | `S02` (`BI`) | `S09` (`BI`) | オンボード専用 UPDI（IDC 非露出・12V HV 厳禁） |
| `MCU_USB_TX` / `MCU_USB_RX` | `S09` (`OUT`) / `S02` (`OUT`) | `S02` (`IN`) / `S09` (`IN`) | `PB2`/`PB3` UART 直結 |
| `VBUS_ISENSE` / `VBUS_VSENSE` | `S08` (`OUT`) | `S09` (`IN`) | `PA7` / `PA5` アナログ計測 |
| `MCU_LED_PWM` | `S09` (`OUT`) | `S14` (`IN`) | `PB4` `TCA0 WO1*` PWM |
| `LED_SYS_B_K` / `LED_MCU_K` | `S11` (`OUT`) / `S13` (`OUT`) | `S12` (`IN`) / `S14` (`IN`) | ローサイド MOSFET カソード線 |
| `ADX_P01_AIN` 〜 `ADX_P11_SCK`（11 本） | `S09` (`BI`) | `S10` (`BI`) | `ADX-BUS-SPEC-v5.0` 拡張バス（`P01..P11`） |

---

## 6. Phase 1 ゲート承認 ＆ Phase 2 着手条件

Phase 2 自律連続生成（`S01 → S14` ノンストップ）へ入るための必須ゲートは以下の 2 点：
1. **本書（Phase 1 アーキテクチャ契約・14 点 `NT*` マップ・`AUD-05/07` 差分）の人間承認**
2. **EasyEDA Pro GUI への本版 [adx_reducer_pad.elibz](../../../../library/reducer_pad/easyeda/adx_reducer_pad.elibz) インポート完了**（Phase 0 プリフライトで未インポートを検出済）
