<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ANDON Gate 3 独立敵対的全頁横断監査レポート（`3_nets/cross_page_audit.md`）

- **対象プロジェクト**: `ADX Prototype CARD`（`hardware/SANDBOX/ADX/Prototype_CARD` / EasyEDA 統合プロジェクト: `Sandbox_ADX_Prototype_CARD_INTEGRATED`）
- **プロジェクト UUID / PCB UUID**: `cd61f6af4f14df52a1f1dc348ccf43990fcd16feb9dfc5ef799582ccbef78a7b` / `4a0de1a7f0ae4aa8`
- **監査実施日**: 2026-12-03
- **監査ロール**: 設計コンテキスト隔離・Read-Only 独立敵対的クロスページ監査官（PBP R3 / ANDON Gate 3 / PBP v3.0 Gate 2）
- **適用規約・SSOT**:
  - `hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§3：`P3-01`〜`P3-06`）
  - `docs/spec/ADX_PINOUT.md`（**`ADX-BUS-SPEC-v5.0`**）
  - `docs/ja/8858_formfactor.md`（**8858 Form Factor 規格**）
  - `hardware/SANDBOX/ADX/Prototype_CARD/1_architecture/architecture_contract.md`（**v1.1 Bare PCB 製造契約**）
  - `hardware/library/reducer_pad/spec/catalog.json`（v1.1.0）
  - `hardware/SANDBOX/ADX/Prototype_CARD/parts_db/parts.sqlite`（Read-Only 直接 SQL 照合）

> [!NOTE]
> **一次情報主義の遵守**: 本監査は `net_review.md` および `bom_lock.md` の主張・要約を一切信用せず、実ディスク上の全 4 頁 `2_pages/S*/sheet.json`、`3_nets/integrated/*` 生出力、`3_nets/*.json` / `reference_bom.csv`、`parts_db/parts.sqlite`、`catalog.json`、および G2 各頁 `audit.md` 申し送りを直接読取・再計算した一次エビデンスのみに基づいて判定した。

---

## 1. 総合判定（Overall Verdict）

| 項目 | 判定・実測結果 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **チェック項目集計（`P3-01`〜`P3-06`）** | **`FAIL: 0 / WARN: 2 / PASS: 4`** |
| **ゲート通過可否（Gate 3 Status）** | **`CLEARED`**（`FAIL = 0`。下表 2 件の `WARN` を人間マネージャーが認知し G4〜G8 へ確実に引き継ぐことを条件に Gate 3 通過・G4 Pre-Place 進行可） |

### 判定要旨
- **構造・データ整合・ルール注入・鮮度チェーン（`P3-01`, `P3-03`, `P3-05`, `P3-06`）はすべて `PASS`（欠陥 0 件）**：
  - 統合 SCH DRC は **`strictPass = true`**（Error `0` / Warning `0` / Float `0` / `SHOWDANDLING` `0`）。全 17 フットプリント（実部品 15 点 ＋ `NT*` 2 点）・19 ネット・101 ピン（接続 99 ＋ 意図的 N.C. 2）が全一次ファイル間で 100% 一致。
  - 真の **`One Net, One Rule`** として全 19 ネットを 6 NetClass へ過不足なく割当済み。`parts.sqlite` × `catalog.json` からの独立再計算で全 99 接続ピンの狭パッドブロッカー **`0` 件**・Constraint Region **`0`**・全ビア穴径 **`>= 0.30 mm`**・注入ルール読戻し差異 **`0` 件**・ライブ未配線パッド DRC **`0` 件**を確認。
  - v1.1 Bare PCB 製造契約に基づき `sch_bom_easyeda.csv` = **`0` データ行**、`sch_netlist_easyeda.json` = **17/17 要素すべて `Add into BOM = no / Convert to PCB = yes`**、`NT*` 混入 **`0` 件**。ユーザー手はんだ用 `reference_bom.csv`（15 点 / 12 ユニーク LCSC 品番）も `sheet.json` × `parts.sqlite` と差異 **`0` 件**・原価計算誤差 **`$0.0000`**。
  - R9 SHA-256 鮮度チェーンは実ディスク全 4 頁 `sheet.json` の自前再計算値と `3_nets/` 全 5 JSON が **100% 完全一致（`[STALE]` 0 件）**。
- **残存 `WARN` 2 件（いずれも設計欠陥ではなく運用境界・下流物理検証の明示管理項目）**：
  1. **`P3-02`（`WARN`）**: クロスページ電気・ピン配列・出力容量は完全適合だが、① `U0301` (`TPS70933DBVR`, SOT-23-5, $R_{\theta JA}=212.1\,^\circ\text{C/W}$) の $V_{\text{BUS}}=5.5\,\text{V}$ 連続時の高温ディレーティング上限（$150\,\text{mA}$ 時 $T_A \le 55.0^\circ\text{C}$、$85^\circ\text{C}$ 時 $\le 85\,\text{mA}$）および $V_{\text{BUS}}=4.5\,\text{V}$ 時の最悪ドロップアウト余裕（$\sim 120\,\text{mA}$）、② 任意オプション `R0201/R0202`（既定未実装）実装かつ `3V3` 無給電（`R0301` 開放等）時の I2C バス経由スニーク電流（`0.57〜0.76 mA`、`3V3` ノード `2.46〜2.67 V` 浮上による `LED0401` 微弱ゴースト点灯）を G7 `USER_GUIDE.md` へ明記必須。
  2. **`P3-04`（`WARN`）**: フットプリント／パッド寸法の破綻は 0 件だが、① `CN0101`（`C9039`）の PBT 耐熱限界（`+220℃ / 10s max`）・実ドリル径（PDF `Φ1.00 mm` vs 角ピン最大対角 `0.976 mm` vs 8858 標準 `Φ1.10 mm`）・センターキー向き・ラッチ開脚幅 `~58 mm`、② `U0301` Pin 2 GND 放熱ビア＆Pin 3 `EN` キープアウト、③ `C29823` 実厚 `1.90 mm`（3D モデル差 `+0.60 mm`）、④ `LED0201/LED0401` 手はんだ `300℃/3s/1 回`＆超音波洗浄厳禁＆カソードシルク、⑤ `J0401` 無極性 2×5P 表裏シルク＆穴径 `Φ1.20 mm` を G4〜G8 で実測検証必須。

---

## 2. Gate 3（Phase 3）独立監査チェックリスト総括（`P3-01` 〜 `P3-06`）

| ID | 検証カテゴリ | 判定 | 一次データ独立検証サマリ（定量エビデンス） |
| :-: | :--- | :-: | :--- |
| **`P3-01`** | **統合 SCH DRC ＆ ネットリスト完全性** | **`PASS`** | `sch_drc_report.json`: `strictPass = true`, `verbose = []`（Error 0 / Warn 0 / Float 0 / `SHOWDANDLING` 0）。17 フットプリント（実 15 + `NT*` 2）・19 ネット・99 接続ピン + 2 意図的 N.C. = 101 ピンが `sch_netlist_easyeda.json` × 4 頁 `sheet.json` × `sch_netlist_verify.json` × `net_inventory.json` で差異 `0` 件。記名規約 17/17 適合。 |
| **`P3-02`** | **電源ドメイン横断 ＆ 過渡・総和** | **`WARN`** | `CN0101` 20/20 ピン・`J0201` 40/40 ピン（20 ペア）が `ADX-BUS-SPEC-v5.0` と誤差 0 完全一致。`NT0201`/`NT0301` Wide/Thin 向き正常。`U0301.3 (EN)` 完全孤立、`3V3` 固定容量 `4.8 µF`（実効 `>= 2.70 µF`）は安定範囲 `2.2–47 µF` 内。**【WARN】** `U0301` の高温/低電圧運用上限（`5.5V/150mA` 時 $T_A \le 55^\circ\text{C}$, `85℃` 時 $\le 85\,\text{mA}$, `4.5V` 時 $\sim 120\,\text{mA}$）および `R0201/R0202` 実装×`3V3` 無給電時のスニーク電流（`0.57–0.76 mA`）を文書明記必須。 |
| **`P3-03`** | **真の `One Net, One Rule` ＆ ルール注入** | **`PASS`** | 全 19 ネットを 6 NetClass へ 100% 割当（幹線細線妥協ゼロ）。`parts.sqlite` × `catalog.json` で全 99 接続ピンを独立再照合し `pad_width_audit.json` 差異 `0` 件・ブロッカー `0` 件・Constraint Region `0`。Pad `0.15 mm` / Track `0.20–0.30 mm` 分離、外形 `0.508 mm`、全ビア穴径 `>= 0.30 mm`。`pcb_rules_applied.json` 読戻し差異 `0` 件・ライブ未配線パッド DRC `0` 件。 |
| **`P3-04`** | **パッケージ物理 ＆ サーマル制約（`AUD-12` 級）** | **`WARN`** | 全 12 使用品番＋2 `NT*` の実測パッド間隔はすべて `>= 0.351 mm >> 0.15 mm`（最小 `U0301` SOT-23-5 `0.351 mm`）。**【WARN】** `CN0101`（PBT `+220℃/10s`、実ドリル径 vs `Φ1.10 mm`、Pin 1/キー、ラッチ `~58 mm`）、`U0301`（Pin 2 GND 放熱ビア、Pin 3 `EN` スタブ厳禁）、`C29823` 実厚 `1.90 mm`、`LED` 手はんだ/超音波洗浄禁止/極性、`J0201`/`J0401` 穴径＆無極性シルクを G4〜G8 必須確認事項として拘束。 |
| **`P3-05`** | **Bare PCB BOM 0 行契約 ＆ 参考 BOM 3 点突合** | **`PASS`** | `sch_bom_easyeda.csv` = データ `0` 行（ヘッダのみ、`NT*` 混入 0）。`sch_netlist_easyeda.json` = 17/17 要素すべて `Add into BOM = no / Convert to PCB = yes`。`reference_bom.csv`（15 点 / 12 ユニーク LCSC、`NT*` 混入 0）は 4 頁 `sheet.json` × `parts.sqlite` と差異 `0` 件。原価再計算：フル 15 点 `@1=$1.2289 / @100=$0.9788`、Smart Zone 10 点 `@1=$0.8247 / @100=$0.6605`（誤差 `$0.0000`・ティア計算バグなし）。 |
| **`P3-06`** | **R9 SHA-256 鮮度チェーン** | **`PASS`** | 実ディスク上 4 頁 `2_pages/S*/sheet.json` の SHA-256 を自前再計算し、`project_ref.json`・`net_inventory.json`・`net_rules.json`・`pad_width_audit.json`・`pcb_rules_applied.json` の全 5 ファイル（および各頁 `project_ref.json` 4/4）と **100% 完全一致（`[STALE]` 0 件）**。 |

---

## 3. 項目別独立検証エビデンス詳細（`P3-01` 〜 `P3-06`）

### 3.1 `P3-01`: 統合 SCH DRC ＆ ネットリスト完全性 — **`PASS`**

1. **統合 SCH DRC（`3_nets/integrated/sch_drc_report.json` 直接読取）**:
   - `{"strictPass": true, "verbose": []}` — Error **`0`** / Warning **`0`** / 浮遊ピン **`0`** / `SHOWDANDLING` **`0`**。
   - G2 単体頁監査時に残存していたクロスページ由来 `SHOWDANDLING` 警告（`S01`: 11 件、`S03`: 2 件）が、全 4 頁統合によって 100% 解消されたことを独立確認。
2. **全 17 部品・全 101 ピン・全 19 ネットの 4 点突合**:
   - `sch_netlist_easyeda.json`（生出力）、全 4 頁 `2_pages/S*/sheet.json`、`sch_netlist_verify.json`、`net_inventory.json` を独立スクリプトで突き合わせた結果：
     - **フットプリント総数**: **17 点**（実部品 15 点 ＋ Reducer Pad 2 点：`NT0201`, `NT0301`）
     - **総ピン数**: **101 ピン** ＝ 接続済 **99 ピン** ＋ 意図的 N.C. **2 ピン**（`U0301.3 (EN)`, `U0301.4 (NC)`）
     - **ネット総数**: **19 ネット**（Global Flag 3 本：`GND`, `VBUS`, `3V3` ／ Cross-Page NetPort 11 本：`ADX_P01_AIN`〜`ADX_P11_SCK` ／ Intra-Page 5 本：`VBUS_LED_5V`, `LED_5V_ANODE`, `VBUS_LDO_IN`, `3V3_LDO_OUT`, `LED_3V3_ANODE`）
     - **4 ファイル間ネット/ピン差異**: **`0` 件**（`sch_netlist_verify.json`: `ok = true`, `errors = []`）。
     - **意図的 N.C. 一致**: `sch_netlist_easyeda.json` 上の未接続ピン `['U0301.3', 'U0301.4']` は `S03_LDO_TPS70933/sheet.json` の `intentional_nc` と 100% 一致。
3. **記名規約（`pbp_naming_convention.md` v1.0）適合性**:
   - 正規表現 `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$` に対し全 17 リファレンスが **17/17 適合**、タグ除去ベース `<Prefix><PP><EE>` は **17/17 一意**。
   - *(軽微 NOTE)* 全 4 頁 `sheet.json` の `pbp_meta.status` 文字列は `"Draft"` 表記のまま残存するが、`revision: "v1.1"` および R9 SHA-256 鮮度チェーンで一意管理されており電気・データ整合上の支障はない。

---

### 3.2 `P3-02`: 電源ドメイン横断 ＆ 過渡・総和 — **`WARN`**

#### (1) `ADX-BUS-SPEC-v5.0` 1:1 ピン完全照合（`CN0101` 全 20 ピン ＆ `J0201` 全 40 ピン）
`sch_netlist_easyeda.json` の `pinInfoMap` から全 60 ピンを直接抽出し、`docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0` §3）と 1 ピンずつ照合した。**差異 `0` 件（`CN0101`: 20/20、`J0201`: 40/40 = 20 ペア全一致）**。

| Wire # | `ADX-BUS-SPEC-v5.0` 定義 | `CN0101` 実ネット | `J0201` ペア実ネット（Odd / Even） | 役割・シールド構造 | 判定 |
| :-: | :--- | :--- | :--- | :--- | :-: |
| **1** | `GND` | `1`: `GND` | `1, 2`: `GND` / `GND` | 外縁 ESD / `P01` ガード① | **PASS** |
| **2** | `P01 (AIN)` | `2`: `ADX_P01_AIN` | `3, 4`: `ADX_P01_AIN` | コプレーナ保護アナログ（旧 `S00` 非混入） | **PASS** |
| **3** | `GND` | `3`: `GND` | `5, 6`: `GND` / `GND` | `P01`/`P02` 分離シールド | **PASS** |
| **4** | `P02 (EXTCLK)` | `4`: `ADX_P02_EXTCLK` | `7, 8`: `ADX_P02_EXTCLK` | コプレーナ保護クロック/PWM | **PASS** |
| **5** | `GND` | `5`: `GND` | `9, 10`: `GND` / `GND` | クロック/UART 分離シールド | **PASS** |
| **6** | `P03 (UART_DE)` | `6`: `ADX_P03_DE` | `11, 12`: `ADX_P03_DE` | RS-485 DE（＋`S02` `R0203` 10kΩ PD 土地） | **PASS** |
| **7** | `P04 (UART_TX)` | `7`: `ADX_P04_TX` | `13, 14`: `ADX_P04_TX` | UART TX / 3.3V GPIO | **PASS** |
| **8** | `P05 (UART_RX)` | `8`: `ADX_P05_RX` | `15, 16`: `ADX_P05_RX` | UART RX / LIN / 3.3V GPIO | **PASS** |
| **9** | `P06 (I2C_SCL)` | `9`: `ADX_P06_SCL` | `17, 18`: `ADX_P06_SCL` | I2C SCL（＋`S02` `R0201` 2.2kΩ PU 土地） | **PASS** |
| **10** | `P07 (I2C_SDA)` | `10`: `ADX_P07_SDA` | `19, 20`: `ADX_P07_SDA` | I2C SDA（＋`S02` `R0202` 2.2kΩ PU 土地） | **PASS** |
| **11** | `GND` | `11`: `GND` | `21, 22`: `GND` / `GND` | I2C / SPI 境界シールド | **PASS** |
| **12** | `P08 (SPI_CS)` | `12`: `ADX_P08_CS` | `23, 24`: `ADX_P08_CS` | SPI CS / 3.3V GPIO | **PASS** |
| **13** | `P09 (SPI_MOSI)` | `13`: `ADX_P09_MOSI` | `25, 26`: `ADX_P09_MOSI` | SPI MOSI / 3.3V GPIO | **PASS** |
| **14** | `P10 (SPI_MISO)` | `14`: `ADX_P10_MISO` | `27, 28`: `ADX_P10_MISO` | SPI MISO / 3.3V GPIO | **PASS** |
| **15** | `P11 (SPI_SCK)` | `15`: `ADX_P11_SCK` | `29, 30`: `ADX_P11_SCK` | SPI SCK / 3.3V GPIO | **PASS** |
| **16** | `GND` | `16`: `GND` | `31, 32`: `GND` / `GND` | `VBUS` 短絡保護防火壁 | **PASS** |
| **17–20** | `VBUS` (`4.5–5.5V`) | `17–20`: `VBUS` | `33–40`: `VBUS` (8 穴) | 2×2 双方向 2A–3A 電源幹線クラスタ | **PASS** |

#### (2) `VBUS` 2A/3A 幹線 ＆ `NT0201`/`NT0301` Wide/Thin 向き検証
- **`NT0201`** (`ADX_RED_150_025`, `ADX_FP_RED_150_025`): Pin 1 (`W`, `1.50 mm`) → `VBUS`、Pin 2 (`T`, `0.25 mm`) → `VBUS_LED_5V` → `R0204 (2.2kΩ)` → `LED_5V_ANODE` → `LED0201 (A→K)` → `GND`。Wide/Thin 向き 100% 正常。
- **`NT0301`** (`ADX_RED_150_040`, `ADX_FP_RED_150_040`): Pin 1 (`W`, `1.50 mm`) → `VBUS`、Pin 2 (`T`, `0.40 mm`) → `VBUS_LDO_IN` → `N_C0301 (4.7µF)` ＋ `U0301.1 (IN)`。Wide/Thin 向き 100% 正常。
- **`VBUS` 電流総和**: オンボード定常消費は `LED0201 (~1.0 mA)` + `LED0401 (~1.2 mA)` + `U0301 Iq (~1 µA)` = **約 `2.2 mA`**。3V3 LDO 満負荷（`150 mA`）時でも Smart Zone 合計は **`~151.3 mA`**（`VBUS` 2A–3A 許容の `< 8%`、`CN0101` 4 ピン並列 `12 A` 許容の `1.3%`）。

#### (3) `U0301` (`TPS70933DBVR`) `EN` 孤立・`3V3` 累計容量・熱/ドロップアウト独立再計算
- **`EN` 孤立 ＆ 入力耐圧**: `U0301.1 (IN)` 定格 `30 V`（絶対最大 `32 V`、`ADX-BUS-SPEC-v5.0` §4.5 の `>= 10 V` 基準に対し `5.45×` 余裕）。`U0301.3 (EN)`（絶対最大 `7 V`・内部 `300 nA` プルアップ）および `U0301.4 (NC)` はネットリスト上で完全未接続（意図的 N.C.・緑 `×`）。
- **`3V3` 出力累計容量**: オンボード固定容量は `N_C0302 (4.7 µF 50V X7R)` + `N_C0303 (100 nF 50V X7R)` = **公称 `4.8 µF`**（DC バイアス・公差・温度最悪実効 `>= 2.70 µF`、代表 `~3.16 µF`）。TI SBVS186G 安定範囲 **`2.2〜47 µF`**（実効下限 `1.5 µF`）に対し十分適合（ユニバーサル領域ユーザー追加可能残余容量 **`~42.2 µF`**）。
- **【`WARN-1`：高温時熱ディレーティング ＆ `4.5V` ドロップアウト運用境界】**:
  SOT-23-5 パッケージ（$R_{\theta JA} = 212.1\,^\circ\text{C/W}$、推奨 $T_{J,\max} = 125^\circ\text{C}$）で独立再計算した結果：

  | $V_{\text{BUS}}$ | $I_{\text{OUT}}$ | $P_D = (V_{\text{BUS}}-3.3)I_{\text{OUT}}$ | $\Delta T = P_D \cdot R_{\theta JA}$ | $T_J \le 125^\circ\text{C}$ 許容最大 $T_A$ | 備考 |
  | :---: | :---: | :---: | :---: | :---: | :--- |
  | `5.5 V` | `150 mA` | `330.0 mW` | `+70.0 ℃` | **`55.0 ℃`** | 室温は 150mA 可、高温時はディレーティング必須 |
  | `5.5 V` | `118 mA` | `259.6 mW` | `+55.1 ℃` | **`69.9 ℃`** | $T_A = 70^\circ\text{C}$ 連続上限目安 |
  | `5.5 V` | `85 mA` | `187.0 mW` | `+39.7 ℃` | **`85.3 ℃`** | $T_A = 85^\circ\text{C}$ 連続上限目安 |
  | `5.0 V` | `150 mA` | `255.0 mW` | `+54.1 ℃` | **`70.9 ℃`** | 標準 5.0V 給電時 |
  | `4.5 V` | `150 mA` | `180.0 mW` | `+38.2 ℃` | **`86.8 ℃`** | ただし $V_{\text{DO,max}}=1.40\,\text{V} > 1.20\,\text{V}$ ヘッドルーム（typ `0.96 V` 可、最悪保証上限 `~120 mA`） |

#### (4) 異ドメイン間スニークパス解析（`R0201`/`R0202` 任意実装時）
- **【`WARN-2`：`R0201/R0202` 実装 × `3V3` 無給電時の回り込み】**:
  Bare PCB 既定状態および推奨 Smart Zone 実装状態では `R0201/R0202` は未実装のためスニークパスは **ゼロ**。しかし、ユーザーが `R0201/R0202`（各 `2.2 kΩ`）を手はんだ実装した状態で `R0301`（`0 Ω`）を除去（または `U0301` 未実装）し、`3V3` 無給電のまま外部 Core 側が `ADX_P06_SCL` / `ADX_P07_SDA` を `3.3 V` HIGH に駆動した場合：
  - `R0201 ∥ R0202 = 1.1 kΩ` → `3V3` → `R0401 (1.0 kΩ)` → `LED0401`（$V_F = 1.7〜2.1\,\text{V}$）の経路で **`0.57〜0.76 mA`** が回り込み、`3V3` ノード電位が **`2.46〜2.67 V`** まで浮上する（`LED0401` の微弱ゴースト点灯および I2C バス HIGH レベル低下を誘発）。
  - なお `VBUS` 側への逆流は `U0301` 内蔵逆流防止（$10\,\text{nA}$ typ）および `R0301` 開放により完全遮断される。G7 `USER_GUIDE.md` にて「`R0201/R0202` を実装する場合は `3V3` 常時給電を前提とし、`R0301` 開放・`U0301` 未実装運用と併用しないこと」を明記する必要がある。

---

### 3.3 `P3-03`: 真の `One Net, One Rule` ＆ 実行可能 PCB ルール注入 — **`PASS`**

1. **全 19 ネット 100% NetClass 割当 ＆ 細線妥協ゼロ**:
   - `net_rules.json` と `sch_netlist_easyeda.json` を独立照合した結果、全 19 ネットが重複・欠落ゼロで 6 NetClass へ割当済み。
   - `VBUS`（`POWER_2A`）の `minWidth = 1.20 mm / default = 1.50 mm` および `VBUS_LDO_IN / 3V3_LDO_OUT / 3V3`（`POWER_LOGIC`）の `minWidth = 0.40 mm / default = 0.50 mm` に一切の細線妥協なし。
2. **`pad_width_audit.json` の `parts.sqlite` × `catalog.json` 独立再計算**:
   - `parts_db/parts.sqlite`（`part_pins`, `domain = 'pcb'`）および `hardware/library/reducer_pad/spec/catalog.json` から全 19 ネット・全 99 接続ピンの有効パッド入口幅を自前再計算し、`pad_width_audit.json` と突き合わせた結果：**差異 `0` 件・狭パッドブロッカー `0` 件・Constraint Region `0`**。

| NetClass | 要求幅 (min/def/max) | ビア (OD/Drill) | Track / Pad 離隔 | 外形離隔 | 所属ネット数 | 独立再計算最狭パッド（ピン名） | 余裕 | 読戻し一致 |
| :--- | :---: | :---: | :---: | :---: | :-: | :--- | :---: | :-: |
| **`POWER_2A`** | `1.20 / 1.50 / 5.00 mm` | `0.70 / 0.35 mm` | `0.25 / 0.15 mm` | `0.508 mm` | 1 (`VBUS`) | `1.500 mm` (`NT0201.1`, `NT0301.1`) | `+0.300 mm` | **100%** |
| **`POWER_LOGIC`** | `0.40 / 0.50 / 1.50 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `0.508 mm` | 3 (`VBUS_LDO_IN`, `3V3_LDO_OUT`, `3V3`) | `0.400 mm` (`NT0301.2`) / `0.599` (`U0301.5`) / `0.808` (`R0201.1`) | `+0.000 mm` | **100%** |
| **`POWER_BRANCH`** | `0.25 / 0.30 / 1.00 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `0.508 mm` | 1 (`VBUS_LED_5V`) | `0.250 mm` (`NT0201.2`) | `+0.000 mm` | **100%** |
| **`COPLANAR_SIG`** | `0.25 / 0.30 / 0.60 mm` | `0.60 / 0.30 mm` | `0.30 / 0.15 mm` | `0.508 mm` | 2 (`ADX_P01_AIN`, `ADX_P02_EXTCLK`) | `1.524 mm` (`CN0101.2`, `CN0101.4`) | `+1.274 mm` | **100%** |
| **`STD_SIG`** | `0.25 / 0.25 / 0.60 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `0.508 mm` | 11 (`ADX_P03_DE`..`P11_SCK`, `LED_*`) | `0.808 mm` (`R0201..0204`, `R0401`) | `+0.558 mm` | **100%** |
| **`GND`** | `0.25 / 0.40 / 3.00 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `0.508 mm` | 1 (`GND`) | `0.599 mm` (`U0301.2`) | `+0.349 mm` | **100%** |

3. **実行可能 PCB ルール注入 ＆ 読戻し検証（`3_nets/integrated/pcb_rules_applied.json`）**:
   - `importOk = true`、`pcbCompCount = 17`（うち `ntPcbComps = ["NT0201", "NT0301"]`）、`pcbNetCount = 19`。
   - `overwriteCfgOk = true`, `saveCfgOk = true`, `overwriteNetRulesOk = true`, `colorOkCount = 19` (`colorFailList = []`), `readbackDiffs = []`。
   - `readbackTrackRules`・`readbackViaRules`・`spacingMatrixSummary`・`readbackClasses`・`readbackNetRules`（全 6 クラス・配下 19 ネットの `Safe Spacing` / `Track` / `Via Size` 個別バインド）を `net_rules.json` と全数比較し、**差異 `0` 件**を確認。
   - **マイクロドリル排除**: グローバル `viaSize` (`0.60 / 0.30 mm`) および全 6 クラス `VIA_*` すべて `viaInnerdiameterMin >= 0.30 mm`（浮動小数点表現 `0.2999994 mm` = EasyEDA mil 換算丸め誤差 `0.6 nm`）。
   - **ライブ未配線パッド DRC**: `liveFootprintPadDrcErrorCount = 0`, `liveFootprintPadDrcErrors = []`。
   - *(軽微 NOTE)* `spacingMatrixSummary.copperThickness2oz` に EasyEDA 既定値 `board_outline_mm = 0.3` が残存するが、`isSetDefault = false`（本基板は 1 oz：`copperThickness1oz` `isSetDefault = true`、`board_outline_mm = 0.508`）かつ全 6 NetClass が専用 `CLR_*`（すべて `0.508 mm`）に個別バインドされているため実効上の影響はない。

---

### 3.4 `P3-04`: パッケージ物理 ＆ サーマル制約（`AUD-12` 級） — **`WARN`**

`parts_db/parts.sqlite`（`part_pins` 実測パッド座標・寸法）および各頁 G2 独立 PDF 監査（原本メーカー PDF 視覚読取結果）を横断検証した。全 17 フットプリントの最小パッド間ギャップは **`0.351 mm`**（`U0301` SOT-23-5）であり、Pad 離隔ルール `0.15 mm` に対して十分な製造余裕を持つが、以下の物理・熱制約を下流（G4〜G8）へ厳格拘束する。

| 対象部品（品番 / FP） | 実測パッド寸法 ＆ 最小ギャップ | 物理・熱・実装制約（原本 PDF / 8858 根拠） | 下流検証ゲート |
| :--- | :--- | :--- | :---: |
| **`CN0101`** (`C9039` / `IDC-TH_HORNBUCKLE-2.54MM-20`) | THT `1.524 × 1.524 mm`（ピッチ `2.54 mm`, ギャップ `1.016 mm`）。Pin 1 `(-11.43, -1.27)` | ① **PBT ハウジング `+220℃ / 10s max`**（リフロー厳禁 → Bare PCB 手はんだ契約で回避）。<br>② 中心 `(44.0, 51.0) mm` 時 Pin 1 = `(32.57, 49.73) mm`・センターキー下向き（`-Y`）。<br>③ **【WARN】** PDF 推奨穴径 `Φ1.00 mm` vs 角ピン最大対角 `0.976 mm` vs 8858 標準 `Φ1.10 mm` の実ドリル径確認必須。<br>④ ラッチ全開幅 **`~58 mm`**（`X = 15.0〜73.0 mm`）・リード裏面突出 `~1.9 mm`。 | **G4 / G7 / G8** |
| **`U0301`** (`C89347` / `SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR`) | SMD `1.100 × 0.599 mm`（ピッチ `0.95 mm`, ギャップ `0.351 mm`）。EP なし | ① **Pin 2 (`GND`) 主放熱経路**: 広大 GND ベタ＋サーマルビア（`>= 0.30 mm`）直結必須。<br>② **Pin 3 (`EN`) 厳格キープアウト**: `7 V` 絶対最大・`300 nA` 超高インピーダンス PU のためスタブ・ビア・TP 絶対禁止、フラックス残渣洗浄徹底。<br>③ 実厚最大 `1.45 mm`（3D `1.1 mm` 比 `+0.35 mm`）、TI 正品 Marking **`SDG`**。 | **G4 / G5 / G6 / G7** |
| **`N_C0301` / `N_C0302`** (`C29823` / `C1206`) | SMD `1.486 × 1.727 mm`（ギャップ `1.700 mm`） | ① **実厚最大 `1.90 mm`**（3D モデル `1.30 mm` 比 **`+0.60 mm`** — 筐体干渉評価は実厚基準）。<br>② `U0301.1/5` 直近 `<= 2 mm` 配置、手はんだ `<= 350℃ / 3s`（熱衝撃クラック回避）。 | **G4 / G5 / G7** |
| **`LED0201` (`C2297`) / `LED0401` (`C2296`)** (`LED0805-R-RD`) | SMD `1.001 × 1.400 mm`（ギャップ `1.100 mm`）。Pin 1 (`A/+`) `+1.052`, Pin 2 (`K/-`) `-1.049` | ① **0805 手はんだ条件 `300℃ / 3s / 1 回限り（<= 25W）`**・**超音波洗浄厳禁**。<br>② 動作温度上限 **`+85℃`**（基板全体の上限温度を律速）。<br>③ ネットリスト極性（`1=A/+`, `2=K/-`）100% 適合、G7 Top シルクへ明確なカソード標識必須。 | **G7 / G8** |
| **`J0201` (`C50980`) / `J0401` (`C225520`)** (2×20P / 2×5P THT) | THT `1.801 × 1.801 mm`（`J0201.1` `1.575 × 1.801`、ギャップ `0.739 mm`） | ① `J0201` を `(44.0, 42.27) mm` に整列し `CN0101` から全 20 列交差ゼロ直結（`CN0101` パッド間 `1.016 mm` に `0.30 mm` 配線＋`0.30 mm` 離隔＝`0.90 mm` が余裕通過）。<br>② `J0401` は無極性 2×5P のため表裏シルクへ **`3V3 (+)` 列 / `GND (-)` 列** 明記必須。実穴径 `Φ1.20 mm`（`J0201` 含む `.DRL >= 1.00 mm` を G8 確認）。 | **G4 / G7 / G8** |
| **`NT0201` / `NT0301`** (`ADX_FP_RED_150_025` / `040`) | `pitch = 1.40 mm`, Pad1長 `0.50` / Pad2長 `0.40`（ギャップ `0.95 mm`） | G5/G6 `sync_reducer_pads.mjs` で同一層橋接銅同期、マスク/ペースト開口 **`0`** を G8 `verify_reducer_pads.py` で検証。 | **G5 / G6 / G8** |

---

### 3.5 `P3-05`: Bare PCB BOM 0 行契約 ＆ 参考 BOM 3 点完全突合・原価検証 — **`PASS`**

1. **v1.1 Bare PCB 製造 BOM 0 行契約の独立検証**:
   - `3_nets/integrated/sch_bom_easyeda.csv`：総行数 **1 行**（タブ区切りヘッダ行のみ、**データ `0` 行**）、`NT*` リーク **`0` 件**。
   - `3_nets/integrated/sch_netlist_easyeda.json`：全 **17 要素**（実部品 15 ＋ `NT0201`, `NT0301`）すべて **`"Add into BOM": "no"`** かつ **`"Convert to PCB": "yes"`**（17/17 = 100%）。
   - 参考確認：全 4 頁個別 `2_pages/S*/bom.csv` もすべてデータ `0` 行へ同期済み。
2. **ユーザー任意手はんだ参考 BOM 3 点突合（`reference_bom.csv` × 全 4 頁 `sheet.json` × `parts_db/parts.sqlite`）**:
   - **ユニーク LCSC 品番数**: **12 品番**（Basic 8 / Extended 4、棚内予備 `C28323` 1µF は未使用）、**実部品総数**: **15 点**。
   - **`NT*` リーク検査**: `reference_bom.csv` に対する `NT*` / `ADX_RED_` 検査一致 **`0` 件**。
   - **12 品番全項目突合結果**: 品番・リファレンス集合・数量・MPN・フットプリント・`@1` 単価・`@100` 単価・`Ext Price @100`・DB 在庫スナップショットの 3 点差異 **`0` 件**。
   - **原価 ＆ 数量ティア計算の独立再検証**:
     - **全 15 点フル実装**: `@1` = **`$1.2289`**（`bom_lock.md`: `$1.2289`、誤差 `$0.0000`）、`@100` = **`$0.9788`**（`bom_lock.md`: `$0.9788`、誤差 `$0.0000`）。
     - **Smart Zone 推奨 10 点**（`CN0101`, `U0301`, `N_C0301`, `N_C0302`, `N_C0303`, `R0301`, `R0204`, `LED0201`, `R0401`, `LED0401`）：`@1` = **`$0.8247`**（誤差 `$0.0000`）、`@100` = **`$0.6605`**（誤差 `$0.0000`）。
     - **数量ティア妥当性**: 複数数量品 `C29823`（Qty=2 → 100 枚時 200 個、ティア `100–299` = `$0.0443`）および `C4190`（Qty=3 → 100 枚時 300 個、ティア `1–999` = `$0.0018`）とも単価ティア境界の取り違えなし。
   - **在庫状況（`parts.sqlite` `stock_history`）**: 全 12 品番 `is_buyable = 1`、最小在庫 `C50980` = `2,130` 個、他全品 `8,005〜43,495,130` 個と潤沢（`C9039` は DB `25,943` 個 @ 2026-11-29、`bom_lock.md` 記載のライブ照合 `25,207` 個 @ 2026-12-03 は Bare PCB 契約上工場調達外でありリスクなし）。

---

### 3.6 `P3-06`: R9 SHA-256 鮮度チェーン完全性 — **`PASS`**

実ディスク上の全 4 頁 `2_pages/S*/sheet.json` を直接バイナリ読込して SHA-256 を独立再計算し、`3_nets/` の全 5 JSON ファイル（および参考として各頁 `2_pages/S*/project_ref.json`）と照合した。**全 20/20 ハッシュエントリが 100% 完全一致（`[STALE]` 0 件）**。

| ページ | 実ディスク `sheet.json` 再計算 SHA-256 | `project_ref` | `net_inventory` | `net_rules` | `pad_width_audit` | `pcb_rules_applied` | 状態 |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| **`S01_BUS_IDC20P`** | `9beadc8bcd67e4245e441efddaf828b14cca149c6d919970a41ea32c6f797c73` | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S02_BUS_BREAKOUT_40P`** | `6ff4b4f517b64ba785677e0f9ab6f4e15c33db5dbc458549d75705166fc16055` | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S03_LDO_TPS70933`** | `8508ad770e2216060c7c31f5f972f888b83a3cee0508e102648e6fff633aa408` | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S04_PWR_RAIL_3V3`** | `7f18908b35204b4ea73dba9b23348d22af73770c8f9e8ee2fce628f3808c4667` | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |

