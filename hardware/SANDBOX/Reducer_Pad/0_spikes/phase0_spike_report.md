<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 0 技術スパイク実測レポート（Reducer Pad 再利用可能ライブラリ設計の前提確定）

- **実施日**: 2026-12-01
- **環境**: EasyEDA Pro `V4.1.105`（`isHalfOfflineMode: true`、隔離テストプロジェクト群にて実測）
- **証跡ファイル**:
  - [s0_1_library_api_probe.json](s0_1_library_api_probe.json)（ライブラリ系 API 網羅調査）
  - [s0_1b_step_results.json](s0_1b_step_results.json)（Device 作成・`.elibz` エクスポート・シグネチャ）
  - [ref_C17477.elibz](ref_C17477.elibz) / [adx_reducer_spike.elibz](adx_reducer_spike.elibz) / [build_spike_elibz.py](build_spike_elibz.py)
  - [s0_1d_three_mechanisms.json](s0_1d_three_mechanisms.json) / [s0_1e_deep_lib_probe.json](s0_1e_deep_lib_probe.json)
  - [s0_4_edge_cases.json](s0_4_edge_cases.json) / [s0_4_cpl.xlsx](s0_4_cpl.xlsx) / [s0_4_gerber.zip](s0_4_gerber.zip)
  - [s0_5b_imported_readonly.json](s0_5b_imported_readonly.json) / [s0_6_embed_proof.json](s0_6_embed_proof.json) / [s0_6b_embed_epcb_anatomy.json](s0_6b_embed_epcb_anatomy.json) / [s0_6_gerber.zip](s0_6_gerber.zip)

---

## 1. 実測で確定した 6 つの決定的事実

### 事実 1: `.elibz` フォーマットの完全解明と Git 管理可能なビルド経路
- EasyEDA Pro の公式ライブラリファイル `.elibz` は、以下の **純粋テキスト ZIP** であることを実測確定：
  - `SYMBOL/<32-hex-uuid>.esym`（JSON 配列 v1.1 形式：台形ボディ・Pin1/Pin2・`Designator: NT?`）
  - `FOOTPRINT/<32-hex-uuid>.efoo`（JSON 配列 v1.8 形式：非対称パッド・ソルダー/ペーストマスク完全閉鎖 `-3937.008`・Top Assembly 台形輪郭・シルク/ペースト直描きゼロ）
  - `device.json`（`"Add into BOM": "no"`, `"Convert to PCB": "yes"`, `"Designator": "NT?"`, カスタム属性 `ADX_Type`, `ADX_Wide_mm`, `ADX_Thin_mm`）
- Python スクリプト（[build_spike_elibz.py](build_spike_elibz.py)）で決定論的 UUID（`uuid5`）を用いて生成した [adx_reducer_spike.elibz](adx_reducer_spike.elibz) は、EasyEDA Pro ネイティブの `eda.sys_FileManager.extractLibInfo()` で **エラーゼロ・正規ライブラリとして 100% 認識** された。

### 事実 2: EasyEDA Pro V4.1.105（Half-Offline）API のライブラリ書き込み制約
- `isHalfOfflineMode: true` 環境では `getPersonalLibraryUuid()` が `undefined`、`getAllLibrariesList()` が `[]` となる。
- CLI API からの `lib_Symbol.updateDocumentSource` / `lib_Footprint.updateDocumentSource` / `sys_FileManager.importLibrary("project", ...)` は、公式 `ref_C17477.elibz` を含めてプロジェクトライブラリへ反映されないことを確認（[s0_1d_three_mechanisms.json](s0_1d_three_mechanisms.json)）。
- **設計への帰結**：
  - ライブラリの正本（SSOT）は Git 上の `spec/catalog.json` ＋ ジェネレータで決定論的に生成する **`library/adx_reducer_pad.elibz`** とする。
  - EasyEDA Pro への登録は **人間が GUI から `.elibz` を 1 回インポート（ローカル個人/チームライブラリへ入棚）** する運用を標準とする（入棚後は GUI ドラッグ＆ドロップおよび CLI からの UUID 参照の両方で全プロジェクトから再利用可能）。

### 事実 3: 既製 0805 流用の致命的欠陥をバイナリ実測で発見（専用フットプリント必須）
- [s0_4_gerber.zip](s0_4_gerber.zip) のバイナリ解析で、既製 `R0805` 流用時には `topPasteExpansion: -3937` を設定しても **`.GTP`（10 開口）および `.GBP`（4 開口）にペーストマスクが出力されてしまう** ことが発覚。
- 原因は、既製 `R0805.efoo` 内にパッド属性とは別に **Layer 7（Top Paste Mask）へ `FILL` ポリゴン（`e4, e5`）が直描きされている** ため。
- **設計への帰結**：専用 `.efoo` をゼロから定義（Layer 7/8 ペースト直描きなし・Layer 3/4 シルク枠なし・Layer 9 Assembly のみ・マスク膨張 `-3937.008`）することで、`.GTS`/`.GBS`/`.GTP`/`.GBP` の全開口ゼロを 100% 保証する。

