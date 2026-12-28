# Episode 09: AI PCB Routing in 3 Days—Its Best Skill Was Stopping (EasyEDA + MCP)
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/ep09_stage1_ai_pcb_routing_andon.md)

# [VISUAL: EasyEDA Pro layout view with a 4-layer board, JLCPCB Gerber export zip ready, and a timer reading "72 HOURS — CONCEPT TO FAB"]
@DEV: Put away the sci-fi theory today—this is a field report. In three days, Gemini 4 Neon High took a product-grade board from blank concept to a JLCPCB-orderable prototype, copper routing and via placement included.
# （今日はいつものSF論議はしまっておこう――これは実地レポートだ。たった3日間で、Gemini 4 Neon High がまっさらな構想からJLCPCBに発注可能な製品レベルの基板試作まで持っていった。銅箔の配線もVia打ちも込みでな。）

@DEV: And it isn't even a hundred-point board—which I'm totally fine with. Honestly, the smartest thing the AI did wasn't drawing the traces. It was stopping.
# （しかも別に100点満点の基板ってわけでもない――それで俺は完全に満足している。正直、今回AIがやってのけた一番すごいことは「線を引いたこと」じゃない。「引くのをやめたこと」なんだ。）

# [PAUSE 0.4s]
@DEV: I know what you're screaming right now. "Wait—last week an AI speedrun left you with a zombie USB port, and now you handed an LLM the copper traces AND the drill press?! And you're praising it for QUITTING?!"
# （今あんたが叫んでいることは分かってる。「おい、先週はAIスピードランでゾンビUSBをやらかしたくせに、今度はLLMに銅箔配線とドリルまで丸投げしたのか？！ しかも途中で手を止めたAIを褒めてるのか？！」ってな。）

# [PAUSE 0.4s]
# [VISUAL: Classic auto-router nightmare — chaotic overlapping traces and dense via clusters stamped "100% COMPLETE"]
@DEV: Fair enough. Automated PCB routers have been turning innocent fiberglass into radioactive spaghetti since nineteen ninety-five—punching twelve vias through four layers just to cross three millimeters, choking return paths, and flashing one hundred percent complete.
# （その疑いももっともだ。自動配線ツール――オートルーターは1995年からずっと、罪のないガラスエポキシ基板を放射能まみれのスパゲッティに変え続けてきた。たった3ミリ渡るために4層を貫くViaを12発も打ち込み、リターンパスを窒息させて、「100%完了」と光らせる。）

@DEV: And three days from concept to fab? You're thinking, "Congrats, you just built the fastest pipeline on earth to order an uneditable, black-box drink coaster from Shenzhen."
# （それに構想から3日で発注？ あんたはこう思ってるはずだ。「おめでとう、深センから二度と直せないブラックボックスのコースターを取り寄せる世界最速パイプラインの発明だな」って。）

# [PAUSE 0.5s]
# [VISUAL: Routing trace pausing cleanly at a congested component cluster with an amber banner: "ANDON STOP — Excessive detours & layer jumps"]
@DEV: Here is why this field report broke my brain. In PCB layout, one tiny flaw in component placement turns routing into pure hell. An auto-router doesn't care—it bulldozes ugly spaghetti until zero unrouted nets remain.
# （だからこそ、今回の実地レポートは俺の常識をぶち壊した。基板レイアウトでは、部品配置のほんのわずかな乱れが配線作業を一気に地獄へ変える。オートルーターはそんなのお構いなしに、未配線ネットが0になるまで醜いスパゲッティをブルドーザーで押し通す。）

@DEV: This time, I gave Gemini 4 Neon High absurdly abstract instructions: if the path is clean, route it and drop vias smoothly; if it looks sketchy, pull the Andon cord and stop. And it nailed both.
# （今回俺が Gemini 4 Neon High に出した指示は、拍子抜けするくらい抽象的だった。「問題なければスッと引いてViaを打て。怪しくなったらアンドンを引いて止めろ」――それだけだ。なのに、そいつはその両方を確実にやりきった。）

@DEV: Mid-route, it paused on its own and flagged, "Wait—this trace is taking too many detours and layer jumps." Instead of a blindfolded bulldozer paving a six-lane highway straight through your living room, the AI hit the brakes, leaned out of the cab, and said, "Boss, whoever parked the sofa here broke the floor plan."
# （配線のど真ん中で、自分でピタッと手を止めて上げてきたんだ。「この配線、ちょっと迂回やレイヤーの移動が多すぎるかも？」ってな。目隠ししたブルドーザーがリビングのど真ん中に6車線の高速道路を強引に舗装する代わりに、AIがブレーキを踏んで運転席から顔を出して、「親方、ここにソファ置いた奴のせいで間取りが破綻してますよ」と現場を止めたんだ。）

# [PAUSE 0.5s]
# [VISUAL: Diagram showing "Infinite Jungle -> Finite Pre-Vetted JLCPCB Pantry" feeding into 8 approval-gated factory stations]
@DEV: So how did an AI that collapsed in five hours last week survive a three-day marathon? First, Gemini 4 Neon High's real breakthrough isn't flashy one-shot genius—it's executing long, planned work all the way to the finish without drifting.
# （じゃあ先週たった5時間で崩壊したAIが、どうして今週は3日間のマラソンを完走できたのか？ 第1に、Gemini 4 Neon High 本来のブレイクスルーは気の利いた一発回答じゃない――「計画された長時間の作業を、途中で崩れずにきっちり実行しきる力」にある。）

