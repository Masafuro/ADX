<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U (rev6) SANDBOX 開発計画書（2 桁マイルストーン版）

- **作成日**: 2026-11-29
- **ステータス**: Stage 4（4-2 残り 4 マッス構築 ＆ 4-3 統合監査）進行中
- **位置づけ**: EasyEDA Pro + MCP パイプラインと新設計基盤（`JLCPCB Parts No. to Data` / `Our Basic Parts DB` / `1 ページ = 1 マッス` 回路図 / グリッドステージ PCB 配置・自動配線）を、フラッグシップ基板 **`ADX CORE-U (rev6)`** を題材に組み上げて検証する **SANDBOX 実験プロジェクト**。
- **配置先（SANDBOX 期間）**: `hardware/SANDBOX/ADX/CORE-U/` 配下にツール・DB・設計データをまとめて開発し、安定後に共通資産（`Our Basic Parts DB`・ツール群）を上位へ昇格する。
- **関連ドキュメント**:
  - システム開発構想: [system_dev_plan.md](system_dev_plan.md)
  - 対象仕様書（SSOT）: [CORE-U rev6 技術仕様書](../../../CORE-U/rev6/spec.md) / [USB-POW 過電圧保護検討メモ](../../../CORE-U/rev6/usb_pow_overvoltage_study.md)
  - フォームファクタ・バス規格: [8858 Form Factor](../../../../docs/ja/8858_formfactor.md) / [ADX_PINOUT.md](../../../../docs/spec/ADX_PINOUT.md) / [Reference CARD v1](../../../CARD/Reference/concept.md)
  - 前回知見・設計思想: [UNOMODOKI R3 知見集](../../cloning/UNOMODOKI_R3/lessons_learned.md) / [グリッドステージ自働化スキーム](../../cloning/REPORT/grid_stage_jidoka_scheme.md) / [AI PCB サーベイ](../../ai_pcb_survey/survey_report.md)
  - 安全運用規約: [agent_rules.md](../../../../agent/easyeda/agent_rules.md)

---

## 0. 第 1 原則：アンドンの原則（異常・違和感時の即停止）

> [!IMPORTANT]
> **リトライが続く、思ったように進まない、構造的な違和感がある——そう感じた瞬間に、マイルストーンの途中であっても即座に作業を停止する。**

本プロジェクトにおける最上位ルール（第 1 原則）として、以下を徹底する：

1. **力技で押し切らない**：同じエラー・タイムアウト・想定外レスポンスでリトライが続く場合（目安 2〜3 回）、あるいはその場しのぎの回避ハックを重ねないと進めない場合は、完走を優先せず**即座に停止（アンドンを引く）**する。
2. **違和感を隠さず言語化して共有する**：停止した時点で、①観測した事実（ログ・エラー・挙動）、②何が想定と違ったか（違和感の正体）、③取り得る選択肢（方針修正・前提見直し・別手段）を簡潔に報告し、人間と合意してから次へ進む。
3. **前提崩れも停止対象とする**：在庫基準割れ・データ源の制約・API の未対応・2 層での物理詰みなど、計画の前提に関わる事象が出た場合も同様に、後工程へ流さずその場で立ち止まる。

---

## 1. スコープと SANDBOX の割り切りルール

### 今回やること（ゴール）
1. **再利用できる設計基盤の構築**：`1. JLCPCB Parts No. to Data`、`2. Our Basic Parts DB`（SQLite 正本 ＋ レビュー時 YAML 出力）、`3. マッス ＝ 1 ページ回路図`、および DB 外形駆動の PCB 配置・配線パイプラインを実働レベルまで組み上げる。
2. **`CORE-U (rev6)` の一気通貫デジタル設計完走**：全 5 マッス回路図（SCH DRC 0 ＋ 原本データシート照合監査）→ グリッドステージ PCB 配置 → 重要線 45° ロック＋自動配線＋GND ビア → 厳格 PCB DRC 0・未配線 0・製造データ 3 点（Gerber / CPL / BOM）まで完走する。
3. **人間によるデジタル最終検品**：EasyEDA Pro の測定ツール・3D ビュー・YAML DB レビュー・JLCPCB 120 pcs 見積り確認をもって SANDBOX 完了とする（実発注・本番昇格は Stage 6 で別途判断）。

