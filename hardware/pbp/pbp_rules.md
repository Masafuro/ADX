<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP Development Rules v3.0（現場規約正本 / SSOT）

- **版数**: **v3.0**（2026-12-01 — `CORE-U_v2` Phase 1〜5 完走＆感想戦および `ADX Reducer Pad` ライブラリ本番化を反映し、全 ADX ハードウェア共通標準へ昇格）
- **適用対象**: ADX リポジトリ配下の全 PBP 適用ボードプロジェクト（`hardware/CORE-U/`, `hardware/CARD/`, `hardware/SANDBOX/ADX/CORE-U_v3/` 等）・全設計 AI スレッド・全独立監査 AI
- **関連文書**:
  - 開発哲学 ＆ 全体仕様: [pbp_philosophy_and_spec.md](pbp_philosophy_and_spec.md)
  - 独立敵対的監査プレイブック: [pbp_audit_playbook.md](pbp_audit_playbook.md)
  - EasyEDA Pro × PBP 実戦運用ガイド: [pbp_easyeda_guide.md](pbp_easyeda_guide.md)
  - 部品リファレンス記名規約（`[<Tag>_]<Prefix><PP><EE>`）: [pbp_naming_convention.md](pbp_naming_convention.md)
  - 共通 Reducer Pad ライブラリ仕様: [reducer_pad_spec.md](../library/reducer_pad/spec/reducer_pad_spec.md)
  - EasyEDA MCP 安全規約: [agent_rules.md](../../agent/easyeda/agent_rules.md)

> [!IMPORTANT]
> **新スレッド（設計 AI・独立監査 AI いずれのロール）も、作業開始前に必ず本規約を通読し厳守すること。規約内で解けない、または違反せざるを得ない状況になった瞬間に即座に停止（アンドン）する。**

---

## R1. 最上位原則：アンドン即停止（Andon）

- **MUST**: 以下のいずれかを検知した瞬間、AI は無断修正・ルール緩和・場当たりパッチ・試行錯誤の継続を行わず即座に作業を停止（アンドン）すること：
  1. 同一エラーでのリトライが 2〜3 回続く、または修正パッチが 2 周目に入る。
  2. 前提崩れ、構造的違和感、または規約内で解けない矛盾を検知した。
  3. 独立監査（Phase 2 / 3 / 5B）で `FAIL` が 1 件でも報告された。
  4. 依存ハッシュ鮮度エラー（`[STALE]` / R9）または凍結成果物への変更要求が発生した。
  5. 各 Phase 固有のアンドン条件（R4〜R7 規定）に該当した。
- **MUST（停止時の 3 点報告）**: 停止時は必ず **①観測事実（ログ・数値・座標・一次資料引用）・②原因または違和感の正体・③選択肢（再設計／前工程リワーク Class-A・Class-B 等）** の 3 点を人間マネージャーへ報告し、合意を得てから再開する。

---

## R2. 標準ナンバリング工程ディレクトリ構造 ＆ 責務分離

各ボードプロジェクトは、「工程データ（ナンバリング `1_`〜`5_`）」と「横断管理・純キャッシュ（非ナンバリング）」を以下の構造で厳格に分離する：

```text
<PROJECT_ROOT>/                   # 例: hardware/SANDBOX/ADX/CORE-U_v3/
├── concept.md                    # プロジェクト原点メモ・ターゲット仕様参照・適用規約宣言（Phase 0）
├── plan/                         # 【横断管理】プロジェクト固有計画書・一元凍結台帳 (freeze_ledger.md)
├── report/                       # 【横断管理】各 Phase の実施レポート・感想戦・総括
├── scripts/                      # 【横断ツール】静的検証・ビルド・ルール注入・決定論チェック等
├── outputs/                      # 【純キャッシュ】一時状態 JSON・ZIP 等（正本・承認成果物は一切置かない）
│
├── 1_architecture/               # Phase 1: 方式検討・過渡難所の事前アーキテクチャ凍結・親ページ計画
├── 2_pages/                      # Phase 2: 部品（ノード）層 — 1 親部品 = 1 フォルダ (S01..SNN)
├── 3_nets/                       # Phase 3: ネット（エッジ）層 — 全ネット横断レビュー・One Net One Rule 注入・BOM ロック
├── 4_preplace/                   # Phase 4: 物理配置層（配線ゼロ）— 機構 Lock ＋ 人間×AI 協働 Pre-Place・ラッツネスト合意
└── 5_route/                      # Phase 5: 実配線＆製造出図層 — Stage 5A (人間実配線) → Stage 5B (AI 監査・製造出図凍結)
```

