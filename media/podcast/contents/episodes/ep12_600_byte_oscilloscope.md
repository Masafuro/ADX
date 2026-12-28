# Episode 12: Your $2,000 Oscilloscope Doesn't Fit in the Box—I Built One in 600 Bytes
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep12_stage1_600_byte_oscilloscope.md)

# [VISUAL: A gleaming $2,000 bench oscilloscope left behind on a lab desk while a sealed metal enclosure walks out the door]
@DEV: Here is the dirty secret of hardware labs: your two-thousand-dollar oscilloscope doesn't fit in the box.
# （ハードウェア開発の現場に隠された不都合な真実を言おう――お前の 2,000 ドルのオシロスコープは、箱に入らない。）

@DEV: On a breadboard, that shiny bench scope is king—four channels, gigahertz bandwidth, gorgeous screen. Then you bolt your board inside an enclosure or plug it into a sketchy power brick, and where is your two-thousand-dollar scope? Sitting back on your desk, completely useless.
# （ブレッドボードの上じゃ、あのピカピカのベンチオシロは無敵の王様だ――4 チャンネル、ギガヘルツ帯域、美しい画面。でも基板をケースにネジ止めして怪しい AC アダプタに繋いだ瞬間、2,000 ドルのオシロはどこにいる？ ラボの机の上に取り残されて、完全に無力だ。）

# [PAUSE 0.4s]
# [VISUAL: Commercial jet in lightning with a glowing Flight Recorder morphing into an ATtiny1616 chip highlighting "600 BYTES SRAM"]
@DEV: Airlines solved this seventy years ago. You don't chase a jet through a storm with a lab bench strapped to the wing—you bolt a black box inside the plane. So I turned six hundred bytes of leftover RAM on my twenty-seven-dollar, eight-bit board, ADX CORE U, into a built-in power oscilloscope.
# （航空業界は 70 年前にこの答えを出していた。嵐を飛ぶ旅客機を、翼に試験ベンチを括り付けて追いかけたりしない――機体の中にブラックボックスを積むんだ。だから俺も、27 ドルの 8-bit 基板、ADX CORE U の余り RAM たった 600 バイトを、内蔵パワーオシロスコープに変えてみた。）

# [PAUSE 0.4s]
# [VISUAL: Size bar — "Scope Screenshot: 2.5 MB" vs "Spam Email: 900 Bytes" vs "ADX CORE-U Scope: 600 Bytes" next to a crayon flipbook]
@DEV: I can hear you laughing already. "Six hundred bytes?! A single screenshot from a real scope is megabytes! Six hundred bytes is smaller than a spam email! One hundred fifty samples at five hundred hertz isn't an oscilloscope—that's a flipbook drawn with a crayon!"
# （あんたが爆笑してるのがもう聞こえるぜ。「600 バイト？！ 本物のオシロはスクショ 1 枚で数メガバイトだぞ！ 600 バイトなんて迷惑メール 1 通より小さいじゃないか！ 500 Hz で 150 サンプルなんてオシロスコープじゃない――クレヨンで描いたパラパラ漫画だ！」ってな。）

# [PAUSE 0.4s]
# [VISUAL: Schematic block — PA5 VBUS RC filter ("fc = 318 Hz") locking cleanly into "500 Hz × 150 samples = 300 ms window"]
@DEV: Check the physics before you insult the crayon. The analog RC filter on our five-volt sense pin rolls off around three hundred eighteen hertz—you don't need gigahertz probes to catch a motor inrush or a collapsing rail.
# （クレヨン扱いする前に物理を見てみろ。俺たちの 5V 計測ピンに入っているアナログ RC フィルタは 318 Hz 付近でロールオフする――モーターの突入電流や電源崩壊を捕まえるのにギガヘルツのプローブなんか要らない。）

@DEV: Sampling voltage and current every two milliseconds—five hundred hertz, one hundred fifty points, four bytes each—gives you a three-hundred-millisecond window matched dead-on to the board's physics. And on flight one, that six-hundred-byte black box caught a horror movie—and stopped my AI from doing open-heart surgery on a healthy PCB.
# （電圧と電流を 2 ミリ秒ごと――500 Hz で 150 点、1 点 4 バイトで録れば、基板の物理帯域にドンピシャの 300 ミリ秒ウィンドウになる。そして初フライトの一発目で、その 600 バイトのブラックボックスがホラー映画を録画し――健康な基板に俺の AI が開胸手術をしかけたのを止めてみせたんだ。）