### 安全・品質の鉄則（[agent_rules.md](../../../../agent/easyeda/agent_rules.md) ＆ [lessons_learned.md](../../cloning/UNOMODOKI_R3/lessons_learned.md) 継承）
- EasyEDA の操作対象はローカル専用プロジェクト（例：`Sandbox_ADX_CORE_U_rev6.eprj3`）に限定し、既存の本番クラウドプロジェクトには一切触れない。
- 部品は原則すべて `Our Basic Parts DB` から取得し、記憶による LCSC 番号の直書きは禁止する。
- EasyEDA の GUI / CLI 競合を防ぐため、人間が GUI 確認する前には必ず `save()` → `session.close(destroy: true)` を実行する。
- 人間レビュー用 PNG は必ず `pcb_Drc.check()` 実行**前**に撮影する（未配線 `×` マーカー汚染防止）。

---

## 2. 想定ディレクトリ構成（`hardware/SANDBOX/ADX/CORE-U/` 配下）

将来 `parts_db/` と `tools/` をリポジトリ共通基盤へそのまま移動（`mv`）できるよう、内部ではプロジェクト非依存の疎結合構造を最初から保つ。

```text
hardware/SANDBOX/ADX/CORE-U/
├── system_dev_plan.md          # システム開発構想（3本柱＋WIP）
├── development_plan.md         # 本計画書（2桁マイルストーン）
├── tools/                      # (Stage 1〜2) 部品データ取得・DB管理・在庫チェック・YAML出力 CLI
│   ├── jlcpcb_part_fetch.py    # 1. JLCPCB Parts No. to Data
│   ├── parts_db.py             # 2. Our Basic Parts DB (SQLite CRUD / 在庫診断 / レビュー時 YAML 出力)
│   └── probe_easyeda_part.mjs  # EasyEDA 仮置きによるピン極性・フットプリント外形自動抽出
├── parts_db/                   # (Stage 2〜3) Our Basic Parts DB（将来上位へ昇格予定）
│   ├── parts.sqlite            # 正本 DB（ACID / FK / stock_history / audit_log）
│   ├── review_export.yaml      # レビュー時生成 YAML（節目ごとに Git 差分監査）
│   └── datasheets/             # 原本データシート PDF キャッシュ
├── design/                     # (Stage 3〜5) CORE-U rev6 固有の設計 SSOT
│   ├── spec_decisions.md       # 残課題の確定記録・5マッス構成・番台表
│   ├── spec_geometry.json      # 8858 外形・M3 穴・C9039・USB-C×2・LED×2・光学マーカー座標 SSOT
│   ├── masses/                 # 1ページ = 1マッスの接続定義（P1〜P5）
│   └── locked_overrides.json   # 人間レビューでロック確定した配置・配線
├── scripts/                    # (Stage 4〜6) EasyEDA MCP 実行・電気監査・配置・配線スクリプト群
└── outputs/                    # (Stage 4〜6) ページ別 PNG / ネットリスト / 監査ログ / 製造データ 3 点
```

---

## 3. 全体マイルストーン一覧（`1-1` 〜 `6-3`）

```mermaid
flowchart LR
    S1["Stage 1 (1-1〜1-2)<br/>Parts No. to Data"] --> S2["Stage 2 (2-1〜2-3)<br/>Our Basic Parts DB"]
    S2 --> S3["Stage 3 (3-1〜3-3)<br/>CORE-U 仕様確定・入棚"]
    S3 --> S4["Stage 4 (4-1〜4-3)<br/>1 Page = 1 Mass 回路図"]
    S4 --> S5["Stage 5 (5-1〜5-4)<br/>グリッド配置・自動配線 PCB"]
    S5 --> S6["Stage 6 (6-1〜6-3)<br/>最終検品・本番昇格判断"]
```

