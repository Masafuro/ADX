# 555_LED 動画 v4 正式教育フォーマット台本（THINK → POST → ACK → WORK → RESULT → ARTIFACT）

- **作成日**: 2026-12-22
- **位置づけ**: エンタメではなく **「視聴者が手順と判断を再現できる教育動画」**（Arduino / SunFounder 型）としての正式テンプレート試作。
- **画面方式**: 1 点集中フルスクリーン切替（Z 軸・時間分割）。最上端に `4px` `#F2E700` プログレスバーのみ。
- **視覚の区別ルール**:
  - **`THINK`（`DEV` 思考・状況）**: **枠なし・引用符なし**のプレーン白文字＋上部小ラベル `THINKING`
  - **`POST`（`DEV` 送信指示）**: **黄色（`#F2E700`）角枠入力欄風 ＋ `▸ POST TO GEMINI`**（＋極短の送信クリック音）
  - **`ACK` / `RESULT`（`ECHO`/Gemini）**: **空色（`#4DC4FF`）左バー ＋ `GEMINI`**
  - **`WORK`（作業中）**: **フル画面 OBS 早送り**＋経過時計（`LIVE` 時計に被らない下部右寄りラベル）
  - **`ARTIFACT`（成果物確認）**: **フル画面の図面・基板・3D・一覧**（画像内ヘッダ被り解消済み）

---

## S0｜ARLE.cc Opening Splash（2.8s）
- `splash_open.png`

## S1｜Intro（全体の前提・ルール説明）
- **`THINK`（`DEV`）**:
  - EN: *"Today I'm testing a simple workflow: designing a 555 timer LED blinker PCB with Gemini, without opening EasyEDA once. I'll show my thinking, what I posted, and what came back — full verbatim logs are in the repo."*
  - JA: 今日は EasyEDA を開かずに Gemini と 555 LED 基板を設計する手順を検証する。思考・ポスト・応答を順に見せる。原文ログはリポジトリにある。

---

## Loop 1｜PLAN（計画の合意：`08:12 → 08:13`）

1. **`THINK`（`DEV`）**:
   - EN: *"If I ask for a finished PCB right away, it's hard to review mistakes. So first, I want to check the circuit plan and basic specs."*
   - JA: いきなり完成基板を作らせるとミス確認が大変なので、まずは回路計画と基本仕様だけ先に確認したい。
2. **`POST`（`DEV` → Gemini）**:
   - EN: *"Propose a simple 555 blinker plan first: power input, key parts, blink rate, and board size."*
3. **`ACK`（`ECHO`/Gemini）**:
   - EN: *"Got it. Putting together a minimal plan."*
4. **`WORK`**（`1.8s` / OBS `00:01:10–00:01:36` 早送り）: `Proposing specs & component list`
5. **`RESULT`（`ECHO`/Gemini）**:
   - EN: *"I propose a through-hole NE555P, a five-volt header, a one-hertz blink rate, and a 40 by 25 millimeter two-layer board."*
6. **`ARTIFACT`**: フル画面スペックカード（`NE555P / 5V J1 / ~0.99 Hz / 9 parts / 40×25 mm`）

---

## Loop 2｜SCHEMATIC（回路図作成 & ブリッジ復旧：`08:14 → 08:22`）

1. **`THINK`（`DEV`）**:
   - EN: *"The math checks out — around 0.99 hertz. Next, let's build only the schematic and pass ERC before moving to PCB layout."*
   - JA: 計算は約 0.99 Hz で妥当。次は PCB に進む前に回路図だけ作らせて ERC を通そう。
2. **`POST`（`DEV` → Gemini）**:
   - EN: *"Plan approved. Create the schematic first, run strict ERC, and pause before PCB layout."*
3. **`RESULT [ERROR]`（`ECHO`/Gemini / `08:15`）**:
   - EN: *"Hold on — I can't reach the EasyEDA Pro bridge on port 3030."*
   - **画面**: フル画面赤枠 `ECONNREFUSED :3030`
4. **`THINK`（`DEV`）**:
   - EN: *"Oh, I forgot to launch the bridge script on Windows. Let me start it and ask Gemini to retry."*
   - JA: Windows 側のブリッジ起動を忘れていた。起動してリトライを頼もう。
