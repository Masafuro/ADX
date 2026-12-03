<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3 統合ネット設計 ＆ 制約ロック レビュー書（`3_nets/net_review.md`）

- **作成日**: 2026-12-03
- **対象プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（UUID: `cd61f6af4f14df52a1f1dc348ccf43990fcd16feb9dfc5ef799582ccbef78a7b` / PCB UUID: `4a0de1a7f0ae4aa8`）
- **適用規約**: ANDON 開発 G3 ＋ PBP v3.0 ＋ `ADX-BUS-SPEC-v5.0` ＋ `8858` Form Factor
- **製造契約（v1.1 確定）**: **2 層 FR4-TG155 `1.6 mm` `1 oz` ENIG ベアボード**（全 17 要素 `add_into_bom = false` / `convert_to_pcb = true`、工場 SMT BOM = `0` 行、ユーザー任意手はんだ参考 BOM `reference_bom.csv` 別途ロック）

---

## 1. 統合検証サマリ（全定量ゲート 100% PASS）

| 検証項目 | 実測結果 | 根拠ファイル |
| :--- | :--- | :--- |
| **統合 SCH DRC** | **`strictPass = true`**（Error `0` / Warning `0` / Float `0` / `SHOWDANDLING` `0`） | [sch_drc_report.json](integrated/sch_drc_report.json) |
| **統合ネットリスト突合** | **`ok = true`**（19/19 ネット・99 接続ピン ＋ 2 意図的 N.C. = 101 ピン、`errors = []`） | [sch_netlist_verify.json](integrated/sch_netlist_verify.json) |
| **R9 SHA-256 鮮度** | **4/4 頁 `[FRESH]`**（`S01`: `9beadc8b`, `S02`: `6ff4b4f5`, `S03`: `8508ad77`, `S04`: `7f18908b`） | [project_ref.json](integrated/project_ref.json) |
| **★ ANDON G3 全パッド幅事前監査** | **`PASS`（全 19 ネット / 全 99 接続ピン、ブロッカー `0` 件、Constraint Region `0`）** | [pad_width_audit.json](pad_width_audit.json) |
| **PCB インポート ＆ ルール実注入** | **`importOk = true`**・`17` フットプリント（実 15 + `NT*` 2）・`19` ネット・`6/6` NetClass・`19/19` NetColor 読戻し 100% 一致・**未配線パッド DRC `0` 件** | [pcb_rules_applied.json](integrated/pcb_rules_applied.json) |
| **Bare PCB BOM ロック** | EasyEDA 製造 BOM = **`0` データ行**（`17/17` `Add into BOM=no / Convert to PCB=yes`、`NT*` 混入 `0`）・参考手はんだ BOM **15 点 / 12 品番**（`C9039` ライブ在庫 `25,207` 確認済） | [bom_lock.md](bom_lock.md) / [reference_bom.csv](reference_bom.csv) |

---

## 2. 真の `One Net, One Rule`：全 6 NetClass ＆ 注入ルール一覧（Constraint Region `0`）

全 6 NetClass で最小ビア穴径 **`>= 0.30 mm`**（JLCPCB 2 層標準無料枠）、基板端離隔 **`0.508 mm`**、Pad ファンアウト離隔 **`0.15 mm`** と Track 配線離隔（`0.20 / 0.25 / 0.30 mm`）の分離を EasyEDA Pro へ実注入・読み戻し検証済み。

| NetClass | 色 | 配線幅 (min / def / max) | ビア (OD / Drill) | Track 離隔 / Pad 離隔 | 所属ネット（全 19 本） | 全パッド実測最小幅（[pad_width_audit.json](pad_width_audit.json)） |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **`POWER_2A`** | `#D32F2F` | `1.20 / 1.50 / 5.00 mm` | `0.70 / 0.35 mm` | `0.25 / 0.15 mm` | `VBUS`（1 本） | **`1.500 mm`** (`NT0201.1`, `+0.300 mm`) |
| **`POWER_LOGIC`** | `#F57C00` | `0.40 / 0.50 / 1.50 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `VBUS_LDO_IN`, `3V3_LDO_OUT`, `3V3`（3 本） | **`0.400 mm`** (`NT0301.2`, `+0.000 mm`) / `U0301.5` `0.599` / `R0201.1` `0.808` |
| **`POWER_BRANCH`** | `#FB8C00` | `0.25 / 0.30 / 1.00 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `VBUS_LED_5V`（1 本） | **`0.250 mm`** (`NT0201.2`, `+0.000 mm`) |
| **`COPLANAR_SIG`** | `#00838F` | `0.25 / 0.30 / 0.60 mm` | `0.60 / 0.30 mm` | `0.30 / 0.15 mm` | `ADX_P01_AIN`, `ADX_P02_EXTCLK`（2 本） | **`1.524 mm`** (`CN0101.2/4`, `+1.274 mm`) |
| **`STD_SIG`** | `#1976D2` | `0.25 / 0.25 / 0.60 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `ADX_P03_DE`..`ADX_P11_SCK`, `LED_5V_ANODE`, `LED_3V3_ANODE`（11 本） | **`0.808 mm`** (`R0201/02/03/04`, `R0401`, `+0.558 mm`) |
| **`GND`** | `#2E7D32` | `0.25 / 0.40 / 3.00 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `GND`（1 本・両面ベタ） | **`0.599 mm`** (`U0301.2`, `+0.349 mm`) |

