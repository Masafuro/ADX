# Episode 13 Metadata — Title & Description
*Target Script:* [../episodes/ep13_470_ohm_factory_mystery.md](../episodes/ep13_470_ohm_factory_mystery.md)

---

## Target SEO Keywords
* `PCB Debugging` / `Hardware Debugging`
* `Multimeter` / `24-Bit ADC`
* `PCBA` / `Factory Mistake` / `Electronics Manufacturing`
* `Embedded` / `3D-Printed Enclosure`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・79文字）
```text
Ep. 13: How My Broken Multimeter Caught a 638x PCB Factory Mistake (24-Bit ADC)
```

### サブ案 1（オームの法則＆非破壊デバッグフォーカス・76文字）
```text
Ep. 13: Catching a 470-Ohm PCBA Pick Mistake With Ohm's Law—Zero Desoldering
```

### サブ案 2（自己診断ミステリーフォーカス・78文字）
```text
Ep. 13: My Broken PCB Diagnosed Its Own Factory Defect Before I Touched Solder
```

---

## Description — Podcast 向け短縮版（実文字数 570文字 / CRLF換算 572文字）

```text
My $200 screenless multimeter arrived from Shenzhen—and board one died on high ohms. Instead of desoldering a 4-layer PCB, I used its 24-bit ADC and Ohm's law to run a non-destructive hardware debugging autopsy. It proved a 638x PCBA factory mistake—a 470-ohm "471" part where 300k "304" belonged—before board two passed Rev 1.0 first spin and started 3D-printing its code-built case.

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> 深センから 200 ドルの画面なしマルチメーターが届いた――しかし 1 号機は高抵抗レンジで即死。4 層 PCB の部品を剥がす代わりに、内蔵 24-bit ADC とオームの法則で非破壊ハードウェアデバッグの検死を実行した。結果は 638 倍の PCBA 工場ピックミス――300 kΩ「304」の場所に 470 Ω「471」が載っていた――をピンポイント実証。その後 2 号機は Rev 1.0 一発完走し、コード生成の専用ケースを 3D プリント中だ。
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
Remember our 7-hour, $200 screenless multimeter sprint from Episode 10? Both 4-layer VERSO-2 Rev 1.0 boards finally landed from Shenzhen—and within an hour, serial number one died screaming "OL" on every high-ohm resistor. Rather than pointing a hot-air gun at a $100 prototype and lifting pads, I made the broken multimeter inspect its own heart using its simultaneous 3-channel 24-bit ADC—and catch a 638x PCBA factory pick mistake red-handed.

In Episode 13, we walk step-by-step through a non-destructive hardware debugging mystery:
- Terrifyingly Healthy Vitals: Before blaming a 7-hour design, SN-01 checked out spotless—>20 MΩ isolation barrier, 64 mA ice-cold draw, 3V3D/3V3A matched to three decimal places (3.276 V), V_EX hitting 2.520 V (0.000 V error), 119 µV RMS ADC noise, and clean low-range ohms up to 10 kΩ
- The Fire Hose Masquerading as a Drip Needle: The second auto-ranging flipped to the 300 kΩ reference resistor (R1802), the firmware yelled "OL." Peeking inside the 24-bit ADC ("on-board MRI") revealed the midpoint voltage barely dropped—meaning firmware dividing a tiny ~12 mV drop by 300,000 Ω panicked and assumed open loop
- Flipping Ohm's Law Over USB: Using a known test resistor to compute real current without melting a drop of solder, every test point converged on 460–473 Ω—dead-center on a standard 470 Ω part (638x smaller than 300 kΩ!). After verifying our BOM and CPL were 100% spotless (300 kΩ, YAGEO 0603, code 304), a magnifier over that half-grain-of-rice 0603 part confirmed the punchline: SN-01 wore "471" while SN-02 wore "304"
- Turning a Factory Bug Into a Self-Test & First-Spin Victory: Unplugged high-ohm mode puts a healthy board's divider ratio at 0.772 vs. 0.9995 for a rogue 471—giving VERSO-2 a zero-equipment factory self-diagnostic. SN-02 then swept Rev 1.0 with zero board respins (±24 V single-rail with zero negative clipping, live +10 V PhotoMOS cutoff, 0.001% calibration saved in the last 4 KB of Flash, and a custom 2-piece enclosure already humming on the 3D printer from 338 lines of Python CAD)

Even a spotless BOM can get ambushed by a stray reel on the factory floor. Before grabbing hot air, ask your silicon what it's actually seeing—your broken board might have already solved the case.

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
