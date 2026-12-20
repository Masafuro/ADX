<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB 発注・実装チェックリスト（`CORE-CX5_v2`）

## 1. アップロード対象ファイル

| ファイル | 用途 | 仕様 |
| :--- | :--- | :--- |
| `ADX_CORE_CX5_v2_gerber.zip` | PCB 製造データ | 2 層 `88.0 × 58.0 mm` (`R=4.0 mm`), `16` ファイル, `copper_lock_sha256: f9d7826d87ba415f...` |
| `ADX_CORE_CX5_v2_bom_jlcpcb.csv` | PCBA BOM | カンマ区切り UTF-8 CSV（`20` 行 / `34` 点, `NT*` 混入 `0`, `Basic 10` / `Extended 10`） |
| `ADX_CORE_CX5_v2_cpl_jlcpcb.csv` | PCBA 座標（CPL） | 5 列標準 CSV（`Designator,Mid X,Mid Y,Layer,Rotation`, 全 `34` 点 `Top` のみ） |
| `Sandbox_ADX_CORE_CX5_v2_final.epro` | CAD 原本スナップショット | EasyEDA Pro 再現・保全用アーカイブ（発注画面への投入不要） |

## 2. PCB 製造設定（必ず確認）

- **Layers**: `2`
- **Dimensions**: `88.0 × 58.0 mm`
- **Thickness**: `1.6 mm`
- **Copper Weight**: `1 oz`
- **Surface Finish**: **`OSP`**（※ `QFN-28 0.4 mm` ピッチの平坦性確保のため **HASL 不可**）
- **Solder Mask**: Green（任意）／ **Silkscreen**: White
- **工場注文番号（`Remove Order Number` / `JLCJLCJLCJLC`）**:
  - 残す場合は裏面 **`FAB ID ZONE (14×3 mm)`** 付近を想定（ガーバー本体にはベンダー固有文字列焼込なし）。
  - 不要な場合は JLCPCB の `Remove Order Number` を選択。
- **`Mark on PCB`（ユーザー任意 2D バーコード — 注文番号とは別機能）**:
  - 表面（Top `L3`）`M4` 位置 `(82.0, 14.0) mm` に **`5.0 × 5.0 mm` ベタ塗り正方形（1 か所のみ・裏面撤去済）** を配置済。
  - 利用時は **`Specify Position`** ＋ **`2D Barcode only`**（`5 × 5 mm`、DataMatrix または QR）を選択すること。
  - ※ **`2D Barcode & Serial Number` は直下のシリアル文字が `MH3` M3 ワッシャ円（`Y=9.5 mm`）に干渉するため不可**。
  - ※ オフ時・他社発注時は白ベタ四角（油性メモ枠として流用可）として印刷されます。
- **Via Covering**: Tented（データ上 `106/106` 両面テンティング済）

## 3. PCBA 実装設定・確認ポイント（独立監査 Advisory 反映）

1. **Assembly Side**: `Top Side`（片面実装・裏面 `.GBP` なし）
2. **Economic PCBA vs Standard PCBA / TH 混載確認**:
   - 純 TH: `CN1001` (`C9144`, 20P)、`J1101` (`C2905435`, 1×4P)
   - SMD + TH 固定脚混載 (`SMD=No` 判定): `J0101` (`C52711237`)、`J0501` (`C36936538`)、`SW0801`/`SW0901` (`C720474`)
   - SMD + NPTH ペグ: `SW0301` (`C431540`)
   - 見積画面で **TH はんだ追加料金・対応区分（Economic / Standard）** を確認してください。
3. **部品向きの 3D / SMT プレビュー目視確認（必須）**:
   - EasyEDA Pro と JLCPCB ライブラリで `90°`/`180°` オフセット差が生じる場合があるため、発注前に必ず **以下を拡大目視確認**：
     - **`U0701`** (`CH32X035G8U6`, `QFN-28 0.4 mm`, `rot=90°`, Pin 1 ドット右下)
     - **`U0201`** (`SY6280AAAC`, `TSOT-23-5`, `rot=180°`)
     - **`U0401`** (`ME6211C33M5G-N`, `SOT-23-5`, `rot=90°`)
     - **`U0601`** (`USBLC6-2SC6`, `SOT-23-6`, `rot=0°`)
     - **`LED0401`** (`rot=180°`)、`LED0701`/`LED0702` (`rot=0°`)
     - **`J0101` / `J0501`** (`rot=0°`)
4. **細線シルク / ステンシル確認**:
   - `U0701` のベンダー標準フットプリント角マーク `10` 線分（`0.10 mm`）は JLCPCB 最小シルク幅（`0.15 mm`）未満のため薄れ・省略の可能性あり（ユーザー作成シルクは全数 `≥ 0.15 mm`、機能影響ゼロ）。
   - `U0701` EPAD のペースト開口（`.GTP`）を DFM プレビューで確認してください。
5. **OSP 保管注意**:
   - TH コネクタを未実装で納品して後日手はんだする場合、OSP 表面の酸化を抑えるため防湿袋未開封のまま早めに実装してください。