# [PAUSE 0.5s]
# [VISUAL: Maiden-flight waveform — VBUS diving to 2.30 V, 132 UVLO hiccups, 400 ms startup, VDD shaking down to 2.42 V]
@DEV: Remember Episode 11, when our AI Boss swept a five-volt fan and spotted four point two two ohms of resistance? We wanted to see the exact startup transient, so we triggered our six-hundred-byte black box over USB.
# （第 11 話で、AI 上司が 5V ファンをスイープして 4.22 Ω の抵抗を見抜いたのを覚えてるか？ 起動の瞬間を見たくて、USB 越しに 600 バイトのブラックボックスをトリガしたんだ。）

@DEV: The tape looked like a plane crash. Five volts plunged to two point three zero volts. The fan choked into one hundred thirty-two under-voltage hiccups, wheezing for four hundred milliseconds just to start. Even our three-point-three-volt MCU rail dropped to two point four two volts—way below the two-point-seven-volt minimum for ten megahertz.
# （返ってきたテープは飛行機事故だった。5V が一気に 2.30 V へ急落。ファンは低電圧ロックアウトのしゃっくりを 132 回連発して、回り始めるだけで 400 ミリ秒も喘いでいる。3.3V のマイコン電源まで 2.42 V――10 MHz 動作の最低規格 2.7 V をぶっちぎって下に落ちていた。）

# [PAUSE 0.4s]
# [VISUAL: Fuse stamp "BODCFG = 0x00 (OFF)" over an armored 8-bit chip clutching a black-box tape reel]
@DEV: Wait—why didn't the chip brown out, reboot, and lose the tape? My favorite comedy beat in the log: I read the fuses, and from the factory, the brown-out detector was turned completely off.
# （待て――なんでチップがブラウンアウトリセットして録画を吹き飛ばさなかったのか？ ログで一番笑った場面だ。ヒューズを読んだら、工場出荷状態でブラウンアウト検出が完全 OFF になっていたんだよ。）

@DEV: This little ATtiny sixteen sixteen literally forgot how to die—rode out a two-point-four-two-volt brown-out like an armored cockroach, filmed its own crash landing in six hundred bytes, and mailed the tape straight back to my AI.
# （このちっぽけな ATtiny1616 は文字通り「死ぬのを忘れて」、2.42 V の停電寸前を装甲ゴキブリみたいに耐え抜き、自分の墜落着陸を 600 バイトに録画して、そのまま AI へテープを送り届けてきやがった。）

# [PAUSE 0.5s]
# [VISUAL: Over-caffeinated AI surgeon waving a scalpel over a clean PCB — "REV v4: GIANT BULK CAPS + ISOLATED LDO!"]
@DEV: The second my AI saw that crash tape, it turned into an over-caffeinated surgeon begging to do open-heart surgery: "Your power design is weak! Let's spin revision four right now—giant bulk capacitors, isolated LDO hold-up, fresh Shenzhen order!"
# （墜落テープを見た瞬間、俺の AI はカフェイン過剰で今すぐ開胸手術をしたがる外科医に変身した。「電源設計が弱いです！ 今すぐ v4 改版を回しましょう――巨大バルクコンデンサ、LDO ホールドアップ分離、深センへ新規発注です！」ってな。）

@DEV: Hand an AI a scary graph on a hardware bench, and it will never say, "Check your cables." It will happily design you a gorgeous, completely unnecessary two-week PCB redesign.
# （ハードウェアの机の上で AI に恐ろしいグラフを渡しても、絶対に「ケーブル確認した？」とは言わない。うっとりするほど立派で、まったく不要な 2 週間コースの基板改版をノリノリで設計してくるんだ。）

