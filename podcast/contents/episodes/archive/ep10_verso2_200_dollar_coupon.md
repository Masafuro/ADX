# Episode 10: A 7-Hour AI PCB Design Sprint for a Free Coupon—And a $200 Multimeter
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep10_stage1_verso2_200_dollar_coupon.md)

# [VISUAL: JLCPCB order confirmation for ADX CORE-U, followed by an EasyEDA Spark coupon banner stamped "ELIGIBLE BEFORE ORDERING ONLY"]
@DEV: Right after I hit the order button on ADX CORE U at JLCPCB, I realized something heartbreaking: once you already place your order, you can't claim an EasyEDA Spark manufacturing coupon for it.
# （JLCPCBで ADX CORE U の発注ボタンを押した直後、胸が張り裂ける事実に気づいた――先に発注してしまうと、もう EasyEDA Spark の製造クーポンがもらえないんだ。）

@DEV: So with the Spark deadline breathing down my neck, I decided to whip up a quick side board to grab a coupon and have some fun. Seven hours of furious PCB design later, I had a four-layer, twenty-four-bit isolated multimeter—and a two-hundred-dollar quote for two boards.
# （だからSparkの締切が首筋に迫る中、「じゃあ軽く1枚作ってクーポンで遊ぼう」と決め込んだ。そして7時間の怒涛の基板設計の末に手に入れたのは、4層・24ビット絶縁マルチメータと……「2枚で200ドル」の見積書だった。）

# [PAUSE 0.4s]
@DEV: I know what you're screaming. "You chased a free coupon, built an isolated instrument in seven hours, and produced a hundred-dollar device with no screen?!"
# （あんたが今叫んでることはわかってる。「無料クーポン目当てで7時間の絶縁計測器を作って、あげく画面すら付いていない『1枚100ドル』の代物を生み出したのか？！」ってな。）

# [PAUSE 0.4s]
# [VISUAL: Dense 44-page VERSO-4 schematic diagram fading to a red stamp: "ARCHIVED MID-FLIGHT — COMPLEXITY CEILING EXCEEDED"]
@DEV: It actually started even crazier than that. After ADX CORE U and our prototype card, our Gemini 4 Neon and EasyEDA Pro MCP pipeline had gotten scary-good—so I got cocky.
# （実を言うと、最初はもっと無茶だった。ADX CORE U と試作カードを経て、Gemini 4 Neon と EasyEDA Pro の MCP パイプラインが恐ろしいほど実用レベルに近づいていた――それで俺は調子に乗ったんだ。）

@DEV: I started VERSO 4: a four-terminal Swiss Army knife packing an oscilloscope, multimeter, current profiler, logic analyzer, and waveform generator into one box. Forty-plus schematic pages of dense mixed-signal madness.
# （俺が始めたのは VERSO 4――オシロ、マルチメータ、電流プロファイラ、ロジアナ、波形発生器を1箱に詰め込んだ4端子のスイスアーミーナイフだ。40ページ超の回路図に及ぶ高密度ミックスドシグナルの狂気だよ。）

@DEV: Then, midway through schematics, my gut sounded a cold alarm: this complexity had crossed our AI pipeline's real capacity. The AI would have kept adding parts forever, so I pulled the ultimate Andon cord—I killed VERSO 4 on the spot.
# （ところが回路図のまさに途中で、腹の底から冷たい警報が鳴った――この複雑さは今のAIパイプラインのキャパを超えている、と。AIは放っておけば永遠に部品を足し続ける。だから俺は最大のアンドン紐を引いた――その場で VERSO 4 を殺したんだ。）

# [PAUSE 0.5s]
# [VISUAL: Swiss Army knife dissolving into a clean 2-terminal scalpel — VERSO-2 block diagram: 2 terminals (V/Ω, COM), 2.5 kVrms USB isolation moat, single +3.3V ADS131M04]
@DEV: With the Spark deadline closing in, I amputated that Swiss Army knife down to a single scalpel: VERSO 2. Two terminals only—voltage, resistance, and common. No screen, no rotary dial, no battery, no current shunt, no mechanical relays, and no negative power rail.
# （Sparkの締切が迫る中、俺はそのスイスアーミーナイフを解体してメス1本へ削ぎ落とした――それが VERSO 2 だ。2端子オンリー、電圧・抵抗とCOMだけ。画面なし、ダイヤルなし、電池なし、電流シャントなし、機械式リレーなし、負電源レールもなし。）