| Stage | マイルストーン | タイトル | 主担当 | 完了条件（Exit Criteria） |
| :-: | :-: | :--- | :---: | :--- |
| **1** | **`1-1`** | JLCPCB PCBA データ源の実測検証 | AI | **JLCPCB PCBA（SMT）在庫・Economic/Basic 区分・単価** と **原本 PDF** の安定取得経路が実測確定している |
| **1** | **`1-2`** | `JLCPCB Parts No. to Data` CLI 実装 | AI | C 番号入力で在庫・仕様・価格・PDF（および欠損時の明確な不在フラグ）を返す CLI が正常/欠損/無効の 3 系テストを通過 |
| **2** | **`2-1`** | `Our Basic Parts DB`（SQLite）スキーマ ＆ 基本 CLI | AI | `parts` / `part_geometry` / `part_pins` / `part_specs` / `stock_history` / `audit_log` が制約・FK 付きで稼働し CRUD 単体テスト PASS |
| **2** | **`2-2`** | EasyEDA 連携：ピン極性 ＆ フットプリント外形自動抽出 | AI（MCP） | 隔離プロジェクトへの仮置きで UUID・3D 有無・回路図ピン座標・PCB パッド相対座標＆外接矩形を自動抽出し DB 登録できる |
| **2** | **`2-3`** | 在庫チェッカー（全体／ロット別）＆ レビュー時 YAML 出力 | AI | DB 全件診断・ロット別余裕診断が `stock_history` へ記録され、レビュー用 YAML 出力が人間可読・差分比較可能である |
| **3** | **`3-1`** | `CORE-U rev6` 残課題確定 ＆ 5 マッス・番台定義 | AI ＋ 人 | TVS (`SMF12A` 等)・`FLT` 保護・Type-C・`LED_MCU` 色・省電力オプション・5 マッス構成（P1〜P5 番台制）を人間承認で凍結 |
| **3** | **`3-2`** | `CORE-U rev6` 全使用部品の原本確認 ＆ DB 入棚 | AI ＋ 人 | CORE-U の全部品（中核・サブ中核・受動）を原本 PDF・実ピン・フットプリント外形・特殊キープアウト付きで DB 登録完了 |
| **3** | **`3-3`** | 第 1 回 DB レビュー（YAML 出力・在庫/120pcs 診断・承認） | 人（AI 支援） | `review_export.yaml` 目視確認、Mode 1 全品 `-40〜+105℃` 確認、在庫・120 pcs 原価（上限 `$6.50` 目安）を承認・Git コミット |
| **4** | **`4-1`** | 接続定義フォーマット確定 ＆ パイロット 1 マッス実証（P1） | AI ＋ 人 | Page 1（電源保護マッス）単体で接続定義 → EasyEDA 自動描画 → ネットリスト出力 → 原本 PDF 照合監査まで 1 周完走し人間 OK |
| **4** | **`4-2`** | 残り 4 マッス（P2〜P5）のページ別構築 ＆ 個別レビュー | AI ＋ 人 | P2（計測）・P3（MCU/バス）・P4（USB 遮断）・P5（LED）を 1 ページずつ構築し、各ページ PNG とページ間 NetPort を人間確認 |
| **4** | **`4-3`** | 統合 SCH DRC 0 ＆「DRC の先」電気・安全監査 | AI ＋ 人 | 全 5 ページ統合ネットリスト完全一致・SCH DRC 0（NC 除外）・4 大電気アサーション（温度/耐圧OVLO/スニークパス/v5.0 バス）全 PASS |
| **5** | **`5-1`** | 自動配線ロック保護ミニ検証（PoC）＆ 8858 座標 SSOT 確定 | AI ＋ 人 | EasyEDA `startAutoRouting` / DSN→FreeRouting→SES のロック保護挙動を事前確認し、`spec_geometry.json`（8858＋下辺 I/O＋光学マーカー）を凍結 |
| **5** | **`5-2`** | グリッドステージ配置（Stage 1 骨格＆層数判定 → Stage 2 → Stage 3） | AI ＋ 人 | DB 外形駆動で Stage 1 骨格テスト配線（**2 層 vs 4 層確定**）→ Stage 2 粗配置＆回転最適化 → Stage 3 要近接寄せを SVG レビュー＆ロック |
| **5** | **`5-3`** | EasyEDA 転写・配線前クリアランス DRC 0・大量シルク生成 | AI ＋ 人 | 誤差 `0.000 mil` 転写・20P バスピン表/LED 凡例/光学マーカー生成・DRC 前クリーン PNG 撮影・配線前クリアランス DRC 0 確認 |
| **5** | **`5-4`** | 重要線 45° ロック ＋ 一般線自動配線 ＋ 5 クラス GND ビア ＆ DRC 0 | AI ＋ 人 | 2A 幹線・10mΩ ケルビン・USB 差動・QFN サーマルビアを 45° ロック → 自動配線 → 5 クラス GND ビア＆リターンパス監査 → 未配線 0・厳格 PCB DRC 0 |
| **6** | **`6-1`** | 製造データ一式出力 ＆ CLI セッション安全クローズ | AI（MCP） | Gerber ZIP / `.xlsx` CPL / UTF-8 BOM / DRC 前クリーン PNG / 8858 測定チェック表を `outputs/` へ出力し、`session.close` 完了 |
| **6** | **`6-2`** | 最終デジタル検品（測定ツール・3D ビュー・見積り確認） | 人 | 通常 GUI の測定ツールで 8858 主要寸法一致、3D ビューで干渉なし（ラッチ・Type-C・M3・LED）、JLCPCB 120 pcs 見積り確認 PASS |
| **6** | **`6-3`** | 振り返り ＆ 共通資産（Parts DB / ツール）の本番昇格判断 | AI ＋ 人 | 知見と課題をまとめ、`parts_db/`・`tools/` の上位昇格および `hardware/CORE-U/rev6/` への反映方針を決定して SANDBOX クローズ |

