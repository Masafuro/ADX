<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD 開発計画書（ANDON 開発 v0.4 `Full PCBA` 第 1 号）

- **版数**: v1.0（G0 仕様 6 項目確定版・ANDON 応用編 v0.4 準拠）
- **作成日**: 2026-12-03
- **対象プロジェクト**: `hardware/SANDBOX/ADX/Andon_Card/`
- **コンセプト仕様書**: [concept.md](../concept.md)
- **一元凍結台帳**: [freeze_ledger.md](freeze_ledger.md)
- **上位開発フレームワーク（SSOT）**:
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **現場実務規約・ガイド（現行標準継承）**:
  - 現場規約：[hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）
  - 意味的記名規約：[hardware/pbp/pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0）
  - 独立監査プレイブック：[hardware/pbp/pbp_audit_playbook.md](../../../../pbp/pbp_audit_playbook.md)
  - EasyEDA Pro ガイド：[hardware/pbp/pbp_easyeda_guide.md](../../../../pbp/pbp_easyeda_guide.md)
- **共通ツール・ライブラリ資産**:
  - 部品棚管理ツール：[hardware/SANDBOX/ADX/CORE-U/tools/parts_db.py](../../CORE-U/tools/parts_db.py)
  - 共通 `ADX Reducer Pad` ライブラリ：[hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz](../../../../library/reducer_pad/easyeda/adx_reducer_pad.elibz)
  - `NT*` 橋接同期・製造検証：[sync_reducer_pads.mjs](../../../../library/reducer_pad/tools/sync_reducer_pads.mjs) / [verify_reducer_pads.py](../../../../library/reducer_pad/tools/verify_reducer_pads.py)
- **適用プロファイル**: **`Full PCBA`**（2 層 FR4 1.6 mm 1 oz / Top 片面 SMT 主体 ＋ 最小 THT / JLCPCB 5 枚 PCBA 発注レディ）

---

## 1. 本開発計画の目的と検証ゴール

本計画は、[CORE-U_v3](../../CORE-U_v3/plan/freeze_ledger.md) と [Prototype_CARD](../../Prototype_CARD/plan/freeze_ledger.md) の完走で確立した **ANDON 開発 v0.4（G0〜G9）** を、**高速 Ethernet（`100BASE-TX`）・同期整流 Buck 電源・2 段 RGB LED ドライバ・絶縁 BMC 出力** を含む本格的な **`Full PCBA` 実用拡張カード（ADX 1st ONE）** へ途中増築なしで一気通貫適用し、以下 5 点を達成することを目的とする。

1. **ADX 1st ONE 実用カードの完成（JLCPCB PCBA 試作発注レディ）**: `CORE-U v3` と 20P IDC で直結し、`USB-POW` 5V 1 本で「有線 LAN 双方向アンドン ＋ 外部応答 SW ＋ 絶縁 BMC 出力」が即座に動作する高信頼ハードウェアを完成させる。
2. **2 層基板での信号品質・EMC・絶縁・放熱の両立**: 2 層 `FR4-TG155` 上で、`100BASE-TX` 差動ペア・`25 MHz` 水晶・高耐圧同期整流 Buck（`5V→3.3V`）・`BMC_OUT` 絶縁二次側聖域・`8858` 光学マーカー `M1〜M4` を矛盾なく収容する。
3. **ANDON v0.4 `Full PCBA` フルコースの初回無改訂完走**: G1 初期からの `v1.3` 記名規約適用、G3 全パッド幅事前監査（Constraint Region 0）＆ 3-Way BOM ロック、G6（電気開通）/ G7（物理・熱・EMC トータル銅箔＋ハッシュロック）2 段階分離、G8 多角 UX 先行シルク、G9 PCBA 3 点セット独立バイナリ監査を一本レールで完走する。
4. **`CORE-U` 部品棚資産の再利用と部品点数・フィーダ費の最適化**: `C9039`（20P IDC）・`C5246356`（`HVRTB-3433EPX`）・`C20917`（`AO3400A`）・`C178259`（`SMF12A`）および Basic 受動群を抽出し、新規部品も含め `-40〜+85℃` 目標・JLCPCB 潤沢在庫・一次 PDF 完備の閉世界部品棚を構築する。
5. **ハード・FW・メカ（3D 光柱）の境界契約明確化**: PCB 側の光柱固定用 NPTH 穴 × 2、`74HC595` ビット割当、`TP181A2` 断線診断用の LED 電流設計、`SIGROW.SERNUM` MAC 生成など、G10 実機 Bring-Up と標準ファームウェア開発へそのまま繋がる開発者リファレンスまで仕上げる。

---

## 2. 標準プロジェクトディレクトリ構造（ANDON v0.4 G0〜G10 対応）

```text
hardware/SANDBOX/ADX/Andon_Card/
├── concept.md               # [G0] コンセプト仕様書（6項目確定済）
├── plan/                    # [G0〜全工程] development_plan.md / freeze_ledger.md / g0_preflight_report.md / approval.md
├── parts_db/                # [G0] 専用部品棚（parts.sqlite + datasheets/ 原本PDF一式 + review_export.yaml）
├── 1_architecture/          # [G1] 全体契約・3M 親頁マニフェスト・記名規約・NT* マップ・絶縁/EMC規約・approval.md
├── 2_pages/                 # [G2] PBP 回路図（S01_*/..）・独立 Read-Only PDF 監査・バッチ approval.md
├── 3_nets/                  # [G3] 統合 SCH・One Net One Rule・パッド幅事前監査・3-Way BOM・Priority Tier・独立横断監査・approval.md
├── 4_preplace/              # [G4] 8858 禁止帯 8/8・M1〜M4 マーカー・光柱 NPTH 穴・協働 Pre-Place・approval.md
├── 5_route/                 # [G5] 厳密 Net Ranking・小バッチ協働配線（差動/水晶/電源優先）・NT* 同期・approval.md
├── 6_finish/                # [G6] 電気的フィニッシュ（Bottom基準GND・絶縁帯抜・専用ビア・Total DRC 0）・approval.md
├── 7_total_finish/          # [G7] トータル銅箔フィニッシュ（Topベタ・貫通ビア・放熱/EMC・copper_lock_sha256）・approval.md
├── 8_ux_silk/               # [G8] 多角 UX レビュー・縦置き正立両面シルク・USER_GUIDE / DEVELOPER_REFERENCE・approval.md
├── 9_release/               # [G9] 製造出図・verify_reducer_pads・定量ゲート・独立バイナリ/PCBA 監査・approval.md
├── release_jlcpcb/          # [G9 最終成果] JLCPCB PCBA 発注パック（Gerber+BOM+CPL+.epro+発注手順書+SHA256SUMS）
├── 10_bringup/              # [G10 製造後] 受入・通電・LAN/LED/SW/BMC 実測チェックリスト・Bring-Up 記録
├── scripts/                 # ボード固有宣言・作図/検証スクリプト
├── report/                  # 振り返り・感想戦・ANDON 標準化フィードバック
└── outputs/                 # 作業中キャッシュ専用（approval.md からは一切参照しない）
```

---

## 3. Gate 別実行計画（G0 〜 G9 ＋ 製造後 G10）

### Gate 0（G0：`concept.md` / `plan/` / `parts_db/`）：仕様確定・専用部品棚構築・環境プリフライト
- **有限区画**: 確定仕様（[concept.md](../concept.md) §6 の 6 項目）、適用規格（`8858` / `ADX-BUS-SPEC-v5.0`）、閉世界化された専用部品棚（`parts_db/parts.sqlite` ＋ 原本 PDF 一式）、ツール環境。
- **主要タスク**:
  1. [concept.md](../concept.md)（6 項目すべて ★A 確定済）および本計画書・[freeze_ledger.md](freeze_ledger.md) を整備する。
  2. `CORE-U/parts_db/parts.sqlite` から流用可能な既検証部品を抽出する：
     - コネクタ・半導体：`C9039`（20P IDC）、`C5246356`（`HVRTB-3433EPX` RGB LED）、`C20917`（`AO3400A` N-MOS）、`C178259`（`SMF12A` 12V TVS）。
     - 受動 Basic 群：`C14663`（100nF）、`C28323`（1µF）、`C29823`（4.7µF）、`C21190`（1kΩ）、`C4190`（2.2kΩ）、`C25804`（10kΩ）、`C25819`（47kΩ）、`C25803`（100kΩ）、`C17477`（0Ω）等。
  3. 本案件の新規必須部品を選定し、LCSC ライブ在庫・単価・JLCPCB 区分（Basic/Extended）・動作温度（`-40〜+85℃` 目標）・原本メーカー PDF（SHA-256 付）を `Andon_Card/parts_db/parts.sqlite` へ登録する：
     - **Ethernet**: `W5500`（LQFP-48）、`25 MHz` 水晶振動子（±30ppm 以内・負荷容量整合 MLCC 含む）、マグネット内蔵 `RJ45`（幅 `<= 16.0 mm`、Link/Act LED 付き、フットプリント実寸確認）、`49.9 Ω 1%` 終端抵抗、`12.4 kΩ 1%` (`RSET`) 抵抗、`1 nF 2kV` 相当シャーシ分離コンデンサ（必要時）。
     - **ローカル 3.3V PoL Buck**: 高耐圧（$\ge 10\,\text{V}$、`18〜28V` クラス推奨）小型同期整流降圧 IC（`1A+` 出力、`-40〜+85℃` 以上）、対応シールドパワーインダクタ、フィードバック抵抗、入出力 X7R バルク MLCC（`10〜22 µF`）、PHY 分離用フェライトビーズ（`FB`）。
     - **LED 駆動**: `74HC595`（`3.3V` 動作・`-40〜+85℃`・JLCPCB Basic 優先）、LED 電流制限抵抗（`VBUS = 5.5 V` 最悪条件＋`HVRTB-3433EPX` `Vf` 基準で R / G / B 各抵抗値算出）。
     - **ブザー**: `5V` 駆動小型パッシブブザー（圧電または電磁＋フライバック用ショットキー/スイッチングダイオード）。
     - **I/O 端子台 ＆ 保護・絶縁**: `5.08 mm 2P` スプリング端子台（`DB142R-5.08-2P` 相当・外形幅 `<= 11.7 mm`・高さ `~13.5〜14.2 mm`）、フォトMOSリレー（`TLP241A` 級 SOP-4、耐圧 40V+ / `Ron <= 0.2 Ω` / `-40〜+85℃`）、`EXT_SW` 用 ESD/TVS（`3.3V〜5V` 級）、`BMC_OUT` 出力側双方向 TVS（`30〜36V` 級、フォトMOS 耐圧未満）。
  4. `parts_db.py export-review` で全品番の異常・PDF 完全性を検証し、EasyEDA Pro MCP `doctor` 疎通・新規全品番の `import-easyeda` ピン/フットプリント実測・`adx_reducer_pad.elibz` 認識を確認する（Bridge 停止中の場合は `Prototype_CARD` と同様に G1 オフライン設計と並行し G2 前までに全件実測する）。
  5. `plan/g0_preflight_report.md` を作成し、人間ディレクターの承認（`plan/approval.md`）で G0 を凍結する。
- **主な違和感アンドン**: 部品の温度定格不足（`0〜70℃` 混入）、LCSC 在庫枯渇・高額フィーダ乱立、`RJ45` 幅が `16.0 mm` を大きく超過して M3 座面へ干渉、`74HC595` 電源/電流仕様の矛盾、一次 PDF 欠落。
- **出口ゲート（Exit Criteria）**: 専用部品棚全品番登録＆PDF SHA-256 100% 一致・`review_export.yaml` 精査済・`g0_preflight_report.md` 完備 → `plan/approval.md` 凍結。

---

### Gate 1（G1：`1_architecture/`）：全体契約・3M 親頁分割・記名規約・`NT*` ＆ 絶縁/EMC 設計
- **有限区画**: 機能ブロック境界、3M Parent マニフェスト、NetPort 契約、初期段階からの **`v1.3` 意味的記名規約**、`NT*` マップ、2 層 EMC/絶縁ルール、光柱 NPTH 穴幾何契約。
- **主要タスク**:
  1. `pin_count >= 3` の全親部品を 1 頁 1 親で分割し、`parent_pages_manifest.json` を確定する（想定ブロック：`20P IDC`、`3.3V Buck`、`W5500`、`25MHz 水晶(4P時)`、`RJ45`、`74HC595`、`LED1/LED2` 4 個、`LED 駆動 AO3400A` 6 個、`ブザー駆動 AO3400A`、`EXT_SW 2P 保護`、`BMC_OUT フォトMOS` 等。`AO3400A` 6 連など反復頁のテンプレート統一性も設計する）。
  2. 全部品へ最初から **`[<Tag>_]<Prefix><PP><EE>`**（親 `EE=01`、基板共通 `PP=00`：`MH0001..04` / 光柱固定穴 `MH0005..06` / 光学マーカー `FID` 等、`N_` 直近タグを全部品の 20〜35% 以内へ厳選）を採番する。
  3. **`ADX Reducer Pad`（`NT*`, `addIntoBom = false`）マップ** を策定し、`VBUS`（2A 幹線）→ Buck / LED / ブザー各支線、`3V3` 幹線 → `W5500` / `AVDD` / `74HC595` / プルアップ各支線の出口幅衝突を事前に根絶する。
  4. **重要設計契約を明文化** する：
     - `74HC595` ビット割当表（Bit 0–2: `LED1 R/G/B`, Bit 3–5: `LED2 R/G/B`, Bit 6–7: 予備）と `OE#` 電源投入時 RC 遮断定数。
     - `HVRTB-3433EPX` R/G/B 抵抗計算（`VBUS = 5.5 V` 定格安全＋`4.5 V` 輝度確保＋`TP181A2` `40〜50 mA/区画` 断線検知＋黄バランス）。
     - `W5500` SPI 共有プロトコル契約（`W5500_CS_N = HIGH` で `74HC595` 送出→`P03` ラッチ）、`P05 = W5500_RST_N` 直結、`P06/P07` I2C テストパッド温存。
     - `BMC_OUT` 一次側／二次側（フォトMOS 出力側）の絶縁沿面距離・GND ベタ禁止領域（絶縁聖域）、および `RJ45` シャーシ GND 分離ルール。
     - 3D プリント光柱固定用 NPTH 穴（`Φ2.0〜2.2 mm` × 2）の配置基準。
- **主な違和感アンドン**: 親頁数の不自然な肥大（引き算・統合の検討）、`N_` タグ乱発（35% 超過）、記名規約違反、`VBUS`/`3V3` 幹線と細線の未分離、絶縁距離ルール曖昧。
- **出口ゲート**: `1_architecture/architecture_contract.md`・`parent_pages_manifest.json`・`nt_map.json` 完備 → `1_architecture/approval.md` 凍結。

---

### Gate 2（G2：`2_pages/`）：PBP 回路図自律連続生成 ＆ 毎頁独立 PDF 監査 → バッチ検収
- **有限区画**: 1 親部品インスタンス ＝ 1 頁（A4 静止画）。
- **Micro Gate ループ（全頁直列）**:
  1. `2_pages/SXX_*/sheet.json` 生成 → 静的チェッカ（3M Parent・記名正規表現・斜め線/ショート/未分割 T 字 0・`NT*` 向き＆`addIntoBom=false`）`0` エラー。
  2. EasyEDA Pro 単体描画 → DRC 前 `schematic.png` 出力 → `netlist_verify.json` (`errors = 0`)・単独 DRC `0`・`bom.csv`（`NT*` リーク `0`）確認。
  3. **別コンテキスト Read-Only 独立監査 AI** による単頁 PDF 監査（原本メーカー PDF ＆ `ADX-BUS-SPEC-v5.0` × 実出力データ）→ `FAIL = 0` で `Documented`。
  - *(注：`AO3400A` ローサイド駆動などの同一構造反復頁も全頁個別に静的検証・描画・監査を通し、手抜き・コピペ誤配線を 100% 防止する。)*
- **主な違和感アンドン**: 同一頁の 2 周目手直し突入、独立 PDF 監査 `FAIL >= 1`（特に `W5500` ピン番号・Buck FB 分圧式・フォトMOS 極性/電流・`74HC595` `SRCLR#/OE#` 処理の矛盾）、`NT*` BOM 混入。
- **出口ゲート**: 全頁横断閉合 100%・トップブロック図・全頁ダッシュボード提出 → 人間バッチ検収 `2_pages/approval.md` 凍結。

---

### Gate 3（G3：`3_nets/`）：統合・`One Net, One Rule`・全パッド幅事前監査・3-Way BOM・独立横断監査
- **有限区画**: 統合ネットリスト、NetClass ルール（Constraint Region 0）、3-Way PCBA BOM、全パッド出口幅、座標非依存の電気的 Priority Tier。
- **主要タスク**:
  1. 全頁統合プロジェクト（`Sandbox_ADX_Andon_Card_INTEGRATED`）生成・統合 SCH DRC `strictPass = true` 確認。
  2. `One Net, One Rule` NetClass ルール注入（`POWER_2A` `VBUS` 幹線、`POWER_3V3` PoL 幹線、`BUCK_SW` 太短線、`ETH_DIFF` `100BASE-TX` 差動ペア、`SPI_5MHZ`、`SIGNAL_STD`、`BMC_ISO` 絶縁側クリアランス拡大、全ビア穴径 `>= 0.30 mm` 統一、Constraint Region `0`）。
  3. **全パッド幅 vs ネット幅 事前監査（`pad_width_audit.json`）**: 実フットプリントの全パッド寸法と注入ネット幅を自動突合し、`NT*` 漏れや出口幅ブロッカーを G5 前に 100% 摘出する（漏れがあれば即 G1/G2 へ正規遡及）。
  4. **3-Way PCBA BOM 完全一致検証**: `sheet.json` 集計 × EasyEDA 製造 BOM × `parts.sqlite` を全数突合し、`NT*` リーク `0` 件・JLCPCB 5 枚 PCBA コスト（部品費＋Extended フィーダ費）を試算確定する。
  5. **電気的 Priority Tier（G4 配置の羅針盤）** を確定する：
     - **Tier 0（最優先物理拘束）**: `100BASE-TX` 差動ペア（`TX+/TX-`, `RX+/RX-`）、`25 MHz` 水晶（`XI/XO`）、Buck 高 di/dt スイッチングノード（`SW`）＆帰還（`FB`）。
     - **Tier 1（主幹線電源）**: `VBUS` 2A 幹線、`3V3` PoL 幹線、`W5500` `AVDD` 分離電源。
     - **Tier 2（高速・ノイズ感受信号）**: `SPI`（`P08`–`P11`）、コプレーナ保護対象（`P01 EXT_SW`, `P02 BUZZER_PWM`）、`W5500_RST_N`（`P05`）。
     - **Tier 3（一般制御・LED 駆動）**: `74HC595` → `AO3400A` → `HVRTB-3433EPX` 各色ライン、ブザー駆動、`BMC_OUT_CTRL`（`P04`）。
     - **Tier 4（絶縁ドメイン隔離）**: `BMC_OUT` フォトMOS 二次側（一次側・GND からの沿面/空間離隔厳守）。
  6. **別コンテキスト Read-Only 独立横断監査**（全頁整合・`ADX-BUS v5.0` 全 20 ピン照合・3-Way BOM・電源/熱/絶縁整合）を実施する。
- **主な違和感アンドン**: 妥協ルール幅の要求、パッド幅衝突による `NT*` 不足、3-Way BOM 不一致、`CORE-U` `3V3` 電源への予期せぬ電流漏れ、独立横断監査 `FAIL >= 1`。
- **出口ゲート**: 独立横断監査 `FAIL = 0`・全 R9 SHA-256 `[FRESH]` → `3_nets/approval.md` 凍結。

---

### Gate 4（G4：`4_preplace/`）：8858 機構ロック・`M1〜M4`・光柱 NPTH 穴・協働 Pre-Place（配線ゼロ）
- **有限区画**: トラック 0・ビア 0 の 2D 機構・配置空間。
- **主要タスク**:
  1. `8858` 外形（`88.0 × 58.0 mm`）・原点 `(0,0)`・M3 NPTH 4 隅・§3.1 標準 Prohibited Area 8 領域を一括生成・ロック。
  2. **`8858` 光学マーカー `M1〜M4`（Official Profile）予約域**（`(6,44) / (82,44) / (6,14) / (82,14)` 各 `6×6 mm`）および **3D プリント光柱固定用 NPTH 穴 × 2（`Φ2.0〜2.2 mm`）** を機構要素として配置。
  3. G3 Priority Tier 基準で AI 仮置きを実施：
     - **I/O Edge 固定系**: `CN0101` `(44.0, 51.0)`、`LED1/LED2`（`HVRTB-3433EPX` × 4 対称配置）、`5.08mm 2P×2`（`EXT_SW` / `BMC_OUT`、2.0 mm Gap）、`RJ45`（右マージン `1.0〜1.5 mm` 確保）。
     - **Ethernet 密着系**: `RJ45` 直後（`Y ≈ 21.5〜46.5 mm`）へ `W5500`＋`25 MHz` 水晶＋`49.9 Ω` 終端（`N_*`）を差動最短・無交差で配置。
     - **電源分離系**: 高耐圧 `3.3V` Buck＋インダクタ＋`N_C*` を `W5500`・水晶から離した端子台後方または右側 SMD Only 帯へ配置し、高 di/dt ループを最小化。
     - **絶縁聖域系**: `BMC_OUT` フォトMOS を `5.08 mm 2P #2` 直後に配置し、一次側／二次側の直線絶縁境界を確立。
     - **報知系**: `74HC595`・`AO3400A` × 6・電流制限抵抗群・ブザーを左半分（`LED1/LED2` 後方）へ整然と配置。
  4. 人間 GUI 確認 ＆ 基準部品 `Lock` → AI が `Lock` を `0.000 mm` 保全しつつ非ロック側を整列、全ペア干渉・禁止帯 8/8・`N_` 距離・未配線 DRC `0` を検証し、GND 非表示色分けラッツネスト PNG を出力する。
- **主な違和感アンドン**: `RJ45` シールド足と `M3 BR` 座面円の干渉、禁止帯/光学マーカー侵入、`N_` 部品の親ピン離隔（`> 3 mm`）、`100BASE-TX` 差動ラッツネストの交差、絶縁境界への一次側部品接近。
- **出口ゲート**: 配線ゼロ・全禁止帯 8/8 保全・未配線 DRC `0`・人間 GUI 承認 → `4_preplace/approval.md` 凍結。

---

### Gate 5（G5：`5_route/`）：厳密 `Net Ranking`・小バッチ協働配線・複雑化アンドン
- **有限区画**: 非 GND ネット × 序列順 3〜5 本（高コントラスト PNG 共通言語）。
- **主要タスク**:
  1. G4 確定座標に基づき、全非 GND ネットへ **同率なしの厳密施工順（`#01 → #N`）** を確定する（差動ペア `TX±/RX±`・`25 MHz` 水晶・Buck `SW/FB` ループ → `VBUS` 2A・`3V3`・`AVDD` → SPI 4 線・`P01/P02` コプレーナ → 制御・LED・ブザー → `BMC_OUT` 絶縁側）。
  2. 2 層基板の聖域ルールを厳守しながら小バッチ協働配線（自動スナップショット → 45° 作図 → Live DRC `0` → 高コントラスト PNG ⇄ 人間 GUI 微調整 → 最新座標再読込）：
     - **L2 聖域 ①**：`100BASE-TX` 差動ペア・`25 MHz` 水晶・Buck 高 di/dt ループ直下の Bottom（L2）連続 GND プレーンを分断しない。
     - **L2 聖域 ②**：`BMC_OUT` 絶縁二次側エリア（および `RJ45` マグネット一次／シャーシ分離帯）へ一次側信号・GND を一切侵入させない。
  3. 全非 GND 配線完了後、`sync_reducer_pads.mjs` で全 `NT*` 橋接銅を一括同期し、非 Conn DRC `0` を確認する。
- **主な違和感アンドン（複雑化アンドン）**: 差動ペアの極端な長さズレ／層遷移、L2 聖域への無計画な横断、過剰ビア・狭隘すり抜け、LED 抵抗群のスパゲッティ化 → 即停止し人間駆けつけ診断（局所調整または G4 配置遡及）。
- **出口ゲート**: 非 GND 100% 接続・非 Conn DRC `0`・`NT*` 全点同期・正本図一式完結 → `5_route/approval.md` 凍結。

---

### Gate 6（G6：`6_finish/`）：電気的フィニッシュ（Bottom 基準 GND・絶縁帯抜・専用ビア・Total DRC 0）
- **有限区画**: Top GND ベタを張る前の透視状態における電気的開通と基準リターン経路。
- **主要タスク**:
  1. Bottom（L2）基準 GND ベタを構築する（**`BMC_OUT` 絶縁二次側・`RJ45` マグネット／シャーシ分離帯・8858 禁止帯 8 領域は厳密にくり抜き保持**）。
  2. Top コプレーナ GND ガード（Pins `1, 3, 5, 11, 16`）、全 SMD GND パッドへの専用ビア（パスコンのビア共有禁止）、`W5500`・Buck IC・`AO3400A` 一次サーマルビア（最小穴径 `>= 0.30 mm` 統一）。
  3. `sync_reducer_pads.mjs` 再同期 → **Live EasyEDA Total PCB DRC 完全 `0` 件**（全ネット 100% 接続）。
- **主な違和感アンドン**: 未接続残り、パスコンのビア共有、差動ペア／水晶直下の L2 リターン分断、絶縁帯への GND 侵入、Total DRC `> 0`。
- **出口ゲート**: 全ネット 100% 接続・Total DRC `0` → `6_finish/approval.md` 凍結。

---

### Gate 7（G7：`7_total_finish/`）：トータル銅箔フィニッシュ（物理・熱・EMC・銅バランス・ハッシュロック）
- **有限区画**: 電気的開通済みの土台の上での、放熱・EMC 遮蔽・表裏銅バランス・細銅ヒゲ排除。
- **主要タスク**:
  1. Top（L1）GND ベタの適用域／除外域を設計（`BMC_OUT` 絶縁帯・`RJ45` マグネット一次帯・水晶パッド直下・狭隘オープンスタブを除外し、孤立アイランドおよび細銅ヒゲを 100% 排除）。
  2. 表裏貫通スティッチングビア配列（`0.30/0.60 mm`、基板外周・Ethernet 境界・Buck 周囲・コプレーナ沿いに `5〜10 mm` 間隔で対称配置）。
  3. `W5500`・Buck IC の放熱銅面積補強、および光学マーカー `M1〜M4` 真下の一様 GND ベタ（ビア段差なし）確認。
  4. `sync_reducer_pads.mjs` 最終同期 → **Total PCB DRC 完全 `0` 件** → 全銅箔要素から **最終銅箔不変ハッシュ（`copper_lock_sha256`）** を確定・ロックする。
- **主な違和感アンドン**: 貫通ビア不足／偏り、Top ベタ端のアンテナ化、細銅ヒゲ侵入、表裏銅バランス偏り、絶縁沿面距離の侵食、Total DRC `> 0`。
- **出口ゲート**: 全定量ゲート PASS・Total DRC `0`・最終 `copper_lock_sha256` 確定 → `7_total_finish/approval.md` 凍結。

---

### Gate 8（G8：`8_ux_silk/`）：多角 UX レビュー・縦置き両面シルク実装・ドキュメント完備
- **有限区画**: 銅箔不変（`copper_lock_sha256` 100% 一致）の下での外観・視認性・誤配線防止・利用者/開発者体験。
- **主要タスク**:
  1. **4 ペルソナ多角 UX レビュー**をシルク実装前に先行実施：
     - **初見セットアップ者**: `ADX-BUS v5.0`（`v4.2` 混挿警告）、`VBUS 5V / GPIO 3.3V`、縦置き上下向き識別。
     - **現場配線作業者**: 縦置き正立ラベル（`LED1 [TOP]` / `LED2 [BTM]`、`EXT_SW 2P (NO/NC)`、`BMC_OUT 2P (ISO / MAX 30V 300mA)`、`LAN`）、端子間絶縁境界ライン。
     - **FW / MCP 開発者**: 裏面 20P ピン対応表、`74HC595` ビット順、`P01..P11` 機能割当、`W5500` SPI / `P05 RST` 対応。
     - **製造・検査担当**: `8858` 光学マーカー `M1〜M4`（表面および裏面キラル配置・DataMatrix Board ID 生成）、JLCPCB 注文番号枠（`JLCJLCJLCJLC`）、極性マーク。
  2. Hero / Assembly 仕分け（Designator 文字列自体は非改変）＋ Top / Bottom シルク実実装 ＋ 3 ビュー実レンダリング目視検証。
  3. 銅箔ハッシュ完全一致 ＆ Live DRC `0` を確認。
  4. **`USER_GUIDE.md`**（箱出し手順・配線例・BMC 接続例・安全定格・3D 光柱ガイド）および **`DEVELOPER_REFERENCE.md`**（ピン完全対応表・`74HC595` 制御・`W5500` Bring-Up・`SIGROW.SERNUM` MAC 生成・`TP181A2` 電流自己診断目安）を完成させる。
- **主な違和感アンドン**: 縦置き時に文字が逆さ・横倒しで読めない、`EXT_SW` と `BMC_OUT` の取り違えリスク、端子台定格未記載、パッド/ビアへのシルク被り、裏面キラルマーカー配置ミス、銅箔ハッシュ変化。
- **出口ゲート**: 銅箔ロック一致・DRC `0`・実レンダリング視覚確認・ガイド 2 本完備 → `8_ux_silk/approval.md` 凍結。

---

### Gate 9（G9：`9_release/` ＆ `release_jlcpcb/`）：製造出図・独立バイナリ/PCBA 監査・発注パック確定
- **有限区画**: 実製造バイナリ（Gerber / Drill / PCBA BOM / CPL）と JLCPCB 発注パッケージの最終検疫。
- **主要タスク**:
  1. 原点 `(0,0)` 正規化済み Gerber + Drill ZIP、JLCPCB PCBA 用 `BOM.csv` ＆ `CPL.csv`（THT/SMT 区分・回転角・極性基準検証済）、`.epro` アーカイブを一括出力。
  2. 決定論検証ゲート一括実行：`copper_lock_sha256` 一致、`verify_reducer_pads.py` 全項目 PASS、`NT*` BOM/CPL リーク `0` 件、外形・M3 穴・光柱 NPTH 穴・最小ビア径・Bottom テンティング 100%・R9 `[FRESH]`・実 Gerber PNG 描画目視。
  3. **別コンテキスト Read-Only 独立 PCB/DFM/PCBA 監査 AI** による最終敵対監査（`9_release/pcb_audit.md`）を実行（Gerber × BOM × CPL × 一次 PDF 極性/フットプリント照合）。
  4. 監査所見があれば、必要に応じて **G8 等へ軽量遡及** するか、定量根拠付き **公式 Waiver** を人間が判断・記録。
  5. `release_jlcpcb/` へ最終発注パッケージ（Gerber ZIP ＋ PCBA BOM ＋ PCBA CPL ＋ 発注手順書 ＋ `.epro` ＋ `SHA256SUMS.txt`）を確定する。
- **主な違和感アンドン**: 銅箔ハッシュ不一致、`NT*` 異常／BOM・CPL 混入、`W5500`・Buck・フォトMOS・`HVRTB-3433EPX` の CPL 回転角/1番ピンズレ、シルクのパッド接触、独立監査 `FAIL`。
- **出口ゲート**: 全定量ゲート PASS・独立監査 `CLEARED`（または公式 Waiver 受領）→ `9_release/approval.md` 最終承認・リリース凍結。

---

### Gate 10（G10：`10_bringup/`・製造後）：実機受入・検証・FW Bring-Up
- 実機 PCBA 受領後、以下の項目を系統的に実測検証する（`10_bringup/bringup_checklist.md` を G9 完了時に準備）：
  1. 外観・極性・THT 実装・光学マーカー `M1〜M4` 認識確認。
  2. `CORE-U v3` 接続・無負荷通電 → `3.3V` Buck 出力電圧・リップル・無負荷/負荷時温度実測（`VBUS = 4.5V / 5.0V / 5.5V`）。
  3. `W5500` SPI 疎通・`P05` リセット動作・`100BASE-TX` Link Up・DHCP/固定 IP・ICMP PING 疎通・連続通電発熱実測。
  4. 2 段 LED 全色点灯・黄バランス目視・`CORE-U` `TP181A2` による点灯/断線電流差の実測。
  5. ブザー鳴動・`EXT_SW`（NO/NC ＆ 抵抗ラダー ADC 読取）・`BMC_OUT`（絶縁・オン抵抗・PC `PWR_SW` 短押し/5 秒長押し実働）。
  6. 3D プリント光柱の NPTH 穴フィッティング ＆ 縦置き筐体収容確認。

---

## 4. 3 ロール運用 ＆ アンドン駆けつけプロトコル

| ロール | 担当 | 動き方 |
| :--- | :---: | :--- |
| **ディレクター（工場長）** | **人間** | 各 Macro Gate で待機してハンコ（`approval.md`）を押す。G4/G5 では空間・美観の GUI ディレクションを担う。アンドン発火時に現場へ駆けつけ、局所調整／公式 Waiver／上流 Gate 解凍を診断・決断する。 |
| **施工ランナー** | **設計 AI** | 各 Gate の有限区画内で自律走行する。エラーだけでなく「設計・配線・シルクが汚くなり始めた」違和感で即座にアンドン停止し、**①観測事実（数値・画像）・②違和感の正体・③選択肢（遡及先 Gate 含む）** の 3 点を報告する。 |
| **独立監査官** | **監査 AI（別コンテキスト・Read-Only）** | G2（毎頁 PDF）・G3（横断＆3-Way BOM）・G9（製造バイナリ/DFM/PCBA）の関所手前で、設計経緯を一切持たず一次データのみを検疫する。 |

---

## 5. 進捗トラッカー（G0 → G10）

- [x] **G0**：`concept.md` 6 項目確定・開発計画立案・専用部品棚 `parts_db/` 構築（39/39 PDF＆実測・異常 0）・環境プリフライト → **G0 凍結**（[plan/approval.md](approval.md)）
- [x] **G1**：`1_architecture/` 全体契約・3M 親頁マニフェスト・初期記名規約・`NT*` マップ・絶縁/EMC/光柱契約 → **G1 凍結**（[1_architecture/approval.md](../1_architecture/approval.md)）
- [ ] **G2**：`2_pages/` PBP 回路図自律連続生成・毎頁独立 Read-Only PDF 監査・バッチ人間検収 → **G2 凍結**（`2_pages/approval.md`）
- [ ] **G3**：`3_nets/` 統合・`One Net, One Rule`・全パッド幅事前監査・3-Way PCBA BOM ロック・Priority Tier・独立横断監査 → **G3 凍結**（`3_nets/approval.md`）
- [ ] **G4**：`4_preplace/` 8858 禁止帯 8/8・`M1〜M4`・光柱 NPTH 穴・人間 `Lock` 協働 Pre-Place（配線ゼロ） → **G4 凍結**（`4_preplace/approval.md`）
- [ ] **G5**：`5_route/` 同率なし Net Ranking・小バッチ協働配線（差動/水晶/電源聖域保全）・`NT*` 同期・非 Conn DRC 0 → **G5 凍結**（`5_route/approval.md`）
- [ ] **G6**：`6_finish/` 電気的フィニッシュ（Bottom 基準 GND・絶縁帯抜・専用ビア・コプレーナガード・Total DRC 0） → **G6 凍結**（`6_finish/approval.md`）
- [ ] **G7**：`7_total_finish/` トータル銅箔フィニッシュ（Top ベタ・貫通ビア・熱/EMC/銅バランス・最終 `copper_lock_sha256` ロック） → **G7 凍結**（`7_total_finish/approval.md`）
- [ ] **G8**：`8_ux_silk/` 多角 UX レビュー・縦置き正立両面シルク・`USER_GUIDE` / `DEVELOPER_REFERENCE`（銅箔不変） → **G8 凍結**（`8_ux_silk/approval.md`）
- [ ] **G9**：`9_release/` 製造出図・全定量ゲート・独立バイナリ/PCBA 監査・`release_jlcpcb/` 確定 → **最終承認**（`9_release/approval.md`）
- [ ] **Post (G10)**：`10_bringup/` 実機受入・通電/LAN/LED/SW/BMC 検証・`report/` 振り返り作成
