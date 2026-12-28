# テスト 01：既存 `README.md` 監査 ＆ 再生成（`Gear 3: Engineer / README`）

- **対象ファイル**：[`README.md`](../../README.md)（Hero 冒頭 L18–21 ＋ Section 1 Overview L38–50、情報ソースは `README.md` 全体 L1–123）
- **適用マニュアル**：[`memo/01_logical_english_manual/MANUAL.md`](../01_logical_english_manual/MANUAL.md)（既存英文の添削・再生成ショートカット）

---

## 事前診断：既存英文（Before）の病変 3 点

1. **PR 脂肪・ポエム語・近接重複の混入（Gear 3 では信用低下要因）**
   - `open-hardware modular ecosystem`、`incredible, creative way to bring ideas to life`、`grounded philosophy`、`accessible, open-hardware companion`、`natural, safe, and robust` など抽象的な宣伝語が多い。
   - 冒頭 3 文の中で **`engineered` が 2 回（L19, L21）**、**`real` 系が 3 回（`real world`, `real enclosures`, `real-world`）** 近接重複している。
2. **硬派な一次事実の「下部埋蔵」（クレーン案件）**
   - Overview の 1〜3 でせっかく物理課題（M3 ネジ干渉・4 方向配線・ジャンパ線抜け）を挙げているのに、肝心の物理仕様（`88.0 × 58.0 mm`、`Φ10.0 mm` ワッシャ逃がし、片辺 `66.0 mm` 集約、ラッチ付き 2×10 IDC、`VBUS 2–3A`、`Pin 16 GND` 防壁、`ATtiny1616 16KB/2KB`、`CERN-OHL-P-v2`）がすべて Section 2〜4 に埋もれ、冒頭〜Overview 内の具体スペックは `M3` の **1 個だけ**。
3. **未回収の伏線（課題 4）と Non-goals（制約・非対応）の欠如**
   - Overview 項目 4 で *「重いノート PC を脚立の上や床下へ持ち込むのが大変（Maintenance Friction）」* と提起しているが、**`README.md` 内のどこにも解決手段（スマホ書き換え・OTA・スワップ機構等）が書かれていない**。
   - エンジニア読者が最初の 5 秒で確認したい「何には向かないか（8 ビット AVR 16KB/2KB であること、24V/48V や RS-485 は別売/別モジュールの CARD であること）」が冒頭から読み取れない。

---

## 0. 判定 ＆ リトマス試験紙（不足データアラート）

- **サブタイプ / 出力ギア**：`T1`（単一特化型ハード／物理規格）＋ `T2` 補助（Core/CARD 役割分担） / **`Gear 3（Engineer / README）`**
- **使用パターン / 封印パターン**：`P01`, `P06`, `P10`, `P07`, `P08`, `P09`, `P12` / **封印**：米国 PR 脂肪（`ecosystem`, `companion`, `incredible`, `grounded philosophy`, `robust` 等）および根拠のない Maintenance Friction 解決主張
- **確認済み一次事実（`README.md` 内のみから抽出）**：
  - `8858 Form Factor (Official Alpha)`：`88.0 × 58.0 mm` 矩形基板、四隅 M3 穴（`76.0 × 46.0 mm` ピッチ、`Φ10.0 mm` ワッシャ逃がし）、`3.0 mm` カードガイド禁止帯（垂直スライドインラック・3D プリント爪対応）
  - 片辺 I/F（`66.0 mm` 幅）：外部電源・通信を底面の 1 辺のみに集約し、筐体開口を 1 面に限定
  - `ADX 20-Pin Bus (v5.0)`：ラッチ付き 2×10 IDC、3.3V LVCMOS 信号 11 本（`P01`–`P11`、RS-485/LIN 用 `P03 UART_DE` 専用線）、`Pin 16 GND` 防壁＋底面 `VBUS`（`4.5V–5.5V`, `2.0A–3.0A` 連続）、`UPDI`/`SWD` をリボンから除外
  - Flagship Core `CORE-U (rev6)`：`ATtiny1616-MNR`（8-bit AVR, `3.3V / 10 MHz`, `16 KB` Flash, `2 KB` SRAM）、`-40°C〜+85°C` 設計目標、絶縁 Dual-CDC USB（`CH342K`, `0 mW` idle）、Dual USB-C（`USB-POW` 5V/2A ＋ `USB-COM`）、`VBUS` V/I/W テレメトリ
  - 役割分担とライセンス：絶縁 `RS-485/LIN` および `24V/48V` 電源は拡張 `CARD` 側で提供。Tri-License（`CERN-OHL-P-v2` / `MIT` / `CC-BY-4.0`）、開発元 `ARLE.cc`（Furukawa Kikaku, Sasebo, Japan）