> *(補足 NOTE)* G2 単体頁監査レポート（`2_pages/S*/audit.md`）記載の旧ハッシュ（`S01`: `17b8850a...`, `S02`: `816a424f...`, `S03`: `654dc849...`, `S04`: `c4c7ce47...`）は v1.0 時点のものであり、v1.1 Bare PCB 方針同期（全 15 実部品へ `add_into_bom: false` 付与）に伴い再生成された現行 v1.1 ハッシュに対し G3 全成果物が 100% 同期済みである。v1.0 → v1.1 での回路・ピン・ネット退行ゼロは `P3-01`・`P3-02`・`P3-05` にて全量独立検証済み。

---

## 4. 下流工程（G4 〜 G8）への必須申し送り事項

1. **G4（Pre-Place・8858 機械配置）**:
   - `8858_formfactor.md` §3.1 標準 Prohibited Area 8 領域（左右カードガイド `3.0 mm`、上下長辺 V カット `0.508 mm`、四隅 M3 コーナー `Φ3.30 mm` / `R = 5.0 mm` 一体ポリゴン）を先行ロックすること。
   - `CN0101` を `(44.0, 51.0) mm`（Pin 1 `(32.57, 49.73) mm`・センターキー `-Y`）へ Hard Lock、`J0201` を `(44.0, 42.27) mm` へ整列し、`CN0101` ラッチ開脚帯（`X = 15.0〜73.0 mm`, `Y = 46.1〜55.9 mm`）への背高部品侵入ゼロを確認すること。
   - `C29823`（実厚 `1.90 mm`）・`U0301`（実厚 `1.45 mm`）の実寸法で筐体干渉を評価すること。
   - `N_C0301` / `N_C0302` / `N_C0303` を `U0301` ピンから `<= 2.0 mm` 直近に配置すること。
