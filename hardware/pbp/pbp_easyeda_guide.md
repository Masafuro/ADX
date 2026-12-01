<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# EasyEDA Pro × PBP 実戦運用ガイド（`pbp_easyeda_guide.md` v3.0）

- **版数**: **v3.0**（2026-12-01 — EasyEDA Pro V4.1.105 実機検証に基づく）
- **位置づけ**: [pbp_rules.md](pbp_rules.md) の方法論を **EasyEDA Pro + MCP CLI** で安全かつ決定論的に実装するためのツール固有規約・API 実証知見・地雷回避集。
- **前提安全規約**: [agent/easyeda/agent_rules.md](../../agent/easyeda/agent_rules.md)（疎通 `doctor`・スラッシュパス・ピン座標実測・バッチ分割・ウェイト・セッション後片付け）を必ず併用すること。

---

## 1. Phase 2：回路図作図・表示・検証の実戦規約

1. **オフライン静的検証 0 エラー先行（MUST）**:
   - EasyEDA への描画前に必ず静的チェッカを通し、**3M Parent 適合・斜め線 0・ショート 0・未分割 T 字 0・切断 0・クロスページ NetPort 閉合** を確認する。
2. **座標グリッド ＆ 表題欄回避（MUST）**:
   - 全部品・ワイヤ頂点・NetFlag・NetPort は **5 / 10 グリッド** に揃え、EasyEDA A4 表題欄との衝突を避けて **`Y >= 225`** に配置する。
3. **2 端子受動部品の縦配置原則（`rot = 90`）**:
   - 0603/0805 抵抗・MLCC・ダイオード等の 2 端子部品は、水平（`rot = 0`）だと EasyEDA ネイティブ属性テキストが右ピン配線と重なりやすい。**原則縦配置（`rot = 90`）** とすることで属性が右側余白へ綺麗に逃げ、初回描画一発合格率が劇的に上がる（v2 実証済）。
4. **文字サイズ統一 ＆ パターン 2 ネイティブ属性表示（MUST）**:
   - ページ上部タイトルを除き全テキストを **`fontSize = 8`** に統一する。
   - 部品定数・耐圧・温度特性等を DB から手動テキスト転記してはならない（誤記・DRC 乖離の原因）。EasyEDA ネイティブ属性（`Designator`, `Name`, 耐圧, 耐熱／温度特性, `Supplier Part`, `JLCPCB Part Class`、抵抗のみ `Tolerance`）の **`valueVisible = true, keyVisible = false`** を ON にする。
5. **意図的 N.C. ピンのネイティブ `×` フラグ付与（MUST）**:
   - `sheet.json` の `intentional_nc` に理由を記録し、EasyEDA 上では以下で緑色 `×` を付与する（**実測 `x, y` を同時に渡さないとピン座標がずれる罠があるため厳守**）：
     ```js
     await eda.sch_PrimitivePin.modify(pinId, {
       x: pin.x,
       y: pin.y,
       noConnected: true,
     });
     ```
6. **PNG 出力タイミング ＆ セッション隔離（MUST）**:
   - **`schematic.png` は必ず `eda.sch_Drc.check()` 実行前に出力する**（DRC 実行後はエラー/警告マーカーが画面に残る場合があるため）。
   - CLI で新規に開いたセッションは必ず `try { ... } finally { session.close(destroy: true); }` で確実クローズする。

---

## 2. Phase 3：PCB ルール注入・`Safe Spacing`・Region Rule 運用

