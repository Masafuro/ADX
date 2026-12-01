<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB PCB Layout Service 調査レポート（`CORE-U_v3` 外注配線検討）

- **調査日**: 2026-12-01
- **対象プロジェクト**: `ADX CORE-U v3`（`Sandbox_ADX_CORE_U_v3_INTEGRATED` / 2 層 `88.0 × 58.0 mm` / 70 フットプリント・244 パッド / 58 ネット）
- **目的**: Phase 5（`5_route/`）を JLCPCB 公式の **PCB Layout Service**（`design.jlcpcb.com`）へ委託する場合の、納品物・提出要件・料金体系・ワークフロー・制約事項・実務リスクを一次情報ベースで整理し、発注可否および事前確認事項を明確化する。

---

## 1. 調査サマリー（Executive Summary）

| 項目 | 調査結果 | `CORE-U_v3` への評価 |
| :--- | :--- | :--- |
| **主力対応 EDA** | **EasyEDA Pro**（公式推奨・最速・低価格・3D STEP 対応） | ◎ そのままネイティブ一致 |
| **概算費用（244 ピン試算）** | 最低 **\$100**（Design）/ **\$120**（Modify）<br>JLCPCB SMT 併用時：Standard **\$0.46/pin（約 \$112）** / Advanced **\$0.55/pin（約 \$134）**<br>SMT 非併用時：Standard **\$0.64/pin（約 \$156）** / Advanced **\$0.73/pin（約 \$178）** | ◎ プロの実装例取得コストとして高コスパ |
| **標準リードタイム** | 無料見積 ~3 時間 → 配置 1〜2 日 → 配線/DRC 1〜2 日 → 納品 24 時間（**計 3〜5 営業日目安**） | ○ 質疑往復で延長余地あり |
| **検収プロセス** | **2 段階承認制**（① Placement Confirmation → ② Routing Confirmation → 最終納品） | ◎ 途中チェック可能（確認責任は顧客側） |
| **納品物（Deliverables）** | Gerber / CPL / BOM / DXF / 組立図 PDF / **3D STEP**（EasyEDA Pro 専用）/ **EasyEDA 編集可能ソースファイル** | △ **ソースファイル（`.epro`）納品は見積時に必ず明示確認すべき** |
| **サービス境界・リスク** | 回路図修正・電気設計助言・SI/EMI シミュレーションは **対象外**。担当者品質のばらつき（Black Box リスク）あり | ◎ 当方 **Stage 5B 自前監査パイプライン** で完全補完可能 |
| **`NT*` Reducer Pad 適合** | 未橋接なら EasyEDA DRC 0 で通常 2 ピン部品として配線可能だが、BOM 外・マスク閉鎖部品への窓口確認リスクあり | △ **無料見積（~3 時間）時に 4 点事前確認が最善** |

---

## 2. サービス仕様・料金体系・リードタイム

### 2.1 対応 EDA と EasyEDA Pro の優位性
- JLCPCB PCB Layout Service（`design.jlcpcb.com/quote`）は **EasyEDA（Pro / Standard）・KiCad・Altium Designer** をサポートしているが、**EasyEDA Pro が公式主力** として強く推奨されている。
- 他社 EDA（KiCad / Altium）はエンジニア割当調整によりリードタイム延長・割高になりやすい一方、EasyEDA Pro は JLCPCB 製造ルール直結のため最速・最安であり、**3D モデル（STEP 形式）の納品は EasyEDA Pro 案件限定** となっている。

### 2.2 料金体系と `CORE-U_v3` 実測ピン数での試算
料金は **基板上の全パッド数（SMD＋THT の総ピン数）**、基板難易度（Standard / Advanced）、および JLCPCB SMT 実装サービスの利用有無により算出される（最終金額は提出後の手動レビューで確定）。

`CORE-U_v3` 実測総パッド数 = **244 パッド**（実部品 60 点＝224 パッド ＋ `NT*` 10 点＝20 パッド、※ M3 NPTH 穴 4 箇所を含める場合は 248）での試算：

