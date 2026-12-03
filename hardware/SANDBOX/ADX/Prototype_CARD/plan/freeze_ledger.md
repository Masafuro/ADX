<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD 仕様・工程凍結台帳（Freeze Ledger）

- **適用フレームワーク**: **ANDON 開発（ANDON Development）**
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.3）
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](development_plan.md)
- **適用プロファイル**: `Light CARD（Dual-Mode: Bare PCB + Optional Lite PCBA）`
- **状態定義**: `Open → In Progress → Review Ready → Frozen`（G2 頁状態：`Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`）

---

## 1. 全 Gate 進捗台帳（G0 〜 G9）

| Gate | フォルダ / 正本 | スコープ（有限区画） | 状態 | 凍結日 | 備考 / ハッシュ証跡 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **G0** | [`concept.md`](../concept.md), [`plan/`](./), [`parts_db/`](../parts_db/) | 仕様 5 項目確定・部品棚 12 品番（PDF 12/12）・環境確認 | **`Review Ready`** | — | `concept.md` (`0434a6d5`)・`parts.sqlite` (`43e2db6a` / 12 品番・PDF 12/12 SHA 一致)・`adx_reducer_pad.elibz` v1.1.0 (`76cc94e4`) 確認済。※EasyEDA Bridge (`127.0.0.1:3030`) は非・常駐停止中のため、起動後に `doctor` ＆ 新規 3 品番（`C50980/C2297/C2296`）ピン実測を実施予定（[g0_preflight_report.md](g0_preflight_report.md)） |
| **G1** | `1_architecture/` | 全体契約・3M 親頁マニフェスト・初期記名規約・`NT*` マップ・ユニバーサル仕様 | `Open` | — | G0 承認後に着手 |
| **G2** | `2_pages/` | PBP 回路図自律連続生成・毎頁独立 PDF 監査・バッチ検収 | `Open` | — | — |
| **G3** | `3_nets/` | 統合 SCH・`One Net, One Rule`・パッド幅事前監査・Dual-Mode BOM・横断監査 | `Open` | — | — |
| **G4** | `4_preplace/` | 8858 禁止帯 8/8・ユニバーサル配列生成・人間 `Lock` 協働 Pre-Place（配線ゼロ） | `Open` | — | — |
| **G5** | `5_route/` | 同率なし Net Ranking・小バッチ協働配線・複雑化アンドン・`NT*` 同期 | `Open` | — | — |
| **G6** | `6_finish/` | GND ベタ・全ビア・Total DRC `0`・銅箔不変ハッシュロック | `Open` | — | — |
| **G7** | `7_ux_silk/` | 多角 UX レビュー・両面シルク実装・ユーザー/開発者ガイド（銅箔不変） | `Open` | — | — |
| **G8** | `8_release/` / `release_jlcpcb/` | 製造出図・全定量ゲート・独立バイナリ監査・Dual-Mode 発注パック確定 | `Open` | — | — |
| **G9** | `9_bringup/` | 実機受入・検証・ANDON 標準化フィードバック（製造後） | `Open` | — | — |

---

## 2. G0 部品棚確定リスト（[`parts_db/parts.sqlite`](../parts_db/parts.sqlite) — 全 12 品番）

| LCSC | 区分 | MPN | パッケージ | JLCPCB Class | PDF 原本 / SHA-256 | EasyEDA ピン実測 | 本基板での役割 |
| :---: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| **`C9039`** | Connector | `2.54-2*10PStraight Header` | `Plugin,P=2.54mm` | Extended | `PASS` | 済 (`20/20`) | 20P ADX-BUS v5.0 バーティカル IDC ヘッダ（`CN0101`・THT） |
| **`C50980`** | Connector | `2.54mm 2*20PStraight Pin Header` | `Plugin,P=2.54mm` | Extended | `PASS` | *Bridge 起動後* | 2×20P ADX-BUS v5.0 ブレイクアウト（`H0201`・基本 DNP・v0 実績品） |
| **`C89347`** | LDO | `TPS70933DBVR` | `SOT-23-5` | Extended | `PASS` | 済 (`5/5`) | Smart Zone 3.3V PoL LDO（30V 耐圧・150mA・1µA Iq） |
| **`C28323`** | MLCC | `CL21B105KBFNNNE` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `1µF 50V X7R` LDO 入力コンデンサ（`N_C*`） |
| **`C29823`** | MLCC | `1206B475K500NT` | `1206` | **Basic** | `PASS` | 済 (`2/2`) | `4.7µF 50V X7R` LDO 出力コンデンサ（`N_C*`） |
| **`C14663`** | MLCC | `CC0603KRX7R9BB104` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `100nF 50V X7R` 高周波バイパス（`N_C*`） |
| **`C4190`** | Resistor | `0603WAF2201T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `2.2kΩ 1%` I2C プルアップ（`P06/P07`） / 5V LED 電流制限 |
| **`C25804`** | Resistor | `0603WAF1002T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `10kΩ 1%` RS-485 `P03 (UART_DE)` プルダウン |
| **`C21190`** | Resistor | `0603WAF1001T5E` | `0603` | **Basic** | `PASS` | 済 (`2/2`) | `1kΩ 1%` `3V3` LED 電流制限抵抗 |
| **`C17477`** | Resistor | `0805W8F0000T5E` | `0805` | **Basic** | `PASS` | 済 (`2/2`) | `0Ω` 切離しジャンパ抵抗（`3V3` レール／ダークモード切離し） |
| **`C2297`** | LED | `KT-0805G` | `0805` | **Basic** | `PASS` | *Bridge 起動後* | `VBUS` 5V 電源確認 LED（緑・手はんだ容易な 0805 Basic） |
| **`C2296`** | LED | `KT-0805Y` | `0805` | **Basic** | `PASS` | *Bridge 起動後* | `3V3` 電源確認 LED（黄・手はんだ容易な 0805 Basic） |

*(※別途 BOM 除外の論理部品として共通ライブラリ `adx_reducer_pad.elibz` v1.1.0 [`76cc94e4`] を使用)*

---

## 3. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-03` | **立ち上げ** | `Prototype_CARD` 全体 | ANDON 開発（G0〜G8）第 1 号フル通し実証プロジェクトとして立ち上げ。案 B（Smart Bare Board）× 案 D（Enclosure-Ready）ハイブリッド方針を採用。 | `masafuro` |
| `2026-12-03` | **G0 仕様確定** | `concept.md` §5 | 5 設計判断（`M1〜M4` オミット、THT 独立主体＋最小電源レール、下辺 I/O Edge `2.54/5.08 mm` 兼用大径ランド帯、Smart Zone 最小構成、専用部品棚抽出構築）を合意。 | `masafuro` |
| `2026-12-03` | **G0 検収提出** | `concept.md`, `plan/`, `parts_db/` | 部品棚 12 品番（抽出 9 ＋ 新規 3・PDF 12/12 SHA 一致）・`review_export.yaml`・`g0_preflight_report.md` 完備。人間マネージャー G0 検収待ち。 | — |