### 事実 4: CPL（Pick & Place）は `addIntoBom: false` でも出力される
- [s0_4_edge_cases.json](s0_4_edge_cases.json) および [s0_4_cpl.xlsx](s0_4_cpl.xlsx) の実測により：
  - **PCB BOM** からは `NT1..NT3` が完全に除外された（実部品 `R1..R4` のみ出力）。
  - **CPL（`getPickAndPlaceFile`）** には `NT1..NT3` が出力される。
- **設計への帰結**：製造出図／監査ツール（Phase 3 `tools/verify_reducer_pads.py` 等）に **「BOM 非対象（`NT*` / `ADX_Type=ReducerPad`）の CPL 除外フィルタ＆突合検査」** を標準組み込みとする。

### 事実 5: 回転（0°/90°/180°）・裏面配置（Layer 2）・同/異ネットベタ合流の完全成立
- [s0_4_edge_cases.json](s0_4_edge_cases.json) にて以下をすべて実機 DRC 実証：
  - **Top 0°（`NT1`）、Top 90°（`NT2`）、Bottom Layer 2 反転 180°（`NT3`）** のすべてで、両パッド実座標から生成した台形 `isBridgingCopper: true` 銅箔が **橋接銅関連 DRC エラー `0 件`** で成立。
  - **同ネット Top ベタ（`NET_W1`）** および **異ネット Top/Bottom ベタ（`GND`）** を被せて `rebuildAllCopperRegions()` しても干渉・DRC エラーなし。
  - **裏面（Layer 2）安全弁テスト**：Bottom 層 `NT3` 橋接銅へ第 3 ネット `GND` を接触させると **`Clearance Error: Fill Region to Track`** を即座に検知。

### 事実 6: `EMBED`（フットプリント内蔵銅箔）vs `SYNC`（PCB 側橋接銅同期）の最終決着（S0-6 / S0-6B / S0-6C）
- GUI インポート済みの `RED` ライブラリから別プロジェクトへ `ADX_RED_150_020_EMBED` を配置して実測した結果：
  1. **カスタム `.efoo` によるマスク／ペースト完全ゼロを実証**（[s0_6_gerber.zip](s0_6_gerber.zip)）：Top 実部品 3 点（6 パッド）・Bottom 実部品 1 点（2 パッド）＋ `NT1..NT3` 混在基板で、`.GTS = 6`・`.GBS = 2`・`.GTP = 6`・`.GBP = 2` となり、**Reducer Pad のレジスト＆ペースト開口は表裏とも完全に `0`**。
  2. **フットプリント内蔵 `FILL` の CAD 仕様限界を確定**（[s0_6b_embed_epcb_anatomy.json](s0_6b_embed_epcb_anatomy.json) / S0-6C）：
     - フットプリント内に銅箔 `FILL`（`e5`）を埋め込むと、`.epcb` 側では `FOOTPRINT_NET: {"net":""}`（単一ネットのみ）として扱われ、`isBridgingCopper: true` / `networkList` を書き込んでも EasyEDA が破棄する。
     - そのため、内蔵銅箔では必ず **`Clearance Error in the same footprint: Fill Region to SMD Pad`**（1 部品あたり 2 件）が残り続け、DRC エラー `0` を達成できない。
  3. **CLI 配置時の `addIntoBom` 注意点**：`sch_PrimitiveComponent.create(..., addIntoBom)` に `undefined` を渡すと API 既定値 `true` が優先されるため、CLI 配置スクリプトでは論理部品へ明示的に `addIntoBom = false` を渡すこと。
- **最終アーキテクチャ決定**：
  1. **ライブラリ（`library/adx_reducer_pad.elibz`）は `SYNC` 型（非対称・マスク＆ペースト閉鎖 2 パッド＋Top Assembly 台形輪郭、内蔵銅箔なし）を正式仕様とする**。
  2. **PCB 同期ツール（`tools/sync_reducer_pads.mjs`）** で、基板上の全 `NT*` の実位置・回転・表裏・両ネット名から PCB 側 `FILL`（`isBridgingCopper: true, networkList: [Net1, Net2]`）を冪等に生成・更新する（`setDocumentSource()` 後も `NetClass` / `Track` ルール保持を確認済）。
  3. **断線防止フールプルーフ（`tools/verify_reducer_pads.py`）**：すべての `NT*` に対応する `isBridgingCopper` 橋接銅が存在し、Gerber `.GTL`/`.GBL` で両パッドが物理導通していることを必須検査とし、1 件でも未橋接があれば即 `FAIL`（アンドン停止）にする。

---

## 2. 次のアクション（Phase 1〜3 実装）

1. **Phase 1（仕様・呼び径カタログ確定）**：標準ラインナップ（`1.50→0.20`, `1.50→0.25`, `1.50→0.40`, `0.40→0.20`, `Star-Tie`）の寸法・意匠を `spec/reducer_pad_spec.md` と `spec/catalog.json` に確定する。
2. **Phase 2（本版 `.elibz` 生成）**：`tools/build_library_elibz.py` で本版 `library/adx_reducer_pad.elibz` を決定論的に生成し、GUI 再インポートで全ラインナップを登録する。
3. **Phase 3（汎用シンク＆監査 CLI 実装）**：`tools/sync_reducer_pads.mjs` と `tools/verify_reducer_pads.py` を実装し、Phase 4 テスト基板で再利用性を最終実証する。
