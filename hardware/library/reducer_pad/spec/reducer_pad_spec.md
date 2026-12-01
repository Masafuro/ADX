<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad ライブラリ標準仕様書（SSOT v1.1）

- **版数**: `v1.1`（2026-12-01：`ADX_RED_150_030`・`ADX_RED_150_070` 追加、全 7 種）
- **機械可読カタログ（SSOT）**: [catalog.json](catalog.json)
- **採用方式**: **選択肢 A（`SYNC` 型 `.elibz` ライブラリ ＋ 一括同期 CLI `sync_reducer_pads.mjs` ＋ 未橋接 `FAIL` 監査 `verify_reducer_pads.py`）**
- **技術検証アーカイブ**: [phase0_spike_report.md](../../../SANDBOX/Reducer_Pad/0_spikes/phase0_spike_report.md)

---

## 1. 設計思想（One Net, One Rule ＆ フェイルセーフ）

1. **電気的導通と物理配線ルールの分離**：
   - 異なる線幅・電流・ノイズドメイン（例：`2A` 幹線 `1.50 mm` vs ケルビン検出 `0.20 mm`）を同一ネット名に混在させず、回路図上の論理部品 `NT*`（Reducer Pad）で明示的にネットを分離する。
   - PCB 上では `NT*` の両側それぞれに妥協のない `NetClass`（例：`POWER_2A min=1.20 mm`）を適用しつつ、`NT*` の 2 パッド間のみ EasyEDA Pro ネイティブの **橋接銅（`isBridgingCopper: true, networkList: [Net1, Net2]`）** で接続する。
2. **物理実体ゼロ・BOM/CPL コストゼロ**：
   - 基板上は **ソルダーマスク全面被覆・ペーストマスク開口ゼロ・シルク枠ゼロ** の純粋な銅箔パターンとなる。
   - 部品点数は増えず（`Add into BOM = no`）、CPL からも製造出図・監査パイプラインで除外する。
3. **貼り忘れ断線の構造的防止**：
   - EasyEDA Pro の仕様上、橋接銅はフットプリント内部には格納できない（[phase0_spike_report.md](../../../SANDBOX/Reducer_Pad/0_spikes/phase0_spike_report.md) 事実 6）。
   - そのため、PCB 側一括同期 CLI（[sync_reducer_pads.mjs](../tools/sync_reducer_pads.mjs)）と、未橋接を即 `FAIL` 判定する監査 CLI（[verify_reducer_pads.py](../tools/verify_reducer_pads.py)）を **ライブラリと不可分のセット** として運用する。

---

## 2. 標準ラインナップ（呼び径カタログ）

全 7 種を標準棚として提供する。UUID は `catalog.json` の名前空間から `uuid5` で決定論的に生成するため、再ビルドしても既存デバイスの UUID は完全維持される。

| Device Name | Footprint Name | Symbol | Wide 側幅 `W1` (Pin 1) | Thin 側幅 `W2` (Pin 2) | パッド長 `L1 / L2` | 中心間 `Pitch` | 生パッド間隙間 | 主な用途 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`ADX_RED_150_020`** | `ADX_FP_RED_150_020` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.20 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A 幹線 → ケルビン計測・微細ピン |
| **`ADX_RED_150_025`** | `ADX_FP_RED_150_025` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.25 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A 幹線 → 電圧分圧・LED・標準支線 |
| **`ADX_RED_150_030`** | `ADX_FP_RED_150_030` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.30 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A 幹線 → HotRod QFN 等の `0.30 mm` 大電流 IC ピン直結 |
| **`ADX_RED_150_040`** | `ADX_FP_RED_150_040` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.40 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A 幹線 → LDO 入力・中電流分岐 |
| **`ADX_RED_150_070`** | `ADX_FP_RED_150_070` | `ADX_SYM_REDUCER_2P` | `1.50 mm` | `0.70 mm` | `0.50 / 0.40 mm` | `1.40 mm` | `0.95 mm` | 2A 幹線 → Type-C VBUS（`0.70 mm` 並列 1A ピン）引出し |
| **`ADX_RED_040_020`** | `ADX_FP_RED_040_020` | `ADX_SYM_REDUCER_2P` | `0.40 mm` | `0.20 mm` | `0.40 / 0.35 mm` | `1.00 mm` | `0.625 mm` | `3V3` 幹線 → 細信号・狭小ピン |
| **`ADX_STAR_TIE_2P`** | `ADX_FP_STAR_TIE_2P` | `ADX_SYM_STARTIE_2P` | `0.50 mm` | `0.50 mm` | `0.45 / 0.45 mm` | `1.00 mm` | `0.55 mm` | `AGND ↔ DGND` 1 点接地・スター結線 |

### ジオメトリ設計根拠
- **生パッド間隙間 `>= 0.55 mm`**：橋接銅同期前（Pre-Place・人間配線中）に `POWER_2A` や `ANALOG_SENSE`（クリアランス `0.25〜0.30 mm`）と衝突しない十分な離隔を確保。
- **滑らかな台形テーパ**：`1.50 → 0.20 mm` を `Pitch = 1.40 mm` で絞るため片側テーパ角は約 `24.9°` となり、急峻な段差・電流集中が発生しない。
- **全体フットプリントサイズ**：最大でも `1.85 × 1.50 mm`（ほぼ 0603〜0805 相当）に収まり、シャント直下や IC 近傍へ無理なく配置可能。

---

## 3. シンボル・フットプリント・デバイス規約

