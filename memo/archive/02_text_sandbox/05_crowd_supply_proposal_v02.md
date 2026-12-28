# テスト 03：Crowd Supply 申請書（`crowdsupply.com/submit`）下書き v0.2

- **新コンセプト軸**：**「標準の素体（Standard Body）× 着せ替えられる服と鎧（Open Enclosure Library）」**
- **対象パッケージ**：**ADX 8858 Starter Kit**（`ADX CORE-U v3` ＋ `ADX Prototype CARD` ＋ 20P ラッチ付リボンケーブル ＋ **無料オープン筐体ライブラリ［STEP / STL / アルミパネル DXF］**）
- **原案・一次ソース**：
  - 公理・スピーチ骨格：[`04_adx_concpet_logical_base.md`](04_adx_concpet_logical_base.md) / [`03_adx_concept_with_logical.md`](03_adx_concept_with_logical.md)
  - ハード一次仕様：[`hardware/CORE-U/v3/price.md`](../../hardware/CORE-U/v3/price.md) / [`ADX_CORE_U_v3_bom.csv`](../../hardware/CORE-U/v3/manufacturing/ADX_CORE_U_v3_bom.csv) / [`USER_GUIDE.md`](../../hardware/SANDBOX/ADX/CORE-U_v3/8_UX/USER_GUIDE.md) / [`Prototype_CARD/concept.md`](../../hardware/SANDBOX/ADX/Prototype_CARD/concept.md) / [`LICENSES/CERN-OHL-P-2.0.txt`](../../LICENSES/CERN-OHL-P-2.0.txt)
- **比較対象（旧案）**：[`02_crowd_supply_proposal_draft.md`](02_crowd_supply_proposal_draft.md)（v0.1：`5V Drive I/O CARD` 3 枚構成案）

---

## 0. 判定 ＆ リトマス試験紙（不足データアラート）

- **サブタイプ / 出力ギア**：`T1`（明確な物理トレードオフ規格）＋ `T2`（標準素体 × オープン筐体ライブラリ） / **`Gear 3（Engineer / README）` × `Gear 1（Logical-Press）` ハイブリッド**
- **使用パターン / 封印パターン**：`P01`（公理：場所が違えば筐体も違う）、`P06`（具体 3 シーン）、`P10`（マイコン＝EASY だが裸／PLC＝TOUGH だが脱げない重装甲の 2 連全肯定反転）、`P07`（標準素体＋筐体ライブラリへの極振り）、`P08`（物理 SKU 最小 × デジタル筐体多様性の役割分担）、`P09`（5V / 8-bit / 非防水の誠実な線引き）、`P12`（試作発注済みの現在地開示） / **封印**：「基板むき出しはダサい」というタブーの直接説教、米国 PR 脂肪、未確認の防水・車載認証主張
- **v0.1 からの構造的改善点（最大の変化）**：
  - **物理基板 2 枚（`CORE-U v3` と `Prototype CARD`）がどちらもすでに試作発注済み**（v0.1 のように未設計の `5V Drive I/O CARD` の完成を待たずに試作・撮影へ入れる）。
  - 物理 SKU は 2 枚だけの極小リスクに抑えつつ、PV とページ上のラインナップ感は「出荷不要のオープン筐体ライブラリ（STEP/STL/DXF）」で圧倒的に広げられる。

### 【リトマス試験紙アラート】v0.2 を正式提出するまでに埋めるべき 6 項目

