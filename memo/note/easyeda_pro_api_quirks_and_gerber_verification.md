<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# EasyEDA Pro（V4.1.105）自動操作・検証時の実測挙動メモ（API 落とし穴とガーバー直接描画標準）

- **記録日**: `2027-01-01`
- **検証環境**: `JLCEDA Pro / EasyEDA Pro V4.1.105`（Windows ブリッジ ＋ Ubuntu MCP `invoke`）
- **発見元プロジェクト**: `ADX Carrier for QT Py`（`8858 Form Factor v0.2`・ANDON 開発 `G0–G8`）

---

## 1. 最重要知見：`getCurrentRenderedAreaImage()` による単層スクショの罠

### 実測された現象
`ADX Carrier for QT Py` の Gate `G8`（シルクスクリーン検証）にて、表面（`Top Silkscreen`, Layer 3）と裏面（`Bottom Silkscreen`, Layer 4）をそれぞれ単独でスクリーンショット撮影しようとした際、以下の 2 つのズレが同時に発生した。

1. **`setLayerInvisible()` の描画非反映**:
   - `eda.pcb_Layer.setLayerInvisible(4)` 等を呼び出した直後に `eda.pcb_Layer.getAllLayers()` で確認すると、反対側レイヤーは確かに **`layerStatus = 2 (HIDDEN)`** に変わっている。
   - **にもかかわらず**、`eda.dmt_EditorControl.getCurrentRenderedAreaImage()` が返す画像には、非表示にしたはずの反対側レイヤーまで **全層重ね描きされたまま** 出力された。
2. **アクティブ層ハイライトの 1 ステップ遅延（Stale Frame Capture）**:
   - `selectLayer(3)` や `selectLayer(4)` の `await` 完了は「エディタ内部モデルの状態遷移」であり、WebGL キャンバスの再描画完了を待たない。
   - さらに空読み `getCurrentRenderedAreaImage()` を 1 回挟んでも、直前フレームのアクティブ層ハイライトが残り、**Top 用ファイルに Bottom（緑）が前面強調された画面、Bottom 反転用ファイルに Top（黄）が前面強調された鏡文字画面が写る**（「表裏が逆転したように見える」）現象が再現した。

### 結論・今後の標準ルール（ガーバー直接描画概念）
- **エディタの画面スクショ（`getCurrentRenderedAreaImage()`）は「単層分離の証拠」に使ってはならない。**
- 表面／裏面の層分離・反転向き・ロゴ品質・パッド離隔の公式検証は、**`eda.pcb_ManufactureData.getGerberFile()` で取得した実製造ガーバー（`GTL + GTO + GKO` および `GBL + GBO + GKO` + `DRL`）を直接パース／レンダリングする方式**を SSOT（真実のソース）とする。
- 実基板のプリミティブ所属確認を軽量に行いたい場合は、`eda.pcb_PrimitiveString.getAll()` / `pcb_PrimitiveImage.getAll()` の `getState_Layer()` を Read-Only で集計する。

---

## 2. EasyEDA Pro V4.1.105 その他の実測挙動・注意点

| 項目 | 実測された挙動・落とし穴 | 推奨する回避策・標準手順 |
| :--- | :--- | :--- |
| **GND パッド上の黄色 `×` バッジ** | PCB 画面上で全 GND パッドに黄色い `×` が表示されることがある | エラーでも未接続でもない。**「ラッツネスト非表示設定のネット」を示す UI バッジ**（ガーバーには出力されない）。実導通は厳格 DRC `eda.pcb_Drc.check(true, true, true)` と拡大サーマルスポーク目視で確認する。 |
| **PCB ピン座標取得メソッド名** | `getAllPadsByPrimitiveId()` ではなく **`getAllPinsByPrimitiveId()`** | 配線・監査時は必ず `eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)` で実測座標・ネット名を取得する。 |
| **ダイオード / LED の 1 番ピン極性逆転** | 部品ライブラリにより 1 番ピン定義が逆転する実例あり（例：`C2297`/`C2296` LED は `Pin1 = A(+)`, `Pin2 = K(-)`、一方 `C2980406` SMF6.0A TVS は `Pin1 = C(カソード)`, `Pin2 = A(アノード)`） | 部品配置・回転角を決める前に、必ず `getAllPinsByPrimitiveId()` で各ピンの実ネット名・実座標をプローブして確定する。 |
| **`invoke` 60 秒タイムアウト後の残存実行** | 大量プリミティブ生成で MCP 側が 60 秒タイムアウトしても、EasyEDA レンダラ側では処理が裏で完走することがある | 重い処理は 8〜20 件単位のバッチへ分割し、再構築スクリプトは必ず先頭で対象プリミティブをクリーンアップする **冪等設計** にする。 |
| **Bottom 層（Layer 4）の画像アンカー** | `eda.pcb_PrimitiveImage.create(..., layer=4, ...)` は EasyEDA 側で自動水平ミラーされる | 裏面正視（Back View）の左端座標 `x_back_left` に置きたい場合、PCB-Top 座標系では **`X = (board_width - x_back_left)`**、Y は画像上端 `y_bottom + height` を指定する。最終向きは必ず `GBO` 実ガーバー反転描画で確認する。 |
| **ベクターフォントの文字種制約** | EasyEDA 標準 `default` ベクターフォントでは `▲` / `▼` 等の Unicode 記号が欠落・文字化けする恐れがある | シルク文字列は純 ASCII（`P1`, `USB-C`, `<->`, `<=` 等）に統一し、矢印・三角マークは `pcb_PrimitivePolyline`（3 頂点ベクター図形）で直接描画する。 |
| **ティアドロップ API 不在** | V4.1.105 の公開 `eda.pcb_*` API にティアドロップ生成プリミティブは存在しない | SMD コネクタ（例：QT Py ピンソケット）の機械強度は、広面積パッド＋電源太線＋専用 GND アンカービア＋外周ステッチングビア＋表裏対称ベタ GND で確保する。 |
| **LCSC データシート直取得の制限** | `sys_ClientUrl.request` で `www.lcsc.com/datasheet/...` を叩くと HTML リダイレクト／Cloudflare 画面が返る場合がある | 部品寸法・パッド形状は `eda.lib_Footprint.getGeometry()` および `eda.lib_Device.getByLcscIds()` から直接取得する。 |
