<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Reducer Pad（異径接手 / 論理ネットタイ）開発経緯・実証結果 ＆ 今後の可能性レポート

- **作成日**: `2026-12-01`
- **対象プロジェクト**: `ADX CORE-U v2`（SANDBOX 開発基盤 R&D）
- **意思決定・レビュー**: 人間マネージャー `masafuro` × AI 設計パートナー
- **関連証跡（`lab/` 実証資産）**:
  - 技術検証レポート: [reducer_pad_research_report.md](../lab/reducer_pad_research_report.md)
  - 1 ページ＋PCB＋Gerber 実証サンプル: [reducer_pad_sample1/README.md](../lab/reducer_pad_sample1/README.md)
  - 実機 EasyEDA Pro プロジェクト: `Sandbox_Lab_ReducerPad_Sample1.eprj3`（[project_ref.json](../lab/reducer_pad_sample1/project_ref.json)）
  - 発端となった Phase 3 独立監査レポート: [cross_page_audit.md](../3_nets/cross_page_audit.md)

---

## 1. エグゼクティブサマリ

Phase 3（全 47 ネット横断レビュー ＆ EasyEDA `pcb_Drc` ルール注入）におけるアンドン停止（`AUD-01`）を起点とした深い構造議論の結果、**従来の電子 CAD が長年にわたり放置してきた「電気的導通の同一性（Connectivity）」と「物理的配線ルール（Routing Domain）」の混同問題**に対し、**配管工事の「異径接手（Reducer）」に相当する『Reducer Pad（論理銅箔ネットタイ）』**を考案し、EasyEDA Pro 実機上で完全動作を実証した。

| 実証項目 | 結果 | 証跡 |
| :--- | :---: | :--- |
| **EasyEDA Pro 標準 `Short-Symbol` 検証** | 2 ネットが PCB 上で 1 ネットへ統合（`1 Net = 1 Rule` 不可を確定） | [exp2a_result.json](../lab/exp2a_result.json) |
| **ネイティブ橋接銅（`isBridgingCopper`）発見・実証** | 異ネット銅箔直結で **PCB DRC エラー `0 件`**、第 3 ネット `GND` 接触は **確実に短絡検知** | [exp2b_result.json](../lab/exp2b_result.json) |
| **真の `1 Net = 1 Rule` 強制実証（Sample 1）** | `POWER_2A` を **`min = 1.20 mm`（妥協ゼロ）** に固定しつつ **PCB DRC `0 件`**。違法 `0.20 mm` 仮配線は即座に `TRK_POWER_2A` 違反検知 | [pcb_drc.json](../lab/reducer_pad_sample1/pcb_drc.json) |
| **BOM / コストへの影響** | `addIntoBom: false, addIntoPcb: true` により **BOM 完全除外（部品数 0 増・部品費/Extended 費 `\$0`）** | [bom.csv](../lab/reducer_pad_sample1/bom.csv) |
| **Gerber 製造データ実証（Sample 1）** | `.GTL` に **台形銅箔 3 箇所（`G36*`×3）連続出力**、`.GTS` ソルダーマスク開口 **`16 / 16`（実部品パッドのみ＝Reducer Pad はレジスト完全被覆）** | [gerber_verify.json](../lab/reducer_pad_sample1/gerber_verify.json) |

---

## 2. 開発経緯：Phase 3 アンドンから露呈した「EDA の深い堀」

### 2.1 発端：Phase 3 独立監査でのアンドン（`AUD-01`）と違和感の連鎖
Phase 2 で全 14 頁（59 部品・47 ネット）の回路図を凍結し、Phase 3（`3_nets/`）で EasyEDA Pro の `pcb_Drc` へ 7 つの `NetClass` と配線ルールを実注入したところ、別コンテキストの独立監査エージェント（`Cross-Page System Auditor`）が **`AUD-01`（`FAIL`）** を検出してアンドンが発動した：

1. **微細ピッチパッドとの衝突**：`CLR_ANALOG_SENSE = 0.30 mm` や `CLR_POWER_2A = 0.25 mm` を `Safe Spacing` 行列全体へ適用した結果、`U301`（QFN-20 `0.40 mm` ピッチ）、`U101`（VQFN-10 `0.45 mm`）、`J401`（USB-C 16P `0.50 mm`）の物理パッド間隙間（`0.198 mm`）と衝突。
2. **幹線と支線の混在によるルール妥協**：`VBUS_EFUSE` ネットは **2A 大電流幹線**（`U101.6` → `R201.1`、`1.50 mm` 必須）でありながら、同時に **35µA ケルビン検出支線**（`R201.1` → `U201.4` SC-70-6 狭小パッド、`0.20 mm` 必須）を共有していたため、`POWER_2A` の `minWidth` を **`0.20 mm` まで緩めざるを得ない** 構造的矛盾を抱えていた。