### 2.1 13×13 `Safe Spacing` 行列の Pad / Track 分離（`AUD-01` 解法）
微細ピッチ部品（QFN `0.40 mm` / VQFN `0.45 mm` / USB-C `0.50 mm` 等：物理パッド間隙間 `≈ 0.198 mm`）と、高電圧・アナログ・大電流ネットの広い離隔（`0.25〜0.35 mm`）を両立するため、EasyEDA Pro の `Safe Spacing` 13×13 行列で以下を明確に分離する：
- **`SMD Pad ↔ SMD Pad` および `Track ↔ SMD Pad`**: **`0.15 mm`**（JLCPCB 1oz 最小 `0.127 mm` 適合・全微細ピッチで未配線 DRC `0` 件を保証）
- **`Track ↔ Track`・`Copper`・`Via`**: NetClass ごとの厳格値（例：一般 `0.18 mm`、電源/GND `0.20〜0.25 mm`、USB 差動 `0.30 mm`、アナログ計測 `0.35 mm`）

### 2.2 ネット間離隔・差動ペア注入時の EasyEDA API 実証仕様
1. **`overwriteNetByNetRules()`（Beta API）の非受理仕様**:
   - ペイロードを渡しても空配列を維持する挙動が確認されているため、ネット間重要離隔は **EasyEDA が `max(ruleA, ruleB)` で確実に DRC 強制するネイティブ `overwriteNetRules()` の NetClass / 個別ネット `Safe Spacing` バインド** で強制する。
2. **差動ペア（`Differential Pair`）の二重同期**:
   - `createDifferentialPair("DIFF_...", netP, netN)` を登録したうえで、`overwriteNetRules()` が個別ネット行の `"Differential Pair"` を `"default"` に保持する仕様に備え、**アクティブ既定ルール（`isSetDefault: true`）と名前付きルールの双方へ同一パラメータを同期注入** して DRC 強制を担保する。
3. **最小ビア穴径の標準統一**:
   - `USB_DIFF_FS` を含む全 NetClass のビア穴径を **`>= 0.30 mm`**（例：`外径 0.55〜0.70 mm / 穴径 0.30〜0.35 mm`）に設定する。`0.25 mm` ビアは JLCPCB 2 層標準無料枠外となるため定義しない。

### 2.3 局所ファンアウト領域ルール（Region Rule）＆ `setDocumentSource()` 保全
- QFN 等から `0.35 mm` 離隔ネットを安全に引き出すため、必要に応じて部品直近のみの局所 Region Rule（例：`U301_FANOUT`、`CLR_SIG_STD`）を設定し、枠内 0 エラー／枠外違反検知の正・負対照テストで確認する。
- **重要罠**: `eda.sys_FileManager.setDocumentSource()` を呼ぶと、EasyEDA 内部で Region Rule の `Safe Spacing` が初期化される場合がある。**`setDocumentSource()` を呼ぶスクリプトは必ず前後で `getCurrentRuleConfiguration` / `getNetRules` / `getRegionRules` を退避・自動復元し、最後に `rebuildAllCopperRegions()` を実行する** こと（[sync_reducer_pads.mjs](../library/reducer_pad/tools/sync_reducer_pads.mjs) に実装済）。

---

## 3. Phase 4：人間 × AI GUI 協働 Pre-Place プロトコル

`CORE-U_v2` Phase 4 で確立した、EasyEDA Pro GUI（`origin: "user"`）と AI スクリプトが排他衝突ゼロで往復協働するための実戦仕様です。

1. **同一プロジェクトの二重オープン厳禁**:
   - 人間が GUI でプロジェクトを開いている最中に AI が別 CLI セッションで同一 `projectUuid` を `open` すると、排他ロック衝突で例外（`Cannot destructure property 'message'`）が発生する。
   - **鉄則**: GUI 協働中は、**人間が開いている `origin: "user"` セッションのアクティブ PCB タブ（`documentType: 3`）上で直接リードバック → アンロック部品更新 → `pcb_Document.save()` → `pcb_Drc.check()` まで完結** させる。
   - **厳禁事項**: `origin: "user"` セッションに対し、**絶対に `session.close` しない・絶対にズーム／パンを変更しない**。
   - ※ 別タブ（回路図等）がアクティブな時は `pcb_PrimitiveComponent.getAll()` が空を返す。その場合は人間へ PCB タブ表示を依頼するか、人間側で一度保存・クローズ後に隔離 CLI セッションで読み取る。
