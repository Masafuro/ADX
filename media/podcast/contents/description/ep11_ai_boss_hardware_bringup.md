# Episode 11 Metadata — Title & Description
*Target Script:* [../episodes/ep11_ai_boss_hardware_bringup.md](../episodes/ep11_ai_boss_hardware_bringup.md)

---

## Target SEO Keywords
* `AI Hardware` / `AI-Friendly Microcontroller` / `Microcontroller`
* `Hardware Bring-Up` / `Embedded Debugging`
* `Arduino IDE` / `MCP` (Model Context Protocol)
* `Current Sensing` / `eFuse` / `PWM Fan`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・77文字）
```text
Ep. 11: I Let AI Be My Boss on Hardware Bring-Up—Zero Arduino IDE (MCP & MCU)
```

### サブ案 1（AI-Friendly 基板の時代フォーカス・81文字）
```text
Ep. 11: The Era of AI-Friendly Microcontroller Boards—Debugging Hardware Over MCP
```

### サブ案 2（目隠しデバッグ対比フォーカス・80文字）
```text
Ep. 11: Stop Making AI Debug Blind—Why Microcontrollers Need Built-In Eyes (MCP)
```

---

## Description — Podcast 向け短縮版（実文字数 554文字 / CRLF換算 556文字）

```text
Everyone says never work for AI—so when my custom microcontroller arrived, I let AI be my Boss on hardware bring-up over coffee. Zero Arduino IDE, zero code written. Over MCP, built-in VBUS/IBUS sensing and an eFuse gave AI real eyes: catching a 163 mA dead speaker in 5s, stopping a fan to isolate a 4 mA LED and 4.22-ohm cable, and fixing its own 6,990 RPM Hi-Z bug.

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> 「AI に使われるな」とみんな言う――だから自作マイコン基板が届いた日、あえて AI をハードウェア・ブリングアップの上司（Boss）にして、俺はコーヒー片手にジャンパ線を挿す部下になってみた。Arduino IDE 起動ゼロ、書いたコード 0 行。MCP 越しにオンボードの VBUS/IBUS 監視と eFuse が AI に本物の「目」を与え、163 mA でラッチアップしたスピーカーを 5 秒で見抜き、うるさいファンを自分で止めて 4 mA の LED と 4.22 Ω のケーブル抵抗を測り、6,990 RPM 全開の Hi-Z バグまで自己修正した。
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
Everyone preaches: "Humans must command AI—never work FOR AI." So when my three-day AI-routed ADX CORE-U v3 board finally landed from Shenzhen, I broke the rule: I handed the workbench over to Gemini 4 Neon as my Boss, grabbed a coffee, and volunteered as the junior tech plugging in jumper wires. Five bare-metal ATtiny1616 C firmwares and a 660-line Python MCP server later, I had never opened the Arduino IDE once—and honestly, it was the best boss I've ever had.

In Episode 11, we unpack why microcontroller boards are entering the AI-friendly era:
- Why a Classic Dev Board Isn't Enough: Typing "stop the fan" over MCP works on an Arduino UNO, too—but without voltage and current telemetry, you're taking orders from a blindfolded foreman standing in front of an unmarked breaker panel
- Built-In Eyes & Reflexes (ADX CORE-U v3): Streaming real-time VBUS, IBUS, and TPS259470 eFuse protection straight back to AI over MCP turns a blind chatbot into a sharp bench supervisor
- Three Real Bring-Up Wins on Day One:
  1. Catching a Dead Speaker in 5 Seconds: Spotting a 7 mA -> 163 mA (151 mA latched) CMOS latch-up on a breadboarded M5StickC SPK HAT—board recovered to 8 mA completely unscathed
  2. Autonomous Noise Cleanup & 4.22-Ohm Diagnosis: Realizing a 6,900 RPM 4-pin PWM fan (wired via jumpers from the 20-pin IDC eject header) was burying a 4 mA LED in 174–249 mA ripple, silencing the fan on its own to isolate 13 mA vs 17 mA (+4 mA), and running linear regression (R² = 0.936) to measure 4.22 Ω USB power-path resistance
  3. Catching Its Own Failsafe Bug Live: Switching PA4 to Hi-Z (IDLE) like a servo triggered the Intel 4-wire fan's 6,990 RPM cooling failsafe (3.07 V dip)—prompting the AI Boss to patch its own MCP server to active-low 0% on the spot
- No Million-Dollar Humanoid Needed: Human hands are still the fastest, cheapest, most dexterous robotic manipulator for jumper wires; pair them with an AI Boss that can actually see voltage and current, and the entire Arduino IDE grind disappears

For twenty years we built human-friendly dev boards for eyeballs and IDEs. From here on out, microcontroller boards need to be AI-friendly, too.

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
