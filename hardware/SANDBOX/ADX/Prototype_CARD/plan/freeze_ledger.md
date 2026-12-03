<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD 仕様・工程凍結台帳（Freeze Ledger）

- **適用フレームワーク**: **ANDON 開発（ANDON Development）**
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](development_plan.md)
- **適用プロファイル**: `Light CARD（Bare PCB Target / 全部品 add_into_bom=false + Reference BOM）`
- **状態定義**: `Open → In Progress → Review Ready → Frozen`（G2 頁状態：`Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`）

---

## 1. 全 Gate 進捗台帳（G0 〜 G10）

| Gate | フォルダ / 正本 | スコープ（有限区画） | 状態 | 凍結日 | 備考 / ハッシュ証跡 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **G0** | [`concept.md`](../concept.md), [`plan/`](./), [`parts_db/`](../parts_db/) | 仕様 5 項目確定・部品棚 13 品番（PDF 13/13・ピン実測 13/13）・EasyEDA Bridge 疎通 | **`Frozen`** | `2026-12-03` | [plan/approval.md](approval.md)（`2026/12/03 09:35` `masafuro`）凍結完了。Bridge `doctor` `connected=true` (`V4.1.105`)・新規 4 品番（`C50980/C2297/C2296/C225520`）EasyEDA ピン/フットプリント全数実測済（`13/13` 完備） |
| **G1** | [`1_architecture/`](../1_architecture/) | 全体契約・4 頁 3M 親マニフェスト・初期記名規約・2 点 `NT*`・ユニバーサル幾何契約 | **`v1.1 Synced`** | `2026-12-03` | [1_architecture/approval.md](../1_architecture/approval.md) 凍結済 ＋ 人間指示により v1.1（Bare PCB 完成目標・全部品 `add_into_bom=false`・Reference BOM 分離）へ正規同期済 |
| **G2** | [`2_pages/`](../2_pages/) | PBP 回路図自律連続生成・毎頁独立 Read-Only PDF 監査・v1.1 Bare PCB 等価再監査 | **`Frozen (v1.1)`** | `2026-12-03` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/03 10:58` `masafuro`）凍結完了。全 4/4 頁 `Add into BOM=no`・全頁 `bom.csv` **0 データ行**・独立監査全頁 `FAIL: 0 (CLEARED)` |
| **G3** | [`3_nets/`](../3_nets/) | 統合 SCH・`One Net, One Rule`・パッド幅事前監査・Bare PCB BOM ロック・独立横断監査 | **`Frozen`** | `2026-12-03` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/03 10:58` `masafuro`）凍結完了。SCH DRC `strictPass=true`・`pad_width_audit.json` ブロッカー 0（Constraint Region 0）・PCB 17FP/6NetClass 注入読戻し 100% 一致・独立監査 [cross_page_audit.md](../3_nets/cross_page_audit.md) `PASS WITH NOTES (F:0/W:2, CLEARED)` |
| **G4** | [`4_preplace/`](../4_preplace/) | 8858 禁止帯 8/8・ユニバーサル配列生成・人間 `Lock` 協働 Pre-Place（配線ゼロ） | **`Frozen`** | `2026-12-03` | [4_preplace/approval.md](../4_preplace/approval.md)（`masafuro`）一発承認・凍結完了。外形 88×58・M3 4/4・禁止帯 8/8・17 部品・ユニバーサル 598 パッド・ライブ非接続 DRC `0` 件 |
| **G5** | [`5_route/`](../5_route/) | 同率なし Net Ranking・小バッチ協働配線・複雑化アンドン・`NT*` 同期 | **`Frozen`** | `2026-12-03` | [5_route/approval.md](../5_route/approval.md)（`masafuro`）承認・凍結完了。全 18/18 非 GND ネット **Top L1 100%（98 セグメント・ビア 0・L2 分断 0）**・`NT0201`/`NT0301` 2/2 同期・非接続 DRC `0` 件 |
| **G6** | [`6_finish/`](../6_finish/) | **電気的フィニッシュ**（Bottom 基準 GND・専用ビア・コプレーナガード・`NT*` 同期・Total DRC `0`） | **`Frozen`** | `2026-12-03` | [6_finish/approval.md](../6_finish/approval.md)（`masafuro`）承認・凍結完了。Total DRC `0`（19/19 ネット開通）・11 ビア・`NT*` 2/2 同期・チェックポイント `cfde90c7...` |
| **G7** | [`7_total_finish/`](../7_total_finish/) | **トータル銅箔フィニッシュ**（Top GND ベタ・表裏貫通スティッチングビア・熱/EMC/銅バランス・最終銅箔ハッシュロック） | **`Frozen`** | `2026-12-03` | [7_total_finish/approval.md](../7_total_finish/approval.md)（`masafuro`）承認・凍結完了。L1/L2 1:1 アクティブ域ベタ＋39 ビア・Total DRC `0`・**最終銅箔不変ハッシュ `25b9f2cb...`** ロック確定 |
| **G8** | [`8_ux_silk/`](../8_ux_silk/) | 多角 UX レビュー・両面シルク実装・ユーザー/開発者ガイド（銅箔不変） | **`Frozen`** | `2026-12-03` | [8_ux_silk/approval.md](../8_ux_silk/approval.md)（`2026/12/03 13:36` `masafuro`）承認・凍結完了。実部品 15/15 Top(L3)＋`NT*` 2/2 Assembly(L9)・両面シルク＆3 ビュー目視検証済・`USER_GUIDE.md` 完備・`copper_lock_sha256` 不変 (`25b9f2cb...`)・Total DRC `0` 件 |
| **G9** | [`9_release/`](../9_release/) / [`release_jlcpcb/`](../release_jlcpcb/) | 製造出図・全定量ゲート・独立バイナリ監査・Bare PCB 発注パック確定 | **`Frozen`** | `2026-12-03` | [9_release/approval.md](../9_release/approval.md)（`2026/12/03 14:00` `masafuro`）最終承認・凍結完了。`verify_reducer_pads.py` **6/6 PASS**・定量検証 **11/11 PASS**・独立監査 [pcb_audit.md](../9_release/pcb_audit.md) **`PASS WITH NOTES (F:0/W:2/P:10, CLEARED)`**・`release_jlcpcb/` `SHA256SUMS.txt` OK |
| **G10** | [`10_bringup/`](../10_bringup/) | 実機受入・検証・ANDON 標準化フィードバック（製造後） | `Ready (Post-Fab)` | — | JLCPCB Bare PCB（ENIG）製造到着待ち。[bringup_checklist.md](../10_bringup/bringup_checklist.md) 準備完了（G9 `WARN` 2 件の実機確認項目を収容） |

