# Episode 13: My Broken Multimeter Diagnosed Its Own 638x Factory Mistake—Without a Soldering Iron
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep13_stage1_470_ohm_factory_mystery.md)

# [VISUAL: A DHL box from Shenzhen opens onto a workbench revealing two 4-layer VERSO-2 PCBs stamped "SN-01" and "SN-02" — and a terminal flashing "OHM: OL"]
@DEV: Remember Episode 10—that seven-hour, two-hundred-dollar, screenless multimeter I designed just to chase a free coupon? Both boards finally landed from Shenzhen. Within an hour of powering up serial number one, its high-ohm range died—screaming "OL," open loop, on every hundred-kilo-ohm resistor I touched.
# （第 10 話を覚えているか――無料クーポンを追いかけるためだけに 7 時間で設計した、あの 200 ドルの画面なしマルチメーターだ。ついに深センから 2 枚の基板が届いた。ところが 1 号機に火を入れて 1 時間もしないうちに、高抵抗レンジが死んだ――100 kΩ の抵抗をどれだけ当てても、ひたすら「OL（開放）」と叫び続けるんだ。）

@DEV: Here is what I refused to do: no hot-air gun, zero desoldering, and I never even switched on my bench scope. Instead, I made that broken multimeter run a non-destructive autopsy on its own heart—and catch a six-hundred-thirty-eight-times factory mistake using fourth-grade Ohm's law.
# （そこで俺が絶対にやらなかったことがある。ホットエアガンなし、部品剥がしゼロ、ベンチオシロの電源すら入れなかった。代わりに、その壊れたマルチメーター自身に「自分の心臓の非破壊検死」をやらせて、小 4 のオームの法則だけで工場の 638 倍ピックミスを炙り出したんだ。）

# [PAUSE 0.4s]
# [VISUAL: Split sarcasm card — "7-Hour AI Speedrun = Your Bug!" vs an unconscious surgeon holding a scalpel over himself]
@DEV: I can already hear you yelling. "You designed a four-layer, twenty-four-bit isolated meter in seven hours—and you're blaming Shenzhen?! That's your schematic bug or a BOM typo! Besides, how does a broken meter screaming 'OL' diagnose itself? That's like an unconscious surgeon operating on his own heart!"
# （あんたが叫んでいるのがもう聞こえるぜ。「4 層・24 ビット絶縁メーターを 7 時間で設計しておいて、深センのせいにするのか？！ どうせお前の回路ミスか BOM の打ち間違いだ！ それに『OL』としか言わない壊れたメーターがどうやって自分を診断するんだよ――気絶してる外科医が自分で自分の心臓を手術するようなもんだろ！」ってな。）

# [PAUSE 0.4s]
# [VISUAL: Green vital signs monitor for SN-01 — "Isolation: >20 MΩ | Draw: 64 mA | 3V3D/A: 3.276 V | V_EX: 2.520 V (0.000 V error!) | Noise: 119 µV RMS"]
@DEV: Never point hot air at a hundred-dollar four-layer board before reading the vitals—that's how you lift pads and ruin the crime scene. And serial number one wasn't unconscious; it was terrifyingly healthy.
# （バイタルも読まずに 100 ドルの 4 層基板へホットエアを当てるな――パッドを剥がして犯行現場を台無しにするのがオチだ。そして 1 号機は気絶どころか、ゾッとするほど健康だった。）

@DEV: Our two-point-five-kilovolt isolation barrier read pure open-loop, over twenty megohms. Current draw sat ice-cold at sixty-four milliamps. Digital and analog three-point-three-volt rails matched to three decimal places: three point two seven six volts. Our excitation reference hit two point five two zero volts—zero point zero zero zero volts of error—with one hundred nineteen microvolts RMS noise. Even low-range resistance up to ten kilo-ohms worked cleanly.
# （2.5 キロボルトの絶縁バリアは 20 メガオーム超の完全オープン。消費電流は 64 ミリアンペアで氷のように冷たい。デジタルとアナログの 3.3 ボルト電源は小数点 3 桁までピタリ一致の 3.276 ボルト。励起リファレンスは 2.520 ボルトで誤差 0.000 ボルト、ノイズは 119 マイクロボルト RMS。10 キロオームまでの低レンジ抵抗だって綺麗に動いていた。）

