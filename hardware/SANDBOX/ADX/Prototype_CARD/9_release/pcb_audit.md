<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ANDON Gate 9 独立敵対的 PCB / DFM / 製造バイナリ監査レポート（`9_release/pcb_audit.md`）

- **対象プロジェクト**: `ADX Prototype CARD`（`hardware/SANDBOX/ADX/Prototype_CARD` / EasyEDA 統合プロジェクト: `Sandbox_ADX_Prototype_CARD_INTEGRATED`）
- **製造形態・版数**: **`v1.1` Bare PCB（ENIG 2 層 `FR4-TG155` `1.6 mm` `1 oz`・工場 SMT 発注 BOM = 0 件・ユーザー任意手はんだ向け `reference_bom.csv` 別途提供）**
- **プロジェクト UUID / PCB UUID**: `cd61f6af4f14df52a1f1dc348ccf43990fcd16feb9dfc5ef799582ccbef78a7b` / `4a0de1a7f0ae4aa8`
- **監査実施日**: 2026-12-03
- **監査ロール**: 設計コンテキスト隔離・Read-Only 独立敵対的 PCB / DFM / 製造バイナリ監査官（PBP R3 / PBP v3.0 Gate 3 / ANDON v0.4 Gate 9）
- **適用規約・SSOT**:
  - `hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§4：`PCB-AUD-01`〜`PCB-AUD-12`）
  - `hardware/SANDBOX/ADX/Prototype_CARD/1_architecture/architecture_contract.md`（**v1.1 Bare PCB 製造契約**）
  - `docs/spec/ADX_PINOUT.md`（**`ADX-BUS-SPEC-v5.0`**）
  - `docs/ja/8858_formfactor.md`（**8858 Form Factor 規格**）
  - `hardware/SANDBOX/ADX/Prototype_CARD/3_nets/cross_page_audit.md`（G3 独立監査申し送り §4）
- **監査対象一次バイナリ（実ディスク SHA-256 実測値）**:
  - `9_release/manufacturing/ADX_Prototype_CARD_v1_gerber.zip`（`149,395 bytes` / SHA-256: `3a88c8e0a030c58fdec331a7b76e272a72eca3d12467ffe5168f129d37bd64de`）
  - `9_release/manufacturing/ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv`（`102 bytes` / SHA-256: `bebd2cb47a0b1183aeba397c7f6ceaa95786b8c87b5a209317d8af568b4371c7`）
  - `9_release/manufacturing/ADX_Prototype_CARD_v1_reference_bom.csv`（`2,556 bytes` / SHA-256: `bb7805c6a851ce472bed05f5825a709fcfa924021221f010e6a701099db81474`）
  - `9_release/manufacturing/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro`（`172,917 bytes` / SHA-256: `7dbbca3562f25d456fcc0cad05cace2b22f09f5276e74662503aef1eeb8273b3`）
  - 実ディスク 4 頁 `2_pages/S*/sheet.json`、`3_nets/net_rules.json`、`3_nets/reference_bom.csv`、`4_preplace/preplace_plan.json`、`4_preplace/preplace_report.json`、`7_total_finish/copper_verification.json`、`8_ux_silk/silk_verification.json`、`9_release/{pcb_drc_report,sync_report,reducer_pad_audit,pcb_rules_verification}.json`、`outputs/p7_final_dump.json`、`USER_GUIDE.md`、および実レンダリング PNG 4 種。

> [!NOTE]
> **一次情報主義・独立バイナリ検証の遵守**: 本監査は設計側レポート・要約の主張を一切信用せず、実ディスク上の Gerber / Excellon Drill / `FlyingProbeTesting.json` バイナリを独自 Python パーサ（`RoundRect` マクロ開口を含む厳密幾何判定）で直接解析・再計算し、全 4 種のレンダリング PNG を直接目視検証した一次エビデンスのみに基づいて判定した。

---

## 1. 総合判定（Overall Verdict）

| 項目 | 判定・独立実測結果 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **全 12 項目集計（`PCB-AUD-01`〜`12`）** | **`FAIL: 0 / WARN: 2 / PASS: 10`** |
| **ゲート通過判定（Gate 9 Status）** | **`CLEARED`**（`FAIL = 0`。下記 `WARN` 2 件を人間マネージャーが認知し、JLCPCB Bare PCB 発注備考へ意図的 Net-Tie 橋接 `NT0201`/`NT0301` を明記することを条件にリリース・製造発注可） |

### 判定要旨 ＆ 残存 `WARN` 要約
- **電気・配線・DRC・Copper Lock・Reducer Pad・ドリル・テンティング・8858 禁止帯・BOM 整合・R9 鮮度チェーン（10/12 項目）はすべて `PASS`（重大欠陥 `FAIL = 0` 件）**:
  - ライブ EasyEDA PCB DRC は **`totalErrors = 0`**（接続 `0` / 非接続 `0`、`strictPass = true`）。真の `One Net, One Rule` を達成（Constraint Region `0`、全 136 トラックが `net_rules.json` の `minWidth` を 100% 適合、全 136 トラックが L1 Top のみで L2 信号分断 `0`）。
  - 3 点突合（`4_preplace/preplace_report.json` × `outputs/p7_final_dump.json` × Gerber ZIP 内 `FlyingProbeTesting.json`）で Hard Lock 部品 `CN0101` を含む全 17/17 部品の座標ドリフト **`0.00001 mm`（mil 換算丸め `10 nm` `<< 0.001 mm`）**・回転ドリフト **`0.0°`** を確認。
  - `.GTL` 生バイナリにて `NT0201`（`1.500→0.250 mm`）・`NT0301`（`1.500→0.400 mm`）の 5 頂点台形連続銅箔橋接ポリゴンを確認し、`.GTS`/`.GBS`/`.GTP` 開口 **`0` 件**・両 BOM への `NT*` 混入 **`0` 件**を独立証明。
  - `.DRL` 全 451 穴（NPTH 4 + PTH 447［うち Via 39］）で最小ドリル径 **`0.30000 mm`**（マイクロドリル **`0` 穴**）、Bottom ビアテンティング率 **`39 / 39 = 100.0%`**（Top も `39 / 39 = 100.0%`）。
  - `.GKO` 外形 `88.000 × 58.000 mm`（原点 `(0,0)`）・M3 NPTH 4 隅 `Φ3.300 mm`・8858 標準 8 禁止領域への銅箔侵入 **`0` 件**。特に左右 Top SMD 翼（260 パッド）の銅箔外縁は `X = 4.016 mm` / `83.985 mm` であり、`3.0 mm` カードガイド帯へ **`+1.015 mm`** 以上の余裕をもって非侵入であることを独立証明。
  - v1.1 Bare PCB 契約通り EasyEDA 製造 BOM は **データ `0` 行**、`reference_bom.csv`（12 品番 / 15 点）は `3_nets/reference_bom.csv` と **SHA-256 完全一致**。R9 SHA-256 鮮度チェーン（6 ファイル × 4 頁 ＝ **24/24 一致**）および Copper Lock SHA-256 チェーン（`7_total_finish` == `8_ux_silk` == `9_release`：`25b9f2cb...791783`）も 100% 無欠損。
- **残存 `WARN` 2 件（電気・安全・製造歩留まりを致命阻害しない軽微・公差・CAM 管理項目）**:
  1. **`PCB-AUD-08`（`WARN`）**: `CN0101`（`C9039`）の `.DRL` 実ドリル径が **`Φ1.000 mm`**（メーカー PDF・EasyEDA 標準準拠）であり、`0.64 ± 0.05 mm` 角ピンの最悪対角 `0.976 mm` に対する余裕が `+0.024 mm` とタイト（`8858_formfactor.md` §3 標準推奨は `Φ1.10 mm`）。JLCPCB PTH 公差下限側での挿入性を初回試作で確認し、Rev 2 で `Φ1.10 mm` 化推奨。
  2. **`PCB-AUD-10`（`WARN`）**: 独立 `RoundRect` 厳密幾何解析および PNG 目視により以下 3 点の軽微シルク所見を検出（いずれも極性/Pin 1 誤表示ゼロ・銅箔ランド非接触・製造可）：
     - ① `.GTO` vs `.GTS` で `N_C0303` の `RoundRect` マスク拡張縁に対し計 **5 ストロークの微小重畳（`0.008〜0.048 mm`）**（`J0401` 上辺シルク `0.048 mm` 侵入＋`N_C0303` 自枠 4 隅 `0.008 mm`；銅箔非接触、JLCPCB CAM 自動クリップ対象。*※設計側 `pcb_rules_verification.json` の `0` 件報告との差分を独立検出*）。
     - ② `LED0201`/`LED0401` の右側シルク外枠と `5V`/`3V` 文字左端が **`0.269 mm` 軽微接触**（`gerber_top_render.png` 目視・`.GTO` 実測ともに確認、判読可能）。
     - ③ `.GTO`（`1,889 / 2,457` 本、最小 `0.100 mm`）・`.GBO`（`2,984 / 3,362` 本、最小 `0.120 mm`）に JLCPCB 推奨シルク線幅下限 `0.15 mm`（`6 mil`）未満の細線が存在（CAM 補正または微細文字かすれリスク）。

---

## 2. 全 12 項目独立監査マトリクス（`PCB-AUD-01` 〜 `PCB-AUD-12`）

| 監査 ID | 検証カテゴリ | 判定 | 一次バイナリ独立実測エビデンス |
| :--- | :--- | :-: | :--- |
| **`PCB-AUD-01`** | **Live EasyEDA PCB DRC ＆ 領域ルール** | **`PASS`** | `pcb_drc_report.json`: `totalErrors = 0` (`connection = 0`, `nonConnection = 0`, `strictPass = true`)。`constraint_regions = 0`、`prohibit_regions = 8`（8858 標準 8/8 ロック）、`copper_lock_unchanged = true`。 |
| **`PCB-AUD-02`** | **人間 `Lock` 部品不動保証 ＆ 配置整合** | **`PASS`** | `preplace_report.json` × `p7_final_dump.json` × `gerber.zip/FlyingProbeTesting.json` 3 点突合：Hard Lock `CN0101` `(44.000, 51.000) mm, 0°` 含む全 17/17 部品の最大座標ドリフト **`0.00001 mm`**（`<< 0.001 mm`）、回転ドリフト **`0.0°`**。（※Bare PCB 契約につき CPL 非生成） |
| **`PCB-AUD-03`** | **Reducer Pad ＆ `One Net, One Rule` 完全性** | **`PASS`** | `sync_report.json` 2/2 同期・`reducer_pad_audit.json` 6/6 PASS。`.GTL` 独立解析で `NT0301`（`1.500→0.400 mm`）・`NT0201`（`1.500→0.250 mm`）の 5 頂点台形連続銅箔橋接を確認。`.GTS`/`.GBS`/`.GTP` 開口 **`0` 件**、両 BOM `NT*` リーク **`0` 件**。全 136 トラック幅違反 **`0` 件**。 |
| **`PCB-AUD-04`** | **電源幹線・トポロジ制約（`TOPO-01`〜`05`）** | **`PASS`** | `CN0101→J0201` 異ネット交差 **`0` 件**・Pins 1/3/5 コプレーナ GND ガード＆Pin 16 防火壁確認。`VBUS` 全 22 本 `1.500 mm`・幹線ビア **`0` 本**。`U0301.3 (EN)`/`U0301.4 (NC)` スタブ/ビア **`0` 件**。`N_C0301/02/03` 距離 `1.585 / 1.557 / 1.598 mm`（すべて `<= 2.0 mm`）。`3V3` 系全線 `0.500 mm`。 |
| **`PCB-AUD-05`** | **差動ペア ＆ マイクロドリル排除** | **`PASS`** | 差動ペア該当なし（`[]`）。`.DRL` 3 ファイル独立パース：全 451 穴（NPTH 4 + PTH 447［Via 39］）の最小ドリル径 **`0.30000 mm`**、`< 0.30 mm` マイクロドリル **`0` 穴**。PTH 内訳 `0.30×39 / 0.91×286 / 1.00×20 / 1.10×40 / 1.20×10 / 1.25×52` 完全一致。 |
| **`PCB-AUD-06`** | **リファレンス GND プレーン連続性** | **`PASS`** | L2 トラック **`0` 本**（`tracks_l1 = 136`, `tracks_l2 = 0`、最長 L2 ジャンパ **`0.000 mm`**）。`.GBL` は `region #0`（`18.50..76.50 × 24.55..57.30 mm`）＋`J0201.5/6` 接続 `region #1` のみで浮遊島 **`0` 件**。バス・`U0301` 直下分断 **`0` 件**。 |
| **`PCB-AUD-07`** | **サーマルビア規定 ＆ Bottom テンティング** | **`PASS`** | `U0301.2 (GND)` 近傍 `4.4 mm` 以内に GND ビア **5 本**（`6.0 mm` 以内 **7 本**、全基板 GND ビア **39 本**・すべて `Φ0.30/OD 0.60 mm`）。禁止箇所ビア **`0` 本**。`.GBS` 独立解析：**Bottom テンティング `39 / 39 = 100.0%`**（`.GTS` Top も `39 / 39 = 100.0%`）。 |
| **`PCB-AUD-08`** | **機械規格・外形・M3・キープアウト・V カット** | **`WARN`** | `.GKO` **`88.00000 × 58.00001 mm`**（原点 `(0,0)`, C0 直角）、M3 NPTH 4 隅 **`Φ3.300 mm`**、8858 標準 8 禁止領域への銅箔侵入 **`0` 件**（左翼 `X_min = 4.016 mm`・右翼 `X_max = 83.985 mm` で `3.0 mm` カードガイド余裕 **`+1.015 mm`**）、V カット突出 `0`。**【WARN】** `CN0101` 実ドリル `Φ1.000 mm` vs 角ピン最大対角 `0.976 mm` / 8858 標準 `Φ1.10 mm`。 |
| **`PCB-AUD-09`** | **配線幾何品質（45° / 鋭角 / 端数スタブ）** | **`PASS`** | 全 136 トラック独立解析：非 0°/45°/90° 配線 **`0` 本**、`< 0.05 mm` 微小スタブ **`0` 本**、自由頂点無面取り 90° ベント **`0` 箇所**、2 線折返し鋭角アシッドトラップ **`0` 箇所**（太電源幹線 45° Y 分岐 5 箇所のみ・無害）。 |
| **`PCB-AUD-10`** | **シルク品質（`.GTO`/`.GBO` vs `.GTS`/`.GBS`・正立・極性）** | **`WARN`** | 極性・Pin 1・`ADX-BUS v5.0`・`5V (4.5-5.5V)`・全 15 Designator・裏面 1:1 ピン表・`J0401` 表裏極性・`NT*` 除外すべて適合、`.GBO` 対 `.GBS` 重畳 **`0` 件**（最小離隔 `0.124 mm`）。**【WARN】** ① `.GTO` 対 `.GTS`（`RoundRect` 厳密判定）で `N_C0303` マスク拡張縁への微小重畳 **5 件**（`0.008–0.048 mm`, 銅箔非接触・CAM 自動クリップ）、② `LED0201`/`LED0401` 右枠と `5V`/`3V` **`0.269 mm` 接触**、③ `< 0.15 mm` 細線存在（`.GTO` 最小 `0.100 mm`, `.GBO` 最小 `0.120 mm`）。 |
| **`PCB-AUD-11`** | **製造データ完全性 ＆ JLCPCB 能力適合** | **`PASS`** | Gerber ZIP 全 16 ファイル完備、`.GTP` 287 SMD パッド（`NT*` 0）。v1.1 Bare PCB BOM **`0` データ行**、`reference_bom.csv`（12 品番 / 15 点 / `NT*` 0）が `3_nets` と **SHA-256 一致**。`.epro` 完備。JLCPCB 2 層 ENIG 能力表適合（最小幅 `0.250 mm` / 離隔 `>= 0.150 mm` / ビア `0.30/0.60 mm`）。 |
| **`PCB-AUD-12`** | **R9 SHA-256 鮮度チェーン完全性** | **`PASS`** | 実ディスク 4 頁 `2_pages/S*/sheet.json` SHA-256 自前再計算値と、Phase 3〜9 全 6 JSON（`net_rules`, `preplace_report`, `copper_verification`, `silk_verification`, `pcb_drc_report`, `pcb_rules_verification`）が **24 / 24 完全一致（`[STALE]` 0 件）**。Copper Lock SHA-256 も全階層 100% 一致。 |

