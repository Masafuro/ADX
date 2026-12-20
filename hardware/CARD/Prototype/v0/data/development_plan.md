<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD 開発計画書（ANDON 開発 G0〜G9 一貫段取り第 1 号）

- **版数**: v1.2（Bare PCB 完成目標 ＋ ANDON 応用編 v0.4 同期：G6 電気的フィニッシュ / G7 トータル銅箔フィニッシュ分離）
- **作成日**: 2026-12-03
- **対象プロジェクト**: `hardware/SANDBOX/ADX/Prototype_CARD/`
- **コンセプト仕様書**: [concept.md](../concept.md)
- **上位開発フレームワーク（SSOT）**:
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **現場実務規約・ガイド（現行標準継承）**:
  - 現場規約：[hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）
  - 意味的記名規約：[hardware/pbp/pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0）
  - 独立監査プレイブック：[hardware/pbp/pbp_audit_playbook.md](../../../../pbp/pbp_audit_playbook.md)
  - EasyEDA Pro ガイド：[hardware/pbp/pbp_easyeda_guide.md](../../../../pbp/pbp_easyeda_guide.md)
- **適用プロファイル**: **`Light CARD（Bare PCB Target / Reference BOM 付き）`**

---

## 1. 本開発計画の目的と検証ゴール

本計画は、[CORE-U_v3](../../CORE-U_v3/plan/freeze_ledger.md) で実戦進化した開発プロセスを **ANDON 開発（G0〜G9）** として初めて最初から一貫適用し、以下 5 点を完遂・実証することを目的とする。

1. **途中増築ゼロの G0 → G9 一気通貫完走**: 記名規約・Reducer Pad・Net Ranking・二段階フィニッシュ（G6 電気開通 → G7 熱/EMC/銅バランス＋ハッシュロック）・UX/シルク分離を最初から 1 本のレールに組み込み完走する。
2. **「G3 パッド幅 vs ネット幅の全数事前監査」の初実証**: `CORE-U_v3` で G5 から G1 へ遡及した `NT*` 不足を G3 時点で事前摘出し、G5 突入後の構造手戻りをゼロにできるか検証する。
3. **「G6/G7 二段階銅箔フィニッシュ → G8（UX ＆ シルク）→ G9（製造出図 ＆ 独立バイナリ監査）」新順序の初実証**: 銅箔不変ハッシュロックの下で UX レビューとシルク実装を先に確定し、G9 の製造出図＆独立監査を 1 回でクリーンに完結させる。
4. **ユニバーサル配列 × Bare PCB（全部品 `add_into_bom: false`）の確立**: 数百点の独立 THT/SMD ユニバーサルパッドをパラメトリックに生成・検証する手法と、工場 SMT 発注 BOM `0` 件証明＋ユーザー向け手はんだ参考 BOM（`reference_bom.csv`）の 2 本立て管理を確立する。
5. **共通スクリプト基盤の整理・標準化準備**: `CORE-U_v3/scripts/` から流用可能な汎用検証群を見極め、次案件以降の立ち上げコストを劇的に下げる設計知見を抽出する。

---

## 2. 標準プロジェクトディレクトリ構造（ANDON G0〜G9 対応）

```text
hardware/SANDBOX/ADX/Prototype_CARD/
├── concept.md               # [G0] コンセプト仕様書
├── plan/                    # [G0〜全工程] 開発計画・一元凍結台帳（freeze_ledger.md）
├── parts_db/                # [G0] 検証済み部品棚（parts.sqlite 拡張/参照・一次 PDF）
├── 1_architecture/          # [G1] 全体契約・3M 親頁マニフェスト・記名・NT* マップ・approval.md
├── 2_pages/                 # [G2] PBP 回路図（S01_*/..）・独立 PDF 監査・バッチ approval.md
├── 3_nets/                  # [G3] 統合 SCH・One Net One Rule・パッド幅監査・BOM・横断監査・approval.md
├── 4_preplace/              # [G4] 8858 禁止帯・ユニバーサル配列定義・協働 Pre-Place・approval.md
├── 5_route/                 # [G5] 厳密 Net Ranking・小バッチ協働配線・NT* 同期・approval.md
├── 6_finish/                # [G6] 電気的フィニッシュ（Bottom基準GND・専用ビア・Total DRC 0）・approval.md
├── 7_total_finish/          # [G7] トータル銅箔フィニッシュ（Topベタ・貫通ビア・熱/EMC/銅バランス・ハッシュロック）・approval.md
├── 8_ux_silk/               # [G8] 多角 UX レビュー・両面シルク実装・ユーザー/開発者ガイド・approval.md
├── 9_release/               # [G9] 製造出図・verify_reducer_pads・製造ゲート・独立バイナリ監査・approval.md
├── release_jlcpcb/          # [G9 最終成果] JLCPCB Bare PCB 発注パッケージ（Gerber+参考BOM+SHA256SUMS）
├── scripts/                 # ボード固有宣言・作図/検証スクリプト（汎用資産は将来共通化を前提に分離設計）
├── report/                  # 振り返り・感想戦・ANDON 標準化フィードバックレポート
└── outputs/                 # 作業中キャッシュ専用（approval.md からは一切参照しない）
```

---

## 3. Gate 別実行計画（G0 〜 G8 ＋ 製造後 G9）

### Gate 0（G0）：コンセプト確定・部品棚構築・環境プリフライト
- **有限区画**: 適用規格（`8858` / `ADX-BUS-SPEC-v5.0`）、製品仕様（[concept.md](../concept.md) §5 の 5 判断事項）、検証済み部品棚、ツール環境。
- **主要タスク**:
  1. [concept.md](../concept.md) §5 の 5 つの設計トレードオフを人間マネージャーと合意・確定する。
  2. `CORE-U/parts_db/parts.sqlite` から流用する既存検証済み部品（`C9039`, `C89347`, `C28323`, `C29823`, `C14663`, `C4190`, `C25804`, `C17477` 等）を確認し、追加が必要な部品（2×20P ブレイクアウト、0603 LED、ソルダジャンパ等）の一次データシート PDF・フットプリントを部品棚へ登録する。
  3. EasyEDA Pro MCP `doctor` 疎通、`adx_reducer_pad.elibz` 認識を確認する。
  4. `plan/freeze_ledger.md` を作成し、G0 完了を凍結する。
- **主な違和感アンドン**: 候補部品のデータシート一次根拠不足、LCSC 在庫/パッケージ不整合、`8858` / `v5.0` 規格との矛盾。
- **出口ゲート（Exit Criteria）**: 仕様 5 項目確定・部品棚完備・環境 `doctor` OK・人間マネージャーによる G0 承認。

---

### Gate 1（G1：`1_architecture/`）：全体契約・3M 親頁分割・記名規約・`NT*` 設計
- **有限区画**: 論理ブロック分割、3M Parent マニフェスト、NetPort 契約、**初期段階からの意味的記名規約**、`NT*` マップ、ユニバーサル配列の幾何・電気方針。
- **主要タスク**:
  1. 全 3M 親部品（例：`S01` 20P IDC `CN0101`、`S02` 2×20P ブレイクアウト `H0201`、`S03` 3.3V PoL LDO `U0301`、`S04` バスオプション/LED 群等 — 詳細は G0 確定後に決定）をページ分割し、`parent_pages_manifest.json` を確定する。
  2. 全部品へ最初から **`[<Tag>_]<Prefix><PP><EE>`**（親 `EE=01`、基板共通機構 `PP=00`、`N_` 直近タグ）を割り当てる。
  3. `VBUS`（2A 主幹線）→ LDO 入力・LED 支線等の分岐入口に `ADX Reducer Pad`（`NT*`, `addIntoBom = false`）を配置計画する。
  4. ユニバーサル THT / SMD エリアの物理仕様（ピッチ、穴径、パッド径、配列数、I/O Edge 整合、EasyEDA 上の表現方式＝独立パッド生成 vs 配列フットプリント）を契約書に明文化する。
- **主な違和感アンドン**: 親頁数の不自然な肥大、記名規約違反（タグ除去ベース重複・`EE` 意味付け）、`VBUS` 幹線と細線の未分離。
- **出口ゲート**: `1_architecture/architecture_contract.md`・`parent_pages_manifest.json` 完備 → `1_architecture/approval.md` 凍結。

---

### Gate 2（G2：`2_pages/`）：PBP 回路図自律連続生成 ＆ 独立 PDF 監査 → バッチ検収
- **有限区画**: 1 親部品インスタンス ＝ 1 頁（A4 静止画）。
- **Micro Gate ループ（全頁直列）**:
  1. `2_pages/SXX/sheet.json` 生成 → 静的チェッカ（3M Parent・記名正規表現・斜め線/ショート/未分割 T 字 0・`NT*` 向き整合）`0` エラー。
  2. EasyEDA Pro 単体描画 → DRC 前 `schematic.png` 出力 → `netlist_verify.json` (`errors = 0`)・単独 DRC `0`・`bom.csv`（`NT*` リーク `0`）確認。
  3. **別コンテキスト Read-Only 独立監査 AI** による単頁 PDF 監査（原本メーカー PDF ＆ `ADX-BUS-SPEC-v5.0` × 実出力データ）→ `FAIL = 0` で `Documented`。
- **主な違和感アンドン**: 同一頁の 2 周目手直し突入、独立 PDF 監査 `FAIL >= 1`、G1 契約からの逸脱、`NT*` BOM 混入。
- **出口ゲート**: 全頁横断閉合 100%・トップブロック図・全頁ダッシュボード提出 → 人間バッチ検収 `2_pages/approval.md` 凍結。

---

### Gate 3（G3：`3_nets/`）：統合・`One Net, One Rule`・パッド幅事前監査・Reference BOM・独立横断監査
- **有限区画**: 統合ネットリスト、NetClass ルール（Constraint Region 0）、Bare PCB 発注 BOM `0` 件証明 ＆ 手はんだ参考 BOM（`reference_bom.csv`）、全パッド出口幅。
- **主要タスク**:
  1. 全頁統合プロジェクト生成・統合 SCH DRC `strictPass = true` 確認。
  2. `One Net, One Rule` ルール注入（`VBUS` 2A 幹線太線、標準信号線、全ビア `>= 0.30 mm` 統一、Constraint Region 0）。
  3. **★ 新設ゲート：パッド幅 vs ネット幅の全数事前監査** — 実フットプリントのパッド寸法と注入ネット幅を自動突合し、`NT*` 漏れや出口幅ブロッカーを G5 前に 100% 摘出する。
  4. **Bare PCB BOM 契約検証**: EasyEDA 製造 BOM が **0 件**（全 15 実部品＋2 `NT*` すべて `addIntoBom = false`）であることを確認しつつ、ユーザー任意手はんだ用の `reference_bom.csv`（15 実部品、`sheet.json` × `parts.sqlite` 突合、`NT*` 0 件）を凍結生成する。
  5. **別コンテキスト Read-Only 独立横断監査**（全頁整合・`ADX-BUS-SPEC-v5.0` 全 20 ピン照合・Bare BOM `0` 件 ＆ Reference BOM 整合）。
- **主な違和感アンドン**: 妥協ルール幅の要求、パッド幅衝突による `NT*` 不足（→ 即 G1/G2 へ正規遡及）、`v5.0` ピン番号 1 ピンずれ、`NT*` BOM リーク。
- **出口ゲート**: 独立横断監査 `FAIL = 0`・全 R9 SHA-256 `[FRESH]` → `3_nets/approval.md` 凍結。

---

### Gate 4（G4：`4_preplace/`）：8858 機構ロック・ユニバーサル配列生成・協働 Pre-Place（配線ゼロ）
- **有限区画**: トラック 0・ビア 0 の 2D 機構・配置空間。
- **主要タスク**:
  1. 8858 外形（`88.0 × 58.0 mm`）・原点 `(0,0)`・M3 NPTH 4 隅・§3.1 標準 Prohibited Area 8 領域を一括生成・ロック。
  2. `CN0101` `(44.0, 51.0) mm` ほか主要 I/O・ブレイクアウト・Smart Zone・**ユニバーサル THT / SMD パッド配列**をパラメトリック配置。
  3. 人間 GUI 確認 ＆ 基準部品 `Lock` → AI が `Lock` を 0.000 mm 保全しつつ非ロック側を整列、全ペア干渉・禁止帯回避・`N_` 距離・未配線 DRC `0` を検証。
  4. GND 非表示・色分けラッツネスト PNG を出力。
- **主な違和感アンドン**: 禁止帯侵入、M3 座面クリアランス不足、`N_` 部品の親ピン離隔、ユニバーサル穴ピッチの端数ズレ、ブレイクアウトと IDC の過度な交差。
- **出口ゲート**: 配線ゼロ・全禁止帯 8/8 保全・未配線 DRC `0`・ラッツネスト確認 → `4_preplace/approval.md` 凍結。

---

### Gate 5（G5：`5_route/`）：厳密 `Net Ranking`・小バッチ協働配線・複雑化アンドン
- **有限区画**: 非 GND ネット × 序列順 3〜5 本（高コントラスト PNG 共通言語）。
- **主要タスク**:
  1. 非 GND 全ネットへ **同率なしの厳密序列（`#01 → #N`）** を確定（例：`#01 VBUS` 2×2 幹線・ブレイクアウト直結 → 3.3V LDO 電源系 → コプレーナ保護対象 `P01 (AIN)` / `P02 (EXTCLK)` → UART/I2C/SPI バス信号群 → 補助系）。
  2. 序列順に AI が小バッチ配線（自動スナップショット → 45° 作図 → Live DRC `0` → 高コントラスト PNG）⇄ 人間が GUI で美観・対称性・余白を微調整 → 次バッチ前に最新ライブ座標を必ず再読込。
  3. 全非 GND 配線完了後、`sync_reducer_pads.mjs` で全 `NT*` 橋接銅を一括同期し、非 Conn DRC `0` を確認。
- **主な違和感アンドン（複雑化アンドン）**: 不自然な大回り・過剰ビア・狭隘すり抜け・Bottom 連続 GND プレーン（または聖域）への計画外侵入の兆候が出た瞬間に即停止し、人間駆けつけ診断を行う。
- **出口ゲート**: 非 GND 100% 接続・非 Conn DRC `0`・`NT*` 全点同期・正本図一式完結 → `5_route/approval.md` 凍結。

---

### Gate 6（G6：`6_finish/`）：電気的フィニッシュ（開通・基準 GND・専用ビア・Total DRC 0）
- **有限区画**: Top GND ベタを張る前の透視状態における電気的開通と基準リターン経路。
- **主要タスク**:
  1. Bottom 基準 GND ベタ（アクティブ回路域 L 字ソリッドベタ：ユニバーサル 338 THT 穴への手はんだブリッジ懸念・細銅ヒゲを構造ゼロ化）。
  2. Top コプレーナ GND ガード 5 本（Pins `1, 3, 5, 11, 16`）、全 SMD GND パッドへの専用ビア、一次 LDO サーマルビア（最小穴径 `>= 0.30 mm` 統一）。
  3. `sync_reducer_pads.mjs` 再同期 → **Live EasyEDA PCB DRC 完全 `0` 件**（全 19 ネット 100% 接続）。
- **主な違和感アンドン**: 未接続残り、バイパスコンデンサのビア共有、L2 リターン分断、禁止帯ビア侵入、Total DRC `> 0`。
- **出口ゲート**: 全ネット 100% 接続・Total DRC `0` → `6_finish/approval.md` 凍結。

---

### Gate 7（G7：`7_total_finish/`）：トータル銅箔フィニッシュ（物理・熱・EMC・機械バランス・銅箔ハッシュロック）
- **有限区画**: 電気的開通済み（Total DRC 0）の土台の上での、放熱・EMC 遮蔽・表裏銅バランス（反り低減）・細銅ヒゲ排除。
- **主要タスク**:
  1. Top (L1) アクティブ回路域 GND ベタの適用域／除外域設計（ユニバーサル 598 パッド域は表裏完全クリーン維持、`U0301.3 (EN)` 周囲の細銅ヒゲ・孤立アイランド排除）。
  2. 表裏貫通スティッチングビア配列（`0.30/0.60 mm`、アクティブ域外周・コプレーナ沿い・`U0301` 放熱補強を対称配置）。
  3. `sync_reducer_pads.mjs` 最終同期 → **Live EasyEDA Total PCB DRC 完全 `0` 件**。
  4. 全銅箔要素（トラック・ビア・表裏ベタ・`NT*` 橋接・部品・自由パッド）から **最終銅箔不変ハッシュ（`copper_lock_sha256`）** を算出・ロック。
- **主な違和感アンドン**: 貫通ビア不足／偏り、Top ベタ端のオープンスタブ／アンテナ化、ユニバーサル穴や `EN` ピンへの細銅ヒゲ侵入、表裏銅バランス偏り、Total DRC `> 0`。
- **出口ゲート**: 全定量ゲート PASS・Total DRC `0`・最終 `copper_lock_sha256` 確定 → `7_total_finish/approval.md` 凍結。

---

### Gate 8（G8：`8_ux_silk/`）：多角 UX レビュー・両面シルク実装・ドキュメント完備
- **有限区画**: 銅箔不変（`copper_lock_sha256` 100% 一致）の下での外観・視認性・誤操作防止・利用者体験。
- **主要タスク**:
  1. **設計者目線から強制離脱した多角 UX レビュー**をシルク実装前に実施：
     - 開封・初見識別（`ADX-BUS v5.0`、`v4.2` 混挿警告、`GPIO 3.3V / VBUS 5V`）
     - はんだ付け UX（座標グリッド視認性、Smart Zone の DNP ガイド・極性表示、電源レール識別）
     - 筐体組込 UX（I/O Edge ピッチ目安、8858 禁止帯ライン、裏面油性ペン記入欄）
     - 開発者 UX（裏面 20P ピン完全対応表、論理 ID `P01`–`P11` ⇔ 機能対照）
  2. Hero / Assembly 仕分け（Designator 文字列自体は非改変）＋ Top / Bottom シルク実実装。
  3. 銅箔ハッシュ完全一致 ＆ Live DRC `0` を確認。
  4. `USER_GUIDE.md`（使い方・手はんだガイド・DNP 実装ガイド・筐体組込ガイド）およびリファレンス文書を完成させる。
- **主な違和感アンドン**: 初見で 5V を 3.3V ピンへ繋ぎそう、文字サイズ過小／パッド・ビア被り、裏面文字の鏡像ミス、銅箔ハッシュ変化。
- **出口ゲート**: 銅箔ロック一致・DRC `0`・実レンダリング視覚確認・ガイド完備 → `8_ux_silk/approval.md` 凍結。

---

### Gate 9（G9：`9_release/` ＆ `release_jlcpcb/`）：製造出図・独立バイナリ監査・Bare PCB 発注パック確定
- **有限区画**: 実製造バイナリ（Gerber / Drill）と Bare PCB 発注パッケージの最終検疫。
- **主要タスク**:
  1. 原点 `(0,0)` 正規化済み Gerber + Drill ZIP（JLCPCB ENIG ベア PCB 発注用）、ユーザー向け手はんだ参考部品表 `reference_bom.csv`、および `.epro` アーカイブを一括出力。
  2. 決定論検証ゲート一括実行：`copper_lock_sha256` 一致、`verify_reducer_pads.py` 全項目 PASS、外形・M3 穴・最小ビア径・Bottom テンティング 100%・EasyEDA 製造 BOM `0` 件証明・Reference BOM 突合・R9 `[FRESH]`・実 Gerber PNG 描画目視。
  3. **別コンテキスト Read-Only 独立 PCB/DFM 監査 AI** による最終敵対監査（`9_release/pcb_audit.md`）を実行。
  4. 監査所見があれば、銅箔・シルクに照らして **G8 等へ軽量遡及** するか、定量根拠付き **公式 Waiver** を人間が判断・記録。
  5. `release_jlcpcb/` へ最終発注パッケージ（ENIG Bare PCB 発注用 Gerber ZIP ＋ 発注手順書 ＋ 手はんだ参考 BOM ＋ `.epro` ＋ `SHA256SUMS.txt`）を確定。
- **主な違和感アンドン**: 銅箔ハッシュ不一致、`NT*` 異常、シルクのパッド接触、Gerber 外形/原点ズレ、独立監査 `FAIL`。
- **出口ゲート**: 全定量ゲート PASS・独立監査 `CLEARED`（または公式 Waiver 受領）→ `9_release/approval.md` 最終承認・リリース凍結。

---

### Gate 10（G10：`10_bringup/`・製造後）：実機受入・検証・標準フレームワーク昇格
- 実機受領後、外観・導通・ENIG はんだ付け性・`CORE-U_v3` との結合・3.3V LDO 実測・タカチ筐体フィッティングを検証する。
- G0〜G9 完走の振り返りレポートを `report/` にまとめ、**ANDON 開発フレームワークの正式標準化（`hardware/pbp/` 刷新／共通スクリプト基盤切り出し）** へフィードバックする。

---

## 4. 3 ロール運用 ＆ アンドン駆けつけプロトコル

| ロール | 担当 | 動き方 |
| :--- | :---: | :--- |
| **マネージャー（工場長）** | **人間** | 各 Macro Gate で待機してハンコ（`approval.md`）を押す。G4/G5 では空間・美観の GUI ディレクションを担う。アンドン発火時に現場へ駆けつけ、局所調整／公式 Waiver／上流 Gate 解凍を診断・決断する。 |
| **施工ランナー** | **設計 AI** | 各 Gate の有限区画内で自律走行する。エラーだけでなく「設計・配線・シルクが汚くなり始めた」違和感で即座にアンドン停止し、**①観測事実（数値・画像）・②違和感の正体・③選択肢（遡及先 Gate 含む）** の 3 点を報告する。 |
| **独立監査官** | **監査 AI（別コンテキスト・Read-Only）** | G2（毎頁 PDF）・G3（横断＆BOM）・G9（製造バイナリ/DFM）の関所手前で、設計経緯を一切持たず一次データのみを検疫する。 |

---

## 5. 進捗トラッカー（G0 → G9）

- [x] **G0**：`concept.md` §5 の 5 判断確定・部品棚整備（13/13 実測済）・環境プリフライト（Bridge `doctor` OK）・`plan/freeze_ledger.md` 作成 → **G0 凍結**（[plan/approval.md](approval.md)）
- [x] **G1**：`1_architecture/` 全体契約・3M 親頁マニフェスト・初期記名規約・`NT*` マップ・ユニバーサル仕様確定 → **G1 凍結**（[1_architecture/approval.md](../1_architecture/approval.md)）
- [x] **G2**：`2_pages/` PBP 自律連続生成・毎頁独立 PDF 監査・v1.1 Bare PCB 等価再監査・バッチ人間検収 → **G2 凍結**（[2_pages/approval.md](../2_pages/approval.md)）
- [x] **G3**：`3_nets/` 統合・`One Net, One Rule`・パッド幅事前監査・Bare PCB BOM ロック・独立横断監査 → **G3 凍結**（[3_nets/approval.md](../3_nets/approval.md)）
- [x] **G4**：`4_preplace/` 8858 禁止帯 8/8・ユニバーサル 598 パッド配列生成・協働 Pre-Place → **G4 凍結**（[4_preplace/approval.md](../4_preplace/approval.md)）
- [x] **G5**：`5_route/` 同率なし Net Ranking・小バッチ協働配線（Top L1 100%）・`NT*` 同期・非 Conn DRC 0 → **G5 凍結**（[5_route/approval.md](../5_route/approval.md)）
- [x] **G6**：`6_finish/` 電気的フィニッシュ（Bottom 基準 GND・専用ビア・コプレーナガード・`NT*` 同期・Total DRC 完全 0） → **G6 凍結**（[6_finish/approval.md](../6_finish/approval.md)）
- [x] **G7**：`7_total_finish/` トータル銅箔フィニッシュ（Top GND ベタ・表裏貫通スティッチングビア・熱/EMC/銅バランス・最終 `copper_lock_sha256` 確定） → **G7 凍結**（[7_total_finish/approval.md](../7_total_finish/approval.md)）
- [ ] **G8**：`8_ux_silk/` 多角 UX レビュー・両面シルク実装・ユーザーガイド完備（銅箔不変） → **G8 凍結**
- [ ] **G9**：`9_release/` 製造出図・全定量ゲート・独立バイナリ監査・`release_jlcpcb/` 確定 → **最終承認**
- [ ] **Post (G10)**：`report/` 総括レポート作成 ＆ ANDON 開発標準・共通ツール基盤への昇格反映