# [PAUSE 0.5s]
# [VISUAL: VERSO-2 3-channel simultaneous 24-bit ADC ("On-Board MRI") showing V_EX = 2.52 V, V_CLAMP barely dropping, and firmware dividing by 300,000 Ω -> "OL!"]
@DEV: It only died the millisecond auto-ranging flipped from our one-kilo-ohm reference to our high-range reference: a three-hundred-kilo-ohm precision thin-film resistor.
# （死ぬのは、オートレンジが 1 キロオーム基準抵抗から、高レンジ用の 300 キロオーム精密薄膜抵抗へ切り替わった、そのまさにミリ秒だけだった。）

@DEV: Here is the twist: that "OL" on the screen was a lie—just the firmware's bad guess. Inside VERSO 2, a twenty-four-bit ADC simultaneously records three raw voltages: the probe terminal, the excitation source, and the midpoint right past that reference resistor. It's an on-board MRI scanner looking straight inside the circuit.
# （ここからがどんでん返しだ。画面の「OL」は嘘――ファームウェアの早とちりに過ぎなかった。VERSO 2 の中では、24 ビット ADC が 3 つの生電圧をまったく同時に録っている――プローブ端子、励起電源、そして基準抵抗のすぐ後ろの中点だ。回路の中をそのまま透視する内蔵 MRI スキャナーだよ。）

@DEV: With a known hundred-kilo-ohm resistor clipped to the leads, a real three-hundred-kilo-ohm reference should drop that midpoint by nearly two full volts. Instead, our MRI showed it barely moving—glued to the source voltage, dropping only a few tiny millivolts.
# （リードに既知の 100 キロオーム抵抗を挟んだとき、本物の 300 キロオーム基準抵抗なら中点は 2 ボルト近くガクッと下がるはずだ。なのに俺たちの MRI は、ほとんど動かず電源電圧に張り付いたまま、ほんの数ミリボルトしか落ちていないと教えてくれた。）

# [PAUSE 0.4s]
# [VISUAL: A precision IV drip needle ("300 kΩ") swapped for a blasting fire hose ("470 Ω") while a confused flow meter flashes "VALVE SHUT — OL"]
@DEV: Think about why the firmware screamed "open loop." It divided that tiny twelve-millivolt drop by the three hundred thousand ohms it believed was soldered there, calculated practically zero current—even less than the board's own one-megohm divider—panicked, and yelled "OL."
# （なんでファームウェアが「開放」と叫んだか考えてみろ。たった十数ミリボルトの電圧降下を、そこに載っているはずだと信じ込んだ 300,000 オームで割り、電流がほぼゼロ――基板自身の 1 メガオーム分圧器より少ない――と計算してパニックになり、「OL！」と叫んだんだ。）

@DEV: Somebody had hooked up a fire hose where a precision IV drip needle belonged. Because the pressure barely dropped across the nozzle, the flow meter swore the valve was shut.
# （精密な点滴の細い針を繋ぐはずの場所に、誰かが消防ホースを繋いでいたんだよ。ノズルの前後で圧力がほとんど落ちないから、流量計が「バルブが閉まってます！」と勘違いしたんだ。）

# [PAUSE 0.5s]
# [VISUAL: Reversing Ohm's law over USB — "V_drop / I_known = 460–473 Ω -> 470 Ω (638x smaller!)" -> Magnifier zoom onto 0603 grain: SN-01 "471" vs SN-02 "304"]
@DEV: Because I knew the exact test resistor on the leads, I knew the real current. Over USB—without melting a drop of solder—we flipped Ohm's law backward to solve for the mystery part. Every test point converged on a clean, linear resistance: four hundred sixty to four hundred seventy-three ohms.
# （リードに挟んだテスト抵抗の値がわかっているから、本当の実電流もわかる。だから USB 越しに――ハンダを 1 滴も溶かさず――オームの法則を逆向きに解いて謎の部品を求めた。すると全測定点がひとつの綺麗な線形抵抗に収束した――460 から 473 オームだ。）

@DEV: Not a zero-ohm short. Not a cracked open trace. Dead-center on a standard resistor value: four hundred seventy ohms—six hundred thirty-eight times smaller than three hundred kilo-ohms.
# （0 オームのショートじゃない。断線したオープンでもない。標準抵抗値のど真ん中、470 オーム――300 キロオームより 638 倍も小さい値だ。）

