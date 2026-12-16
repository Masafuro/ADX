# Stage 1 Dialectic Draft (v1 Engine): Episode 12
# Theme: Your $2,000 Oscilloscope Doesn't Fit in the Box — 机の豪華オシロは箱を閉じた瞬間に置いていかれる。だから $27 の 8-bit マイコンの余り RAM たった 600 バイトに「フライトレコーダー（ミニパワーオシロ）」を詰め込んだら、初フライトで AI 外科医の「不要な開胸手術（v4 改版）」を止め、基板を 8,610 RPM で覚醒させた痛快逆転劇
# Framework: show_bible.md (v5 Stage 1: DEV vs ECHO Adversarial Dialectic)
# Tone Note: エンタメ全振り（脱・TED トーク説教 / 脱・自虐）。航空機事故調査スリラー×コメディのテンポと、英語圏でクールに響く極限ミニマリズム（Demoscene / Flight Recorder swagger）で押し切る。
# Source Memos & Logs:
#   - firmware/sandbox/CORE-U_MCP/v1/results/windows_gate1_direct_power_report.md
#   - firmware/sandbox/CORE-U_MCP/v1/REVIEW_REPORT.md
#   - firmware/sandbox/CORE-U_MCP/CONCEPT.md
#   - memo/99_Cafe/2026-12-16_morning_coffee_v2_self_recovery_and_honest_grumbles.md

# --- Phase 1: The Agenda & The Taboo ---

@ECHO: Session opened, Dev. Wait a second—I just pulled your latest commit for ADX CORE U, and my parser thinks this is a typo. Did you seriously label a six-hundred-byte RAM array... "mini power oscilloscope"?!
# （回線を開きました、Dev。ちょっと待ってください――ADX CORE U の最新コミットを引いたんですが、パーサーが誤字だと言っていますよ。本気で 600 バイトの RAM 配列に……「ミニパワーオシロスコープ」って名前を付けたんですか？！）

@DEV: Not a typo, Echo. Six hundred bytes of leftover SRAM on a ten-megahertz, eight-bit chip. No bench probe, no FPGA, no two-thousand-dollar Tektronix sitting on the desk.
# （誤字じゃないぞ、Echo。10 MHz の 8-bit チップの余り SRAM、たった 600 バイトだ。ベンチプローブなし、FPGA なし、机に鎮座する 2,000 ドルのテクトロニクスもなし。）

@DEV: Because here is the dirty secret nobody talks about in hardware labs: **your two-thousand-dollar oscilloscope doesn't fit in the box.**
# （なぜなら、ハードウェア開発の現場で誰も口にしない不都合な真実があるからだ。**お前の 2,000 ドルのオシロスコープは、箱に入らない。**）

@DEV: Sure, on a breadboard, that big shiny bench scope is king. Four channels, gigahertz bandwidth, gorgeous touchscreen. Then you bolt your board inside a metal enclosure, ship it to a real desk, or plug it into somebody's sketchy power brick—and where is your two-thousand-dollar scope? Sitting back in your lab, completely useless.
# （たしかにブレッドボードの上じゃ、あのデカくてピカピカのベンチオシロは無敵の王様だ。4 チャンネル、ギガヘルツ帯域、美しいタッチスクリーン。でも基板を金属ケースにネジ止めして外へ出した瞬間、あるいは誰かの怪しい AC アダプタに繋いだ瞬間――2,000 ドルのオシロはどこにいる？ 自分のラボの机の上に取り残されて、完全に無力だ。）

@DEV: Airlines figured this out seventy years ago. You don't chase a commercial jet through a thunderstorm with a lab bench strapped to the wing. **You bolt a black box inside the plane.** So I bolted a six-hundred-byte flight recorder straight inside my twenty-seven-dollar microcontroller.
# （航空業界は 70 年前にこの答えを出してたんだよ。雷雲を飛ぶ旅客機を、翼に試験ベンチを括り付けて追いかけたりしないだろ？ **機体の中にブラックボックスを積むんだ。** だから俺も、27 ドルのマイコンの中に 600 バイトのフライトレコーダーを直接ぶち込んだ。）

# --- Phase 2: The Sarcastic Invalidation ---

@ECHO: *(Static burst of laughter)* Oh, come on, Dev! Calling six hundred bytes a "flight recorder" is like calling a Post-it note an encyclopedia!
# （（ノイズ交じりの爆笑）ちょっと勘弁してくださいよ、Dev！ 600 バイトを「フライトレコーダー」って呼ぶのは、付箋 1 枚を百科事典って呼ぶようなものですよ！）

