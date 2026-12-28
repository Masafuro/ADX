# Episode 10 Metadata — Title & Description
*Target Script:* [../episodes/ep10_verso2_200_dollar_coupon.md](../episodes/ep10_verso2_200_dollar_coupon.md)

---

## Target SEO Keywords
* `AI PCB Design` / `PCB Design` / `PCBA`
* `Multimeter` / `USB Isolation` / `Mixed-Signal PCB`
* `EasyEDA` / `EasyEDA Spark` / `JLCPCB`
* `Andon` / `Android OTG` / `Hardware Economics`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・77文字）
```text
Ep. 10: A 7-Hour AI PCB Design Sprint for a Free Coupon—And a $200 Multimeter
```

### サブ案 1（クーポン＆画面なしオチ重視・81文字）
```text
Ep. 10: I Chased a Free PCB Coupon With AI—And Built a $200 Screenless Multimeter
```

### サブ案 2（途中停止＆引き算フック重視・83文字）
```text
Ep. 10: Why I Killed My AI PCB Design Mid-Flight—Then Built a $200 Multimeter in 7h
```

---

## Description — Podcast 向け短縮版（実文字数 555文字 / CRLF換算 557文字）

```text
I missed a free EasyEDA Spark coupon on my last board—so I launched a 7-hour AI PCB design sprint to earn one. Episode 10 follows how I killed a 40-page multimeter mid-flight, stripped it down to a 2-terminal, 2.5kV USB-isolated Android multimeter (VERSO-2), hit 4 real Andon stops from 9:03 AM to 3:59 PM, and laughed out loud at a $200 JLCPCB PCBA quote for 2 boards.

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> 前回の基板で EasyEDA Spark の無料クーポンを取り損ねた悔しさから、クーポン目当ての7時間 AI PCB 設計スプリントを始めてしまった。第10話では、40ページ超の多機能マルチメータを回路図の途中で自らの手で殺し、2端子・2.5kV USB絶縁の Android マルチメータ（VERSO-2）へ引き算して 9:03〜15:59 の間に4回の本物アンドン停止を経て完走――そして JLCPCB PCBA「2枚で$200」の見積もりに爆笑した顛末をお届けします。
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
Right after placing my JLCPCB order for ADX CORE-U, I realized ordering first disqualifies you from an EasyEDA Spark manufacturing coupon. So with the deadline closing in, I fired up our Gemini 4 Neon + EasyEDA Pro MCP pipeline for a quick side project—and ended up on a 7-hour hardware rollercoaster that ended in a $200 punchline.

In Episode 10, we unpack the real timeline behind VERSO-2, a screenless, dial-less, battery-less Android OTG smart multimeter:
- Knowing Your AI Pipeline's Complexity Ceiling: Why I got cocky with a 40+ page Swiss Army knife (VERSO-4: scope + DMM + logic analyzer + AWG) and pulled the ultimate Andon cord to kill it midway through schematics
- Design by Subtraction (VERSO-2): Stripping everything down to 2 terminals (V/Ω + COM), a 2.5 kVrms / 6.0 mm USB galvanic isolation moat, and a 24-bit single-supply (+3.3V) ±60V DC front-end
- The December 5th 7-Hour Sprint (09:03 AM -> 03:59 PM): Software verified on a real Raspberry Pi Pico + Kotlin Android OTG app at 08:08 AM (20 Hz, 274 samples, 0 dropped frames), followed by Gate 0 through Gate 9 JLCPCB release in 6 hours and 56 minutes—with 0 Live DRC errors and a 4-layer binary Gerber isolation audit
- Why It Didn't Crash Like Episode 8: Four real Andon stops along the way—killing a slow polymer PTC fuse at G0, catching an overheating 5.1V Zener, doubled 54Ω USB termination, and weak SMD banana pads at G2, spotting USB_CC1 crossing a net-tie keepout by eye at G5, and formally unfreezing G5 into G5.1 when G6 caught 5 trapped capacitor GND pads
- The $200 Reality Check: Uploading the Spark 2-board PCBA limit to JLCPCB and getting quoted $200 ($100/board) for a screenless "entry-level" tester—proving AI can shrink a month of engineering into an afternoon, but it still can't shrink Shenzhen's Extended feeder setup fees and small-batch economics

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