---

## 4. 各ステージの詳細設計メモ

### Stage 1：部品データ取得基盤（`1-1` 〜 `1-2`）
- **`1-1` の最重要ポイント**：LCSC 小売 API（`wmsc.lcsc.com`）は全パラメータと原本 PDF 直 URL（4/4 実測成功済み）に強い一方、在庫・価格は LCSC 小売基準である。**JLCPCB PCBA（SMT）側の実在庫・Economic 可否・Basic/Preferred/Extended 区分・PCBA 単価**をどこから最も安定して取得できるか（JLCPCB 公開検索エンドポイント / `jlcsearch` / OSS カタログ DB / EasyEDA `otherProperty` の組み合わせ）を最初に検証し、取得アーキテクチャを確定する。
- **`1-2` の必須仕様（欠損明示）**：存在しない C 番号、廃番品、JLCPCB 非取扱品、PDF 未登録品に対し、例外落ちや曖昧な空文字ではなく `status`（例：`ok` / `partial` / `not_found`）と `missing_fields: [...]` を明示出力する。

### Stage 2：`Our Basic Parts DB`（`2-1` 〜 `2-3`）
- **`2-1` SQLite スキーマ（正本 1 本・二重管理ゼロ）**：
  - `parts`（`lcsc_id` PK・型番・メーカー・分類・温度下限/上限・耐圧・用途・注意事項・PDF URL/ローカルパス/SHA256・EasyEDA UUID・3D 有無・ステータス）
  - `part_geometry`（ボディ幅/奥行/高さ・Courtyard 矩形・特殊キープアウト JSON・計測元）
  - `part_pins`（回路図ピン番号/名前/極性/`sch_dx,dy` ＋ PCB パッド番号/`pcb_dx,dy`/サイズ/スロットフラグ）
  - `part_specs`（部品種別ごとの可変パラメータ K/V）
  - `stock_history`（`lcsc_id` FK・`fetched_at`・JLCPCB 在庫・LCSC 在庫・区分・価格テーブル JSON）
  - `audit_log`（変更日時・操作種別・対象 C 番号・変更要約）
