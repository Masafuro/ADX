<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX ハードウェア・ラインナップ計画書 (Hardware Lineup & Roadmap)

- **文書バージョン**: `v1.3`（`v1_3slot` 3 段筐体試作・`CORE-CX5_v2` 見送り・`CORE-R1` 検討状況反映）
- **最終更新**: 2026-12-28
- **ステータス**: 現行ロードマップ（Wave 1 実機検証・`8858 v0.2` 筐体基盤整備フェーズ）
- **関連規格（SSOT）**:
  - 外形・機構: [8858 Form Factor 仕様書 (`v0.2`)](../docs/ja/8858_formfactor.md)
  - 共通拡張バス: [`ADX-BUS-SPEC-v5.0`](../docs/spec/ADX_PINOUT.md)
  - シルク・タイポグラフィ: [PCB タイポグラフィルール (`v1.0`)](../docs/ja/pcb_typography_rules.md)
  - 命名・グレード分類: [ハードウェア命名規則・グレード分類基準](../docs/ja/hardware_naming_rules.md)

---

## 1. ラインナップ設計の基本哲学（SKU 爆発の防止と *How to survive?*）

`ADX CORE-U v3` の実機 Bring-Up と `ADX Prototype CARD` の試作発注を終え、再現性の高い基板設計フローが確立した現在、最大のリスクは「作れないこと」ではなく **「作れるから作る」ことによる SKU・保守・ソフトウェア・在庫の爆発** である。

本計画では、以下の **4 つの原則** によりラインナップを厳格に統制する：

1. **「カタログの穴埋め（インフラ横並び）」をしない**
   - Power 各種・通信各種・I/O 各種を最初から横に並べず、**最小枚数で完結した体験と検証** を優先する。
2. **「箱に閉じて現場で運用できる実益」を軸にする（`Build, Mount, and Run Your Board Anywhere.`）**
   - `Open Board. Open Enclosure. Open Control.` の 3 本柱を、まず実機 `CORE-U v3` と `Prototype CARD` の最小セットで徹底的に実証する。
3. **既存強豪エコシステムと正面衝突せず、「構造的に勝てる土俵」だけを選ぶ**
   - **VLA / 30Hz 連続ロボット操縦** → Jetson / PC 直結の領分（ADX は戦わない）
   - **安価な Wi-Fi 単体ガジェット** → ESP32 / WLED の領分
   - **小型画面・内蔵電池ガジェット** → M5Stack の領分
   - **ADX が圧勝する土俵** → **「OS 不要・24/7 常時稼働・5V 10W パワー＆保護・有線/端子台・`8858` 筐体適合・蓋を閉じたままの Open Control（CLI / MCP / Field Bridge）」**
4. **「`Prototype CARD` 実戦検証 → 要望確認 → 公式 SKU 昇格」のゲート制**
   - 次期実用カードは、机上の予測で量産設計せず、実戦・市場の反応で需要が証明された棚から 1 枚ずつ昇格させる。

---

## 2. ハードウェア・ラインナップ全体地図（Wave 1 〜 Wave 3）

### Wave 1：初陣・確定 2 枚体制（現在実行中）
**テーマ：「`Build, Mount, and Run Your Board Anywhere.` — まず最小 2 枚で物理保護・観測・Open Control を実証する」**

| # | 製品名 | 役割 | ステータス | 仕様・公式ハブ |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **`ADX CORE-U v3`** *(現行実機)* | **旗艦コア**：ATtiny1616 / 3 Mode 運用 / `5V 2A (10W)` eFuse / オンボード `VBUS・IBUS` 計測 / 独立 Dual Type-C（`CH342K`：`CH0` UPDI ＋ `CH1` UART 物理分離） | **5pcs PCBA 受領済・Exp 01〜07 ＆ MCP v2 PASS 済** (`8858 v0.1-alpha`) | [CORE-U v3 ハブ](CORE-U/v3/README.md) / [USER_GUIDE.md](CORE-U/v3/USER_GUIDE.md) / [price.md](CORE-U/v3/price.md) |
| **2** | **`ADX Prototype CARD`** | **汎用試作・治具（白紙）**：`8858` ENIG ベア PCB / Smart Zone (DNP) / THT+SMD ユニバーサル / 2.54・5.08mm 兼用 I/O Edge | **Bare PCB 発注済** (`2026-12-03`, `8858 v0.1-alpha`) | [concept.md](SANDBOX/ADX/Prototype_CARD/concept.md) / [USER_GUIDE.md](SANDBOX/ADX/Prototype_CARD/USER_GUIDE.md) |

### 共通リファレンス基盤 ＆ 次期ハードウェア改訂（`8858 Form Factor v0.2`）

