<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3 Gate 2 クロスページ独立再監査レポート（`CORE-U_v3` / Rev 1.2 / PBP v3.0）

- **対象プロジェクト**: ADX CORE-U v3（`Sandbox_ADX_CORE_U_v3_INTEGRATED` / `projectUuid: f095edfff0154b74bc472f7efcd987a6a8eba8256b6bc83b481318487fc17b52`）
- **対象ディレクトリ**: `hardware/SANDBOX/ADX/CORE-U_v3/3_nets/`（＋ `1_architecture/`, `2_pages/S01..S14/`, `4_preplace/` 一次ファイル）
- **版数・改訂概要**: **Rev 1.2**（`S01_EFUSE_TPS259470` に `NT105`/`NT106` `ADX_RED_150_030` 追加、`S06_USB_POW_6P` に `NT103`/`NT104` `ADX_RED_150_070` 追加 → 全 Constraint Region 撤廃・旧 Gate 2 `WARN-01` 完全閉合・11 NetClasses / 62 ネット / 60 実部品 + 14 `NT*`）
- **監査実施日**: 2026-12-01
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（PBP v3.0 R3 ロール分離・クリーンコンテキスト、`conversationId: 13df8f13-9750-4f84-8d24-778e07b85db2`）

---

## 1. 総合判定（Overall Verdict）

| 項目 | 判定・結果 |
| :--- | :--- |
| **総合判定（Verdict）** | **`PASS WITH NOTES`** |
| **チェック内訳（`G2-01` 〜 `G2-07`）** | **`FAIL: 0` / `WARN: 2` / `PASS: 7`** *(全 7 カテゴリ `FAIL = 0`)* |
| **Phase 3 Gate 2 通過判定** | **`CLEARED`** *(Phase 4 プリプレース確定・Phase 5 実配線工程へ進行可)* |
| **旧 Gate 2 `WARN-01` 閉合状態** | **`CLOSED`**（`J101.A9/B9` 出口窓 `1.15 mm < 1.20 mm` 問題を `NT103`/`NT104` ＋ `POWER_1A_PIN` で完全解消） |

### 残存 `WARN` 要約（電気的・CAD DRC・BOM 実データ上のブロッカーなし）
1. **`WARN-01`（文書整合・軽微 → 即時同期済）**: 実データ（`sheet.json`, `sch_bom_easyeda.csv`, `final_bom.csv`, `net_inventory.json`, `pcb_rules_applied.json`）はすべて **14 点 `NT*`・BOM 混入 0 件** で 100% 整合。`bom_lock.md`・`architecture_contract.md` の旧版件数記載も直ちに `14 点` へ同期済。
2. **`WARN-02`（Phase 4 / 5 必須引継ぎ条件）**:
   - **① `NT105`/`NT106` の `≤ 0.40 mm` 最短スタブ維持 ＆ 全 14 点 `NT*` 橋接銅同期**: `U101.5/6` の 2.0 A 熱・抵抗安全性（`1.61 mΩ @ 85℃` / `ΔT < 0.3℃`）は、`preplace_plan.json` 実測値（`0.399 / 0.400 mm`）通りの極短スタブ維持と、Phase 5 での `sync_reducer_pads.mjs` 実行＋`verify_reducer_pads.py` 全項目 PASS が必須前提条件。
   - **② `J101` アンカー座標の再適用・再ロック（→ 適用・ロック完了済）**: Phase 4 配置適用時に `J101` を `(71.0, 5.5, rot=0, locked=true)` へ復帰・再ロックし、人間ロック 5 点すべて `0.000 mm` ロック確認済。

---

## 2. 一次監査対象ファイル（Primary Evidence Audited）

1. `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`（v1.2）＆ `parent_pages_manifest.json`（v1.2）
2. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01..S14/sheet.json`（全 14 頁の生 JSON ＆ SHA-256 独立再計算）
3. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01_EFUSE_TPS259470/audit.md`（Rev 1.2）＆ `S06_USB_POW_6P/audit.md`（Rev 1.2）ほか全 14 頁 `audit.md`
4. `hardware/SANDBOX/ADX/CORE-U_v3/3_nets/integrated/project_ref.json`, `sch_drc_report.json`, `sch_bom_easyeda.csv`, `sch_netlist_easyeda.json`, `pcb_rules_applied.json`
5. `hardware/SANDBOX/ADX/CORE-U_v3/3_nets/net_inventory.json`, `net_rules.json`, `final_bom.csv`, `bom_lock.md`
6. `hardware/SANDBOX/ADX/CORE-U_v3/4_preplace/footprint_metrics.json`（全 74 フットプリント / 252 パッド実測）＆ `preplace_plan.json`
7. `hardware/SANDBOX/ADX/CORE-U/parts_db/parts.sqlite`（30 品番 UUID 突合）