- **MUST（キャッシュ分離）**: `outputs/` には正本成果物や `approval.md` を一切置かず、「削除しても再ビルド可能な一時状態」に限定する。
- **MUST（歴史的証跡の不変性）**: 凍結済み `approval.md` に記録されたパス・文面は、後からディレクトリ移行等があっても改変しない（移行事実は `plan/freeze_ledger.md` に記録する）。

---

## R3. ロール境界（MUST / MUST NOT）

| ロール | MUST（必須責務） | MUST NOT（禁止事項） |
| :--- | :--- | :--- |
| **人間マネージャー** | 方針決定・探索空間の確定、各頁／各 Phase の検収、**`approval.md` の作成・改版追記（凍結）**、解凍（Unfreeze）宣言、アンドン判断、Phase 4 GUI `Lock`、**Phase 5A 実配線** | 生煮えのまま凍結すること |
| **設計・実装 AI** | DB・一次 PDF 起点設計、静的検証、EasyEDA 描画・ルール注入、Pre-Place 最適化、レビュー資料・`README.md` 作成、決定論検証・製造データ出力、鮮度チェック | 記憶による品番・ピン番号直書き、仕様・ルールの無断変更／緩和、凍結成果物の無断編集、**`approval.md` の作成・改変**、人間 `Lock` 部品の無断移動 |
| **独立監査 AI（別コンテキスト・Read-Only）** | 設計経緯を持たないクリーンコンテキストから、**原本メーカー PDF × 実出力ネットリスト／ルール／Gerber・Drill・CPL バイナリ** のみを敵対的検証し、事実と合否判定（`PASS / WARN / FAIL`）を報告 | 自ら回路・ルール・PCB・ドキュメントを修正すること、設計 AI の主張を一次データ未確認のまま鵜呑みにすること |

---

## R4. Phase 1（`1_architecture/`）＆ Phase 2（`2_pages/`）設計規約

### 4.1 Phase 1（`1_architecture/`）必須ゲート
- 複数親部品にまたがる過渡難所（電源投入・挿抜・逆流・モード遷移・保護協調）は、個別ページ作図前にセットベース比較と過渡解析を行い、`1_architecture/` に方式提案書を確定する。
- 全親部品の一覧（3M Parent 判定結果）・ページ番号割当（`S01..SNN`）・クロスページ NetPort 契約表・**Reducer Pad（`NT*`）配置予定箇所一覧** を事前に合意する。

### 4.2 Phase 2（`2_pages/`）3M Parent ＆ DB・一次 PDF 起点規約
1. **MUST（3M Parent 定義）**: 部品 DB（`parts.sqlite` 等）において `max(sch_pin_count, pcb_pad_count) >= 3` を満たす部品をすべて **親（Parent）** とする。
2. **MUST（1 親インスタンス ＝ 1 Page）**: 1 ページに配置してよい親部品は **1 インスタンスのみ**。同居できるのはその親に直接付随する **2 端子部品（ピン数 == 2：R / C / L / 2 ピンダイオード・TVS・Zener / シャント / 2 ピン Reducer Pad `NT*`）のみ**。
3. **MUST（純 2 端子ブロックの帰属）**: 分圧器・入力 TVS 等の純 2 端子ブロックは、最も密接な親ページへ帰属させ、`README.md` と `1_architecture/` に帰属先を明記する。
4. **MUST NOT（記憶直書き禁止）**: LCSC 番号・EasyEDA UUID・ピン番号・絶対最大定格・フットプリント寸法を記憶で直書きしない。必ず部品 DB と **原本メーカー PDF** を起点とし、スキャン／画像 PDF はテキスト抽出に頼らずマルチモーダル直接視覚読取を行う。