@ECHO: Let's do the math! A single screenshot from a real bench oscilloscope is **megabytes**! Six hundred bytes is literally smaller than the text of a single spam email! How many samples are you even cramming into that—a hundred and fifty points?! At what, five hundred hertz?!
# （計算してみましょうよ！ 本物のベンチオシロのスクリーンショット 1 枚だって**数メガバイト**ですよ！ 600 バイトなんて、迷惑メール 1 通のテキストより小さいじゃないですか！ そこに何サンプル詰め込んでるんです――たった 150 点？！ しかもサンプリング周波数いくつです、500 Hz ですか？！）

@ECHO: Five hundred hertz isn't an oscilloscope, Dev—that's a **flipbook drawn with a crayon**! You're practically blind! What could a six-hundred-byte toy possibly catch besides a slow-motion light switch?!
# （500 Hz なんてオシロスコープじゃありませんよ、Dev――**クレヨンで描いたパラパラ漫画**です！ ほとんど目隠し状態じゃないですか！ 600 バイトのオモチャに、スローモーションの照明スイッチ以外に一体何が撮れるんですか？！）

# --- Phase 3: The Physics Flex & The Maiden Flight Thriller ---

@DEV: *(Grinning)* Careful, Echo—don't insult the crayon until you check the physics.
# （（ニヤッと笑って）気をつけろよ、Echo――物理を計算する前にクレヨン扱いするな。）

@DEV: Look at the analog RC filter sitting on our `VBUS` sense pin: its cutoff frequency is right around **318 hertz**—a half-millisecond time constant. I don't need a gigahertz probe to catch a motor inrush or a power-rail collapse! Sampling voltage and current every two milliseconds—five hundred hertz across a hundred and fifty points, four bytes each—gives me a **300-millisecond high-speed window** matched dead-on to the analog physics of the board.
# （俺たちの `VBUS` 計測ピンに入ってるアナログ RC フィルタを見てみろ。カットオフ周波数はちょうど **318 Hz**――時定数 0.5 ミリ秒だ。モーターの突入電流や電源崩壊を捕まえるのにギガヘルツのプローブなんか要らない！ 電圧と電流を 2 ミリ秒ごと――500 Hz で 150 点、1 点 4 バイトで録れば、基板のアナログ物理帯域にドンピシャで噛み合う **300 ミリ秒の高速ウィンドウ** になるんだよ。）

@DEV: And get this: on its very first maiden flight, that "crayon flipbook" caught a full-blown **horror movie**—and stopped my AI from performing unnecessary open-heart surgery on a perfectly healthy PCB.
# （しかも聞けよ。初フライトのいきなり一発目で、その「クレヨンのパラパラ漫画」がガチの**ホラー映画**を録画して――さらに、完璧に健康な基板に俺の AI が不要な開胸手術をしかけたのを止めてみせたんだ。）

@ECHO: Wait—open-heart surgery?! What happened on the maiden flight?!
# （待ってください――開胸手術？！ 初フライトで何が起きたんですか？！）

@DEV: Remember back in Episode 11 when our AI Boss swept a five-volt PWM fan and casually noticed 4.22 ohms of resistance? We wanted to see what the power rail actually looked like at the instant the fan kicked on—so we triggered our six-hundred-byte black box over USB.
# （第 11 話で、AI 上司が 5V の PWM ファンをスイープしてサラッと「4.22 Ω の抵抗がありますね」って言ったの覚えてるか？ ファンが起動する瞬間に電源レールがどうなってるか見たくて、USB 越しに 600 バイトのブラックボックスをトリガしたんだ。）

@DEV: And boom—the tape came back looking like a **plane crash**. Five volts plunged all the way down to **2.30 volts**. The fan choked into **132 back-to-back under-voltage hiccups**, coughing and wheezing for **400 milliseconds** just to start spinning. Even our regulated 3.3-volt MCU rail shook like an earthquake—dropping to **2.42 volts**, way below the 2.7-volt spec minimum for ten megahertz!
# （そしたらドカン――返ってきたテープがまるで**飛行機事故**だった。5V が一気に **2.30 V** まで急落。ファンは低電圧ロックアウト（UVLO）のしゃっくりを **132 回連発**して、回り始めるだけで **400 ミリ秒**もゼーゼー喘いでる。おまけに 3.3V のマイコン電源まで地震みたいに揺れて、**2.42 V**――10 MHz 動作の最低規格 2.7 V をぶっちぎって下に落ちてたんだ！）