| サービス区分 | 最低注文額 | ピン単価 | `CORE-U_v3`（244 ピン）概算 |
| :--- | :-: | :-: | :-: |
| **With JLCPCB SMT — Standard PCB** | \$100 *(Modify \$120)* | **\$0.46 / pin** | **約 \$112.24** *(Modify 扱いなら \$120〜)* |
| **With JLCPCB SMT — Advanced PCB** *(電源/HDI 等)* | \$100 *(Modify \$120)* | **\$0.55 / pin** | **約 \$134.20** |
| **Without JLCPCB SMT — Standard PCB** | \$100 *(Modify \$120)* | **\$0.64 / pin** | **約 \$156.16** |
| **Without JLCPCB SMT — Advanced PCB** | \$100 *(Modify \$120)* | **\$0.73 / pin** | **約 \$178.12** |

> [!NOTE]
> - JLCPCB のレイアウト部門と製造（PCB / SMT）部門は **別部門** として運用されており、レイアウト納品後に製造・実装注文は別途発注する必要がある。
> - 本基板は `2A` eFuse・USB-C 2 ポート・2 層だが HDI や高圧ではないため Standard 区分になる可能性が高いものの、電源・計測要件により Advanced 扱いまたは Pre-Place 済データの調整として **Modify（最低 \$120〜）** 扱いになるか見積時に確認が必要。

### 2.3 標準リードタイム（公式目安）
1. **無料レビュー ＆ 見積もり**: 約 **3 時間**
2. **部品配置（Component Placement）**: **1〜2 営業日**
3. **配線・等長調整・DRC（Routing & Optimization）**: **1〜2 営業日**
4. **最終ドキュメント作成・納品**: **24 時間以内**
- ※ 仕様変更、不足資料の追加提出、エンジニアとの質疑応答が発生した場合は納期が延長される。

---

## 3. ワークフローと責任分界点

JLCPCB のレイアウト工程は、顧客が途中で品質チェックできる **2 段階確認制** を採っている：

1. **見積・発注（`design.jlcpcb.com/quote`）**
   - 回路図・ソースファイル（`ZIP`/`RAR`）と要件定義書をアップロード → 見積確認・決済。
2. **第 1 関門：部品配置確認（Placement Confirmation）**
   - 配置完了時にメール通知が届き、注文履歴（Order History）から確認可能。
   - **フットプリントおよび配置の妥当性確認は顧客責任（Customer's responsibility）** と明記されている。
   - フィードバック反映後、顧客が **Confirm（承認）** して初めて配線工程へ移行する。
3. **第 2 関門：配線確認（Routing Confirmation）**
   - ファンアウト・差動・等長・DRC 完了後に再度通知。注文履歴から配線結果を確認し、承認後に製造データ一式が納品される。

### 公式に「対象外（Non-Supported）」とされている範囲
- **回路図の設計・修正・電気的な改善提案（コンサルティング）は一切行わない**（設計意図との齟齬防止のため、回路変更はすべて顧客側で実施）。
- **既存 Gerber や基板写真からのリバースエンジニアリング／コピー設計** は不可。
- **電磁界・熱・SI シミュレーション** は含まれない。

---

## 4. 納品物（Deliverables）とソースファイル確認ポイント

公式ガイド・ヘルプ記事に記載されている納品物一式は以下の通り：

| 納品物 | 形式 | 用途・備考 |
| :--- | :--- | :--- |
| **ガーバーファイル（Gerber）** | RS-274X（ZIP） | 生基板製造用 |
| **座標ファイル（CPL / Pick & Place）** | `.xls` / `.csv` | SMT 自動実装用（※ `NT*` 混入時は当方で `verify_reducer_pads.py` クリーニング必須） |
| **部品表（BOM）** | `.xls` / `.xlsx` | 部品調達・SMT 用 |
| **構造図（Mechanical Drawing）** | **DXF** | 筐体干渉・外形確認用 |
| **組立図・製造指示書** | **PDF** | Top/Bottom 実装図・スタックアップ仕様 |
| **3D モデル** | **STEP**（EasyEDA Pro 専用） / OBJ | 3D CAD 筐体確認用 |
| **編集可能 CAD ソースファイル** | **EasyEDA Pro プロジェクト（`.epro` 等）** | 将来の改版・ノウハウ解析用 |

> [!WARNING]
> **ソースファイル納品の事前明示確認が必須**：JLCPCB のページによっては「Source document / source file を含む」と明記されている一方、ヘルプ記事の納品一覧では製造ファイル（Gerber / CPL / BOM / DXF / STEP / PDF）のみが列挙されているケースもある。今回の主目的の 1 つが **「EasyEDA Pro データを受け取ってレビュー・ノウハウ抽出すること」** であるため、**見積フォームおよび事前確認で「Editable EasyEDA Pro project source file (`.epro`) MUST be included in deliverables」を必ず確約させること**。