### 4.3 Reducer Pad（`NT*`）の Phase 2 配置規約（v3.0 標準）
- **MUST（幹線／支線の入口分離）**: 異なる電流・線幅・ノイズ要件を持つ枝が同一電位から分岐する場合（例：`2A` 幹線 `1.50 mm` → ケルビン計測 `0.20 mm`、分圧 `0.25 mm`、LDO 入力 `0.40 mm`、LED 支線 `0.25 mm`、または `AGND ↔ DGND` 1 点接地）、**細い線を使う支線側ページの入口** に [ADX Reducer Pad](../library/reducer_pad/spec/reducer_pad_spec.md)（`NT*`：2 端子論理部品）を配置し、幹線ネットと支線ネットを分離する。
- **MUST（ピン向き・BOM 除外）**: `Pin 1 (W)` を太線（幹線）側、`Pin 2 (T)` を細線（支線）側へ接続する。CLI 配置時は API 既定値の罠を避けるため、必ず明示的に **`addIntoBom = false`** を渡す（詳細：[pbp_easyeda_guide.md](pbp_easyeda_guide.md) §4）。
- **推奨（支線ネット名サフィックス）**: `*_SNS`（ケルビン計測）、`*_DIV`（分圧）、`*_LDO` / `*_BR`（電源分岐）、`*_LED`（LED 分岐）。

### 4.4 ページ成果物フォルダ構成（1 Page = 1 Folder）
```text
2_pages/<PageName>/             # 例: S01_EFUSE_TPS259470/
├── README.md                   # ページ設計説明書（①全体位置づけ・動作モード、②NetPort契約、③親全ピン根拠、④BOM根拠、⑤下流への申し送り）
├── sheet.json                  # 宣言的シート定義（凍結対象 SSOT）
├── schematic.png               # SCH DRC 実行前に出力したクリーン回路図 PNG
├── bom.csv                     # EasyEDA 出力 BOM（NT* が含まれないこと）
├── netlist.json                # EasyEDA 出力ネットリスト
├── netlist_verify.json         # SSOT ネットリスト突合結果（errors = 0）
├── drc.json                    # 単独 SCH DRC レポート（エラー 0・浮遊ピン 0）
├── placed_pins.json            # EasyEDA 実測ピン座標ログ
├── audit.md                    # 別コンテキスト独立 PDF 監査レポート（FAIL = 0 必須）
└── approval.md                 # 人間マネージャー承認書（人間のみ作成・追記可）
```