---

## 3. Gate 2 チェックリスト総括（`G2-01` 〜 `G2-07`）

| ID | 検証カテゴリ | 判定 | 独立検証エビデンス要約 |
| :-: | :--- | :-: | :--- |
| **G2-01** | **R9 SHA-256 鮮度チェーン ＆ Gate 1 完了確認** | **`PASS`** | 全 14 頁 `sheet.json` 実測 SHA-256 が `project_ref.json`・`net_inventory.json`・`net_rules.json`・`pcb_rules_applied.json`・`preplace_plan.json` の全 5 JSON で **14/14 `[FRESH]`**。全 14 頁 `audit.md`（Rev 1.2 改訂の `S01`・`S06` 含む）も最新 SHA-256 一致・`FAIL: 0 / CLEARED` 確認済。 |
| **G2-02** | **統合 SCH DRC ＆ 5-Way ネット／ピン完全突合** | **`PASS`** | `sch_drc_report.json`: `strictPass=true`, `verbose=[]`。`sheet.json`・`sch_netlist_easyeda.json`・`net_inventory.json`・`net_rules.json`・`pcb_rules_applied.json`・`footprint_metrics.json` の全 6 ソースで **62/62 ネット・全 252 パッドがピン単位で差分 0 件**。単ピンネット 0 件、意図的 N.C. 正確に 8 ピン一致。 |
| **G2-03** | **クロスページ電気連続性 ＆ 横断保護協調** | **`PASS`** | 跨頁ネット実測 29 本 ＝ **26 クロスページ NetPorts**（全 26 本で `OUT`/`BI` ↔ `IN`/`BI` 100% 閉合、浮遊・未整合 0 件）＋ **3 グローバルフラグ**（`GND`, `3V3`, `VBUS_PROT`）。`AUD-05` (`R304 10kΩ`)・`AUD-07` (`R403/R404 47k/47k`)・`EFUSE_FLT_N` (`D102` + `R507`)・`MCU_UPDI` (IDC 非露出) 全適合。 |
| **G2-04** | **11 NetClasses・ビア穴径・0 Constraint Region・出口窓幾何閉合** | **`PASS`** | **11 NetClasses** で 62/62 ネットを重複 0・漏れ 0 で完全網羅。全 11 NetClass で **`via drill >= 0.30 mm`**（`0.35 mm` ×2, `0.30 mm` ×9）。Constraint Region **`0` 件**（`region_rules_phase4_5=[]`, `regionRuleCount=0`, `nonConnDrcCount=0`）。旧 `WARN-01`（`J101.A9/B9`）および `U101.5/6` の出口窓・`0.40 mm` スタブ幾何を実測確認済。全 62 ネット出口窓ブロッカー **0 件**。 |
| **G2-05** | **全 14 点 `NT*` Reducer Pad 適合性** | **`PASS`** | `NT101..106`, `NT201..204`, `NT301`, `NT501..503` の全 14 点について、`Pin 1 (W)` = 幹線・`Pin 2 (T)` = 支線／狭小ピン・デバイス型番・`addIntoBom=false` が `parent_pages_manifest.json`・`sheet.json`・`sch_netlist_easyeda.json`・`net_rules.json` で 14/14 完全一致。 |
| **G2-06** | **3-Way BOM ロック・`NT*` 0 リーク・原価目標** | **`PASS`** *(WARN-01)* | `sheet.json` ≡ `sch_bom_easyeda.csv` ≡ `final_bom.csv` ≡ `parts.sqlite`（**60 実部品 / 30 ユニーク品番**、不一致 0 件、**`NT*` BOM 混入 0 件**）。120 枚量産原価 **`\$4.9771` (`\$4.98`) `<= \$6.50`**（残枠 `+\$1.5229`）。 |
| **G2-07** | **Phase 4 / 5 引継ぎ・配置クリアランス ＆ PCBA 地雷** | **`PASS`** *(WARN-02)* | `preplace_plan.json` 全 74 部品間のパッド間距離 `< 0.25 mm` ペア **0 件**。`NT105/106` `0.40 mm` スタブ維持・全 14 点 `NT*` 橋接銅同期・`J101` アンカー再ロックおよび既存 PCBA 地雷を下流へ明示引継ぎ。 |

---

## 4. 詳細検証エビデンス

### 4.1 R9 SHA-256 鮮度チェーン ＆ 全 14 頁 Gate 1 突合（`G2-01`）