---

## 5. JLCPCB 側が求める入力資料 ＆ 指示書（Design Requirements）

公式ガイドが指定する提出物と、`CORE-U_v3` で用意できる対応資料の対照表：

| JLCPCB 要求資料 | 必須/任意 | `CORE-U_v3` 側での用意物 |
| :--- | :-: | :--- |
| **回路図 ＆ フットプリント付プロジェクト** | **必須** | `Sandbox_ADX_CORE_U_v3_INTEGRATED.epro`（14 頁 SCH＋全 70 フットプリント＋9 NetClass＋8 個 `8858` 禁止帯＋ロック済 5 アンカー、ZIP 圧縮） |
| **Layout Requirements（設計要求書）** | **必須** | JLCPCB 注文ページの公式テンプレート（`.xlsx`）または明快な英語仕様書（外形・ロック部品・禁止帯・NetClass 緩和禁止・`NT*` 説明・`TOPO-01〜08`・シルク指示） |
| **BOM（部品表）** | 推奨 | [3_nets/final_bom.csv](../3_nets/final_bom.csv)（Excel 変換版：実部品 60 点 / 30 品番、`NT*` 非掲載であることを注記） |
| **特殊部品データシート／図面** | 該当時必須 | `U101 (TPS259470ARPWR)` HotRod 放熱図・`CN301 (C9039)` 外形＆耐熱・`LED501/502 (HVRTB-3433EPX)` Pin 3 面取り注記 |
| **DXF 機械図面** | 該当時必須 | 任意（`.epro` 内に `88.0 × 58.0 mm` 外形・4× M3 NPTH・8 個ロック済 `8858` §3.1 `Prohibited Area` を実装済＋図解 PNG 添付で代替または DXF 併添） |

- **機密保持（NDA）**: 必要な場合は JLCPCB 標準 NDA テンプレートの締結に対応している（オープンソース ADX ハードウェアの場合は標準プライバシー規約で十分）。

---

## 6. 実務リスク・コミュニティ評価と PBP v3.0 での補完策

Reddit（`r/PCB`, `r/ElectricalEngineering`）等の実務エンジニアの評価は、利便性を認めつつも以下の **3 大リスク** を指摘している：

1. **担当者ガチャ（Black Box リスク）**:
   - 割り当てられるレイアウトエンジニアの技量にばらつきがあり、丁寧な設計が返ることもあれば、最小限の工数で押し切られた配線が返ることもある。
2. **DFM チェック主体であり、高度な電気・SI・熱設計レビューは行われない**:
   - 「製造できる（DRC が通る）」品質は担保しやすい一方、2 層基板での **リターンパス分断・HotRod 放熱・4 線ケルビン・アナログ離隔** といった設計意図は、明示的に指示して検収しない限り最適化されないリスクが高い。
3. **ノウハウ蓄積の空洞化リスク**:
   - 丸投げして Gerber をそのまま製造へ流すと設計知見が残らない。

### なぜ `CORE-U_v3`（PBP v3.0）なら上記リスクを構造的に制御できるか
- **事前ガード**: Phase 3/4 で既に **9 NetClass（幅・離隔・ビア `>= 0.30 mm`）**・**ロック済 5 アンカー**・**ロック済 8858 禁止帯 8 領域**・**70 点 Pre-Place** を埋め込み済のため、「丸投げのブラックボックス」ではなく **厳格な制約下の詳細配線委託** として機能させられる。
- **事後ガード（Stage 5B 自前監査）**: 納品された `.epro` に対して、当方で以下を自動実行できるため、担当者ガチャや見落としを機械的に捕捉し、修正要求またはノウハウ抽出へ繋げられる：
  1. **ルール・ロック改ざん自動差分検査**（ロック 5 部品・8858 禁止帯 8 領域・9 NetClass・ビア `>= 0.30 mm`・`NT*` 10 点生存）
  2. **`sync_reducer_pads.mjs`** による全 10 点 `NT*` 橋接銅自動生成 ＆ Live DRC `0` 検証
  3. **`verify_reducer_pads.py`**（7 項目監査 ＆ `NT*` 除外 UTF-8 クリーン CPL 生成）＋ **`verify_pcb_rules.py`** ＋ **Gate 3 独立 Read-Only PCB/DFM 監査（`FAIL: 0`）**