### 4.5 回路図品質ゲート ＆ 検収パッケージ（6 要素）
- **MUST**: EasyEDA 作図前にオフライン静的検証を通し、**3M Parent 適合・斜め線 0・ショート 0・未分割 T 字 0・切断 0** を確認する（EasyEDA 固有の作図規約：5/10 グリッド、`Y >= 225`、`rot = 90` 縦配置、パターン 2 ネイティブ属性、`fontSize = 8`、ネイティブ N.C. `×` は [pbp_easyeda_guide.md](pbp_easyeda_guide.md) §1 厳守）。
- **MUST（検収方式）**: 専用ビューワーは作らず、**チャット 1 投稿分に収まる 6 要素検収パッケージ**（①基本情報・状態、②`schematic.png`、③`README.md` リンク、④JLCPCB/PDF リンク付きミニ BOM、⑤独立監査サマリー、⑥人間確認ポイント）＋ 対話によって人間マネージャーが検収し、`approval.md` を作成して凍結する。
- **状態遷移**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`（`Audited → Draft` は監査 `FAIL` 差し戻し、`Frozen → Draft` は人間の明示 Unfreeze のみ）。

---

## R5. Phase 3（`3_nets/`）ネットレビュー ＆ `One Net, One Rule` ルール注入規約

### 5.1 Phase 3 の 3 軸検証
全凍結ページを統合し、「ネット（エッジ）」を主語に以下 3 軸を検証・確定する：
1. **軸 A（命名の一貫性）**: 全グローバル電源・クロスページ NetPort・ローカルネット・Reducer Pad 支線サフィックスに揺れや紛らわしさがないこと。
2. **軸 B（構造的漏れ・全体整合）**: 統合 SCH DRC `strictPass = true`（エラー 0・警告 0・浮遊ピン 0・`SHOWDANDLING` 0）、統合ネットリスト 100% 一致、逆流／スニークパス 0、容量／電流／熱総和妥当性、および親部品に属さない基板要素（M3 取付穴・テストポイント・光学マーカー等）の扱い確定。
3. **軸 C（真の `One Net, One Rule` 配線ルール定義 ＆ CAD 自動注入）**:
   - 全ネットを機能別 `NetClass` に 100% 漏れなく重複なく割り当て、`3_nets/net_rules.json`（SSOT）を人間と対話合意する。
   - **MUST（妥協ゼロの幹線幅）**: Reducer Pad（`NT*`）による幹線／支線分離を前提に、大電流幹線（例：`POWER_2A`）の `minWidth` を細線側へ妥協せず厳格値（例：`>= 1.20 mm`）で設定する。
   - **MUST（Pad / Track 分離 ＆ 標準ドリル統一）**: 13×13 `Safe Spacing` 行列で微細ピッチ足元の Pad 離隔（例：`0.15 mm`）と配線/銅箔離隔（例：`0.18〜0.35 mm`）を分離する。また **全 NetClass の最小ビア穴径を JLCPCB 標準無料枠（`>= 0.30 mm`）に統一** する（`0.25 mm` マイクロドリルを最初から定義しない）。
   - **MUST（注入＆読戻し検証）**: `importChanges()` 直後の統合 `.eprj3` へ `pcb_Drc`（NetClass / 幅 / ビア / 差動ペア / 離隔）および `pcb_Net`（色分け）を自動注入し、読み戻し一致と未配線パッド DRC `0` 件を実証する。
   - **MUST（トポロジ・DFM 制約の構造化）**: CAD の DRC のみで表現できない制約（4 線ケルビン、TVS 入口配置、HotRod 放熱、リフロー禁止部品、LED 面取り向き等）を `net_rules.json` の `topology_and_dfm_constraints` に記録し下流へ引き継ぐ。

### 5.2 `3_nets/` 成果物構成 ＆ 状態遷移
```text
3_nets/
├── README.md                 # Phase 3 規約・アンドン条件
├── net_inventory.json        # 統合ネットリスト由来の全ネット一覧（source_sheets_sha256 埋込）
├── net_rules.json            # 全ネットの配線ルール ＆ 物理制約 SSOT（source_sheets_sha256 埋込）
├── net_review.md             # 人間との 3 軸ネットレビュー記録（合意根拠・戻り判断）
├── integrated/               # 統合ビルド正本検証ログ（凍結済 2_pages/ は一切上書きしない）
│   ├── sch_drc_report.json        # 統合 SCH DRC（strictPass = true）
│   ├── sch_netlist_easyeda.json   # 統合 EasyEDA ネットリスト
│   ├── sch_netlist_verify.json    # 全部品・全ネット SSOT 突合（errors = 0）
│   ├── pcb_rules_applied.json     # pcb_Drc / pcb_Net ルール注入＆読戻し＆未配線 DRC 0 ログ
│   ├── sch_bom_easyeda.csv        # 統合 EasyEDA BOM（NT* 0 件確認済）
│   └── project_ref.json           # 統合 .eprj3 パス・UUID・source_sheets_sha256
├── cross_page_audit.md       # 別コンテキスト横断敵対監査レポート（FAIL = 0 必須）
├── bom_lock.md               # 最終 BOM 3 点突合＆小ロット／量産単価分析
├── final_bom.csv             # 確定 BOM（EasyEDA × 2_pages × 部品 DB 100% 一致）
└── approval.md               # Phase 3 人間承認書（人間のみ作成・追記可）
```

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Integrated: 全頁統合ビルド & 統合DRC strictPass=true & net_inventory生成
    Integrated --> ReworkNeeded: 命名/漏れ/構造欠陥を検出 (Phase 2へ戻る)
    ReworkNeeded --> Integrated: 対象頁Unfreeze→修正→再Frozen→再統合
    Integrated --> NetReviewed: 人間と3軸対話レビュー完了 & net_rules.json確定
    NetReviewed --> RulesInjected: pcb_Drc/pcb_Net自動注入 & 読戻し・未配線DRC 0 PASS
    RulesInjected --> Audited: 別コンテキスト横断監査PASS & BOM 3点突合PASS
    Audited --> ReworkNeeded: 横断監査FAIL (即アンドン→前工程へ戻る)
    Audited --> Frozen: 人間マネージャー承認 (3_nets/approval.md)
```