@DEV: All the muscle went into one clean job: a two-point-five-kilovolt USB galvanic isolation moat so you never turn a thousand-dollar Android phone into an expensive fuse, plus a twenty-four-bit ADC whose internal negative charge pump measures plus-or-minus sixty volts DC off a single three-point-three-volt rail.
# （すべての筋力をたった1つの綺麗な仕事へ集中させた。1,000ドルのAndroidスマホを「高価なヒューズ」へ変えないための2.5キロボルトUSBガルバニック絶縁の堀と、単一3.3ボルト電源のまま内蔵負チャージポンプで±60ボルトDCを測れる24ビットADCだ。）

# [PAUSE 0.5s]
# [VISUAL: Fast kinetic timeline on December 5th: 08:08 Android OTG 20 Hz -> 09:03 G0 -> 10:45 G2 -> 11:55 G4 -> 14:38 G5 -> 15:15 G5.1/G6 -> 15:59 G9 Release (6h 56m)]
@DEV: Now watch the clock on December fifth. At eight oh eight A.M.—before freezing a single schematic—a Raspberry Pi Pico was already streaming twenty-hertz waveforms over USB-C OTG to my Kotlin Android app. Two hundred seventy-four samples, zero dropped frames, CSV exported.
# （さあ、12月5日の時計を見てくれ。朝8時08分――回路図を1枚も凍結する前から、Raspberry Pi Pico がUSB-C OTG経由でKotlin製Androidアプリへ20ヘルツの波形を流していた。274サンプル、欠損ゼロ、CSV書き出しまで完了だ。）

@DEV: Then the hardware sprint fired off. Nine oh three A.M.: Gate Zero concept and parts database frozen. Nine fifteen: eighteen-page architecture frozen. Ten forty-five: all eighteen schematics drawn and audited against original PDF datasheets.
# （そこからハードウェア・スプリントの号砲が鳴った。午前9時03分、Gate 0の構想と部品DBを凍結。9時15分、18頁のアーキテクチャ凍結。10時45分、全18頁の回路図描画と原本PDFデータシート監査が完了。）

@DEV: Eleven fifty-five: four-layer placement locked with a six-millimeter isolation moat. Two thirty-eight P.M.: seventy-one nets routed. Three fifty-nine P.M.: Gate Nine JLCPCB release package frozen—zero Live DRC errors, and a binary Gerber audit proving zero copper intrusions across all four layers.
# （11時55分、幅6ミリの絶縁モート付きで4層配置をロック。午後2時38分、71ネット配線完了。午後3時59分、Gate 9のJLCPCB製造パッケージを完全凍結――Live DRCゼロ、バイナリ・ガーバー監査で全4層の絶縁バリアへの銅箔侵入0件まで証明した。）

# [PAUSE 0.5s]
# [VISUAL: Four amber Andon cards flashing along the 7-hour timeline — G0 PTC math, G2 5.1V Zener & 54-ohm USB, G5 CC1 net-tie catch, G6->G5.1 unfreeze]
@DEV: Six hours and fifty-six minutes. Remember Episode 8, where a five-hour AI speedrun blew up into a zombie USB port? You're probably yelling, "No way the AI one-shotted that!"
# （6時間56分だ。5時間のAIスピードランがゾンビUSBで爆死した第8話を覚えているなら、あんたは叫んでいるはずだ。「そんなのAIが一発成功するわけがない！」って。）

