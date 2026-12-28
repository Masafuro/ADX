# Episode 14: The 6-Millimeter Circus Act—And Handing My Homebrew Multimeter to Another Engineer
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep14_stage1_enclosure_handoff.md)

# [VISUAL: Freshly printed 2-piece 3D enclosure next to serial number two of ADX VERSO 2, two thick cables wrapped in waterproof heat-shrink, and a tiny screwdriver hovering over a 6 mm gap]
@DEV: Remember Episode 13—my 3D printer humming beside my desk, printing custom clothes for ADX VERSO 2? Well, the case finished printing. And if you're picturing a sleek unboxing video where the board snaps right in—forget it. It turned into a circus act in a six-millimeter alleyway.
# （第 13 話を覚えているか――机の横で 3D プリンターが ADX VERSO 2 の専用ケースを印刷していたよな。あれがついに刷り上がったんだ。だが基板がカチッと一発でハマるスタイリッシュな開封動画を想像しているなら――忘れてくれ。あれは 6 ミリの路地裏で繰り広げるサーカス曲芸だった。）

@DEV: Halfway through, I actually bent our tallest isolated DC-to-DC converter right off to the side. Yet I didn't crawl under my desk and cry. I trimmed the wires, tightened a screw terminal in mid-air, closed the lid—and the very next day, I handed it to another engineer and watched him measure real voltage and resistance.
# （おまけに途中で、基板で一番背の高い絶縁 DC-DC コンバータをグニッと横に曲げてしまった。それでも俺は机の下に潜り込んで泣いたりしなかった。ケーブルを切り詰め、空中でスクリュー端子を締め上げ、フタを閉じた――そしてまさに翌日、別のエンジニアに手渡して、本物の電圧と抵抗を測ってもらったんだ。）

# [PAUSE 0.4s]
# [VISUAL: Clean CAD cross-section zooming into the 6 mm alley between J1201 wire entry and the central isolation wall, with two banana jack tabs jutting 26.5 mm inward]
@DEV: I can already hear you yelling at the screen. "Wait—didn't three hundred thirty-eight lines of Python CAD check your clearances?!" Oh, the CAD file was spotless. Zero collisions. On paper, our sideways screw terminal had a whole six millimeters of clearance before hitting the central isolation wall—while two four-millimeter banana jacks poked their metal tabs twenty-six-point-five millimeters deep from each side.
# （画面越しにあんたが叫んでるのがもう聞こえるぜ。「おい、338 行の Python CAD でクリアランス確認しなかったのかよ？！」ってな。ああ、CAD データはピカピカ、干渉ゼロだった。図面上では、横向きスクリュー端子台の挿入口から中央の絶縁壁まで 6 ミリもあったんだ――まあ、左右からは 4 ミリのバナナジャックの金属タブが 26.5 ミリも突き出していたがな。）

# [PAUSE 0.4s]
# [VISUAL: Split-screen gag — "60 µA" ant walking beside a glowing wire vs thick cables wearing heavy waterproof heat-shrink armor]
@DEV: Still, six millimeters leaves no room for ego—and I brought ego to the workbench. Because I wanted reliability, I picked thick hookup wire and wrapped it in heavy waterproof heat-shrink tubing.
# （それでも 6 ミリの隙間にプライドを持ち込む余地なんてなかった――なのに俺は作業台にプライドを持ち込んだ。「信頼性を高めよう」と思って、太めのケーブルを選び、さらに分厚い防水熱収縮チューブを巻いてしまったんだ。）

@DEV: If you're staring at my schematic and laughing right now, you're right to laugh. Our DC voltage input is sixty volts across one point zero zero eight megohms—that's sixty microamps. Even resistance mode pushes roughly two point five milliamps. I shoved stiff steel plumbing pipes into a six-millimeter gap to carry sixty microamps—armor for the bottom of the ocean, when all the circuit wanted was high-voltage insulation and a soft bend radius.
# （もし今、俺の回路図を見て笑ってるなら、そいつは正解だ。DC 電圧入力は 60 ボルト÷1.008 メガオーム――たった 60 マイクロアンペア。抵抗モードですら約 2.5 ミリアンペアだ。60 マイクロアンペアを通すのに、俺は 6 ミリの隙間へガチガチの鉄パイプ配管をねじ込んだんだよ。回路が欲しかったのは高い被覆耐圧と柔らかい曲げ半径だけで――深海用の鎧なんか頼んでなかった。）

