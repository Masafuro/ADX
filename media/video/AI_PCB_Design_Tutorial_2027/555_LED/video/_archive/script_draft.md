# 555_LED 英語ナレーション台本ドラフト（DEV 独白スタイル）

- **話者**: `DEV`（英語・一人称の独白／実験ログ風）
- **語り口のパターン**: 「私は〜しようと思った」→「私は Gemini に〜と頼んだ」→「Gemini が〜してくれた」
- **音声生成想定**: OmniVoice 直接呼び出し（`DEV.omnicast-voice.zip` / `lang="English"` / `speed=1.0`）
- **備考**: 英語行はそのまま TTS に渡せるよう、数字・記号は読み上げやすい表記に調整済み。

---

## S0｜ARLE.cc Opening Splash（3.0 秒・無言）
- **映像**: `splash_open.png`（[ARLE_VISUAL_TONE_AND_MANNER.md](../../../../ARLE_VISUAL_TONE_AND_MANNER.md) 準拠：漆黒 `#12151C` + 微細 24px 設計グリッド + JIS CUD 黄 `#F2E700` ヘアライン + `ARLE.cc` 白ロゴ + `AI PCB DESIGN TUTORIAL 2027`）
- **音声**: なし（フェードイン → 少しホールド → S1 へクロスフェード）

---

## S1｜Hook（導入・狙い）
- **映像**: `pcb_3d_top.png` ズーム → Antigravity 待機画面（`00:25:55` 一瞬インサートでも OK）
- **左ペイン**: タイトル `AI PCB Design Tutorial — 555 LED Test`

**EN (TTS)**:
> I want to try something simple today.
> I'm going to build a classic 555 timer LED blinker PCB — without opening EasyEDA once.
> This is a test run for my tutorial series, so let's see how far Gemini can take it.

**JA（確認用）**:
今日はシンプルなことを試してみようと思う。EasyEDA を一度も開かずに、定番の 555 タイマー LED 点滅基板を作る。チュートリアルシリーズのテスト回なので、Gemini がどこまでやれるか見てみよう。

---

## S2｜Plan（まずは計画だけ頼む）
- **映像**: `00:01:20`–`00:01:55`（プロンプト入力 → 提案表示）
- **左ペイン**: `1/4 PLAN` + スペックカード（`NE555P / 5V / ~1 Hz / 40×25 mm`）

**EN (TTS)**:
> I didn't want to jump straight into layout, so I asked Gemini to propose a plan first.
> Gemini suggested a through-hole NE555P, a five-volt two-pin header, and a blink rate of about one hertz on a 40 by 25 millimeter board.
> The math looked solid, so I gave it the go-ahead to build the schematic.

**JA（確認用）**:
いきなりレイアウトに入るのは嫌だったので、まずは Gemini に計画を出してもらうよう頼んだ。Gemini はスルーホールの NE555P、5V の 2 ピンヘッダ、40×25 mm 基板で約 1 Hz 点滅という案を出してくれた。計算も問題なさそうだったので、回路図作成へ進んでもらうことにした。

---

## S3｜Bridge Tip（ブリッジ起動忘れ・任意カット）
- **映像**: `00:03:10`–`00:03:30`
- **左ペイン**: `Tip: Start EasyEDA Bridge first`

**EN (TTS)**:
> Small hiccup right away.
> I forgot to start the EasyEDA bridge on Windows, so Gemini hit a connection error.
> I started the bridge, told Gemini to retry, and it picked right back up.

**JA（確認用）**:
さっそく小さなトラブルが起きた。Windows 側で EasyEDA ブリッジを起動し忘れていて、Gemini が接続エラーを出した。ブリッジを起動してリトライを頼んだら、そのまま再開してくれた。

---

## S4｜Schematic & ERC（回路図作成）
- **映像**: `00:04:40`–`00:11:30`（早送り → 完了画面 `1x`）
- **左ペイン**: `2/4 SCHEMATIC` + `schematic.png` + `ERC: 0 Errors / 0 Warnings`

**EN (TTS)**:
> I watched Gemini build the schematic using official LCSC through-hole parts.
> During the check, a duplicate net label warning popped up.
> Gemini recreated that wire cleanly on its own and ran strict ERC again.
> About six minutes in, it finished with zero errors and zero warnings.

**JA（確認用）**:
Gemini が公式の LCSC スルーホール部品を使って回路図を組んでいくのを見ていた。途中でネットラベル重複の警告が出たけど、Gemini が自分で配線をやり直して再度 strict ERC を走らせてくれた。だいたい 6 分で、エラー 0・警告 0 で完了した。

---

## S5｜PCB Layout & DRC（基板レイアウト・画像指定）
- **映像**: `00:12:40`–`00:22:10`（早送り → 完了画面 `1x`）
- **左ペイン**: `3/4 PCB LAYOUT` + `pcb_top.png` → `pcb_bottom.png` + `DRC: 0 Violations / 0 Vias`