- **`2-2` EasyEDA 実測連携**：入棚時に隔離プロジェクトへ一瞬だけ配置（SCH → PCB 同期）してピン極性と PCB パッド座標・外接矩形を自動取得し、特殊キープアウト（`C9039` ラッチ全開幅 `~58 mm`、USB-C 端突き出し等）だけデータシート確認値を追記する。
- **`2-3` レビュー時 YAML 出力**：普段は自動出力せず、レビュー時にコマンド 1 発で `parts_db/review_export.yaml` を生成。最新在庫スナップショットと整合性チェック結果（欠損・温度未設定・外形未計測）も併記し、`git diff` で前回レビューからの全変更点を確実に確認する。

### Stage 3：`CORE-U rev6` 仕様確定 ＆ 入棚（`3-1` 〜 `3-3`）
- **`3-1` で確定する 5 マッス・ページ番台案（ドラフト）**：
  - `P1_Power_Protect`（`100` 番台）：`USB-POW` (6P) → TVS → `TPS259470` eFuse → `TPS70933` LDO
  - `P2_Sense_Analog`（`200` 番台）：`10mΩ` 1206 シャント → `TP181A2-CR` ＋ `VBUS_VSENSE` 分圧
  - `P3_MCU_Bus`（`300` 番台）：`ATtiny1616-MNR`（QFN-20-EP）⇄ `CN1`（`C9039` 20P Eject Header）
  - `P4_USB_Debug`（`400` 番台）：`USB-COM` (16P) → `USBLC6-2SC6` → `CH342K` ＋ `Q1/Q2/Q3` 電源遮断 ＋ `SN74LV4066A` 信号隔離
  - `P5_LED_UI`（`500` 番台）：`LED_SYS` / `LED_MCU`（`HVRTB-3433EPX` ×2）＋ `2N7002` 駆動
- **`3-1` の残決定事項（[spec.md](../../../CORE-U/rev6/spec.md) §7 ＆ [usb_pow_overvoltage_study.md](../../../CORE-U/rev6/usb_pow_overvoltage_study.md)）**：
  1. 上流 TVS ポリシー（`SMF12A` vs `SMF6.5A/7.0A`）、`FLT` 6.5V 保護方式、下流 `VBUS_PROT` TVS 要否
  2. `USB-POW` (6P) / `USB-COM` (16P) の THT シェル固定＋LCP 耐熱実型番
  3. `TPS259470A` / `0L` の在庫確認と OVLO 公称 `~6.0V`（`5.5V` 非誤遮断）定数
  4. `LED_MCU` 最終発光色（第一候補アンバー `R+G`）と `4.5V/-40℃`〜`5.5V/+85℃` 両端抵抗値
  5. §6.4 省電力任意オプション（`VSENSE 100k/100k`、`LED_SYS` 緑の脱着式 `0805 0Ω` 抵抗）の採否

### Stage 4：マルチページ回路図 ＆ 監査（`4-1` 〜 `4-3`）
- **「まず 1 ページだけで通す（`4-1`）」の徹底**：5 ページ一気に描かず、まず最もサブ中核部品の多い `P1_Power_Protect` だけで接続定義 → EasyEDA 自動描画 → ネットリスト出力 → **原本 PDF を握る独立レビューアによる監査ループ**を 1 周回し、仕組みの粗を出し切ってから `4-2` へ横展開する。
- **規則厳守**：全ワイヤ終端は部品ピン、`IN`/`OUT`/`BI` NetPort、または電源/GND NetFlag に接続する。

