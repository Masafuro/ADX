<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3 ネット棚卸し ＆ 真の `One Net, One Rule` 設計書（`CORE-U_v3`）

- **対象プロジェクト**: `Sandbox_ADX_CORE_U_v3_INTEGRATED`（14 頁凍結回路図統合版・2 層 `FR4-TG155` 1.6 mm 1oz OSP）
- **生成元 SSOT**: [net_inventory.json](net_inventory.json) / [net_rules.json](net_rules.json) / [pcb_rules_applied.json](integrated/pcb_rules_applied.json)
- **規模**: 全 **58 ネット**（グローバルフラグ 3 / 頁間 NetPort 26 / 頁内 29）・実部品 **60 点**（30 品番）＋ **`NT*` Reducer Pad 10 点**（PCB フットプリント計 **70 点**、`bom.csv` 混入 **0 件**）

---

## 1. v2 → v3 ルール革新の核心（真の `One Net, One Rule`）

1. **`POWER_2A` 幹線 `minWidth = 1.20 mm` 完全ロック（妥協ゼロ）**:
   - v2 では `U0801.4/5` ケルビンや LED 分圧支線が同一ネットに同居していたため `POWER_2A minWidth = 0.20 mm` に妥協せざるを得なかった。
   - v3 では **8 点の `NT*`（`150_020` / `150_025` / `150_040`）** により細線支線を全点ネット分離したため、EasyEDA Pro DRC で **`POWER_2A` 最小線幅 `1.20 mm`（推奨 `1.50 mm`）** を妥協ゼロで強制する（`U0101` HotRod パッド出口 `<= 0.50 mm` のみ Phase 4/5 の `U101_FANOUT` Region Rule `min = 0.30 mm` を適用）。
2. **`POWER_LOGIC`（`3V3` / `VBUS_PROT_LDO` / `CH342_V3`）`minWidth = 0.40 mm` 完全ロック**:
   - 人間レビュー（`3V3` 最大引き込み電流・LDO 限界再検討）を反映し、狭ピッチ IC 電源ピン（`U0901.4` `0.201 mm`、`U0801.3` `0.351 mm`）を **`N_NT0901` / `N_NT0803` (`ADX_RED_040_020`)** で分離したことで、**`3V3` 幹線も全ノードパッド幅 `>= 0.40 mm` を満たし、`minWidth = 0.40 mm` を厳格ロック**できた。
3. **全 9 NetClass で最小ビア穴径 `>= 0.30 mm` 統一（PBP v3.0 R5.1）**:
   - `USB_DIFF_FS` を含む全 NetClass を `OD >= 0.60 mm / Drill >= 0.30 mm` に統一し、Phase 3 段階から JLCPCB 2 層標準無料枠へ 100% 適合させた。

---

## 2. 全 9 NetClass ＆ 58 ネット配分一覧

| NetClass | ネット数 | 最小 / 推奨 / 最大幅 (mm) | ビア OD/Drill (mm) | 配線間隔 / パッド間隔 (mm) | 所属ネット |
| :--- | :-: | :-: | :-: | :-: | :--- |
| **`GND_PLANE`** | 1 | `0.25 / 0.50 / 3.00` | `0.60 / 0.30` | `0.20 / 0.15` | `GND` |
| **`POWER_2A`** | 3 | **`1.20 / 1.50 / 5.00`** | `0.70 / 0.35` | `0.25 / 0.15` | `USB_POW_VBUS`, `VBUS_EFUSE`, `VBUS_PROT` |
| **`POWER_LOGIC`** | 3 | **`0.40 / 0.40 / 1.50`** | `0.60 / 0.30` | `0.20 / 0.15` | `3V3`, `VBUS_PROT_LDO`, `CH342_V3` |
| **`POWER_BRANCH`** | 6 | `0.20 / 0.25 / 1.00` | `0.60 / 0.30` | `0.20 / 0.15` | `USB_COM_VBUS`, `USB_POW_VBUS_DIV`, `VBUS_PROT_DIV`, `USB_POW_VBUS_LED`, `VBUS_PROT_LED_SYS`, `VBUS_PROT_LED_MCU` |
| **`POWER_3V3_PIN`** | 2 | `0.18 / 0.20 / 0.35` | `0.60 / 0.30` | `0.18 / 0.15` | `3V3_MCU_VDD`, `3V3_SENSE_V` |
| **`USB_DIFF_FS`** | 2 | `0.20 / 0.25 / 0.35` | **`0.60 / 0.30`** | `0.30 / 0.15` | `USB_COM_DP`, `USB_COM_DN`（差動対 `DIFF_USB_COM`: Gap `0.15 mm`, 等長差 `<= 2.0 mm`, 総長 `<= 25 mm`） |
| **`ANALOG_SENSE`** | 4 | `0.18 / 0.20 / 0.50` | `0.60 / 0.30` | **`0.35 / 0.15`** | `VBUS_EFUSE_SNS`, `VBUS_PROT_SNS`, `VBUS_ISENSE`, `VBUS_VSENSE` |
| **`HIGH_Z_PROT`** | 7 | `0.15 / 0.20 / 0.40` | `0.60 / 0.30` | `0.20 / 0.15` | `EFUSE_EN`, `EFUSE_OVLO`, `EFUSE_ILM`, `EFUSE_DVDT`, `EFUSE_FLT_N`, `USB_COM_DET_IN`, `MCU_USB_COM_DET` |
| **`SIG_STD`** | 30 | `0.15 / 0.20 / 0.50` | `0.60 / 0.30` | `0.18 / 0.15` *(※)* | `ADX_P01_AIN`〜`ADX_P11_SCK`, `MCU_UPDI`, `MCU_USB_TX/RX`, `CH342_UPDI_TX`, `USB_COM_DET`, `MCU_LED_PWM`, `CC1/CC2`×4, `LED_*`×8, `Q502_GATE` |