### 5.3 Phase 3 固有アンドン条件
1. 統合 SCH DRC が `strictPass = true` にならない、または統合ネットリスト突合に 1 ピンでもズレがある。
2. `2_pages/` の凍結頁修正（命名改名・部品/定数変更・`NT*` 追加等）が必要になった（無断編集厳禁・必ず人間 Unfreeze 宣言）。
3. `net_rules.json` 注入後の読み戻し不一致、または未配線パッド DRC エラー `> 0`。
4. 統合 BOM への `NT*` 混入、BOM 3 点突合不一致、または `cross_page_audit.md` で `FAIL >= 1`。

---

## R6. Phase 4（`4_preplace/`）人間 × AI 協働 Pre-Place 規約（配線ゼロゲート）

### 6.1 スコープ ＆ 2 層ロック構造
- **MUST（配線ゼロ厳守）**: Phase 4 では **銅箔トラック `0`・ビア `0`・ベタ銅 `0`** を厳守し、機構位置・部品配置・ラッツネスト（青い線）の流れの合意のみに専念する。
- **Hard Lock（不動確定）**: 基板外形（例：`8858` `88.0 × 58.0 mm`）・四隅 M3 NPTH ＆ 座面禁止帯・カードガイド禁止帯・光学マーカー予約領域・外部 I/O コネクタ・**人間が CAD GUI 上で `Lock` した基準部品**。Phase 5 で移動厳禁（ドリフト `0.000 mm` / `0.0°`）。
- **Soft Pre-Place（荒配置合意）**: 一般 SMD（R/C/IC/`NT*` 等）のゾーン配置・回転・ラッツネスト交差最小化。Phase 5A の実配線に伴う微調整スライドを許容する。

### 6.2 標準 4 ステップ協働プロトコル
1. **Step 1（AI 初回仮置き）**: 全フットプリントの実寸法・パッド座標を計測し、規格外形・M3 穴・主要 IC 回転総当り（交差最小化）・`TOPO` 制約・`NT*` 入口配置を反映して仮置き。未配線 PCB DRC `0` 件を確認し、`preplace_full.png`・**`GND` 飛線非表示の色分けラッツネスト図（`preplace_ratsnest_sig.png`）**・クリティカルブロック拡大図（`preplace_zoom_blocks.png`）を出力。
2. **Step 2（人間 GUI 微調整 ＆ `Lock`）**: 人間マネージャーが EasyEDA Pro GUI 上で V カット面付け・鏡像対称・機構感覚を微調整し、基準部品へ標準の **`Lock`** を付与して保存。
3. **Step 3（AI `Lock` 尊重再配置 ＆ 定量検証）**: AI が `COMPONENT.locked === true` を機械読取し、**ロック部品を `0.000 mm` 厳密スキップ** したうえで非ロック部品のみ再整列。全部品ペア最小ギャップ・ラッツネスト長・Phase 3 ルール 100% 保全・未配線 PCB DRC `0` 件を検証し、更新画像を提出（必要に応じ Step 2〜3 を反復）。
4. **Step 4（人間凍結）**: 人間が実画面と色分けラッツネスト図を確認し、`4_preplace/approval.md` を作成して `Frozen` とする。