### 2.2 構造の深掘り：「0Ω 抵抗の思考実験」で見えた 2 つの本質
安易な場当たり修正を止め、**「実装制約を一旦忘れて切り替え地点に `0Ω` 抵抗を置いたらネットはどうなるか？」** という思考実験を人間マネージャーと共同で行った結果、一見ひとつの問題に見えていた現象が **性質のまったく異なる 2 つの問題** に分解された：

| 現象の分類 | 正体 | 解法の本質 |
| :--- | :--- | :--- |
| **問題 ①：幹線 ↔ 支線の混在**<br>（例：`VBUS_EFUSE` 2A 幹線 vs `U201.4` ケルビン、`VBUS_PROT` 2A 幹線 vs LDO/LED/分圧） | 電気的には同電位（`A == B`）だが、物理的に異なる電流・線幅・ノイズ要件を持つ枝（`Rule A ≠ Rule B`）が 1 ネットへ押し込められている | **「配管工事の異径接手（Reducer）」**：論理的に 2 ネットを分離し、接手内部のみ短絡を許可することで **`1 Net = 1 Rule`** を CAD DRC レベルで完全成立させる |
| **問題 ②：微細ピッチ部品の足元**<br>（例：`U301` 0.40mm / `U101` 0.45mm / `J401` 0.50mm） | パッケージ自身の足と足の物理隙間が `0.198 mm` しかない（ネットを割っても物理隙間は増えない） | EasyEDA 標準の **13×13 `Safe Spacing` マトリクス分離**（`SMD Pad ↔ SMD Pad`・`Track ↔ SMD Pad` = `0.15 mm`、`Track ↔ Track`・`Copper` = `0.20〜0.35 mm`） |

### 2.3 業界が放置してきた課題へのブレイクスルー
過去数十年の EDA ツールは「電気的導通（Connectivity）」と「物理的配線ルール空間（Routing Domain）」を `Net` という単一の箱に相乗りさせてきた。結果として、現場では **「PCB 職人が手作業で線幅を切り替え、切り替え地点の設計意図は回路図にもネットリストにも残らない」** 状態が常態化していた。

ここで私たちが立てた仮説が **「配管の異径接手（Reducer Pad）」** である：
- 回路図上に BOM 非搭載の専用 2 ピン接手部品（`NT*`）を置き、**太いネット（`Net A`）と細いネット（`Net B`）を明示的に分離**する。
- PCB 上では接手の両側をそれぞれ `1 Net = 1 Rule` で厳格に縛り、接手内部の銅箔だけ **「指定ペアに限り短絡可能」** なルールで繋ぐ。

---

## 3. 技術実証と開発結果（`lab/` 実験 ＆ Sample 1）

本番 `CORE-U_v2` とは完全隔離した `lab/` 環境にて、EasyEDA Pro 実機に対する 4 段階の実証実験を実施した。

### 3.1 技術的ブレイクスルーの発見（`Exp 1` 〜 `Exp 2C`）
1. **標準 `Short-Symbol` の限界を実測確定（`Exp 2A`）**：回路図へ `Short-Symbol` を配置すると PCB インポート時に 2 ネットが 1 ネットへ統合（マージ）されてしまい、`1 Net = 1 Rule` には使えないことを確認。
2. **EasyEDA Pro 隠し公式機能「橋接銅（Bridge Copper）」の発見（`Exp 2A` / 中国語公式ドキュメント）**：`.epcb` 生データを解析した結果、`FILL` プリミティブにネイティブ属性 **`"isBridgingCopper": true, "networkList": ["NET_A", "NET_B"]`** が実装されていることを発見。
3. **ライブ DRC による 3 点完全実証（`Exp 2B`）**：
   - 許可ペア（`["NET_WIDE", "NET_THIN"]`）の銅箔ブリッジ → **DRC エラー `0 件`**
   - 許可外の第 3 ネット（`GND`）が接触 → **`Clearance Error` 2 件を確実に検知（安全弁維持）**
   - 両側の線幅違反（太線側へ細線・細線側へ太線） → **双方とも独立した `Physical Error (Track)` として 100% 検知**
