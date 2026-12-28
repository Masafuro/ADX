# Episode 14 Metadata — Title & Description
*Target Script:* [../episodes/ep14_enclosure_handoff.md](../episodes/ep14_enclosure_handoff.md)

---

## Target SEO Keywords
* `3D-Printed Enclosure` / `Enclosure Design`
* `Multimeter` / `DIY Multimeter`
* `Hardware Debugging` / `PCB Design`
* `Electronics Manufacturing` / `Embedded`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・78文字）
```text
Ep. 14: From a 6mm 3D-Printed Enclosure Circus Act to a Working DIY Multimeter
```

### サブ案 1（60 µA × 太線コントラスト＆デバッグ重視・79文字）
```text
Ep. 14: 60 µA, Thick Wires, and a 6mm 3D-Printed Enclosure (Hardware Debugging)
```

### サブ案 2（手渡しクライマックス＆エンジニア共感重視・80文字）
```text
Ep. 14: I Bent a DC-DC Inside My 3D-Printed Enclosure—Then Handed It to a Friend
```

---

## Description — Podcast 向け短縮版（実文字数 568文字 / CRLF換算 570文字）

```text
Putting my DIY multimeter inside a 3D-printed enclosure turned into a 6 mm circus act: stiff waterproof wires for a 60 µA circuit and a bent isolated DC-DC converter. Instead of reopening the box, I ran zero-power hardware debugging and a knuckle-knock test (200/200 samples, exact 50 ms, +0.46% accuracy)—then handed it to an engineer friend to measure real voltage and resistance.

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> 自作マルチメーターを 3D プリント筐体に入れる作業は、6 mm の隙間のサーカス曲芸になった――たった 60 µA の回路に硬い防水ケーブル、そして曲がった絶縁 DC-DC コンバータ。箱を開け直す代わりに、無通電ハードウェアデバッグとノック試験（200/200 サンプル、厳密に 50 ms 刻み、精度 +0.46%）を実行――そして友人のエンジニアに手渡し、本物の電圧と抵抗を計測した。
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
At the end of Episode 13, my 3D printer was humming beside my desk—printing a custom 2-piece shell for serial number two of VERSO-2, the healthy twin that survived Shenzhen's 638x factory mistake. On paper, 338 lines of Python CAD reported zero collisions. In real life, stuffing stiff waterproof cables into a 6 mm gap turned into a mid-air circus act—and bent the tallest isolated DC-DC converter right off to the side.

Instead of crawling under my desk, I verified the sealed meter strictly from the outside—and the very next day (December 19, JST), I handed it across the table to another engineer with zero warnings.

In Episode 14, we follow the real leap from workbench prototype to a tool in someone else's hands:
- Armor for 60 Microamps: Our DCV front end pulls ±60 V / 1.008 MΩ ≈ 60 µA (and ~2.5 mA in ohm mode). Pairing thick hookup wire with heavy waterproof heat-shrink tubing in a ~6 mm gap (between J1201 and the central wall, flanked by banana jack tabs jutting 26.5 mm inward) turned the harness into a steel spring
- The Unicycle Assembly: Hovering the PCB mid-air, trimming the stubby cables shorter, wedging a screwdriver into the gap—and leaning right against the 10.2 mm vertical isolated DC-DC converter (PS0501)
- Closed-Box Triage & The Knuckle-Knock Stress Test: Step 0 zero-power checks came back spotless (USB-C shell ↔ COM: O.L >20 MΩ; Red ↔ Black: 1.009 MΩ vs. 1.008 MΩ theoretical). Under live USB streaming, tapping the sealed enclosure returned 200/200 samples (100 OHM + 100 DCV) locked to Δt = 50 ms exact—zero drops, zero watchdog resets, 0.554 Ω shorted buzzer through the slit, and 101.86 kΩ on a 101.4 kΩ reference (+0.46%)
- The Real Trial (December 19, JST): Handing a closed, homemade meter to an engineer friend—no warning labels, no "don't shake it"—and watching clean voltage and resistance readings appear effortlessly
- Four Rev 2 Upgrades Earned in 10 Minutes: (1) Top-entry snap-in connector, (2) flexible AWG 22–24 silicone wire, (3) low-profile SMD isolated DC-DC, and (4) +8–10 mm of wall clearance so human fingers can breathe

You don't put electronics in a box just to stop things from breaking. You put it in a box so you can finally hand it to someone else.

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
