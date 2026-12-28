# AT16-UNO `00_intro` 台本（v2・DEV 1声 × THINK → POST → WORK → RESULT → ARTIFACT）

- **作成日**: 2026-12-23
- **ステータス**: 確定（`[[NEED_THINK]]` 0 件・ビルド準備完了）
- **元録画**: `2026-12-23 18-15-25.mkv`（`00:00 → 30:13`）
- **一次ソース**: [show.md](./show.md)
- **テンプレート**: [script_template.md](../../../script_template.md)
- **話者**: `DEV`（1 声のみ・`ECHO` 不使用）

---

## Loop 1｜ANDON チートシートを渡す（`00:00 → 02:00`）

1. **`THINK`**（一次ソース: `show.md` L7-9）
   - Title: "Start by sharing the workflow."
   - Sub: "Give the agent our ANDON cheat sheet before designing."
   - `DEV` EN: "First, I want to give Gemini our workflow guidelines from GitHub Gist, and have it review the rules before we touch anything."
   - JA: "まず最初に、GitHub Gist に置いた開発指針を Gemini に渡して、設計に入る前にレビューしてもらおうと思います。"
2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt:
     - `I have our PCB design workflow guidelines in this GitHub Gist:`
     - `https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be`
     - `Please download and read the English version (ANDON_PCB_CHEATSHEET_EN.md).`
   - Highlight: `download and read the English version`
   - `DEV` EN: "I shared the Gist link and asked it to download and read the English cheat sheet."
   - JA: "Gist のリンクを渡して、英語版のチートシートを読み込むよう指示しました。"
3. **`WORK`**（OBS `00:00 → 02:00`）
   - Label: `Downloading & reviewing cheat sheet`
4. **`RESULT`**（`@ 02:00` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `I've downloaded ANDON_PCB_CHEATSHEET_EN.md into the workspace and read it thoroughly.`
     - `Stop and pull the Andon cord instead of brute-forcing.`
     - `I'm ready to begin at G0 (and let me know if you want me to check EasyEDA Pro MCP connectivity now).`
   - Highlight: `Stop and pull the Andon cord`
   - `DEV` EN: "Gemini downloaded the sheet, summarized the Golden Rules — including stopping instead of brute-forcing — and offered to check EasyEDA Pro MCP next."
   - JA: "Gemini はチートシートを読み込み、力技で直さず止まる原則を要約したうえで、次は MCP 接続を確認しようかと返してきました。"
5. **`ARTIFACT`**（`@ 02:00` 実画面）
   - Visual: エクスプローラに `ANDON_PCB_CHEATSHEET_EN.md` が並んだ画面

---

## Loop 2｜EasyEDA Pro MCP の接続確認（`02:00 → 04:45`）

1. **`THINK`**（一次ソース: `show.md` L9）
   - Title: "Verify the bridge before talking concept."
   - Sub: "One quick check avoids debugging mid-session."
   - `DEV` EN: "Before getting into the board idea, let's make sure the EasyEDA Pro MCP bridge is actually alive."
   - JA: "ボードの構想に入る前に、まず EasyEDA Pro の MCP 接続を確認しておきます。"
2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt: `Please check connectivity to the EasyEDA Pro MCP server.`
   - Highlight: `check connectivity`
   - `DEV` EN: "I asked it to run a quick connectivity check."
   - JA: "シンプルに、MCP サーバーの接続確認を頼みました。"
3. **`WORK`**（OBS `02:00 → 04:45`）
   - Label: `Checking EasyEDA Pro MCP bridge`
4. **`RESULT`**（`@ 04:45` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `The EasyEDA Pro MCP server is connected and healthy.`
     - `connected: true · versionMatch: true · resultChannel: true`
     - `title: JLCEDA Pro - V4.1.105 (no project currently open)`
   - Highlight: `connected and healthy`
   - `DEV` EN: "Gemini reported the bridge is connected and healthy, with matching versions and an active session ready to go."
   - JA: "ブリッジは正常に接続され、バージョンも一致、プロジェクトを開ける状態だと返ってきました。"
5. **`ARTIFACT`**（`@ 04:45` 実画面）
   - Visual: `doctor check` の緑チェック一覧が映った画面

---

## Loop 3｜ATtiny1616 UNO 構想の違和感をぶつける（`04:45 → 07:30`）

1. **`THINK`**（一次ソース: 開発者記入）
   - Title: "Push back against the yes-man default."
   - Sub: "Invite criticism at the start to stop trouble early."
   - `DEV` EN: "AIs like Gemini naturally try to follow us — which easily turns them into yes-men. Right at the start, I deliberately ask for pushback. It's a simple habit that prevents real trouble down the road."
   - JA: "Gemini のような AI は基本的に人の言葉に従うので、放っておくとイエスマンになりやすいです。だから初動でわざと批判的な意見を求めます。これがトラブルを未然に防ぐ一番シンプルな習慣です。"

