# Episode 11: I Let AI Be My Boss on Hardware Bring-Up—Zero Arduino IDE (MCP & MCU)
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep11_stage1_ai_boss_hardware_bringup.md)

# [VISUAL: Shenzhen anti-static bag opening on a workbench, revealing a fresh ADX CORE-U v3 board beside a steaming mug of coffee]
@DEV: Our three-day AI-routed board, ADX CORE U, finally landed from Shenzhen. Zero smoke, zero bodge wires—it woke up on the first power-on. And to celebrate, I broke the number-one rule of the AI era.
# （3日間かけてAI配線した基板、ADX CORE U がついに深センから届いた。煙はゼロ、修正ジャンパもゼロ――初通電の一発目で目を覚ました。そしてその記念に、俺は「AI時代の第1の鉄則」をぶち破ってみたんだ。）

@DEV: Everyone preaches, "Command AI—never work FOR AI." Remember Episode 9, when Gemini 4 Neon pulled the Andon cord and called me "Boss"? Today I flipped it. I made Gemini 4 Neon the Boss on the bench, and volunteered as the junior tech plugging in jumper wires. Honestly? Best boss I've ever had.
# （世間は口を揃えて言う。「AIを使え、AIに使われるな」と。第9話で Gemini 4 Neon がアンドン紐を引いて俺を「親方（Boss）」と呼んだのを覚えてるか？ 今日、立場をひっくり返した。作業机の Boss を Gemini 4 Neon に任せ、俺はジャンパ線を挿す部下になってみたんだ。正直な感想？ 過去イチで最高に優秀な上司だったよ。）

# [PAUSE 0.4s]
# [VISUAL: Counter showing "Bare-Metal C Firmwares: 5 | Python MCP Server: 660+ lines | Arduino IDE Opens: 0 | Lines Written by Human: 0"]
@DEV: Five bare-metal C firmwares for the ATtiny sixteen sixteen. A six-hundred-sixty-line Python MCP server. Lines I wrote? Zero. I never even saw the code on screen, and I never opened the Arduino IDE once.
# （ATtiny1616 向けのベアメタル C ファームウェアが 5 本。660 行超えの Python MCP サーバー。俺が書いた行数は？ ゼロだ。画面でコードを見かけてすらいないし、Arduino IDE も一度も開いていない。）

@DEV: I just sipped coffee while the Boss ran the bench—"Red wire on Pin 17? Great." "Whoa, unplug that speaker, it's dead." At the end of the night, I typed "stop the fan" in chat, and the physical fan on my desk quietly coasted to zero.
# （俺はコーヒーをすすりながら、Boss が現場を仕切るのに合わせて手を動かしていただけだ。「Pin 17 に赤い線つないだ？ OK」「おっと、そのスピーカー抜いて、死んでる」。夜の締めにチャットで「ファン止めて」と打ったら、目の前の物理のファンがスーッと止まった。）

# [PAUSE 0.4s]
# [VISUAL: Split warning graphic — a generic Arduino UNO with a blindfolded stick-figure foreman reaching for unlabeled circuit breakers]
@DEV: I know what you're yelling. "Typing 'stop the fan' over serial? You can glue MCP to a ten-dollar Arduino UNO or an M5Stack! And letting an LLM drive real hardware without reading code? That's taking orders from a blindfolded foreman in front of an unmarked breaker panel!"
# （あんたが叫んでることはわかってる。「シリアル経由で『ファン止めて』なんて、10ドルの Arduino UNO でも M5Stack でも MCP を貼ればできるだろ！ コードも読まずに LLM に実機を任せるなんて、ラベルのないブレーカー盤の前に立つ『目隠しした現場監督』の指示で動くようなもんだぞ！」ってな。）

# [PAUSE 0.5s]
# [VISUAL: X-ray highlight on ADX CORE-U v3 glowing with three onboard sensory blocks: "VBUS Voltage Sense", "IBUS Current Sense", and "TPS259470 eFuse"]
@DEV: You're a hundred percent right. On a classic dev board, I'd never work under an AI Boss—because an UNO can flip a pin, sure, but it has zero clue if a rail is sagging or a load is shorted. The AI is blindfolded.
# （100% 正解だ。従来の開発ボードの上なら、俺だって AI 上司の部下なんか絶対に御免だよ――UNO はピンを切り替えられても、電圧が落ちているのか負荷がショートしているのか一切わからない。AI は目隠し状態なんだ。）

