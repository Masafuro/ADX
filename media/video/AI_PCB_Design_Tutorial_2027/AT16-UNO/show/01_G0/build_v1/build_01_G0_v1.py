#!/usr/bin/env python3
"""Build AT16-UNO 01_G0 v1 — DEV 1-voice monologue x (THINK -> POST -> WORK -> RESULT).

Follows script_v1.md (zero [[NEED_THINK]], zero ECHO voice) and script_template.md:
  - THINK    : ARLE.cc white-paper card, GREEN #009E60 header, Lora SemiBold Italic + faint quote mark
  - POST     : FROM: DEV verbatim excerpt card, YELLOW #F2E700 header + #F2E700 highlight
  - WORK     : Full-bright live uncut OBS fast-forward (>> FAST-FORWARD xN) + soft tick
  - RESULT   : FROM: GEMINI verbatim excerpt card, BLUE #1E7EFF header + pale-blue highlight
  - Option A : sharp darkened exact frozen frame behind every card (NO blur)
  - Privacy  : Gaussian blur over CLIENT/FURUKAWAKIKAKU paths and greeting ("furukawa")

Outputs (unified chunk spec):
  01_G0_v1_en.mp4 / .srt / _ja.srt / meta.json / preview_*.png
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP_DIR = HERE.parent
SRC_VIDEO = EP_DIR / "2026-12-25 15-15-44.mkv"
REPO_ROOT = HERE.parents[6]
LOGO_WHITE = REPO_ROOT / "brand" / "arle-cc" / "logo" / "arle-cc-white-transparent.png"

AUDIO_DIR = HERE / "audio"
FRAMES_DIR = HERE / "frames"
CARDS_DIR = HERE / "cards"
SEGS_DIR = HERE / "segments"

OUT_MP4 = HERE / "01_G0_v1_en.mp4"
OUT_SRT_EN = HERE / "01_G0_v1_en.srt"
OUT_SRT_JA = HERE / "01_G0_v1_ja.srt"
META_JSON = HERE / "meta.json"

OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/media/voice/DEV.omnicast-voice.zip")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/304d2ab9-57a6-46b9-a40f-3f05dacd9f5b/scratch/dev_ref_ep02_main")

W, H = 1920, 1080
FPS = 30
SR = 48000
TIMESCALE = 15360

RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3

PAPER = (255, 255, 255)
BORDER_S = (184, 192, 204)
INK = (18, 21, 28)
INK_SEC = (63, 71, 84)
INK_MUTED = (91, 100, 114)
PANEL_ALT = (37, 42, 53)
YELLOW = (242, 231, 0)
GREEN = (0, 158, 96)
BLUE = (30, 126, 255)
WHITE = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_LORA_IT = str(HERE.parents[3] / "assets" / "fonts" / "lora" / "Lora-Italic.ttf")

# Privacy blur boxes (x, y, w, h) at 1920x1080
BLUR_LEFT_PATH = (335, 108, 690, 495)   # file:///home/ubuntu/AgentWorkspace/CLIENT/FURUKAWAKIKAKU/...
BLUR_GREETING = (1220, 445, 560, 110)   # "Good to see you, furukawa."

TOTAL_SRC = 5910.25  # 98:30

PREVIEW_IDS = {"L1_THINK", "L3_RESULT", "L6_THINK", "L8_THINK", "L12_RESULT", "L14_RESULT", "CLOSING_THINK"}

# Complete chronological sequence across all 15 Turns (15:15:44 -> 16:54:14)
STEPS = [
    # --- Loop 1: Re-examining 3.3 V (3M) ---
    {"kind": "pause", "card": "think", "id": "L1_THINK", "ts": 30.0, "tag": "LOOP 01  ·  FRESH CHAT AUDIT",
     "title": "Strip out bias — start fresh.",
     "sub": "Re-examine quick answers from No.1 without leading the AI.",
     "tts": "Looking back at Number one, some answers I gave quickly still felt shaky — especially keeping a 3.3-volt rail. So I opened a brand-new chat to remove bias, and asked neutrally without hinting at my preference.",
     "en": "Looking back at No.1, some answers I gave quickly still felt shaky — especially keeping a 3.3 V rail. So I opened a brand-new chat to remove bias, and asked neutrally without hinting at my preference.",
     "ja": "第1話を振り返ると、とっさに答えた箇所が怪しく感じてきました。特に3.3Vレールです。バイアスを切るために新規チャットを立て、こちらの意図を伏せてフラットに問いかけます。"},
    {"kind": "pause", "card": "post", "id": "L1_POST", "ts": 35.0, "tag": "LOOP 01  ·  FROM: DEV",
     "lines": [
         "Please read our current board concept documents first.",
         "In the current design, how is the 3.3 V rail planned?",
         "Does that plan actually make sense?",
         "Point out any awkwardness, concerns, or muri, mura, or muda.",
     ], "hl": "muri, mura, or muda",
     "en": "I asked Gemini to read the concept docs and point out any muri, mura, or muda — overburden, inconsistency, or waste — around the 3.3-volt rail.",
     "ja": "コンセプト文書を読んだうえで、3.3Vレールの設計に無理・斑・無駄（3ム）がないか遠慮なく指摘してもらうよう投げました。"},
    {"kind": "ff", "t0": 0.0, "t1": 100.0, "dur": 2.4, "label": "Auditing the 3.3 V rail (3M)"},
    {"kind": "pause", "card": "result", "id": "L1_RESULT", "ts": 100.0, "tag": "LOOP 01  ·  FROM: GEMINI",
     "lines": [
         "Does it make sense? Barely — its rationale is shaky.",
         "Zero onboard consumers. SOT-23-5 gets hot at 150-300 mA.",
         "500 mA polyfuse trips closer to ~1 A, not 500 mA.",
         "3.3 V power with fixed 5 V logic is an easy foot-gun.",
     ], "hl": "Zero onboard consumers",
     "en": "Gemini came back sharp: nothing onboard even uses 3.3 volts, a tiny SOT-23-5 heats up at 150 to 300 milliamps, a 500-milliamp polyfuse trips closer to 1 amp, and 3.3-volt power with 5-volt logic is an easy trap.",
     "ja": "Geminiの指摘は鋭く、オンボードで3.3Vを使う部品はゼロ、SOT-23-5は発熱が厳しい、500mAヒューズは約1A付近で切れる、そして3.3V電源＋5Vロジックは罠になりやすいと返ってきました。"},

    # --- Loop 2: UNO Shield 3.3 V compatibility ---
    {"kind": "pause", "card": "think", "id": "L2_THINK", "ts": 390.0, "tag": "LOOP 02  ·  SHIELD RESEARCH",
     "title": "Check what real shields actually break.",
     "sub": "Delegate broad research when my own UX goal isn't clear yet.",
     "en": "That exposed a gap on my side: I hadn't defined the UX behind keeping 3.3 volts. Since broad research is where Gemini shines, I asked which real-world UNO shields actually break if we drop it.",
     "ja": "ここで自分の決断が追いついていないことに気づきました。調査はGeminiの得意分野なので、3.3Vを省いたら市販のUNOシールドがどの程度使えなくなるか調べてもらいます。"},
    {"kind": "pause", "card": "post", "id": "L2_POST", "ts": 410.0, "tag": "LOOP 02  ·  FROM: DEV",
     "lines": [
         "I'd like to explore omitting the 3.3 V rail.",
         "Which Arduino UNO shields would stop working,",
         "and which shields would still work fine?",
         "Please research this and summarize it in a Markdown (.md) file.",
     ], "hl": "Which Arduino UNO shields",
     "en": "I asked it to research which UNO shields fail or survive without host 3.3 volts, and save a summary.",
     "ja": "3.3Vを省いた場合に動かなくなるシールドと動くシールドを調べて、Markdownにまとめてもらうよう頼みました。"},
    {"kind": "ff", "t0": 100.0, "t1": 560.0, "dur": 2.8, "label": "Researching vendor shield schematics"},
    {"kind": "pause", "card": "result", "id": "L2_RESULT", "ts": 560.0, "tag": "LOOP 02  ·  FROM: GEMINI",
     "lines": [
         "Most classic UNO shields don't need host 3.3 V (onboard LDOs).",
         "Break without 3.3 V: Qwiic, SparkFun microSD, Dragino LoRa v1.3+.",
         "Other AT16-UNO cuts filter out far more shields than 3.3 V.",
     ], "hl": "Most classic UNO shields don't need host 3.3 V",
     "en": "Most classic shields regulate 5 volts down to 3.3 volts themselves. Dropping 3.3 volts mostly affects passive bench add-ons like Qwiic, not classic shields — saved in SHIELD_3V3_COMPATIBILITY.md.",
     "ja": "クラシックなシールドの大半は自前で5Vから3.3Vへ降圧しており、失うのは主にQwiicなどのパッシブな机上向けシールドだけだと分かり、表にまとまりました。"},

    # --- Loop 3: Resistor divider trap ---
    {"kind": "pause", "card": "think", "id": "L3_THINK", "ts": 760.0, "tag": "LOOP 03  ·  SANITY CHECK",
     "title": "Stress-test the tempting shortcut.",
     "sub": "Check if a resistor divider is viable — or drop 3.3 V cleanly.",
     "en": "Honestly, it was still borderline. Before dropping 3.3 volts, I asked about a classic sketchy shortcut: dropping 5 volts with resistors. If it's a bad idea, I'll happily kill 3.3 volts.",
     "ja": "LDOを載せるかはまだ微妙なラインでした。そこで回路的には怪しい妥協策、5Vから抵抗で3.3Vを作るのはまずいか確認し、ダメなら諦めてオミットしようと思いました。"},
    {"kind": "pause", "card": "post", "id": "L3_POST", "ts": 780.0, "tag": "LOOP 03  ·  FROM: DEV",
     "lines": [
         "What about deriving 3.3 V from the 5 V rail with resistors",
         "and routing that to the 3.3V pin?",
         "Or are we better off cleanly omitting 3.3 V instead?",
     ], "hl": "deriving 3.3 V from the 5 V rail with resistors",
     "en": "I asked straight out: resistor divider, or cleanly omit 3.3 volts?",
     "ja": "抵抗分圧で3.3Vを作るか、潔くオミットするか、ストレートに意見を聞きました。"},
    {"kind": "ff", "t0": 560.0, "t1": 860.0, "dur": 2.4, "label": "Evaluating resistor-divider trap"},
    {"kind": "pause", "card": "result", "id": "L3_RESULT", "ts": 860.0, "tag": "LOOP 03  ·  FROM: GEMINI",
     "lines": [
         "Hard no on a resistor divider.",
         "1 kOhm / 2 kOhm: drops to 2.66 V at 1 mA, 0 V at 5 mA.",
         "10 Ohm / 20 Ohm: burns 0.83 W constantly at idle.",
         "Binary choice: omit 3.3 V (N.C.) or add a real tiny LDO.",
     ], "hl": "Hard no on a resistor divider.",
     "en": "Hard no — a 1-kiloohm divider collapses to zero volts at just 5 milliamps, and a stiff divider burns 0.83 watts doing nothing. So it's a clean binary choice: omit it or use a real LDO.",
     "ja": "抵抗分圧は絶対にNG。1kΩ系はわずか5mAで0Vに落ち、低い抵抗値だと無負荷でも0.83Wを熱として燃やすため、潔く削るか本物のLDOかの二択だと返ってきました。"},

    # --- Loop 4: Strict simplicity ---
    {"kind": "pause", "card": "think", "id": "L4_THINK", "ts": 1020.0, "tag": "LOOP 04  ·  DESIGN PRINCIPLE",
     "title": "Inject your design philosophy at forks.",
     "sub": "Clear principles align future AI trade-offs with your taste.",
     "en": "You could debate this forever. As my own call, I'm omitting 3.3 volts — and injecting a clear philosophy right here so future suggestions align smoothly with my board.",
     "ja": "ここは無限に悩める場面です。僕の趣味として3.3Vは潔くオミットし、同時に「シンプルさに妥協しない」という思想をAIに注入して、以降の判断を合わせやすくします。"},
    {"kind": "pause", "card": "post", "id": "L4_POST", "ts": 1040.0, "tag": "LOOP 04  ·  FROM: DEV",
     "lines": [
         "Understood — let's omit the 3.3 V rail.",
         "More broadly, for this board, I want to follow a strict principle",
         "of not compromising on simplicity.",
     ], "hl": "not compromising on simplicity",
     "en": "I dropped 3.3 volts and set strict simplicity as the rule for the whole board.",
     "ja": "3.3Vを省略し、徹底したシンプルさに妥協しない方針を宣言しました。"},
    {"kind": "ff", "t0": 860.0, "t1": 1140.0, "dur": 2.4, "label": "Updating concept with strict simplicity"},
    {"kind": "pause", "card": "result", "id": "L4_RESULT", "ts": 1140.0, "tag": "LOOP 04  ·  FROM: GEMINI",
     "lines": [
         "Updated AT16-UNO_CONCEPT.md & discussion.md: 3.3 V = N.C.",
         "Strict Simplicity recorded as the overarching principle.",
         "Next candidates: VIN, AREF, ICSP, L LED buffer, SerialUPDI.",
     ], "hl": "Strict Simplicity",
     "en": "Gemini updated both docs immediately — and started flagging VIN, AREF, ICSP, and the L LED buffer through that same simplicity lens.",
     "ja": "両方の文書が更新され、さらにGemini自身も同じシンプルさの視点からVIN・AREF・ICSP・L LEDバッファの整理候補を挙げてきました。"},

    # --- Loop 5: Cleanup proposal list ---
    {"kind": "pause", "card": "think", "id": "L5_THINK", "ts": 1460.0, "tag": "LOOP 05  ·  GUARDRAIL",
     "title": "Watch out — injected ideology overshoots.",
     "sub": "Ask for a proposal list before letting the AI edit files.",
     "en": "A quick warning: when you inject a principle into an AI, it usually overshoots. So I asked for a list of proposed edits first, before touching any files.",
     "ja": "AIに思想を注入すると、大抵やり過ぎます。まずは勝手に書き換えさせず、整理すべき提案リストだけ出してもらいます。"},
    {"kind": "pause", "card": "post", "id": "L5_POST", "ts": 1480.0, "tag": "LOOP 05  ·  FROM: DEV",
     "lines": [
         "Let's apply that same simplicity lens and boldly clean up our docs.",
         "Before editing any files, please put together a list of changes.",
     ], "hl": "Before editing any files",
     "en": "I asked for a full cleanup proposal list before any edits.",
     "ja": "編集する前に、変更提案の一覧をまとめるよう依頼しました。"},
    {"kind": "ff", "t0": 1140.0, "t1": 1550.0, "dur": 2.4, "label": "Drafting 17-item cleanup proposal"},
    {"kind": "pause", "card": "result", "id": "L5_RESULT", "ts": 1550.0, "tag": "LOOP 05  ·  FROM: GEMINI",
     "lines": [
         "A. Cut: VIN, AREF, ICSP, reset switch, UPDI header, L buffer.",
         "Merge G1 schematic sheets: 4 -> 3 sheets.",
         "B. Keep: 5.1 kOhm CC, 500 mA PTC, ESD IC, status LEDs.",
     ], "hl": "Merge G1 schematic sheets: 4 -> 3 sheets.",
     "en": "Gemini came back with 17 items — locking VIN, AREF, and ICSP as cut, merging schematic sheets from 4 down to 3, while still keeping USB-C CC resistors, PTC, and ESD protection.",
     "ja": "17項目の整理案が返り、VIN・AREF・ICSPの削減や回路図シートの4枚→3枚統合を提案しつつ、CC抵抗・PTC・ESD保護はしっかり残してきました。"},

    # --- Loop 6: Stress explosion ---
    {"kind": "pause", "card": "think", "id": "L6_THINK", "ts": 1880.0, "tag": "LOOP 06  ·  CONFLICT CLEANUP",
     "title": "Clear hidden contradictions early.",
     "sub": "I call this moment Gemini's 'pent-up stress exploding.'",
     "en": "Notice how many open conflicts were sitting right there all along — I call this Gemini's pent-up stress exploding. Some items felt slightly aggressive, but clearing contradictions early prevents disaster later, so I approved the whole list.",
     "ja": "これだけの矛盾や未決事項が一気に噴き出しました。僕はこれを「Geminiのストレスが爆発した」と呼んでいます。少しやり過ぎかもと思う点もありつつ、早めに解消するのが鉄則なので全件承認します。"},
    {"kind": "pause", "card": "post", "id": "L6_POST", "ts": 1900.0, "tag": "LOOP 06  ·  FROM: DEV",
     "lines": [
         "I approve the full list. Please apply all recommended changes.",
     ], "hl": "approve the full list",
     "en": "I approved all 17 recommended cleanups in one go.",
     "ja": "全17項目をまとめて承認しました。"},
    {"kind": "ff", "t0": 1550.0, "t1": 1960.0, "dur": 2.4, "label": "Applying all 17 document cleanups"},
    {"kind": "pause", "card": "result", "id": "L6_RESULT", "ts": 1960.0, "tag": "LOOP 06  ·  FROM: GEMINI",
     "lines": [
         "All approved changes (#1-#17) have been applied.",
         "AT16-UNO_CONCEPT.md is now the single source of truth.",
         "Next: ATtiny1616-MNR & CH342K official datasheet PDFs.",
     ], "hl": "single source of truth",
     "en": "All three docs were cleaned up — leaving AT16-UNO_CONCEPT.md as the single source of truth, ready for G0 parts work.",
     "ja": "3つの文書が整理され、コンセプト文書が単一情報源になりました。いよいよG0の部品作業に入れます。"},

    # --- Loop 7: JLCPCB parts criteria ---
    {"kind": "pause", "card": "think", "id": "L7_THINK", "ts": 2130.0, "tag": "LOOP 07  ·  CALIBRATION TEST",
     "title": "Test how well the simplicity lens stuck.",
     "sub": "Define part-selection criteria before pulling datasheets.",
     "en": "Before grabbing datasheets, we need JLCPCB Parts criteria — manufacturability, stock, cost, and performance. I asked openly to check how well our simplicity mindset was actually landing.",
     "ja": "データシートを集める前に、量産性・入手性・コストなどの部品選定基準を決めます。シンプルさの思想がどの程度効いているか試してみました。"},
    {"kind": "pause", "card": "post", "id": "L7_POST", "ts": 2150.0, "tag": "LOOP 07  ·  FROM: DEV",
     "lines": [
         "Before we pull the datasheets, what part-selection criteria",
         "should we use on JLCPCB Parts?",
     ], "hl": "what part-selection criteria",
     "en": "I asked for ideas on JLCPCB part-selection criteria.",
     "ja": "JLCPCB Partsでの選定基準のアイデアを求めました。"},
    {"kind": "ff", "t0": 1960.0, "t1": 2240.0, "dur": 2.4, "label": "Drafting JLCPCB selection criteria"},
    {"kind": "pause", "card": "result", "id": "L7_RESULT", "ts": 2240.0, "tag": "LOOP 07  ·  FROM: GEMINI",
     "lines": [
         "4-step triage: specs -> Top SMD + stock -> Basic > Preferred -> 0603.",
         "Plus 5 long categories: stock buffers, DC bias, R_max, LEDs, CPL.",
     ], "hl": "5 long categories",
     "en": "It gave a sensible 4-step triage — Basic parts, 0603 default, healthy stock — but wrapped it inside five detailed guideline sections.",
     "ja": "Basic優先や0603標準など内容はまともでしたが、全体として5カテゴリにわたるかなり長い選定ガイドラインになっていました。"},

    # --- Loop 8: Flip to hard NO rules ---
    {"kind": "pause", "card": "think", "id": "L8_THINK", "ts": 2700.0, "tag": "LOOP 08  ·  HARD NO RULES",
     "title": "AI hates throwing things away.",
     "sub": "When 'simple' turns complex, flip to hard 'NO' rules.",
     "tts": "Just like warning against 'yes, yes' in Number one, here Gemini kept saying 'simple, simple' while writing complex rules. AI is great at solving problems, not throwing things away — so I flipped the framing to hard 'NO' rules.",
     "en": "Just like warning against 'yes, yes' in No.1, here Gemini kept saying 'simple, simple' while writing complex rules. AI is great at solving problems, not throwing things away — so I flipped the framing to hard 'NO' rules.",
     "ja": "第1話のYes, Yesと同じで、ここではSimple, Simpleと言いながらルールが複雑化していました。AIは何かを捨てるのが苦手です。そこで「選ぶ条件」ではなく「NGルール」へ視点を反転させました。"},
    {"kind": "pause", "card": "post", "id": "L8_POST", "ts": 2730.0, "tag": "LOOP 08  ·  FROM: DEV",
     "lines": [
         "Instead of \"what to pick,\" define a short list of hard \"NO\" rules:",
         "- PCBA Type must be Economic (Standard is a NO).",
         "- Stock must be at least 500 (under 500 is a NO).",
     ], "hl": "hard \"NO\" rules",
     "en": "I seeded two hard rules — no Standard PCBA, no stock under 500 — and asked what else belongs on the cut list.",
     "ja": "Standard PCBAはNG、在庫500未満はNGという2つのルールを示して、他に追加すべきNG条件を聞きました。"},
    {"kind": "ff", "t0": 2240.0, "t1": 2810.0, "dur": 2.6, "label": "Compressing to hard NO rules"},
    {"kind": "pause", "card": "result", "id": "L8_RESULT", "ts": 2810.0, "tag": "LOOP 08  ·  FROM: GEMINI",
     "lines": [
         "1. No Standard PCBA (Economic only, single-sided Top SMD).",
         "2. No stock < 500.   3. No Extended if Basic/Preferred works.",
         "4. No passives < 0603.   5. No Y5V or < 10 V caps.",
         "6. No part without manufacturer PDF + EasyEDA footprint.",
     ], "hl": "6. No part without manufacturer PDF",
     "en": "The whole rubric snapped down into six sharp hard NO rules — even flagging to verify whether the tiny VQFN-20 ATtiny1616 qualifies for Economic PCBA.",
     "ja": "長い基準がスパッと6つのNGルールに収束し、VQFN-20のATtiny1616がEconomic対象か早めに確認すべき点まで拾ってくれました。"},

    # --- Loop 9: Document PART_SELECTION_RULES.md ---
    {"kind": "pause", "card": "think", "id": "L9_THINK", "ts": 2950.0, "tag": "LOOP 09  ·  LOCK RULES",
     "title": "One manufacturing axis widens AI's view.",
     "sub": "Mentioning Economic PCBA shifted focus beyond pure circuit specs.",
     "en": "Giving one real manufacturing axis like Economic PCBA immediately widened Gemini's view beyond circuit specs. Let's lock those six rules into a standalone file.",
     "ja": "Economicという製造面の軸を1つ与えただけで、AIの視野が回路性能の外側まで広がりました。このまま6ルールを文書に固定します。"},
    {"kind": "pause", "card": "post", "id": "L9_POST", "ts": 2970.0, "tag": "LOOP 09  ·  FROM: DEV",
     "lines": [
         "Let's adopt those 6 rules.",
         "Document them clearly as our part-selection criteria (.md).",
     ], "hl": "adopt those 6 rules",
     "en": "I adopted all six rules and asked Gemini to document them.",
     "ja": "6つのルールを採用し、Markdown文書にまとめてもらいました。"},
    {"kind": "ff", "t0": 2810.0, "t1": 3010.0, "dur": 2.2, "label": "Creating PART_SELECTION_RULES.md"},
    {"kind": "pause", "card": "result", "id": "L9_RESULT", "ts": 3010.0, "tag": "LOOP 09  ·  FROM: GEMINI",
     "lines": [
         "Created PART_SELECTION_RULES.md with the 6 hard \"NO\" rules.",
         "Linked in Section 3 of discussion.md.",
     ], "hl": "PART_SELECTION_RULES.md",
     "en": "PART_SELECTION_RULES.md is created and linked from discussion.md.",
     "ja": "PART_SELECTION_RULES.mdが作成され、discussion.mdからもリンクされました。"},

    # --- Loop 10: Datasheet verification plan ---
    {"kind": "pause", "card": "think", "id": "L10_THINK", "ts": 3090.0, "tag": "LOOP 10  ·  DATASHEET PLAN",
     "title": "Plan the audit before pulling PDFs.",
     "sub": "Keep G0 structured in a dedicated PLAN directory.",
     "en": "Now that our rules are locked, let's collect the datasheets — starting with a clean verification plan inside the PLAN folder.",
     "ja": "ルールが決まったので、いよいよデータシート収集です。まずはPLANディレクトリに収集計画を立案してもらいます。"},
    {"kind": "pause", "card": "post", "id": "L10_POST", "ts": 3110.0, "tag": "LOOP 10  ·  FROM: DEV",
     "lines": [
         "I've created a PLAN directory — please draft a plan",
         "for collecting and verifying the datasheets.",
     ], "hl": "draft a plan",
     "en": "I asked it to draft a datasheet collection and verification plan.",
     "ja": "データシートの収集・検証計画の作成を依頼しました。"},
    {"kind": "ff", "t0": 3010.0, "t1": 3200.0, "dur": 2.2, "label": "Drafting DATASHEET_VERIFICATION_PLAN.md"},
    {"kind": "pause", "card": "result", "id": "L10_RESULT", "ts": 3200.0, "tag": "LOOP 10  ·  FROM: GEMINI",
     "lines": [
         "Created PLAN/DATASHEET_VERIFICATION_PLAN.md (6-step flow).",
         "Primary: ATtiny1616-MNR, CH342K, megaTinyCore SerialUPDI.",
         "Secondary: USB-C, PTC, ESD (after primary passes).",
     ], "hl": "6-step flow",
     "en": "It wrote a 6-step plan, focusing first on ATtiny1616 and CH342K while leaving USB-C, PTC, and ESD as secondary.",
     "ja": "6ステップの計画が作成されましたが、主対象はATtiny1616とCH342Kで、USB-CやPTC、ESDは補助扱いでした。"},

    # --- Loop 11: Promote USB power & protection ---
    {"kind": "pause", "card": "think", "id": "L11_THINK", "ts": 3360.0, "tag": "LOOP 11  ·  SCOPE CHECK",
     "title": "Check what got pushed to 'secondary.'",
     "sub": "Simple boards still need verified USB power and protection.",
     "en": "The plan leaned heavily toward just the two main ICs. Even on a simple board, I wanted to make sure we weren't forgetting any USB 5-volt or protection datasheets.",
     "ja": "計画が2つの主要ICに偏っている印象だったので、USBから5Vを受ける周りなどで集め忘れているデータシートがないか確認しました。"},
    {"kind": "pause", "card": "post", "id": "L11_POST", "ts": 3380.0, "tag": "LOOP 11  ·  FROM: DEV",
     "lines": [
         "Are there any other ICs or parts — e.g. around USB 5 V —",
         "whose datasheets we should also collect here?",
     ], "hl": "around USB 5 V",
     "en": "I asked whether we should gather any other USB power or support datasheets right now.",
     "ja": "USB 5V周りなど、他にいま集めておくべき部品がないか質問しました。"},
    {"kind": "ff", "t0": 3200.0, "t1": 3440.0, "dur": 2.2, "label": "Checking USB power & protection scope"},
    {"kind": "pause", "card": "result", "id": "L11_RESULT", "ts": 3440.0, "tag": "LOOP 11  ·  FROM: GEMINI",
     "lines": [
         "No extra IC needed for USB-C 5 V (two 5.1 kOhm resistors only).",
         "Promote 3 to primary: USB-C 16P, USB ESD IC, 500 mA PTC.",
     ], "hl": "Promote 3 to primary",
     "en": "No extra USB-C controller IC needed — and Gemini suggested promoting USB-C 16P, the ESD IC, and the 500-milliamp PTC right into the primary pass.",
     "ja": "追加のUSB-C制御ICは不要で、代わりにUSB-Cコネクタ・ESD保護IC・500mA PTCの3点を主対象に格上げすべきだと返ってきました。"},

    # --- Loop 12: Pull & verify real PDFs ---
    {"kind": "pause", "card": "think", "id": "L12_THINK", "ts": 3560.0, "tag": "LOOP 12  ·  PDF VERIFICATION",
     "title": "Trust vendor PDFs, never part names.",
     "sub": "Promote all three parts and run real datasheet verification.",
     "en": "That showed solid awareness of the board. I approved promoting those three parts and let Gemini pull and verify the real PDFs.",
     "ja": "かなり状況を把握していたので、3部品の格上げを承認し、そのまま実PDFの取得と検証へ進めました。"},
    {"kind": "pause", "card": "post", "id": "L12_POST", "ts": 3580.0, "tag": "LOOP 12  ·  FROM: DEV",
     "lines": [
         "Approved. Promote those three items into the primary scope,",
         "and proceed with pulling and verifying the PDFs.",
     ], "hl": "pulling and verifying the PDFs",
     "en": "I gave the go-ahead to download and verify all five primary datasheets.",
     "ja": "主要5部品すべてのPDF取得・検証を承認しました。"},
    {"kind": "ff", "t0": 3440.0, "t1": 4350.0, "dur": 3.0, "label": "Downloading & checking official PDFs"},
    {"kind": "pause", "card": "result", "id": "L12_RESULT", "ts": 4350.0, "tag": "LOOP 12  ·  FROM: GEMINI",
     "lines": [
         "1. SerialUPDI: 4.7 kOhm rejected -> BAT54C (Preferred) + 470 Ohm.",
         "2. PTC catch: \"-16\" PDF actually says V_max = 6 V -> rejected.",
         "3. Pin map: D4, D7, D8 = N.C. (100% stock PORTMUX = 0).",
     ], "hl": "\"-16\" PDF actually says V_max = 6 V",
     "en": "Real PDFs paid off huge: AVR-Guidance rejected 4.7 kiloohms in favor of BAT54C plus 470 ohms, one PTC named dash-16 actually only rated 6 volts inside its PDF, and D4, D7, D8 as N.C. kept stock pin mapping.",
     "ja": "実PDF検証が大当たりでした。4.7kΩ単体は非推奨でBAT54C＋470Ωへ変更、型番-16のPTCが中身は6V品という矛盾を発見し、D4/D7/D8をN.C.にすることで標準PORTMUX=0のまま組めることも確認できました。"},

    # --- Loop 13: Pin map + errata ---
    {"kind": "pause", "card": "think", "id": "L13_THINK", "ts": 4630.0, "tag": "LOOP 13  ·  ERRATA AUDIT",
     "title": "Fetch blocked errata PDFs manually.",
     "sub": "When curl hits 403, hand the official PDF to the agent.",
     "en": "Microchip blocked curl, so I downloaded the official silicon errata PDF myself, approved the pin map, and asked for any remaining concerns.",
     "ja": "Microchipのサイトはcurlが弾かれるため、公式エラッタPDFは自分でダウンロードして渡し、ピン配置を承認しつつ残りの違和感も確認してもらいました。"},
    {"kind": "pause", "card": "post", "id": "L13_POST", "ts": 4660.0, "tag": "LOOP 13  ·  FROM: DEV",
     "lines": [
         "Approved on item 1 — lock the pin map (BAT54C + 470 Ohm).",
         "Please review DS80000886C errata PDF and flag any concerns.",
     ], "hl": "DS80000886C errata PDF",
     "en": "I locked the pin map, handed over the errata PDF, and asked for any remaining gotchas.",
     "ja": "ピン配置を確定し、エラッタPDFを渡して気になる点を洗い出してもらいました。"},
    {"kind": "ff", "t0": 4350.0, "t1": 4850.0, "dur": 2.6, "label": "Auditing DS80000886C silicon errata"},
    {"kind": "pause", "card": "result", "id": "L13_RESULT", "ts": 4850.0, "tag": "LOOP 13  ·  FROM: GEMINI",
     "lines": [
         "Errata verdict: no hardware blockers (ships in UPDI mode).",
         "Catch: missing 1 kOhm series resistors on UART0 (D0/D1).",
         "Also print port names on G8 silkscreen (e.g. D13/PA3).",
     ], "hl": "missing 1 kOhm series resistors on UART0",
     "en": "No hardware errata blockers — chips ship already in UPDI mode — and it caught missing 1-kiloohm series resistors on UART0 so external shields can't fight CH342K.",
     "ja": "ハード上のブロッカーはなく新品は最初からUPDIモードで出荷されることを確認。さらに外部シールドとの衝突を防ぐUART0の1kΩ直列抵抗の抜けも指摘してくれました。"},

    # --- Loop 14: UART0 resistors + G0 Parts Shelf ---
    {"kind": "pause", "card": "think", "id": "L14_THINK", "ts": 5060.0, "tag": "LOOP 14  ·  PARTS SHELF",
     "title": "Simplicity shouldn't cross into fragility.",
     "sub": "Keep tiny safety parts that prevent real damage.",
     "en": "Fewer and fewer flags were popping up — a great sign. Simplicity matters, but skipping two basic resistors isn't worth the risk, so I took the safer option and finished the parts shelf.",
     "ja": "問題点の指摘がかなり減り、いい状態になってきました。シンプルさも大事ですが無理は禁物なので、安全な推奨案を採用して部品棚を完成させます。"},
    {"kind": "pause", "card": "post", "id": "L14_POST", "ts": 5080.0, "tag": "LOOP 14  ·  FROM: DEV",
     "lines": [
         "Simplicity matters, but cutting corners isn't good either.",
         "Let's add the two 1 kOhm resistors on UART0 and move ahead.",
     ], "hl": "two 1 kOhm resistors on UART0",
     "en": "I approved the two 1-kiloohm UART0 resistors and let it finalize the parts shelf.",
     "ja": "UART0の1kΩ抵抗2本を追加する方針を承認し、部品棚をまとめてもらいました。"},
    {"kind": "ff", "t0": 4850.0, "t1": 5260.0, "dur": 2.6, "label": "Building G0_PARTS_SHELF.md"},
    {"kind": "pause", "card": "result", "id": "L14_RESULT", "ts": 5260.0, "tag": "LOOP 14  ·  FROM: GEMINI",
     "lines": [
         "Created G0_PARTS_SHELF.md — 16 unique SMD lines (Top only).",
         "5 Extended · 1 Preferred · 10 Basic (shared 3.3 kOhm LEDs).",
         "Only 2 checks left: JLCPCB order screen + EasyEDA project.",
     ], "hl": "16 unique SMD lines",
     "en": "G0_PARTS_SHELF.md is complete: 16 unique Top-side SMD lines — 5 Extended, 1 Preferred, 10 Basic — with all four LEDs sharing one 3.3-kiloohm resistor.",
     "ja": "片面Top SMDのみの全16品目でG0部品棚が完成しました。Extended 5・Preferred 1・Basic 10で、4つのLEDも3.3kΩで定数を統一しています。"},

    # --- Loop 15: JLCPCB order check & G0 status report ---
    {"kind": "pause", "card": "think", "id": "L15_THINK", "ts": 5720.0, "tag": "LOOP 15  ·  G0 SIGN-OFF",
     "title": "Close the gate with a human check.",
     "sub": "Verify Economic PCBA in the real browser before G1.",
     "en": "I checked the live JLCPCB order screen myself, saved the results, and asked for a clean G0 status report — holding right here before starting G1.",
     "ja": "JLCPCBの発注画面で実確認した結果を共有し、G1にはまだ進まずG0の状況報告レポートにまとめてもらいました。"},
    {"kind": "pause", "card": "post", "id": "L15_POST", "ts": 5740.0, "tag": "LOOP 15  ·  FROM: DEV",
     "lines": [
         "I've summarized my check results in memo/check_jlcpcb_order_screen.md.",
         "Do not move on to G1 yet; write a G0 status report in REPORT/.",
     ], "hl": "Do not move on to G1 yet",
     "en": "I handed over my order-screen check results and asked for the G0 status report.",
     "ja": "発注画面の確認メモを渡し、G0完了レポートの作成を依頼しました。"},
    {"kind": "ff", "t0": 5260.0, "t1": 5840.0, "dur": 2.6, "label": "Writing G0_STATUS_REPORT.md"},
    {"kind": "pause", "card": "result", "id": "L15_RESULT", "ts": 5840.0, "tag": "LOOP 15  ·  FROM: GEMINI",
     "lines": [
         "All 3 passed: ATtiny1616 (10,156), CH342K (9,845), USB-C (187,432).",
         "All Economic & Standard, SMT Assembly, stock >> 500.",
         "Wrote REPORT/G0_STATUS_REPORT.md (staying at G0).",
     ], "hl": "All 3 passed",
     "en": "All three key parts passed Economic PCBA and stock checks with huge margins, and REPORT/G0_STATUS_REPORT.md wrapped up G0 cleanly.",
     "ja": "主要3部品すべてEconomic PCBAかつ在庫大幅クリアで合格し、G0状況報告レポートが完成しました。"},

    # --- Closing THINK (bridge to G1) ---
    {"kind": "pause", "card": "think_final", "id": "CLOSING_THINK", "ts": 5895.0, "tag": "G0 COMPLETE  ·  NEXT: G1",
     "title": "Thorough now — smooth later.",
     "sub": "Gate 1 is Architecture & Naming: still no schematic yet.",
     "en": "Gate 0 is finally done. Honestly, this looks overly thorough for an Arduino UNO-compatible board — but in this series, we take the time to explain every step carefully. Next is Gate 1: Architecture and Naming. Still no schematic yet — we'll design the structure and names carefully first. Stay tuned.",
     "ja": "ようやく部品選定（Gate 0）が完了しました。正直、Arduino UNO互換機には丁寧すぎるほどに見えますが、このコーナーではできるだけ丁寧に解説しています。次はGate 1、構造と記名規約。まだまだ回路図は引きません。乞うご期待ください。"},
]


def probe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, check=False,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def mmss(sec: float) -> str:
    s = int(round(max(0.0, sec)))
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def extract_voice() -> tuple[Path, dict]:
    SCRATCH_REF.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
        zf.extractall(SCRATCH_REF)
    prof = json.loads((SCRATCH_REF / "profile.json").read_text(encoding="utf-8"))
    return SCRATCH_REF / prof.get("ref_audio", "ref_audio.wav"), prof


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.16, tail: float = 0.36) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.09,"
                "areverse,"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            str(trimmed),
        ])
        am, amx = measure_volume(trimmed)
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - am))
        if amx + gain_db > -1.0:
            gain_db = -1.0 - amx
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(trimmed),
            "-af", (
                f"volume={gain_db:.2f}dB,"
                "alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,"
                f"adelay={int(lead*1000)}|{int(lead*1000)},"
                f"apad=pad_dur={tail:.3f},"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            str(out_wav),
        ])
        fm, fmx = measure_volume(out_wav)
        return gain_db, fm, fmx
    finally:
        trimmed.unlink(missing_ok=True)


def synthesize_all() -> list[dict]:
    sys.path.insert(0, "/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
    from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ref_audio, prof = extract_voice()
    try:
        client = GradioOmniVoiceClient(OMNIVOICE_URL)
        qa = []
        for st in STEPS:
            if st["kind"] != "pause":
                continue
            sid = st["id"]
            raw = AUDIO_DIR / f"{sid}_raw.wav"
            norm = AUDIO_DIR / f"{sid}.wav"
            if norm.exists() and raw.exists():
                fm, fmx = measure_volume(norm)
                rm, rmx = measure_volume(raw)
                dur = probe_duration(norm)
                ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
                print(f"[{sid:<14}] CACHED dur={dur:5.2f}s | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]")
                qa.append({"id": sid, "card": st["card"], "duration": round(dur, 4), "raw_mean_db": rm, "raw_max_db": rmx, "final_mean_db": fm, "final_max_db": fmx, "tries": 0, "ok": ok})
                continue

            text_in = st.get("tts", st["en"])
            req = CloneSynthesisRequest(
                text=text_in, ref_audio_path=ref_audio, ref_text=prof.get("ref_text", ""),
                instruct=prof.get("default_instruct", ""), lang="English", speed=0.97,
            )
            best_m, best_stats, best_tmp, tries = -999.0, (-99.0, -99.0), raw.with_suffix(".best.wav"), 0
            for attempt in range(1, MAX_RETRIES + 1):
                tries = attempt
                tmp = raw.with_suffix(f".t{attempt}.wav")
                client.synthesize_clone(req, tmp)
                m, mx = measure_volume(tmp)
                if m > best_m:
                    best_m, best_stats = m, (m, mx)
                    tmp.replace(best_tmp)
                else:
                    tmp.unlink(missing_ok=True)
                if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
                    break
                print(f"  [QA RETRY {attempt}/{MAX_RETRIES}] {sid} raw={m:.1f}/{mx:.1f} dB")
            best_tmp.replace(raw)
            tail = 0.65 if st["card"] == "think_final" else (0.42 if st["card"] == "think" else 0.34)
            _, fm, fmx = normalize_fixed_gain(raw, norm, lead=0.15, tail=tail)
            dur = probe_duration(norm)
            ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
            print(f"[{sid:<14}] dur={dur:5.2f}s | tries={tries} | raw={best_stats[0]:5.1f}/{best_stats[1]:5.1f} | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]", flush=True)
            qa.append({"id": sid, "card": st["card"], "duration": round(dur, 4), "raw_mean_db": best_stats[0], "raw_max_db": best_stats[1], "final_mean_db": fm, "final_max_db": fmx, "tries": tries, "ok": ok})
        (AUDIO_DIR / "tts_qa.json").write_text(json.dumps(qa, indent=2, ensure_ascii=False), encoding="utf-8")
        return qa
    finally:
        shutil.rmtree(SCRATCH_REF, ignore_errors=True)


def fnt(path: str, size: int, weight: int | None = None):
    from PIL import ImageFont
    font = ImageFont.truetype(path, size)
    if weight is not None:
        font.set_variation_by_axes([weight])
    return font


def py_val(p: int) -> int:
    return 2 * p + 4


def draw_badge(d, x: int, y: int, text: str, bg: tuple, fg: tuple, size: int = 17, pad_x: int = 13, pad_y: int = 5) -> int:
    font = fnt(F_MONO_B, size)
    bb = d.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2 * pad_x
    h = (bb[3] - bb[1]) + 2 * py_val(pad_y)
    d.rectangle([x, y, x + w, y + h], fill=bg + (255,))
    d.text((x + pad_x, y + pad_y - 2), text, font=font, fill=fg + (255,))
    return x + w


def draw_chrome(canvas, progress: float, left_badge: str, badge_bg: tuple, badge_fg: tuple, meta_txt: str, caption: str | None) -> None:
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 66], fill=INK + (240,))
    d.rectangle([0, 0, W, 4], fill=PANEL_ALT + (255,))
    d.rectangle([0, 0, max(6, int(W * max(0.0, min(1.0, progress)))), 4], fill=YELLOW + (255,))
    ax = draw_badge(d, 38, 17, left_badge, badge_bg, badge_fg, size=16, pad_x=13, pad_y=4)
    d.text((ax + 18, 22), meta_txt, font=fnt(F_MONO, 18), fill=WHITE + (255,))
    if LOGO_WHITE.exists():
        logo = Image.open(LOGO_WHITE).convert("RGBA")
        lw = 100
        lh = int(logo.height * lw / logo.width)
        canvas.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (W - 38 - lw, 19))
    if caption is not None:
        d.rectangle([0, H - 124, W, H], fill=INK + (244,))
        d.rectangle([0, H - 124, W, H - 122], fill=PANEL_ALT + (255,))
        wrapped = textwrap.wrap(caption, width=86)
        fsize_c = 27 if len(wrapped) == 1 else (24 if len(wrapped) == 2 else 21)
        tf = fnt(F_REG, fsize_c)
        lh_t = fsize_c + 9
        ty = H - 122 + (122 - len(wrapped) * lh_t) // 2
        for ln in wrapped:
            tw = int(d.textlength(ln, font=tf))
            d.text(((W - tw) // 2, ty), ln, font=tf, fill=WHITE + (255,))
            ty += lh_t


def make_ff_overlay(t0: float, t1: float, speed: float, label: str, progress: float, out_png: Path) -> Path:
    from PIL import Image
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_chrome(ov, progress, f">> FAST-FORWARD ×{int(round(speed))}", YELLOW, INK, f"{mmss(t0)}  →  {mmss(t1)}  ·  {label}", None)
    ov.save(out_png)
    return out_png


def make_ff_audio(out_wav: Path, dur: float) -> None:
    expr = "0.030*sin(2*PI*660*t)*exp(-26*t)*between(t,0,0.16)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", f"aevalsrc='{expr}':s={SR}:c=stereo",
        str(out_wav),
    ])


def extract_freeze(ts: float, out_png: Path) -> Path:
    from PIL import Image, ImageFilter
    if out_png.exists():
        return out_png
    raw_png = out_png.with_suffix(".raw.png")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{ts:.3f}", "-i", str(SRC_VIDEO),
        "-frames:v", "1", "-vf", f"scale={W}:{H}",
        str(raw_png),
    ])
    im = Image.open(raw_png).convert("RGB")
    if ts < 4650.0:
        bx, by, bw, bh = BLUR_LEFT_PATH
        patch = im.crop((bx, by, bx + bw, by + bh)).filter(ImageFilter.GaussianBlur(radius=18))
        im.paste(patch, (bx, by))
    if ts < 60.0:
        bx, by, bw, bh = BLUR_GREETING
        patch = im.crop((bx, by, bx + bw, by + bh)).filter(ImageFilter.GaussianBlur(radius=18))
        im.paste(patch, (bx, by))
    im.save(out_png)
    raw_png.unlink(missing_ok=True)
    return out_png


def build_card(freeze_png: Path, st: dict, progress: float, out_png: Path) -> None:
    from PIL import Image, ImageDraw, ImageEnhance
    bg = Image.open(freeze_png).convert("RGB")
    bg = ImageEnhance.Brightness(bg).enhance(0.54).convert("RGBA")
    canvas = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (18, 21, 28, 102)))
    d = ImageDraw.Draw(canvas)

    cx0, cy0, cx1, cy1 = 210, 178, W - 210, H - 196
    d.rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], fill=(0, 0, 0, 118))
    d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=BORDER_S + (255,), width=2)

    card_type = st["card"]
    if card_type in ("think", "think_final"):
        header_bg = GREEN
        header_fg = WHITE
        badge_bg = WHITE
        badge_fg = GREEN
        badge_txt = "TAKEAWAY" if card_type == "think_final" else "THINK"
        d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=header_bg + (255,), width=4)
        d.rectangle([cx0, cy0, cx1, cy0 + 80], fill=header_bg + (255,))
        bx_end = draw_badge(d, cx0 + 36, cy0 + 22, badge_txt, badge_bg, badge_fg, size=18, pad_x=16, pad_y=4)
        d.text((bx_end + 22, cy0 + 27), st["tag"], font=fnt(F_MONO_B, 21), fill=header_fg + (255,))

        q_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        qd = ImageDraw.Draw(q_layer)
        qd.text((cx0 + 50, cy0 + 82), "\u201c", font=fnt(F_LORA_IT, 230, weight=700), fill=header_bg + (44,))
        canvas = Image.alpha_composite(canvas, q_layer)
        d = ImageDraw.Draw(canvas)

        f_title = fnt(F_LORA_IT, 62, weight=600)
        wrapped_t = textwrap.wrap(st["title"], width=34)
        ty = cy0 + 216 if len(wrapped_t) == 1 else cy0 + 180
        for ln in wrapped_t:
            d.text((cx0 + 108, ty), ln, font=f_title, fill=INK + (255,))
            ty += 82
        d.line([(cx0 + 108, ty + 20), (cx0 + 448, ty + 20)], fill=header_bg + (255,), width=5)
        d.text((cx0 + 108, ty + 54), st["sub"], font=fnt(F_REG, 31), fill=INK_SEC + (255,))
    else:
        is_post = card_type == "post"
        header_bg = YELLOW if is_post else BLUE
        header_fg = INK if is_post else WHITE
        badge_bg = INK if is_post else WHITE
        badge_fg = YELLOW if is_post else BLUE
        badge_txt = "POST" if is_post else "RESULT"
        d.rectangle([cx0, cy0, cx1, cy1], fill=PAPER + (255,), outline=header_bg + (255,), width=4)
        d.rectangle([cx0, cy0, cx1, cy0 + 80], fill=header_bg + (255,))
        bx_end = draw_badge(d, cx0 + 36, cy0 + 22, badge_txt, badge_bg, badge_fg, size=18, pad_x=16, pad_y=4)
        d.text((bx_end + 22, cy0 + 27), st["tag"], font=fnt(F_MONO_B, 21), fill=header_fg + (255,))

        mono_sz = 26
        mf = fnt(F_MONO, mono_sz)
        mfb = fnt(F_MONO_B, mono_sz)
        hl = st.get("hl", "")
        hl_bg = YELLOW if is_post else (214, 232, 255)
        y = cy0 + 165
        for ln in st["lines"]:
            if hl and hl in ln:
                pre, post = ln.split(hl, 1)
                x = cx0 + 68
                d.text((x, y), pre, font=mf, fill=INK_SEC + (255,))
                pw = d.textbbox((0, 0), pre, font=mf)[2]
                hw = d.textbbox((0, 0), hl, font=mfb)[2]
                d.rectangle([x + pw - 3, y - 3, x + pw + hw + 3, y + mono_sz + 9], fill=hl_bg + (255,))
                d.text((x + pw, y), hl, font=mfb, fill=INK + (255,))
                d.text((x + pw + hw + 3, y), post, font=mf, fill=INK_SEC + (255,))
            else:
                d.text((cx0 + 68, y), ln, font=mf, fill=INK_SEC + (255,))
            y += 60

    d.text((cx0 + 68, cy1 - 56), f"SOURCE FRAME  ·  {mmss(st['ts'])} / {mmss(TOTAL_SRC)}", font=fnt(F_MONO, 18), fill=INK_MUTED + (255,))
    draw_chrome(canvas, progress, f"II {badge_txt} · {mmss(st['ts'])}", header_bg, header_fg, st["tag"], st["en"])
    canvas.convert("RGB").save(out_png)


def render_ff_segment(idx: int, st: dict, progress: float) -> Path:
    t0, t1, out_dur = st["t0"], st["t1"], st["dur"]
    src_dur = t1 - t0
    speed = src_dur / out_dur
    ov_png = CARDS_DIR / f"ff_{idx:02d}.png"
    wav = AUDIO_DIR / f"ff_{idx:02d}.wav"
    seg = SEGS_DIR / f"{idx:02d}_ff_{int(t0)}_{int(t1)}.mp4"
    make_ff_overlay(t0, t1, speed, st["label"], progress, ov_png)
    make_ff_audio(wav, out_dur)

    if t0 < 4650.0 and t0 < 60.0:
        bx, by, bw, bh = BLUR_LEFT_PATH
        gx, gy, gw, gh = BLUR_GREETING
        ge_end = max(0.0, (60.0 - t0) / speed)
        blur_chain = (
            f"[0:v]setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H},split=3[main][t1][t2];"
            f"[t1]crop={bw}:{bh}:{bx}:{by},boxblur=18:2[bl1];"
            f"[t2]crop={gw}:{gh}:{gx}:{gy},boxblur=18:2[bl2];"
            f"[main][bl1]overlay={bx}:{by}[tmp1];"
            f"[tmp1][bl2]overlay={gx}:{gy}:enable='lte(t,{ge_end:.3f})'[vbase];"
        )
    elif t0 < 4650.0:
        bx, by, bw, bh = BLUR_LEFT_PATH
        end_expr = f":enable='lte(t,{(4650.0 - t0)/speed:.3f})'" if t1 > 4650.0 else ""
        blur_chain = (
            f"[0:v]setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H},split=2[main][t1];"
            f"[t1]crop={bw}:{bh}:{bx}:{by},boxblur=18:2[bl1];"
            f"[main][bl1]overlay={bx}:{by}{end_expr}[vbase];"
        )
    else:
        blur_chain = f"[0:v]setpts=PTS/{speed:.5f},fps={FPS},scale={W}:{H}[vbase];"

    fc = f"{blur_chain}[vbase][1:v]overlay=0:0:shortest=1[vout]"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{src_dur:.3f}", "-i", str(SRC_VIDEO),
        "-loop", "1", "-t", f"{out_dur:.3f}", "-i", str(ov_png),
        "-i", str(wav),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-t", f"{out_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        str(seg),
    ])
    return seg


def render_pause_segment(idx: int, sid: str, card_png: Path, wav: Path, dur: float) -> Path:
    seg = SEGS_DIR / f"{idx:02d}_pause_{sid}.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(card_png),
        "-i", str(wav),
        "-vf", f"fps={FPS},format=yuv420p",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-video_track_timescale", str(TIMESCALE),
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        str(seg),
    ])
    return seg


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tts-only", action="store_true")
    parser.add_argument("--rerender-only", action="store_true")
    args = parser.parse_args()

    for d in (AUDIO_DIR, FRAMES_DIR, CARDS_DIR, SEGS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    if not args.rerender_only:
        print(f"Synthesizing DEV English monologue via {OMNIVOICE_URL}...")
        qa = synthesize_all()
        if args.tts_only:
            print("TTS-only finished.")
            return
    else:
        qa = json.loads((AUDIO_DIR / "tts_qa.json").read_text(encoding="utf-8"))

    segs: list[Path] = []
    srt_en, srt_ja = [], []
    cursor = 0.0
    srt_idx = 1

    for i, st in enumerate(STEPS):
        if st["kind"] == "ff":
            print(f"[{i+1:02d}/{len(STEPS)}] FF {mmss(st['t0'])}->{mmss(st['t1'])} ({st['dur']:.1f}s)", flush=True)
            seg = render_ff_segment(i, st, st["t1"] / TOTAL_SRC)
            segs.append(seg)
            cursor += probe_duration(seg)
        else:
            sid = st["id"]
            wav = AUDIO_DIR / f"{sid}.wav"
            dur = probe_duration(wav)
            fr = extract_freeze(st["ts"], FRAMES_DIR / f"f_{int(st['ts'])}.png")
            card = CARDS_DIR / f"{sid}.png"
            build_card(fr, st, st["ts"] / TOTAL_SRC, card)
            if sid in PREVIEW_IDS:
                (HERE / f"preview_{sid}.png").write_bytes(card.read_bytes())
            print(f"[{i+1:02d}/{len(STEPS)}] {st['card'].upper():<11} {sid:<14} @ {mmss(st['ts'])} ({dur:.2f}s)", flush=True)
            seg = render_pause_segment(i, sid, card, wav, dur)
            segs.append(seg)
            actual = probe_duration(seg)
            srt_en.append(f"{srt_idx}\n{fmt_srt(cursor + 0.14)} --> {fmt_srt(cursor + actual - 0.30)}\n{st['en']}\n")
            srt_ja.append(f"{srt_idx}\n{fmt_srt(cursor + 0.14)} --> {fmt_srt(cursor + actual - 0.30)}\n{st['ja']}\n")
            srt_idx += 1
            cursor += actual

    concat_txt = SEGS_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in segs) + "\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart",
        str(OUT_MP4),
    ])

    OUT_SRT_EN.write_text("\n".join(srt_en), encoding="utf-8")
    OUT_SRT_JA.write_text("\n".join(srt_ja), encoding="utf-8")
    mm, mmx = measure_volume(OUT_MP4)
    total_dur = probe_duration(OUT_MP4)
    meta = {
        "id": "01_G0",
        "version": "v1",
        "pattern": "DEV 1-voice x (THINK -> POST -> WORK -> RESULT)",
        "source_video": SRC_VIDEO.name,
        "duration_sec": round(total_dur, 3),
        "segments": len(segs),
        "mix_audio": {"mean_db": mm, "max_db": mmx},
        "voice_qa": qa,
    }
    META_JSON.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! {OUT_MP4} ({total_dur:.2f}s / {total_dur/60:.2f} min, {OUT_MP4.stat().st_size/1024/1024:.2f} MB) | mean={mm:.1f} dB, max={mmx:.1f} dB")


if __name__ == "__main__":
    main()
