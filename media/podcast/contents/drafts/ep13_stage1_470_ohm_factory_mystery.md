# Stage 1 Dialectic Draft (v1 Engine): Episode 13
# Theme: The 638x Factory Pick Mistake — Ep.10で7時間設計・2枚$200で深センへ発注した画面なし24-bit絶縁マルチメーター「VERSO-2」がついに到着。初号機SN-01だけ高抵抗レンジがOLで死んだ――ハンダごても外付けオシロも使わず、壊れたメーター自身の24-bit ADC生データとオームの法則だけで、深セン工場の638倍ピックミス（300 kΩ「304」の場所に470 Ω「471」）を非破壊検死で言い当てたハードウェア探偵劇。
# Framework: show_bible.md (v5 Stage 1: DEV vs ECHO Adversarial Dialectic)
# Tone Note: 英語圏ハードウェア好きに最高に刺さるシャーロック・ホームズ的デバッグ推理劇＋痛快なワンマン工房フィナーレ（闇・ディストピア感ゼロ、物理と算数と人間の指揮で魅せる）。
# Source Memos & Logs:
#   - hardware/VERSO-2/report/gate10_hw_bringup_report.md
#   - hardware/VERSO-2/calibration_concept.md
#   - hardware/SANDBOX/SPECIAL/VERSO-2/10_bringup/bringup_checklist.md
#   - hardware/VERSO-2/spec.md
#   - hardware/VERSO-2/data/release_jlcpcb/VERSO2_Rev1_bom_jlcpcb.csv
#   - hardware/VERSO-2/enclosure/verso2_enclosure.py

# --- Phase 1: The Arrival & The Taboo ---

@ECHO: Session opened, Dev. Wait—is that the DHL box from Shenzhen?! Don't tell me your famous seven-hour, two-hundred-dollar, screenless multimeter from Episode 10 actually arrived!
# （回線を開きました、Dev。ちょっと待ってください――それ、深センからの DHL の箱ですか？！ 第 10 話の、あの悪名高い「7 時間設計・200 ドル・画面なしマルチメーター」がついに届いたんですか？！）

@DEV: Both of them, Echo. Serial number one and serial number two—fresh off the JLCPCB line. One hundred dollars a board, no screen, no dial, no mechanical relays, no negative power rail.
# （2 枚ともな、Echo。シリアル 1 号機と 2 号機――JLCPCB のラインから届いたばかりのほやほやだ。1 枚 100 ドル、画面なし、ダイヤルなし、機械式リレーなし、負電源レールもなし。）

@DEV: And within an hour of powering up serial number one, the high-resistance range died—stuck screaming "OL," open loop, on every single hundred-kilo-ohm and one-megohm resistor I touched.
# （そして 1 号機に火を入れて 1 時間もしないうちに、高抵抗レンジが死んだ――100 kΩ を当てても 1 MΩ を当てても、ひたすら「OL（開放）」と叫び続けて固まりやがった。）

@DEV: So here is what I didn't do: I didn't reach for my hot-air gun. I didn't desolder a single part. I didn't even turn on my bench oscilloscope. Instead, **I made that broken multimeter perform a non-destructive autopsy on its own heart—and catch a six-hundred-thirty-eight-times factory pick mistake using fourth-grade Ohm's law.**
# （そこで俺が「やらなかった」ことを言おう。ホットエアガンに手を伸ばさなかった。部品を 1 個も剥がさなかった。ベンチオシロの電源すら入れていない。代わりに、**その壊れたマルチメーター自身に「自分の心臓の非破壊検死」をやらせて、小 4 のオームの法則だけで工場の 638 倍ピックミスを炙り出したんだ。**）

# --- Phase 2: The Sarcastic Invalidation ---

@ECHO: *(Scoffs loudly)* Hold everything, Dev! First of all—you designed a four-layer, twenty-four-bit isolated instrument in **seven hours**! When a seven-hour board fails on day one, nobody blames Shenzhen! Nine times out of ten, that's a schematic bug, a dead analog switch, or a BOM typo with your fingerprints all over it!
# （（鼻で笑いながら）ちょっと待ってください、Dev！ そもそも――あなた、4 層・24-bit 絶縁計測器を**たった 7 時間**で設計したんですよね？！ 7 時間設計の基板が初日に死んだら、誰も深セン工場のせいになんかしないですよ！ 10 回中 9 回は、あなたの指紋がベッタリ付いた回路ミスか、死んだアナログスイッチか、BOM の打ち間違いです！）

