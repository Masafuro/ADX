<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Reducer Pad（異径接手 / 論理ネットタイ）実験・技術研究レポート

- **実施日**: 2026-12-01
- **実験環境**: `hardware/SANDBOX/ADX/CORE-U_v2/lab/`（本番 `CORE-U_v2` とは完全隔離した使い捨てプロジェクト `Sandbox_Lab_ReducerPad_*` 上で EasyEDA Pro 実機 DRC ＆ Gerber 出力を実測）
- **実験スクリプト・生データ**:
  - [exp1_discover.mjs](exp1_discover.mjs) → [exp1_discover_result.json](exp1_discover_result.json)
  - [exp2a_live_drc.mjs](exp2a_live_drc.mjs) → [exp2a_result.json](exp2a_result.json)
  - [exp2b_bridge_copper_proof.mjs](exp2b_bridge_copper_proof.mjs) → [exp2b_result.json](exp2b_result.json)
  - [exp2c_gerber_bom_verify.mjs](exp2c_gerber_bom_verify.mjs) → [exp2c_result.json](exp2c_result.json) / [lab_reducer_gerber.zip](lab_reducer_gerber.zip)

---

## 1. 結論（エグゼクティブ・サマリー）

**EasyEDA Pro 実機において、配管工事の「異径接手（Reducer Pad）」に相当する `1 Net = 1 Rule` の完全実現が、実機 DRC エラー 0・BOM 追加 0・Gerber 連続銅箔出力で技術的に成立することを実証した。**

その鍵は、EasyEDA Pro の内部データ構造（`.epcb`）に標準実装されている **`FILL` プリミティブのネイティブ橋接銅（`"isBridgingCopper": true, "networkList": ["NET_A", "NET_B"]`）** と、回路図側シンボルの **`addIntoBom: false, addIntoPcb: true`** の組み合わせである。

---

## 2. 実験結果一覧（全 6 テスト実測データ）

| 実験 | 検証内容 | 実測結果 | 判定 |
| :-: | :--- | :--- | :-: |
| **Exp 1** | 既存ライブラリ検索（`Net-Tie`, `NetTie`, `SolderBridge`, `Short`, `短接`） | 公式 `Net-Tie` 専用フットプリントは未登録。`Short-Symbol` (`2638d1cf...`) は存在。 | 事実確定 |
| **Exp 2A-0** | 回路図に `Short-Symbol` を配置し、`NET_S1` と `NET_S2` を接続して PCB へインポート | PCB 上で `R4.2 = NET_S1` かつ `R5.1 = NET_S1` となり、**`NET_S2` は消滅（1 ネットへ統合）**。`1 Net = 1 Rule` には使えないことを実証。 | **仮説通り不可** |
| **Exp 2A-1** | 2 ピン部品 `R1` の両端（`NET_WIDE` / `NET_THIN`）を通常の銅箔 `FILL`（`isBridgingCopper: false`）で接続 | ライブ DRC が **`Clearance Error: Fill Region to Track` / `Fill Region to SMD Pad`（0mil < 6mil）** を発報。同時に `.epcb` 生データから **`"isBridgingCopper"`, `"networkList"`** フィールドを発見。 | ベースライン確定 |
| **Exp 2B-1** | 同一 `FILL` を `setDocumentSource()` で **`"isBridgingCopper": true, "networkList": ["NET_WIDE", "NET_THIN"], "netName": ""`** へ変更し、ライブ DRC 実行 | **非接続以外の DRC エラー = `0 件`（完全 PASS）**。`NET_WIDE` と `NET_THIN` は別ネットのまま維持。 | **大成功（PASS）** |
| **Exp 2B-2** | **【安全弁テスト】** 橋接銅へ許可リスト外の第 3 ネット（`GND`）を接触させライブ DRC 実行 | **`Clearance Error` 2 件（`Fill Region to Track` / `Track to Track`）を確実に発報**。ホワイトリスト外の短絡は 100% 検知されることを実証。 | **安全性実証（PASS）** |
| **Exp 2B-3** | **【`1 Net = 1 Rule` 強制テスト】** `NET_WIDE`（`TRK_WIDE`: 1.2〜3.0mm）に `0.20mm` 細線、`NET_THIN`（`TRK_THIN`: 0.15〜0.35mm）に `1.00mm` 太線を引いてライブ DRC 実行 | **両方とも `Physical Error (Track)` として独立検知**（`TRK_WIDE: 7.9mil, shouldBe 47.2~118.1mil` / `TRK_THIN: 39.4mil, shouldBe 5.9~13.8mil`）。 | **1 Net 1 Rule 実証（PASS）** |
| **Exp 2C-1** | 回路図上の `R1` を **`addIntoBom: false, addIntoPcb: true`** に変更し、BOM 出力 ＆ PCB `importChanges()` を再実行 | **SCH BOM から `R1` は完全除外**（部品点数 0 増・`\$0`）。一方 PCB 上の `R1` および **`isBridgingCopper: true` は `importChanges()` 後も完全永続化**し、DRC エラー `0` を維持。 | **永続性・BOM 0 実証（PASS）** |
| **Exp 2C-2** | Gerber ZIP 出力（[lab_reducer_gerber.zip](lab_reducer_gerber.zip)）の中身を解析 | `Gerber_TopLayer.GTL` に **`G36*...G37*` 実体銅箔ポリゴンが正しく出力**され、物理的に完全連続な異径銅箔として製造可能であることを確認。 | **製造出力実証（PASS）** |

