<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX ハードウェア・ラインナップ計画書 (Hardware Lineup & Roadmap)

- **文書バージョン**: `v1.0`（`CORE-U v3`・`Prototype CARD` 発注完了後 / 1st ONE 決定版）
- **作成日**: 2026-12-03
- **ステータス**: 現行ロードマップ（Wave 1 実行中）
- **関連規格（SSOT）**:
  - 外形・機構: [8858 Form Factor 仕様書](../docs/ja/8858_formfactor.md)
  - 共通拡張バス: [`ADX-BUS-SPEC-v5.0`](../docs/spec/ADX_PINOUT.md)
  - 命名・グレード分類: [ハードウェア命名規則・グレード分類基準](../docs/ja/hardware_naming_rules.md)
  - 開発プロセス: ANDON 開発（G0〜G9） / [PBP v3.0](pbp/README.md)

---

## 1. ラインナップ設計の基本哲学（SKU 爆発の防止と *How to survive?*）

`ADX CORE-U v3` と `ADX Prototype CARD` の試作発注を終え、ANDON 開発（G0〜G9）という再現性の高い基板設計エンジンが確立した現在、最大のリスクは「作れないこと」ではなく **「作れるから作る」ことによる SKU・保守・ソフトウェア・在庫の爆発** である。

本計画では、以下の **4 つの原則** によりラインナップを厳格に統制する：

1. **「カタログの穴埋め（インフラ横並び）」をしない**
   - Power 各種・通信各種・I/O 各種を最初から横に並べず、**最小枚数（Wave 1 ＝ 3 SKU）で完結した体験と採算** を成立させる。
2. **「完成品としての即効価値」を 1st ONE に宿し、エコシステムへの入口（トロイの木馬）にする**
   - 無名の新規格を「白紙のボード」だけで売るのではなく、**箱出し 60 秒で元が取れる実用完成品（プリフラッシュ済みセット）** を先頭に立てる。
3. **既存強豪エコシステムと正面衝突せず、「構造的に勝てる土俵」だけを選ぶ**
   - **VLA / 30Hz 連続ロボット操縦** → Jetson / PC 直結の領分（ADX は戦わない）
   - **安価な Wi-Fi 単体ガジェット** → ESP32 / WLED の領分
   - **小型画面・内蔵電池ガジェット** → M5Stack の領分
   - **ADX が圧勝する土俵** → **「OS 不要・24/7 落ちない・5V 10W パワー＆保護・有線/端子台・`8858` 筐体適合・AI 閉ループ開発＆DevOps 連携（MCP / CLI）」**
4. **「`Prototype CARD` 実戦検証 → 要望確認 → 公式 SKU 昇格」のゲート制**
   - Wave 2 以降の専門カードは、机上の予測で量産設計せず、実戦・コミュニティの反応で需要が証明された棚から 1 枚ずつ昇格させる。

---

## 2. ハードウェア・ラインナップ全体地図（Wave 1 〜 Wave 3）

### Wave 1：初陣・最小 3 枚体制（現在実行中）
**テーマ：「AI 時代のタフな物理脊髄 × 60 秒で動く有線 LAN 物理アンドン」**

| # | 製品名 | 役割 | ステータス | 仕様書 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **`ADX CORE-U v3`** | **旗艦コア（脊髄）**：ATtiny1616 / 3 Mode 耐環境 (`-40〜+85℃`) / 5V 2A (10W) eFuse / 電流監視 / 独立 Dual Type-C（PC 保護・UPDI 強制復旧） | **5pcs PCBA 発注済** (`2026-12-02`) | [price.md](CORE-U/v3/price.md) / [USER_GUIDE.md](SANDBOX/ADX/CORE-U_v3/8_UX/USER_GUIDE.md) |
| **2** | **`ADX Prototype CARD`** | **汎用試作・治具（白紙）**：ENIG ベア PCB / Smart Zone (DNP) / THT+SMD ユニバーサル / 2.54・5.08mm 兼用 I/O Edge | **Bare PCB 発注済** (`2026-12-03`) | [concept.md](SANDBOX/ADX/Prototype_CARD/concept.md) |
| **3** | **`ADX Andon CARD`** *(1st ONE)* | **最初の実用カード（顔）**：`W5500` 有線 LAN (RJ45) ＋ **2 段フルカラー区画 LED** ＋ PWM ブザー ＋ **5.08 mm `2P×2` 分離端子台**（外部応答/非常停止スイッチ入力 2P ＋ 絶縁 BMC デジタル出力 2P）。縦置き時上から `LED1, LED2, SPACE, 2P×2, RJ45`。`CORE-U` の USB-C 5V 1 本完結。 | **仕様案 v0.4 策定済**（G0 検討へ） | [spec_proposal.md](CARD/Andon/spec_proposal.md) |

- **Wave 1 看板パッケージ構想（`ADX Andon Starter Kit`）**：
  - `CORE-U v3`（**ANDON / MCP 標準ファーム書き込み済み出荷**）＋ `Andon CARD` ＋ `Prototype CARD` ＋ 20P ラッチ付リボンケーブル（＋ 3D プリント光柱 STL）。
  - 3〜6 万円の市販 LAN 積層信号灯（パトライト `LR5-LAN` / `NHP` 等）に対し、**1 万円以下（\$55〜\$65 帯）・USB-C 5V 完結・プログラマブル・人の応答スイッチ＆BMC デジタル出力付き** として直接刺す。