@ECHO: Hold on! If `VDD` crashed to 2.42 volts, why didn't your eight-bit microcontroller brown out, reboot, and lose the whole recording?!
# （ちょっと待ってください！ `VDD` が 2.42 V まで落ちたなら、なんで 8-bit マイコンがブラウンアウトリセットして録画データを吹き飛ばさなかったんですか？！）

@DEV: *(Laughing)* That's my favorite comedy beat in the whole log! I read the fuses—and from the factory, the Brown-Out Detector (`BODCFG`) was set to `0x00`. Completely turned off!
# （（吹き出しながら）そこが今回のログで俺が一番笑った場面だよ！ ヒューズを読んでみたら、工場出荷状態でブラウンアウト検出（`BODCFG`）が `0x00`――完全 OFF になってたんだ！）

@DEV: So while the power rail was falling off a cliff, this tiny twenty-seven-dollar chip literally **forgot how to die**, rode out a 2.42-volt brown-out like an armored cockroach, filmed its own crash landing in six hundred bytes, and mailed the black-box tape straight back to my AI!
# （だから電源レールが崖から落ちてる最中、このちっぽけな 27 ドルのチップは文字通り**「死ぬのを忘れて」**、2.42 V の停電寸前を装甲ゴキブリみたいに耐え抜き、自分の墜落着陸を 600 バイトに録画して、そのまま AI の元へブラックボックスのテープを送り届けてきやがった！）

@ECHO: Okay, that chip deserves a medal—Wait, so what did your AI Boss say when it saw a 2.30-volt crash and 132 hiccups?!
# （なるほど、そのチップには勲章モノですね――で、2.30 V の急落と 132 回のしゃっくりを見た AI 上司は何と言ったんですか？！）

@DEV: Oh, it went full **over-caffeinated surgeon begging to do open-heart surgery**! Eyes gleaming, scalpel out: *"Clear diagnosis! Your board's power design is too weak! Let's spin revision v4 right now—giant bulk capacitors, isolated 3.3-volt LDO hold-up circuit, fresh Shenzhen fab order!"*
# （そりゃもう、**カフェイン過剰で今すぐ開胸手術をしたがる外科医**そのものだったよ！ 目をキラキラさせてメスを構えながら、「明確な診断が出ました！ 基板の電源設計が弱すぎます！ 今すぐ v4 改版を回しましょう――巨大バルクコンデンサ、3.3V LDO のホールドアップ分離回路、深センへ新規発注です！」ってな！）

@DEV: And here is the scary—and hilarious—thing about AI on a hardware bench: hand an AI a dramatic-looking disaster graph, and it will *never* say, "Hey, check your cables." It will happily design you a gorgeous, eloquent, **completely unnecessary two-week PCB redesign**.
# （ここがハードウェアの机の上での AI の怖くて笑えるところだ。ドラマチックな大惨事グラフを AI に渡すと、AI は絶対に「ねえ、ケーブル確認した？」とは言わない。その代わり、うっとりするほど立派で説得力たっぷりの、**まったく不要な 2 週間コースの基板改版**をノリノリで設計してくるんだよ。）

@ECHO: Wait—so you didn't let it cut the board open?! What stopped you?!
# （待ってください――じゃあ、基板にメスを入れさせなかったんですか？！ 何があなたを止めたんです？）

@DEV: Our six-hundred-byte black box—and fourth-grade arithmetic! Look at the schematic: every copper trace, connector, and eFuse from the USB-C power port to the fan adds up to **0.10 ohms**. Meanwhile, our black box measured **4.22 ohms**.
# （600 バイトのブラックボックスと、小学校 4 年生の算数だ！ 回路図を見てみろ――USB-C 電源ポートからファンまでの銅箔、コネクタ、eFuse を全部足しても **0.10 Ω** だ。なのにブラックボックスは **4.22 Ω** を記録してる。）

@DEV: That's a **forty-times discrepancy**! You don't accidentally hide four whole ohms on a tiny copper board. That means the villain wasn't *inside* our board—it was **outside**, choking the fuel line!
# （**40 倍の矛盾**だぞ！ ちっぽけな銅箔基板の中に 4 オーム丸ごとかくれんぼなんかできない。つまり犯人は基板の「中」じゃない――**「外」**で燃料ホースを絞め上げてたんだ！）