@DEV: First, I audited our BOM and pick-and-place files to the last byte: three hundred kilo-ohms, code three-oh-four, one hundred percent spotless. Then I put a magnifier over that oh-six-oh-three speck—smaller than half a grain of rice. Stamped crisp in white on serial number one were three tiny digits: four-seven-one. I slid serial number two under the same lens: three-oh-four. Out of two boards, Shenzhen dropped one rogue four-seven-one—and our screenless multimeter caught it red-handed before I ever touched a soldering iron.
# （まず BOM と配置ファイルを 1 バイト残らず監査した――300 キロオーム、印字コード 304、100% 潔白だ。そして米粒の半分より小さい 0603 の砂粒へルーペを当てた。1 号機の天面に白く刻まれていた 3 桁の数字は「4・7・1」。同じレンズの下へ 2 号機を滑らせると「3・0・4」。2 枚のうち 1 枚だけ深センが迷子の 471 を落とした――それを、ハンダごてに触れる前に画面なしの自作マルチメーター自身が現行犯逮捕してみせたんだ。）

# [PAUSE 0.5s]
# [VISUAL: SN-02 Green Checkmarks ("Rev 1.0 First-Spin PASS | ±24 V: 0.001% | Self-Test Ratio: 0.772 vs 0.9995") + 3D printer humming beside the desk printing verso2_top.stl]
@DEV: Plug in serial number two, and revision one ran the table—zero board respins. Plus-and-minus twenty-four volts off a single three-point-three-volt rail with zero negative clipping, and a live ten-volt shock into ohm mode slammed the PhotoMOS shut on frame one.
# （正常な 2 号機を繋いだら、Rev1.0 のままリスピンなしで全テストを一気に完走した。単一 3.3 ボルト電源のまま ±24 ボルトを負側クリップゼロで測り、抵抗モードへの活線 10 ボルト誤印加も初フレームで PhotoMOS がバチンと遮断した。）

@DEV: Better yet, that rogue part gave us a permanent superpower. With the leads unplugged in high-ohm mode, a healthy board's internal divider puts that midpoint ratio right at zero point seven seven two. A rogue four-seven-one pins it at zero point nine nine nine five. Zero lab gear, one tap, and VERSO 2 now self-diagnoses factory pick mistakes.
# （さらに嬉しいことに、その迷子部品が永久の超能力をくれた。リードを外した開放状態で高抵抗モードにすると、正常な基板なら中点比が必ず 0.772 になる。迷子の 471 が載っていれば 0.9995 に張り付く。基準器ゼロ・ワンタップで、VERSO 2 は工場のピックミスを自己診断できるようになったんだ。）

@DEV: By that same afternoon, we had fixed a stubborn buzzer bug, untangled an Android thread deadlock, calibrated serial number two to zero point zero zero one percent in Flash—and right now my 3D printer is humming beside my desk, printing its custom enclosure from three hundred thirty-eight lines of Python.
# （その同じ日の夕方までに、止まらないブザーを直し、Android のスレッド詰まりを解き、2 号機を誤差 0.001% まで校正して Flash に保存した――そしてまさに今、机の横で 3D プリンターが唸りながら、338 行の Python から生まれた専用ケースを印刷している。）

# [PAUSE 0.5s]
# [VISUAL: A tiny "471" chip resistor framed like a forensic clue next to a gleaming VERSO-2 PCB sliding into its fresh 3D-printed shell]
@DEV: Even a spotless BOM can get blindsided by one stray reel on the factory floor. So before you grab hot air and tear your prototype apart, ask your silicon what it's actually seeing. Sometimes your broken board already solved the murder—it just needs you to flip the math. See you on the next episode of Off the Breadboard.
# （どんなに完璧な BOM でも、工場の床に紛れたたった 1 本の迷子リールに不意打ちを食らうことがある。だからホットエアを握って試作基板を引き剥がす前に、まずシリコン自身が「本当は何を見ているのか」聞いてみろ。壊れた基板はもう事件を解決しているかもしれない――あとはあんたが数式をひっくり返すだけだ。また次回の『Off the Breadboard』で会おう。）