| 項目 | 役割 | ステータス | リンク |
| :--- | :--- | :--- | :--- |
| **`ADX Reference CARD v1` & 標準筐体** | `8858 v0.2`（角 `R=4.0`・Right-Angle `C221002`・4 段階タイポグラフィ）の EasyEDA Pro マスターテンプレートおよび `build123d` スロットイン標準筐体（`96 × 90 × H24 mm`）。 | **DRC `0/0` PASS・筐体 Phase 1 干渉ゼロ完了** | [テンプレート計画・実績](CARD/Reference/v1/plan.md) / [標準筐体構想書](CARD/Reference/v1/enclosure/concept.md) |
| **`ADX 8858 v0.2` 3 段原理試作筐体 (`v1_3slot`)** | `94.8 × 69.9 × 81.0 mm`（3 辺 `100 mm` 以下）・`25 mm` ピッチ・M3 スナップフィット＆圧入ナットボス統合試作。 | **STL 出力完了・実機 3D プリント造形開始** (`2026-12-28`) | [設計まとめ](SANDBOX/Enclosure/v1_3slot/design_summary.md) |
| **`ADX CORE-U v4`** | `CORE-U v3` の電気設計をそのまま継承し、`8858 v0.2` 筐体・Right-Angle IDC・前面 USB-C 基準・新シルク規約へ移行する次期リビジョン。 | **仕様確定・CAD 移行中** | [コンセプト](CORE-U/v4/concept.md) / [設計仕様書](CORE-U/v4/spec_proposal.md) |
| **`ADX Prototype CARD v1`** | `8858 v0.2` 純ユニバーサル試作カード（Smart Zone 全廃・上下 2 列 `1×20P` 直結・`r=5` で `14 mm` 端子台回避・SMD 翼 `260 パッド`・ENIG ベア PCB）。 | **DRC `0/0` PASS・ガーバー検証済** | [コンセプト・検証](CARD/Prototype/v1/concept.md) / [Gerber](CARD/Prototype/v1/data/Gerber_ADX_Prototype_CARD_v1.zip) |

### 次の有力候補（G0 凍結待ち・実戦需要確認枠）

Wave 1 の 2 枚体制を軸に実機デモ・発信を回しつつ、次の専用拡張カード筆頭候補として以下を検討中。

| 候補製品名 | 役割・解く課題 | ステータス | 仕様・構想書 |
| :--- | :--- | :--- | :--- |
| **`ADX 5V Drive I/O CARD`**<br>*(型番案：`ADX CARD-DIO5V`)* | **3.3V マイコンの「5V 駆動力の壁」を超える汎用 `4ch 出力 × 4ch 入力` 5V I/O カード**：市販ステッピングドライバ（`TB6600` / `DM542T` / `CL57T` 等のフォトカプラ入力）や 5V リレー・SSR・エンコーダを電源隔離・片側端子台で確実に駆動。 | **コンセプト v0.3 ＆ 仕様案策定済（G0 凍結待ち）** | [concept.md](CARD/5V_Drive_I_O/concept.md) / [spec_proposal.md](CARD/5V_Drive_I_O/spec_proposal.md) |

---

### Wave 2：用途別の拡張パック棚（Backlog — 今は設計しない）
Wave 1 の実機デモ・発信・現場からの反力（Measure）を踏まえ、最も要望が集中した棚から 1 枚ずつ昇格させる。

| 棚カテゴリ | 候補 CARD | 解く課題・進出領域 | 昇格の前提条件 |
| :--- | :--- | :--- | :--- |
| **Field / Comm 棚** | `MULTI-COM CARD` (RS-485 / RS-232C / CAN)<br>`Isolated RS-485 CARD` (DMX / Modbus) | 現場プロトコル変換器・AI フィールドデバッグ・設備連携 | Wave 1 ユーザーからの現場バス連携要望、または CF 展開フェーズ突入 |
| **Power 棚** | `DC 12V/24V ISO Power CARD`<br>`AAA 2S Power CARD` | 制御盤 24V 直結給電（Mode 1 展開）、乾電池超低消費電力自律稼働 | Power 単体ではなく「繋ぐ出口 CARD / 案件」とセットで需要が顕在化した時点 |
| **Industrial I/O 棚** | `DC 24V I/O CARD` / `Relay CARD` | 設備接点入出力・大型負荷制御（CF / 工場・PLC 代替領域） | 24V 電源系および現場設置ユースケースの確立後 |
| **Motion 棚** | `NEMA Motor Driver CARD` | オープンソース自動機・大型機構制御 | 外部ドライバ連携（`5V Drive I/O CARD`）で不足する領域が明確化した時点 |
| **Base / Mech 棚** | `ADX BASE`（2〜4 スロット・バックプレーン） | 複数 CARD の同時連結・ラックマウント化 | 実用 CARD が 2 枚以上揃い、同時装着ニーズが発生した時点 |

---

### Wave 3：上位グレード（`PRO`） ＆ 次世代 Core 展開
Wave 1 / Wave 2 で蓄積した **CARD 資産・`8858` 筐体・ソフトウェア・コミュニティをそのまま継承** し、上位層へ展開する。