### 6.3 `4_preplace/` 成果物構成 ＆ 固有アンドン条件
```text
4_preplace/
├── README.md                  # Phase 4 規約・アンドン条件
├── footprint_metrics.json     # 全部品・全パッドの実測外形＆原点データ
├── preplace_plan.json         # 全部品の宣言的配置（座標・回転・Hard/Soft・R9 SHA-256）
├── preplace_report.json       # EasyEDA リードバック・Lock 一覧・全ペア干渉・未配線 DRC 0 証跡
├── preplace_full.png          # EasyEDA 実画面全体図
├── preplace_ratsnest_sig.png  # GND 非表示・NetClass 色分けラッツネスト図
├── preplace_zoom_blocks.png   # クリティカルブロック拡大図
└── approval.md                # Phase 4 人間承認書（人間のみ作成・追記可）
```

**Phase 4 固有アンドン条件**: ① 規格外形・M3・キープアウト・コネクタ Pin 1 向き違反、② 部品衝突・未配線非 Connection DRC `> 0`、③ R9 `[STALE]` または Phase 3 ルール消失、④ 2 層/多層チャネル破綻・`TOPO` 不成立、⑤ 人間合意なき銅箔配線への逸脱、⑥ 人間 `Lock` 部品の 1 µm 以上の移動。

---

## R7. Phase 5（`5_route/`）2 段階バトンタッチ規約（Stage 5A 人間実配線 → Stage 5B AI 監査・製造出図）

Phase 5 は単一ディレクトリ `5_route/` 内で、**人間主導の Stage 5A** と **AI 主導の Stage 5B** の明確な 2 ゲートで運用する。

```mermaid
stateDiagram-v2
    [*] --> Stage5A_HumanRoute: Phase 4 Frozen からバトン渡し
    Stage5A_HumanRoute --> Stage5A_Synced: 人間実配線・ベタGND・シルク完了 → sync_reducer_pads.mjs 実行
    Stage5A_Synced --> Stage5B_AIAudit: 人間から AI へ完了宣言 (バトン渡し)
    Stage5B_AIAudit --> Stage5A_HumanRoute: 決定論チェック / Reducer監査 / 独立監査 FAIL (アンドン差戻し)
    Stage5B_AIAudit --> Frozen: 独立監査 FAIL=0 & 製造データ完備 → 人間最終承認 (5_route/approval.md)
```

### 7.1 Stage 5A：人間主導 PCB 実配線・仕上げ（バトン渡し先＝人間）
- **前提**: Phase 4 凍結済 `.eprj3`（Phase 3 注入済みの妥協ゼロ `One Net, One Rule` リアルタイム DRC ＋ 人間 `Lock` 維持）。
- **実施事項（人間）**:
  1. 必要に応じた局所ファンアウト領域ルール（Region Rule）の確認（AI 補助可）。
  2. クリティカル配線（差動対・大電流幹線・ケルビン・高インピーダンス）→ 一般信号配線（0° / 45° / 90° 標準）→ リファレンス GND ベタ ＆ サーマル／スティッチングビア → Top シルク整理（0° 正立・パッド非重畳・極性/Pin 1/基板名・版数表示）。
  3. 配線完了時（および途中の任意時点）に **`sync_reducer_pads.mjs`** を実行（または AI へ依頼）し、全 `NT*` の台形橋接銅を一括同期＋ベタ銅リビルド＋Live EasyEDA PCB DRC `0` 件（Unrouted `0`）を確認する。
  4. **バトン渡し宣言**: 人間マネージャーが「Stage 5A 完了・Stage 5B 監査へ」と宣言して AI へバトンを渡す。