---

## 3. 項目別詳細エビデンス

### 3.1 `PCB-AUD-01`: Live EasyEDA PCB DRC ＆ 領域ルール — **`PASS`**
- `9_release/pcb_drc_report.json` 直接読取：`totalErrors = 0`, `connectionDrcCount = 0`, `nonConnectionDrcCount = 0`, `strictPass = true`, `categories = []`。
- `7_total_finish/copper_verification.json` および `outputs/p7_final_dump.json`：`constraint_regions = 0`（局所ファンアウト領域ルールへの依存ゼロ＝真の `One Net, One Rule` 完全達成）、`prohibit_regions = 8`（`8858_formfactor.md` §3.1 定義 8 領域すべて `locked = true` で残存）、`freePads = 602`（独立ユニバーサル 598 パッド＋M3 NPTH 4 穴）。

### 3.2 `PCB-AUD-02`: 人間 `Lock` 部品不動保証 ＆ 配置整合 — **`PASS`**
- v1.1 Bare PCB 契約により PCBA 用 `cpl.csv` は存在しないため、① `4_preplace/preplace_report.json`（G4 基準座標）、② `outputs/p7_final_dump.json`（G7 Copper Lock 座標）、③ `ADX_Prototype_CARD_v1_gerber.zip` 内 `FlyingProbeTesting.json`（G9 リリース時 EasyEDA Pro 生出力、17 部品）の **3 点独立突合** を実施した。
- **Hard Lock 部品 `CN0101`**:
  - G4 基準: `(44.000, 51.000) mm`, `rot = 0°`, `locked = true`
  - G9 Gerber 内 `FlyingProbeTesting.json`: `(1732.283 mil, 2007.874 mil)` ＝ `(43.99999, 51.00000) mm`, `ANGLE = 0°`
  - 実測ドリフト: **座標 `0.00001 mm`（`10 nm` `<< 0.001 mm`）、回転 `0.0°`**。
