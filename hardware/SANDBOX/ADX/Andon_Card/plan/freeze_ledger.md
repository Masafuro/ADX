<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD 仕様・工程凍結台帳（Freeze Ledger）

- **適用フレームワーク**: **ANDON 開発（ANDON Development）**
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](development_plan.md)
- **適用プロファイル**: `Full PCBA`（2 層 FR4 1.6 mm 1 oz / JLCPCB 5 枚 PCBA 発注レディ）
- **状態定義**: `Open → In Progress → Review Ready → Frozen`（G2 頁状態：`Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`）

---

## 1. 全 Gate 進捗台帳（G0 〜 G10）

| Gate | フォルダ / 正本 | スコープ（有限区画） | 状態 | 凍結日 | 備考 / ハッシュ証跡 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **G0** | [`concept.md`](../concept.md), [`plan/`](./), [`parts_db/`](../parts_db/) | 仕様確定・専用部品棚 42 品番（PDF 42/42・実測 42/42・異常 0）・環境プリフライト | **`v2.1 Synced`** | `2026-12-03` | [plan/approval.md](approval.md)（`2026/12/03 18:50` `masafuro`）凍結完了 ＋ G2 アンドン承認で `C7843`・`C2843785`（v2.0）・`C174327`（v2.1）計 3 品番追加（42/42 異常 `0`） |
| **G1** | [`1_architecture/`](../1_architecture/) | 全体契約 v2.1・16 頁 3M 親マニフェスト・78 実部品・4 点 `NT*`・3 段パトライト＋保護 LDO 契約 | **`v2.1 Synced`** | `2026-12-03` | [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/03 19:03`）＋ G2 アンドン承認により v2.1 同期（`SN74LVC1T45`＋1 列 3 段 `XL-5050RGBC-2812B`＋`S16` `TPS7B6950DBVR`・全 16 頁連番） |
| **G2** | [`2_pages/`](../2_pages/) | PBP 回路図自律連続生成（`S01`–`S16`）・毎頁独立 Read-Only PDF 監査・バッチ人間検収 | **`Frozen`** | `2026-12-03` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/03 22:01` `masafuro`）承認・凍結完了。全 16/16 頁 `CLEARED` (`FAIL: 0`)・[phase2_batch_review.md](../report/phase2_batch_review.md) 完備 |
| **G3** | [`3_nets/`](../3_nets/) | 統合 SCH・`One Net, One Rule`・全パッド幅事前監査・3-Way BOM・Priority Tier・独立横断監査 | **`Frozen`** | `2026-12-03` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/03 23:34` `masafuro`）承認・凍結完了。統合 SCH `strictPass=true`・243 ピンパッド幅監査 `PASS`・3-Way BOM 78 点/36 品番・独立監査 `CLEARED` |
| **G4** | [`4_preplace/`](../4_preplace/) | 8858 禁止帯 8/8・`M1〜M4`・光柱 NPTH 穴・`BMC` 絶縁障壁・人間 `Lock` 協働 Pre-Place（配線ゼロ） | **`Review Ready`** | — | 全 82 部品配置・6 NPTH 穴・11 多層禁止帯/BMC モート・**Live PCB DRC `0` 件**・配線ゼロ・[`4_preplace/README.md`](../4_preplace/README.md) 検収提出済 |
| **G5** | `5_route/` | 同率なし Net Ranking・小バッチ協働配線（差動/水晶/電源聖域保全）・`NT*` 同期 | `Open` | — | G4 凍結後着手 |
| **G6** | `6_finish/` | **電気的フィニッシュ**（Bottom 基準 GND・絶縁帯抜・専用ビア・コプレーナガード・Total DRC `0`） | `Open` | — | G5 凍結後着手 |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（Top ベタ・貫通ビア・熱/EMC/銅バランス・最終銅箔ハッシュロック） | `Open` | — | G6 凍結後着手 |
| **G8** | `8_ux_silk/` | 多角 UX レビュー・縦置き正立両面シルク・`USER_GUIDE` / `DEVELOPER_REFERENCE`（銅箔不変） | `Open` | — | G7 凍結後着手 |
| **G9** | `9_release/` / `release_jlcpcb/` | 製造出図・全定量ゲート・独立バイナリ/PCBA 監査・JLCPCB 発注パック確定 | `Open` | — | G8 凍結後着手 |
| **G10** | `10_bringup/` | 実機受入・通電/LAN/LED/SW/BMC 実測・3D 光柱フィッティング（製造後） | `Open` | — | G9 製造発注後 |

---

## 2. G0 部品棚確定リスト（[`parts_db/parts.sqlite`](../parts_db/parts.sqlite) — 全 42 品番・42/42 PDF＆実測済・異常 0）

### 2.1 主要 IC・コネクタ・能動・保護部品（20 品番）

| LCSC | 区分 | MPN | パッケージ | Class | 在庫 | 温度 (℃) | Pins (S/P) | 本基板での役割 |
| :---: | :--- | :--- | :--- | :-: | ---: | :---: | :-: | :--- |
| **`C9039`** | Connector | `2.54-2*10PStraight Header` | `Plugin,P=2.54mm` | Extended | 25,943 | `-55..105` | `20/20` | 20P ADX-BUS v5.0 IDC ヘッダ（`CORE-U` 流用） |
| **`C32843`** | Ethernet | `W5500` | `LQFP-48_7x7` | Extended | 19,976 | `-40..85` | `48/48` | 有線 Ethernet コントローラ（SPI 5MHz） |
| **`C9006`** | Crystal | `X322525MOB4SI` | `SMD3225-4P` | **Basic** | 401,103 | `-40..85` | `4/4` | `W5500` 用 25MHz 12pF 水晶（±10ppm） |
| **`C12074`** | Connector | `HR911105A` | `Plugin` | Extended | 127,965 | `0..70` | `14/14` | マグネット内蔵 RJ45（Link/Act LED・ボブスミス内蔵） |
| **`C191884`** | DCDC | `TPS54202DDCR` | `SOT-23-6` | Extended | 86,460 | `-40..125` | `6/6` | 28V 2A 同期整流 Buck（`VBUS → Card 3.3V`） |
| **`C174327`** | LDO | `TPS7B6950DBVR` | `SOT-23-5` | Extended | 9,697 | `-40..105` | `5/5` | `VBUS_LED` 専用 40V/45V 耐圧 5.0V/150mA 保護 LDO（`SMF12A` 協調、v2.1 追加） |
| **`C98364`** | Inductor | `WPN4020H100MT` | `SMD,4x4mm` | Extended | 32,149 | `-40..125` | `2/2` | Buck 用 `10 µH` シールドインダクタ（2A rms / 3.5A sat） |
| **`C74333`** | FerriteBead | `PZ1608U221-1R4TF` | `0603` | Extended | 36,282 | `-55..125` | `2/2` | `W5500` `AVDD` 分離フェライトビーズ（220Ω / 1.4A） |
| **`C5947`** | Logic | `74HC595D,118` | `SO-16` | **Basic** | 353,035 | `-40..125` | `16/16` | *(v1.x 未使用：v2.0 で `C7843` へ置換)* |
| **`C5246356`** | LED | `HVRTB-3433EPX` | `SMD-6P,3.4x3.3` | Extended | 8,328 | `-40..110` | `6/6` | *(v1.x 未使用：v2.0 で `C2843785` へ置換)* |
| **`C7843`** | LevelShifter | `SN74LVC1T45DBVR` | `SOT-23-6` | Extended | 225,803 | `-40..85` | `6/6` | `3.3V→5V` デュアル電源レベルシフタ（両側 `I_off` 絶縁、v2.0 追加） |
| **`C2843785`** | LED | `XL-5050RGBC-2812B` | `SMD5050-4P` | Extended | 403,575 | `-40..85` | `4/4` | 1 列 3 段パトライト 5050 フルカラー RGB LED（`3.5〜5.5V`, `4kHz` PWM、v2.0 追加） |
| **`C20917`** | MOSFET | `AO3400A` | `SOT-23` | **Basic** | 1,279,406 | `-55..150` | `3/3` | LED 6ch・ブザー・フォトMOS ローサイド駆動（`CORE-U` 流用） |
| **`C94599`** | Buzzer | `MLT-8530` | `SMD,8.5x8.5mm` | Extended | 88,944 | `-20..70` | `4/4` | 電磁パッシブブザー（Card 3.3V 駆動・2.7kHz） |
| **`C124205`** | Diode | `BAT54WS-7-F` | `SOD-323` | Extended | 43,176 | `-65..150` | `2/2` | `MLT-8530` フライバックダイオード（`CORE-U` 流用） |
| **`C2898709`** | Connector | `DB142R-5.08-2P-GN` | `Push-Pull,5.08` | Extended | 299,227 | `-40..105` | `2/4` | `5.08 mm` 2P スプリング端子台 × 2（`EXT_SW` / `BMC_OUT`） |
| **`C194713`** | PhotoMOS | `KAQY212A` | `SMD-4P` | Extended | 16,895 | `-40..85` | `4/4` | 絶縁 BMC 出力フォトMOS（3.75kV / 60V / 400mA） |
| **`C178259`** | TVS | `SMF12A` | `SOD-123FL` | Extended | 41,806 | `-55..150` | `2/2` | `VBUS` 入口サージ保護 12V TVS（`CORE-U` 流用） |
| **`C51450`** | ESD | `PESD3V3L1BA,115` | `SOD-323` | Extended | 25,716 | `-65..150` | `2/2` | `EXT_SW` (`P01`) 3.3V 双方向 ESD 保護 |
| **`C353287`** | TVS | `SMF33CA` | `SOD-123FL` | Extended | 54,518 | `-55..150` | `2/2` | `BMC_OUT` 絶縁側 33V 双方向 TVS（`Vc=53.3V < 60V`） |

### 2.2 受動部品群（22 品番：うち 19 品番 JLCPCB Basic）

| 区分 | LCSC 品番一覧（値 / パッケージ / Class） |
| :--- | :--- |
| **MLCC（9 品番）** | `C1647` (`18pF C0G 0603` Basic), `C1676` (`56pF C0G 0603` Ext), `C9196` (`1nF 2kV 1206` Basic), `C57112` (`10nF 50V 0603` Basic), `C14663` (`100nF 50V 0603` Basic), `C28323` (`1µF 50V 0805` Basic), `C29823` (`4.7µF 50V 1206` Basic), `C15850` (`10µF 25V 0805` Basic), `C45783` (`22µF 25V 0805` Basic) |
| **抵抗（13 品番）** | `C17477` (`0Ω 0805` Basic), `C269902` (`49.9Ω 1% 0603` Ext), `C22775` (`100Ω 0603` Basic), `C22808` (`150Ω 0603` Basic), `C21190` (`1kΩ 0603` Basic), `C4190` (`2.2kΩ 0603` Basic), `C25804` (`10kΩ 0603` Basic), `C22865` (`12.4kΩ 1% 0603` Ext), `C31850` (`22kΩ 0603` Basic), `C4216` (`33kΩ 0603` Basic), `C25819` (`47kΩ 0603` Basic), `C25803` (`100kΩ 0603` Basic), `C22935` (`1MΩ 0603` Basic) |

*(※ 別途 BOM 除外論理部品として共通ライブラリ `adx_reducer_pad.elibz` v1.1.0 [`76cc94e4`] を使用)*

---

## 3. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-03` | **立ち上げ** | `Andon_Card` 全体 | ADX 1st ONE 実用拡張カード ＆ ANDON 開発 v0.4（`Full PCBA` プロファイル）第 1 号プロジェクトとして立ち上げ。 | 人間ディレクター |
| `2026-12-03` | **G0 仕様確定 ＆ 計画立案** | `concept.md`, `plan/development_plan.md`, `plan/freeze_ledger.md` | [concept.md](../concept.md) §6 の 6 項目すべてについて推奨案 ★A を採用確定。ANDON v0.4（G0〜G10）に準拠した開発計画書および凍結台帳を初期作成。 | 人間ディレクター |
| `2026-12-03` | **G0 部品選定アンドン解決** | `parts_db/`, `concept.md` | 温度定格・在庫・コスト・絶縁耐圧のトレードオフ 4 点についてアンドン停止 → **①A (`HR911105A`)・②A (`MLT-8530` 3.3V 駆動)・③A (`TPS54202DDCR`)・④B (`KAQY212A` 3.75kV 絶縁 / `DC 30V 300mA` 定格)** を合意確定。 | 人間ディレクター |
| `2026-12-03` | **G0 検収提出** | `concept.md`, `plan/`, `parts_db/` | 専用部品棚 39 品番構築完了（抽出 15 ＋ 新規 24・原本 PDF 39/39 SHA 一致・EasyEDA ピン/フットプリント/3D 39/39 実測完了・`export-review` 異常 `0`）。[g0_preflight_report.md](g0_preflight_report.md) 完備。 | — |
| `2026-12-03` | **G0 凍結** | `plan/approval.md` | [plan/approval.md](approval.md)（`2026/12/03 18:50`）承認受領・G0 凍結完了。G1（`1_architecture/`）へ移行。 | `masafuro` |
| `2026-12-03` | **G1 検収提出** | `1_architecture/` | 21 頁 3M 親マニフェスト（`S01`–`S21`）・全 99 要素（実部品 95 ＋ `NT*` 4）初期記名規約適合（`N_` 32.3%）・WIZnet 公式 `W5500` Separate-CT 回路＆TI Table 2 準拠・全ネットパッド幅事前適合証明（Constraint Region 0）・2 層 EMC/絶縁聖域契約を完備。 | — |
| `2026-12-03` | **G1 凍結** | `1_architecture/approval.md` | [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/03 19:03`）承認受領・G1 凍結完了。G2（`2_pages/` 自律連続生成＆独立 PDF 監査）へ移行。 | `masafuro` |
| `2026-12-03` | **G1 v1.1 同期（案 A 承認）** | `1_architecture/` | G2 事前チェックでの 3M Parent 厳格則アンドン（`DB142R-5.08-2P-GN` PCB 4P の `S20` 2 親衝突）および `MLT-8530` ダミーピン実測確定に伴い、`S22_IO_BMC_OUT`（親 `J2201` ＋ `N_D2201`）を独立頁として分離（全 22 頁・95 実部品・4 `NT*`・電気等価）し `BZ1701.3/.4` を NC 確定。 | `masafuro` |
| `2026-12-03` | **G2 アンドン → v2.0 構造転換** | `concept.md`, `parts_db/`, `1_architecture/`, `2_pages/` | G2 独立 Read-Only PDF 監査で `S06` (`OE#` RC `Δt/ΔV` 違反) および `S07`〜`S10` (`0603` 抵抗発熱) を検出しアンドン停止。構造見直しの結果、人間承認のもと **TI `SN74LVC1T45DBVR` (`C7843`) ＋ 1 列 3 段パトライト `XL-5050RGBC-2812B` (`C2843785` × 3)** へ転換（全 15 頁 `S01`–`S15`・75 実部品・`W5500` SPI 完全専有・`BMC` 定格 `MAX DC 30V / 250mA` 整合）。`S02`–`S05` 監査 `CLEARED` 資産は無改変維持。 | 人間ディレクター |
| `2026-12-03` | **G2 アンドン → v2.1 保護協調解決（案 A 承認）** | `concept.md`, `parts_db/`, `1_architecture/`, `2_pages/` | v2.0 独立監査で 14/15 頁 `CLEARED`、`S01` のみ `FAIL-S01-01`（`SMF12A` `Vc=19.9V` vs `VBUS` 直結 5.5V/6.5V 部品）を検出しアンドン停止。人間承認のもと **`S16_LDO_LED5V`（TI `TPS7B6950DBVR` `C174327`, 40V/45V AMR, 5.0V/150mA）** を独立 1 頁追加（全 16 頁 `S01`–`S16`・78 実部品・4 `NT*`・22 NC）。`S01`/`S06`/`S16` 再監査を含め **全 16/16 頁 `CLEARED` (`FAIL: 0`)** 達成。 | 人間ディレクター |
| `2026-12-03` | **G2 凍結** | `2_pages/approval.md` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/03 22:01`）承認受領・G2 全 16 頁凍結完了。G3（`3_nets/` 統合・パッド幅事前監査・3-Way BOM・独立横断監査）へ移行。 | `masafuro` |
| `2026-12-03` | **G3 検収提出** | `3_nets/` | 全 16 頁統合 SCH (`strictPass=true`, 50/50 ネット)・243 ピン全数パッド幅事前監査 `PASS`（Constraint Region `0`）・EasyEDA Pro PCB 11 NetClass/2 差動ペア実注入（Live Pad DRC `0`）・3-Way BOM ロック（78 実部品 / 36 ユニーク品番 / `NT*` 0）・独立横断監査 **`CLEARED` (`FAIL: 0 / WARN: 3`)** 完了。[`3_nets/README.md`](../3_nets/README.md) にて人間検収提出。 | — |
| `2026-12-03` | **G3 凍結** | `3_nets/approval.md` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/03 23:34`）承認受領・G3 凍結完了（`WARN-P3-03-A` は案 1 承認、`WARN-P3-03-B` `BMC_ISO >= 2.0mm` は G4 で L1/L2 絶縁障壁＋Net-by-Net 強制）。G4（`4_preplace/`）へ移行。 | `masafuro` |
| `2026-12-03` | **G4 検収提出** | `4_preplace/` | 8858 外形・M3×4 ＋ 光柱 NPTH×2（6/6）・8858 §3.1 多層禁止帯 8/8 ＋ `BMC_ISO` `>=2.0mm` 多層絶縁モート 3/3（計 11/11 全 Locked）・全 82 フットプリント配置（Hard アンカー 7 点 Locked・配線/ビア/ベタ `0`・Gate 3 ルール 11/11・2/2 保全・**Live PCB DRC `0` 件**・非 GND MST `855.8 mm`）。[`4_preplace/README.md`](../4_preplace/README.md) にて人間検収・Lock 協働提出。 | — |

---

## 4. G2 全 16 頁 監査・ハッシュ台帳（`Frozen` — `2026/12/03 22:01` `masafuro` 承認済）

| Page | フォルダ | 親部品 | 実部品 | `NT*` | `sheet.json` SHA8 | 独立監査判定 | `FAIL / WARN / PASS` | 状態 |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| **S01** | [`S01_BUS_IDC20P`](../2_pages/S01_BUS_IDC20P/README.md) | `CN0101` `2.54-2*10P Header` | 3 | 0 | `ac0d3ead` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **S02** | [`S02_BUCK_TPS54202`](../2_pages/S02_BUCK_TPS54202/README.md) | `U0201` `TPS54202DDCR` | 11 | 1 | `804cd114` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **S03** | [`S03_ETH_W5500`](../2_pages/S03_ETH_W5500/README.md) | `U0301` `W5500` | 15 | 2 | `a22a6fe0` | `PASS WITH NOTES` | `0 / 2 / 5` | `Documented` |
| **S04** | [`S04_XTAL_25MHZ`](../2_pages/S04_XTAL_25MHZ/README.md) | `Y0401` `X322525MOB4SI` | 5 | 0 | `12ff2d55` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **S05** | [`S05_RJ45_HR911105A`](../2_pages/S05_RJ45_HR911105A/README.md) | `J0501` `HR911105A` | 10 | 0 | `31932075` | `PASS WITH NOTES` | `0 / 2 / 5` | `Documented` |
| **S06** | [`S06_LVL_SN74LVC1T45`](../2_pages/S06_LVL_SN74LVC1T45/README.md) | `U0601` `SN74LVC1T45DBVR` | 7 | 0 | `4bd9c73f` | **`PASS`** | **`0 / 0 / 7`** | `Documented` |
| **S07** | [`S07_LED1_TOP`](../2_pages/S07_LED1_TOP/README.md) | `LED0701` `XL-5050RGBC-2812B` | 2 | 0 | `a272e67f` | `PASS WITH NOTES` | `0 / 4 / 3` | `Documented` |
| **S08** | [`S08_LED2_MID`](../2_pages/S08_LED2_MID/README.md) | `LED0801` `XL-5050RGBC-2812B` | 2 | 0 | `d4150698` | `PASS WITH NOTES` | `0 / 4 / 3` | `Documented` |
| **S09** | [`S09_LED3_BTM`](../2_pages/S09_LED3_BTM/README.md) | `LED0901` `XL-5050RGBC-2812B` | 2 | 0 | `8093a41c` | `PASS WITH NOTES` | `0 / 4 / 3` | `Documented` |
| **S10** | [`S10_BUZZER_MLT8530`](../2_pages/S10_BUZZER_MLT8530/README.md) | `BZ1001` `MLT-8530` | 3 | 0 | `a6732026` | `PASS WITH NOTES` | `0 / 2 / 5` | `Documented` |
| **S11** | [`S11_DRV_BUZZER`](../2_pages/S11_DRV_BUZZER/README.md) | `Q1101` `AO3400A` | 3 | 0 | `46b19c58` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **S12** | [`S12_IO_EXT_SW`](../2_pages/S12_IO_EXT_SW/README.md) | `J1201` `DB142R-5.08-2P-GN` | 5 | 0 | `8fec271c` | `PASS WITH NOTES` | `0 / 2 / 5` | `Documented` |
| **S13** | [`S13_BMC_PHOTOMOS`](../2_pages/S13_BMC_PHOTOMOS/README.md) | `U1301` `KAQY212A` | 2 | 0 | `911d7786` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **S14** | [`S14_DRV_BMC`](../2_pages/S14_DRV_BMC/README.md) | `Q1401` `AO3400A` | 3 | 0 | `77642283` | **`PASS`** | **`0 / 0 / 7`** | `Documented` |
| **S15** | [`S15_IO_BMC_OUT`](../2_pages/S15_IO_BMC_OUT/README.md) | `J1501` `DB142R-5.08-2P-GN` | 2 | 0 | `7d91762f` | **`PASS`** | **`0 / 0 / 7`** | `Documented` |
| **S16** | [`S16_LDO_LED5V`](../2_pages/S16_LDO_LED5V/README.md) | `U1601` `TPS7B6950DBVR` | 3 | 1 | `d5137df2` | `PASS WITH NOTES` | `0 / 1 / 6` | `Documented` |
| **合計** | **全 16 頁** | **36 使用品番（棚 42 品番中）** | **78** | **4** | — | **16/16 `CLEARED`** | **`FAIL: 0` (全頁)** | **`Frozen`** |