4. **BOM 除外 ＆ `importChanges()` 永続性 ＆ Gerber 検証（`Exp 2C`）**：`addIntoBom: false, addIntoPcb: true` により BOM から完全除外され、`importChanges()` 再実行後も橋接銅設定が消失せず、Gerber `.GTL` へ実体銅箔（`G36*`）が出力されることを確認。

### 3.2 実設計モデル実証サンプル（`lab/reducer_pad_sample1/`）
`CORE-U v2` の実ページ `S08_SENSE_TP181A2`（`R201` `10mΩ` シャント＋`U201` `TP181A2-CR`＋電圧分圧）を題材に、3 個の Reducer Pad（`NT201`・`NT202`・`NT203`）を組み込んだ 1 ページ完結＋PCB 実配線＋Gerber 検証サンプルを制作した。

#### 回路図（`NT201`〜`NT203` による幹線／支線ネットの明示分離）
![Reducer Pad Sample 1 Schematic](../lab/reducer_pad_sample1/schematic.png)

#### PCB 実配線（`1.50 mm` 2A 幹線 → 台形橋接銅 → `0.20 mm` 対称ケルビン支線）
![Reducer Pad Sample 1 PCB](../lab/reducer_pad_sample1/pcb.png)

### 3.3 サンプル制作で得られた「予想外の副次効果」と「実務上の注意点」
- **予想外の大きなメリット（配置・配線品質の劇的向上）**：
  1. **異幅接続が幾何的に極めて滑らか**：太線（`1.50 mm`）を Wide パッドへ当て、細線（`0.20 mm`）を Thin パッドから引き出すだけで、台形銅箔が角ばりや急峻な段差なしに幅変換を吸収する。
  2. **物理トポロジの自動強制**：`NT201`・`NT202` を `R201` シャント直下へ並べて配置した瞬間、**4 端子ケルビン対称引き出しの位置と対称性が配置フェーズでほぼ自動的に確定**した。
- **実務上の注意点（2 点）**：
  1. **`FlyingProbeTesting.json`（Gerber ZIP 同梱）**：検査用ネットリストには両パッドが別ネット名で出力されるため、JLCPCB 発注時は備考欄へ「Reducer Pad (`NT*`) の橋接銅は意図的な銅箔短絡（Net-Tie）」と明記（または標準 Gerber 銅箔ベースのフライングプローブ検査適用）することで CAM 確認（EQ）を回避する必要がある。
  2. **専用シンボル・フットプリントの正式ライブラリ化**：オフライン CLI の制約上、サンプルでは既製 0805 をベースにパッド変換（`pcb_PrimitivePad.modify()`）したため 0805 シルク枠が残った。本格運用時は EasyEDA GUI で **台形シンボル＋台形（または無）シルク・非対称・レジスト非開口の専用デバイス** を一度作成し、`Our Basic Parts DB` へ登録すれば、以降は通常部品と完全に同じ UUID で自動配置できる。

---

## 4. 今後の可能性と ADX 開発基盤ロードマップ（PBP v2.1 構想）

今回の実証により、Reducer Pad は単なる一回の小技ではなく、**AI × 人間協調ハードウェア開発（PBP）の中核をなす汎用設計言語**へと発展する大きな可能性を示している。

### 4.1 標準「呼び径」体系と部品棚（`Our Basic Parts DB`）の拡張
配管規格の「呼び径」と同様、ADX 全ボード群で使う標準線幅ティアを 4〜5 段階に整理し、**3〜5 種類の標準 Reducer Pad のみを棚（`parts.sqlite`）へ常備**する設計が最も美しい：

| 標準ティア | 想定用途 | 代表線幅 | 標準 Reducer Pad 候補（論理部品 / BOM 除外） |
| :---: | :--- | :---: | :--- |
| **`T0`** | 細信号・ケルビン検出・QFN ファンアウト | `0.20 mm` | `ADX_RED_150_020`（`1.50 → 0.20 mm`：2A 幹線→ケルビン） |
| **`T1`** | 標準信号・アナログ・LED・分圧 | `0.25 mm` | `ADX_RED_150_025`（`1.50 → 0.25 mm`：2A 幹線→分圧/LED） |
| **`T2`** | ロジック電源（`3V3`）・中電流 | `0.40 mm` | `ADX_RED_150_040`（`1.50 → 0.40 mm`：2A 幹線→LDO 入力）<br>`ADX_RED_040_020`（`0.40 → 0.20 mm`：3V3 幹線→細ピン） |
| **`T3`** | `2A` パワー幹線（`VBUS`） | `1.50 mm` | *(将来)* `ADX_RED_300_150`（`3.00 → 1.50 mm`：4〜5A 電源 CARD） |
| **特殊型** | アナログ/デジタル 1 点接地・スター結線 | 任意 | `ADX_STAR_TIE_2P`（`AGND ↔ DGND` 単点接地専用 Net-Tie） |