### Stage 5：PCB 設計（`5-1` 〜 `5-4`）
- **`5-1` の先行ミニ検証**：本番配置の前に、EasyEDA の `startAutoRouting()` と `getDsnFile()` → ヘッドレス `FreeRouting` → `importAutoRouteSesFile()` のロック保護挙動を確認し、配線エンジンの勝ち筋を確定する。
- **`5-2` の 2 層 vs 4 層早期判定（アンドン ①）**：`Our Basic Parts DB` の実寸外形＆パッド座標で Stage 1 骨格テスト配線を回し、2 層でリターンパスが健全に成立するか・原価枠（上限 `$6.50`）で 4 層化すべきかを細かい配線に進む前に確定する。
- **`5-4` の仕上げ品質**：2A 電源幹線・`VBUS 2×2` ベタ島・10mΩ ケルビン 4 線・USB 差動・QFN 底面サーマルビア（`Ø0.20–0.25 mm`）を AI が 45° 面取り配線して `locked: true` 固定 → 残線を自動配線 → 5 クラス GND ビア配置＆2D リターンパス監査 → 厳格 PCB DRC 0 ＆ 未配線 0。

### Stage 6：最終検品 ＆ 本番昇格（`6-1` 〜 `6-3`）
- `outputs/` へ製造データ一式を出力し、CLI セッションを閉じてから人間が通常 GUI で測定ツール検品・3D ビュー検品・JLCPCB 見積り確認を行う。
- 最後に、SANDBOX で磨き上げた `parts_db/`・`tools/` を ADX リポジトリ全体の共通基盤へ昇格させる設計判断を行いクローズする。

---

## 5. 進捗チェックリスト（トラッカー）

- [x] **1-1**: JLCPCB PCBA データ源の実測検証
- [x] **1-2**: `JLCPCB Parts No. to Data` CLI 実装 ＆ 3 系テスト
- [x] **2-1**: `Our Basic Parts DB`（SQLite）スキーマ ＆ 基本 CLI 実装
- [x] **2-2**: EasyEDA 連携：ピン極性 ＆ フットプリント外形自動抽出
- [x] **2-3**: 在庫チェッカー（全体／ロット別）＆ レビュー時 YAML 出力
- [x] **3-1**: `CORE-U rev6` 残課題確定 ＆ 5 マッス・番台定義
- [x] **3-2**: `CORE-U rev6` 全使用部品の原本確認 ＆ DB 入棚
- [x] **3-3**: 第 1 回 DB レビュー（YAML 出力・在庫/120pcs 診断・承認）
- [x] **4-1**: 接続定義フォーマット確定 ＆ パイロット 1 マッス実証（P1）
- [ ] **4-2**: 残り 4 マッス（P2〜P5）のページ別構築 ＆ 個別レビュー
- [ ] **4-3**: 統合 SCH DRC 0 ＆「DRC の先」電気・安全監査
- [ ] **5-1**: 自動配線ロック保護ミニ検証（PoC）＆ 8858 座標 SSOT 確定
- [ ] **5-2**: グリッドステージ配置（Stage 1 層数判定 → Stage 2 → Stage 3）
- [ ] **5-3**: EasyEDA 転写・配線前クリアランス DRC 0・大量シルク生成
- [ ] **5-4**: 重要線 45° ロック ＋ 自動配線 ＋ 5 クラス GND ビア ＆ 厳格 DRC 0
- [ ] **6-1**: 製造データ一式出力 ＆ CLI セッション安全クローズ
- [ ] **6-2**: 最終デジタル検品（測定ツール・3D ビュー・見積り確認）
- [ ] **6-3**: 振り返り ＆ 共通資産（Parts DB / ツール）の本番昇格判断