| Page | `sheet.json` 実測 SHA-256（先頭 16 桁） | `project_ref` | `net_inv` | `net_rules` | `pcb_rules` | `preplace_plan` | Gate 1 `audit.md` |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :--- |
| **`S01_EFUSE_TPS259470`** *(Rev 1.2)* | `25f6a94bc85874b5` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `PASS WITH NOTES` (`FAIL:0/WARN:2`) **`CLEARED`** |
| `S02_USB_CH342K` | `1cc2033025be5b49` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S03_USB_COM_16P` | `d7d6a4625b86488b` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S04_USB_COM_ESD` | `d0714a5f1d911f3f` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S05_USB_COM_DET` | `7ec007a28aecfca1` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| **`S06_USB_POW_6P`** *(Rev 1.2)* | `6fbd818e935c56da` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `PASS WITH NOTES` (`FAIL:0/WARN:3`) **`CLEARED`** |
| `S07_LDO_TPS70933` | `bb940db56855d15a` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S08_SENSE_TP181A2` | `950adb8d33821aa2` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S09_MCU_ATTINY1616` | `b3801f66c4c7c215` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S10_BUS_IDC20P` | `064386a1f6214aa1` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S11_LED_SYS` | `347e512025cb50b6` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S12_LED_DRV_Q501` | `a5d9f56e362c9c39` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S13_LED_MCU` | `6f1327269d1e2786` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |
| `S14_LED_DRV_Q502` | `9fbc152f57993158` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | `[FRESH]` | SHA 一致・`FAIL:0` **`CLEARED`** |

---

### 4.2 11 NetClasses・ビア穴径・0 Constraint Region ＆ 出口窓幾何閉合（`G2-04`）

| 対象パッド / ネット | NetClass (`min / def`) | 実測パッド寸法 (mm) | 出口窓 (mm) | 対応 `NT*` 配置 (`preplace_plan.json`) | 実測スタブ長 / 最小異ネット間隔 | 判定 |
| :--- | :--- | :---: | :---: | :--- | :--- | :-: |
| **`J101.A9`** (`USB_POW_VBUS_A9`) | `POWER_1A_PIN` (`0.60 / 0.70 mm`) | `0.701 × 1.199` | `1.151` (`+0.451 mm` 余裕) | `NT103` `(72.70, 9.95, rot=270)` | `0.927 mm` / 最小 `0.894 mm` (`R102.1`) | **PASS** *(旧 WARN-01 閉合)* |
| **`J101.B9`** (`USB_POW_VBUS_B9`) | `POWER_1A_PIN` (`0.60 / 0.70 mm`) | `0.701 × 1.199` | `1.149` (`+0.449 mm` 余裕) | `NT104` `(69.30, 9.95, rot=270)` | `0.927 mm` / 最小 `0.892 mm` (`R101.1`) | **PASS** *(旧 WARN-01 閉合)* |
| **`U101.5`** (`USB_POW_VBUS_U101`) | `POWER_U101_PIN` (`0.30 / 0.30 mm`) | `0.300 × 2.400` | `0.421` (`+0.121 mm` 余裕) | `NT105` `(70.27, 20.30, rot=90)` | **`0.399 mm`** / 最小 `0.444 mm` (`U101.6`) | **PASS** |
| **`U101.6`** (`VBUS_EFUSE_U101`) | `POWER_U101_PIN` (`0.30 / 0.30 mm`) | `0.300 × 2.400` | `0.390` (`+0.090 mm` 余裕) | `NT106` `(70.76, 25.30, rot=270)` | **`0.400 mm`** / 最小 `0.446 mm` (`U101.5`) | **PASS** |
| **その他全 58 ネット** | 各 NetClass 規定値（全 11 クラス `via >= 0.30 mm`） | 全 252 パッド検査 | 全ネット出口窓 `>= minWidth` | Constraint Region `0` 件 | **全 62 ネット出口窓ブロッカー `0` 件** | **PASS** |

---

## 5. 独立監査サインオフ宣言（Explicit Sign-Off Statement）

- **総合判定**: **`PASS WITH NOTES`**（**`FAIL: 0` / `WARN: 2` / `PASS: 7`**）
- **Phase 3 Gate 2 判定**: **`CLEARED`**（旧 Gate 2 `WARN-01` 閉合確認済・Constraint Region `0` 件・全 14 頁 `[FRESH]`・`NT*` BOM リーク `0` 件・120 枚原価 `\$4.98 <= \$6.50`）
- **監査署名**: Independent Read-Only Auditor（PBP v3.0 R3 / 2026-12-01）