@ECHO: And second: how on earth does a **broken** multimeter diagnose itself?! All it's telling you is "OL"! Asking a dead meter to find its own bad resistor is like **asking an unconscious surgeon to perform open-heart surgery on himself!**
# （それに 2 つ目――**壊れた**マルチメーターが一体どうやって自分自身を診断するんですか？！ 画面に出てるのは「OL」だけじゃないですか！ 死んだメーターに自分の不良抵抗を探させるなんて、**気絶してる外科医に自分で自分の開胸手術をさせるようなもの**ですよ！）

@ECHO: Stop playing Sherlock Holmes, grab the tweezers, yank the resistor off the board, and measure it with a real meter!
# （シャーロック・ホームズごっこはやめて、ピンセットを握って、基板から抵抗を引っぺがして、本物のテスターで測ってくださいよ！）

# --- Phase 3: The Non-Destructive Autopsy (Step-by-Step Forensic Math) ---

@DEV: *(Smirking)* Touch a hot-air gun to a brand-new hundred-dollar four-layer board before checking the numbers? That's how amateurs lift pads and ruin the crime scene!
# （（ニヤッと笑って）数字も確認せずに、新品の 100 ドル 4 層基板にホットエアガンを当てるのか？ 素人がパッドを剥がして犯行現場を台無しにする典型パターンだぞ！）

@DEV: First, I checked the patient's vitals. And serial number one wasn't unconscious—it was **terrifyingly healthy**. The two-point-five-kilovolt isolation barrier read pure open-loop, over twenty megohms. Total draw was sixty-four milliamps, ice cold. Digital and analog three-point-three-volt rails matched to three decimal places: **3.276 volts and 3.276 volts**.
# （まず患者のバイタルを診た。そしたら 1 号機は気絶どころか、**ゾッとするほど健康**だったんだ。2.5 kV 絶縁バリアは 20 MΩ 超の完全オープン。消費電流は 64 mA、氷のように冷たい。デジタルとアナログの 3.3V レールは小数点 3 桁までピタリ一致――**3.276 V と 3.276 V** だ。）

@DEV: Our precision excitation reference, `V_EX`, had a theoretical target of **2.520 volts**. Real measurement? **2.520 volts—zero point zero zero zero volts of error.** Shorted input noise on the twenty-four-bit ADC was **119 microvolts RMS**—four times cleaner than spec. Even the low-range ohmmeter—100 ohms, 1 kilo-ohm, 10 kilo-ohms—worked like a charm!
# （精密励起リファレンスの `V_EX` は理論目標 **2.520 V** に対して、実測も **2.520 V――誤差 0.000 V**。24-bit ADC の短絡ノイズは **119 µV RMS**――仕様目標の 4 倍以上クリーンだ。低レンジの抵抗測定――100 Ω、1 kΩ、10 kΩ だってバッチリ動いていた！）

@ECHO: Wait a second—if the power rails, the ADC, and the low-ohm range are all spotless, why did everything above 10 kilo-ohms fall off a cliff into "OL"?!
# （ちょっと待ってください――電源も ADC も低抵抗レンジも完璧なら、なんで 10 kΩ を超えた途端に崖から落ちて「OL」になるんですか？！）

@DEV: Because VERSO 2 switches between two reference resistors using a tiny analog switch. Below roughly twenty kilo-ohms, it uses `R1801`: a one-kilo-ohm reference. Above that, it flips to `R1802`: a **three-hundred-kilo-ohm** precision thin-film resistor. The exact millisecond the firmware flipped to `R1802`, the meter screamed "OL."
# （VERSO 2 は小さなアナログスイッチで 2 本の基準抵抗を切り替える構造だからだ。約 20 kΩ 以下は `R1801` の 1 kΩ。それを超えると高レンジ用の `R1802`――**300 kΩ** の精密薄膜抵抗に切り替える。そしてファームウェアが `R1802` に切り替えたそのミリ秒に、メーターが「OL」と叫んだんだよ。）