@DEV: That's literally why we designed ADX CORE U from day one to be AI-friendly. We baked real-time bus voltage sensing, current sensing, and an eFuse right into the board—streaming live vitals straight back over MCP. We gave the AI eyes and reflexes on the PCB, and today our bet hit a bullseye.
# （それこそが、俺たちが最初から ADX CORE U を「AI フレンドリー」に設計した理由だ。リアルタイムのバス電圧監視、電流監視、そして保護用 eFuse を最初から基板に組み込んで、生バイタルを MCP 経由でそのまま返せるようにしておいた。基板の上に AI の「目」と「反射神経」を仕込んだんだ――そして今日、その思惑がど真ん中でバチッと当たった。）

# [PAUSE 0.5s]
# [VISUAL: Bench moment #1 — Breadboard M5StickC speaker HAT jumper-wired to the 20-pin IDC eject header; current gauge spiking "7 mA -> 163 mA LATCH-UP"]
@DEV: Look at three moments from today's bench. First: the dead speaker. I stuck a commercial M5StickC speaker HAT onto a breadboard, wired it to our twenty-pin IDC eject header with jumpers, and the Boss fired up a sixteen-kilohertz sine wave. Silence.
# （今日の作業机で起きた 3 つの実話を見てくれ。1 つ目――死んでいたスピーカーだ。市販の M5StickC スピーカー HAT をブレッドボードに挿し、ジャンパワイヤで 20 ピン IDC イジェクトヘッダへ繋いで、Boss が 16 kHz の正弦波を鳴らした。無音だった。）

@DEV: Normally you'd burn half an afternoon doubting your DAC registers and wiring. Instead, the Boss saw bus current spike from seven to one hundred sixty-three milliamps—and stay stuck at one hundred fifty-one after muting. Five seconds later: "That speaker amp is latched up. Unplug it." I pulled the wires; the board snapped back to eight milliamps, unscathed.
# （普通ならここで午後半日、DAC のレジスタや配線を疑い続ける羽目になる。ところが Boss はバス電流が 7 mA から 163 mA へ跳ね上がり、ミュート後も 151 mA に張り付いたのを見た。5 秒後に一撃――「そのスピーカーのアンプ、ラッチアップしてるよ。抜いて」。線を抜くと、ボードは即座に 8 mA へ戻って無傷だった。）

# [PAUSE 0.4s]
# [VISUAL: Bench moment #2 — 5V 4-pin PWM fan wired via jumpers from the IDC eject header; noisy 174–249 mA ripple flattening cleanly to 13 mA vs 17 mA (+4 mA LED) + OLS line "4.22 Ω (R² = 0.936)"]
@DEV: Second: autonomous noise cleanup. I wired a five-volt four-pin PWM fan from the IDC eject header with jumpers—no breadboard—and asked the Boss to measure our tiny amber LED and sweep the fan.
# （2 つ目――自律的なノイズ掃除だ。IDC イジェクトヘッダからジャンパ経由で 5V の 4 ピン PWM ファンを繋いで――ブレッドボードなしだ――Boss に小さなアンバー LED の計測とファンのスイープを頼んだ。）

@DEV: Current bounced wildly between one hundred seventy-four and two hundred forty-nine milliamps. Instead of logging garbage, the Boss realized the fan roaring at sixty-nine hundred RPM was burying the LED, called fan zero on its own, and nailed thirteen milliamps idle versus seventeen full-on—a crisp plus-four-milliamp delta. Then it swept zero to one hundred percent and casually diagnosed my cheap USB cable at four point two two ohms.
# （電流は 174〜249 mA で激しく暴れた。ゴミ数値を記録する代わりに、Boss は 6,900 RPM で唸るファンが LED をかき消していると気づき、勝手に fan(0) で羽根を止めて、待機 13 mA 対 全灯 17 mA――くっきり +4 mA の差分を分離した。そのまま 0〜100% のスイープを回して、俺の安物 USB ケーブルの抵抗が 4.22 オームあることまでサラッと診断した。）