@DEV: It didn't. Inside those seven hours, we triggered FOUR real Andon stops. Gate Zero math caught a slow polymer PTC fuse that would let sixty volts fry our PhotoMOS—gone. Gate Two PDF audits caught an overheating five-point-one-volt Zener, a doubled fifty-four-ohm USB termination, and tiny SMD input pads banana leads would rip clean off the board.
# （一発成功なんてしていない。その7時間の中に、4回の本物のアンドン停止があった。Gate 0の計算は、60ボルトでPhotoMOSを焼き切る遅いポリマーPTCヒューズを検知して廃止。Gate 2のPDF監査は、過熱する5.1ボルトツェナー、54オームに倍増したUSB二重終端、バナナリードで基板からペリッと剥がれかねない小型SMD入力パッドを炙り出した。）

@DEV: At Gate Five, my own eyes caught USB CC1 slicing through a net-tie keepout. At Gate Six, finish checks caught five trapped capacitor ground pads—so we formally unfroze Gate Five, reserved ninety-six dedicated vias, and re-froze clean. On Episode 8 the train crashed because nobody could brake; this time it finished in seven hours because we slammed on the brakes four times.
# （Gate 5では俺の目視で、USB CC1がネットタイ禁止領域を貫通しているのを発見。Gate 6のフィニッシュ検査では閉塞したコンデンサのGNDパッド5個を検知――正規にGate 5を解凍して96本の専用ビアを予約し、綺麗に再凍結した。第8話で列車が大破したのは誰もブレーキを引けなかったから。今回7時間で完走できたのは、4回ちゃんと急ブレーキを踏めたからだ。）

# [PAUSE 0.6s]
# [VISUAL: JLCPCB PCBA Checkout Quote — "Qty: 2 pcs (EasyEDA Spark Limit) — Total: $200.00" with a giant cartoon laugh]
@DEV: We beat the Spark deadline. Then I uploaded the files to JLCPCB PCBA for the two-board Spark limit, hit calculate... and burst out laughing.
# （無事にSparkの締切に間に合わせた。それから上限2枚でJLCPCB PCBAへファイルを上げて、見積もりボタンを押して……机の前で本気で吹き出したよ。）

@DEV: Two hundred dollars. One hundred dollars a board—for a screenless, dial-less, battery-less "entry-level" multimeter. Forty-five unique parts, dozens of Extended feeder fees, isolation chips, and a two-piece run. You could buy three decent pocket multimeters with real LCDs and still have lunch money left.
# （200ドル。1枚100ドルだ――画面も、ダイヤルも、電池もない「エントリー向け」マルチメータが、だぞ。45種類のユニーク部品、何十本ものExtended部品フィーダー代、絶縁IC、そして2枚だけの試作ロット。本物のLCD付きポケットテスターを3台買って、まだ昼飯代が残る値段だ。）

# [PAUSE 0.5s]
# [VISUAL: Split comparison — Clock shrinking "1 Month -> 7 Hours" vs Factory Invoice stubbornly stamped "$200.00"]
@DEV: There is zero chance this becomes a retail product at that price. And honestly, that punchline is the whole truth of AI hardware right now.
# （この価格じゃ製品化できる見込みはゼロだ。でも正直、そのオチこそが今のAIハードウェアの真実を言い当てている。）

@DEV: Pair an AI pipeline with ruthless subtraction and a human willing to kill a forty-page monster mid-flight, and you can compress a month of mixed-signal design into seven hours. What AI still cannot compress is Shenzhen's feeder setup fee and small-batch economics.
# （AIパイプラインに容赦ない引き算と、40ページの怪物を途中で殺せる人間の決断を組み合わせれば、1ヶ月のミックスドシグナル設計を7時間に圧縮できる。それでもAIが圧縮できないものがある――深セン工場のフィーダー段取り費と、少量試作の経済法則だ。）

@DEV: Still—if EasyEDA Spark approves it, I'll finally get my free coupon. Even if it took a hundred-dollar screenless multimeter to earn it. See you on the next episode of Off the Breadboard.
# （それでも EasyEDA Spark の審査が通れば、ようやく俺の無料クーポンが手に入る。そのために1枚100ドルの画面なしマルチメータを作る羽目になったとしてもな。また次回の『Off the Breadboard』で会おう。）