- **不足データアラート（追加確認推奨・今回は捏造せず分離）**：
  1. **「4. Maintenance Friction（脚立×ノート PC 問題）」の解決手段が `README.md` 内に未記載**：スマホアプリ・Web Flasher・ツールレス基板交換など、実在する解決策があるなら一次事実として追記が必要（未記載のため今回の After からは意図的に外した）。
  2. **Arduino スケッチの最小ビルド／書き込み手順（Quickstart）が欠落**：`ATtiny1616` 向けに megaTinyCore / PlatformIO / `ADX_<BOARD>.h` をどう導入するのか、再現コマンド 3 行がない。
  3. **「field-ready protections」の定量スペック不足**：ESD 耐圧、絶縁耐圧（kVrms）、逆接・過電流保護の定格が未記載。
  4. **実測ステータスと入手性**：`-40°C〜+85°C` は `target`（設計目標）だが、試作 rev6 の動作検証状況・購入/ビルド可否が不明。

---

## 1. ロジカル語ピボット原文（構造抽出）

> `[P01]` 開発ボードは机の上で動くだけでは不十分、筐体の中で連続稼働して初めて仕事をするのは確定的に明らかですなｗｗｗ
> `[P10]` Arduino やブレッドボード試作は最高にリスペクトに値しますぞ！ ……しかし！ `[P06]` そのまま制御盤や温室や屋外ボックスへ突っ込んだ瞬間、何が起きますかな？ M3 ネジは配線パターンを噛み、ケーブルは四方八方へ飛び出し、ジャンパ線は振動で抜けるのですな。
> `[P07]` となると、高価な独自 PLC へ逃げるのではなく、最初から「筐体に入れること」に極振りした物理規格を作る以外ありえない！
> `[P05]` `88.0 × 58.0 mm` の基板四隅に `Φ10.0 mm` 逃がし付き M3 穴、外部 I/F は底面の片辺 `66.0 mm` だけに集約し、配線はラッチ付き 20 ピン IDC（`3.3V` 信号 11 本＋底面 `5V / 2–3A` 電源、`Pin 16` GND 防壁・`UART_DE` 専用線、`UPDI/SWD` 除外）で固定ですぞ。
> `[P08]` 頭脳は `ATtiny1616` 搭載の `CORE-U`（絶縁 USB・V/I/W 計測）、`24V/48V` 電源や絶縁 `RS-485/LIN` は拡張 `CARD` へ役割分担。`[P09][P12]` なお `16 KB Flash / 2 KB SRAM` の 8 ビット AVR であり、独自 PLC や重処理向けではない（`8858` 規格は Alpha、`-40°C〜+85°C` は設計目標）。これが ADX ですなｗｗｗ

---

## 2. 最終英語出力（Gear 3: Engineer / README — Hero ＋ Section 1 置換案）

```markdown
### *The Working Arduino*

**ADX (Advanced Devices eXtended)** is an open-hardware mechanical and bus standard that moves Arduino-class projects off the breadboard and into permanent enclosures. Developed by [ARLE.cc](https://arle.cc) (backed by Furukawa Kikaku, Sasebo, Japan), the project uses a tri-license: `CERN-OHL-P-v2` (hardware), `MIT` (firmware/software), and `CC-BY-4.0` (docs).

- **Built for:** Continuous 8-bit MCU deployments in control cabinets, greenhouses, lighting fixtures, and custom cases where mounting, cabling, and cutouts break down on typical dev boards.
- **Not built for:** Replacing proprietary industrial PLCs or running workloads beyond an 8-bit MCU. The flagship `CORE-U (rev6)` runs an `ATtiny1616` (`16 KB` Flash, `2 KB` SRAM, `3.3V / 10 MHz`); isolated `RS-485/LIN` and `24V/48V` inputs require add-on CARDs.

---

## 1. Overview: Why Boards Fail Off the Workbench

Breadboards and off-the-shelf Arduino boards work well on a desk. Move them into a field enclosure, and three mechanical problems hit immediately:

1. **Mounting clearance:** Corner holes sit too close to copper traces for M3 screws and lock washers.
2. **Four-sided cabling:** Connectors face every direction, forcing multi-face cutouts.
3. **Fragile wiring:** Pin headers and jumper wires loosen under vibration, temperature swings, or accidental tugs.

ADX solves these failures at the physical layer with two open specifications:

- **8858 Form Factor (`Official Alpha`):** An `88.0 × 58.0 mm` rectangular PCB with four corner M3 holes (`76.0 × 46.0 mm` pitch) and `Φ10.0 mm` washer clearances. Dedicated `3.0 mm` card-guide keep-outs support vertical slide-in racks and 3D-printed snap-fit tabs.
- **Single-edge I/F (`66.0 mm` span):** External power and field wiring exit along one bottom edge, reducing panel machining to a single opening.
- **ADX 20-Pin Bus (`v5.0`):** Core boards and CARDs lock together via a shrouded, latched 2×10 IDC connector. Eleven `3.3V` signal pins (`P01`–`P11`, including a dedicated `P03` `UART_DE` line for RS-485/LIN) sit above a `Pin 16` GND barrier and bottom-row `VBUS` (`4.5V–5.5V`, `2.0A–3.0A` continuous). `UPDI`/`SWD` programming lines stay off the ribbon cable to prevent HV-noise and accidental resets.

### Core vs. CARD Split

| Layer | Role | Current Reference / Status |
| :--- | :--- | :--- |
| **Core Board** | MCU, isolated USB debug (`CH342K`, `0 mW` idle), `VBUS` V/I/W telemetry | `CORE-U (rev6)` — `ATtiny1616-MNR`, `-40°C to +85°C` design target, dual USB-C (`USB-POW` 5V/2A + `USB-COM`) |
| **Modular CARDs** | Field I/O and higher-voltage power isolation | Isolated `RS-485/LIN`, isolated `24V/48V` power, and Reference/Proto CARDs |
```