- **全 17 部品（`CN0101`, `J0201`, `J0401`, `LED0201`, `LED0401`, `N_C0301..03`, `NT0201`, `NT0301`, `R0201..04`, `R0301`, `R0401`, `U0301`）**: 最大座標ドリフト **`0.00001 mm`**、最大回転ドリフト **`0.0°`**。

### 3.3 `PCB-AUD-03`: Reducer Pad ＆ `One Net, One Rule` 完全性 — **`PASS`**
1. **`.GTL` 生ポリゴン直接検証**:
   - **`NT0301`**（`VBUS` → `VBUS_LDO_IN`, `GTL region #4`, `LPD`, 5 頂点台形）:
     `[(66.3404, 39.2989), (65.7904, 37.8993), (65.3904, 37.8993), (64.8404, 39.2989), (66.3404, 39.2989)]`
     → Pad 1 側（`Y = 39.299 mm`）幅 **`1.500 mm`** から Pad 2 側（`Y = 37.899 mm`）幅 **`0.400 mm`** まで単一連続銅箔で完全橋接。
   - **`NT0201`**（`VBUS` → `VBUS_LED_5V`, `GTL region #5`, `LPD`, 5 頂点台形）:
     `[(70.5993, 41.7507), (71.9988, 41.1257), (71.9988, 40.8757), (70.5993, 40.2507), (70.5993, 41.7507)]`
     → Pad 1 側（`X = 70.599 mm`）幅 **`1.500 mm`** から Pad 2 側（`X = 71.999 mm`）幅 **`0.250 mm`** まで単一連続銅箔で完全橋接。