2. **G5 / G6（配線・トポロジ・Reducer Pad 同期）**:
   - `TOPO-01`〜`TOPO-05` 厳守：`CN0101` → `J0201` 全 20 列交差ゼロ直結、Pins 1/3/5 連続 GND コプレーナガード、Pin 16 GND 防火壁、`VBUS` Pins 17–20 / `J0201.33–40` の `>= 1.50 mm` ソリッド Top ベタ結合。
   - `U0301.3 (EN)`・`U0301.4 (NC)` パッドへスタブ・ビア・TP を一切接続しないこと。`U0301.2 (GND)` へ広大 GND 銅箔＋サーマルビア（`>= 0.30 mm` 穴径）を配置すること。
   - `NT0201` / `NT0301` は `sync_reducer_pads.mjs` で同一層橋接銅を生成し、マスク／ペースト開口 `0` を維持すること。
   - 独立ユニバーサル THT 穴（I/O Edge 52 穴 `Φ1.25/1.95 mm`＋メイン `Φ0.91/1.52 mm`）および左右 Top SMD 翼（260 パッド `0.89×0.89 mm`）周囲で Bottom GND ベタのはんだ付けクリアランスを確保すること。
3. **G7（シルク ＆ `USER_GUIDE.md`）**:
   - Top シルクへ **`ADX-BUS v5.0`**（旧 `v4.x` 混挿防止）、`VBUS 5V (4.5~5.5V)`、`CN0101` Pin 1、`J0401` 表裏 **`3V3 (+)` / `GND (-)`** 列、`LED0201` / `LED0401` カソード極性標識を必ず印字すること。
   - `USER_GUIDE.md` へ以下を明記すること：① `U0301` 温度別電流上限（`5.5V` 時 `50℃:150mA / 70℃:<=115mA / 85℃:<=85mA`、`4.5V` 時 `~120mA`）および `3V3` 追加容量上限（残余 `~42 µF`）、② `R0201/R0202` 実装時は `3V3` 常時給電前提（`R0301` 開放・無給電時スニーク電流 `0.57–0.76 mA`）、③ 手はんだ耐熱制限（`CN0101` PBT `+220℃/10s max`、`LED` `300℃/3s/1 回`・超音波洗浄厳禁、`C29823` `<= 350℃/3s`）、④ ユニバーサル領域からの `VBUS` 無保護逆給電禁止。
