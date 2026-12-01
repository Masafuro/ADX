<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# PBP Development Rules v2.0（現場ルール正本 / SSOT）

- **版数**: **v2.0**（2026-11-30 承認：`masafuro` — Phase 2 完了＆感想戦を経て、ナンバリング工程構造・Phase 3 ネットレビュー＆配線ルール自動注入・Rework 2 クラス制・ハッシュ鮮度管理を正式導入）
- **適用対象**: `hardware/SANDBOX/ADX/CORE-U_v2/` における全 PBP（Page-by-Page Development）工程・全 AI スレッド・独立監査役
- **上位仕様・哲学**: [pbp_development_spec.md](pbp_development_spec.md)
- **進捗・凍結台帳**: [freeze_ledger.md](freeze_ledger.md)
- **EasyEDA 安全規約**: [agent_rules.md](../../../../../agent/easyeda/agent_rules.md)

> [!IMPORTANT]
> **新スレッド（設計・監査いずれのロール）も、作業開始前に必ず本ルールを通読し厳守すること。ルール内で解けない、または違反せざるを得ない状況になったら即座に停止（アンドン）する。**

---

## R1. 最上位原則：アンドン即停止
- **MUST**: 同一エラーでリトライが 2〜3 回続く、修正パッチが 2 周目に入る、前提崩れ・構造的違和感・統合監査 `FAIL` を検知した瞬間に作業を即座に停止し、**①観測事実・②原因／違和感の正体・③選択肢** の 3 点を人間マネージャーへ報告して合意してから進む。

---

## R2. ナンバリング工程ディレクトリ構造 ＆ 責務分離

### 2.1 標準ディレクトリ構成
「工程データ（ナンバリング）」と「横断管理・キャッシュ（非ナンバリング）」を明確に分離する：

```text
<PROJECT_ROOT>/                   # 例: hardware/SANDBOX/ADX/CORE-U_v2/
├── concept.md                    # プロジェクト原点メモ（Phase 0）
├── plan/                         # 【横断管理】開発規則 (SSOT)・各Phase計画書・一元凍結台帳 (freeze_ledger.md)
├── report/                       # 【横断管理】各Phaseの実施レポート・感想戦
├── scripts/                      # 【横断ツール】静的検証・EasyEDAビルド・ルール注入・鮮度チェック等
├── outputs/                      # 【純キャッシュ】EasyEDA state_*.json・ZIP等（正本成果物は一切置かない）
│
├── 1_architecture/               # Phase 1: 方式検討・過渡難所の事前アーキテクチャ凍結
├── 2_pages/                      # Phase 2: 部品（ノード）層 — 1親部品 = 1フォルダ (S01..S14, 必要時S15..)
├── 3_nets/                       # Phase 3: ネット（エッジ）層 — 全ネット横断レビュー・配線ルールSSOT・統合検証
├── 4_pcb/                        # Phase 4: 物理基板層 — 配置・配線・PCB DRC・DFM検証（次工程）
└── 5_manufacture/                # (予約) Phase 5: 製造出図層 — Gerber / CPL / PCBA指示書
```

### 2.2 既存ディレクトリ移行原則（`pages/ → 2_pages/`, `architecture/ → 1_architecture/`）
- **MUST（承認書不変）**: 既存の凍結済 `approval.md` に記録された旧パス（`pages/SXX_...`）は **歴史的証跡として一切改変しない**。ディレクトリ改名の事実は `plan/freeze_ledger.md` に移行記録として明記する。
- **キャッシュ分離**: `outputs/` には正本・承認成果物を置かず、「削除しても再ビルド可能な一時状態」に限定する。

---

## R3. ロール境界（MUST / MUST NOT）

| ロール | MUST（必須責務） | MUST NOT（禁止事項） |
| :--- | :--- | :--- |
| **人間マネージャー** | 方針決定、各ページ／各ネット群の検収、**`approval.md` の作成・改版追記（凍結）**、解凍（Unfreeze）宣言、アンドン判断 | 生煮えのまま凍結すること |
| **設計・実装 AI** | DB 起点設計、静的検証、EasyEDA 描画＆ルール注入、レビュー資料・`README.md` 作成、鮮度チェック | 仕様の無断変更、凍結成果物の無断編集、**`approval.md` の作成・改変** |
| **独立監査 AI（別コンテキスト）** | 設計経緯を持たず、**原本メーカー PDF × 実出力ネットリスト／ルール** のみから欠陥を叩き監査レポートを出力 | 自ら回路やルールを修正すること（事実と合否判定のみ報告） |