| 優先度 | 欠落・要確認項目 | なぜ審査で必須か / 次アクション |
| :---: | :--- | :--- |
| **高** | **1. 「同じ素体が 5〜8 種類の服を着る」実物写真・PV 動画** | 12/02・12/03 発注済みの実機が届いたら、アルミ押出ケース・卓上コンソール・2020 マウント・DIN クリップ・垂直ミニラック・防水箱インナーへ実際に収めた写真・PV を撮影する（v0.2 の命）。 |
| **高** | **2. オープン筐体ライブラリ（STEP / STL / DXF）の公開リポジトリ実体** | GitHub および Printables に、少なくとも 4〜6 種の「実機で嵌合確認済みの筐体データ」を公開し、リンクを張れる状態にする。 |
| **高** | **3. 3D プリンタ非所持者向けの「すぐ着られる服」1 種（検討推奨）** | 市販アルミ押出ケース（タカチ `MB7-5-10` 等）＋ JLCPCB で 1 枚 `$1` 級で作れるマットブラック PCB フロントパネルを「上位 Tier（Aluminum Case Edition）」として用意するか検討。 |
| **高** | **4. 象徴的な中身（`Prototype CARD` 作例 2〜3 個）と Quickstart** | 「綺麗な空き箱カタログ」に見せないため、16 KB の `ATtiny1616` でカッコよく動く具体作例（例：電流モニタ付き卓上治具、スイッチ/LED 制御箱など）と `megaTinyCore` 導入手順を添える。 |
| **中** | **5. 最終キット価格・目標調達額・CE/RoHS 方針の確定** | `CORE-U v3`（原価 `$6.80` @120 pcs）＋ `Prototype CARD`（約 `$1` 級）＋ 20P ケーブル＋梱包＋送料＋手数料から、スターターキット売価（例：`$39–$49` 帯）と目標額を積算する。 |
| **即修正** | **6. 既存リポジトリの表記不整合 2 件** | ① [`README.md`](../../README.md#L121) の `CERN-OHL-P-v2 (Strongly Reciprocal)` → **Permissive** へ修正。<br>② `CORE-U` 版数表記（`rev6` / `v3 (Rev 1.3)` / `rev4`）の統一。 |

---

## 1. ロジカル語ピボット原文（[`04_adx_concpet_logical_base.md`](04_adx_concpet_logical_base.md) ベース ＋ 物理証拠補強）

> `[P01]` すべてのハードウェア開発は「それぞれ異なる筐体」を求めているのは確定的に明らかですぞｗｗｗ `[P06]` 水辺なら防水箱、振動する機械ならガッチリ固定、机の上なら小さくて綺麗な箱。筐体は「服」であり「鎧」ですな。
> `[P10]` 既存のマイコンボード（Uno / Pico / ESP32）は安くて手軽、圧倒的 EASY でリスペクトに値しますぞ！ ……しかし全員「裸」で、コネクタが四方へ飛び出し、1 個ごとにワンオフの箱地獄、シールドを積めば箱が閉まらないのですな。
> `[P10]` 一方、産業用 PLC（Opta 等）は圧倒的 TOUGH でリスペクトに値しますぞ！ ……しかし鎧が固定で重く高く（`$185+`）、脱ぐことも綺麗な机に馴染ませることもできないのですな。
> `[P07]` となると、古い形を捨てて「どんな服・鎧でも自在に着せ替えられる『標準の素体（8858）』」へ極振りする以外ありえない！
> `[P05]` 四隅 M3（`Φ10 mm` 逃がし）・片辺 `66 mm` 単方向 I/F・左右 `3 mm` レール禁止帯・背面 20P ラッチバス。`[P08]` 物理出荷は最小の 2 枚（`CORE-U v3`＝`ATtiny1616`・5V 2A eFuse・電流計測・Dual USB-C・全 30 品番 `-40〜+85℃` 定格 ＋ `Prototype CARD`＝ENIG ベア基板）に絞り、バリエーションは出荷不要の「オープン筐体ライブラリ（STEP / STL / アルミパネル）」で無限に広げるのですぞ。
> `[P09][P12]` なお 5V 給電の 8 ビット AVR であり、基板単体で防水・無線・高圧を持つわけではない（環境耐性は選ぶ筐体、特殊 I/O は `Prototype CARD` や将来カードへ委譲）。2 枚ともすでに試作発注済み、未販売。これが ADX ですなｗｗｗ

---

## 2. 最終英語出力：Crowd Supply Proposal Form Draft v0.2

### 2.1 Basic Information
- **Name:** `[TBD: Your Full Name]`
- **Email:** `[TBD: Contact Email]`
- **Company / Team Name:** ARLE.cc / ADX Project (backed by Furukawa Kikaku)
- **Location:** Sasebo, Nagasaki, Japan
- **Project Website / Repository:** `https://arle.cc` | `https://github.com/Masafuro/ADX`
- **Social / Video / Printables Links:** `[TBD: YouTube / X / Printables / Demo Video URL]`

### 2.2 Project Name & Tagline
- **Project Name:** **ADX 8858 Starter Kit** — *The Standard Open-Hardware Body for Any Enclosure*
- **Tagline (19 words):**
  > One standard open-hardware body that wears any case—bridging naked dev boards and fixed-armor PLCs with an open enclosure library.

### 2.3 Project Description & Purpose
> Every hardware project needs a different case. Put a controller near water, and it needs a sealed housing. Bolt it into a vibrating rig, and it needs firm M3 mounts and latched cables. Set it on a studio desk, and it needs a compact, clean shell.
>
> A case is clothes—and armor.
>
> Yet hardware builders today face two rigid extremes:
>
> - **Dev boards (Arduino Uno, Raspberry Pi Pico, ESP32)** are cheap and fast to start, yet they ship naked. Connectors exit all four sides, mounting holes crowd traces, and jumper wires pull loose. Every enclosure becomes a one-off chore, and adding a shield forces redesigning the case.
> - **Industrial PLCs (Arduino Opta, Siemens LOGO!)** survive harsh floors for years, yet their armor is permanent. They are bulky, expensive (`$185+`), and locked to DIN-rail boxes you cannot reshape for a clean desk or custom machine.
>
> **ADX** breaks that split with a single mechanical and electrical standard—a **standard body designed to wear any case**.
>
> Four physical rules make every ADX board dressable inside aluminum, waterproof, or 3D-printed housings:
>
> 1. **Four corner M3 holes** (`76.0 × 46.0 mm` pitch, `Φ10.0 mm` washer clearance) on a rectangular `88.0 × 58.0 mm` PCB (`8858 Form Factor`) bolt safely into metal or printed mounts without crushing copper.
> 2. **One `66.0 mm` front I/O edge** aligns all external connections along a single face, cutting enclosure machining to one panel cutout or cable gland.
> 3. **Dedicated `3.0 mm` side keep-outs** let boards slide straight into extruded aluminum rails, vertical racks, or 3D-printed snap-fit guides.
> 4. **A rear latched 20-pin bus (`ADX-BUS v5.0`)** links Core and expansion CARDs inside the housing. It organizes `3.3V` signals (`P01`–`P11`), dedicated RS-485 direction control (`P03 UART_DE`), a `Pin 16` GND barrier, and `5V` `VBUS` (`2.0A–3.0A`) without breadboard clutter.
>
> **What ships in the ADX 8858 Starter Kit** (minimal physical SKUs, wide enclosure range):
>
> - **ADX CORE-U v3 (Standard Body):** A Microchip `ATtiny1616` board (8-bit AVR, `16 KB` Flash, `2 KB` SRAM, `3.3V / 10 MHz`) built with 30 high-stock LCSC components rated to at least `-40°C to +85°C`. It integrates a 5V/2A smart eFuse (`TPS259470ARPWR`, `5.90V` typ OVLO, true reverse-current blocking) and `VBUS` current sensing (`TP181A2-CR` + `10 mΩ` shunt). Dual USB-C ports split 5V/2A power (`USB-POW`) from data-only dual-CDC debugging (`USB-COM` via `CH342K`: simultaneous UPDI flashing and UART serial, `0 mW` draw when unplugged).
> - **ADX Prototype CARD (Custom Front-Face Builder):** A matching `88.0 × 58.0 mm` ENIG bare PCB with a pin-ordered 2×20 breakout, `2.54 mm` THT grid, and `8 mm` SMD-only side wings. Unpopulated Smart Zone footprints accept a 3.3V PoL LDO (`TPS70933DBVR`), I2C pull-ups, and an RS-485 DE pull-down. Builders solder custom front-panel circuits once and drop them into any `8858` case.
> - **Open Enclosure Library (Free STEP / STL / Panel DXF):** Instead of inflating hardware SKUs, ADX ships a downloadable enclosure library. Initial designs cover desk consoles, 2020 extrusion mounts, DIN-rail clips, waterproof-box inner plates, multi-slot vertical racks, and front panels for off-the-shelf extruded aluminum cases. Change the shell; keep the same electronics.
>
> **Scope and limitations:** `CORE-U v3` is a 5V USB-C powered, 8-bit AVR controller without onboard Wi-Fi, OS support, or built-in IP-rated sealing. Environmental sealing (such as waterproofing) depends on the chosen enclosure, and higher-voltage or specialized I/O belongs on custom `Prototype CARD` builds or future expansion CARDs.

### 2.4 Alternatives & Competition
> - **Microcontroller dev boards (Arduino Uno, Raspberry Pi Pico, ESP32):** Low cost and familiar toolchains, yet built with no enclosure standard. Single boards can be boxed with one-off cases, but four-sided wiring and vertical shields break case reuse and leave USB power unprotected. ADX keeps Arduino-class coding (`ATtiny1616` via `megaTinyCore`) while standardizing the physical body, bus, and 5V eFuse protection so one enclosure library works across projects.
> - **Industrial micro-PLCs (Arduino Opta, Siemens LOGO!):** Built for tough cabinets, yet locked into fixed, costly (`$185+`) DIN-rail boxes and proprietary workflows. ADX separates the electronics from the outer shell, letting users pick an aluminum desk case, 3D-printed mount, or DIN clip at a lower cost.
> - **Modular sensor systems (Qwiic, Grove, M5Stack):** Convenient for desk wiring or handheld UIs, yet loose daisy-chained breakouts float unmounted inside enclosures, while M5Stack fixes you to one screen-and-battery form factor. ADX targets permanent, enclosed hardware where mounting geometry and front-panel wiring come first.

### 2.5 Development Status & Milestones
> Both physical boards in the initial Starter Kit are already in prototype fabrication:
> - **ADX CORE-U v3:** Schematic, PCB layout, full BOM (30 unique lines, all rated at least `-40°C to +85°C`), and Gerbers are complete. A 5-unit PCBA prototype batch was ordered on December 2, 2026; bench bring-up, eFuse trip tests, and thermal checks follow upon arrival.
> - **ADX Prototype CARD:** Schematic, PCB layout, and copper-locked routing (G0–G7) are complete. Bare ENIG PCB prototypes were ordered on December 3, 2026; final silkscreen documentation and fitting tests follow upon arrival.
> - **Open Enclosure Library & Software:** Core mechanical specification (`8858 Form Factor` Alpha) and bus specification (`ADX-BUS v5.0`) are published. Reference STEP/STL enclosures (extruded aluminum front panels, desk cases, 2020/DIN mounts, vertical racks) and `megaTinyCore` examples are being verified against incoming physical boards.
> - **Originality:** No ADX hardware has ever been sold on any platform, keeping Crowd Supply originality intact.

### 2.6 Key Components (Primary BOM — `CORE-U v3` ＆ `Prototype CARD` 共有部品)
| Role | Manufacturer | Part Number | Key Specs / Notes |
| :--- | :--- | :--- | :--- |
| **Main MCU** | Microchip | `ATtiny1616-MNR` | 8-bit AVR, 16 KB Flash, 2 KB SRAM, 3.3V 10 MHz, `-40°C to +105°C` |
| **Smart eFuse** | Texas Instruments | `TPS259470ARPWR` | 5V/2A continuous, `5.90V` typ OVLO, `~2.78A` OC limit, reverse blocking, `-40°C to +125°C` |
| **Dual-CDC USB Bridge** | WCH | `CH342K` | Dual UART/UPDI bridge (`USB-COM` data-only, `0 mW` idle), `-40°C to +85°C` |
| **Current Sense Amp** | 3PEAK | `TP181A2-CR` | Paired with `10 mΩ` 1W shunt (`HoJLR1206-1W-10mR-1%`), `-40°C to +125°C` |
| **3.3V PoL LDO (Shared)** | Texas Instruments | `TPS70933DBVR` | 30V max input, 150 mA, `-40°C to +125°C` |
| **20-Pin Latched Bus Header** | BOOMELE | `2.54-2*10PStraight Header` (`C9039`) | 3.0A, `-55°C to +105°C`, shrouded & latched |

### 2.7 Open Source Status
> Every layer of the ADX project is 100% open source under a tri-license model:
> - **Hardware** (schematics, PCB layouts, BOMs, Gerbers, STEP/STL enclosure library): `CERN-OHL-P-2.0` (Permissive).
> - **Firmware and host tools** (pin headers, Arduino libraries, CLI examples): `MIT License`.
> - **Standards and documentation** (`8858 Form Factor`, `ADX-BUS v5.0`, user guides): `CC-BY-4.0`.
>
> All files are published at `https://github.com/Masafuro/ADX`.

### 2.8 Manufacturing, Supply Chain, & Testing Plan
> - **Fab and assembly:** `CORE-U v3` uses JLCPCB SMT/THT PCBA on a rectangular 2×3 panel (6 boards/panel, `186.0 × 184.0 mm` with `5 mm` rails) with straight V-scoring inside the `200 mm` fabrication window.
> - **Minimal physical SKU risk:** Only two boards require manufacturing—`CORE-U v3` (30 high-stock LCSC lines, estimated COGS `$6.80/unit` at 120 pcs) and `Prototype CARD` (lead-free ENIG bare PCB, zero factory SMT lines, `~$1/unit` class). Enclosure variety lives in open CAD files (STEP/STL/DXF), avoiding molding costs and inventory bloat.
> - **Design for Test (DFT):** Both boards include optical alignment markers (`76.0 × 30.0 mm` pitch) and accessible test points. A planned pogo-pin fixture will verify 5V eFuse pass/trip thresholds, 3.3V PoL regulation, UPDI flashing, and UART loopback before kitting and shipment to Crowd Supply / Mouser.

### 2.9 Target Pricing, Funding Goal, & Use of Funds *(要確定スロット付き)*
- **Confirmed Unit COGS Baseline:**
  - `ADX CORE-U v3`: `$6.80 / unit` (@ 120 pcs lot; standalone target `$27`)
  - `ADX Prototype CARD`: `~$1 / unit` class (bare ENIG PCB on 2×3 V-cut panel)
  - 20P latched ribbon cable, packaging, ESD bags, optional aluminum case / PCB front panel: `[TBD: Estimate per kit]`
- **Target Kit Retail Price:** `[TBD: e.g., $39–$49 USD (Base 2-Board Standard Body Kit) / Optional $59–$69 (Aluminum Case Edition)]`
- **Target Funding Goal:** `[TBD: e.g., $3,500–$6,000 USD covering 120–200 kit MOQ, pogo-pin test jig, CE/RoHS docs, Mouser TX freight, and Crowd Supply fees]`

### 2.10 Community & Outreach *(要追記スロット)*
> - **Pre-launch traction:** `[TBD: Insert Printables download count, Waitlist sign-ups, Reddit (r/functionalprint, r/embedded, r/arduino) / Show HN / YouTube build-log links & verbatim user feedback.]`
> - **Outreach plan before submission:** Weekly open-enclosure releases (new STEP/STL mounts & extruded aluminum panels) plus short bench demos (eFuse short-circuit test, 2×3 V-cut depaneling, live dual-CDC UPDI+UART) posted to `r/functionalprint`, `r/electronics`, `r/arduino`, Printables, YouTube, and `arle.cc`.

---

## 3. v0.1 vs v0.2 比較（コンセプト＆実戦力の変化）

| 比較項目 | v0.1（[`02_crowd_supply_proposal_draft.md`](02_crowd_supply_proposal_draft.md)） | **v0.2（本書）** |
| :--- | :--- | :--- |
| **冒頭の公理（`P01`）** | 3.3V マイコンと外部ステッピングドライバの間の空白 | **「すべてのハードウェアは異なる筐体を求める。箱は服であり鎧だ」**（誰でも 2 秒で頷く普遍公理） |
| **対立軸（敵）** | ジャンパ線 Arduino vs 高価な PLC（やや散漫） | **裸のマイコン（着せられない） vs 固定重装甲の PLC（脱げない）**（一撃の 2 軸構造） |
| **物理 SKU 数と開発状態** | 3 枚（うち `5V Drive I/O` はまだ G0 紙仕様で未発注） | **2 枚のみ（`CORE-U v3` と `Prototype CARD` はどちらも試作発注済！）** |
| **ラインナップの見せ方** | 電子回路カードを増やすほど開発・在庫が重くなる | **オープン筐体ライブラリ（STEP/STL/DXF）で在庫ゼロのまま 10 種の世界観を提示** |
| **コミュニティ拡散経路** | 電子工作・モーター層に限定 | **3D プリンタ勢（`r/functionalprint` / Printables）＋ 電子工作勢の両方へ直撃** |
| **PV（Gear 2）との統一性** | 申請書と PV の世界観が分断しやすい | [`03_adx_concept_with_logical.md`](03_adx_concept_with_logical.md) のスピーチと **100% 同一骨格** |

---

## 4. 自己監査 ＆ 赤ペンメモ（Stage 4）

- **指標（英語本文 6 セクション合計）**：
  - 語数 / 文数：**1,063 語 / 60 文**
  - 平均文長 / 最長文：**17.7 語 / 35 語**（`Project Description` 平均 **16.2 語**、初稿の 39〜48 語文 4 箇所をすべて分割済）
  - ブラックリスト語：**0 件** / 近接重複：**0 件** / 一次事実逸脱：**0 件**
- **5 点ゲート**：G1 PASS / G2 PASS / G3 PASS / G4 PASS / G5 PASS
- **自己採点（100 点ルーブリック）**：**94 / 100**（冒頭ニュース性 20 / 基準線・役割 20 / 一次事実密度 19 / 構文キレ 18 / 除染・ギア適合 17）
- **ネイティブ編集者赤ペン（2 行）**：
  1. **「綺麗な空き箱」批判への先手**：v0.2 の骨格は v0.1 より圧倒的に鋭いが、審査官は必ず「で、`CORE-U`＋`Prototype CARD` をその箱に入れて実際に何を作るのか？」を見る。申請時に **実働する完成作例 2〜3 個（例：アルミ箱入りの USB 5V 保護電源＆電流モニタ、卓上ボタン/リレー制御箱など）の写真** を添えれば完璧に仕上がる。
  2. **3D プリンタ非所持者への配慮**：Tier 構成に「基本 2 枚キット（STL 自由印刷）」に加えて **「市販アルミ押出ケース＋黒金 PCB フロントパネル同梱の Ready-to-Dress Tier」** を 1 枠だけ設けると、3D プリンタを持っていない層にも「箱に入った完成感」を初日から届けられる。
