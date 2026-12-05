<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 仕様・工程凍結台帳（Freeze Ledger）

- **適用規約**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [plan/development_plan.md](development_plan.md)
- **G2 状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`
- **基本原則**: `approval.md` の作成および `Frozen` 認定は **人間ディレクターのみ** が行う（AI による自己承認禁止）。

---

## 1. Macro Gate（G0 〜 G10）凍結状態一覧

| Gate | フォルダ | スコープ | 状態 | 凍結日 | 承認者 | 備考・ハッシュ / 証跡 |
| :-: | :--- | :--- | :-: | :-: | :-: | :--- |
| **G0** | `0_concept/`<br>`parts_db/` | 企画・仕様・検証済み部品棚（`parts.sqlite`＋原本 PDF）・MCP プリフライト | **`Frozen`** *(+G2 Delta)* | `2026-12-05` | `masafuro` | [0_concept/approval.md](../0_concept/approval.md)（`2026/12/05 09:03`）＋ G2 ANDON 差分承認（`C66198→C110526`, `C25190→C4198`, 追加 `C1779`/`C23140`/`C23179`/`C474881`：有効 **45 品番**） |
| **G1** | `1_architecture/` | 3M Parent マニフェスト（全 18 頁）・v1.3 記名・NetPort 契約・初期 `NT*` 3 点マップ | **`Frozen`** *(v1.1 Sync)* | `2026-12-05` | `masafuro` | [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/05 09:15`）：18/18 頁 `SCH==PCB` 一致・30/30 NetPort 整合・厳格絶縁境界・初期 `NT*` 3 点（G2 ANDON 文書同期 `v1.1` 済） |
| **G2** | `2_pages/` | `Schematic Ranking`（`#01..#18`）優先 PBP 生成・毎頁独立 PDF 監査・バッチ検収 | **`Frozen`** | `2026-12-05` | `masafuro` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/05 10:45`）：18/18 頁 描画・ネット一致・DRC 0・`NT*` 0・独立 PDF 監査全頁 `FAIL: 0`（`124` 実部品＋`3` `NT*`）にて凍結 |
| **G3** | `3_nets/` | 統合 SCH DRC 0・`One Net, One Rule`・`pad_width_audit.json`・3-Way BOM・横断監査 | **`Frozen`** | `2026-12-05` | `masafuro` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/05 11:14`）：統合 SCH DRC `strictPass=true` (0/0)・73/73 ネット・BFS 絶縁 `PASS`・359/359 パッド幅 `PASS` (`CR=0`)・実 PCB Live Pad DRC `0`・3-Way BOM `100%`（45 品番/124 点/`NT*` 0）・独立横断監査 `FAIL: 0` にて凍結 |
| **G4** | `4_preplace/` | スマホ相当機構＆絶縁スリット（`>= 6.0 mm`）ロック・協働 Pre-Place | **`Frozen`** | `2026-12-05` | `masafuro` | [4_preplace/approval.md](../4_preplace/approval.md)（`2026/12/05 11:55`）：`64.0×110.0 mm` 4 層・4×M2.5 NPTH・`J0101`/`J1201` 人間ロック・7/7 ロック禁止領域（`6.0 mm` バリア `Y=[22,28]`＋`PS0501` ノッチ）・127/127 配置・無配線 DRC `0`・独立監査 R3 **`PASS (FAIL: 0 / WARN: 0)`** にて凍結 |
| **G5** | `5_route/` | 厳密 Net Ranking・小バッチ協働配線・`NT*` 同期・非 Conn DRC 0 | **`Frozen` *(G5.1)*** | `2026-12-05` | `masafuro` | [5_route/approval.md](../5_route/approval.md)（`14:38`）＋G6 統合再凍結 [6_finish/approval.md](../6_finish/approval.md)（`15:15`）：G5.1 全 SMD GND 96 ビア予約付 `71/71`（`935` トラック、`103` 信号ビア、`L2=0`、`3/3 NT*` 実同期、B1/B2 0 ビア維持）・統合独立監査 **`PASS (18/0/0)`** |
| **G6** | `6_finish/` | **電気的フィニッシュ**（4 層基準プレーン・専用ビア・Total DRC 0） | **`Frozen`** | `2026-12-05` | `masafuro` | [6_finish/approval.md](../6_finish/approval.md)（`2026/12/05 15:15`）：L2 独立ソリッド GND（`GND_OTG` ⊥ `GND_ISO`・L1/L4 透視）・`VREG_LX`/`499kΩ` L2 抜き 2 点・全 99/99 GND 接続（`96` 専用ビア・コンデンサ共有 0・0603 パッド内 0・平均 `1.04 mm`・`U0801` EP 3×3 サーマルビア 9 点・`CFILT` `1.10 mm`）・`3/3 NT*` 再同期・**実機 Total Live DRC `0`**・独立監査 **`PASS (18/0/0)`** にて凍結 |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（`1MΩ` 抜き・スティッチ・`copper_lock_sha256`） | **`Frozen`** | `2026-12-05` | `masafuro` | [7_total_finish/approval.md](../7_total_finish/approval.md)（`2026/12/05 15:29`）：L1/L4 選択的ベタ 4 面（計 6 面・`preserveSilos=false`・`Y>80.5 mm` HV 除外）＋スティッチ 89 点（総 288 ビア）＋`3/3 NT*` 最終同期・**Total Live DRC `0`**・独立監査 `PASS (6/0/0)`。`copper_lock_sha256`: `286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063` にて凍結 |
| **G8** | `8_ux_silk/` | 多角 UX レビュー・絶縁/極性シルク実装・ガイド整備・銅箔ハッシュ一致 | **`Frozen`** | `2026-12-05` | `masafuro` | [8_ux_silk/approval.md](../8_ux_silk/approval.md)（`2026/12/05 15:48`）：Hero 12 / Asm 115 仕分け・55 ASCII 文字列・パッド干渉 0・表裏極性一致・`ADX`/`ARLE.cc` ロゴ＋`JLCJLCJLCJLC` 枠・`USER_GUIDE.md`・**`copper_lock_sha256` 100% 一致**・Total Live DRC `0`・独立監査 `PASS` にて凍結 |
| **G9** | `9_release/` | 製造出図・`verify_reducer_pads.py`・独立バイナリ/DFM 監査・`release_jlcpcb/` | **`Frozen`** | `2026-12-05` | `masafuro` | [9_release/approval.md](../9_release/approval.md)（`2026/12/05 15:59`）：Gerber/Drill/BOM/Clean CPL/`.epro`・`SHA256SUMS.txt` 凍結、`copper_lock_sha256` 100% 一致、Live Total DRC `0`、`verify_reducer_pads.py` `6/6 PASS`、独立バイナリ/DFM 監査 **`PASS (6/0/0)`** |
| **G10** | `10_bringup/` | 製造後実機受入・絶縁/OTG/計測校正・Android アプリ統合 | `Open` | — | — | — |