**EN (TTS)**:
> For the PCB, I decided not to look at the EasyEDA UI at all.
> So I asked Gemini to lay out the two-layer board, add mounting holes and a ground pour, and export preview images for me to review.
> Nine minutes later, Gemini came back with a clean 40 by 25 millimeter layout — no vias needed, and strict DRC passed with zero violations.

**JA（確認用）**:
PCB では、EasyEDA の UI を一切見ないことに決めた。だから Gemini に、2 層基板のレイアウト・取付穴・GND ベタを入れて、確認用のプレビュー画像も書き出すよう頼んだ。9 分後、Gemini はビアなし・strict DRC 違反 0 の綺麗な 40×25 mm レイアウトを返してきた。

---

## S6｜Image Review & Self-Fixes（画像チェックと自己修正）
- **映像**: `00:23:45`–`00:26:00`（プレビュー画像が画面に並んでいるカット）
- **左ペイン**: `pcb_3d_top.png` + `pcb_3d_bottom.png` + 修正ハイライト 2 点

**EN (TTS)**:
> I wanted to catch any layout mistakes from the images alone.
> In fact, while inspecting the previews, Gemini already spotted a few issues itself.
> It rotated capacitor C1 so the polarity matched the timing node, fixed overlapping top silkscreen labels, and corrected a double-mirrored logo on the bottom layer.
> Looking at the final renders myself, everything reads clearly and the board looks genuinely clean.

**JA（確認用）**:
画像だけでレイアウトのミスがないか確認しようと思った。実際、プレビューをチェックしている間に Gemini が先にいくつかの問題を見つけて直してくれていた。コンデンサ C1 を回転させて極性を合わせ、表面シルクの重なりを直し、裏面ロゴの二重ミラーも修正済み。最終レンダーを自分の目で見ても、文字は読みやすいし基板もかなり綺麗にまとまっている。

---

## S7｜Output Files & JLCPCB Sample Ad（出力＋サンプル広告枠）
- **映像**: `00:25:55`–`00:27:40`（`~27:00` の `vscode-pdf` 画面はカット）
- **左ペイン**: `4/4 OUTPUT` + **`[SAMPLE AD] JLCPCB`** バナー枠 + `#PR` バッジ

**EN (TTS)**:
> Next, I asked Gemini to export the full manufacturing package.
> It saved the Gerber zip, BOM, pick-and-place CPL, review PDFs, and a 9.4 megabyte 3D STEP file.
> Next step would be uploading these files to JLCPCB for fabrication.
> Just a note for this test video: this is a sample sponsor slot to preview how we'll integrate PR mentions in the series.

**JA（確認用）**:
次に Gemini へ製造パッケージ一式の書き出しを頼んだ。Gerber の zip、BOM、CPL（配置座標）、レビュー用 PDF、それに 9.4 MB の 3D STEP ファイルが出力された。次のステップはこれらを JLCPCB にアップロードして製造に出すこと。なおこのテスト動画では、シリーズで PR 枠をどう見せるかのサンプルとしてここに入れている。

---

## S8｜Outro（締め）
- **映像**: `pcb_3d_top.png` + `pcb_top.png` 分割／フェードアウト
- **左ペイン**: サマリ（`Total Time: ~26 min` / `EasyEDA UI Opened: 0` / `Next: AT16 UNO`）

**EN (TTS)**:
> So that was the whole experiment.
> From my first prompt to verified manufacturing files took about twenty-six minutes — and I never opened EasyEDA once.
> The workflow actually works surprisingly well.
> Next time, I'll push this setup further with a real microcontroller board. Thanks for watching.

**JA（確認用）**:
今回の実験はこんな感じだった。最初のプロンプトから検証済みの製造ファイルまで約 26 分、EasyEDA は一度も開いていない。このワークフロー、思った以上にちゃんと機能している。次回はこの環境でもっと本格的なマイコン基板に挑戦する予定。ご視聴ありがとう。

---

## S9｜ARLE.cc Closing Splash（3.5〜4.0 秒・無言）
- **映像**: `splash_close.png`（漆黒 `#12151C` + `#F2E700` ヘアライン + `ARLE.cc` 白ロゴ + `THE WORKING ARDUINO` + `https://arle.cc` + `NEXT: AT16 UNO`）
- **音声**: なし（S8 終わりから余韻フェードアウト）

---

## 確認メモ
- 総語数: 約 **385 語** → `DEV`（`speed=1.0`）でおおよそ **2 分 30 秒〜2 分 50 秒**（ポーズ込み）に着地する見込み。
- 気になる言い回し・追加したい一言があれば、このファイルをそのまま調整して確定 → すぐ OmniVoice 直叩きで `S1〜S8.wav` を生成します。