2. **マスク / ペースト開口ゼロ検証**: `.GTS`・`.GBS`・`.GTP` の全フラッシュおよび全リージョンを `NT0201`・`NT0301` 領域と幾何交差判定した結果、開口 **`0` 件**（`NT0201`: `GTS=0 / GBS=0 / GTP=0`、`NT0301`: `GTS=0 / GBS=0 / GTP=0`）。
3. **BOM 混入ゼロ ＆ 全ネット実線幅検証**:
   - `ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv`（0 行）および `ADX_Prototype_CARD_v1_reference_bom.csv`（12 品番 / 15 点）とも `NT0201`/`NT0301`/`ADX_RED` 混入 **`0` 件**。
   - 全 19 ネット・全 136 トラックの実測幅を `3_nets/net_rules.json` と全数照合し、**違反 `0` 件**:
     - `POWER_2A` (`VBUS`): 22 本すべて **`1.500 mm`**（要求 `>= 1.20 mm`）
     - `POWER_LOGIC` (`VBUS_LDO_IN`, `3V3_LDO_OUT`, `3V3`): 22 本すべて **`0.500 mm`**（要求 `>= 0.40 mm`）
     - `POWER_BRANCH` (`VBUS_LED_5V`): 1 本 **`0.300 mm`**（要求 `>= 0.25 mm`）
     - `COPLANAR_SIG` (`ADX_P01_AIN`, `ADX_P02_EXTCLK`): 12 本すべて **`0.300 mm`**（要求 `>= 0.25 mm`）
     - `STD_SIG` (11 ネット): 37 本すべて **`0.250 mm`**（要求 `>= 0.25 mm`）
     - `GND`: 38 本 **`0.250–0.500 mm`**（要求 `>= 0.25 mm`）

### 3.4 `PCB-AUD-04`: 電源幹線・トポロジ制約（`TOPO-01`〜`TOPO-05`） — **`PASS`**
- **`TOPO-01`（`CN0101` → `J0201` 交差ゼロ直結 ＆ コプレーナ保護）**: L1 全 136 トラック間の異ネット線分交差検査 = **`0` 件**。`CN0101` Pins 1, 3, 5 が `P01_AIN` (Pin 2)・`P02_EXTCLK` (Pin 4) を連続 GND ガードで挟み込み、Pin 16 (`GND`) が `P11_SCK` と `VBUS` (Pins 17–20) 間の物理防火壁として機能していることを `.GTL` およびレンダリングで確認。
- **`TOPO-02`（`VBUS` ソリッド結合 ＆ 分岐分離）**: `CN0101.17–20` ↔ `J0201.33–40` は全線 `1.500 mm` で結合され、`VBUS` 幹線上のビア数は **`0` 本**（全 39 ビアが `GND`）。`VBUS_LDO_IN`・`VBUS_LED_5V` への分岐は `NT0301`・`NT0201` 経由のみ。
- **`TOPO-03`（`U0301` `EN`/`NC` 厳格孤立 ＆ 直近デカップリング）**:
  - `U0301.3 (EN, 63.551, 35.700)`: 接続トラック **`0` 本**（最近接他ネットトラック端は隣ピン `U0301.2 GND` の `0.950 mm`、最近接ビア `2.451 mm`）。
  - `U0301.4 (NC, 63.551, 33.099)`: 接続トラック **`0` 本**（最近接トラック端 `1.636 mm`、最近接ビア `2.469 mm`）。
  - コンデンサ距離：`N_C0301.1 → U0301.1` = **`1.585 mm`**、`N_C0302.1 → U0301.5` = **`1.557 mm`**、`N_C0303.1 → U0301.5` = **`1.598 mm`**（全 3 点が `<= 2.0 mm` 基準適合）。
- **`TOPO-04`（`3V3` 経路 ＆ `R0301` 切離し）**: `U0301.5` → `N_C0302`/`N_C0303` → `R0301` → `3V3`（`J0401`/`R0401`/`R0201`/`R0202`）全線 `0.500 mm` で接続。

### 3.5 `PCB-AUD-05`: 差動ペア ＆ マイクロドリル排除 — **`PASS`**
- 差動ペアは設計仕様上存在しない（`3_nets/net_rules.json`: `differential_pairs = []`）。
- Gerber ZIP 内全 3 ドリルファイル（`Drill_NPTH_Through.DRL`, `Drill_PTH_Through.DRL`, `Drill_PTH_Through_Via.DRL`）を直接パースした実測内訳：

| ドリル種別 | 仕上がり径 (`mm`) | 実測穴数 | 用途・対応部位 | 判定 |
| :--- | :---: | :---: | :--- | :-: |
| **PTH (Via)** | **`0.30000`** | **39** | GND スティッチング / サーマルビア（`Drill_PTH_Through_Via.DRL` 39/39 と完全一致） | **PASS** |
| **PTH** | **`0.91001`** | **286** | 中央メイン THT ユニバーサルグリッド（独立フリーパッド） | **PASS** |
| **PTH** | **`1.00000`** | **20** | `CN0101`（20P ADX-BUS IDC ヘッダ `C9039`）※`PCB-AUD-08` `WARN` 参照 | **PASS** *(公差注記)* |
| **PTH** | **`1.10002`** | **40** | `J0201`（2×20P バスブレイクアウト `C50980`） | **PASS** |
| **PTH** | **`1.20000`** | **10** | `J0401`（2×5P `3V3/GND` 給電レール `C225520`） | **PASS** |
| **PTH** | **`1.25001`** | **52** | 下辺 Enclosure-Ready I/O Edge 大径ランド（2×26、2.54/5.08mm 両対応） | **PASS** |
| **NPTH** | **`3.29999`** | **4** | 8858 規格 4 隅 M3 取付穴 | **PASS** |
| **合計** | **最小 `0.30000`** | **451** | **`< 0.30 mm` マイクロドリル = `0` 穴** | **PASS** |

### 3.6 `PCB-AUD-06`: リファレンス GND プレーン連続性 — **`PASS`**
- Bottom L2（Layer 2）の配線トラック本数は **`0` 本**（全 136 トラックは 100% L1 Top、`tracks_l2 = 0`）。したがって 2 層基板における L2 ジャンパ分断長は **`0.000 mm`**（`< 5.00 mm` 基準を完全達成）。
- `.GBL` 生バイナリ解析：
  - `GBL region #0`（`LPD`, 2,537 頂点, `X = 18.502..76.498 mm`, `Y = 24.552..57.298 mm`）：`CN0101`・`J0201`・Smart Zone (`U0301`, `N_C0301..03`, `R0301`, `LED*`, `J0401`) 直下を切れ目なく覆う単一連続 GND プレーン。
  - `GBL region #1`（`LPD`, 61 頂点, `X = 22.706..27.194 mm`, `Y = 41.169..43.371 mm`）：`J0201` Pin 5 (`24.95, 41.001`) および Pin 6 (`24.95, 43.541`)（いずれも `GND`）に 2 本の `0.254 mm` サーマルスポークで直結されており、浮遊銅箔ではないことを確認。
  - ユニバーサル THT 領域（`Y < 24.55 mm` および `J0201` 左右サイド）は意図的にベタ抜きされ、ユーザー手はんだ時の熱奪取・誤短絡リスクを防止。

