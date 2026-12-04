<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `VERSO-4` 開発中間記録（G0 → G5 入口）および ANDON 開発のフラクタル構造・配線ルール棚に関する研究メモ

- **作成日**: 2026-12-04
- **対象プロジェクト**: `VERSO-4`（[hardware/SANDBOX/SPECIAL/VERSO-4/](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/)）
- **参照標準**:
  - [ANDON_DEVELOPMENT_FOUNDATION.md](../ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）
- **ステータス**: **意図的一時停止（研究フェーズ移行）** — `G0〜G4` 凍結済、`G5 Batch 1` にてアンドン停止。局所修正は行わず、大規模高密度基板に向けた ANDON 開発構造そのものの研究へ一旦切り替えた時点の記録。

---

## 1. 今回の試行の位置づけと規模感

`VERSO-4` は、画面なし・ボタンなし・バッテリーなし・Android USB-C OTG 給電・2.5 kV ガルバニック絶縁の 4 機能ポケット計測器（35 MSPS 2ch オシロスコープ ＋ 24-bit DMM / 4A デュアルシャント電流計 ＋ 8ch ロジックアナライザ ＋ 125 MSPS 1ch AWG）を、**RP2354B（QFN-80・`0.400 mm` ピッチ）** を核に 1 枚の 4 層基板へ統合する大規模混載案件である。

先行実証機 `CORE-U_v3` と比較すると、**ANDON 開発 v0.5 にとって初の約 4 倍規模・超高密度ストレステスト**となった。

| 指標 | 先行実証機 `CORE-U_v3` | 今回 `VERSO-4` | 倍率・特記事項 |
| :--- | :---: | :---: | :--- |
| 親回路図ページ数（3M Parent） | 12 頁 | **44 頁**（`S01..S44`） | **約 3.7 倍** |
| 総実装フットプリント数 | 約 74 点 | **288 点**（実部品 `278` ＋ `NT*`/`K_NT*` `10`） | **約 3.9 倍** |
| 総パッド数 / 総ネット数 | — | **991 パッド / 216 ネット**（非 GND `214`） | 6 差動ペア・16 NetClass |
| 層数・外形 | 2 層 | **4 層**（`92.0 × 100.0 mm`・片面 PCBA） | 5.0 mm 絶縁バリア・L2 連続 GND |
| 最細ピッチパッケージ | 中ピッチ中心 | **QFN-80 `0.400 mm` ピッチ**（`U1101` RP2354B） | 物理制約の最難関 |

---

## 2. 実施内容と到達点（Gate 別実績：どこまでできたか）

詳細履歴は凍結台帳 [plan/freeze_ledger.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/plan/freeze_ledger.md) を参照。

| Gate | 状態 | 凍結日時 / 承認 | 実施内容と達成した定量成果 | 主なアンドン停止・上流捕捉の実績 |
| :-: | :-: | :-: | :--- | :--- |
| **G0** | **`Frozen`** | `2026-12-04 17:40`<br>`masafuro` | 製品仕様定義、閉世界化された部品棚 `parts.sqlite`＋一次メーカー PDF 整備、EasyEDA Pro MCP プリフライト疎通確認（[0_concept/approval.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/0_concept/approval.md)）。 | 初期 RED 7 デバイス・主要 22 部品の一次 PDF／LCSC 在庫整合を事前解決。 |
| **G1** | **`Frozen`**<br>(`v1.1`+`v1.2`) | `2026-12-04 18:29`<br>`masafuro` | 3M Parent 全 44 頁マニフェスト、`v1.3` 記名規約（`[<Tag>_]<Prefix><PP><EE>`）、NetPort 契約、`ADX Reducer Pad`（`N_NT*` / `K_NT*` 計 10 点）設計（[1_architecture/approval.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/1_architecture/approval.md)）。 | G2 入口の EasyEDA 実測プローブでマルチパート欠落（`OPA2365` 3/8, `LMH6643` 5/8）を検知し G1 解凍 → 単一シンボル品へ差替・44 頁再編（`v1.1`）。 |
| **G2** | **`Frozen`** | `2026-12-04 21:46`<br>`masafuro` | **ANDON v0.5 新設 `Schematic Ranking`（`#01..#44`・Tier S/A/B/C）** に従い、上位 Tier から原本 PDF 検疫 → 静的検証 → 44 頁個別 EasyEDA 描画 → **44/44 頁 Read-Only 独立 PDF 監査 `PASS (FAIL: 0)`** を完走（[2_pages/approval.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/2_pages/approval.md)）。実部品 `278`＋`NT*` `10`、`nt_leak = 0`。 | Tier S/A/B の原本 PDF 精査＆独立監査で致命傷を多数捕捉（`F0505S` 極性矛盾、`AO3400A` 負電流リーク、`MS9280` 基準電位、`LMH6643` CMVR 超過、`LP5907` `COUT` 超過、`SY6280` `ILIM` 下限違反、`C282071`/`GAQY212GS` 耐圧超過等）。すべて G2 内で是正・再監査 `FAIL: 0`。 |
| **G3** | **`Frozen`** | `2026-12-04 22:47`<br>`masafuro` | 44 頁統合回路図プロジェクト `Sandbox_VERSO4_INTEGRATED_87021` 構築（44/44 R9 `[FRESH]`、統合 SCH DRC `strictPass=true`）、216 ネット・16 NetClass・6 差動ペア注入、単ピンパッド幅監査 `969/969 PASS`（`Constraint Region = 0`）、BFS 絶縁証明、3-Way BOM 整合（278 点 / 67 LCSC、`NT*` 漏洩 0）、独立横断監査 [3_nets/cross_page_audit.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/3_nets/cross_page_audit.md) **`PASS WITH NOTES (FAIL: 0, NOTE: 3)`**（[3_nets/approval.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/3_nets/approval.md)）。 | 実 PCB Live Pad DRC にて USB-C シェル離隔違反 2 件を検知 → `CLR_GND_OTG = 0.20 mm` 調整で 0 件化。独立監査で `I_IN_RAW` 誤分類（`FAIL-1`）を検知 → `SHUNT_4A` へ是正・再監査通過。 |
| **G4** | **`Frozen`** | `2026-12-04 23:40`<br>`masafuro` | 4 層スタックアップ有効化（`L1 Top=1`, `L2 Inner1=15`, `L3 Inner2=16`, `L4 Bottom=2`）、外形 `92.0 × 100.0 mm`（JLCPCB 100×100 最安枠・片面 PCBA）、M2.5 NPTH `4/4`、`5.0 mm` ガルバニック絶縁帯＋四隅禁止帯 `5/5 locked`、288/288 無衝突配置（最小 3D 離隔 `0.684 mm`）、`copperTracks=0 / vias=0`、Live 非 Conn DRC `0`（[4_preplace/approval.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/4_preplace/approval.md)）。 | 初期 `82 × 83 mm` 案に対し人間ディレクターより過密の指摘 → 定量測定で `ISO_MEAS` コートヤード占有率 `87.3%` と判明。**案 A（`92 × 100 mm`）** へ拡張し占有率 `58.7%`・`AFE_AWG_ANALOG` MST `-31%` へ改善。 |
| **G5** | **`ANDON STOP`** | *(Batch 1 で停止)* | 同率なし厳密 `Net Ranking`（`#001→#214`・5 バッチ）確定（[5_route/routing_instruction.md](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/5_route/routing_instruction.md)）。3 層 DRC 考慮ルーター [scripts/verso4_router.py](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/scripts/verso4_router.py) を構築し、`Batch 1 (B1_CRITICAL: #001..#040)` を 40/40 試行配線（`L2=0`、`398` トラック、`25` ビア）。 | 実機 DRC で `13` 件の非 Conn 違反が発覚。全 288 部品・991 パッド幾何解析により **`U1101`（`0.400 mm` ピッチ）と G3 ルール（`0.500 / 0.450 mm` 要件）の幾何学的不能（6 ペア）** を特定し、**アンドン即停止**。 |
| **G6–G10** | `Open` | — | 未着手（一時停止）。 | — |

### 2.1 一時停止時点のプロジェクト・PCB の正確な状態（復帰ポイント記録）
- **凍結済み成果物（クリーン）**: `0_concept/`, `1_architecture/`, `2_pages/S01..S44/`, `3_nets/`, `4_preplace/` はすべて整合・承認済み。
- **EasyEDA Pro 統合プロジェクト（`Sandbox_VERSO4_INTEGRATED_87021`）**:
  - `projectUuid`: `e5c8c265fbdb4aab8196ca2b6d683cf2f2b5d1f0dda0a0642feb01595f47b175`
  - `schUuid`: `87892bc8e854a07a` / `pcbUuid`: `c6fee9687e67772e`
  - 現在の PCB 盤面には、G4 凍結配置（`92.0 × 100.0 mm` 4 層・288 部品）の上に、**G5 Batch 1 の試行配線（`398` トラック、`25` ビア、`L2=0`）が載ったまま停止**している（[5_route/routes_state.json](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/5_route/routes_state.json), [5_route/pcb_drc_report.json](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/5_route/pcb_drc_report.json)）。
  - G4 クリーン状態へ戻す場合は [scripts/apply_preplace.mjs](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/scripts/apply_preplace.mjs) または全トラック/ビア消去でいつでも復元可能。

---

## 3. 実証された強み（4 倍規模でも壊れなかった仕組み）

1. **G0〜G2（部品棚 ＋ `Schematic Ranking` ＋ 3M Parent 1 頁 ＋ 独立 PDF 監査）の極めて高い耐スケール性**
   - 288 部品・44 頁・4 機能混載・2.5 kV 絶縁という大規模高難度回路でも、1 頁（1 親部品＋周辺受動部品）の閉空間と独立 PDF 監査が破綻せず、全 44 頁 `FAIL: 0` を達成できた。
   - 特に今回新設した **`Schematic Ranking`（Tier S 先行検疫）** は、電源極性矛盾・負電流リーク・ADC 基準電位整合といった致命傷を下流作図の手戻りゼロで摘出する上で絶大な効果を発揮した。
2. **意味的記名規約 `v1.3`（`N_` / `K_` + `<PP><EE>`）と `ADX Reducer Pad`**
   - 288 部品規模でも、部品名だけで「所属頁・直近/ケルビン制約」が即座に判別でき、人間・AI 双方の認知負荷を劇的に下げた。
   - `NT*` / `K_NT*` 10 点の BOM 非混入（`nt_leak = 0`）も 44 頁規模で 100% 維持できた。
3. **「止まってよい（アンドン即停止）」による品質担保**
   - AI 特有の「無理やり辻褄を合わせて通してしまうバイアス」を排し、物理的矛盾や違和感を隠さず構造問題として表出できた。

---

## 4. 露呈した構造的課題（なぜ G5 まで引きずったのか）

### 4.1 直接事象の記録
1. **G5 Batch 1 アンドン停止：`U1101`（`RP2354B` QFN-80 `0.400 mm` ピッチ）と G3 ルールの幾何学的不能**
   - `U1101` の隣接ピンピッチは `0.400 mm`（パッド幅 `0.221 mm`、素のパッド間隙 `0.179 mm`）。
   - 隣接 2 ピンから配線を引き出すには $w_1/2 + w_2/2 + \max(\text{clr}_1, \text{clr}_2) \le \text{pitch}_{\text{adj}}$ が必須だが、G3 で定義した `CLR_XTAL_12M = 0.30 mm`（必要ピッチ `0.500 mm`）および `CLR_USB_DIFF_90R = 0.25 mm`（必要ピッチ `0.450 mm`）が物理ピッチ `0.400 mm` を超過していた。
   - 全 288 部品・991 パッドを全数走査した結果、矛盾していたのは **`U1101` 上の 6 隣接ピンペア**（`P29-P30`, `P30-P31`, `P31-P32`, `P65-P66`, `P66-P67`, `P67-P68`）のみであった（他 287 部品・`U1101` 残 76 ピンはすべて `<= 0.400 mm` で成立）。
   - なお、本件は太線幹線と細線ピンの接続問題ではなく（`XTAL`・`MCU_USB` は端から端まで `0.20〜0.22 mm` の細線）、`Reducer Pad (NT*)` 不足によるものではない。
2. **G4 初期案（`82 × 83 mm`）の空間過密（人間ディレクターによる救出）**
   - 部品間非干渉・禁止帯非侵入・未配線 Live DRC `0` を満たしていたにもかかわらず、`ISO_MEAS` 領域がコートヤード占有率 `87.3%` と過密で、配線・ビア展開が破綻寸前だった。AI は局所制約の達成で満足してしまい、全体の息苦しさを自発検知できなかった。

### 4.2 なぜ上流（G3・G4）を素通りしてしまったのか — 4 つの盲点と根本構造
1. **G3 機械監査が「1 次元（単ピン幅）」止まりだった**: [scripts/generate_pad_width_audit.py](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/scripts/generate_pad_width_audit.py) は `pad_width >= min_width` のみを検査し、2 次元の隣接ピンピッチ×離隔成立性を検査していなかった。
2. **実フットプリントの 2D パッド座標取得が G4 まで遅れていた**: `parts.sqlite` には単ピン寸法しかなく、実パッド座標（[scripts/inspect_pcb_footprints.mjs](../../../../hardware/SANDBOX/SPECIAL/VERSO-4/scripts/inspect_pcb_footprints.mjs) → `footprint_metrics.json`）を G3 ではなく G4 で初めて取得していた。
3. **未配線 Live DRC の「偽の安心感」**: 未配線状態ではパッド間隙 `0.179 mm >= 0.15 mm` で DRC `0` となるため、「1 µm でも線を引いた瞬間に詰むルール」を EDA が警告してくれない。
4. **最も本質的な原因 — G3 以降で「フラクタル構造」が途切れていた**:
   - **G2（回路図）** は「1 親部品＝1 頁（1〜21 部品・中央値 6 部品）」という自己相似な閉空間（フラクタル構造）を持っていたため、4 倍規模でも 1 単位あたりの認知負荷・検証ループが肥大化しなかった。
   - **G3〜G5（ネット・配置・配線）** に入った途端、その階層構造が溶けて **「288 部品・216 ネットのフラットな 1 個の巨大な塊」** に戻ってしまった。`CORE-U`（74 部品）では 1 塊でも耐えられたが、4 倍規模の `VERSO-4` で破綻が顕在化した。
   - また G5 でも、214 ネットという規模への焦りから Batch 1 に 40 本を束ねてしまい、本来の 3〜5 本極小バッチによる軽快なマイクロ・アンドンより発覚が重たくなった。

### 4.3 副次的に得られた EasyEDA Pro ツール境界の知見
- **貫通ビア API の引数仕様**: `eda.pcb_PrimitiveVia.create` に第 6 引数（`1` 等）を渡すと非貫通ビア扱いとなり接続が切れる。標準貫通ビア（`"viaType": "NORMAL"`）は **5 引数** `(net, x_mil, y_mil, drill_mil, od_mil)` が正解。
- **同一セッション内ラッツネスト更新の癖**: すでに開いている PCB に対して `openDocument` を呼んでも新規ビアに対するインメモリラッツネストキャッシュが更新されない挙動があり、接続確定検証にはドキュメント再オープンまたは別セッション検証が必要。

---

## 5. 次期研究テーマ（ANDON 開発の再整備に向けた仮説と調査データ）

今回の議論を通じて、**「事故が起きるたびに後追いで検査規則を足して統制する（規則肥大）」のではなく、ANDON 開発の骨格そのものを以下の 2 軸で再設計する**方向性が浮上した。

### 5.1 研究軸①：配線選定棚（Rule Shelf）の閉世界化
- G0〜G2 が安定した最大要因は「事前に閉世界検証された**部品棚（Parts Shelf）**」の存在にあった。
- 一方、G3 の配線ルール（NetClass）は毎回プロジェクトごとにその場で作曲していたため、電気的理想とパッケージ物理限界・製造スタックアップ（例：JLCPCB 4 層 90 Ω）の矛盾が紛れ込んだ。
- 部品棚と対になる形で、**「適用パッケージ最小ピッチ・標準線幅・離隔・差動ギャップ・インピーダンス・Reducer Pad 要否」が事前に幾何検証済みの『配線ルール棚（Rule Shelf）』** を G0/G1 基盤として固定化できれば、G3 は「ルールを発明する場」から「棚から選んで整合検証する場」へ転換できる可能性がある。

### 5.2 研究軸②：ANDON 開発のフラクタル構造化（ミクロ頁セル → メゾ機能ブロック → マクロ統合ボード）
- G2 で実証された「小さな閉空間での自己相似ループ」を、そのまま物理空間（配置・ピン脱出・局所配線・実 DRC）まで貫通させる構想：
  1. **ミクロ（頁／親部品セル）**: 1 親部品＋直近 `N_` 部品＋ピン脱出（ファンアウト）＋ローカル DRC を小さな仮 PCB として完結させ、**実寸セル外形（`W × H mm`）と脱出成立性**を確定する。
  2. **メゾ（機能ブロック／Zone）**: 密結合する頁群（例：`S11 MCU`＋`S12 12MHz 水晶`、AFE CH1、電源アイソレーション等）をブロック仮 PCB として内部配線・外形確定する。
  3. **マクロ（統合ボード）**: 中身と出口が保証されたブロック群のフロアプランニングと、ブロック間幹線配線だけに集中する。
- この構造が成立すれば、**「2D ピッチ監査規則」や「占有率 65% 規則」といった後付け統制を増やさなくても、最小セル 1 個の DRC と実寸ブロックの並べ合わせだけで、ピッチ矛盾もボード過密も自然に露呈する**。

### 5.3 現環境（`VERSO-4` ＆ EasyEDA Pro）の Read-Only 実現性調査データ
上記仮説の実現性を確認するため、現状の `2_pages/` および EasyEDA Pro API を Read-Only 調査した結果、極めて有望な事実が確認された。

1. **全 44 頁がすでに個別プロジェクト＋`PCB1` を保有済み**:
   - `2_pages/S01..S44/project_ref.json` の **44 / 44 頁すべて** が独立した `.eprj3` プロジェクトを持ち、かつ `Board1 = { Schematic1, PCB1(pcbUuid) }` がすでに生成されている（現状は `importChanges()` 未実行のため空状態）。
2. **`VERSO-4` の粒度とネット局所性の実測値**:
   - 1 頁あたりの部品数：最小 `1` ／ **中央値 `6` 部品** ／ 最大 `21` 部品（`S11_MCU_RP2354B`）。
   - 全 `216` ネット中、**`92` 本（`42.6%`）が 1 頁内で完結**、17 機能ブロック（Zone）単位では **`111` 本（`51.4%`）がブロック内完結**となり、ブロック間を跨ぐ信号ネットは **`97` 本**（＋電源/GND `8` 本）まで圧縮される。
   - 一方で `1〜2` 部品の極小頁（`S35`, `S38`, `S02`, `S13`, `S24`）や密結合ペア（`S11+S12`）も存在するため、「頁単体」と「機能ブロック」の 2 階層整理が重要になる。
3. **EasyEDA Pro ネイティブ API の対応状況**:
   - 仮 PCB 同期・脱出・DRC：`eda.pcb_Document.importChanges()`, `eda.pcb_Document.fanout()`, `eda.pcb_Drc.overwriteCurrentRuleConfiguration()` / `checkDetailed()`
   - ネイティブ再利用ブロック（Common Building Block）：`eda.lib_Cbb`（`create`, `get`, `copy`, `openProjectInEditor`）および `sch_PrimitiveComponent.createCbbSymbol` / `placeCbbSchematicPage` が実在。
   - 代替案（軽量ソフトブロック）：各仮 PCB から親部品 `(0,0)` 基準の相対座標 `(dx, dy, rot)`・内部配線/ビア・実寸バウンディングボックスを JSON 抽出し、統合 PCB へ剛体ブロック転写（同型ブロックの CH1→CH2 複製含む）する方式も既存パイプラインと即融合可能。

---

## 6. 今後のリサーチクエスチョン（次ステップに向けた論点）

1. **配線ルール棚（Rule Shelf）の設計単位**: パッケージピッチ階層（例：`>= 0.80 mm` / `0.50–0.65 mm` / `0.40 mm` QFN）× 電気種別（電源・差動・高速デジタル・高圧・微弱アナログ・クロック）× 基板層数/製造仕様（2 層 / 4 層 JLCPCB）を、どの程度の最小カタログに閉じると汎用性と簡潔さが両立するか？
2. **フラクタル階層の適切な区切り**: 「頁（3M Parent）」「機能ブロック（Zone）」「統合ボード」の 3 階層において、**どこで仮 PCB を作り、どこまで配線（脱出のみ／ブロック内完結）を凍結して上位へ渡すか？**
3. **EasyEDA Pro での実装方式比較**: ネイティブ `lib_Cbb` を使うべきか、それとも「個別プロジェクトの仮 PCB ＋ 相対座標 JSON ソフトブロック転写」の方が `v1.3` 記名規約・3-Way BOM・`NT*` 同期との整合性が高いか？
4. **ANDON Gate 体系（G0〜G10）の再構成**: フラクタル構造を採り入れたとき、現行の直列 Gate（G2 回路 → G3 ネット → G4 配置 → G5 配線）をどのように自己相似なループへ再編するか？
5. **`VERSO-4` 本体の扱い**: 研究成果を新 ANDON 体系（v0.6 / v1.0）へ落とし込んだうえで、`VERSO-4` で部分実証（例：`S11+S12` セル仮 PCB や機能ブロック試作）を行うか、あるいは現行 `VERSO-4` の完走と切り分けて進めるか？