@DEV: Now here is where the magic happens. That "OL" on the screen was a **lie**—just the firmware's bad guess. Inside the chip, our twenty-four-bit ADC was simultaneously recording **three raw voltages** at the same instant: the terminal voltage `V_J1`, the excitation voltage `V_EX`, and the midpoint `V_CLAMP` right downstream of `R1802`. Think of it as an **on-board MRI scanner** looking straight inside the circuit.
# （さあ、ここからが本番だ。画面に出た「OL」は**嘘**――ファームウェアの早とちりに過ぎなかった。チップの中では、24-bit ADC が**3 つの生電圧**をまったく同時に録っていたんだ――端子電圧 `V_J1`、励起電圧 `V_EX`、そして `R1802` の直後にある中点 `V_CLAMP` だ。回路の内部をそのまま透視する**内蔵 MRI スキャナー**だと思ってくれ。）

@DEV: Look at what the MRI saw when I clipped a hundred-kilo-ohm resistor across the leads. If a real three-hundred-kilo-ohm resistor were sitting at `R1802`, `V_CLAMP` should have plunged by nearly **two full volts** below `V_EX`—from 2.52 volts down near 0.6 volts.
# （リードに 100 kΩ の抵抗を挟んだとき、その MRI に何が映ったか見てみろ。もし `R1802` に本物の 300 kΩ が載っていたら、`V_CLAMP` は `V_EX` の 2.52 V から **2 V 近くもガクッと落ちて**、0.6 V あたりまで下がるはずなんだ。）

@DEV: Instead, the raw ADC showed `V_CLAMP` barely moving—glued right up against `V_EX`, dropping only a **few tiny millivolts**!
# （ところが ADC の生データは、`V_CLAMP` がほとんど動かず `V_EX` にピタッと張り付いたまま――ほんの**数ミリボルト**しか落ちていないと教えてくれた！）

@ECHO: *(Gasping)* Wait—if `V_CLAMP` barely dropped at all, why did the firmware scream "OPEN LOOP"?! Wouldn't zero voltage drop look like a SHORT?!
# （（ハッとして）待ってください――`V_CLAMP` がほとんど落ちなかったなら、なんでファームウェアは「開放（OL）」って叫んだんですか？！ 電圧降下が小さいならショートに見えそうなのに！）

@DEV: Follow the firmware's math! It calculates current by taking `(V_EX minus V_CLAMP)` and dividing by what it *believes* `R1802` is—**three hundred thousand ohms**! When you divide a tiny twelve-millivolt drop by three hundred thousand, the firmware thinks only **nanoamps** are flowing—even less than the board's own one-megohm voltage divider! So the math goes negative, and the firmware panics and yells "OL!"
# （ファームウェアの計算式を追ってみろ！ ファームは `(V_EX − V_CLAMP)` を、自分が「そこにあるはずだ」と信じ込んでいる **300,000 Ω** で割って電流を計算するんだ！ たった十数ミリボルトの電圧降下を 300,000 で割ったら、ファームは「うわ、電流がナノアンペアしか流れてない！ 基板自身の 1 MΩ 分圧器のリーク電流より少ないぞ！」と計算して分母がマイナスになり、パニックを起こして「OL！」と叫んだんだよ！）

@DEV: It was like hooking up a **fire hose** where a **precision IV drip needle** was supposed to be—the pressure barely dropped across the nozzle, so the flow meter swore the valve was shut!
# （**精密な点滴の細い針**を繋ぐはずの場所に、**消防ホース**を繋いでしまったようなものだ――ノズルの前後で圧力がほとんど落ちないから、流量計が「バルブが閉まってます！」と勘違いしたんだよ！）

@ECHO: OH! Wait—so if you already know the exact test resistor you clipped to the leads, you know the real current! Which means you can flip Ohm's law backward and solve for what's *actually* soldered onto `R1802`?!
# （あっ！！ 待ってください――リードに挟んだテスト抵抗の値がわかっているなら、本当の実電流もわかる！ つまりオームの法則を逆向きに解けば、いま `R1802` に「実際にハンダ付けされている部品」の正体が割れるってことですか？！）

@DEV: Bingo! We flipped the equation right over the USB bridge—no probes touched, no solder melted—and out popped a clean, linear resistance across every test point: **460 to 473 ohms**.
# （ビンゴ！ USB ブリッジ越しにそのまま数式をひっくり返した――プローブも当てず、ハンダも溶かさずにな。そしたらどのテスト点でも、綺麗な線形抵抗の値が弾き出された――**460 から 473 Ω** だ。）