---

## 7. `CORE-U_v3` 発注前の「無料見積（~3 時間）」4 大確認チェックリスト

いきなり決済・本発注へ進むのではなく、まず **無料見積（Free Review & Quote：約 3 時間）** を利用して、以下の 4 点について JLCPCB 側の明確な回答を得るのが最も安全・確実である：

1. **EasyEDA Pro ソースファイル納品確約**:
   - 納品物に編集可能な **EasyEDA Pro プロジェクトファイル（`.epro` / `.eprj3`）** が必ず含まれるか？
2. **`NT101〜NT503`（10 点 ADX Reducer Pad）の受入可否**:
   - BOM 除外・マスク閉鎖・未橋接の 2 ピン Net-Tie として **削除せず・Pin 1=幹線 / Pin 2=支線へ接続し・Pin 1–2 間は開けたまま DRC 0 で納品する** 運用を受け入れられるか？
3. **既存制約（Pre-Place・ロック 5 部品・8858 禁止帯 8 領域・9 NetClass ルール）の厳守可否**:
   - グローバルルール（`POWER_2A min=1.20 mm`、`POWER_LOGIC min=0.40 mm`、全ビア穴径 `>= 0.30 mm`）を一切緩和せず、局所 Region Rule（`U101`/`U301`/`J101_FANOUT`）または Top ベタ銅で処理してもらえるか？
4. **見積区分と最終金額・納期**:
   - Pre-Place 済の `.epro` 提出が **PCB Layout Design（\$100〜）** と **PCB Layout Modify（\$120〜）** のどちら扱いになるか、および Standard / Advanced 判定と総費用・納期。

### そのまま使える英語問い合わせ・見積添付文（ドラフト）

```text
Project: ADX CORE-U v3 (2-layer, 88.0 x 58.0 mm, EasyEDA Pro native project)
Pre-quote confirmation questions:
1. Deliverables: Please confirm that the editable EasyEDA Pro project source file (.epro) will be included in the final deliverables (in addition to Gerber, BOM, CPL, DXF, and STEP).
2. Custom Net-Tie Footprints (NT101–NT503, 10 pcs): These are intentional BOM-excluded, solder-mask/paste-closed 2-pin width-transition Net-Ties already embedded in the project. Please DO NOT delete them, DO NOT replace them with 0-ohm resistors, and DO NOT manually short Pin 1 to Pin 2. Simply connect the wide trunk net to Pin 1 and the thin branch net to Pin 2 and leave the gap open (DRC will remain 0 errors). We will apply the bridging copper automatically after delivery.
3. Locked Constraints: Please confirm you will preserve (a) the 5 locked mechanical components (CN301, J401, J101, LED501, LED502), (b) the 8 locked Multi-Layer Prohibited Areas, and (c) all 9 NetClasses (especially POWER_2A min=1.20mm, POWER_LOGIC min=0.40mm, all via drills >= 0.30mm) without relaxing global DRC rules.
4. Pricing Tier: Since all 70 footprints are pre-placed and DRC rules are pre-configured in the EasyEDA Pro project, will this be quoted under Standard PCB Layout Design (~$0.46/pin with JLCPCB SMT) or Layout Modify?
```

---

## 8. 結論と推奨判断

- **無料見積（~3 時間）で上記 4 点を直接確認する価値は極めて高い**（コストゼロで、`.epro` 返却と `NT*` 受入の可否・正確な金額が確定する）。
- **Go 条件**: ① `.epro` 納品確約、② `NT101..NT503` 未橋接運用 OK、③ ロック部品＆9 NetClass 厳守 OK、④ 費用・納期が納得範囲 → 局所 Region Rule（`U101`/`U301`/`J101_FANOUT`）仕込み＋英語仕様書を添えて正式発注し、返却データを Stage 5B で完全解剖・ノウハウ抽出する。
- **No-Go（アンドン切替）条件**: `.epro` ソース納品不可、または `NT*` 削除・グローバルルール緩和を要求された場合 → 無理に外注せず、そのまま PBP v3.0 本線（人間主導実配線 ＋ AI 伴走）へ切り替える。