# [PAUSE 0.4s]
# [VISUAL: Illustrated unicycle balancing act — hovering PCB, stubby trimmed cables, screwdriver wedged at an angle, thumb pressing near the 10.2 mm vertical DC-DC]
@DEV: Those stubby cables fought back like steel springs. Dropping the board in first was impossible. So I cut the harness shorter, floated the PCB mid-air above the shell, crammed the wires underneath, wedged a screwdriver into the crack, and tightened the terminals like a watchmaker balancing on a unicycle. Right then, my thumb leaned sideways against our ten-point-two-millimeter vertical isolated DC-to-DC converter—and I felt it tilt.
# （切り詰めた太線は鋼鉄のバネみたいに反発してきた。基板を先に収めることなんて不可能だ。だからハーネスをもっと短く切り詰め、基板をケースの上に宙吊りにし、下へ線を押し込み、隙間にドライバーを差し込んで、一輪車の上の時計職人みたいに空中でターミナルを締め上げた。まさにその瞬間、俺の親指が高さ 10.2 ミリの縦型絶縁 DC-DC コンバータに横から掛かって――グニッと傾いたんだ。）

# [PAUSE 0.5s]
# [VISUAL: Closed 3D-printed meter on the bench — screwdriver set aside; external meter probes touch USB-C shell ↔ COM ("O.L") and Red ↔ Black ("1.009 MΩ")]
@DEV: Now picture a tilted two-point-five-kilovolt isolation part and stray strands inside a cramped terminal. Opening the box again could snap a tilted pin clean off—so I refused. I put the screwdriver down and diagnosed the patient strictly from the outside. Step zero, zero power. USB-C shell to the black common jack? Pure open loop—over twenty megohms. Red jack to black jack? Expecting one point zero zero eight megohms—and the meter flashed one point zero zero nine megohms. Zero shorts. Zero loose wires.
# （傾いた 2.5 キロボルト絶縁部品と、狭い端子内のひげ線を想像してみろ。箱を開け直せば傾いたピンが折れかねない――だから俺は拒否した。ドライバーを置き、完全に外側から患者を診たんだ。ステップゼロ、完全無通電。USB-C の金属シェルから黒のコモン端子は？ 20 メガオーム超の完全オープン。赤から黒は？ 1.008 メガオームを期待したら、テスターは 1.009 メガオームと返してきた。ショートゼロ。断線ゼロ。）

# [PAUSE 0.4s]
# [VISUAL: Knuckle tapping the side of the sealed enclosure while a live scrolling terminal shows "200/200 samples | Δt = 50 ms exact | 0 drops | WDT_RST = 0"]
@DEV: Of course, a sneaky cracked solder joint might only wake up the second someone bumps the case. So I plugged in USB—saw Flash calibration intact, reference rock solid, ADC ticking at a full kilohertz—and ran what I call the knuckle-knock stress test. Streaming live, I tapped the enclosure side with my fingers over and over. Two hundred straight samples—one hundred ohm readings, one hundred voltage readings—every single timestamp locked to exactly fifty milliseconds. Zero drops. Zero resets. Zero glitches.
# （もちろん、微細なハンダクラックが潜んでいれば、誰かがケースをぶつけた瞬間に目を覚ますかもしれない。だから USB を繋いで――Flash 校正データ保持、基準電圧バッチリ、ADC フル 1 キロヘルツ稼働を確認してから――いわゆる「ノック・ストレステスト（トントン叩き）」を食らわせてやった。連続ストリーミングしながら、指でケースの側面を何度もコンコン叩いたんだ。抵抗 100 点、電圧 100 点の連続 200 サンプル――全タイムスタンプが厳密に 50 ミリ秒刻み。欠損ゼロ。再起動ゼロ。グリッチゼロ。）