---

### Wave 2：用途別の拡張パック棚（Backlog — 今は設計しない）
Wave 1 の実機立ち上げ・発信・コミュニティ反応を踏まえ、最も要望が集中した棚から 1 枚ずつ ANDON 開発ラインへ昇格させる。

| 棚カテゴリ | 候補 CARD | 解く課題・進出領域 | 昇格の前提条件 |
| :--- | :--- | :--- | :--- |
| **Field / Comm 棚** | `MULTI-COM CARD` (RS-485 / RS-232C / CAN)<br>`Isolated RS-485 CARD` (DMX / Modbus / MR32) | 現場プロトコル変換器・AI フィールドデバッグ・設備連携 | Wave 1 ユーザーからの現場バス連携要望、または CF 展開フェーズ突入 |
| **Power 棚** | `DC 12V/24V ISO Power CARD`<br>`AAA 2S Power CARD` | 制御盤 24V 直結給電（Mode 1 展開）、乾電池超低消費電力自律稼働 | Power 単体ではなく「繋ぐ出口 CARD / 案件」とセットで需要が顕在化した時点 |
| **Industrial I/O 棚** | `DC 24V I/O CARD` / `Relay CARD` | 設備接点入出力・大型負荷制御（CF / PLC 代替領域） | 24V 電源系および現場設置ユースケースの確立後 |
| **Motion 棚** | `NEMA Motor Driver CARD` | オープンソース自動機・大型機構制御 | 高電圧電源・放熱・機構まで含む次期プロジェクト体制の確保後 |
| **Base / Mech 棚** | `ADX BASE`（2〜4 スロット・バックプレーン） | 複数 CARD の同時連結・ラックマウント化 | 実用 CARD が 2 枚以上揃い、同時装着ニーズが発生した時点 |

---

### Wave 3：上位グレード（`PRO`） ＆ 次世代 Core 展開
Wave 1 / Wave 2 で蓄積した **CARD 資産・`8858` 筐体・ソフトウェア・コミュニティを 100% そのまま継承** し、上位層へ展開する。

- **`PRO Grade` 展開**：USB レス・スプリング端子台統一・全 BOM 定格試験保証を満たす業務用上位機（例：`ADX CORE-A PRO`、`ADX CARD-* PRO`）。
- **次世代 / 異種 `CORE` 展開**：複数 UART・HTTPS/TLS・高速演算が必要になった領域向けの 32-bit `CORE` や、`8858` 準拠の小型 Linux（CM0 / Pi Zero 等）キャリア展開。

---

## 3. Wave 2 → 開発着手への昇格ゲート基準（SKU 爆発防止ルール）

新しい基板を ANDON G0 へ上げる前に、以下 **4 条件のうち最低 3 つ** を満たすことをルールとする：

1. **実機検証済み**：`CORE-U v3` ＋ `Prototype CARD` 上で手組み試作または実戦検証し、「毎回組むのが面倒／専用 PCB 化する明確な必然性」を確認済みであること。
2. **棲み分けの明文化**：Arduino / ESP32 / M5Stack / Jetson / 市販専用機に対して「なぜ ADX で作るのか」を 1 文で説明できること。
3. **ソフトウェア・UX の完結**：ハード単体で終わらず、箱出しで動かせる公式ファームウェア／CLI・MCP／作例がセットで想定できていること。
4. **Wave 1 の足を引っ張らない**：既存アクティブ SKU の Bring-Up・FW・ドキュメント・発信リソースを圧迫しないタイミングであること。

---

## 4. 検討・見送り（鍛造）ログ

| 検討候補 | 検討日 | 判定 | 主な理由（学び） | 記録 |
| :--- | :---: | :---: | :--- | :--- |
| **`Power CARD` 先行**<br>(`AAA 2S` / `DC 24V-48V ISO`) | 2026-12-03 | **Wave 2 へ保留** | `CORE-U` に既に 5V 10W 電源があるため、裏方電源だけ増やしても「出口（体験）」が増えず、CB（電池）と PF（高圧）で市場が分裂するため。 | — |
| **`MULTI-COM CARD`**<br>(RS-485 / 232C / CAN) | 2026-12-03 | **Wave 2 へ保留** | 技術的相性は極めて良いが、1st ONE としての哲学・象徴性より「汎用ツール」寄りのため、Wave 2 の筆頭候補として温存。 | — |
| **`SO-101` サーボ CARD**<br>(LeRobot / `STS3215`) | 2026-12-03 | **Wave 1 見送り<br>（参考調査保全）** | 調査の結果、SO-101 の本丸（ACT / SmolVLA / $\pi_0$ の 30Hz 連続軌道制御）は **Jetson / PC 直結の方が圧倒的に強く**、`ATtiny1616` × MCP を挟む優位性が薄いことが判明。MCP の本丸が「リアルタイム操縦」ではなく「計測・診断・DevOps 通知」である確証を得た。 | [調査レポート](CARD/SO101/so101_ecosystem_research_report.md) / [旧仕様案](CARD/SO101/spec_proposal.md) |