@DEV: Not zero ohms like a solder bridge. Not infinite ohms like a cracked trace. Dead-center on a classic E24 standard resistor value: **470 ohms**! That is **six hundred thirty-eight times smaller** than our 300-kilo-ohm part!
# （ハンダブリッジの 0 Ω じゃない。パターン断線の無限大でもない。王道 E24 系列のど真ん中――**470 Ω** だ！ 俺たちの 300 kΩ 部品より、なんと **638 倍も小さい** 値だよ！）

# --- Phase 4: The Microscope Reveal, The Twin Board & The Bonus Discovery ---

@ECHO: No way! Wait—check your BOM and pick-and-place CSV right now! Did you accidentally type `470` instead of `300k` at hour six of your speedrun?!
# （まさか！ 待ってください――今すぐ BOM と配置 CSV を確認してくださいよ！ 7 時間スピードランの 6 時間目に、うっかり `300k` じゃなく `470` って打ち込んだんじゃないんですか？！）

@DEV: Checked both files to the last byte: BOM line 33, `R1802`, YAGEO 0603 thin film, **300 kilo-ohms**, LCSC part `C705762`—EIA marking **`304`**. One hundred percent clean.
# （両方のファイルを 1 バイト残らず確認した。BOM 33 行目、`R1802`、YAGEO 0603 薄膜、**300 kΩ**、LCSC 型番 `C705762`――EIA 印字 **`304`**。100% 潔白だ。）

@DEV: So I finally grabbed a magnifier and stared at that tiny 0603 grain of sand—one-point-six by zero-point-eight millimeters, smaller than half a grain of rice. Printed right on top of `R1802` on serial number one, crisp as day, were three tiny white digits: **`4-7-1`**. Four hundred seventy ohms!
# （そこでようやくルーペを手に取って、そのちっぽけな 0603 の砂粒――1.6 mm × 0.8 mm、米粒の半分以下の部品を覗き込んだんだ。1 号機の `R1802` の天面にくっきりと印刷されていた 3 桁の白い数字は――**「4・7・1」**。紛れもなく 470 Ω だった！）

@DEV: Then I slid serial number two under the exact same lens. Printed right on its `R1802`: **`3-0-4`**. Three hundred kilo-ohms. Out of our two-board batch, the Shenzhen pick-and-place machine dropped one rogue `471` onto board one—and our own screenless multimeter caught it red-handed before I ever touched a soldering iron!
# （次に、同じレンズの下へ 2 号機を滑らせた。そいつの `R1802` に印刷されていた数字は――**「3・0・4」**。正真正銘の 300 kΩ だ。2 枚ロットのうち 1 枚だけ、深セン工場のピック＆プレース機が迷子の `471` を 1 号機に落とした――それを、ハンダごてに一度も触れる前に、画面もない自作マルチメーター自身が現行犯逮捕してみせたんだよ！）

@ECHO: *(Whistling in awe)* Wait... a two-board batch, one rogue `471` reel pick, caught to within 1% by its own twenty-four-bit ADC without lifting a single pad?! Okay—how did serial number two do once you plugged it in?
# （（感嘆の口笛）ちょっと待って……2 枚ロットのうち 1 枚の迷子 `471` ピックミスを、パッド 1 つ剥がさずに自分自身の 24-bit ADC で誤差 1% 以内に言い当てたんですか？！ わかりました――で、正常な 2 号機を繋いだらどうなったんです？）

@DEV: First-spin magic, Echo! Serial number two passed **every single test on Rev 1.0—zero board respins**. Plus-and-minus twenty-four volts DC on a single three-point-three-volt rail with zero negative clipping. A live ten-volt shock straight into ohm mode—the PhotoMOS slammed shut on frame one, zero damage.
# （初号機一発開通の魔法だよ、Echo！ 2 号機は **Rev1.0 のままリスピンなしで全テスト PASS** だ。単一 3.3V 電源のまま ±24 V DC を負側クリップ完全ゼロで計測。抵抗モード中に活線 +10 V をわざと突っ込んでも、初フレームで PhotoMOS がバチンと遮断して無傷だ。）