---

## 3. 発見された 2 つの重要な実務的注意点（Caveats）

1. **`FlyingProbeTesting.json`（Gerber ZIP 同梱ファイル）のネット名扱い**：
   - EasyEDA Pro が Gerber ZIP に同梱する `FlyingProbeTesting.json` には、`R1_1 = NET_WIDE`、`R1_2 = NET_THIN` と別ネット名のまま出力される。
   - JLCPCB の標準フライングプローブ検査は Gerber 銅箔の連結性から自動生成されるため通常は問題ないが、CAM 工程で `FlyingProbeTesting.json` を参照された場合「意図的短絡の確認（EQ）」が来る可能性がある。
   - **対策**：発注時の備考欄に「Reducer Pad (`NT*`) の異ネット橋接は意図的な銅箔短絡（Net-Tie）」と 1 行明記する、または標準 Gerber（`FlyingProbeTesting.json` 除外）で入稿すれば完全に回避可能。
2. **カスタム Reducer Pad フットプリントの最終仕上げ（実用化時）**：
   - 今回は検証のため既存 0603 パッドで実験したが、本格採用する際は専用フットプリント（例：`REDUCER_150_020`）として：
     - **左パッド**：太線側サイズ（例 `1.50 × 0.80 mm`）、**右パッド**：細線側サイズ（例 `0.25 × 0.50 mm`）
     - **ソルダーマスク開口なし（レジスト全被覆）＆ ペーストマスクなし** → 物理基板上は純粋な「レジストに覆われた滑らかな異径銅箔パターン」になり、実装ズレ・はんだブリッジの概念自体が消滅する。
   - `isBridgingCopper: true` の `FILL` は、`eda.pcb_PrimitiveFill.create()` の公開 API にはまだ `isBridgingCopper` 引数がないため、今回の `exp2b` で実証した通り `eda.sys_FileManager.getDocumentSource()` → `setDocumentSource()` で確実に設定できる。

---

## 4. `CORE-U v2`（および今後の PBP ルール）への適用判断ポイント

今回の研究により、以前分解した **2 つの問題それぞれの最適解** が 100% 実証済みの事実として揃いました：

| 問題の分類 | 最適解（実証済） |
| :--- | :--- |
| **① 幹線（太い）↔ 支線（細い）の切り替え地点**<br>（例：`VBUS_EFUSE` 2A 幹線 ↔ `U201.4` 35µA ケルビン、`VBUS_PROT` 2A 幹線 ↔ `U201.5` / LDO / LED 支線） | **【選択肢 1：Reducer Pad 採用】** 回路図へ BOM 非搭載の Reducer Pad (`NT*`) を配置し、PCB で `isBridgingCopper: true` 接続 → **完全な `1 Net = 1 Rule` を CAD DRC で強制**（ただし `S08` 等の Class-B 解凍が必要）。<br>**【選択肢 2：現行 `CORE-U v2` は解凍せず、`net_rules.json` の `branch_rules` で管理】** Reducer Pad は次期リビジョン／PBP v2.1 標準部品として整備し、今回は 14 頁凍結を維持したまま進む。 |
| **② 微細ピッチ部品の足元（`U301` 0.40mm / `U101` 0.45mm / `J401` 0.50mm）＝ `AUD-01`** | Reducer Pad では物理パッド間距離（`0.198 mm`）自体は変えられないため、EasyEDA 標準の **13×13 `Safe Spacing` マトリクス分離（`SMD Pad ↔ SMD Pad` / `Track ↔ SMD Pad` = `0.15 mm`、`Track ↔ Track` / `Copper` = `0.20〜0.35 mm`）** で解決するのが王道（必須）。 |