5. **`POST`（`DEV` → Gemini）**:
   - EN: *"Bridge is running and EasyEDA is connected. Please resume the schematic and run ERC."*
6. **`ACK`（`ECHO`/Gemini）**:
   - EN: *"Connected. Building the schematic now."*
7. **`WORK`**（`2.4s` / OBS `00:04:35–00:10:25` 早送り・`6m`）: `Placing LCSC parts, wiring & running ERC`
8. **`RESULT`（`ECHO`/Gemini）**:
   - EN: *"Done with official LCSC parts. One duplicate net label warning appeared, so I recreated the wire and strict ERC passed with zero errors."*
9. **`ARTIFACT`**: フル画面 `schematic.png` ＋ `STRICT ERC: 0 / 0 PASS`

---

## Loop 3｜PCB & BLIND REVIEW（基板設計と画像チェック：`08:24 → 08:33`）

1. **`THINK`（`DEV`）**:
   - EN: *"The schematic and netlist look clean. For the PCB, I want to test finishing it without ever looking at EasyEDA — so I'll ask for preview images too."*
   - JA: 回路図とネットリストは綺麗。PCB は EasyEDA を見ずに完成させたいので、プレビュー画像も一緒に出させよう。
2. **`POST`（`DEV` → Gemini）**:
   - EN: *"Build the 40 by 25 millimeter PCB with ground pour and mounting holes. Export preview images so I don't open EasyEDA, and pause after DRC."*
3. **`ACK`（`ECHO`/Gemini）**:
   - EN: *"On it. Routing the board, running DRC, and exporting five preview images."*
4. **`WORK`**（`2.6s` / OBS `00:12:40–00:22:10` 早送り・`9m`）: `Routing 2-layer PCB, DRC & rendering 5 previews`
5. **`RESULT`（`ECHO`/Gemini）**:
   - EN: *"Complete with zero vias and strict DRC passing. While checking the renders, I rotated C1 for polarity, cleaned overlapping labels, and fixed a double-mirrored bottom logo."*
6. **`ARTIFACT`（切替）**:
   - `pcb_top.png` → `pcb_bottom.png`（クロップ処理済み）→ `pcb_3d_top.png` → `pcb_3d_bottom.png`

---

## Loop 4｜EXPORT（製造ファイル出力：`08:35 → 08:37`）

1. **`THINK`（`DEV`）**:
   - EN: *"Checking all five preview images, the silkscreen and polarity look right. Time to export the complete fabrication package."*
   - JA: 5 枚のプレビューを目視して、シルクも極性も問題なし。製造パッケージ一式を書き出させよう。
2. **`POST`（`DEV` → Gemini）**:
   - EN: *"Export Gerber, BOM, CPL, PDF, and 3D STEP. Verify all files and give me a final summary."*
3. **`ACK`（`ECHO`/Gemini）**:
   - EN: *"Exporting and verifying the full manufacturing package now."*
4. **`WORK`**（`1.8s` / OBS `00:25:45–00:26:15` 早送り・`2m`）: `Packaging & verifying files (UTF-16 → UTF-8, STEP)`
5. **`RESULT`（`ECHO`/Gemini）**:
   - EN: *"All files exported and verified — including Gerber zip, UTF-8 BOM and CPL, review PDFs, and a 9.4 megabyte 3D STEP file."*
6. **`ARTIFACT`**: フル画面ファイル一覧 → **`[SAMPLE SPONSOR SLOT] JLCPCB · #PR`** バナー

---

## S8｜Summary（振り返り）
- **`THINK`（`DEV`）**:
  - EN: *"That's the whole six-step loop: think, post, acknowledge, work, result, and review the artifact. Twenty-six minutes total, without opening EasyEDA once. Full logs are in the repo. Next time, a real microcontroller board."*
- **画面**: `26 min / 0 UI / 0/0 ERC & DRC` ＋ `pcb_top.png` & `pcb_3d_top.png`

## S9｜ARLE.cc Closing Splash（3.5s）
- `splash_close.png`