@DEV: Second—and I'm still piecing this together—the golden rule seems to be: don't make the AI do open-ended exploration.
# （第2に――正直まだ俺自身も整理しきれていないが――基本原則はどうもこれっぽい。「AIが探索工程を行わなくて済むようにする」ことだ。）

@DEV: We used EasyEDA for its unified component database, and carefully pre-selected our parts from the JLCPCB catalog to build our own curated list—turning an infinite parts jungle into a finite, pre-stocked pantry.
# （一貫した部品データベースを持つ EasyEDA を使ったうえで、JLCPCBの部品リストから使う部品をあらかじめ入念に選定し、自分たち専用の部品リストを作っておいた。無限の部品ジャングルを、有限の専用食材庫へ変えたんだ。）

@DEV: Then we split the board into eight phases: Concept, Schematic, Routing Rules, Rough Placement, Routing, Finish, Silkscreen, and UX. Each phase runs in a fine-grained loop, and nothing moves forward without human approval. Strip out the treasure hunt, pave the lanes, and let the AI pull the Andon cord the second routing turns back into a maze.
# （さらに基板開発を8工程へ分割した――構想、回路、線規則、荒配置、配線、フィニッシュ、シルク、UXだ。どの工程も細分化して一貫したループ構造を持たせ、人間が承認して初めて次へ進める規則にした。宝探しを丸ごと剥ぎ取り、車線を舗装し、配線が迷路探索に落ちそうになった瞬間にだけアンドンを引かせるんだ。）

# [PAUSE 0.4s]
# [VISUAL: EasyEDA Pro open with a human cursor freely editing a trace — "NOT A BLACK BOX: NATIVE EDITABLE PROJECT"]
@DEV: And that fear about a black-box coaster? The output is a completely standard EasyEDA project file. You're not asking AI to carve a marble statue in one swing—you're getting a clean, editable blueprint in seventy-two hours so a human can walk straight in with a red pen after physical review.
# （それにブラックボックスのコースターになる恐怖はどうなったか？ 成果物はただの真っ当な EasyEDA のプロジェクトファイルだ。一撃で大理石の完成像を彫らせているんじゃない――72時間で編集可能な設計図を納品させ、実物レビューのあとに人間が赤ペンを持ってそのまま完全に直せる構造にしているんだ。）

# [PAUSE 0.6s]
# [VISUAL: Split screen — Human squinting at a 100-page PDF & clicking slowly vs Antigravity + EasyEDA MCP driving the CAD engine directly]
@DEV: Alright, your last question: "Confess—what was the real, fatal limitation of AI PCB design?" Actually, I did hit one brutal bottleneck. It wasn't the silicon. It was me.
# （よし、あんたの最後の質問だ。「白状しろ――AI基板開発の本当の致命的な限界はどこにあったんだ？」 実は、めちゃくちゃ致命的なボトルネックに1つ突き当たったよ。シリコンじゃない。俺だ。）

@DEV: Watching this build run, the fatal limit I felt was how painfully slow a human is at reading datasheets and clicking through a GUI. The AI's biggest edge wasn't even raw intelligence—it was operating desktop software directly, powered by an Antigravity-to-EasyEDA MCP pipeline that has finally gotten rock-solid.
# （今回の開発で痛感した本当の限界は、人間である俺自身が「データシートを読むのが遅すぎる」こと、そして「GUI上で作業を実施するのが遅すぎる」ことだった。今回のAIの優位性は賢さそのもの以上に「PC上のアプリを直接操作する力」にあり、それを支えているのはかなり安定してきた Antigravity と EasyEDA の MCP パイプラインだ。）

@DEV: As for AI-specific board bugs? Honestly, nothing in particular. Even when a human clicks a mouse for a month, what you don't know until you fabricate the board... you still don't know until you fabricate it.
# （じゃあAI特有の基板の限界は？ 正直、特にない。人間が1か月マウスをカチカチやったって、実際に基板を作ってみないとわからないことは、どうせ作ってみないとわからないんだよ。）

# [PAUSE 0.5s]
# [VISUAL: JLCPCB order confirmation screen — "Status: Uploaded" — fading into Off the Breadboard outro]
@DEV: Physics doesn't care whether a slow human wrist or Gemini 4 Neon High over MCP drew the copper trace. The board only gets graded when the box lands from Shenzhen. If nobody knows the real bugs until hardware arrives, reaching a human-editable board in three days just broke the game.
# （物理法則は、銅箔の線を引いたのが遅い人間の手首なのか、MCP越しに動く Gemini 4 Neon High なのか、一切気にしない。基板の採点が始まるのは、深センから箱が届いた瞬間だけ。実物が届くまで本当のバグが誰にもわからないなら、人間が完全に直せる試作へ3日で到達した時点で、もうゲームは壊れている。）

@DEV: Anyway, I already uploaded the release zip to JLCPCB ten minutes ago. Now we wait for the parcel—and see what physics has to say. See you on the next episode of Off the Breadboard.
# （というわけで、実はJLCPCBへのリリースzipは10分前にもうアップロード済みだ。あとは箱が届くのを待って、物理法則の採点を聞くとしよう。また次回の『Off the Breadboard』で会おう。）