---

## 3. Before / After 比較

### 指標比較表（対象範囲：Hero ＋ Section 1 本文、表は別集計）

| 指標 | Before（現行 `README.md`） | After（本テスト出力） | 変化・意図 |
| :--- | :---: | :---: | :--- |
| **語数 / 文数** | 208 語 / 10 文 | 301 語 / 17 文（＋表） | Section 2〜4 に埋もれていた物理仕様をクレーンで冒頭へ統合したため増量（※Section 2 と重複する要約を整理すれば全体では短縮可能） |
| **平均文長 / 最長文** | 20.8 語 / 34 語 | **17.7 語 / 27 語** | 1 文あたりを短く切り、スキャン性を向上（初稿で 39 語だった文を 24 語＋14 語へ分割済） |
| **冒頭〜Overview 内の一次数値・具体仕様** | **1 個**（`M3` のみ） | **15 個以上**（寸法・ピッチ・Φ10mm・66mm・2×10 IDC・VBUS・16KB/2KB・-40〜+85°C 等） | 5 秒でエンジニアが「何を物理的に解決する規格か」を判断可能に |
| **Non-goals / 制約の明示** | 1 行（`Not a PLC` のみ） | **冒頭箇条書きで即提示**（8-bit MCU 上限・別売 CARD 前提・Alpha・design target） | Gear 3 必須の期待値コントロールと誠実な境界線 |
| **PR 脂肪・抽象ポエム語** | 6 箇所（`ecosystem`, `incredible`, `grounded philosophy`, `companion`, `natural, safe, and robust`, `tougher`） | **0 件** | Gear 3 のブラックリスト完全除染 |
| **近接単語重複** | 2 箇所（`engineered` ×2、`real` ×3） | **0 件** | 初稿の `standard` ×4・`permanent` ×2 も自己監査で駆除済 |
| **未裏付けの主張** | 1 件（Maintenance Friction 解決の未回収） | **0 件** | 根拠なき約束を削除し、Stage 0 アラートへ分離 |

### 冒頭 30 秒の読後感対比（抜粋）

- **Before**：
  > *A tougher, enclosure-native board engineered to run your Arduino sketches reliably in the real world. ADX is an open-hardware modular ecosystem... Prototyping on a workbench with a breadboard is an incredible, creative way to bring ideas to life... ADX solves these hurdles with a grounded philosophy: "The Working Arduino."*
  - 読者の反応：「コンセプトはわかったけど、結局どの MCU で、何が物理的に違って、どこまでできるボードなの？」と下にスクロールを強いられる。
- **After**：
  > *ADX (Advanced Devices eXtended) is an open-hardware mechanical and bus standard that moves Arduino-class projects off the breadboard and into permanent enclosures... Built for: Continuous 8-bit MCU deployments... Not built for: Replacing proprietary industrial PLCs or running workloads beyond an 8-bit MCU. The flagship `CORE-U (rev6)` runs an `ATtiny1616` (`16 KB` Flash, `2 KB` SRAM, `3.3V / 10 MHz`); isolated `RS-485/LIN` and `24V/48V` inputs require add-on CARDs.*
  - 読者の反応：最初の 5 秒で「なるほど、ATtiny1616 クラスの 8 ビット常設ノード向けに、基板外形と 20 ピンバスを筐体前提で切り直したオープンハード規格か」と一発で腹落ちする。

---

## 4. 自己監査 ＆ 赤ペンメモ（Stage 4）

- **5 点ゲート**：G1（事実純度）PASS / G2（完全脱色）PASS / G3（除染ゼロ）PASS / G4（構文衛生・初稿 39 語文と `standard` 重複をリライト修正済）PASS / G5（サブタイプ適合）PASS
- **自己採点（100 点ルーブリック）**：**91 / 100**（冒頭ニュース性 19 / 基準線・役割 19 / 一次事実密度 18 / 構文キレ 17 / 除染・ギア適合 18）
- **ネイティブ編集者赤ペン（2 行）**：
  1. **Section 2 との情報重複の整理**：今回は Hero ＋ Section 1 単体で完結させたため 301 語になったが、実際に `README.md` 全体へ適用するなら、Section 1 の 3 箇条書き（8858 / Single-edge / 20-Pin Bus）をさらに 1 行ずつへ圧縮し、詳細数値は直下の Section 2 へリンクさせると README 全体の重複が減って一段と引き締まる。
  2. **追加取材で跳ねる 1 点データ**：もし Android Flasher やツールレス基板交換など「課題 4（脚立×ノート PC 問題）」の実在解決策、および Arduino IDE / PlatformIO での最小ビルド手順（3 行コマンド）を補完できれば、GitHub / Show HN のエンジニア読者がそのまま試せる完成形になる。