2. **人間 `Lock` 属性の確実な機械読取 ＆ 物理ガード**:
   - `eda.sys_FileManager.getDocumentSource()` で取得した `.epcb` JSON 行内の `COMPONENT` レコードにある **`"locked": true/false`** を直接パースする。
   - AI 側の移動ロジック先頭に必ず **`if (isLocked) continue;`** を置き、ロック部品のドリフトを **`0.000 mm` / `0.0°`** に機械保証する。
3. **人間レビュー向け「`GND` 非表示・色分けラッツネスト図」**:
   - 標準ラッツネストは `GND` 飛線が全面を覆い視認性が悪いため、ライブリードバック座標から **Phase 3 NetClass 色で MST（最小全域木）描画＋`GND` 非表示＋主要ブロック拡大図** を自動レンダリングして人間検収へ提出する。

---

## 4. `ADX Reducer Pad` 運用プロトコル（v3.0 必須標準）

詳細仕様は [hardware/library/reducer_pad/spec/reducer_pad_spec.md](../library/reducer_pad/spec/reducer_pad_spec.md) および [README.md](../library/reducer_pad/README.md) を正本とする。

### 4.1 事前準備 ＆ 標準 5 デバイス
- 初回 1 回、EasyEDA Pro GUI の「ファイル → インポート → EasyEDA (Professional)」から [adx_reducer_pad.elibz](../library/reducer_pad/easyeda/adx_reducer_pad.elibz) をローカルライブラリへインポートする。

| Device Name | 用途 | Pin 1 (Wide) | Pin 2 (Thin) | Pitch |
| :--- | :--- | :---: | :---: | :---: |
| **`ADX_RED_150_020`** | 2A 幹線 → ケルビン計測・微細ピン | `1.50 mm` | `0.20 mm` | `1.40 mm` |
| **`ADX_RED_150_025`** | 2A 幹線 → 分圧・LED・標準支線 | `1.50 mm` | `0.25 mm` | `1.40 mm` |
| **`ADX_RED_150_040`** | 2A 幹線 → LDO 入力・中電流分岐 | `1.50 mm` | `0.40 mm` | `1.40 mm` |
| **`ADX_RED_040_020`** | `3V3` 幹線 → 細信号・狭小ピン | `0.40 mm` | `0.20 mm` | `1.00 mm` |
| **`ADX_STAR_TIE_2P`** | `AGND ↔ DGND` 1 点接地・スター結線 | `0.50 mm` | `0.50 mm` | `1.00 mm` |

### 4.2 回路図・PCB・監査の 3 ステップ運用
1. **Phase 2（回路図配置時の絶対注意）**:
   - CLI 経由 `sch_PrimitiveComponent.create()` で `addIntoBom` に `undefined` を渡すと JS API 既定値 `true` が `device.json` の `"no"` を上書きし BOM へ混入する罠がある。**CLI 配置時は必ず明示的に `addIntoBom = false` を渡すこと**。
2. **Phase 5A（一括橋接銅同期 — 何度でも冪等実行可）**:
   - 人間の配置・回転・裏面反転・配線完了後（または途中確認時）に以下を実行し、全 `NT*` の台形橋接銅（`isBridgingCopper: true`）を一括生成・更新する（人間の手動橋接銅やベタは破壊しない）：
     ```bash
     node hardware/library/reducer_pad/tools/sync_reducer_pads.mjs \
       --session <sessionId> \
       --report 5_route/sync_report.json
     ```
3. **Phase 5B（断線 FAIL 監査 ＆ クリーン CPL 自動生成）**:
   - `addIntoBom: false` でも EasyEDA の `getPickAndPlaceFile()` には `NT*` が出力される。出図前に必ず以下を実行し、**全 7 項目 PASS（未橋接断線 0・マスク/ペースト開口 0・BOM 混入 0）** と **`NT*` 除外 UTF-8 クリーン CPL CSV** を取得する：
     ```bash
     python3 hardware/library/reducer_pad/tools/verify_reducer_pads.py \
       --sync-report 5_route/sync_report.json \
       --bom 5_route/manufacturing/<board>_bom.csv \
       --cpl 5_route/manufacturing/<board>_cpl_raw.xlsx \
       --out-clean-cpl 5_route/manufacturing/<board>_cpl.csv \
       --gerber 5_route/manufacturing/<board>_gerber.zip \
       --out-json 5_route/reducer_pad_audit.json
     ```