2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt:
     - `I want to develop an Arduino UNO-compatible board.`
     - `Unlike the official board, I plan to base it on the ATtiny1616-MNR.`
     - `First, do you see any concerns, awkward points, or potential issues with this idea?`
   - Highlight: `concerns, awkward points, or potential issues`
   - `DEV` EN: "I pitched an ATtiny1616-MNR UNO-compatible board — and asked first for any concerns or awkward points."
   - JA: "ATtiny1616-MNR ベースの UNO 互換機という構想を伝えて、まず気になる点や違和感がないか聞きました。"
3. **`WORK`**（OBS `04:45 → 07:30`）
   - Label: `Reviewing concept trade-offs`
4. **`RESULT`**（`@ 07:30` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `1. Pin Count Deficit: only 17 usable GPIOs vs. 22 classic UNO signals.`
     - `2. UPDI vs. RESET (PA0 3-way trade-off).`
     - `Andon note: conflicting web snippets -> verify official datasheet PDF.`
   - Highlight: `verify official datasheet PDF`
   - `DEV` EN: "Gemini came back with a sharp list: a pin deficit of 17 usable GPIOs versus 22 UNO signals, the PA0 UPDI-versus-RESET trade-off, and even an Andon flag to verify conflicting web snippets against the official datasheet."
   - JA: "Gemini からは、ピン数不足（17 本対 22 本）、PA0 の UPDI と RESET のトレードオフ、さらには検索結果の食い違いを公式データシートで確認すべきだというアンドン指摘まで返ってきました。"

---

## Loop 4｜CH342K・電源・PCBA の方針を返す（`07:30 → 15:40`）

1. **`THINK`**（一次ソース: 開発者記入）
   - Title: "This part is taste — and originality."
   - Sub: "Build around a combo you genuinely enjoy using."
   - `DEV` EN: "Here is where philosophy and personal taste come in — this is where originality lives. From past builds, I simply like the ATtiny1616 and CH342K combo, so I'm keeping the whole board simple around it. Honestly, that's pure personal taste."
   - JA: "ここは思想と趣味の世界で、作者のオリジナリティが出る場所です。僕は過去の制作で ATtiny1616 と CH342K の組み合わせが好きなので、それを軸にシンプルに仕立てます。これも完全に僕の趣味です。"
2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt:
     - `Follow the original UNO pin layout as closely as possible (5 V, N.C. where needed).`
     - `Use CH342K for UPDI and USART over a single USB Type-C (5 V / 500 mA).`
     - `Assembled via JLCPCB PCBA — no hand-soldering needed.`
     - `I think choosing CH342K resolves PA0 — what do you think?`
   - Highlight: `I think choosing CH342K resolves PA0`
   - `DEV` EN: "I answered with our direction: original UNO form factor at 5 volts, CH342K over one USB-C port, and JLCPCB PCBA — and asked if CH342K solves the PA0 issue."
   - JA: "初代 UNO 外形・5 V・CH342K で USB-C 1 本・JLCPCB PCBA という方針を伝え、これで PA0 問題も解決するか聞いてみました。"
3. **`WORK`**（OBS `07:30 → 15:40`）
   - Label: `Evaluating CH342K & SerialUPDI`
4. **`RESULT`**（`@ 15:40` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `Yes — CH342K solves the biggest half cleanly (no Optiboot, no DTR circuit).`
     - `What it does not solve: hardware RESET on PA0.`
     - `No LEDs on UART1 (UPDI)! LED leakage breaks UPDI signaling.`
   - Highlight: `No LEDs on UART1 (UPDI)`
   - `DEV` EN: "Gemini confirmed CH342K solves simultaneous UPDI and serial without Optiboot — but noted PA0 still can't act as hardware RESET, and warned not to put LEDs on UART1 because leakage breaks UPDI."
   - JA: "Gemini は Optiboot 不要で UPDI とシリアルを両立できると評価しつつ、PA0 はハードウェア RESET にならない点と、リークで壊れるため UART1 に LED を付けてはいけない点を警告してきました。"

---

## Loop 5｜Rev1 vs Rev2 を正直に聞く & コンセプト文書化（`15:40 → 23:00`）

1. **`THINK`**（一次ソース: `show.md` L250）
   - Title: "Say honestly when you don't know."
   - Sub: "Let the AI compare options instead of guessing."
   - `DEV` EN: "I knew R3 added extra pins, but honestly I didn't know whether Rev1 or Rev2 was better. Rather than guessing, I just admitted I didn't know and asked for advice."
   - JA: "R3 でピンが増えたことは分かっていましたが、Rev1 と Rev2 のどちらがいいかは正直分かりませんでした。知ったかぶりをせず、そのまま伝えてアドバイスを求めることにしました。"