### 4.2 PBP 開発規約（v2.1）への自然な統合イメージ
- **Phase 2（`2_pages/`）での帰属原則**：
  - 2 端子論理部品 `NT*` は原則 **「細い線を使う支線側ページの入口」**（例：`S07_LDO` の `VBUS_PROT` 入口、`S08` の `U201` ケルビン入口、`S11_LED` の入口）へ帰属させる。
  - これにより、幹線側ページは最後まで `POWER_2A` の純粋な幹線のまま閉じ、支線側ページは自分の入口で自分の線幅ドメインへ変換して完結できる。
- **Phase 3（`3_nets/`）での完全 `1 Net = 1 Rule` 宣言**：
  - `POWER_2A` の `minWidth` を妥協する必要がゼロになり、**「幹線をうっかり細く引く」事故を CAD DRC で 100% 物理的に封殺**できる。
- **Phase 4（`4_pcb/`）での全自動橋接銅生成**：
  - 回路図上の全 `NT*` インスタンスから `(WideNet, ThinNet)` ペアと配置座標を自動抽出し、台形 `isBridgingCopper: true` 銅箔を一括自動生成＋Gerber `.GTS` 開口ゼロ自動検証までパイプライン化できる。

### 4.3 ADX エコシステム全体への波及効果
今後の ADX 拡張 CARD 群（**絶縁電源 CARD・絶縁 RS-485 CARD・モータードライバ CARD・高精度アナログ計測 CARD**）では、**「大電流パワーライン vs 制御信号」「高耐圧沿面距離ドメイン vs 低圧ロジック」「AGND vs DGND 1 点接地」「シャント 4 端子ケルビン」** が当たり前のように登場する。
Reducer Pad ＆ Star-Tie の標準棚を持つことで、**「人間がレビューできる回路図の明快さ」と「AI が機械的に 100% 検証できる PCB DRC の厳格さ」を両立する ADX 独自の設計資産**となる。

---

## 5. 今回の戦略判断：なぜ「今すぐ `CORE-U v2` へ導入しない」のか

本レポートで実証した通り、Reducer Pad は **今後 ADX 標準基盤（PBP v2.1）へ導入すべき確実な技術ブレイクスルー** である。一方で、**「今後導入すべきであること」と「今この瞬間に導入すべきであること」は冷静に区別した**。

1. **未踏の Phase 4（実基板配線・DFM・製造出力）を先に 1 周通し切る優先度**：
   - Phase 2 → Phase 3 へ進んだからこそネットレビューと Reducer Pad の本質が見えたように、**Phase 4（8858 基板 2 層実配線・ベタ GND・QFN ファンアウト・Gerber/CPL 製造）を 1 周経験して初めて見えてくる知見** が必ず存在する。
   - Phase 4 を見る前に今すぐ PBP 規約改訂・棚整備・`CORE-U v2` 回路図の解凍引き直しを行うと、Phase 4 通過後に再度仕様改訂（2 度手間）が起きるリスクが高い。
2. **結論（2 段階ロードマップ）**：
   - **Step 1（現在）**：`CORE-U v2`（SANDBOX 1 周目）は凍結済 14 頁を維持したまま、Phase 3 のアンドン検出事項（`AUD-01` Pad/Track マトリクス分離・`AUD-02` ネット間離隔注入・`AUD-03` 誤記訂正＋将来 Reducer Pad 移行候補の `branch_rules` 記録）を解消して Phase 3 完了 → **Phase 4 まで 1 周完走**する。
   - **Step 2（Phase 4 完走後）**：Phase 4 の現場知見と本レポートの Reducer Pad 実証資産を統合し、**正式ライブラリ入棚＋PBP v2.1 規約改訂** を一撃で完成させ、次期改訂または拡張 CARD 群へ全面展開する。