### 7.2 Stage 5B：AI 主導 完了レビュー・独立監査・製造出図（バトン渡し先＝AI）
人間からバトンを受け取った AI は、**無断で PCB 銅箔や部品を書き換えず**、以下を順番に実行する：
1. **Live PCB 状態採取 ＆ 製造データ一括出力**:
   - Live EasyEDA Pro PCB DRC（`totalErrors == 0`, `conn == 0`, `nonConn == 0`）を実行・保存。
   - `sync_reducer_pads.mjs` の最新同期レポート（`sync_report.json`）、Gerber ZIP、Drill、BOM、生 CPL（`.xlsx`）を `5_route/manufacturing/` へ出力。
   - 目視監査用 PNG（EasyEDA 実レンダリング・Top 銅箔＋シルク・Bottom ベタ GND）を出力。
2. **決定論自動検証（全項目 PASS 必須）**:
   - **`verify_reducer_pads.py`**: 全 7 監査項目（`CHK-01`〜`CHK-07`：未橋接断線 0・BOM 混入 0・マスク/ペースト開口 0・Gerber 銅箔存在・`NT*` 除外クリーン UTF-8 CPL CSV 生成＆BOM 1:1 突合）を実行。
   - **基板共通決定論検証スクリプト**: 人間 `Lock` 不動（`0.000 mm`）・45° 配線・最小ビア穴径（`>= 0.30 mm`）・Bottom ビア 100% テンティング・L2 ジャンパ長（`< 5.0 mm`）＆保護 IC 直下侵入 0・外形/キープアウト・`TOPO`/サーマルビア規定・R9 SHA-256 `[FRESH]` を機械検査。
3. **別コンテキスト独立 PCB / DFM 敵対監査（[pbp_audit_playbook.md](pbp_audit_playbook.md) §4）**:
   - 設計 AI とは独立した Read-Only コンテキストが、生 Gerber（`.GTL`/`.GBL`/`.GTS`/`.GBS`/`.GTO`/`.GKO`/`.GTP`）・`.DRL`・クリーン CPL・凍結 BOM・PNG 4 種・全 `sheet.json` ハッシュを直接解析し、`5_route/pcb_audit.md` へ **`PASS` / `PASS WITH NOTES` (`FAIL: 0`) / `FAIL`** を報告する。
   - **`FAIL >= 1` なら即アンドン発動**: 具体的な座標・ネット名・根拠とともに Stage 5A へ差し戻す（AI が勝手に配線をいじらない）。
4. **人間最終検収 ＆ 製造凍結**:
   - 独立監査 `FAIL: 0`（および残存 `WARN` がある場合はその明示）を確認し、人間マネージャーが `5_route/approval.md` を作成して `Frozen` とする（Reducer Pad 使用時は JLCPCB 発注備考に「`NT*` は意図的銅箔短絡（Net-Tie）」を記載するチェックを含める）。

### 7.3 `5_route/` 成果物構成
```text
5_route/
├── README.md                         # Phase 5 規約・5A/5B バトン条件・アンドン条件
├── sync_report.json                  # sync_reducer_pads.mjs 実行レポート
├── reducer_pad_audit.json            # verify_reducer_pads.py 実行レポート（全 7 項目 PASS）
├── pcb_drc_report.json               # Live EasyEDA PCB DRC（totalErrors = 0）
├── pcb_rules_verification.json       # 決定論 PCB/DFM/SHA-256 検証レポート
├── pcb_audit.md                      # 別コンテキスト独立 PCB/DFM 監査レポート（FAIL = 0 必須）
├── pcb_rendered_easyeda.png          # EasyEDA 実レンダリング画像
├── pcb_top.png                       # Top 層＋シルク可視化画像
├── pcb_bottom.png                    # Bottom 層 GND ベタ＋ジャンパ可視化画像
├── manufacturing/                    # JLCPCB 発注用確定パッケージ
│   ├── <board>_gerber.zip            # Gerber ＆ Drill 一式
│   ├── <board>_bom.csv               # 確定 BOM（3_nets/final_bom.csv と SHA-256 完全一致）
│   ├── <board>_cpl.csv               # NT* 除外・UTF-8 クリーン CPL CSV（BOM と 1:1 一致）
│   └── <board>_cpl_raw.xlsx          # EasyEDA 生 CPL 出力（監査証跡）
└── approval.md                       # Phase 5 最終人間承認書（人間のみ作成・追記可）
```

