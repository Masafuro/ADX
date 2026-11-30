<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# PBP Development Rules（現場ルール正本 / SSOT）

- **適用対象**: `hardware/SANDBOX/ADX/CORE-U_v2/` における全 PBP（Page-by-Page Development）工程・全 AI スレッド・独立監査役
- **上位仕様・哲学**: [pbp_development_spec.md](pbp_development_spec.md)
- **進捗・凍結台帳**: [freeze_ledger.md](freeze_ledger.md)
- **EasyEDA 安全規約**: [agent_rules.md](../../../../../agent/easyeda/agent_rules.md)

> [!IMPORTANT]
> **新スレッド（設計・監査いずれのロール）も、作業開始前に必ず本ルールを通読し厳守すること。ルール内で解けない、または違反せざるを得ない状況になったら即座に停止（アンドン）する。**

---

## R1. 最上位原則：アンドン即停止
- **MUST（アンドン即停止）**: 同一エラーでリトライが 2〜3 回続く、回路修正パッチが 2 周目に入る、前提崩れや構造的違和感を感じた瞬間に作業を即座に停止し、**①観測事実・②違和感の正体・③選択肢**の 3 点を人間マネージャーへ報告して合意してから進む。

---

## R2. ページ分割 ＆ 部品 DB 規約（3M Parent）
- **MUST（3M Parent 定義）**: `Our Basic Parts DB`（[parts.sqlite](../../CORE-U/parts_db/parts.sqlite) の `part_pins`）において `max(sch_pin_count, pcb_pad_count) >= 3` の部品をすべて **親（Parent）** とする。
- **MUST（1 親インスタンス ＝ 1 Page）**: 1 ページに配置できる親部品は **1 インスタンスのみ**。同居できるのはその親に直接付随する **2 端子部品（ピン数 == 2）のみ**。
- **MUST NOT（記憶直書き禁止）**: LCSC 番号・EasyEDA UUID・ピン番号・定格を記憶で直書きしない。必ず `parts.sqlite` と原本メーカー PDF を起点とする。
- **MUST（純 2 端子ブロックの帰属）**: 分圧器・入力 TVS 等の純 2 端子ブロックは最も密接な親ページへ帰属させ、帰属先を明記する。

---

## R3. ロール境界（MUST / MUST NOT）

| ロール | MUST（必須責務） | MUST NOT（禁止事項） |
| :--- | :--- | :--- |
| **人間マネージャー** | 探索空間の確定、検収、**`approval.md` の作成（凍結）**、解凍宣言、アンドン判断 | 生煮えのまま凍結すること |
| **設計・実装 AI** | DB 起点での 1 ページ設計、静的検証、EasyEDA 描画、`README.md` 作成、検収パッケージ提出 | 仕様の無断変更、凍結済ページの編集、**`approval.md` の作成・改変** |
| **独立監査 AI（別コンテキスト）** | 設計経緯を持たず、**原本メーカー PDF × 実出力ネットリスト**のみから欠陥を叩き `audit.md` を出力 | 自ら回路を修正すること（合否と事実根拠のみ報告） |

---

## R4. ページ成果物フォルダ規約（1 Page = 1 Folder）
すべてのページ成果物は `pages/<PageName>/`（例：`pages/S01_EFUSE_TPS259470/`）配下に集約する：

```text
pages/<PageName>/
├── README.md           # ページ設計説明書（全体位置づけ・相互作用・全ピン動作・BOM根拠・申し送り）
├── sheet.json          # 宣言的シート定義（凍結対象 SSOT）
├── schematic.png       # DRC 実行前のクリーン回路図 PNG
├── bom.csv             # EasyEDA 出力 BOM
├── netlist.json        # EasyEDA 出力ネットリスト
├── netlist_verify.json # SSOT ネットリスト突合結果
├── drc.json            # SCH DRC レポート（strictPass = true）
├── placed_pins.json    # EasyEDA 実測ピン座標ログ
├── audit.md            # 別コンテキスト独立 PDF 監査レポート
└── approval.md         # 人間マネージャー承認書（人間のみ作成可＝凍結証跡）
```

---