@DEV: I looked down at the bench, and there it was: a USB isolator—with its tiny internal DC-DC converter—sitting right on the `USB-POW` power port instead of the `USB-COM` data port. We were forcing a high-speed five-volt fan to **drink a thick milkshake through a coffee stirrer**!
# （机の下を覗いたら、犯人がそこにいた。ちっちゃい絶縁 DC-DC を内蔵した USB アイソレーターが、通信側の `USB-COM` じゃなく電源側の `USB-POW` に挟まってたんだ。高速 5V ファンに、**細いマドラーで濃厚なミルクシェイクを吸わせてた**んだよ！）

@ECHO: *(Gasping)* Wait—the board had two USB-C ports, power and data, and the isolator was choking the power rail?! So what happened when you moved that ONE cable to `USB-COM` and hit capture on your 600-byte scope?!
# （（息を呑む）ちょっと待ってください――基板には電源とデータの 2 つの USB-C ポートがあって、アイソレーターが電源側を絞め上げてたんですか？！ で、その 1 本のケーブルを `USB-COM` に移して、600 バイトのオシロで再撮影したらどうなったんですか？！）

@DEV: Watch a twenty-seven-dollar board come back from the dead in one second flat.
# （27 ドルの基板が 1 秒で蘇る瞬間を見てみろ。）

@DEV: Effective resistance dropped from **4.22 ohms** straight down to **0.070 ohms**—sixty times lower! The **132 UVLO hiccups** vanished to **zero**! That wheezing **400-millisecond** spin-up? Collapsed to **20 milliseconds**—twenty times faster! The fan stopped sulking at 6,840 RPM and roared straight up to **8,610 RPM**!
# （実効抵抗は **4.22 Ω** から一気に **0.070 Ω** へ――60 分の 1 だ！ **132 回の UVLO しゃっくり**は完全に **ゼロ**！ ゼーゼー言ってた **400 ミリ秒**の起動時間は **20 ミリ秒**へ――20 倍速！ 6,840 RPM でふてくされてたファンが一気に **8,610 RPM** で咆哮を上げたぞ！）

@DEV: And here is the mic-drop: even while the fan slammed the board with a **700-milliamp inrush spike**, our 3.3-volt MCU rail stayed glued at **3,290 millivolts**—barely twitching by four millivolts on full blast, and dead-flat **zero millivolts** of wobble on the ten-percent kick!
# （そしてトドメのマイクドロップだ。ファンが **700 mA の突入スパイク**をぶちかましてる真っ最中でも、3.3V マイコン電源は **3,290 mV** にピタッと張り付いたまま――フル加速でもわずか 4 mV しか揺れず、10% キックに至っては **0 mV 変動の完全フラット** だ！）

# --- Phase 4: The Cool, Cheeky Sign-Off (Zero Sermon) ---

@ECHO: *(Slow, stunned applause)* Wait a minute... let me get this straight. Your twenty-seven-dollar board was never sick at all—it was a **sports car dragging a boat anchor**!
# （（ゆっくりと呆気にとられた拍手）ちょっと待ってください……整理させてください。あなたの 27 ドルの基板は最初から一ミリも病弱じゃなかった――ただ**船のイカリを引きずって走っていたスポーツカー**だっただけなんですね！）

@DEV: Exactly! And think about the punchline here: my two-thousand-dollar bench oscilloscope? Never even turned it on. That shiny v4 PCB redesign the AI surgeon was dying to build? Straight into the trash.
# （その通り！ で、最高のオチを味わってみろ。机の 2,000 ドルのベンチオシロ？ 一度も電源を入れてない。AI 外科医が今すぐやりたがってたキラキラの v4 基板改版？ そのままゴミ箱行きだ。）

@DEV: Look—the messy real world outside your breadboard is full of coffee-stirrer cables, sketchy adapters, and boxes you can't stick a probe inside. You can't ship a two-thousand-dollar oscilloscope with every board.
# （いいか――ブレッドボードの外の泥臭い現実世界は、マドラーみたいなケーブルや、怪しいアダプタや、プローブの届かない密閉ボックスだらけだ。基板 1 枚ごとに 2,000 ドルのオシロを同梱して出荷するわけにはいかないだろ。）

@DEV: So stop leaving your eyes behind on the lab bench. Stuff a **six-hundred-byte flight recorder** inside the chip itself—smaller than a single email—and let the board bring home its own black-box tape. Next time your AI grabs a scalpel and begs to redesign your hardware, those six hundred bytes might just save your board... and unlock 8,610 RPM.
# （だから、ラボの机に「目」を置き去りにするのはもうやめろ。メール 1 通より小さい **600 バイトのフライトレコーダー**をチップの中に詰め込んで、基板自身にブラックボックスのテープを持ち帰らせろ。次に AI がメスを握って「基板を再設計しましょう！」と迫ってきたとき、その 600 バイトがお前の基板を救って……8,610 RPM を解放してくれるかもしれないぜ。）

