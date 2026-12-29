# ADX Short 001 — Two-Stage Snap Lock (Work in Progress)

- **フォーマット**: YouTube Shorts / X 縦動画（`1080 × 1920`, `30 fps`, H.264 + AAC 48kHz stereo）
- **コンセプト**: 「これが開発中の ADX だ！」— 完成品 PV ではなく、3D プリント原理試作（`v1_3slot`）の生の手触りと **M3 穴を使った 2 段ロック機構の気持ちよさ** を約 28〜32 秒で伝える。
- **サウンド設計**:
  - 元動画の鼻をすする音・机の低域ノイズを除去し、**実際の「カチッ！」音だけを抽出**して映像フレームと 1 フレーム単位で同期。
  - `DEV` の落ち着いた英語ナレーションを、**クリック音の直前に「間」を置いて**重ねる。
- **ビジュアル設計**: `ARLE.cc` トーン（`#12151C` 工業銘板 / `#F2E700` JIS CUD 黄 / `#FFFFFF` 白紙ラベル / `#00B06B` ロック完了緑）。

## 使用素材

- 元動画: `hardware/SANDBOX/Enclosure/v1_3slot/result/DJI_20261229073930_0015_D.MP4`
- 静止画: `hardware/SANDBOX/Enclosure/v1_3slot/result/adx_enclosure_v1_slot_front.jpg`, `adx_enclosure_v1_slot_top.jpg`
- 抽出 SFX (`sfx/`):
  - `click_slot3_stage1.wav`（元 `39.580s`〜`39.675s`, 95 ms, ハイパス 350 Hz, peak `-3.0 dB`）
  - `click_slot3_stage2.wav`（元 `43.095s`〜`43.210s`, 115 ms, ハイパス 300 Hz, peak `-2.0 dB`）
  - `click_slot2_stage1.wav` / `click_slot2_stage2.wav`（予備）
- ブランドロゴ: `brand/arle-cc/logo/arle-cc-white-transparent.png` ＋ D3 マーク

## 構成（シーケンス）

1. **Hook**：3 枚収まった筐体を持ち上げて傾ける（元 `44.6s〜47.8s`）＋ `L1`
2. **Board**：ADX 8858 基板を手に取って表裏を見せる（元 `02.0s〜05.6s`）＋ `L2`
3. **Stage 1**：中央スロットへ挿入（元 `34.6s〜40.2s`）→ `L3a` → **実音カチッ (`39.60s`)** → 手を離して自立ホールド（`39.9s` 付近スロー/静止）→ `L3b`
4. **Stage 2**：もう一度押し込み（元 `40.4s〜44.0s`）→ `L4a` → **実音カチッ！ (`43.12s`)** → `L4b`
5. **Next**：3 枚スロット正面写真 / 上面写真のゆっくりズーム（[memo.md](../../../../hardware/SANDBOX/Enclosure/v1_3slot/result/memo.md) の次課題）＋ `L5`
6. **Outro**：`ARLE.cc` ダーク銘板カード（`OPEN HARDWARE · IN DEVELOPMENT`）