---

## R4. Phase 2（`2_pages/`）部品・ページ設計規約（3M Parent ＆ EasyEDA 実戦規約）

### 4.1 ページ分割 ＆ 部品 DB 規約（3M Parent）
- **MUST（3M Parent 定義）**: `Our Basic Parts DB`（[parts.sqlite](../../CORE-U/parts_db/parts.sqlite) の `part_pins`）において `max(sch_pin_count, pcb_pad_count) >= 3` の部品をすべて **親（Parent）** とする。
- **MUST（1 親インスタンス ＝ 1 Page）**: 1 ページに配置できる親部品は **1 インスタンスのみ**。同居できるのはその親に直接付随する **2 端子部品（ピン数 == 2）のみ**。
- **MUST NOT（記憶直書き禁止）**: LCSC 番号・EasyEDA UUID・ピン番号・定格を記憶で直書きしない。必ず `parts.sqlite` と原本メーカー PDF を起点とし、スキャン／図面 PDF はテキスト抽出に頼らずマルチモーダル直接読取を行う。
- **MUST（純 2 端子ブロックの帰属）**: 分圧器・入力 TVS 等の純 2 端子ブロックは最も密接な親ページへ帰属させ、帰属先を明記する。

### 4.2 ページ成果物フォルダ構成（1 Page = 1 Folder）
```text
2_pages/<PageName>/
├── README.md           # ページ設計説明書（①全体位置づけ・3 Mode挙動、②NetPort契約、③親全ピン根拠、④BOM根拠、⑤申し送り）
├── sheet.json          # 宣言的シート定義（凍結対象 SSOT）
├── schematic.png       # DRC 実行前のクリーン回路図 PNG
├── bom.csv             # EasyEDA 出力 BOM
├── netlist.json        # EasyEDA 出力ネットリスト
├── netlist_verify.json # SSOT ネットリスト突合結果
├── drc.json            # SCH DRC レポート
├── placed_pins.json    # EasyEDA 実測ピン座標ログ
├── audit.md            # 別コンテキスト独立 PDF 監査レポート
└── approval.md         # 人間マネージャー承認書（人間のみ作成・追記可）
```