4. **JLCPCB 発注時の CAM 備考（EQ 回避）**:
   - Gerber ZIP 同梱の `FlyingProbeTesting.json` には `NT*` 両パッドが別ネット名で出力される。JLCPCB 発注備考欄に **「`NT*`（Reducer Pad）の橋接銅は意図的な銅箔短絡（Net-Tie）である」** 旨を記載する。

---

## 5. 実証済み EasyEDA Pro / JLCPCB 地雷回避カタログ

`CORE-U_v2` および `Reducer Pad` R&D で踏んだ既知の罠一覧です。新規スクリプト・監査時は必ず考慮すること。

| No | 観測された罠・非公開挙動 | 回避策（PBP v3.0 標準） |
| :-: | :--- | :--- |
| **1** | `getPickAndPlaceFile()` は `.csv` 名で保存しても **実体が `.xlsx` バイナリ** である | 生出力は `*_cpl_raw.xlsx` として保存し、`verify_reducer_pads.py` 等でパース・`NT*` 除外・JLCPCB 用 UTF-8 `*_cpl.csv` へ正規化する |
| **2** | `sch_PrimitiveComponent.create()` で `addIntoBom` 省略時は **`true` が優先** される | `NT*` 配置時は必ず明示的に `addIntoBom = false` を渡し、Phase 2/3/5B の BOM で `NT*` 0 件を検証する |
| **3** | フットプリント内蔵 `FILL` には `isBridgingCopper` を保持できない（同一フットプリント内短絡エラーが残る） | 本版 `SYNC` 型 `.elibz` ＋ `sync_reducer_pads.mjs` ＋ `verify_reducer_pads.py` を必ずセット運用する |
| **4** | `setDocumentSource()` 呼び出しで Region Rule の `Safe Spacing` が初期化されることがある | 前後で DRC/Net/Region ルールを退避・復元し、`rebuildAllCopperRegions()` を末尾実行する |
| **5** | `pcb_PrimitiveVia.create` 直後は内部接続グラフ更新に遅延がある | `agent_rules.md` 準拠の Settle Wait（5〜10 秒）＋ `save()` 後に DRC を実行する |
| **6** | `sch_PrimitivePin.modify(pinId, { noConnected: true })` で `x, y` を省略するとピン位置がズレる | 実測 `pin.x`, `pin.y` を必ず同時渡しする |
| **7** | `0.25 mm` 以下のビア穴径は JLCPCB 2 層標準無料枠外（追加費用対象） | Phase 3 時点で全 NetClass の最小ビア穴径を **`>= 0.30 mm`** に統一し、Phase 5B の `.DRL` 直接解析で `0` 件を確認する |
| **8** | スキャン／図面 PDF（コネクタ・LED 等）はテキスト抽出が空になる | 必ずマルチモーダル画像読取で直接確認する（Pin 1 位置、LED 面取り位置、THT 耐熱温度、MLCC 実厚） |
| **9** | 既製 0805 等を流用した仮想部品は Layer 7 ペースト直描きが `.GTP`/`.GBP` に漏れる | 仮想銅箔部品は必ず専用 `.efoo`（ペースト直描きゼロ・シルクゼロ・マスク/ペースト膨張 `-3937`）の `adx_reducer_pad.elibz` を使用する |
| **10** | GUI で開いているプロジェクトを CLI から二重 `open` すると排他ロック衝突する | GUI 協働時は `origin: "user"` 既存セッションをそのまま使い、絶対に close / zoom 変更しない |