### 3.7 `PCB-AUD-07`: サーマルビア規定 ＆ Bottom テンティング — **`PASS`**
- `U0301`（`TPS70933DBVR`, SOT-23-5, EP なし）の主放熱経路である Pin 2 (`GND`, `64.501, 35.700`) に対し、L1/L2 GND ベタ結合および近接サーマルビア（`4.4 mm` 以内に **5 本**：距離 `2.824, 3.401, 3.473, 4.106, 4.361 mm`、`6.0 mm` 以内に計 **7 本**）を配置。
- 全 39 ビアはすべて `GND` ネット（`drill = 0.300 mm` / `OD = 0.600 mm` [`0.599 mm`]）、禁止領域への配置 **`0` 本**。
- `.GBS`（Bottom Solder Mask、412 フラッシュ）および `.GTS`（Top Solder Mask、699 フラッシュ）を全 39 ビア座標と独立幾何照合した結果：
  - **Bottom ビアテンティング率**: **`39 / 39 = 100.0%`**（未テンティング `0` 本）
  - **Top ビアテンティング率**: **`39 / 39 = 100.0%`**（未テンティング `0` 本）

### 3.8 `PCB-AUD-08`: 機械規格・外形・M3・キープアウト・V カット — **`WARN`**
1. **`.GKO` 基板外形**: 4 辺閉合矩形、`X = [0.00000, 88.00000] mm`（幅 **`88.00000 mm`**）、`Y = [0.00000, 58.00001] mm`（高 **`58.00001 mm`**）、C0 直角・原点 `(0, 0)`。V カット辺オーバーハング **`0` 件**。
2. **`.DRL` (NPTH) 4 隅 M3 取付穴**: 4 穴すべて **`Φ3.29999 mm` (`3.30 mm`)**、実測座標 `(5.99948, 5.99948)`, `(5.99948, 51.99888)`, `(81.99882, 5.99948)`, `(81.99882, 51.99888) mm`（ピッチ `75.999 × 45.999 mm`、8858 規格理論公差 `12 µm` に対し `< 1.2 µm` 誤差）。※`.GTL`/`.GBL` の `D12` (`Φ3.2995 mm`) は NPTH 穴径と等径のゼロ環状リング（ドリル除去領域）であり銅箔残存なし。
3. **8858 標準 8 禁止領域 ＆ 左右 Top SMD 翼の独立クリアランス検証**:
   - `.GTL` 全銅箔外接枠（NPTH 穴除去後）: `X = [4.0157, 83.9851] mm`（左端余裕 **`4.016 mm`** / 右端余裕 **`4.015 mm`**）、`Y = [1.9253, 57.4000] mm`（下辺余裕 **`1.925 mm >= 0.508 mm`** / 上辺余裕 **`0.600 mm >= 0.508 mm`**）。
   - `.GBL` 全銅箔外接枠: `X = [11.2751, 76.7258] mm`、`Y = [1.9253, 57.4000] mm`。
   - **左右 Top SMD 翼（260 パッド：`0.889 × 0.889 mm` RoundRect）**:
     - 左翼銅箔範囲: `X = [4.0157, 9.9847] mm`（`X = 3.000 mm` カードガイドまで **`+1.0157 mm`** 余裕）、`Y = [12.6797, 45.3187] mm`（M3 コーナー `Y = 11.0 / 47.0 mm` まで **`+1.6797 mm`** 余裕）。
     - 右翼銅箔範囲: `X = [78.0161, 83.9851] mm`（`X = 85.000 mm` カードガイドまで **`+1.0149 mm`** 余裕）、`Y = [12.6797, 45.3187] mm`（M3 コーナーまで **`+1.6797 mm`** 余裕）。
   - **8858 標準 8 禁止領域への銅箔・ビア・部品侵入 = `0` 件**。光学マーカー `M1〜M4` は v1.1 契約通り意図的オミット。
4. **【`WARN-08`：`CN0101` (`C9039`) 実ドリル径 `Φ1.000 mm` の挿入公差注記】**:
   - `.DRL` 上の `CN0101` 20 穴は **`Φ1.00000 mm`**（`C9039` 標準フットプリント準拠）であり、標準 `0.64 ± 0.05 mm` 角ピンの最大対角 `0.976 mm` に対する名目クリアランスは `+0.024 mm` である。JLCPCB PTH 穴径公差（`+0.13 / -0.08 mm`）の下限（`0.92 mm`）とピン上限が重なった場合に圧入気味となる可能性があるため、`8858_formfactor.md` §3 の推奨値 **`Φ1.10 mm` (`43 mil`)** との差異を明示記録する（初回実機組立時に挿入性確認、Rev 2 改訂時に `Φ1.10 mm` 拡張推奨）。

### 3.9 `PCB-AUD-09`: 配線幾何品質（45° / 鋭角 / 端数スタブ） — **`PASS`**
- `outputs/p7_final_dump.json` の全 136 トラック（すべて L1）を独立幾何解析した結果：
  - **0° / 45° / 90° 逸脱（`> 1.0°`）**: **`0` 本**（136/136 適合）
  - **微小スタブ（`< 0.05 mm`）**: **`0` 本**
  - **自由頂点（パッド外）の無面取り 90° ベント**: **`0` 箇所**（パッド中心での 90° 接続 8 箇所のみ）
  - **2 配線折返し鋭角アシッドトラップ（`deg = 2`, `< 90°`）**: **`0` 箇所**（`VBUS` `1.50 mm` の 4 箇所および `VBUS_LDO_IN` `0.50 mm` の 1 箇所に 45° Y 分岐［`deg = 3〜4`］が存在するが、太電源幹線のパッド/分岐合流でありエッチング上の実害なし）。

### 3.10 `PCB-AUD-10`: シルク品質（`.GTO`/`.GBO` vs `.GTS`/`.GBS`・正立・極性） — **`WARN`**
1. **必須表示・極性・裏面整合の独立確認（`PASS` 項目）**:
   - Top シルク：基板名・版数（`ADX PROTOTYPE CARD v1.1`）、規格表示（`BUS v5.0 IO:3.3V` / `VBUS 5V (4.5-5.5V)`）、`CN0101` Pin 1 (`1 ▲`)、全 15 実部品 Designator（15/15 正立）、`NT0201`/`NT0301` 除外（`.GTA` のみ）、`J0201` 全 20 列ラベル、`J0401` `+3V3` / `GND`、`LED0201`/`LED0401` カソード縦バー＆ダイオード記号、行 `A–M` / 列 `1–25`・`SMD 1.27` すべて正確。
   - Bottom シルク：`.GBO` 対 `.GBS` のマスク重畳 **`0` 件**（最小離隔 **`0.1239 mm`** @ `J0401` `GND (-)`）。`CN0101` 20 ピン表（`01 GND`〜`20 5V`）の `.GBO` ストローク範囲は `X = 32.42..55.64 mm` であり、物理パッド（`32.57..55.43 mm`）と鏡像反転ズレ **`0` 件**で 1:1 整合。`J0401` 裏面 `3V3 (+)` / `GND (-)`、`ADX-BUS v5.0 (GPIO 3.3V / VBUS 5V)`、LDO ディレーティング注記、油性ペンメモ枠（`PROJ / REV / DATE`）、`JLCJLCJLCJLC` 指定枠、`ADX` / `ARLE.cc` ロゴをすべて確認。