*(※個別オーバーライド：`ADX_P01_AIN` および `MCU_LED_PWM` には `CLR_030MM` [`0.30 mm` 配線 / `0.15 mm` パッド] を個別適用)*

---

## 3. 全 10 点 `ADX Reducer Pad (NT*)` 接続 ＆ 配置制約

| Ref | デバイス | Pin 1 (Wide 幹線) | Pin 2 (Thin 支線) | PCB 物理配置要件 |
| :-: | :--- | :--- | :--- | :--- |
| **`NT0103`** | `ADX_RED_150_025` | `USB_POW_VBUS` (`1.50 mm`) | `USB_POW_VBUS_DIV` (`0.25 mm`) | `N_C0101` / `R0101` / `R0103` 直近 |
| **`NT0701`** | `ADX_RED_150_040` | `VBUS_PROT` (`1.50 mm`) | `VBUS_PROT_LDO` (`0.40 mm`) | `D0701` → `NT0701` → `N_C0701` → `U0701.1` |
| **`K_NT0801`** | `ADX_RED_150_020` | `VBUS_EFUSE` (`1.50 mm`) | `VBUS_EFUSE_SNS` (`0.20 mm`) | **`R0801.1` パッド内縁直付け（4 線ケルビン）** |
| **`K_NT0802`** | `ADX_RED_150_020` | `VBUS_PROT` (`1.50 mm`) | `VBUS_PROT_SNS` (`0.20 mm`) | **`R0801.2` パッド内縁直付け（4 線ケルビン）** |
| **`NT0804`** | `ADX_RED_150_025` | `VBUS_PROT` (`1.50 mm`) | `VBUS_PROT_DIV` (`0.25 mm`) | `R0802`/`R0803` 分圧入口 |
| **`N_NT0803`** | `ADX_RED_040_020` | `3V3` (`0.40 mm`) | `3V3_SENSE_V` (`0.20 mm`) | **`N_C0801.1` → `N_NT0803` → `U0801.3` 一直線 `<= 3 mm`** |
| **`N_NT0901`** | `ADX_RED_040_020` | `3V3` (`0.40 mm`) | `3V3_MCU_VDD` (`0.20 mm`) | **`N_C0902` → `N_C0901` → `N_NT0901` → `~1 mm` → `U0901.4`** |
| **`NT1101`** | `ADX_RED_150_025` | `USB_POW_VBUS` (`1.50 mm`) | `USB_POW_VBUS_LED` (`0.25 mm`) | `R1104`（赤異常灯）入口 |
| **`NT1102`** | `ADX_RED_150_025` | `VBUS_PROT` (`1.50 mm`) | `VBUS_PROT_LED_SYS` (`0.25 mm`) | `R1101`/`R1103`（`LED_SYS`）入口 |
| **`NT1301`** | `ADX_RED_150_025` | `VBUS_PROT` (`1.50 mm`) | `VBUS_PROT_LED_MCU` (`0.25 mm`) | `R1301`/`R1302`（`LED_MCU`）入口 |

---

## 4. Phase 4 / Phase 5 / PCBA へ引き継ぐ 8 大トポロジ・製造制約（`TOPO-01` 〜 `TOPO-08`）
- **`TOPO-01`**: `R0801` 真の 4 線ケルビン（`K_NT0801`/`K_NT0802` 内縁直付け・2A 幹線共有ゼロ・対称 `0.20 mm` ペア）。
- **`TOPO-02`**: `J0301` → `U0401`（`1→6`, `3→4` ストレートスルー・180° 反転厳禁）→ `U0201` ゼロスタブ差動配線。
- **`TOPO-03`**: Bottom L2 連続 GND プレーン（`USB_DIFF_FS`, `ANALOG_SENSE`, `U0101`, `U0901`, `R0801` 直下分断禁止、ジャンパ `< 5 mm`）。
- **`TOPO-04`**: サージ保護直列順（`J0601 → N_D0601 → C0601 → N_C0101 → U0101`、`CN1001/VBUS_PROT → D0701 → NT0701 → N_C0701 → U0701`）。
- **`TOPO-05`**: サーマル処理（`U0901.21` EP ビア `>=0.30mm` ドリル・`|x|,|y|<=0.42mm`・Bottom テンティング、`U0201.11` EP ビア、`U0101` HotRod 直下 GND ビア厳禁、`U0701` 周辺 GND/IN/OUT 広銅箔放熱）。
- **`TOPO-06`**: `N_C0902→N_C0901→N_NT0901→U0901.4`・`N_C0801→N_NT0803→U0801.3` 直近配置、`U0801.6` 負荷容量 `C_LOAD <= 1 nF`。
- **`TOPO-07`**: PCBA 地雷（`LED1101/LED1301` Pin 3 面取り＆逆耐圧非対応＆MSL-2＆超音波洗浄禁止、`CN1001` PBT `+220℃/10s` リフロー厳禁＆PTH `1.05–1.10mm`＆Center Key `-Y`、`U0901` MSL-3、`R1101` `JP_PWR_LED` アクセス性、`J0601/J0301` PiP 充填、`C0601/N_C0102/N_C0701/N_C0702` 実高 `1.90mm` / `R0801` `0.90mm`）。
- **`TOPO-08`**: Stage 5A 完了時に `sync_reducer_pads.mjs` で全 10 点 `NT*` の橋接銅を同期し、Stage 5B で `verify_reducer_pads.py` 全 7 項目 PASS（マスク/ペースト開口 0、BOM/CPL 混入 0）と JLCPCB CAM 備考記載を実証する。