### 4.3 回路図作図・表示・EasyEDA 実戦規約
1. **オフライン静的検証 0 エラー（MUST）**: EasyEDA 操作前に必ず `scripts/check_sheets_static.py` を通し、**3M Parent 適合・斜め線 0・ショート 0・未分割 T 字 0・切断 0** を確認する。
2. **座標グリッド ＆ 表題欄回避（MUST）**: 全部品・ワイヤ頂点・NetFlag・NetPort 座標は必ず **5 / 10 グリッド** に揃え、EasyEDA A4 表題欄を避けて **`Y >= 225`** に配置する。
3. **2 端子受動部品の縦配置原則（Phase 2 実証則）**: 0603/0805 抵抗・MLCC 等の 2 端子受動部品は、EasyEDA ネイティブ属性の右配線干渉を避けるため **原則縦配置（`rot = 90`）** とする。
4. **文字サイズ統一 ＆ パターン 2 表示（MUST）**: ページ上部タイトルを除き全テキストを **`fontSize = 8`** に統一し、DB からの手動転記を禁止。EasyEDA ネイティブ属性（`Designator`, `Name`, 耐圧, 耐熱／温度特性, `Supplier Part`, `JLCPCB Part Class`、抵抗のみ `Tolerance`）の `valueVisible = true, keyVisible = false` を ON にする。
5. **意図的 NC ピンのネイティブ N.C. フラグ付与（MUST）**: `sheet.json` の `intentional_nc` に理由を記載し、`eda.sch_PrimitivePin.modify(pinId, { x: pin.x, y: pin.y, noConnected: true })`（実測 `x, y` 同時渡し厳守）で緑色 `×` を付与する。
6. **PNG 目視確認・セッション隔離・検収方式（MUST）**: PNG は必ず `sch_Drc.check()` 実行**前**に出力して目視確認し、CLI セッションは `finally{}` で必ず `session.close(destroy: true)` する。人間検収は専用ビューワーを作らず **`schematic.png` ＋ 6 要素検収パッケージ ＋ 対話** で行う。
7. **状態遷移**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`

---

## R5. Phase 3（`3_nets/`）ネットレビュー ＆ 配線ルール注入規約

### 5.1 Phase 3 の目的（Phase 2 との双対性）
全ページをまたぐ **「ネット（エッジ）」** を主語に、回路図全体に対して以下 3 軸を検証・確定する：
1. **命名の一貫性（Naming）**: 全ネット名（グローバル電源・クロスページ NetPort・ページ内ネット）に紛らわしさ・接頭辞不統一・歴史的遺物がないかを点検する。
2. **構造的な漏れ・整合（Completeness）**: 統合 SCH DRC 0・統合ネットリスト 100% 一致・逆流／スニークパス・容量／電流／熱総和に加え、**どの親部品にも属さないボード全体要素（テストポイント・M3 取付穴の電気的扱い・試作デバッグ接点等）の欠落** を点検する。
3. **実行可能配線ルールの定義 ＆ EasyEDA 注入（Executable Net Rules）**:
   - 全ネットを機能グループ別（①電源・GND、②アナログ計測・保護、③USB・UPDI・制御、④ADX-BUS、⑤LED・ローカル等）に人間と対話レビューし、**`3_nets/net_rules.json`**（SSOT）へ確定する。
   - **CAD 自動強制できるルール**（`eda.pcb_Drc` の NetClass・配線幅 min/def/max・ビア径・差動ペア・ネット間クリアランス隔離・領域ルール、および `eda.pcb_Net.setNetColor` 色分け）は、統合 `.eprj3` の PCB 側へ **`importChanges()` 直後にプログラムから自動注入** し、読み戻し検証する。
   - **CAD の DRC だけで表現できない物理制約**（4 線ケルビン内縁接続、TVS のコネクタ入口直近配置、PBT 手はんだ、LED 面取り向き等）は、`net_rules.json` の `topology_and_dfm_constraints` として同一 SSOT 内に構造化記録し、Phase 4 へ引き継ぐ。

### 5.2 `3_nets/` 成果物フォルダ構成
```text
3_nets/
├── net_inventory.json      # 統合ネットリスト由来の全ネット一覧（source_sheets_sha256 埋め込み）
├── net_rules.json          # 全ネットの配線ルール（NetClass/幅/差動/離隔/色）＆物理制約 SSOT
├── net_review.md           # 人間とのネットレビュー記録（命名・漏れ・ルール選定根拠・戻り判断）
├── integrated/             # 統合ビルド正本検証ログ（凍結済 2_pages/ は一切上書きしない）
│   ├── sch_drc_report.json       # 統合 SCH DRC（strictPass = true、0エラー・0警告・0浮遊ピン）
│   ├── sch_netlist_easyeda.json  # 統合 EasyEDA ネットリスト
│   ├── sch_netlist_verify.json   # 全部品・全ネット SSOT 突合結果（errors = 0）
│   ├── pcb_rules_applied.json    # EasyEDA pcb_Drc / pcb_Net へのルール注入＆読み戻し検証ログ
│   ├── sch_bom_easyeda.csv       # 統合 EasyEDA 出力 BOM
│   └── project_ref.json          # 統合 .eprj3 パス・UUID・source_sheets_sha256
├── cross_page_audit.md     # 別コンテキスト横断敵対監査レポート（FAIL = 0 必須）
├── bom_lock.md             # 最終 BOM 3点完全突合＆試作小ロット(5-10枚)／量産(120枚)コスト分析
├── final_bom.csv           # 確定 BOM（EasyEDA × 2_pages × parts.sqlite 100% 一致）
└── approval.md             # Phase 3 人間承認書（人間のみ作成・追記可）
```

### 5.3 Phase 3 状態遷移
```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Integrated: 全頁統合ビルド & 統合DRC strictPass=true & net_inventory生成
    Integrated --> ReworkNeeded: 命名/漏れ/構造欠陥を検出 (Phase 2へ戻る)
    ReworkNeeded --> Integrated: 対象ページUnfreeze→修正→再Frozen→再統合
    Integrated --> NetReviewed: 人間と全ネット対話レビュー完了 & net_rules.json確定
    NetReviewed --> RulesInjected: EasyEDA pcb_Drc/pcb_Netへルール自動注入 & 読戻し検証PASS
    RulesInjected --> Audited: 別コンテキスト横断監査PASS & BOM 3点突合PASS
    Audited --> ReworkNeeded: 横断監査FAIL (即アンドン→前工程へ戻る)
    Audited --> Frozen: 人間マネージャー承認 (3_nets/approval.md)