2. **独立検出された 3 件の軽微 `WARN` 所見**:
   - **【`WARN-10a`：`.GTO` 対 `.GTS` `RoundRect` 厳密解析での微小マスク拡張部重畳 5 件】**：
     - 設計側検証 `pcb_rules_verification.json` は `topStrokesOnMaskCount = 0` としていたが、`%AMRoundRect` 開口形状（`D21`: `1.0016 × 0.9016 mm`）を厳密展開した当監査の独立解析により、`N_C0303`（`(65.45, 30.1)` / `(65.45, 31.5)`）において **5 ストロークのマスク拡張縁重畳** を検出した：
       1. `J0401` 上辺シルク枠（`Y = 29.57 mm`, `D19` 線幅 `0.254 mm`, 上縁 `29.697 mm`）が `N_C0303` Pad 2 マスク下縁（`29.649 mm`）へ **`0.048 mm` (`48 µm`)** 重畳（銅箔パッド端 `29.700 mm` には非接触）。
       2. `N_C0303` 自身の 45° 隅枠 4 本がマスク拡張縁へ **`0.008 mm` (`8 µm`)** 接触（銅箔非接触）。
     - いずれも銅箔非接触のため、JLCPCB CAM の標準シルククリップ処理により安全に除去され、はんだ付け不良リスクはない。
   - **【`WARN-10b`：`LED0201`/`LED0401` 右外枠と `5V`/`3V` ラベルの軽微接触】**：
     - `.GTO` 座標実測および `gerber_top_render.png` 目視の双方で、`LED0201`・`LED0401` 右縦枠シルク外縁（`X = 76.520 mm`）と右側文字 `5V` / `3V` 左端（`X = 76.251 mm`）が **`0.269 mm` 重畳** していることを確認（パッド非接触・判読可能）。
   - **【`WARN-10c`：シルク線幅 `< 0.15 mm`（JLCPCB 推奨下限 `0.15 mm / 6 mil`）】**：
     - `.GTO`: 全 2,457 ストローク中 **1,889 本**が `0.100–0.140 mm`（うち `0.100 mm` は `U0301` SOT-23-5 標準外枠の 9 本、残余は `0.114–0.140 mm` の小文字シルク）。
     - `.GBO`: 全 3,362 ストローク中 **2,984 本**が `0.120–0.140 mm`（最小 `0.120 mm`）。
     - JLCPCB 製造は可能だが、CAM 側での自動線幅補正または小文字のかすれが生じ得るため、Rev 2 改訂時はカスタムシルク線幅を `>= 0.15 mm` に統一することを推奨する。

### 3.11 `PCB-AUD-11`: 製造データ完全性 ＆ JLCPCB 能力適合 — **`PASS`**
- **Gerber ZIP（`ADX_Prototype_CARD_v1_gerber.zip`, `149,395 bytes`）全 16 ファイル完備**:
  `Gerber_TopLayer.GTL`, `Gerber_BottomLayer.GBL`, `Gerber_TopSolderMaskLayer.GTS`, `Gerber_BottomSolderMaskLayer.GBS`, `Gerber_TopSilkscreenLayer.GTO`, `Gerber_BottomSilkscreenLayer.GBO`, `Gerber_BoardOutlineLayer.GKO`, `Gerber_TopPasteMaskLayer.GTP`, `Gerber_TopAssemblyLayer.GTA`, `Gerber_DrillDrawingLayer.GDD`, `Gerber_DocumentLayer.GDL`, `Drill_NPTH_Through.DRL`, `Drill_PTH_Through.DRL`, `Drill_PTH_Through_Via.DRL`, `FlyingProbeTesting.json`, `How-to-order-PCB.txt`。
- **`.GTP` ステンシル開口**: `271` フラッシュ（260 Top SMD 翼 + `U0301` 5 + `N_C0303` 2 + `LED0201/0401` 4）＋ `16` リージョン（`R0201..04/R0401` 10 + `N_C0301/02` 4 + `R0301` 2）＝計 **287 SMD パッド**、`NT*` 開口 **`0` 件**（将来の PCBA 派生にも対応可能な整合性を維持）。
- **v1.1 Bare PCB BOM 0 行契約 ＆ 参考 BOM SHA-256 完全一致**:
  - `9_release/manufacturing/ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv`（`102 bytes`）：タブ区切りヘッダ 1 行のみ・**データ `0` 行**・`NT*` リーク **`0` 件**（PCBA 発注なしのため CPL 非生成は契約準拠）。
  - `9_release/manufacturing/ADX_Prototype_CARD_v1_reference_bom.csv`（`2,556 bytes`）：**12 ユニーク LCSC 品番 / 15 実部品**・`NT*` リーク **`0` 件**。`3_nets/reference_bom.csv` との SHA-256 が **`bb7805c6a851ce472bed05f5825a709fcfa924021221f010e6a701099db81474`** で完全一致。

### 3.12 `PCB-AUD-12`: R9 SHA-256 鮮度チェーン ＆ Copper Lock チェーン — **`PASS`**
実ディスク上の全 4 頁 `2_pages/S*/sheet.json` から SHA-256 をライブ再計算し、全 6 JSON と突合した結果、**24 / 24 エントリが完全一致（`[STALE]` 0 件）**：

| ページ | 実ディスク `sheet.json` 再計算 SHA-256 | `net_rules` | `preplace_report` | `copper_ver` | `silk_ver` | `pcb_drc` | `pcb_rules_ver` | 状態 |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`S01_BUS_IDC20P`** | `9beadc8bcd67e4245e441efddaf828b14cca149c6d919970a41ea32c6f797c73` | 一致 | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S02_BUS_BREAKOUT_40P`** | `6ff4b4f517b64ba785677e0f9ab6f4e15c33db5dbc458549d75705166fc16055` | 一致 | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S03_LDO_TPS70933`** | `8508ad770e2216060c7c31f5f972f888b83a3cee0508e102648e6fff633aa408` | 一致 | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |
| **`S04_PWR_RAIL_3V3`** | `7f18908b35204b4ea73dba9b23348d22af73770c8f9e8ee2fce628f3808c4667` | 一致 | 一致 | 一致 | 一致 | 一致 | 一致 | **`[FRESH]`** |