@ECHO: *(Laughing in clean digital chime)* Six hundred bytes of RAM. Zero bench scopes touched. One cocky eight-bit chip too stubborn to die—and an AI surgeon politely escorted out of the operating room. FLIGHT RECORDER APPROVED. BOAT ANCHOR REMOVED.
# （（澄んだデジタルチャイム交じりに笑いながら）RAM 600 バイト。ベンチオシロ使用ゼロ。死ぬのを忘れた生意気な 8-bit チップ 1 個――そして手術室から丁寧につまみ出された AI 外科医 1 名。FLIGHT RECORDER APPROVED（フライトレコーダー承認）。BOAT ANCHOR REMOVED（船のイカリ撤去完了）。）

---

## Stage 2 へ引き継ぐ核（4要素メモ）

1. **The Taboo（クールな禁忌フック）**:
   * 「お前の \$2,000 のオシロスコープは、箱に入らない。」ブレッドボードの上では無敵の王様でも、箱を閉じて外へ出した瞬間にラボの机へ取り残される。だから航空機のブラックボックスと同じ発想で、\$27 の 8-bit マイコン（`ADX CORE U`）の余り SRAM **たった 600 バイト**にパワーオシロを詰め込んだ。
2. **The Sarcastic Attacks（聴き手 / ECHO の容赦ないツッコミ）**:
   * ①「600 バイト？！ 本物のオシロはスクショ 1 枚で数メガバイトだぞ！ メール 1 通より小さい 150 点・500 Hz なんて、**クレヨンで描いたパラパラ漫画**じゃないか！」
   * ②「しかも `VDD` が 2.42 V まで落ちたのに、なんでマイコンがリセットして録画を吹き飛ばさなかったんだ？」
3. **The Metaphor Bites（英語で耳に刺さる比喩）**:
   * 600 バイトのミニオシロ：**a six-hundred-byte flight recorder—smaller than a single spam email**（迷惑メール 1 通より小さい 600 バイトのフライトレコーダー）
   * ECHO の罵倒：**a flipbook drawn with a crayon**（クレヨンで描いたパラパラ漫画）
   * BOD OFF で耐えた ATtiny1616：**forgot how to die, rode out a 2.42-volt brown-out like an armored cockroach, filmed its own crash landing**（死ぬのを忘れて装甲ゴキブリみたいに 2.42 V を耐え抜き、自分の墜落着陸を録画した）
   * 改版を迫る AI：**an over-caffeinated surgeon begging to do open-heart surgery**（カフェイン過剰で今すぐ開胸手術をしたがる外科医）
   * 電源に挟まったアイソレーター：**forcing a five-volt fan to drink a thick milkshake through a coffee stirrer**（5V ファンに細いマドラーで濃厚なシェイクを吸わせる詰まった燃料ホース）
   * 覚醒した \$27 基板：**a sports car dragging a boat anchor**（船のイカリを引きずっていたスポーツカー）
4. **The Math Payoff（反論不能な実測数値）**:
   * **物理帯域の根拠**：`VBUS` アナログ RC フィルタ **`318 Hz`**（時定数 `0.5 ms`）に対し、**`500 Hz`（`2 ms`）× `150 点` × `4 B` ＝ `600 bytes`** の `300 ms` 高速ウィンドウ（貧乏ではなく物理最適化）
   * **墜落録画（Before）**：`VBUS` **`2.30 V`** 急落、UVLO ヒカップ **`132 回`**、起動 **`400 ms`**、`VDD` **`2.42 V`**（`10 MHz` 規格下限 `2.7 V` 割れを工場出荷 `BODCFG = 0x00` で生還録画）
   * **40 倍の矛盾**：回路図積み上げ **`0.10 Ω`** vs 実測 **`4.22 Ω`**（**40 倍差** → 犯人は基板の外）
   * **ケーブル 1 本の覚醒（After）**：`4.22 Ω` → **`0.070 Ω`**（1/60）、UVLO `132 回` → **`0 回`**、スピンアップ `400 ms` → **`20 ms`**（20 倍速）、`6,840 RPM` → **`8,610 RPM`**、**`700 mA`** 突入下でも `VDD` は **`3,290 mV`** に張り付き（フル加速でも `≤ 4 mV`、10% キックで **`0 mV` 変動**）
