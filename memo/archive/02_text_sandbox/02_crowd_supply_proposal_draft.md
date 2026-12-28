# テスト 02：Crowd Supply 申請書（`crowdsupply.com/submit`）下書き v0.1

- **対象パッケージ**：**ADX 8858 Starter Kit**（`ADX CORE-U v3` ＋ `ADX 5V Drive I/O CARD` ＋ `ADX Prototype CARD`）
- **参照した一次ソース（すべてリポジトリ内実在文書のみ）**：
  - [`hardware/CORE-U/v3/price.md`](../../hardware/CORE-U/v3/price.md) / [`ADX_CORE_U_v3_bom.csv`](../../hardware/CORE-U/v3/manufacturing/ADX_CORE_U_v3_bom.csv) / [`USER_GUIDE.md`](../../hardware/SANDBOX/ADX/CORE-U_v3/8_UX/USER_GUIDE.md)
  - [`hardware/CARD/5V_Drive_I_O/concept.md`](../../hardware/CARD/5V_Drive_I_O/concept.md) / [`spec_proposal.md`](../../hardware/CARD/5V_Drive_I_O/spec_proposal.md)
  - [`hardware/SANDBOX/ADX/Prototype_CARD/concept.md`](../../hardware/SANDBOX/ADX/Prototype_CARD/concept.md) / [`hardware/CARD/Prototype/data/development_plan.md`](../../hardware/CARD/Prototype/data/development_plan.md)
  - [`hardware/LINEUP.md`](../../hardware/LINEUP.md) / [`memo/PLAN/CORE_U_CROWD_SUPPLY_GTM_PLAN_20261124.md`](../PLAN/CORE_U_CROWD_SUPPLY_GTM_PLAN_20261124.md) / [`LICENSES/CERN-OHL-P-2.0.txt`](../../LICENSES/CERN-OHL-P-2.0.txt)
- **適用マニュアル**：[`memo/01_logical_english_manual/MANUAL.md`](../01_logical_english_manual/MANUAL.md)

---

## 0. 判定 ＆ リトマス試験紙（申請前に埋めるべき不足データ一覧）

- **サブタイプ / 出力ギア**：`T2`（開発者向け複数ボード・役割分担プラットフォーム）＋ `T1`（明確な物理トレードオフ） / **`Gear 3（Engineer / README）` × `Gear 1（Logical-Press）` ハイブリッド**（Crowd Supply / Mouser 技術審査官向け Proposal 仕様）
- **使用パターン / 封印パターン**：`P01`, `P06`, `P07`, `P08`, `P09`, `P10`, `P12` / **封印**：米国 PR 脂肪（`ecosystem`, `seamless`, `revolutionary`, `solution`, `robust`, `without compromise` 等）および未確認スペック・原価・実測値の推測補完
- **確認済み一次事実（要点）**：
  - 共通規格：`8858 Form Factor`（`88.0 × 58.0 mm`、2×3 V カット面付け `186.0 × 184.0 mm`、M3 穴 `76.0 × 46.0 mm`＋`Φ10.0 mm` 逃がし、片辺 `66.0 mm` I/O Edge）＋ `ADX-BUS v5.0`（ラッチ付 2×10 IDC `C9039`、3.3V 信号 11 本、底面 `VBUS 4.5–5.5V / 2–3A`、`Pin 16 GND` 防壁、`UPDI/SWD` 除外）
  - `CORE-U v3`：`ATtiny1616-MNR`（`16 KB` Flash / `2 KB` SRAM / `3.3V 10 MHz`）、`TPS259470ARPWR`（5V 2A eFuse / OVLO typ `5.90V` / 逆流阻止）、`TP181A2-CR`＋`10 mΩ` シャント電流計測、`CH342K` 分離 Dual USB-C（`USB-POW` 5V/2A ＋ `USB-COM` データ専用 0 mW idle、UPDI＋UART 同時動作）。全 30 BOM 品番が最低 `-40°C〜+85°C` 定格。単体原価想定 `$6.80` @120 pcs / 想定価格 `$27`。**5 枚 PCBA 発注済（2026-12-02）**
  - `5V Drive I/O CARD`：`SN74ACT125` 級 ±24 mA 4ch 出力（`TB6600/DM542T` フォトカプラを 5.0V で `~10.9 mA` / 4.5V で `~9.3 mA` 駆動、`47 kΩ` フェイルセーフ PD）× `SN74LVC2G17`×2 5.5V トレラント 4ch 入力（非同期割込で E-STOP / リミット SW 対応）× `3.81 mm` 6P×2 分離端子台 × PTC 保護 `5V_OUT`（300–500 mA）× 状態 LED 8 個。I2C 温存・RS-485 共存切離し可。**仕様案 v0.1 策定済（2026-12-09）・G0 凍結→`rev1` PCBA 着手前**
  - `Prototype CARD`：ENIG ベア PCB（工場 SMT BOM 0 件、参考 BOM 付）、2×20P ブレイクアウト、2.54 mm THT グリッド、左右 8 mm SMD 翼、Smart Zone（`TPS70933DBVR` 3.3V LDO / I2C PU / P03 PD 未実装土地）。原価約 `$1` 級。**Bare PCB 発注済（2026-12-03）**
  - ライセンス：Tri-License（Hardware `CERN-OHL-P-2.0` Permissive / Firmware `MIT` / Docs `CC-BY-4.0`）、全ハード未販売（Crowd Supply Originality 無傷）