- **Copper Lock SHA-256 チェーン**:
  - `7_total_finish/copper_verification.json`: `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
  - `8_ux_silk/silk_verification.json` (`expected` & `actual`): `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
  - `9_release/pcb_drc_report.json` (`expected` & `current`): `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
  - `9_release/pcb_rules_verification.json`: `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
  - → **G7 Copper Lock 以降、G8 シルク仕上げ・G9 リリース間で銅箔・ビア・パッドの変更 `0` バイト（100% 不変）を証明**。

---

## 4. 実レンダリング PNG 4 種目視検証所見

4 種の PNG すべてを直接画像読取し、以下の視覚所見を確認した：

| 対象 PNG | 目視検証所見（一次視覚エビデンス） | 評価 |
| :--- | :--- | :-: |
| **`9_release/gerber_top_render.png`** | ENIG 金めっきランド・緑レジスト・白シルクのコントラスト明瞭。`ADX` ロゴ・`PROTOTYPE CARD v1.1 \| BUS v5.0 IO:3.3V`・`VBUS 5V (4.5-5.5V)`・`J0201` 全 20 列ラベル・`A`〜`M` / `1`〜`25`・左右 `SMD 1.27` 260 パッド・下辺大径 52 穴・Smart Zone 全 15 Designator すべて正立・明瞭。`CN0101` Pin 1 の `1 ▲` は `CN0101` 下枠直下（`P3` 列上）に配置され識別可。**【実測一致の軽微所見】** `LED0201`・`LED0401` 右側縦枠シルクに `5V`・`3V` の左端がわずかに接触（`0.269 mm` 重畳）、また `J0401` 上辺外枠が `N_C0303` 下パッドに極めて近接（マスク拡張部 `0.048 mm` 重畳・銅箔非接触）していることを目視確認。`NT0201`/`NT0301` 部はソルダーマスクで完全被覆（金露出ゼロ）を確認。 | **WARN** *(軽微)* |
| **`9_release/gerber_bottom_render.png`** | 裏面正視で 39 個の GND ビアすべてがソルダーマスク完全テンティング（金露出リングゼロ）であることを目視確認。上部 `CN0101` 1:1 全 20 ピン表（右端 `01 GND` / `02 AIN` 〜 左端 `19 5V` / `20 5V`）・`ADX-BUS v5.0 (GPIO 3.3V / VBUS 5V)`・`J0401` の `3V3 (+)` / `GND (-)`・右辺仕様表記（`LDO 3.3V: 150mA@50C / 85mA@85C (4.5-5.5V)` 等）・`ADX` / `ARLE.cc` ロゴ・左辺 `PROJ/REV/DATE` 記入欄と `JLCJLCJLCJLC` 指定枠が極めてクリーンに整列。裏面パッドへのシルク被りゼロ。 | **PASS** |
| **`9_release/release_rendered_easyeda.png`** | 8858 標準 8 禁止領域（紫ハッチング：4 隅 M3 コーナー・左右 3.0mm カードガイド・上下 V カット帯）が全周ロック状態で配置され、左右赤色 Top SMD 翼 260 パッドおよび全銅箔・ビアが禁止帯から十分離隔していることを視覚確認。`VBUS` 赤色太幹線（`CN0101.17–20` ↔ `J0201.33–40` → `NT0201`/`NT0301`）、緑色 GND ベタ、橙色 `3V3` ライン、青色バス信号の 20 列交差ゼロ配線が一目で確認できる。 | **PASS** |
| **`8_ux_silk/silk_assembly_top.png`** | `NT0201`・`NT0301` のシアン色シンボル＆リファレンスが Top Assembly 層（`.GTA`）のみへ完全隔離され、Top Silkscreen 層（`.GTO`、黄色）に一切混入していないことを視覚確認。全 15 実部品のリファレンス配置と外枠の視認性も良好。 | **PASS** |

---

## 5. G3 独立監査申し送りクローズ確認 ＆ JLCPCB Bare PCB（ENIG）製造レディネスチェックリスト

### 5.1 G3 独立監査（`3_nets/cross_page_audit.md` §4）申し送りクローズ確認

| G3 申し送り対象 | 要求内容 | 検証結果（一次エビデンス） | 状態 |
| :--- | :--- | :--- | :-: |
| **G4 機械配置** | 8858 標準 8 禁止領域ロック、`CN0101`/`J0201` 整列＆ラッチ開脚帯、`C29823` (`1.90 mm`)/`U0301` (`1.45 mm`) 実厚記載、`N_C0301..03 <= 2.0 mm` | 8/8 禁止領域ロック・侵入 0、`CN0101` `(44.0, 51.0)`/`J0201` `(44.0, 42.27)` ドリフト `0.00001 mm`、`N_C0301..03` `1.56–1.60 mm <= 2.0 mm`、`USER_GUIDE.md` §5 に実厚明記 | **CLOSED** |
| **G5/G6 配線・銅箔** | `TOPO-01..05` 厳守、`U0301.3/4` 孤立＆Pin 2 サーマルビア、`NT0201/0301` 橋接＆マスク/ペースト 0、独立 598 パッド＆Bottom ベタ回避 | 交差 0、L2 トラック 0、`U0301.3/4` 孤立確認、Pin 2 近傍ビア 5 本、`NT0201/0301` `.GTL` 連続橋接＆`.GTS/.GBS/.GTP` 開口 0、598 独立パッド周囲ベタ抜き済 | **CLOSED** |
| **G7 シルク＆`USER_GUIDE.md`** | 必須シルク（`ADX-BUS v5.0`, `4.5-5.5V`, Pin 1, `J0401` 表裏極性, LED 極性）＋ `USER_GUIDE.md` 4 大注意事項（`U0301` 熱ディレーティング/残余容量 `~42 µF`、`R0201/02` スニーク `0.57–0.76 mA`、手はんだ耐熱・超音波洗浄厳禁、`VBUS` 逆給電禁止） | Top/Bottom シルク全完備。`USER_GUIDE.md` §2・§4・§5 にて全 4 注意事項が数値根拠付きで完全記載済であることを全文読取で確認 | **CLOSED** |
| **G8/G9 バイナリ検証** | `.DRL` 全ビア `>= 0.30 mm`・コネクタ実穴径検証、`verify_reducer_pads` 独立検証、JLCPCB Net-Tie 備考明記 | `.DRL` 全 451 穴独立検証済（`CN0101` `Φ1.00 mm` は `WARN-08` 明記）、Reducer Pad 独立バイナリ証明済、下記発注備考へ明記 | **CLOSED** *(注記付)* |