4. **G8（独立 PCB / 製造バイナリ監査 ＆ JLCPCB Bare PCB リリース）**:
   - `.DRL` 実測で全ビア `>= 0.30 mm`（マイクロドリル `0`）、`CN0101`（`8858` 標準 `Φ1.10 mm` 適合性・対角 `0.976 mm` 余裕）・`J0201`・`J0401` の実ドリル径（`>= 1.00 mm`）を検証すること。
   - `verify_reducer_pads.py` で `NT0201` / `NT0301` の同一層橋接・マスク/ペースト開口 `0`・製造ファイル非混入を確認し、JLCPCB Bare PCB 発注備考へ意図的な Net-Tie 橋接（`NT0201`, `NT0301`）である旨を明記すること。

---

## 5. 独立監査サインオフ宣言（Independent Audit Sign-Off Statement）

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目別集計**: **`FAIL: 0 / WARN: 2 / PASS: 4`**（`P3-01`: `PASS`, `P3-02`: `WARN`, `P3-03`: `PASS`, `P3-04`: `WARN`, `P3-05`: `PASS`, `P3-06`: `PASS`）
- **ゲート通過判定（Gate 3 Status）**: **`CLEARED`**
- **サインオフ宣言**:
  私は設計スレッドから完全に隔離された Read-Only 独立敵対的クロスページ監査官として、`net_review.md` および `bom_lock.md` の要約に一切依存せず、`hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§3）、`ADX-BUS-SPEC-v5.0`、`8858_formfactor.md`、`architecture_contract.md`（v1.1）、実ディスク上の全 4 頁 `2_pages/S*/sheet.json`、`3_nets/integrated/` 生出力一式、`3_nets/` 全 SSOT ファイル、`parts_db/parts.sqlite`、および `catalog.json` を直接読取・再計算・突合した。その結果、統合 SCH DRC・ネットリスト完全性・`ADX-BUS-SPEC-v5.0` 60 ピン適合・真の `One Net, One Rule` および全 99 ピンパッド幅適合・注入ルール読戻し一致・v1.1 Bare PCB BOM 0 行契約＆参考 BOM 3 点突合・R9 SHA-256 鮮度チェーンのいずれにも重大欠陥（`FAIL`）は **`0` 件** であることを確認した。残存する `WARN` 2 件（`P3-02` の `U0301` 熱/ドロップアウト運用境界および `R0201/R0202` 任意実装時スニークパス、`P3-04` の物理・熱・ドリル/シルク下流検証項目）を人間マネージャーが認知し §4 の通り G4〜G8 へ確実に申し送ることを条件として、**`ADX Prototype CARD` の ANDON Gate 3（PBP v3.0 Gate 2）通過を `CLEARED` と正式にサインオフする。**

- **監査官署名**: Independent Read-Only Adversarial Cross-Page Auditor（PBP R3 / ANDON Gate 3）
- **検証日時**: 2026-12-03T02:12:00Z
