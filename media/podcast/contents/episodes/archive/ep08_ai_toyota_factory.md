# Episode 08: I Tried to Design a PCB in 5 Hours With AI—And Reinvented a 1970s Toyota Factory
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep08_stage1_ai_toyota_factory.md)

# [VISUAL: Terminal dashboard — 5 hours elapsed, 69 parts, 309 wires, 5 schematic pages, 54/54 nets matched, 0 DRC errors — followed by a red banner: PROJECT-WIDE EMERGENCY STOP]
@DEV: Today, I tried to crush a full month of hardware design into five hours with AI. Sixty-nine parts, three hundred and nine wires, five crisp schematic pages, fifty-four nets matched, zero DRC errors—done before dinner.
# （今日、俺はAIを使って丸1か月分のハードウェア設計を5時間に圧縮しようとした。69部品、309配線、端正な5ページの回路図、54ネット全一致、DRCエラー0件――晩飯前に終わらせたんだ。）

@DEV: And then, at hour five, I slammed the emergency stop button without ordering a single board.
# （そして5時間目、俺は基板を1枚も発注せずに非常停止ボタンを叩き込んだ。）

# [PAUSE 0.4s]
@DEV: I know what you're screaming right now. "Zero DRC errors in five hours?! Every net matched?! If it passed every check, why on earth did you pull the plug?!"
# （今あんたが叫んでいることは分かってる。「5時間でDRCエラー0なんだろ？！ 全ネット一致なんだろ？！ 全チェックを通ったのに、なんで非常停止を引いたんだよ？！」ってな。）

# [PAUSE 0.4s]
# [VISUAL: Green "DRC: 0 ERRORS" stamp sitting on top of a schematic full of hidden electrical traps]
@DEV: Because DRC didn't save me—it lied to my face. DRC is just a spellchecker. It certified zero typos in a contract that says, "Turn on the gas stove and lock every window."
# （DRCは俺を救ったんじゃない――面と向かって嘘をついたからだ。DRCなんてただのスペルチェッカーだよ。誤字脱字0件で「ガス栓を開けて全部の窓に鍵をかけろ」と書いてある契約書に合格スタンプを押しただけなんだ。）

@DEV: Open the autopsy report from my five-hour speedrun. First, the quiet traps: a USB-C connector sold as minus forty degrees online whose actual PDF admits minus thirty—and an eFuse whose fault pin stays silent during overvoltage.
# （5時間スピードランの検死報告書を開いてみよう。まず静かな罠から――Web表記マイナス40度なのに原本PDFではマイナス30度のUSB-Cコネクタ、それに過電圧でもフォルトピンが黙り込むeFuseだ。）

# [PAUSE 0.4s]
# [VISUAL: Page 4 schematic exploding into 25 discrete parts — 36% of the entire ADX CORE U board — around one debug USB-C jack]
@DEV: Then comes my masterpiece—Page Four, the debug USB port. Out of sixty-nine parts on ADX CORE U, twenty-five parts—thirty-six percent of the whole board—were just babysitting ONE debug USB jack.
# （そして俺の傑作、Page 4――デバッグ用USBポートだ。ADX CORE U 全体の69部品のうち、25部品――基板全体の36%が、たかがデバッグ用USBジャック1個の子守りに占領されていた。）

@DEV: I demanded six conflicting wishes from one port—microamp sleep, zero back-feeding, twelve-volt survival, and clean hot-plugging. To stop hot-plug drops, I added a ten-nanofarad capacitor. Result? On cold boot, ninety-four percent of the power ramp shot straight through it—the USB circuit woke up with NO cable plugged in.
# （たった1個のポートに6つも相反するワガママを詰め込んだからだ――マイクロアンペア睡眠、逆流ゼロ、12V耐性、安全なホットプラグ。電圧降下を止めるため10ナノファラッドのコンデンサを貼ったらどうなったか？ 電源投入時、立ち上がり電圧の94%が素通りし――USBケーブルが刺さっていないのに勝手に起動した。）

@DEV: So I added a voltage monitor to fix turn-on. Result on unplug? The microcontroller's UART pin back-fed through the USB chip's ESD diode—yank the cable out, and the blue LED stays glowing FOREVER like an undead zombie.
# （そこで起動を直すため電圧監視を足した。今度は抜去時に何が起きたか？ マイコンのUARTピンがUSBチップのESDダイオード経由で逆給電し――ケーブルを抜いても青LEDが永遠に消えないゾンビ回路になったんだよ。）

# [PAUSE 0.4s]
@DEV: Worse still, my first instinct was to patch it again: "Easy! One more MOSFET, two more resistors—twenty-eight discrete parts, passes the math, AND saves one-point-nine cents!"
# （さらに恥ずかしいことに、俺の最初の反射神経はまたパッチを当てることだった。「楽勝だ！ MOSFET 1個と抵抗2個を足せば28部品で計算も通るし、1.9セント安くなるぞ！」ってな。）

@DEV: Twenty-eight parts in a Rube Goldberg machine to save one-point-nine cents. That's when it hit me: I crammed procurement, architecture, schematics, and debugging into one giant five-hour chat thread—dragging a one-month brain through an AI blender and pouring an unfrozen power spec into wet concrete behind green DRC checkmarks.
# （1.9セント節約するための28部品のピタゴラスイッチだ。そこで目が覚めた。俺は調達もアーキテクチャも回路図もデバッグも1本の5時間チャットにぶち込み――1か月の設計脳をAIミキサーにかけた結果、未凍結の電源仕様を緑のDRCチェックマークの裏で生コンクリート詰めにしていたんだ。）