2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt:
     - `I'm not sure whether Rev1 or Rev2 is better (please advise).`
     - `RESET: N.C.  ·  3.3 V rail: include  ·  LED setup: approved.`
     - `Please summarize this as AT16-UNO board concept (.md).`
   - Highlight: `I'm not sure whether Rev1 or Rev2 is better`
   - `DEV` EN: "I locked RESET as N.C., kept the 3.3-volt rail, approved the LEDs, asked for advice on Rev1 versus Rev2, and asked it to draft the concept doc."
   - JA: "RESET は N.C.、3.3 V は搭載、LED 構成は承認し、Rev1 と Rev2 の違いを確認したうえでコンセプト文書にまとめてもらいました。"
3. **`WORK`**（OBS `15:40 → 23:00`）
   - Label: `Drafting AT16-UNO_CONCEPT.md`
4. **`RESULT`**（`@ 23:00` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `Rev1 vs. Rev2: mechanically and header-pinout identical (6 / 6 / 8 / 8).`
     - `Only the ATmega8U2 USB-bridge changed — irrelevant with CH342K.`
     - `I've written the board concept summary to AT16-UNO_CONCEPT.md.`
   - Highlight: `mechanically and header-pinout identical`
   - `DEV` EN: "Gemini explained Rev1 and Rev2 are mechanically identical with the same 6-6-8-8 headers — only the old USB bridge changed — and saved our draft concept document."
   - JA: "機構と 6/6/8/8 ヘッダは Rev1 も Rev2 も同一で、変わったのは旧 USB 回路だけだと教えてくれ、コンセプト文書も作成されました。"
5. **`ARTIFACT`**（`@ 23:00` 実画面 / ※左エディタのローカルパスぼかし必須）
   - Visual: `AT16-UNO_CONCEPT.md`

---

## Loop 6｜細かい未決事項を `discussion.md` に退避（`23:00 → 30:13`）

1. **`THINK`**（一次ソース: `show.md` L286-288）
   - Title: "Park minor decisions — keep moving."
   - Sub: "Settle VIN, AREF, and N.C. pins alongside the datasheets."
   - `DEV` EN: "The big shape is solid now. Rather than dragging G0 out on small picks like VIN or AREF, I wanted to park them separately and keep moving."
   - JA: "大枠が決まったので、VIN や AREF などの細かい未決事項はここでは粘らず、別にまとめて先に進もうと思いました。"
   - *（任意チェック：もし「なぜここで切り上げるのが大事と感じたか」を足したければ追記可）*
2. **`POST`**（`FROM: DEV` 原文抜粋）
   - Excerpt:
     - `For the smaller open decisions, it seems better to finalize them alongside the datasheets and schematic design, so please park them in discussion.md for now.`
   - Highlight: `park them in discussion.md`
   - `DEV` EN: "I asked Gemini to park the remaining open choices in discussion.md."
   - JA: "残った細かい未決事項を `discussion.md` にまとめておくよう依頼しました。"
3. **`WORK`**（OBS `23:00 → 29:20`）
   - Label: `Creating discussion.md`
4. **`RESULT`**（`@ 29:20` / `FROM: GEMINI` 原文抜粋）
   - Excerpt:
     - `Done — parked all smaller open decisions and datasheet checkpoints in discussion.md.`
     - `Updated §5 of AT16-UNO_CONCEPT.md to link directly to it.`
     - `Next: official ATtiny1616 & CH342 datasheet PDFs and G0 parts shelf.`
   - Highlight: `Updated §5 of AT16-UNO_CONCEPT.md`
   - `DEV` EN: "Gemini moved every open choice and datasheet check into discussion.md and linked it from the concept doc — ready for datasheets and the parts shelf next."
   - JA: "未決事項とデータシート確認項目が `discussion.md` に整理され、コンセプト文書 §5 からリンクされました。次はデータシート検証と部品棚です。"
5. **`ARTIFACT`**（`@ 29:20` 実画面 / ※左エディタのローカルパスぼかし必須）
   - Visual: `discussion.md` ＋ `29:20 → 30:13` で静かにクロージング
6. **Next → 次のパートへの接続（Closing `THINK`）**（一次ソース: 開発者記入）
   - Title: "When AI starts saying 'yes, yes,' reset the context."
   - Sub: "Honest pushback is a healthy sign."
   - `DEV` EN: "So far, Gemini isn't holding back on pointing out what I haven't thought through — that's a really good sign. On the flip side, the moment an AI starts saying 'yes, yes' to everything, it's probably time to reset the context. Luckily, we're not there yet."
   - JA: "今のところ AI も遠慮なく、僕が考えていない点を指摘してきています。これはいい傾向です。逆に、僕の指示に「Yes, Yes」とそのまま従い始めたら、コンテキストをリセットする合図かもしれません。今はまだ大丈夫そうです。"
