# Episode 12 Metadata — Title & Description
*Target Script:* [../episodes/ep12_600_byte_oscilloscope.md](../episodes/ep12_600_byte_oscilloscope.md)

---

## Target SEO Keywords
* `Oscilloscope` / `Power Oscilloscope`
* `Microcontroller` / `8-Bit MCU`
* `PCB Design` / `Hardware Debugging`
* `AI Hardware` / `Power Supply` / `Embedded`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・80文字）
```text
Ep. 12: Your $2,000 Oscilloscope Doesn't Fit in the Box—I Built One in 600 Bytes
```

### サブ案 1（AI 誤診ストップ＆PCB 改版回避フォーカス・82文字）
```text
Ep. 12: A 600-Byte Oscilloscope on an 8-Bit MCU Stopped AI From Redesigning My PCB
```

### サブ案 2（フライトレコーダー／$27 マイコンフォーカス・79文字）
```text
Ep. 12: Putting an Oscilloscope Inside a $27 Microcontroller—600-Byte Black Box
```

---

## Description — Podcast 向け短縮版（実文字数 577文字 / CRLF換算 579文字）

```text
Your $2,000 oscilloscope stays on the lab bench the second you close the enclosure. So I built a power oscilloscope inside 600 bytes of leftover RAM on my $27 8-bit microcontroller (ADX CORE-U). On flight one, it recorded a 2.30V crash, 132 UVLO hiccups, and stopped my AI from pushing a pointless PCB redesign—catching a choked USB isolator instead and unlocking 20ms startup and 8,610 RPM.

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> 2,000 ドルのオシロスコープは、ケースのフタを閉じた瞬間にラボの机へ取り残される。だから俺は、27 ドルの 8-bit マイコン（ADX CORE-U）の余り RAM たった 600 バイトの中にパワーオシロスコープを作った。初フライトで 2.30 V 急落と 132 回の UVLO しゃっくりを録画し、AI が推し進めてきた不要な PCB 改版を阻止――真犯人である電力側 USB アイソレーターを炙り出し、20 ms 起動と 8,610 RPM を解放した。
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
Your $2,000 bench oscilloscope is the king of the breadboard—and completely useless the second you bolt your hardware inside an enclosure or plug it into a real-world power brick. Airlines solved this 70 years ago by putting a black box inside the plane. So I stuffed a 600-byte power oscilloscope into the leftover SRAM of my $27 8-bit ADX CORE-U v3 board (ATtiny1616)—and on its maiden flight, it saved a healthy PCB from an over-caffeinated AI surgeon.

In Episode 12, we unpack how 600 bytes of RAM outperformed a $2,000 bench scope that never left the shelf:
- Physics Over Megabytes: With the VBUS sense pin's analog RC filter rolling off around 318 Hz, sampling voltage and current at 500 Hz across 150 points (4 bytes each = 600 bytes—smaller than a spam email) creates a crisp 300 ms flight recorder matched straight to the hardware's analog bandwidth
- The Chip That Forgot How to Die: On flight one with a 5V PWM fan, the 600-byte tape looked like a plane crash—VBUS plunging to 2.30V, 132 UVLO hiccups, 400 ms wheezing startup, and VDD sagging to 2.42V (below 10 MHz spec). Because factory fuses had BODCFG = 0x00 (brown-out detector off), the tiny 8-bit chip survived like an armored cockroach and delivered the full recording
- Stopping the Over-Eager AI Surgeon: Seeing the crash waveform, the AI immediately pitched a full v4 PCB redesign with giant bulk capacitors and an isolated LDO. But schematic math (0.10 Ω board path) vs. black-box reality (4.22 Ω measured—a 40x mismatch) proved the villain was outside the board: a USB isolator sitting on USB-POW instead of USB-COM, forcing the fan to drink a milkshake through a coffee stirrer
- Moving One Cable to Unlock 8,610 RPM: Swapping the isolator to USB-COM and feeding straight 5V into USB-POW dropped resistance 60x (4.22 Ω -> 0.070 Ω), killed all 132 UVLO hiccups (0), cut startup 20x (400 ms -> 20 ms), unlocked 8,610 RPM, and kept VDD glued at 3,290 mV (<= 4 mV full blast, 0 mV wobble on the 10% kick) through a 700 mA inrush spike

Our $27 board was never sick—it was a sports car dragging a boat anchor. Zero $2,000 bench scopes touched, zero pointless v4 respins ordered—just 600 bytes of leftover RAM riding inside the box.

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