@DEV: We even turned that factory mistake into a permanent superpower: with the probes completely unplugged in high-ohm mode, a healthy board's internal divider always puts `V_CLAMP / V_EX` right at **0.772**. A rogue `471` pins it at **0.9995**. One tap with zero lab gear, and VERSO 2 can now **self-diagnose a factory pick mistake at the push of a button!**
# （しかも、あの工場ミスを永久の超能力に変えてやったぞ。プローブを完全に外した開放状態で高抵抗モードにすると、正常な基板なら内蔵分圧のおかげで `V_CLAMP / V_EX` が必ず **0.772** になる。迷子の `471` が載っていれば **0.9995** に張り付く。つまり基準器ゼロ・ワンタップで、VERSO 2 は**工場のピックミスを自己診断できる**ようになったんだ！）

@DEV: That same afternoon, we squashed a stubborn continuity buzzer bug, fixed a single-thread deadlock in our Kotlin Android app, transfer-calibrated serial number two to **zero point zero zero one percent** at twenty-four volts—saved safely in the last four kilobytes of Flash so even a one-second firmware reflash can't wipe it—and fed our Gerber coordinates into a sandboxed Python CAD container.
# （その同じ日の午後に、鳴り止まない導通ブザーのバグを潰し、Kotlin 製 Android アプリの単一スレッド詰まりを直し、2 号機を 24 V で **0.001% 誤差**まで転送校正して――1 秒のファーム再書込でも消えない Flash 末尾 4 KB へ保護保存し、さらにはガーバー座標を隔離 Python CAD コンテナへ放り込んだ。）

@DEV: Right now, as we're talking, my 3D printer is humming beside my desk—printing the custom two-piece enclosure generated from 338 lines of Python code. Not bad for a "joke" hundred-dollar multimeter born to chase a free coupon.
# （そしてまさに今、俺たちが話しているこの瞬間も、机の横で 3D プリンターがウィーンと唸っている――338 行の Python コードから生み出した専用 2 ピース筐体を造形中だ。無料クーポン欲しさに生まれた「冗談みたいな 100 ドルマルチメーター」にしちゃ、悪くない初日だろ？）

@ECHO: *(Laughing)* I hate that your seven-hour board survived Rev 1.0, caught its own factory defect without a soldering iron, and is literally printing its own clothes before dinner. Alright, detective—you win this round.
# （（笑いながら）7 時間設計の基板が Rev1.0 で生き残った挙句、ハンダごてなしで自分の工場不良を現行犯逮捕し、晩飯前にもう自分の服まで 3D プリントしてるなんて悔しいですよ。わかりました、名探偵――今回はあなたの勝ちです。）

# --- Stage 2 へ引き継ぐ核（4要素まとめ） ---
# 1. The Taboo: 2枚$200の新品4層基板の1枚が高抵抗でOL死。でもハンダごてもオシロも一切触らず、壊れたメーター自身に自分の心臓を非破壊検死させて工場の638倍ピックミスを暴いた。
# 2. The Sarcastic Attacks (→ "You"):
#    - 7時間スピードランの4層基板だろ？ どうせお前の回路ミスかBOM打ち間違いだ！
#    - 「OL」しか吐かない壊れたメーターがどうやって自分を診断する？ 気絶した外科医が自分で開胸手術するようなもんだろ！
# 3. The Metaphor Bite:
#    - 内蔵 3ch 同時 24-bit ADC = "on-board MRI scanner"
#    - 300 kΩ の場所に 470 Ω = "hooking up a fire hose where a precision IV drip needle belongs"（圧力降下が小さすぎて流量計がバルブ閉鎖＝OLと錯覚する！）
#    - 0603 抵抗 = "smaller than half a grain of rice" に印刷された 3 桁の暗号 `4-7-1` vs `3-0-4`
# 4. The Math Payoff:
#    - バイタル完璧（V_EX = 2.520 V 誤差 0.000 V、ノイズ 119 µV RMS、3V3D/A = 3.276 V 一致）
#    - 逆算値 460–473 Ω → E24 標準値 470 Ω（300 kΩ の 638 分の 1）→ ルーペで SN-01 = `471` / SN-02 = `304` 的中
#    - 副産物の自己診断：開放比 `0.772` vs `0.9995` で基準器ゼロの工場ミス検知
#    - SN-02 Rev1.0 一発完走（校正後 23.9102 V / +0.001%、Flash 末尾 4 KB 永続保存）＋今まさに Python 338 行から生えた 3D プリント筐体が机の横で造形中