---

## 2. G2（`2_pages/`）3M Parent 凍結台帳（`Schematic Ranking` 付）

[2_pages/schematic_ranking.md](../2_pages/schematic_ranking.md) に基づき全 18 親頁（`#01..#18`）を登録。全 18 頁が EasyEDA Pro `4.1.105` 描画・ネットリスト完全一致・非 `SHOWDANDLING` DRC 0・`NT*` BOM 混入 0・独立 Read-Only 原本 PDF 監査 **`FAIL: 0`** を達成し、G2 バッチ凍結承認待ち。

| Rank | Page ID | ページフォルダ | 親部品（v1.3 Ref / MPN / LCSC） | 搭載 `NT*` | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| `#01` | `S05` | `S05_ISO_DCDC_1W` | `PS0501` / `B0505S-1WR3` / `C512048` | — | `Frozen` | [audit.md](../2_pages/S05_ISO_DCDC_1W/audit.md) *(R2: FAIL 0 / WARN 2)* | `0f2a6f03` | `2026-12-05` |
| `#02` | `S04` | `S04_USB_ISOLATOR` | `U0401` / `ADUM3160BRWZ-RL` / `C284149` | — | `Frozen` | [audit.md](../2_pages/S04_USB_ISOLATOR/audit.md) *(R2: FAIL 0 / WARN 2)* | `a0ca2e91` | `2026-12-05` |
| `#03` | `S08` | `S08_MCU_RP2354A` | `U0801` / `RP2354A` / `C41378174` | `N_NT0801`, `N_NT0802` | `Frozen` | [audit.md](../2_pages/S08_MCU_RP2354A/audit.md) *(R3: FAIL 0 / WARN 2)* | `65bde757` | `2026-12-05` |
| `#04` | `S11` | `S11_DMM_ADS131M04` | `U1101` / `ADS131M04IPWR` / `C2862562` | — | `Frozen` | [audit.md](../2_pages/S11_DMM_ADS131M04/audit.md) *(R2: FAIL 0 / WARN 1)* | `25ffa8f5` | `2026-12-05` |
| `#05` | `S14` | `S14_PHOTOMOS_OHM` | `U1401` / `AQY210SX` / `C126989` | — | `Frozen` | [audit.md](../2_pages/S14_PHOTOMOS_OHM/audit.md) *(R2: FAIL 0 / WARN 2)* | `de042605` | `2026-12-05` |
| `#06` | `S12` | `S12_CLAMP_VDIV_POS` | `D1201` / `BAV199,215` / `C40919` | — | `Frozen` | [audit.md](../2_pages/S12_CLAMP_VDIV_POS/audit.md) *(R2: FAIL 0 / WARN 1)* | `fda275cc` | `2026-12-05` |
| `#07` | `S15` | `S15_CLAMP_VCLAMP` | `D1501` / `BAV199,215` / `C40919` | — | `Frozen` | [audit.md](../2_pages/S15_CLAMP_VCLAMP/audit.md) *(R1: FAIL 0 / WARN 3)* | `f2c3f4d0` | `2026-12-05` |
| `#08` | `S16` | `S16_OPA_VEX` | `U1601` / `OPA365AIDBVR` / `C96626` | — | `Frozen` | [audit.md](../2_pages/S16_OPA_VEX/audit.md) *(R1: FAIL 0 / WARN 1)* | `3fbe918b` | `2026-12-05` |
| `#09` | `S17` | `S17_OPA_VCLAMP` | `U1701` / `OPA365AIDBVR` / `C96626` | — | `Frozen` | [audit.md](../2_pages/S17_OPA_VCLAMP/audit.md) *(R1: FAIL 0 / WARN 2)* | `939eb0cf` | `2026-12-05` |
| `#10` | `S18` | `S18_SW_OHM_RANGE` | `U1801` / `SN74LVC1G3157DBVR` / `C10426` | — | `Frozen` | [audit.md](../2_pages/S18_SW_OHM_RANGE/audit.md) *(R1: FAIL 0 / WARN 4)* | `e3b5d797` | `2026-12-05` |
| `#11` | `S06` | `S06_LDO_3V3_DIG` | `U0601` / `TPS7A2033PDBVR` / `C2862740` | — | `Frozen` | [audit.md](../2_pages/S06_LDO_3V3_DIG/audit.md) *(R1: FAIL 0 / WARN 2)* | `defc7445` | `2026-12-05` |
| `#12` | `S07` | `S07_LDO_3V3_ANA` | `U0701` / `TPS7A2033PDBVR` / `C2862740` | — | `Frozen` | [audit.md](../2_pages/S07_LDO_3V3_ANA/audit.md) *(R1: FAIL 0 / WARN 2)* | `cd642237` | `2026-12-05` |
| `#13` | `S03` | `S03_OTG_EFUSE` | `U0301` / `TPS2553DDBVR` / `C521201` | — | `Frozen` | [audit.md](../2_pages/S03_OTG_EFUSE/audit.md) *(R1: FAIL 0 / WARN 3)* | `cde2e3b4` | `2026-12-05` |
| `#14` | `S01` | `S01_USB_OTG_16P` | `J0101` / `UC09-0B16F00P11` / `C36936538` | `N_NT0101` | `Frozen` | [audit.md](../2_pages/S01_USB_OTG_16P/audit.md) *(R1: FAIL 0 / WARN 3)* | `e4b8e1b5` | `2026-12-05` |
| `#15` | `S09` | `S09_XTAL_12MHZ` | `Y0901` / `X322512MSB4SI` / `C9002` | — | `Frozen` | [audit.md](../2_pages/S09_XTAL_12MHZ/audit.md) *(R1: FAIL 0 / WARN 3)* | `6a948806` | `2026-12-05` |
| `#16` | `S13` | `S13_CLAMP_VDIV_NEG` | `D1301` / `BAV199,215` / `C40919` | — | `Frozen` | [audit.md](../2_pages/S13_CLAMP_VDIV_NEG/audit.md) *(R1: FAIL 0 / WARN 2)* | `22f4a846` | `2026-12-05` |
| `#17` | `S02` | `S02_USB_ESD` | `U0201` / `USBLC6-2SC6` / `C2827654` | — | `Frozen` | [audit.md](../2_pages/S02_USB_ESD/audit.md) *(R1: FAIL 0 / WARN 2)* | `6e87dd6f` | `2026-12-05` |
| `#18` | `S10` | `S10_SW_BOOTSEL` | `SW1001` / `TS-1187A-B-A-B` / `C318884` | — | `Frozen` | [audit.md](../2_pages/S10_SW_BOOTSEL/audit.md) *(R1: FAIL 0 / WARN 2)* | `f8d144ba` | `2026-12-05` |