### 3.1 ピン番号規約（厳守）
- **Pin 1（左、`x = -20` / PCB `x = -Pitch/2`）**：常に **Wide（太線・幹線側）**（シンボルピン名 `W`、Star-Tie は `A`）。
- **Pin 2（右、`x = +20` / PCB `x = +Pitch/2`）**：常に **Thin（細線・支線側）**（シンボルピン名 `T`、Star-Tie は `B`）。

### 3.2 シンボル意匠（`.esym`）
- `ADX_SYM_REDUCER_2P`：左が広く右が狭い紫枠の台形ボディ（`#8800AA` / 塗 `#F3E5F5`）。一目で太線側→細線側の向きが判別可能。
- `ADX_SYM_STARTIE_2P`：中央にくびれ／ダイヤを持つ対称ボディ（`#00695C` / 塗 `#E0F2F1`）。1 点接地・スター結線であることを視覚化。
- `Designator` は `NT?` をデフォルト表示。

### 3.3 フットプリント意匠（`.efoo`）
- **Layer 1（Top Layer）**：Pad 1（`RECT`, `L1 × W1`）と Pad 2（`RECT`, `L2 × W2`）の 2 パッドのみ（内蔵銅箔 `FILL` は置かない）。
- **ソルダーマスク ＆ ペーストマスク**：両パッドとも `topSolderExpansion = bottomSolderExpansion = topPasteExpansion = bottomPasteExpansion = -3937.008` mil を設定し、**Layer 7/8 への直描きペーストポリゴンは一切置かない**（Gerber `.GTS`/`.GBS`/`.GTP`/`.GBP` 開口 `0` を保証）。
- **シルク（Layer 3/4）**：一切置かない（シルクとレジストの干渉ゼロ）。
- **Assembly 層（Layer 9）**：人間が PCB GUI 上で向きと幅変換を一目で判別できるよう、台形（またはスター結線）の輪郭ガイド線と非表示 `Designator` を配置する。

### 3.4 デバイス属性（`device.json`）
全デバイスに以下を標準付与する：
- `"Add into BOM": "no"`（注：CLI 経由 `sch_PrimitiveComponent.create()` 時は API 既定値 `true` を上書きするため、必ず明示的に `addIntoBom = false` を渡すこと）
- `"Convert to PCB": "yes"`
- `"Designator": "NT?"`
- `"ADX_Type": "ReducerPad"`
- `"ADX_Category": "reducer" | "star_tie"`
- `"ADX_Wide_mm": "<W1>"` / `"ADX_Thin_mm": "<W2>"`

---

## 4. 橋接銅同期 ＆ 冪等性規約（`sync_reducer_pads.mjs`）

1. **対象識別**：PCB 上のコンポーネントのうち、フットプリント名が `ADX_FP_RED_*` / `ADX_FP_STAR_*` またはデバイス名／属性が `ADX_RED_*` / `ADX_STAR_TIE_*` / `ADX_Type=ReducerPad` に一致する全インスタンスを対象とする。
2. **台形ポリゴン計算**：ライブ PCB から各インスタンスの現在レイヤ（Top=`1` / Bottom=`2`）および Pad 1 / Pad 2 の実中心座標 `(x1, y1)`, `(x2, y2)` を取得し、軸ベクトルに直交する単位法線 `(nx, ny)` に沿って Pad 1 側半幅 `W1/2`・Pad 2 側半幅 `W2/2` の 4 頂点台形ポリゴンを計算する（任意回転角・裏面反転に自動追従）。
3. **ツール生成橋接銅の識別（人間作図保護・バージョン不変方式）**：
   - `sync_reducer_pads.mjs` は、検出した全 `NT*` の接続ネットペア集合 `{ {Pad1Net, Pad2Net} }` を算出し、`isBridgingCopper === true` かつ `networkList` がその集合に一致する `FILL` のみを管理対象として削除・再生成する（EasyEDA の保存時正規化に影響される独自フィールドやセンチネル線幅に依存しない）。
   - 人間が手動で配置した通常銅箔・ベタ・別ネット用の手動橋接銅には一切触れず、何度でも安全に最新位置へ再同期できる。
4. **DRC / Region Rule 保全**：`setDocumentSource()` の前後で現在の DRC ルール構成（`getCurrentRuleConfiguration`, `getNetRules`, `getRegionRules`）を退避・自動復元し、最後に `rebuildAllCopperRegions()` を実行する。

---

## 5. PBP 回路図・ネット命名・監査規約

- **リファレンス番号**：`NT` プレフィックス（例：`NT201`, `NT202` — 帰属ページの番号帯に合わせる）。
- **ページ帰属原則**：2 端子論理部品（3M Parent 非該当）として、原則 **「細い線を使う支線側ページの入口」** へ配置する。
- **支線ネット名サフィックス規約（推奨）**：
  - ケルビン計測：`*_SNS`（例：`VBUS_EFUSE_SNS`）
  - 電圧分圧：`*_DIV`（例：`VBUS_PROT_DIV`）
  - LDO・電源分岐：`*_LDO` / `*_BR`（例：`VBUS_PROT_LDO`）
  - LED 電源分岐：`*_LED`
- **必須監査ゲート（`verify_reducer_pads.py`）**：
  1. PCB 上の全 `NT*` に対して、同一レイヤ上に `isBridgingCopper: true` かつ `networkList` が `[Pad1Net, Pad2Net]` に一致する橋接銅が存在すること（1 件欠損で即 `FAIL`）。
  2. Gerber `.GTL`/`.GBL` に橋接銅ポリゴンが存在し、`.GTS`/`.GBS`/`.GTP`/`.GBP` に `NT*` の開口が `0` であること。
  3. BOM に `NT*` が含まれていないこと、および CPL 出力から `NT*` を除外した製造用 CPL CSV が生成・突合されていること。