### 5.2 JLCPCB Bare PCB（ENIG）製造レディネスチェックリスト

| 発注・DFM 項目 | 本基板実測仕様 | JLCPCB 2 層標準能力 | 適合 |
| :--- | :--- | :--- | :-: |
| **製造区分** | **Bare PCB（生基板のみ・PCBA 実装なし）** | Bare PCB 標準発注 | **READY** |
| **層数 / 基材 / 板厚 / 銅厚** | **2 層 / `FR4-TG155` / `1.6 mm` / `1 oz` (内外層)** | 2 層 `1.6 mm` `1 oz` 標準 | **READY** |
| **表面処理（Surface Finish）** | **ENIG-RoHS（無電解ニッケル金めっき）** | ENIG 標準対応 | **READY** |
| **外形寸法 / 面付け適性** | **`88.00 × 58.00 mm`**（C0 直角、2×3 V カット面付け対応） | 100×100 mm 枠内標準 | **READY** |
| **レジスト色 / シルク色** | 緑レジスト / 白シルク（推奨；任意暗色レジスト可） | 標準 | **READY** |
| **最小配線幅 / 最小クリアランス** | **`0.250 mm`** / **`>= 0.150 mm`（Pad）・`>= 0.200 mm`（Track）** | `>= 0.127 mm (5 mil)` | **READY** |
| **最小ビア穴径 / 外径 / 環状幅** | **`0.300 mm` / `0.600 mm` / `0.150 mm`**（マイクロドリル `0`） | `>= 0.30 / 0.45 / 0.13 mm` | **READY** |
| **ビアテンティング** | **両面（Bottom 39/39・Top 39/39）100% Tented** | `Tenting Vias` 選択 | **READY** |
| **PTH / NPTH ドリル** | PTH 447 穴（`0.30–1.25 mm`）/ NPTH 4 穴（M3 `Φ3.30 mm`） | `>= 0.30 mm` / NPTH 標準 | **READY** |
| **オーダー番号指定（Remove Order Number）** | 裏面左下に **`JLCJLCJLCJLC`** 指定枠あり | `Specify a location` 選択可 | **READY** |
| **シルク最小線幅 / マスク重畳** | 最小 `0.100 mm` (`.GTO`) / `0.120 mm` (`.GBO`)、`N_C0303` 5 箇所マスク拡張部微重畳（銅箔非接触） | CAM 自動クリップ＆線幅補正で製造可（`WARN-10` 認知） | **READY (WARN)** |
| **必須 CAM 発注備考（Order Remark）** | 下記英文を JLCPCB 発注備考欄へ必ず貼付すること | — | **ACTION** |

> [!IMPORTANT]
> **JLCPCB Bare PCB 発注時 必須備考（Order Remark 貼付推奨文）**:
> `Intentional net-tie copper bridges on Top Layer at (71.30, 41.00) mm [NT0201] and (65.59, 38.60) mm [NT0301] connecting wide/thin traces under solder mask (0 openings). Please keep copper bridges intact and do not treat as short-circuit errors. Standard silkscreen auto-clipping over solder mask is acceptable.`

---

## 6. 独立監査サインオフ宣言（Explicit Sign-Off Statement）

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目別集計（全 12 項目）**: **`FAIL: 0 / WARN: 2 / PASS: 10`**
  - **`PASS`（10 項目）**: `PCB-AUD-01`, `PCB-AUD-02`, `PCB-AUD-03`, `PCB-AUD-04`, `PCB-AUD-05`, `PCB-AUD-06`, `PCB-AUD-07`, `PCB-AUD-09`, `PCB-AUD-11`, `PCB-AUD-12`
  - **`WARN`（2 項目）**: `PCB-AUD-08`（`CN0101` 実ドリル径 `Φ1.000 mm` vs 角ピン最大対角 `0.976 mm` / 8858 標準 `Φ1.10 mm` 公差注記）、`PCB-AUD-10`（`N_C0303` マスク拡張縁への 5 ストローク `8–48 µm` 微重畳［銅箔非接触・CAM 自動クリップ］、`LED0201`/`LED0401` 右枠と `5V`/`3V` `0.269 mm` 接触、および `< 0.15 mm` シルク細線の存在）
  - **`FAIL`（0 項目）**: なし
- **ゲート通過判定（Gate 9 / PBP v3.0 Gate 3 Status）**: **`CLEARED`**
- **独立監査サインオフ宣言**:
  私は設計スレッドから完全に隔離された Read-Only 独立敵対的 PCB / DFM / 製造バイナリ監査官として、設計側の要約や自己点検結果に一切依存せず、`hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§4）、`architecture_contract.md`（v1.1 Bare PCB 製造契約）、`ADX-BUS-SPEC-v5.0`、`8858_formfactor.md`、実ディスク上の全 4 頁 `sheet.json`、生 JSON 検証ログ一式、実製造バイナリ（`ADX_Prototype_CARD_v1_gerber.zip` 内全 Gerber/Excellon/`FlyingProbeTesting.json`、製造 BOM 0 行 CSV、参考 BOM CSV、`.epro`）、`USER_GUIDE.md`、および実レンダリング PNG 4 種を直接解析・再計算・目視検証した。その結果、ライブ PCB DRC 0 件、Hard Lock 部品 `CN0101` 含む全 17 部品の 3 点突合ドリフト `0.00001 mm` / `0.0°`、`NT0201`/`NT0301` の `.GTL` 連続銅箔橋接とマスク/ペースト開口 0・BOM 非混入、`TOPO-01`〜`05` 完全適合、マイクロドリル 0 穴（最小 `0.300 mm`）、L2 信号分断 0 本、Bottom/Top ビア 100% テンティング（39/39）、8858 外形・M3・標準 8 禁止領域（左右 Top SMD 翼のカードガイド非侵入含む）適合、v1.1 Bare PCB BOM 0 行＆参考 BOM SHA-256 完全一致、および R9 SHA-256 鮮度チェーン（24/24）・Copper Lock SHA-256 チェーン完全一致のすべてにおいて重大欠陥（`FAIL`）は **`0` 件** であることを確認した。残存する軽微 `WARN` 2 件（`PCB-AUD-08`, `PCB-AUD-10`）を人間マネージャーが認知し、JLCPCB 発注備考欄へ意図的 Net-Tie 橋接（`NT0201`, `NT0301`）の旨を明記することを条件として、**`ADX Prototype CARD v1.1`（Bare PCB / ENIG）の ANDON Gate 9（PBP v3.0 Gate 3）通過および JLCPCB 製造リリースを `CLEARED` と正式にサインオフする。**

- **監査官署名**: Independent Read-Only Adversarial PCB / DFM / Manufacturing Binary Auditor（PBP R3 / PBP v3.0 Gate 3 / ANDON v0.4 Gate 9）
- **検証日時**: 2026-12-03T04:52:00Z