---

## 2. G0 部品棚確定リスト（[`parts_db/parts.sqlite`](../parts_db/parts.sqlite) — 全 13 品番・13/13 実測済）

| LCSC | 区分 | MPN | パッケージ | JLCPCB Class | PDF 原本 / SHA-256 | EasyEDA ピン実測 | 本基板での役割 |
| :---: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| **`C9039`** | Connector | `2.54-2*10PStraight Header` | `Plugin,P=2.54mm` | Extended | `PASS` | 済 (`20/20`) | 20P ADX-BUS v5.0 バーティカル IDC ヘッダ（`CN0101`・THT） |
| **`C50980`** | Connector | `2.54mm 2*20PStraight Pin Header` | `Plugin,P=2.54mm` | Extended | `PASS` | 済 (`40/40`) | 2×20P ADX-BUS v5.0 ブレイクアウト（`J0201`・基本 DNP・v0 実績品） |
| **`C225520`** | Connector | `A2541WV-2x5P` | `Plugin,P=2.54mm` | Extended | `PASS` | 済 (`10/10`) | `3V3 / GND` 給電タップレール（`J0401`・各 5 穴・基本 DNP） |
| **`C89347`** | LDO | `TPS70933DBVR` | `SOT-23-5` | Extended | `PASS` | 済 (`5/5`) | Smart Zone 3.3V PoL LDO（`U0301`・30V 耐圧・150mA・1µA Iq） |
| **`C28323`** | MLCC | `CL21B105KBFNNNE` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `1µF 50V X7R` 予備検証済み MLCC（本版では `C29823` 4.7µF 採用） |
| **`C29823`** | MLCC | `1206B475K500NT` | `1206` | **Basic** | `PASS` | 済 (`2/2`) | `4.7µF 50V X7R` LDO 入出力コンデンサ（`N_C0301`, `N_C0302`） |
| **`C14663`** | MLCC | `CC0603KRX7R9BB104` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `100nF 50V X7R` LDO 出力高周波バイパス（`N_C0303`） |
| **`C4190`** | Resistor | `0603WAF2201T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `2.2kΩ 1%` I2C プルアップ（`R0201/R0202` DNP） / 5V LED 制限（`R0204`） |
| **`C25804`** | Resistor | `0603WAF1002T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `10kΩ 1%` RS-485 `P03 (UART_DE)` プルダウン（`R0203` DNP） |
| **`C21190`** | Resistor | `0603WAF1001T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `1kΩ 1%` `3V3` LED 電流制限抵抗（`R0401`） |
| **`C17477`** | Resistor | `0805W8F0000T5E` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `0Ω` 切離しジャンパ抵抗（`R0301`：`3V3` 出力切離し） |
| **`C2297`** | LED | `KT-0805G` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `VBUS` 5V 電源確認 LED（`LED0201`・緑・0805 Basic） |
| **`C2296`** | LED | `KT-0805Y` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `3V3` 電源確認 LED（`LED0401`・黄・0805 Basic） |

*(※別途 BOM 除外の論理部品として共通ライブラリ `adx_reducer_pad.elibz` v1.1.0 [`76cc94e4`] を使用)*

---

## 2.5 G2（`2_pages/`）全 4 頁凍結台帳（3M Parent 4 点 ＋ `NT*` 2 点 / 初期記名規約 100% 準拠）

| Page ID | ページフォルダ | 親部品（Ref / MPN / LCSC） | 実部品 / `NT*` | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: |
| **`S01`** | [`S01_BUS_IDC20P`](../2_pages/S01_BUS_IDC20P/) | `CN0101` `2.54-2*10PStraight Header` (`C9039`) | `1 / 0` *(BOM 0)* | **`Frozen (v1.1)`** | v1.0 PDF `F:0/W:1` ＋ v1.1 等価監査 `CLEARED` | `9beadc8b` | `2026-12-03` |
| **`S02`** | [`S02_BUS_BREAKOUT_40P`](../2_pages/S02_BUS_BREAKOUT_40P/) | `J0201` `2.54mm 2*20PStraight Pin Header` (`C50980`) | `6 / 1` (`NT0201`, BOM 0) | **`Frozen (v1.1)`** | v1.0 PDF `F:0/W:1` ＋ v1.1 等価監査 `CLEARED` | `6ff4b4f5` | `2026-12-03` |
| **`S03`** | [`S03_LDO_TPS70933`](../2_pages/S03_LDO_TPS70933/) | `U0301` `TPS70933DBVR` (`C89347`) | `5 / 1` (`NT0301`, BOM 0) | **`Frozen (v1.1)`** | v1.0 PDF `F:0/W:2` ＋ v1.1 等価監査 `CLEARED` | `8508ad77` | `2026-12-03` |
| **`S04`** | [`S04_PWR_RAIL_3V3`](../2_pages/S04_PWR_RAIL_3V3/) | `J0401` `A2541WV-2x5P` (`C225520`) | `3 / 0` *(BOM 0)* | **`Frozen (v1.1)`** | v1.0 PDF `F:0/W:2` ＋ v1.1 等価監査 `CLEARED` | `7f18908b` | `2026-12-03` |

---

## 3. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-03` | **立ち上げ** | `Prototype_CARD` 全体 | ANDON 開発（G0〜G8）第 1 号フル通し実証プロジェクトとして立ち上げ。案 B（Smart Bare Board）× 案 D（Enclosure-Ready）ハイブリッド方針を採用。 | `masafuro` |
| `2026-12-03` | **G0 仕様確定** | `concept.md` §5 | 5 設計判断（`M1〜M4` オミット、THT 独立主体＋最小電源レール、下辺 I/O Edge `2.54/5.08 mm` 兼用大径ランド帯、Smart Zone 最小構成、専用部品棚抽出構築）を合意。 | `masafuro` |
| `2026-12-03` | **G0 検収提出** | `concept.md`, `plan/`, `parts_db/` | 部品棚 12 品番（抽出 9 ＋ 新規 3・PDF 12/12 SHA 一致）・`review_export.yaml`・`g0_preflight_report.md` 完備。人間マネージャー G0 検収待ち。 | — |
| `2026-12-03` | **G0 凍結 ＆ Bridge 実測完了** | `plan/approval.md`, `parts_db/` | [plan/approval.md](approval.md) 承認受領。EasyEDA Bridge `doctor` OK（`V4.1.105`）。`3V3/GND` 給電レール用 `C225520` (`A2541WV-2x5P`) を棚へ追加し、新規 4 品番の EasyEDA ピン/フットプリント実測を完了（全 13/13 品番 100% 実測・PDF 13/13 SHA 一致）。 | `masafuro` |
| `2026-12-03` | **G1 検収提出** | `1_architecture/` | 4 頁 3M 親マニフェスト（`S01`–`S04`）・全 17 要素初期記名規約適合・2 点 `NT*`・19 ネット全パッド幅適合証明・8858 ユニバーサル/I/O Edge 幾何契約を完備。人間検収待ち。 | — |
| `2026-12-03` | **G1 凍結** | `1_architecture/approval.md` | [1_architecture/approval.md](../1_architecture/approval.md) 承認受領。G2 自律連続生成へ移行。 | `masafuro` |
| `2026-12-03` | **G2 全頁到達** | `2_pages/S01..S04` | 全 4 頁を自律連続生成・視認性 1 パス調整・独立 Read-Only PDF 監査全頁 **`FAIL: 0 (CLEARED)`**・アンドン 0 件で `Documented` 到達。バッチ検収へ提出。 | — |
| `2026-12-03` | **v1.1 正規遡及（Bare PCB 目標化）** | `concept.md`, `plan/`, `1_architecture/`, `2_pages/S01..S04` | 人間マネージャー指示（案 A）により PCBA ではなく **ENIG Bare PCB 完成目標（全 17 要素 `add_into_bom=false` / `convert_to_pcb=true`・Reference BOM 分離）** へ上流から一貫同期。全 4 頁再描画・`bom.csv` 0 データ行確認・独立 Read-Only 再監査 [v1_1_bare_pcb_audit.md](../2_pages/v1_1_bare_pcb_audit.md) **`FAIL: 0 / CLEARED`**（退行 0 件・v1.0 DNP BOM `WARN` すべて構造閉合）。G2 v1.1 バッチ検収へ提出。 | `masafuro` |
| `2026-12-03` | **G2 凍結（v1.1）** | `2_pages/approval.md` | [2_pages/approval.md](../2_pages/approval.md) 承認受領。G3 統合工程へ移行。 | `masafuro` |
| `2026-12-03` | **G3 検収提出** | `3_nets/` | 統合プロジェクト `Sandbox_ADX_Prototype_CARD_INTEGRATED` 生成（SCH DRC `strictPass=true`, 19/19 ネット, 製造 BOM `0` 行）、ANDON G3 全パッド幅事前監査（99 ピン・ブロッカー `0`・Constraint Region `0`）、PCB 17FP/6NetClass ルール注入＆読戻し 100% 一致（ライブ未配線 DRC `0`）、独立 Read-Only クロスページ監査 [cross_page_audit.md](../3_nets/cross_page_audit.md) **`PASS WITH NOTES (F:0/W:2, CLEARED)`** 完了。人間承認（`3_nets/approval.md`）待ち。 | — |
| `2026-12-03` | **G3 凍結** | `3_nets/approval.md` | [3_nets/approval.md](../3_nets/approval.md) 承認受領。G4 協働 Pre-Place（8858 禁止帯 8/8 ＋ ユニバーサル配列生成）へ移行。 | `masafuro` |
| `2026-12-03` | **G4 検収提出** | `4_preplace/` | 8858 外形・M3 4 隅・§3.1 禁止帯 8/8（ロック済）・全 17 部品・ユニバーサル自由パッド 598 点（大径 I/O Edge 52＋メイン THT 286＋左右 Top SMD 翼 260）を一括生成。配線ゼロ・ライブ非接続 PCB DRC `0` 件・全 20 列ゼロ交差・`N_C0301..03` 全点 `<= 1.60 mm` 確認済。人間 GUI 確認／`4_preplace/approval.md` 待ち。 | — |
| `2026-12-03` | **G4 凍結** | `4_preplace/approval.md` | [4_preplace/approval.md](../4_preplace/approval.md) 承認受領（GUI 修正不要・一発凍結）。G5 厳密 Net Ranking ＆ 小バッチ配線へ移行。 | `masafuro` |
| `2026-12-03` | **G5 検収提出** | `5_route/` | 厳密 `Net Ranking` (`#01→#18`) 確定・Batch 1/2 完了（全 18/18 非 GND ネット 100% Top L1・ビア 0・L2 分断 0・非 45° 0・無面取り 90° 0）・`NT0201`/`NT0301` 2/2 橋接銅同期・非接続 PCB DRC `0` 件達成。人間承認（`5_route/approval.md`）待ち。 | — |
| `2026-12-03` | **G5 凍結** | `5_route/approval.md` | [5_route/approval.md](../5_route/approval.md) 承認受領。G6 電気的フィニッシュ（GND ベタ・コプレーナガード・サーマルビア・DRC `0`・銅箔ハッシュロック）へ移行。 | `masafuro` |
| `2026-12-03` | **G6 検収提出** | `6_finish/` | Top コプレーナ GND ガード 5 本・`U0301` サーマルビア 3 本・全 SMD GND ビア・アクティブ域 L 字ソリッド L2 GND プレーン（ユニバーサル 338 穴の手はんだブリッジ回避）・`NT*` 2/2 再同期完了。**Total PCB DRC 完全 `0` 件**・全 9 ゲート PASS・銅箔基準ハッシュ `cfde90c7...` 確定。人間承認（`6_finish/approval.md`）待ち。 | — |
| `2026-12-03` | **ANDON 規則改訂（v0.4 同期）** | `ANDON_DEVELOPMENT_PCB_APPLICATION.md`, `plan/`, `6_finish/README.md` | G6 検収時の「貫通ビア不足」違和感アンドンを起点に、根源ルールを **v0.4** へ改訂。`G6: Electrical Finish（電気的フィニッシュ）` と `G7: Total Copper Finish（物理・熱・EMC・機械バランス＋最終銅箔ハッシュロック）` の 2 段階分離、および `G3 Priority Tier vs G5 空間施工順` を明文化し、以降を `G8: 8_ux_silk/`・`G9: 9_release/`・`G10: 10_bringup/` へ正規同期。 | `masafuro` |
| `2026-12-03` | **G6 凍結** | `6_finish/approval.md` | [6_finish/approval.md](../6_finish/approval.md) 承認受領。G7 トータル銅箔フィニッシュ（アクティブ域 Top GND ベタ・表裏貫通スティッチングビア・熱/EMC/銅バランス・最終ハッシュロック）へ移行。 | `masafuro` |
| `2026-12-03` | **G7 検収提出** | `7_total_finish/` | v0.4 新設 G7 完了：L1/L2 1:1 整合 L 字アクティブ域 GND ベタ＋対称表裏貫通スティッチングビア 28 本追加（総 39 ビア、最小 `0.30 mm`、`U0301` 両面放熱強化、ユニバーサル 598 パッド完全クリーン）・`NT*` 2/2 最終同期・**Total PCB DRC 完全 `0` 件**・全 11 ゲート PASS・**最終銅箔不変ハッシュ `25b9f2cb...`** 確定。人間承認（`7_total_finish/approval.md`）待ち。 | — |
| `2026-12-03` | **G7 凍結** | `7_total_finish/approval.md` | [7_total_finish/approval.md](../7_total_finish/approval.md) 承認受領（最終銅箔ハッシュ `25b9f2cb...` ロック確定）。G8 多角 UX レビュー・両面シルク実装・`USER_GUIDE.md` 作成へ移行。 | `masafuro` |
| `2026-12-03` | **G8 検収提出** | `8_ux_silk/`, `USER_GUIDE.md` | 4 ペルソナ UX レビュー・両面シルク実装（初回視覚監査で `CN0101` 耳重畳・`JLC` 枠クリップを即時是正し第 2 パスで全 3 ビュー完全クリーン化）・`USER_GUIDE.md` 完備。実部品 15/15 Top(L3)＋`NT*` 2/2 Assembly(L9)・`copper_lock_sha256` (`25b9f2cb...`) 100% 不変・Total DRC `0` 件確認済。人間承認（`8_ux_silk/approval.md`）待ち。 | — |
| `2026-12-03` | **G8 凍結** | `8_ux_silk/approval.md` | [8_ux_silk/approval.md](../8_ux_silk/approval.md)（`2026/12/03 13:36`）承認受領。最終 Gate 9（製造出図・定量バイナリ検証・独立 Read-Only PCB 監査・JLCPCB Bare PCB パック生成）へ移行。 | `masafuro` |
| `2026-12-03` | **G9 最終リリース検収提出** | `9_release/`, `release_jlcpcb/` | 原点 `(0,0)` 正規化・`copper_lock_sha256` (`25b9f2cb...`) 不変・Total DRC `0`・EasyEDA BOM `0` 行で Gerber ZIP / Ref BOM / `.epro` を出図。`verify_reducer_pads.py` **6/6 PASS**・`verify_phase9_release.py` **11/11 PASS**（実 Gerber レンダリング目視済）・隔離 Read-Only 独立監査 [pcb_audit.md](../9_release/pcb_audit.md) **`PASS WITH NOTES (F:0/W:2/P:10, CLEARED)`** 完了。`release_jlcpcb/` 構築＆`SHA256SUMS.txt` 検証済。人間最終承認（`9_release/approval.md`）待ち。 | — |
| `2026-12-03` | **G9 凍結（製造リリース確定）** | `9_release/approval.md` | [9_release/approval.md](../9_release/approval.md)（`2026/12/03 14:00`）最終承認受領（`WARN` 2 件認知済・G0〜G9 全設計リリース工程凍結完了）。JLCPCB Bare PCB（ENIG）発注可能状態到達、製造後受入向け [10_bringup/bringup_checklist.md](../10_bringup/bringup_checklist.md) を準備完了。 | `masafuro` |