@DEV: I jammed real banana leads into the jacks, shorted them, heard the continuity buzzer sing right through the 3D-printed slit at zero point five five four ohms—and hit a hundred-one-point-four-kilo-ohm reference right at one hundred one point eight six kilo-ohms. Plus zero point four six percent.
# （本物のバナナリードを挿して短絡すると、導通ブザーが 3D プリントのスリットから 0.554 オームで元気に鳴り響き、101.4 キロオームの基準抵抗を 101.86 キロオーム――誤差プラス 0.46% で撃ち抜いた。）

# [PAUSE 0.6s]
# [VISUAL: Warm coffee-table / bench scene dated "Dec 19 — JST": another engineer holding the closed VERSO 2 enclosure, probing real voltage and resistance cleanly]
@DEV: And then came the moment that scared me ten times more than any oscilloscope. The very next day—December nineteenth, Japan time—I handed that closed box across the table to an engineer friend. No warning label. No "careful, don't bump it." Just, "Here. Try it out."
# （そして、どんなオシロスコープ試験より 10 倍心臓が縮み上がる瞬間が来た。まさにその翌日――日本時間の 12 月 19 日――俺はあの密閉ボックスをテーブル越しに友人のエンジニアへ手渡したんだ。注意書きなし。「ぶつけるなよ」もなし。ただ一言、「ほら、ちょっと使ってみて」ってな。）

@DEV: My heart was hammering. When another engineer grips your homemade box and touches real voltage and resistance, there's nowhere left to hide—every shortcut is standing trial in broad daylight. And you know what happened? It just worked. Clean voltage. Clean resistance. No quirks, no disconnects. For the first time, it wasn't my dev board sitting on my desk—it was a tool working in someone else's hands.
# （心臓がバクバクだったよ。別のエンジニアが自分の手作りボックスを握って、本物の電圧と抵抗にプローブを当てる瞬間――もう逃げ場なんてどこにもない。すべての近道が真昼の太陽の下で裁かれるんだ。で、何が起きたと思う？ 普通に、当たり前みたいに動いたんだ。電圧も綺麗。抵抗も綺麗。クセもなし、切断もなし。生まれて初めて、それは俺の机の上の開発基板じゃなく――誰かの手の中で働く、本物の道具になっていた。）

# [PAUSE 0.5s]
# [VISUAL: Crisp blueprint card — "Rev 2 Blueprint (Earned in 10 Minutes): 1. Top-Entry Snap Connector | 2. Flexible Silicone Wire | 3. Low-Profile SMD DC-DC | 4. +8–10 mm Wall Clearance"]
@DEV: And the best bonus? That ten-minute fight handed us the exact four upgrades for revision two—no endless meetings required: a top-entry snap-in connector, soft silicone wire built for sixty microamps, a low-profile SMD isolated converter, and eight to ten extra millimeters of breathing room for human fingers.
# （しかも最高のおまけが付いてきた。あの 10 分間の格闘が、Rev2 に必要な 4 つの正解を会議ゼロでそっくり差し出してくれたんだ。上向きワンタッチ着脱コネクタ、60 マイクロアンペア用の柔らかいシリコン線、背の低い SMD 絶縁コンバータ、そして人間の指が呼吸できる 8〜10 ミリの余白。）

@DEV: Simulation hands you a hundred hypothetical warnings. One stubborn afternoon with a 3D-printed box gives you the truth—and the second a friend measures their first voltage with it, every bruised knuckle turns into rocket fuel. Because you don't put electronics in a box just to stop things from breaking. You put it in a box so you can finally hand it to someone else. See you on the next episode of Off the Breadboard.
# （シミュレーションは 100 個の仮説警告を並べるだけだ。3D プリントの箱と格闘した 1 つの頑固な午後は、混じりけなしの真実をくれる――そして友人がそれで最初の電圧を測った瞬間、擦りむいた指の痛みは全部ロケット燃料に変わる。俺たちが回路を箱に入れるのは、壊れなくするためだけじゃない。ようやく誰かの手に、手渡せるようにするためなんだ。また次回の『Off the Breadboard』で会おう。）
