# 555_LED テスト動画 制作計画（video_plan.md）

- **作成日**: 2026-12-22
- **目的**: 「OBS 収録 → OmniVoice 直接音声生成 → ffmpeg 自動合成＋SRT 字幕」のエンドツーエンド・パイプラインを **1 本丸ごと実験検証**する。
- **元動画**: `2026-12-22 08-11-46.mkv`（1920×1080 / 60 fps / H.264 / `00:27:42.5` / 78 MB）
- **静止画素材**: `../preview/`（`schematic.png`, `pcb_top.png`, `pcb_bottom.png`, `pcb_3d_top.png`, `pcb_3d_bottom.png`）
- **音声**: OmniVoice Gradio API（`http://192.168.68.5:8000` / `/_clone_fn`）を **直接呼び出し**（`DEV.omnicast-voice.zip` の `ref_audio.wav` / `lang="English"` / `speed=1.0`）
- **ブランド資産**: `logo/arle-cc-white-transparent.png`（`3974×1145` RGBA）＋ [ARLE_VISUAL_TONE_AND_MANNER.md](../../../../ARLE_VISUAL_TONE_AND_MANNER.md) 準拠（漆黒 `#12151C` × 白 `#FFFFFF` × JIS CUD 黄 `#F2E700`）
- **目標尺**: **約 2 分 40 秒〜3 分 05 秒**（ARLE.cc スプラッシュ前後込み／1920×1080, 30 fps または 60 fps, H.264 + AAC, 英語 SRT 字幕付き）

---

## 1. 映像レビューで分かった編集方針（コンタクトシート確認済み）

1. **`WIN + Tab` の映り込み**: 確認した全 18 ポイントで Antigravity IDE ウィンドウ単体のみが綺麗に録画されており、Windows メニュー等の漏れなし。
2. **画面左 2/3 が前半〜中盤で空いている問題 → むしろ武器にする！**
   - `00:00`〜`00:22` は右側のチャット欄に全情報が集約され、左 2/3 は暗い余白。
   - ここに **タイトルカード / 工程ステップ表示 / JLCPCB サンプル広告枠 / 回路図・PCB・3D プレビュー画像** をオーバーレイすることで、視認性と動画の密度を一気に上げる。
3. **カットする箇所**:
   - `~27:00` の `vscode-pdf` 拡張機能表示（本編に不要）
   - 長い待機区間（早送り `4x〜8x` またはカットで圧縮）
   - `00:00:45` の `"Good to see you, furukawa."` 表示は冒頭タイトルまたは短カットで開始位置を調整すればOK。
4. **JLCPCB サンプル広告枠**（`../memo.md` 要件）:
   - 製造ファイル出力〜締めのあたり（または冒頭〜中盤の 10〜12 秒）に **サンプルの PR / スポンサー枠**（`#PR` / `"Sample Sponsor Slot — JLCPCB"`）を試験的に差し込む。本番の掲載ルールが決まり次第そのまま差し替え可能にする。

---

## 2. シーン構成（詳細は [script_draft.md](script_draft.md)）

> 秒数は仮目安。実装時は **OmniVoice が生成した各 WAV の実尺（`ffprobe`）を正本** にして、各映像カットの尺／倍速を自動合わせする。

