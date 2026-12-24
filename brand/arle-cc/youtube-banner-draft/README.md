<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ARLE.cc YouTube Banner Draft — Low-Angle Box + Black PCB (`B`)

- **ステータス**: 採用案（`youtube-banner-draft/` に整理済み）
- **決定日**: 2026-12-23
- **対応アイコン**: [`../youtube-mark-draft/`](../youtube-mark-draft/README.md)（`D3` コーナーフィレット＋マウントホール）

---

## 1. コンセプトと仕様

- **構図**：YouTube の PC 表示帯（`2560 × 423 px`）およびスマホ安全領域（`1546 × 423 px`）に収まるよう、**水平一列** に要素を配置。
  - **左**：ボケ味のアルミ筐体＋精密ノギス（`Open Enclosure`）
  - **中央**：`D3` シンボルマーク ＋ `ARLE.cc` ワードマーク ＋ `OPEN BOARD. OPEN ENCLOSURE. OPEN CONTROL.`
  - **右**：角丸・ENIG 金マウントホール付きのマットブラック基板（`Open Board`）— チャンネルアイコン `D3` と視覚的にリンク
- **出力サイズ**：`2560 × 1440 px`（PNG、YouTube 公式推奨サイズ）
- **カラー調整**：背景の明るさ `0.86` / コントラスト `1.08` / 暗幕オーバーレイ `rgba(10, 13, 18, 42/255)`、ロゴ `#F8FAFC`、タグライン `#CBD5E1`
- **背景ビジュアル記名**：`background_lowangle_pcb_raw.jpg` は情景ビジュアル（`Gemini (Nano Banana) with Masafuro, 2026-12-23`）。将来、実機基板が届いたら同構図で撮影した写真へ差し替え可能。

---

## 2. ファイル一覧

| ファイル | 用途 |
| :--- | :--- |
| [arle_cc_youtube_banner_2560x1440.png](arle_cc_youtube_banner_2560x1440.png) | **YouTube アップロード用本番画像**（`2560 × 1440 px`） |
| [background_lowangle_pcb_raw.jpg](background_lowangle_pcb_raw.jpg) | 文字・ロゴなしの背景元画像（再合成・改訂用） |
| [compose_banner.py](compose_banner.py) | 再生成スクリプト（タグライン・配置調整・背景写真差し替え用） |
| [sheet_09_banner_brainstorm.png](sheet_09_banner_brainstorm.png) | 検討アーカイブ 1（初期 6 案比較） |
| [sheet_11_final_banner_options.png](sheet_11_final_banner_options.png) | 検討アーカイブ 2（黒基板が PC 帯に収まる最終 4 案比較） |

### 再生成コマンド

```bash
python3 brand/arle-cc/youtube-banner-draft/compose_banner.py
```

（タグラインや背景画像を変える場合は `compose_banner.py` 先頭の定数を編集して実行してください。）

---

## 3. 今後のチェック項目（任意）

- [ ] YouTube への仮アップロードで PC・スマホ・タブレット実機の見切れ確認
- [ ] 実機基板（`CORE-U` / `Reference CARD` 等）のローアングル撮影後、`background_lowangle_pcb_raw.jpg` を実写へ差し替えるか検討