```

---

## R6. Phase 4（`4_pcb/`）への引き渡しインターフェース（予約枠）
Phase 3 が `Frozen` に到達した時点で、Phase 4 へ以下 3 点を正式バトン渡しする：
1. **統合 EasyEDA Pro プロジェクト（`.eprj3`）**: 全回路図統合済・SCH DRC 0・`importChanges()` 済・**全ネットの配線幅／差動ペア／ネット間離隔／色分けルールが `pcb_Drc` へ注入済**。
2. **構造化物理制約 SSOT（`3_nets/net_rules.json`）**: CAD 自動強制ルール＋トポロジ／DFM 制約チェックリスト。
3. **確定 BOM（`3_nets/final_bom.csv` ＆ `bom_lock.md`）**: 全品番の在庫・原本 PDF・フットプリント・小ロット／量産コスト確認済。

---

## R7. 前工程への戻り（Rework / Unfreeze）2 クラス規約

Phase 3（ネットレビュー）や Phase 4（PCB）で問題が見つかり、凍結済の `2_pages/SXX/` を修正（または新ページ `S15` を追加）する場合は、変更の重さに応じて **2 クラス** で運用する。いずれの場合も **必ず人間マネージャーの明示的 Unfreeze 宣言と `freeze_ledger.md` への履歴追記を起点** とする。

| リワーク区分 | 該当する変更内容 | 必須検証ゲート | `approval.md` の扱い |
| :--- | :--- | :--- | :--- |
| **Class-A（軽量リワーク）** | 電気的接続・部品・定数が一切変わらない変更（例：ネット名改名 `USB_VBUS → USB_POW_VBUS`、注記・表記修正のみ） | ① `freeze_ledger.md` に解凍理由記録<br>② 対象頁 `sheet.json`/`README.md` 修正<br>③ 静的検証＋EasyEDA 再描画＋PNG 目視確認＋Netlist 一致<br>④ *(独立 PDF 監査は電気変更なしのため差分確認のみで省略可)* | 既存承認を残し、末尾へ **`## Rev N 承認（軽量リワーク：〜）`** を人間が追記 |
| **Class-B（本格リワーク）** | 部品追加／削除、抵抗・容量等の定数変更、結線変更、新規ページ追加（例：テストポイント・M3 穴ページ `S15` 追加） | ① `freeze_ledger.md` に解凍理由記録<br>② Phase 2 の **フル PBP ループ**（静的検証→EasyEDA 描画→PNG 目視→**別コンテキスト独立 PDF 監査**→`README.md` 更新） | 既存承認を残し、末尾へ **`## Rev N 承認（本格リワーク：〜）`** を人間が追記 |

---

## R8. Phase 間の鮮度管理（Hash Lock / Staleness Detection）
- **MUST（依存ハッシュ埋め込み）**: `3_nets/` の主要成果物（`net_inventory.json`, `net_rules.json`, `integrated/project_ref.json`）には、生成元となった全 `2_pages/S*/sheet.json` の **`source_sheets_sha256`（ページ別 SHA-256 マップ）** を必ず自動記録する。
- **MUST（Stale 自動検知）**: `scripts/check_sheets_static.py` 等で現在の `2_pages/S*/sheet.json` ハッシュと `3_nets/` の記録ハッシュを突合し、1 ファイルでも不一致があれば **`[STALE]`（前工程変更により要再統合・再検証）** として明確に検知する。`STALE` 状態のまま下流 Phase を `Frozen` にすることは禁止する。

---

## R9. `approval.md` 不変追記 ＆ 一元凍結台帳規約
- `approval.md` は `2_pages/SXX/approval.md`・`3_nets/approval.md`・`4_pcb/approval.md` のいずれも **人間マネージャーのみが作成・追記** する。
- リワーク再承認時は過去の承認記録を削除・上書きせず、`## Rev 2 承認` のように追記形式とする。
- `plan/freeze_ledger.md` に、Phase 2（全ページ）・Phase 3（ネットレビュー＆統合）・Phase 4（PCB）・および全 Unfreeze / 移行履歴を一元集約する。