# [PAUSE 0.4s]
# [VISUAL: Bench moment #3 — PA4 switching to Hi-Z (IDLE) while a tachometer needle slams to "6,990 RPM FAILSAFE FULL THROTTLE", followed by an auto-patched MCP line: "IDLE -> FAN 0%"]
@DEV: Third—my favorite. When the sweep ended, the Boss politely set the control pin to high-impedance idle, just like a servo... and the fan instantly screamed to sixty-nine hundred ninety RPM full throttle.
# （3 つ目――俺が一番ニヤけた場面だ。スイープ終了後、Boss がサーボのつもりで制御ピンをハイインピーダンスの IDLE に戻したら……ファンが一気に 6,990 RPM の全速回転で唸り上げた。）

@DEV: On an Intel four-wire PWM fan, letting go of the pin isn't hitting the brakes; it's taking your hands off the wheel and flooring the gas pedal as a cooling failsafe. Seeing the three-point-zero-seven-volt dip and the scream, the Boss went, "My bad," and patched its own MCP server live to hold active-low zero percent instead of idle.
# （Intel 4 線 PWM ファンでは、ピンを手放すのはブレーキじゃない――冷却フェイルセーフとしてハンドルから手を離したらアクセルベタ踏みになる仕様なんだ。3.07 ボルトのドロップと唸り声を見た Boss は「あ、俺のミスだ」と即座に理解し、その場で自分の MCP サーバーを書き換えて、IDLE じゃなくアクティブ Low の 0% 保持へ直した。）

# [PAUSE 0.6s]
# [VISUAL: Clean division-of-labor diagram — "Dexterous Human Hands (Jumper Wires)" <-> "AI-Friendly Board (VBUS / IBUS / eFuse Eyes)" <-> "AI Boss (Datasheets, Bare-Metal C, Live Diagnostics)"]
@DEV: Does that sound like a sad engineer losing his job? Not even close—it was ridiculously fun. People think putting AI in the physical world needs a million-dollar humanoid robot. Nonsense. Humans are slow at datasheets and boilerplate C, but plugging a jumper into Pin 17? Human hands are still the fastest, cheapest robotic manipulator on earth.
# （どうだ、「AIに仕事を奪われた哀愁のエンジニア」に聞こえるか？ とんでもない、めちゃくちゃ楽しかったよ。世の中は AI を物理世界に繋ぐには 100 万ドルのヒューマノイドロボットが必要だと思ってる。バカ言え。人間はデータシート睨みと C コード書きは遅いが、Pin 17 にジャンパを挿すことだけは、人間の手が地球上で一番速くて安いロボットアームなんだ。）

@DEV: Hand the register grind and noise debugging to a sharp AI Boss, keep the easy jumper work for yourself, and the entire Arduino IDE layer quietly vanishes.
# （レジスタ睨みとノイズ切り分けは切れ味抜群の AI 上司に丸投げして、俺は一番ラクなジャンパ係を引き受ける――その瞬間、Arduino IDE という面倒な層そのものが静かに消えた。）

# [PAUSE 0.5s]
# [VISUAL: Timeline arrow — "20 Years of Human-Friendly Dev Boards (Breadboards & IDEs)" -> "The Era of AI-Friendly Microcontroller Boards (Built-In VBUS / IBUS / eFuse)"]
@DEV: For twenty years, we built microcontroller boards to be human-friendly—made for eyeballs, breadboards, and IDEs. From here on out, microcontroller boards need to be AI-friendly, too.
# （この 20 年間、俺たちはマイコンボードを「人間フレンドリー」に作ってきた――人間の目とブレッドボードと IDE に合わせてな。でもこれからは、マイコンボードも「AI フレンドリー」な時代だ。）

@DEV: Bake voltage sensing, current sensing, and hardware protection right into the board so the AI never debugs blind. Give your AI Boss real eyes on the workbench, grab a coffee, plug in a wire—and working for AI might be the best upgrade your lab ever gets. See you on the next episode of Off the Breadboard.
# （電圧監視、電流監視、ハードウェア保護を最初から基板に組み込んで、AI に目隠しデバッグをさせない。作業机の AI 上司にちゃんとした「目」を渡して、コーヒー片手に線を挿す――AI の部下になってみるの、ラボ史上最高のアップグレードかもしれないぜ。また次回の『Off the Breadboard』で会おう。）