### 【リトマス試験紙アラート】Crowd Supply 正式提出前に確定・補完すべき 7 項目

| 優先度 | 欠落・要確認項目 | なぜ審査で必須か / 次アクション |
| :---: | :--- | :--- |
| **高** | **1. 実機 Bring-Up の写真・動作動画（Working Prototype 証拠）** | `CORE-U v3`（12/02 発注）と `Prototype CARD`（12/03 発注）の到着後、eFuse 短絡遮断・同時 UPDI+UART・アルミ／3D 筐体収容の実測写真・動画を撮影する。 |
| **高** | **2. `5V Drive I/O CARD` の `rev1` 実機化 ＆ 実測データ** | 現状 G0 仕様案（v0.1）。5 項目のトレードオフを凍結して `rev1` 5 枚 PCBA を発注し、`TB6600`/`DM542T` 接続時の実測フォトカプラ電流・最高パルス周波数（波形写真）を押さえる。 |
| **高** | **3. キット全体の BOM 原価・想定売価・目標調達額の積算** | `5V Drive I/O CARD` の PCBA 原価、20P ラッチ付リボンケーブル、化粧箱・梱包、Mouser テキサス倉庫輸送費、CE/RoHS 証跡費用を積み上げてキット価格（例：`$49–$69` 帯か）と目標額を確定する。 |
| **高** | **4. コミュニティ実績（"Who knows about the project?"）** | Reddit / Show HN / YouTube / `Giscus` の生のコメント URL、Waitlist 登録数、Hackaday 等の外部露出（GTM 計画の「50 打席」で蓄積する一次証拠）。 |
| **中** | **5. 公開ファームウェア・Quickstart の実リンク** | `megaTinyCore` 用 `ADX_CORE_U.h`、`TB6600` 1 軸駆動＋E-STOP のサンプルスケッチ、USB-COM シリアル CLI のリポジトリ URL。 |
| **中** | **6. 法令・認証方針（CE / RoHS / FCC / EAR99）** | 10 MHz 非無線・5V 給電だが、Mouser 流通時の CE 適合（評価キット扱い可否／EMC 事前試験予算）と RoHS 証跡（JLCPCB 無鉛仕上げ）を確認しておく。 |
| **即修正** | **7. リポジトリ内の表記不整合 2 件（審査官に突っ込まれる前に修正推奨）** | ① [`README.md`](../../README.md#L121) に `CERN-OHL-P-v2 (Strongly Reciprocal)` とあるが、実際の [`LICENSES/CERN-OHL-P-2.0.txt`](../../LICENSES/CERN-OHL-P-2.0.txt#L1) は **Permissive**（Strongly Reciprocal は `CERN-OHL-S`）。<br>② `CORE-U` の版数表記がファイル間で揺れている（`README.md` は `rev6`、`LINEUP.md`/`price.md`/`USER_GUIDE.md` は `v3 (Rev 1.3)`、`GTM Plan` は `rev4`）。外部公開前に統一必須。 |

---

## 1. ロジカル語ピボット原文（構造抽出）

> `[P01]` 開発ボードを筐体に入れて現場のモーターやセンサーへ繋いだ瞬間、壊れるのはコードではなく「物理インターフェースと 5V 駆動力」なのは確定的に明らかですなｗｗｗ
> `[P10]` Arduino も市販の箱型モータードライバ（`TB6600`/`DM542T`）も最高にリスペクトに値しますぞ！ ……しかし！ `[P06]` その 2 つを繋ごうとした瞬間、何が起きますかな？ 裸の Arduino は四方から配線が飛び出し、M3 ネジはパターンを噛み、3.3V マイコンはドライバのフォトカプラ（5V・7–16 mA）を満足に駆動できず脱調、さらに USB 電源短絡で PC まで巻き添えですな。一方、産業用 PLC や Arduino Opta は高価で大きく閉鎖的ですぞ。
> `[P07]` となると、高圧パワー段をマイコン基板へ無理に詰め込むのではなく、「市販ドライバの相棒として、筐体収容・電源保護・5V 強ドライブに極振りしたオープン規格キット」を作る以外ありえない！
> `[P08]` 役割分担は明確な 3 枚構成ですぞ。①`CORE-U v3`（`ATtiny1616`・5V 2A eFuse `TPS259470`・電流計測・電源/通信分離 Dual USB-C でシリアル監視しながら UPDI 書込）、②`5V Drive I/O CARD`（`SN74ACT125` ±24 mA 4ch 出力×`SN74LVC2G17` 5.5V トレラント 4ch 入力×片側 `3.81 mm` 端子台・I2C/RS-485 温存）、③`Prototype CARD`（ENIG ベア基板＋定番 LDO/PU 土地）。すべて `88.0 × 58.0 mm`（`8858`）とラッチ付 20P バス（`v5.0`）で統一ですな。
> `[P09][P12]` なお 8 ビット AVR（16 KB / 2 KB）であり、Linux 機でも高圧電源内蔵でも多軸 CNC 専用機でもない。現在 `CORE-U v3` と `Prototype CARD` は試作発注済、`5V Drive I/O CARD` は G0 仕様確定→`rev1` 着手前、未販売（Originality 100% 無傷）。実機検証とコミュニティ蓄積を経て量産へ進むのが ADX 8858 Starter Kit ですなｗｗｗ

---

## 2. 最終英語出力：Crowd Supply Proposal Form Draft（提出用ドラフト）

> `[TBD: ...]` は Stage 0 で検出した未確定項目。確定次第差し替えること。

### 2.1 Basic Information
- **Name:** `[TBD: Your Full Name]`
- **Email:** `[TBD: Contact Email]`
- **Company / Team Name:** ARLE.cc / ADX Project (backed by Furukawa Kikaku)
- **Location:** Sasebo, Nagasaki, Japan
- **Project Website / Repository:** `https://arle.cc` | `https://github.com/Masafuro/ADX`
- **Social / Video Links:** `[TBD: YouTube channel URL / X handle / Demo video URL]`

### 2.2 Project Name & Tagline
- **Project Name:** **ADX 8858 Starter Kit** (`CORE-U v3` + `5V Drive I/O CARD` + `Prototype CARD`)
- **Tagline (20 words):**
  > Enclosure-native open hardware for 5V field control—bridging Arduino-class sketches and external stepper drivers without jumper wires or an industrial PLC.

### 2.3 Project Description & Purpose
> Arduino boards excel on a breadboard. Commodity external stepper drivers—such as the TB6600 and DM542T—already handle high-voltage motor power cheaply with aluminum heatsinks and opto-isolated inputs. Between those two worlds sits a persistent hardware gap.
>
> Move a typical dev board into an enclosure to run a stepper motor, relay bank, or sensor rig, and four failures hit immediately:
>
> 1. **Mechanical mismatch:** Mounting holes crowd copper traces, and cables exit from all four sides.
> 2. **Fragile wiring:** Pin headers and jumper wires loosen under vibration or accidental pulls.
> 3. **The 3.3V drive wall:** Modern 3.3V MCUs and hobby level shifters cannot reliably supply the 5V, 7–16 mA required by optocoupler inputs, causing missed steps.
> 4. **Power and debug hazards:** Sharing one USB port for power and serial risks dragging down a host PC on a wiring fault. It also forces disconnecting serial monitors during flashing.
>
> The **ADX 8858 Starter Kit** fixes these failures at the physical and electrical layer. It combines an open mechanical standard (`8858 Form Factor`), a latched 20-pin bus (`ADX-BUS v5.0`), and three purpose-built boards:
>
> - **ADX CORE-U v3 (Core Controller):** An `88.0 × 58.0 mm` Microchip `ATtiny1616` board with a 5V/2A smart eFuse (`TPS259470ARPWR`, `5.9V` typ OVLO, true reverse-current blocking) and `VBUS` current sensing (`TP181A2-CR` + `10 mΩ` shunt). Dual USB-C ports split 5V/2A power (`USB-POW`) from data-only dual-CDC debugging (`USB-COM` via `CH342K`). Engineers can flash over UPDI (`CH0`) while keeping UART serial (`CH1`) open, with `0 mW` draw when `USB-COM` is unplugged.
> - **ADX 5V Drive I/O CARD (Field Interface):** A 4-output, 4-input 5V interface card using an `SN74ACT125`-class `±24 mA` push-pull output stage. It drives `TB6600`/`DM542T` optocouplers at `~10.9 mA` (`5.0V`) or `~9.3 mA` (`4.5V`) with `47 kΩ` reset-safe pull-downs. Four `5.5V`-tolerant Schmitt-trigger inputs (`SN74LVC2G17` ×2) feed async interrupts for E-STOP and limit switches, paired with PTC-protected `5V_OUT` (`300–500 mA`), eight buffered status LEDs, and separated `3.81 mm` 6P front terminal blocks.
> - **ADX Prototype CARD (Custom Expansion):** An ENIG bare PCB matching the `88.0 × 58.0 mm` footprint and 20-pin bus. It provides a pin-ordered 2×20 breakout, a `2.54 mm` THT grid, and `8 mm` SMD-only side wings. Unpopulated Smart Zone footprints accept a 3.3V PoL LDO (`TPS70933DBVR`), I2C pull-ups, and an RS-485 DE pull-down.
>
> All three boards share four corner M3 holes (`76.0 × 46.0 mm` pitch, `Φ10.0 mm` washer clearance) and `3.0 mm` card-guide keep-outs for vertical racks or 3D-printed cases. Field I/O exits along one `66.0 mm` front edge. High-voltage motor power stays on the external driver where it belongs; ADX handles logic, protection, 5V drive, and enclosure mechanics.
>
> **Scope and limitations:** `ADX CORE-U v3` is an 8-bit AVR controller (`16 KB` Flash, `2 KB` SRAM, `3.3V / 10 MHz`) without onboard Wi-Fi, OS support, or high-voltage power stages. It targets deterministic, continuous 5V control nodes—not Linux compute or multi-axis CNC interpolation.

### 2.4 Alternatives & Competition
> - **Hobby dev boards + jumper wires (Arduino Uno, ESP32 DevKit, generic level shifters):** Cheap on a desk, yet cables face four directions and M3 washers hit traces. Auto-direction shifters (such as `TXS0108E`/`TXB0108`) also lack current drive for optocouplers. ADX keeps Arduino-class simplicity (`ATtiny1616` via `megaTinyCore`) while adding standardized enclosure mounting, latched bus interconnects, eFuse protection, and `±24 mA` 5V drive.
> - **Industrial micro-PLCs (Arduino Opta, Siemens LOGO!):** Proven for DIN-rail cabinets, yet bulky and expensive (`$185+` per unit), often tied to heavy PLC toolchains. ADX offers an open, programmable `88.0 × 58.0 mm` modular kit at a lower cost while pairing directly with commodity external stepper drivers.
> - **All-in-one Wi-Fi or handheld modules (M5Stack, ESP32 boards):** Well suited to wireless gadgets and battery UIs, not wired terminal-block control with 5V optocoupler drive and separated power/debug USB ports. ADX leaves wireless UI tasks to those platforms and focuses on wired, enclosure-mounted control.

### 2.5 Development Status & Milestones
> - **ADX CORE-U v3:** Schematic, PCB layout, full BOM (30 unique lines, high-stock LCSC parts), and manufacturing files are complete. A 5-unit PCBA prototype batch was ordered on December 2, 2026; bench bring-up and thermal/eFuse tests are next.
> - **ADX Prototype CARD:** Schematic, PCB layout, and copper-locked routing (G0–G7) are complete. Bare ENIG PCB prototypes were ordered on December 3, 2026; final silkscreen/UX docs and bench bring-up follow on arrival.
> - **ADX 5V Drive I/O CARD:** Concept (v0.3) and specification proposal (v0.1) were completed on December 9, 2026. Five G0 trade-offs (buffer IC stock, pluggable vs. spring `3.81 mm` terminals, RC filter value) are queued for freeze ahead of a 5-unit `rev1` PCBA order and live testing with `TB6600`/`DM542T` drivers.
> - **Software & Originality:** No hardware has ever been sold on any platform, preserving Crowd Supply originality. Firmware examples (`megaTinyCore` pin headers, hardware-timer step generation, and serial CLI over `USB-COM`) are in progress alongside hardware bring-up.

### 2.6 Key Components (Primary BOM)
| Role | Manufacturer | Part Number | Key Specs / Notes |
| :--- | :--- | :--- | :--- |
| **Main MCU (`CORE-U v3`)** | Microchip | `ATtiny1616-MNR` | 8-bit AVR, 16 KB Flash, 2 KB SRAM, 3.3V 10 MHz, `-40°C to +105°C` |
| **Smart eFuse (`CORE-U v3`)** | Texas Instruments | `TPS259470ARPWR` | 5V/2A continuous, `5.90V` typ OVLO, `~2.78A` OC limit, true reverse blocking, `-40°C to +125°C` |
| **Dual-CDC USB Bridge (`CORE-U v3`)** | WCH | `CH342K` | Dual UART/UPDI bridge (`USB-COM` data-only, `0 mW` idle), `-40°C to +85°C` |
| **Current Sense Amp (`CORE-U v3`)** | 3PEAK | `TP181A2-CR` | Paired with `10 mΩ` 1W shunt (`HoJLR1206-1W-10mR-1%`) for `VBUS` telemetry, `-40°C to +125°C` |
| **3.3V PoL LDO (Shared)** | Texas Instruments | `TPS70933DBVR` | 30V max input, 150 mA, `-40°C to +125°C` (shared across `CORE-U` & CARDs) |
| **5V Output / Input Buffers (`5V Drive I/O CARD`, target)** | Texas Instruments *(G1 stock check pending)* | `SN74ACT125` + `SN74LVC2G17` (×2) | `±24 mA` 5V push-pull output + `5.5V`-tolerant non-inverting Schmitt input |

### 2.7 Open Source Status
> The entire ADX Starter Kit is 100% open source under a tri-license model:
> - **Hardware** (schematics, PCB layouts, BOMs, Gerbers, 3D enclosure STLs): `CERN-OHL-P-2.0` (Permissive).
> - **Firmware and host software** (pin definitions, Arduino libraries, CLI/examples): `MIT License`.
> - **Specifications and documentation** (`8858 Form Factor`, `ADX-BUS v5.0`, user guides): `CC-BY-4.0`.
>
> All design files and specifications are maintained publicly at `https://github.com/Masafuro/ADX`.

### 2.8 Manufacturing, Supply Chain, & Testing Plan
> - **Fab and assembly:** Initial production runs will use JLCPCB SMT/THT PCBA. Boards panelize in a rectangular 2×3 array (6 boards/panel, `186.0 × 184.0 mm` with `5 mm` rails) using straight V-scoring inside the `200 mm` fabrication window.
> - **Supply-chain resilience:** Every component on `CORE-U v3` (30 lines) comes from verified high-stock LCSC/manufacturer parts rated for at least `-40°C to +85°C` (core silicon and power ICs rated to `+105°C`/`+125°C`). `Prototype CARD` ships as a lead-free ENIG bare PCB (zero factory SMT lines) with a separate reference BOM for optional hand soldering.
> - **Design for Test (DFT):** All boards include optical alignment markers (`76.0 × 30.0 mm` pitch) and accessible test points. A planned pogo-pin test fixture will verify 5V eFuse trip/pass thresholds, 3.3V PoL rails, UPDI flashing, UART loopback, and 5V Drive I/O channel loads before kitting and shipment to Crowd Supply / Mouser.

### 2.9 Target Pricing, Funding Goal, & Use of Funds *(要確定スロット付き)*
- **Confirmed Baseline Costs:**
  - `ADX CORE-U v3`: Estimated COGS `$6.80 / unit` (@ 120 pcs lot); standalone target retail `$27`.
  - `ADX Prototype CARD`: Estimated bare ENIG PCB cost `~$1 / unit` class (on 2×3 V-cut panel).
  - `ADX 5V Drive I/O CARD`: `[TBD: Confirm rev1 BOM + THT terminal block PCBA cost @ 120 pcs lot]`
  - Accessories & Packaging (20P latched ribbon cable, box, ESD bags, label): `[TBD: Estimate per kit]`
- **Target Kit Retail Price:** `[TBD: Target range ~$49–$69 USD for 3-board Starter Kit + 20P cable + 3D enclosure STLs]`
- **Target Funding Goal:** `[TBD: e.g., $4,000–$8,000 USD covering 120–200 kit MOQ, pogo-pin test jig, CE/RoHS compliance documentation, Mouser TX freight, and Crowd Supply fees]`

### 2.10 Community & Outreach ("Who knows about the project? What do they think?") *(要追記スロット)*
> - **Current pre-launch traction:** `[TBD: Insert waitlist count, Reddit / Show HN / YouTube / Giscus link & verbatim user feedback excerpts collected during the pre-launch "Not for Sale" build-log campaign.]`
> - **Planned outreach before submission:** Weekly engineering build logs and short bench demos (eFuse short-circuit test, 2×3 V-cut depaneling, live `TB6600` optocoupler drive waveforms, aluminum/3D-printed enclosure comparisons) posted to `r/embedded`, `r/electronics`, `r/arduino`, YouTube, and `arle.cc`, with all engineering feedback rolled into `rev2` and FAQ prior to Crowd Supply launch.

---

## 3. 自己監査 ＆ 赤ペンメモ（Stage 4）

- **指標（英語本文 6 セクション合計）**：
  - 語数 / 文数：**1,003 語 / 57 文**
  - 平均文長 / 最長文：**17.6 語 / 35 語**（初稿の 40〜75 語文をすべて分割済）
  - ブラックリスト語：**0 件**（初稿で 1 件残った `companion` を `separate` へ除染済）
  - 近接重複：**0 件**（`External` / `external` 隣接重複を `Field` へ修正済）
  - 一次事実逸脱：**0 件**（未確定の原価・売価・コミュニティ実績・`5V Drive I/O CARD` 実測値はすべて `[TBD]` へ分離済）
- **5 点ゲート**：G1 PASS / G2 PASS / G3 PASS / G4 PASS / G5 PASS
- **自己採点（100 点ルーブリック）**：**92 / 100**（冒頭ニュース性 19 / 基準線・役割 20 / 一次事実密度 19 / 構文キレ 17 / 除染・ギア適合 17）
- **ネイティブ編集者赤ペン（2 行）**：
  1. **申請タイミングの現実ライン**：現在のドラフトは技術骨格としてそのまま通る密度だが、Crowd Supply は「全ボードの実機（Working Prototype）写真・動画」と「初期コミュニティ反応（Waitlist や Reddit/HN 議論）」を重く見るため、**`CORE-U v3` の Bring-Up＋`5V Drive I/O CARD rev1` の `TB6600` 実測波形＋`[TBD]` 欄 3 点**が埋まった瞬間に正式提出へ切り替えるのが最も通過率が高い。
  2. **アルミ筐体・パーソナルギア感の橋渡し**：申請書本文は審査官向けに意図的にドライな工学文体へ徹したが、公開キャンペーンページ／PV（[`memo/merketing/pvについて.md`](../merketing/pvについて.md) の方針）へ展開する段階では、同じ骨格のまま Gear 4（LP）や Gear 2（PV ナレーション）へギア変換し、「設備保守」ではなく「机上の試作がそのまま愛機・本物の機械になる佇まい」へ情景を振ると綺麗に繋がる。