---

## 3. 全 19 ネット詳細インベントリ ＆ クロスページ閉合確認

| グループ | ネット名 | スコープ | 頁数 | ピン数 | 接続ピン一覧 | NetClass |
| :--- | :--- | :---: | :-: | :-: | :--- | :--- |
| **電源幹線** | `VBUS` | Global | 3 (`S01/S02/S03`) | 14 | `CN0101.17-20`, `J0201.33-40`, `NT0201.1`, `NT0301.1` | `POWER_2A` |
| **電源幹線** | `GND` | Global | 4 (`S01..S04`) | 27 | `CN0101.{1,3,5,11,16}`, `J0201.{1,2,5,6,9,10,21,22,31,32}`, `J0401.{1,3,5,7,9}`, `U0301.2`, `N_C0301..03.2`, `R0203.2`, `LED0201.2`, `LED0401.2` | `GND` |
| **LDO 系** | `VBUS_LDO_IN` | Intra (`S03`) | 1 | 3 | `NT0301.2`, `N_C0301.1`, `U0301.1` | `POWER_LOGIC` |
| **LDO 系** | `3V3_LDO_OUT` | Intra (`S03`) | 1 | 4 | `U0301.5`, `N_C0302.1`, `N_C0303.1`, `R0301.1` | `POWER_LOGIC` |
| **LDO 系** | `3V3` | Global | 3 (`S02/S03/S04`) | 9 | `R0301.2`, `J0401.{2,4,6,8,10}`, `R0401.1`, `R0201.1`, `R0202.1` | `POWER_LOGIC` |
| **支線** | `VBUS_LED_5V` | Intra (`S02`) | 1 | 2 | `NT0201.2`, `R0204.1` | `POWER_BRANCH` |
| **コプレーナ** | `ADX_P01_AIN` | Port (`S01↔S02`) | 2 | 3 | `CN0101.2`, `J0201.3`, `J0201.4` | `COPLANAR_SIG` |
| **コプレーナ** | `ADX_P02_EXTCLK` | Port (`S01↔S02`) | 2 | 3 | `CN0101.4`, `J0201.7`, `J0201.8` | `COPLANAR_SIG` |
| **標準バス** | `ADX_P03_DE` | Port (`S01↔S02`) | 2 | 4 | `CN0101.6`, `J0201.11`, `J0201.12`, `R0203.1` | `STD_SIG` |
| **標準バス** | `ADX_P04_TX` | Port (`S01↔S02`) | 2 | 3 | `CN0101.7`, `J0201.13`, `J0201.14` | `STD_SIG` |
| **標準バス** | `ADX_P05_RX` | Port (`S01↔S02`) | 2 | 3 | `CN0101.8`, `J0201.15`, `J0201.16` | `STD_SIG` |
| **標準バス** | `ADX_P06_SCL` | Port (`S01↔S02`) | 2 | 4 | `CN0101.9`, `J0201.17`, `J0201.18`, `R0201.2` | `STD_SIG` |
| **標準バス** | `ADX_P07_SDA` | Port (`S01↔S02`) | 2 | 4 | `CN0101.10`, `J0201.19`, `J0201.20`, `R0202.2` | `STD_SIG` |
| **標準バス** | `ADX_P08_CS` | Port (`S01↔S02`) | 2 | 3 | `CN0101.12`, `J0201.23`, `J0201.24` | `STD_SIG` |
| **標準バス** | `ADX_P09_MOSI` | Port (`S01↔S02`) | 2 | 3 | `CN0101.13`, `J0201.25`, `J0201.26` | `STD_SIG` |
| **標準バス** | `ADX_P10_MISO` | Port (`S01↔S02`) | 2 | 3 | `CN0101.14`, `J0201.27`, `J0201.28` | `STD_SIG` |
| **標準バス** | `ADX_P11_SCK` | Port (`S01↔S02`) | 2 | 3 | `CN0101.15`, `J0201.29`, `J0201.30` | `STD_SIG` |
| **LED 駆動** | `LED_5V_ANODE` | Intra (`S02`) | 1 | 2 | `R0204.2`, `LED0201.1` | `STD_SIG` |
| **LED 駆動** | `LED_3V3_ANODE` | Intra (`S04`) | 1 | 2 | `R0401.2`, `LED0401.1` | `STD_SIG` |

