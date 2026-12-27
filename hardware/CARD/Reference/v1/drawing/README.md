<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX 8858 Form Factor v0.2 — 筐体設計 リファレンス図面

筐体設計者向けの最小構成リファレンス図面（現行標準 `8858 Form Factor v0.2` 準拠）です。  
仕様書正本: [8858 Form Factor 仕様書](../../../../docs/ja/8858_formfactor.md)

## 収録ファイル

| ファイル | 用途 | 尺度・原点 |
| :--- | :--- | :--- |
| `adx_8858_v02_enclosure_ref.svg` | 編集・Web 掲載用ベクタ図面 | A4 横 `1:1`（mm） |
| `adx_8858_v02_enclosure_ref.pdf` | 印刷・配布用ベクタ PDF（`50 mm` スケールバー付） | A4 横 `1:1`（`297 × 210 mm`） |
| `adx_8858_v02_enclosure_ref.png` | プレビュー画像 | — |
| `adx_8858_v02_enclosure_ref.dxf` | 2D CAD 取込用（AutoCAD R12 ASCII DXF） | **`1:1`（mm）/ 原点 = 基板中心 `(0, 0)`** |
| `generate_8858_ref_drawing.py` | 上記一式の単一ソース生成スクリプト | — |

## 筐体設計の 4 大基本寸法

1. **外形**: **`88.0 × 58.0 mm`**（四隅 `R4.0`、直線辺 `80.0 × 50.0 mm`、中心から `±44.0 × ±29.0`）
2. **ネジ穴**: ピッチ **`76.0 × 46.0 mm`**（中心から `±38.0 × ±23.0`）、**M3（`Φ3.30 mm` NPTH / 推奨座金 `Φ7.0`・座面禁止 `Φ10.0`）**
3. **IDC 逃がし**: 上辺から **`+25.5 mm`** × 幅 `45.0 mm`（本体 `+3.5` / 閉ラッチ `+14.4` / 推奨空間 `+27.0`）
4. **基板厚み**: **`t = 1.6 mm`**（参考高さ: 上面嵌合 `~10.0 mm` / 下面リード突出 `≤ 3.0 mm`）

## DXF レイヤー構成（原点 = 基板中心 `(0, 0)`）

| レイヤー名 | 線種 | 内容 |
| :--- | :--- | :--- |
| `OUTLINE` | 実線 | 基板外形 `88.0 × 58.0 mm`・四隅 `R4.0`（`LINE` × 4 + `ARC` × 4、閉ループ） |
| `M3_HOLES` | 実線 | M3 取付穴 `Φ3.30 mm` × 4（`(±38.0, ±23.0)`） |
| `M3_WASHER_7MM` | 破線 | 推奨 M3 平ワッシャ外径 `Φ7.00 mm` × 4 |
| `M3_KEEPOUT_10MM` | 破線 | M3 座面・スペーサー禁止円 `Φ10.00 mm` × 4 |
| `IDC_BODY` | 実線 | 20P Right-Angle IDC 本体外形（`C221002` 基準、`44.96 mm` 幅） |
| `IDC_ESCAPE` | 破線 | IDC 逃がし領域（上辺 `+25.5 mm` まで、ラッチ `+14.4 mm` 参考線付） |
| `CARD_GUIDE` | 破線 | 左右カードガイド係合帯（`3.0 × 50.0 mm`） |
| `CENTERLINES` | 一点鎖線 | 基板中心軸（`X = 0`, `Y = 0`） |
| `NOTES` | 実線 | 単位・原点・逃がし寸法の英語テキスト注記 |

> **原点の違いについて**: PCB 仕様書（`8858_formfactor.md`）は左下仮想交点 `(0, 0)` 基準ですが、筐体 CAD では対称設計がしやすい **基板中心 `(0, 0)`** 基準で DXF を出力しています（換算: `X_dxf = X_pcb - 44.0`, `Y_dxf = Y_pcb - 29.0`）。

## 再生成方法

```bash
python3 hardware/CARD/Reference/v1/drawing/generate_8858_ref_drawing.py
```

依存: `python3`, `typst`, `PyMuPDF`（プレビュー PNG 出力用）。