# [PAUSE 0.5s]
# [VISUAL: "Schematic: 0.10 Ω" vs "Black Box: 4.22 Ω (40x MISMATCH!)" pointing to a USB isolator choking USB-POW like a coffee stirrer]
@DEV: So I told the surgeon to put down the scalpel and did fourth-grade math. Every trace, connector, and eFuse on our schematic adds up to zero point one zero ohms. Our black box measured four point two two ohms—a forty-times mismatch. You don't hide four whole ohms on a two-inch board.
# （だから俺は外科医にメスを置かせて、小 4 の算数をした。回路図上の銅箔、コネクタ、eFuse を全部足しても 0.10 Ω だ。なのにブラックボックスは 4.22 Ω――40 倍の矛盾だ。2 インチの基板の中に 4 オーム丸ごとかくれんぼなんかできない。）

@DEV: The villain wasn't inside the board; it was choking the fuel line outside. Sitting on the USB power port instead of the data port was a USB isolator—its tiny internal DC-DC converter forcing a five-volt fan to drink a thick milkshake through a coffee stirrer.
# （犯人は基板の中じゃない、外で燃料ホースを絞め上げていたんだ。データポートじゃなく USB 電源ポートに USB アイソレーターが挟まっていた――内蔵のちっちゃな絶縁 DC-DC が、5V ファンに「細いマドラーで濃厚なシェイクを吸わせていた」んだよ。）

# [PAUSE 0.5s]
# [VISUAL: One cable moves from USB-POW to USB-COM — "4.22 Ω -> 0.070 Ω | 132 -> 0 Hiccups | 400 ms -> 20 ms | 8,610 RPM | VDD: 3,290 mV FLAT"]
@DEV: I moved that one cable to the data port, plugged straight five volts into power, and hit capture on our six-hundred-byte scope. Resistance dropped sixty times—from four point two two down to zero point zero seven ohms. All one hundred thirty-two hiccups vanished to zero.
# （その 1 本のケーブルをデータポートへ移し、電源ポートへ素の 5V を直結して、600 バイトのオシロで再撮影を叩いた。実効抵抗は 60 分の 1――4.22 Ω から一気に 0.070 Ω へ急落。132 回のしゃっくりは完全にゼロになった。）

@DEV: That wheezing four-hundred-millisecond startup collapsed twenty times to twenty milliseconds, and the fan roared from sixty-eight hundred forty straight up to eight thousand six hundred ten RPM. Even under a seven-hundred-milliamp inrush slam, our three-point-three-volt rail stayed glued at thirty-two ninety millivolts—barely four millivolts on full blast, and dead-flat zero on the ten-percent kick.
# （ゼーゼー言っていた 400 ミリ秒の起動時間は 20 倍速の 20 ミリ秒へ縮み、ファンは 6,840 RPM から一気に 8,610 RPM で咆哮を上げた。700 mA の突入電流を喰らっている真っ最中でも、3.3V レールは 3,290 mV にピタッと張り付いたまま――フル加速でもわずか 4 mV、10% キックに至っては 0 mV 変動の完全フラットだった。）

# [PAUSE 0.6s]
# [VISUAL: Sports car shedding a boat anchor while a $2,000 scope gathers dust on a shelf and the "v4 Redesign" lands in the trash]
@DEV: Our twenty-seven-dollar board was never sick—it was a sports car dragging a boat anchor. My two-thousand-dollar bench scope? Never even switched it on. That shiny v4 redesign? Straight in the trash.
# （27 ドルの基板は最初から病弱じゃなかった――船のイカリを引きずっていたスポーツカーだっただけだ。机の 2,000 ドルのベンチオシロ？ 一度も電源を入れていない。キラキラの v4 改版案？ そのままゴミ箱行きだ。）

@DEV: Off the breadboard, the real world is full of coffee-stirrer cables and sealed boxes your probes can't reach. So stop leaving your eyes on the lab desk. Stuff a six-hundred-byte flight recorder inside the chip—smaller than a single email—and next time your AI grabs a scalpel, those six hundred bytes might just unlock eight thousand six hundred ten RPM. See you on the next episode of Off the Breadboard.
# （ブレッドボードの外の現実世界は、マドラーみたいなケーブルとプローブの届かない密閉ボックスだらけだ。だからラボの机に「目」を置き去りにするのはもうやめろ。メール 1 通より小さい 600 バイトのフライトレコーダーをチップに詰め込め――次に AI がメスを握ったとき、その 600 バイトが 8,610 RPM を解放してくれるかもしれないぜ。また次回の『Off the Breadboard』で会おう。）