---

## R8. 前工程への戻り（Rework / Unfreeze）2 クラス規約

下流工程（Phase 3〜5）で問題が発覚し、凍結済みの `2_pages/SXX/`（または `3_nets/`・`4_preplace/`）を修正する場合は、変更の重さに応じて **2 クラス** で運用する。いずれの場合も **必ず人間マネージャーの明示的 Unfreeze 宣言と `plan/freeze_ledger.md` への履歴追記を起点** とする。

| リワーク区分 | 該当する変更内容 | 必須検証ゲート | `approval.md` の扱い |
| :--- | :--- | :--- | :--- |
| **Class-A（軽量リワーク）** | 電気的接続・部品・定数が一切変わらない変更（ネット名改名、注記・表記修正のみ） | ① `freeze_ledger.md` へ解凍理由記録<br>② 対象頁 `sheet.json`/`README.md` 修正<br>③ 静的検証＋再描画＋PNG 目視＋電気等価性（Netlist 一致）<br>④ *(独立 PDF 監査は電気無変更のため差分確認で省略可)* | 既存承認を残し、末尾へ **`## Rev N 承認（軽量リワーク：〜）`** を人間が追記 |
| **Class-B（本格リワーク）** | 部品・`NT*` の追加／削除、定数変更、結線変更、新規ページ追加、配置・ルール基準変更 | ① `freeze_ledger.md` へ解凍理由記録<br>② 該当工程の **フル検証ループ**（Phase 2 なら静的検証→描画→PNG 目視→**別コンテキスト独立 PDF 監査**→`README.md` 更新）<br>③ 下流工程の `[STALE]` 全量再統合・再検証 | 既存承認を残し、末尾へ **`## Rev N 承認（本格リワーク：〜）`** を人間が追記 |

---

## R9. 工程横断の鮮度管理（SHA-256 Hash Lock / Staleness Detection）

- **MUST（依存ハッシュ埋め込み）**: 下流の主要正本成果物（`3_nets/net_inventory.json`, `3_nets/net_rules.json`, `3_nets/integrated/project_ref.json`, `4_preplace/preplace_plan.json`, `4_preplace/preplace_report.json`, `5_route/pcb_rules_verification.json`）には、生成元となった全 `2_pages/S*/sheet.json` の **`source_sheets_sha256`（ページ別 SHA-256 マップ）** を必ず自動記録する。
- **MUST（`[STALE]` 自動検知と凍結禁止）**: 各工程の検証スクリプトおよび独立監査で実ディスク上の `2_pages/S*/sheet.json` ハッシュを再計算して突合し、1 ファイルでも不一致があれば **`[STALE]`** として即座にアンドン停止する。`[STALE]` 状態のまま下流工程を `Frozen` にすることは厳禁。

---

## R10. `approval.md` 不変追記 ＆ 一元凍結台帳（`freeze_ledger.md`）規約

- **MUST（人間専権）**: すべての `approval.md`（`2_pages/SXX/approval.md`, `3_nets/approval.md`, `4_preplace/approval.md`, `5_route/approval.md`）は **人間マネージャーのみが作成・追記** する。AI が作成・編集・削除してはならない。
- **MUST（不変追記）**: リワーク再承認時は過去の承認記録を削除・上書きせず、末尾へ `## Rev N 承認` として追記する。
- **MUST（一元台帳）**: 各プロジェクトの `plan/freeze_ledger.md` に、全ページ・全 Phase の状態遷移、承認日・版数、および全 Unfreeze / 構造移行 / クローズ履歴を一元集約する。