## R5. 回路図作図・表示・EasyEDA 実戦規約（`S01` 実証済）
1. **オフライン静的検証 0 エラー（MUST）**: EasyEDA 操作前に必ず `scripts/check_sheets_static.py` を通し、**3M Parent 適合・斜め線 0・ショート 0・未分割 T 字 0・切断 0** を確認する。
2. **座標グリッド ＆ 表題欄回避（MUST）**: 全部品・ワイヤ頂点・NetFlag・NetPort 座標は必ず **5 / 10 グリッド**に揃え（`NETOBJECTONGRID` 防止）、EasyEDA A4 表題欄を避けて **`Y >= 225`** に配置する。
3. **文字サイズの完全統一（MUST）**: ページ上部のタイトル／サブタイトル（例外許容）を除き、部品属性・NetFlag・NetPort・Wire ネットラベル・注記のすべてを **`fontSize = 8`** に統一する（A4 シート枠・表題欄属性は触らない）。
4. **部品表示＝パターン 2（転記なし・EasyEDA ネイティブ属性チェック ON）（MUST）**:
   - DB からの手動転記は禁止。EasyEDA 部品固有属性の `valueVisible = true, keyVisible = false` を ON にする。
   - **全品共通表示**: `Designator`、`Name`、ネイティブ耐圧（`Voltage Rating` / `Voltage-Supply(Max)` / `Voltage - Supply` / `Single Supply` / `Drain to Source Voltage` / `Reverse Stand-Off Voltage (Vrwm)` / `Zener Voltage(Nom)` / `Voltage - DC Reverse(Vr)`）、ネイティブ耐熱／温度特性（`Operating Temperature` / `Operating temperature` / `Operating Junction Temperature Range` / `Temperature Coefficient`）、`Supplier Part`、`JLCPCB Part Class`。
   - **抵抗のみ追加表示**: `Tolerance`（例：`±1%`）。
   - **価格・在庫**: 回路図へ転記せず、検収パッケージのミニ BOM 表で提示する。
5. **意図的 NC ピンのネイティブ N.C. フラグ付与（MUST）**:
   - 全意図的 NC ピンは `sheet.json` の `intentional_nc` に理由を記載し、`eda.sch_PrimitivePin.modify(pinId, { x: pin.x, y: pin.y, noConnected: true })` で緑色 `×` を付与する。
   - **厳守**: EasyEDA 内部 Y 符号反転バグ回避のため、**必ず実測 `x, y` を同時に渡すこと**。
6. **真の SCH DRC 完全 0 ＆ ネットリスト一致（MUST）**:
   - `drc.json` で **`strictPass = true`（エラー 0・警告 0・浮きピン 0）**、かつ `netlist_verify.json` で **SSOT 100% 一致（エラー 0）** を必須とする。
7. **PNG 目視確認 ＆ セッション隔離（MUST）**:
   - PNG は必ず `sch_Drc.check()` 実行**前**に出力し、画像を目視確認して文字重なり・枠外はみ出し 0 を確認する。
   - 操作対象は隔離ローカル `.eprj3`（`Sandbox_ADX_CORE_U_v2`）のみ。既存 `origin: "user"` セッションには一切触れず、自作 CLI セッションは `finally{}` で必ず `session.close(destroy: true)` する。

---

## R6. 1 ページ凍結サイクル ＆ 検収ゲート
1. **状態遷移（MUST）**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen` の順を飛ばさない。
2. **独立 PDF 監査（MUST）**: `Rendered` 後、設計コンテキストを持たない別サブエージェントに原本メーカー PDF と実出力 `netlist.json` / `bom.csv` / `drc.json` を渡して敵対的監査を実施し、`audit.md` を保存する。
3. **ページ設計説明書（MUST）**: 監査 PASS 後、`pages/<PageName>/README.md` に「①全体位置づけ・3 Mode 挙動、②MCU・他ページ相互作用（NetPort 契約）、③親部品全ピンの役割・根拠、④ページ内パーツ一覧（JLCPCB/PDF リンク付）、⑤他ページ・将来 PCB への申し送り」を記述する。
4. **検収パッケージ提出（MUST）**: チャット 1 投稿に収まる 6 要素（①基本情報・NetPort、②PNG リンク、③`README.md` リンク、④JLCPCB/PDF リンク付きミニ BOM 表、⑤独立監査サマリー、⑥確認ポイント）を人間マネージャーへ提示する。
5. **凍結の成立条件（MUST）**: 人間マネージャーが自ら `pages/<PageName>/approval.md` を作成・署名したことを確認して初めて、`freeze_ledger.md`・`sheet.json`・`README.md` を **`Frozen`** へ更新する。
6. **解凍（Unfreeze）手順（MUST）**: `Frozen` 済ページを修正するには、人間による明示的な解凍宣言（日付・理由）と `freeze_ledger.md` への履歴追記を経て `Draft` へ戻すこと。無断改変・暗黙パッチは厳禁。

---

## R7. ページ横断整合 ＆ 最終 BOM 確定ゲート
1. **過渡難所の事前凍結（MUST）**: 複数親にまたがる過渡状態機械（`USB-COM` 給電・挿抜・隔離等）は、個別ページ作図に入る前に「セットベース比較 ＋ 過渡 4 モード事前解析」でアーキテクチャを凍結する。
2. **全体結合検証（MUST）**: 全ページ凍結後、①自動生成トップブロック図、②全ページ統合ビルド（統合 SCH DRC `strictPass = true` ＋ 統合ネットリスト 100% 一致）、③別コンテキストのクロスページ監査 PASS をすべて完了する。
3. **最終 BOM 3 点完全突合（MUST）**: ① EasyEDA 出力 BOM × ② 全凍結 `sheet.json` 集計 × ③ `parts.sqlite` 最新ライブ在庫/価格 の 3 者が 1 品番・1 数量のズレもなく完全一致することを確認して最終 BOM 確定とする。