- **`PRO Grade` 展開**：USB レス・スプリング端子台統一・全 BOM 定格試験保証を満たす業務用上位機（例：`ADX CORE-A PRO`、`ADX CARD-* PRO`）。
- **次世代 / 異種 `CORE` 展開**：複数 UART・HTTPS/TLS・高速演算が必要になった領域向けの 32-bit `CORE` や、`8858` 準拠の小型 Linux キャリア展開（※ADX コア要件として、蓋を開けずに復旧・保護できる独立デバッグ経路・電源保護の設計思想を継承）。

---

## 3. Wave 2 → 開発着手への昇格ゲート基準（SKU 爆発防止ルール）

新しい基板を正式設計へ上げる前に、以下 **4 条件のうち最低 3 つ** を満たすことをルールとする：

1. **実機検証済み**：`CORE-U v3` ＋ `Prototype CARD` 上で手組み試作または実戦検証し、「毎回組むのが面倒／専用 PCB 化する明確な必然性」を確認済みであること。
2. **棲み分けの明文化**：Arduino / ESP32 / M5Stack / Jetson / 市販専用機に対して「なぜ ADX で作るのか」を 1 文で説明できること。
3. **ソフトウェア・UX の完結**：ハード単体で終わらず、箱出しで動かせる公式ファームウェア／CLI・MCP／作例がセットで想定できていること。
4. **Wave 1 の足を引っ張らない**：既存アクティブ SKU の検証・FW・ドキュメント・発信リソースを圧迫しないタイミングであること。

---

## 4. 検討・見送り（鍛造）ログ

| 検討候補 | 検討日 | 判定 | 主な理由（学び） | 記録 |
| :--- | :---: | :---: | :--- | :--- |
| **`ADX Andon CARD`**<br>(W5500 有線 LAN 信号灯) | 2026-12-09 | **アーカイブ**<br>（Wave 1 見直し） | 有線 LAN＋2 段 LED の専用品より、まず汎用性の高い 5V 駆動（`5V Drive I/O`）や `CORE-U v3` 単体の Open Control（MCP / Field Bridge）検証を優先する方針へ転換。 | [旧仕様案](CARD/archive/Andon/spec_proposal.md) |
| **`Power CARD` 先行**<br>(`AAA 2S` / `DC 24V-48V ISO`) | 2026-12-03 | **Wave 2 へ保留** | `CORE-U` に既に 5V 10W 電源があるため、裏方電源だけ増やしても「出口（体験）」が増えず、CB（電池）と PF（高圧）で市場が分裂するため。 | — |
| **`MULTI-COM CARD`**<br>(RS-485 / 232C / CAN) | 2026-12-03 | **Wave 2 へ保留** | 技術的相性は極めて良いが、まず汎用 I/O や実機発信の反応を見てから昇格させるため Wave 2 の筆頭候補として温存。 | — |
| **`SO-101` サーボ CARD**<br>(LeRobot / `STS3215`) | 2026-12-03 | **Wave 1 見送り<br>（参考調査保全）** | 調査の結果、SO-101 の本丸（ACT / SmolVLA / $\pi_0$ の 30Hz 連続軌道制御）は **Jetson / PC 直結の方が圧倒的に強く**、`ATtiny1616` × MCP を挟む優位性が薄いことが判明。MCP の本丸が「リアルタイム操縦」ではなく「計測・診断・現場制御」である確証を得た。 | [調査レポート](CARD/archive/SO101/so101_ecosystem_research_report.md) / [旧仕様案](CARD/archive/SO101/spec_proposal.md) |
| **`CORE-CX5_v2`**<br>(CH32X035 低コスト試作) | 2026-12-21 | **発注見送り<br>（Wave 1 集中）** | G9 凍結まで到達したが、小ロット見積もりで `ENIG + Economic` の方が `OSP` より安い逆転が判明。弾数を分散させず `CORE-U` への集中を優先（`原価と魂のパラドックス`）。 | [rev2 メモ](archive/CORE-CX5/rev2/memo.md) / [カフェ記録](../memo/99_Cafe/2026-12-21_dawn_coffee_imbalances_enig_and_ghosts.md) |
| **`CORE-R1`**<br>(Renesas `RA4M1` / `RA2E1` 検討) | 2026-12-26 | **保留寄り<br>（設計着手前）** | `RA4M1` 在庫（JLCPCB `C1340737`）は確認できたが、原価・価格競争力（UNO R4 `$20` の壁）および `3.3V` バスとの整合面から当面は構想メモで保留。 | [構想メモ](CORE-R1/concept.md) / [検討まとめ](CORE-R1/memo/core_r1_discussion_summary.md) |

---

## 5. 別ライン（ADX エコシステム外）

- **`VERSO-2`**（[VERSO-2/concept.md](VERSO-2/concept.md)）：`RP2354A` 搭載・2 端子絶縁 Android OTG スマートマルチメーター。Phase 1 ソフトウェア疎通 PASS 済、実基板到着待ちのため現在は ADX 本体ラインとは独立して保留中。