- **意図的 N.C. ピン（2 ピン）**: `U0301.3 (EN)`（内部 300 nA PU・絶対最大 7V のため `VIN` 直結厳禁・完全孤立）、`U0301.4 (NC)`。いずれもネイティブ緑 `×`（`noConn = true`）設定済み・SCH DRC 0。

---

## 4. `ADX Reducer Pad`（`NT*`）2 点構成 ＆ 電源ドメイン横断安全確認

| Ref | デバイス | Wide (Pin 1) | Thin (Pin 2) | 役割 ＆ 配置制約（G4/G5 引継ぎ） |
| :-: | :--- | :--- | :--- | :--- |
| **`NT0201`** | `ADX_RED_150_025` | `VBUS` (`1.50 mm`) | `VBUS_LED_5V` (`0.25 mm`) | `VBUS` 2A 幹線から 5V 緑 LED 支線（`~1 mA`）を異径分離。`R0204.1` 直近配置 |
| **`NT0301`** | `ADX_RED_150_040` | `VBUS` (`1.50 mm`) | `VBUS_LDO_IN` (`0.40 mm`) | `VBUS` 2A 幹線から LDO 入力（`<= 150 mA`）を異径分離。`N_C0301.1` / `U0301.1` 直近配置 |

- **`3V3` 出力累計容量**: ボード上固定容量 = `N_C0302 (4.7 µF)` + `N_C0303 (0.1 µF)` = **`4.8 µF`**（実効 `~3.16 µF`）。TI `TPS70933` 安定動作範囲 `2.2〜47 µF` に対し十分な余裕あり。
- **電源ドメイン横断スニークパス確認**:
  - `R0201/R0202`（`3V3` → `P06_SCL / P07_SDA`）は既定未実装（Bare PCB）。実装時かつ `R0301` 開放等で `3V3` 無給電時にバス側 I2C が High だと `R0201/R0202` 経由で `3V3` 側（`LED0401`・`R0401`）へ微弱電流が回り込む点は G7 `USER_GUIDE.md` へ明記（G2 監査申し送り継承）。
  - `VBUS`（4.5–5.5V）と 3.3V ロジック間は `U0301`（30V 耐圧 LDO）のみで結合し、信号線との混触経路は構造上ゼロ。

---

## 5. G4〜G8 へのトポロジ・DFM 引継ぎ契約（`TOPO-01` 〜 `TOPO-05`）

1. **`TOPO-01`（直結ブレイクアウト ＆ コプレーナ保護）**: `CN0101` を `(44.0, 51.0) mm` に Hard Lock、`J0201` を `(44.0, 42.27) mm` に整列し全 20 列を交差ゼロ直結。Pins `1, 3, 5` を連続 GND ガード、Pin `16` を `VBUS` 防火壁として配線。
2. **`TOPO-02`（`VBUS` 2×2 ベタ結合 ＆ `NT*` 分離）**: `CN0101.17-20` と `J0201.33-40` を `>= 1.50 mm` ソリッド Top ベタで結合し、`NT0201`/`NT0301` 経由でのみ支線を取り出す。
3. **`TOPO-03`（`U0301` `EN` 完全孤立 ＆ 熱/バイパス）**: `U0301.3 (EN)` パッドへスタブ・ビア・TP を一切出さない。`N_C0301..03` は `<= 2 mm` 直近配置、`U0301.2 (GND)` へ広大 GND ベタ＋サーマルビア（`>= 0.30 mm`）。
4. **`TOPO-04`（`3V3` 経路 ＆ 切離しジャンパ）**: `U0301.5 → N_C0302/03 → R0301 (0Ω) → 3V3` レールを全区間 `>= 0.40 mm` で配線。
5. **`TOPO-05`（マイクロドリルゼロ ＆ `NT*` 同期）**: 全ビア `>= 0.30 mm` 厳守。G5/G6 で `sync_reducer_pads.mjs` により `NT0201`/`NT0301` 橋接銅を同期（マスク/ペースト開口 0）。