| # | シーン | 元動画 / 素材 | 映像処理 | 左ペイン / 演出 | 備考 |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **S0** | **ARLE.cc Opening** | `build/assets/splash_open.png` | 3.0 s フェードイン→アウト | 漆黒 `#12151C` + 24px 設計グリッド + `#F2E700` 細線 + `ARLE.cc` 白ロゴ | 無言オープニング |
| **S1** | **Hook** | `pcb_3d_top.png` ズーム + `00:25:55` | 音声実尺 | タイトル：`AI PCB Design Tutorial — 555 LED Test` | DEV 独白導入 |
| **S2** | **Plan** | `00:01:20`–`00:01:55` | 早送り / 要点カット | `1/4 PLAN` + 主要スペックカード | 計画提案 |
| **S3** | **Bridge Tip（任意）** | `00:03:10`–`00:03:30` | 短尺 1x | `Tip: Start EasyEDA Bridge` | リアル Tips |
| **S4** | **Schematic & ERC** | `00:04:40`–`00:11:30` | 早送り → 完了 `1x` | `2/4 SCHEMATIC` + `schematic.png` + `ERC 0/0` | 自己修正紹介 |
| **S5** | **PCB Layout & DRC** | `00:12:40`–`00:22:10` | 早送り → 完了 `1x` | `3/4 PCB LAYOUT` + `pcb_top.png` → `pcb_bottom.png` + `DRC 0/0` | EasyEDA 非表示縛り |
| **S6** | **Image Review & Fixes** | `00:23:45`–`00:26:00` | `1x` + プレビュー切替 | `pcb_3d_top.png` + `pcb_3d_bottom.png` + 修正ポイント | C1 / 二重ミラー |
| **S7** | **Files + JLCPCB Sample** | `00:25:55`–`00:27:40`（`~27:00` カット） | `1x` + 出力一覧 | `4/4 OUTPUT` + **`[SAMPLE AD] JLCPCB`** + `#PR` | PR 枠テスト |
| **S8** | **Outro** | `pcb_3d_top.png` + `pcb_top.png` 分割 | 音声実尺 | `Total Time: ~26 min` / `UI Touched: 0` / `Next: AT16 UNO` | DEV まとめ |
| **S9** | **ARLE.cc Closing** | `build/assets/splash_close.png` | 3.5–4.0 s フェードイン→アウト | 漆黒 `#12151C` + `#F2E700` 細線 + `ARLE.cc` 白ロゴ + `https://arle.cc` | 余韻フェードアウト |

*(S0〜S9 合計目安: 約 **2 分 40 秒〜3 分 05 秒**)*

---

## 3. 技術パイプライン（全自動・OmniCast GUI 不要）

```text
DEV.omnicast-voice.zip (ref_audio.wav)
        │
        ▼
  script_segments.json  ──►  build_audio.py  ──►  http://192.168.68.5:8000 (/_clone_fn)
                                  │
                                  ▼
                         build/audio/S1..S8.wav + durations.json
                                  │
                                  ├──► build/subtitles_en.srt（実尺ベースで自動生成）
                                  └──► build_video.py (ffmpeg)
                                           │
                                           ▼
                                  build/555_LED_test_en.mp4 (+ .srt)
```

### 実装構成（`video/build/` は生成物置き場）
- `script_segments.json`: 各シーン（S1〜S8）の英語テキスト・ポーズ・元動画 in/out・オーバーレイ指定
- `build_audio.py`:
  - `OmniCast/.venv` の `gradio_client` を利用（または `OmniCast/src/omnicast/omnivoice.py` の `GradioOmniVoiceClient` を再利用！）
  - `DEV.omnicast-voice.zip` から `ref_audio.wav` を一時展開して `/_clone_fn` を直接呼び出し、`S1.wav`〜`S8.wav` を生成
  - `ffprobe` で各 WAV の実尺を取得し、`durations.json` と `subtitles_en.srt` を出力
- `build_video.py`:
  - `ffmpeg` で元 MKV の指定区間を切り出し／倍速し、生成音声の実尺にぴったりフィット
  - 左ペインへプレビュー画像・ステップバッジ・サンプル JLCPCB 枠を合成（Pillow で PNG オーバーレイカードを作って `overlay` すれば日本語フォント事故ゼロで超綺麗！）
  - 全シーンを結合し、`subtitles_en.srt` をソフト字幕＆オプションで焼き込み版も出力

---

## 4. 着手前に確認したいこと

1. **構成・尺**: 上記 S1〜S8（約 2 分 40 秒）で OK？（`S3: ブリッジ起動エラーのひとネタ` は入れる / カット？）
2. **JLCPCB サンプル枠**: 上の S7 くらいの軽い表現（`[SAMPLE AD] JLCPCB` + `#PR`）で仮置きして OK？
3. **字幕**: **ソフト字幕（SRT 同梱）**＋**英語焼き込み版**の両方出すか、どちらか片方でいいか？
4. **出力ファイル名・公開注意**: `video/build/` に中間生成物を置いて、`DEV` の `ref_audio.wav` 自体は公開リポジトリ側にコピーしない運用で OK？

*(OK をもらえたら、すぐ OmniVoice 直叩きで `S1〜S8.wav` を生成 → 動画合成まで一気に走らせます！)*