---

## 3. 解凍（Unfreeze）・アンドン停止・公式 Waiver 履歴（追記専用）

| 日時 | 種別 | 対象 Gate | 概要・原因・判断根拠 | 承認 |
| :--- | :---: | :-: | :--- | :-: |
| `2026-12-05` | `PRE-PHASE` | `SW` | Phase 1 ソフト／Android OTG 縦貫通確認 **PASS**（[phase1_sw_otg_bringup_report.md](../../../../VERSO-2/report/phase1_sw_otg_bringup_report.md)：274 サンプル / 50 ms 厳密・欠損 0）。 | `masafuro` |
| `2026-12-05` | `INIT` | `Plan` | `ANDON v0.5` に基づき `hardware/SANDBOX/SPECIAL/VERSO-2/` ディレクトリ群・`plan/development_plan.md`・`plan/freeze_ledger.md` を初期化。`VERSO-4` 監査知見を G0 予防知見として組み込み。 | — |
| `2026-12-05` | `ANDON / SPEC-V0.2` | `G0` | G0-1 在庫照合・定量検算にて ① `4.7V` ツェナー `5µA` リーク、② `250V` ポリマー PTC のトリップ遅延 vs `AQY210SX` 定格を検知しアンドン停止。人間ディレクター承認の下、PTC・4.7V ツェナー・PMOS×2 を廃止して **`2×2.0kΩ 1W` (`C150966`)＋`BAV199` (`C40919`)＋`SN74LVC1G3157` (`C10426`)＋`OPA365`×2 (`C96626`)＋定番 `B0505S-1WR3` (`C512048`)＋`TPS7A2033` (`C2862740`)** へ簡素化し、`spec.md` を `v0.2` へ改訂。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G0` | [0_concept/approval.md](../0_concept/approval.md)（`2026/12/05 09:03`）にて G0（41/41 部品棚＋原本 PDF＋EasyEDA `4.1.105` 実測プローブ＋`RED` 7/7）を凍結承認。G1（`1_architecture/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G1` | [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/05 09:15`）にて G1（例外ゼロ 3M Parent 全 18 頁・v1.3 記名・30 NetPort・初期 `NT*` 3 点）を凍結承認。G2（`2_pages/`）へ移行。 | `masafuro` |
| `2026-12-05` | `ANDON / G0-BOM-DELTA` | `G2 (Tier S)` | Tier S 独立 PDF 監査にて `S05` `FAIL-1`（`5.1V` ツェナー常時導通・過熱）＋`WARN-1`（`Cout 12.1µF > 10µF`）、`S08` `FAIL-01..04`（`COUT 10µF` vs 必須 `4.7µF`、`VREG_AVDD` `33Ω+4.7µF` 欠落、USB `27Ω×2=54Ω` 二重終端、回路図重なり）を検出しアンドン停止。人間ディレクター承認の下、① `C66198`→**`C110526`**（`SMAZ5V6-13-F` 5.6V 1W SMA）、② `C25190`→**`C4198`**（`24Ω ±1%` 単段・`S08` 側削除）、③ **`C1779`**（`4.7µF 25V 0805 Basic`）統一、④ **`C23140`**（`33Ω 0603 Basic`）、⑤ **`C23179`**（`470Ω 0603 Basic`）を追加・置換し、`S08` `IOVDD` デカップリング増強および `S11` 直前 `1.5nF C0G` AAF 追加、`spec.md` `v0.3` / `architecture_contract.md` `v1.1` 同期を実施。 | `masafuro` |
| `2026-12-05` | `G2-DFM-UPGRADE` | `G2 (S12)` | `S12` 独立監査 `WARN-2`（バナナリード接続の小型 SMD パッド剥離リスク）に対し人間ディレクター承認の下、`TP1201`/`TP1202`（`RH-5015`）を **2P 5.0mm PTH ネジ止め端子台 `J1201`（`KF301-5.0-2P`, `C474881`, `300V/16A`, `2.2×2.2mm` THT）** へ換装し、Round 2 独立再監査 `FAIL: 0, WARN: 1` 達成（有効 **45 品番**、`124` 実部品＋`3 NT*`）。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G2` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/05 10:45`）にて G2（全 18 親頁・`124` 実部品＋`3 NT*`・全頁独立 PDF 監査 `FAIL: 0`・`J1201` PTH 端子台換装済）を凍結承認。G3（`3_nets/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G3` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/05 11:14`）にて G3（18 頁統合 SCH DRC `0/0`・73 ネット 16 ドメイン純粋 NetClass・BFS 絶縁証明 `PASS`・359 ピンパッド幅 `PASS`/`CR=0`・実 PCB Live Pad DRC `0`・3-Way BOM 45 品番/124 点/`NT*` 0・独立横断監査 `FAIL: 0`）を凍結承認。G4（`4_preplace/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G4` | [4_preplace/approval.md](../4_preplace/approval.md)（`2026/12/05 11:55`）にて G4（`64.0×110.0 mm` 4 層・`J0101`/`J1201` 人間 GUI ロック・7/7 ロック禁止領域・`6.0 mm` 絶縁バリア `Y=[22,28]`・127/127 配置・無配線 DRC `0`・独立監査 R3 `PASS`, `FAIL: 0 / WARN: 0`）を凍結承認。G5（`5_route/`）へ移行。 | `masafuro` |
| `2026-12-05` | `ANDON / NT-FIX` | `G5` | 人間ディレクターの目視レビューにて `N_NT0101` の L1 橋接予定領域を `USB_CC1` が貫通している重大リスクおよび G5 `NT*` 同期漏れを検知。`verso2_router.py` へ全 `NT*` 自動 L1 橋接キープアウトを追加し `USB_CC1` を北側へ 0 ビア迂回（離隔 `0.450 mm >= 0.25 mm`）、`apply_route_batch.mjs` に `sync_reducer_pads.mjs` を統合して 3/3 橋接銅永続化状態で Live DRC `0`・独立監査 R2 **`PASS (FAIL: 0 / WARN: 0)`** を達成。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G5` | [5_route/approval.md](../5_route/approval.md)（`2026/12/05 14:38`）にて G5（`71/71` 非 GND 配線・`3/3 NT*` 橋接銅実同期・`L2=0`・Live 非 Conn DRC `0`・独立監査 R2 `PASS`, `FAIL: 0 / WARN: 0`）を凍結承認。G6（`6_finish/`）へ移行。 | `masafuro` |
| `2026-12-05` | `ANDON / UNFREEZE` | `G5 (→ G5.1)` | G6 電気的フィニッシュ検証にて 5 個の SMD コンデンサ GND パッド（`N_C0809.2`, `N_C0804.2`, `C1602.2`, `N_C0811.2`, `N_C1103.2`）が G5 配線により物理閉塞（0603 パッド外に `0.60/0.30 mm` 専用ビア配置不可）かつ 4 パッドで長スタブ（4〜7 mm）を検知しアンドン停止。人間ディレクター承認（案 A）の下、G4 配置・B1/B2 配線不変のまま G5 を正規解凍（`G5.1`）し、全 SMD GND 専用ビアポケット先行予約＋B3/B4 再配線を実施。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G5.1 + G6` | [6_finish/approval.md](../6_finish/approval.md)（`2026/12/05 15:15`）にて G5.1＋G6（L2 独立ソリッド GND 2 面＋`VREG_LX`/`499kΩ` L2 抜き＋全 99/99 GND 接続・96 専用ビア・平均スタブ `1.04 mm`・コンデンサ共有 0・`3/3 NT*` 再同期・**Total Live DRC `0`**・独立監査 `PASS 18/0/0`）を凍結承認。G7（`7_total_finish/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G7` | [7_total_finish/approval.md](../7_total_finish/approval.md)（`2026/12/05 15:29`）にて G7（L1/L4 選択的 GND ベタ 4 面・`Y<=80.5 mm` HV 除外・89 スティッチングビア・総 288 ビア・`3/3 NT*` 最終同期・**Total Live DRC `0`**・独立監査 `PASS 6/0/0`・`copper_lock_sha256 = 286f93525e6f...`）を凍結承認。G8（`8_ux_silk/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G8` | [8_ux_silk/approval.md](../8_ux_silk/approval.md)（`2026/12/05 15:48`）にて G8（Hero 12/Asm 115 仕分け・55 純 ASCII・パッド干渉 0・表裏極性一致・`ADX`/`ARLE.cc` ロゴ＋`JLCJLCJLCJLC` 枠・`USER_GUIDE.md`・`copper_lock_sha256` 完全一致・Total Live DRC `0`・独立監査 `PASS`）を凍結承認。G9（`9_release/`）へ移行。 | `masafuro` |
| `2026-12-05` | `FREEZE` | `G9` | [9_release/approval.md](../9_release/approval.md)（`2026/12/05 15:59`）にて G9（JLCPCB 製造パッケージ 4 点＋`SHA256SUMS.txt` 4/4 OK・`copper_lock_sha256` 100% 一致・Live Total DRC `0`・`verify_reducer_pads.py` `6/6 PASS`・独立 Read-Only バイナリ/DFM 監査 **`PASS 6/0/0`**）を凍結承認。ハードウェア設計・出図フェーズ（G0〜G9）完全完了。 | `masafuro` |