# [PAUSE 0.5s]
# [VISUAL: One giant chaotic chat thread shattering into 7 isolated stations with strict handoff manuals and an Andon pull-cord]
@DEV: Now you're thinking, "Okay—write cleaner prompts tomorrow and tell the AI to think harder!"
# （あんたはこう思ってるはずだ。「分かった――明日はもっと丁寧なプロンプトを書いて、AIにもっとよく考えさせればいいんだろ！」ってな。）

@DEV: No. I did the exact opposite. First, I fired the omniscient chat thread and hired seven amnesiacs.
# （いや、真逆をやった。第1に、万能な1本のチャットをクビにして、「7人の記憶喪失」を雇うことにしたんだ。）

@DEV: Seven separate threads—Architect, Procurement, Schematic, Hostile Auditor, Placement, Routing, Manufacturing. Nobody can read the previous chat history. Zero tribal memory, zero sunk-cost excuses. Each desk only passes machine-verified data and a one-page user manual. If layout gets stuck, no taping three resistors onto the circuit—pull the Andon cord and stop the line.
# （独立した7つのスレッドだ――アーキテクト、調達、回路図、敵対的監査、配置、配線、製造。前工程のチャット履歴は一切読めない。思い込みゼロ、サンクコストの言い訳ゼロ。次の机へ渡すのは機械検証データと1ページの利用書だけ。配線で行き詰まっても抵抗3本を勝手に足すのは厳禁――アンドン紐を引いてラインを止める。）

# [PAUSE 0.4s]
# [VISUAL: 5 schematic pages exploding into 17 pages under the "pad >= 3 = 1 page" rule — 7 of 17 pages (41%) highlighted in red as USB Debug]
@DEV: Rule Two: the Three-Pin Quarantine. Any part with three or more pads gets its own page—only two-pin passives allowed beside it. Run that on ADX CORE U, and five neat pages explode into seventeen. Before you draw a single wire, seven out of seventeen pages—forty-one percent of the binder—screams "debug USB port." Bloat becomes impossible to hide.
# （第2のルール――「3ピン隔離法」だ。パッド3本以上の部品は1部品1ページへ隔離し、同居は2端子の受動部品だけ。これを ADX CORE U に当てはめると、5ページは一気に17ページへ展開され、1本も線を引く前に全17ページ中7ページ――バインダーの41%が「デバッグUSBポート」だと叫び始める。肥大化は隠せなくなるんだ。）

@DEV: Rule Three: deliberately slow down. One Freeze Ledger—Open, Draft, or Frozen—one small freeze a day, five days to finish. Still four to ten times faster than a month, just slow enough for a human brain to sleep on it.
# （第3のルール――わざと遅くする。1枚の仕様凍結台帳に「未検討・検証中・凍結済」を刻み、1日1凍結で5日かける。それでも1か月の4倍から10倍は速く、人間の脳が一晩寝かせられる速度だ。）

# [PAUSE 0.6s]
# [VISUAL: A 2026 AI terminal morphing into a 1970s Toyota assembly line — specialist stations, handoff sheets, visual boards, and an Andon cord]
@DEV: Then I stepped back and stared at what I had just engineered.
# （そこで俺は一歩引いて、自分が組み上げたものをじっと眺めた。）

@DEV: I wired a twenty twenty-six AI agent into PCB CAD to build hardware in five hours—and by midnight, I had seven isolated departments, strict handoff manuals, visual bloat detection, a daily freeze ledger, and an emergency pull-cord that halts the line.
# （2026年最先端のAIをPCB CADに繋いで5時間で基板を作るはずだった――なのに真夜中に行き着いたのは、7つの独立部署、厳格な引継書、肥大化の見える化、毎日の凍結台帳、そしてラインを止める非常停止の紐だった。）

@DEV: I didn't invent the future of AI engineering. I just reinvented a nineteen-seventies Toyota factory.
# （俺はAI工学の未来を発明したんじゃない。1970年代のトヨタ工場を再発明しただけだったんだよ。）

# [PAUSE 0.5s]
# [VISUAL: A fresh single giant chat window opening with the cursor typing: "Just add 3 resistors to Page 4, 10 minutes max..."]
@DEV: Looks terrible on a Silicon Valley pitch deck. Actually ships working boards. So I shut down the old sandbox and swore off giant marathon chats forever.
# （シリコンバレーの投資家向けピッチ資料には最悪の見栄えだ。でも動く基板は出荷できる。というわけで俺は古いサンドボックスを閉じ、巨大な1本チャットを永遠に封印すると誓ったんだ。）

@DEV: ...And then, ten minutes later, I caught myself opening one giant chat window anyway, typing, "Just add three resistors to Page Four, it'll take ten minutes." Better close this browser tab before I break my own factory. See you on the next episode of Off the Breadboard.
# （……そしてその10分後、俺はまた1本の巨大なチャットウィンドウを開いて、「Page 4 に抵抗を3本足すだけ、10分で終わる」と打ち込んでいる自分を見つけてしまった。自分の工場を自分でぶっ壊す前に、このブラウザのタブを閉じておくとしよう。また次回の『Off the Breadboard』で会おう。）
