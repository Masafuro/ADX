<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 仕様・工程凍結台帳（Freeze Ledger）

- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [plan/development_plan.md](development_plan.md)（Phase 2 自律連続生成 ＆ バッチ人間検収特例）
- **Phase 2 状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`

---

## 1. 上流工程（Phase 0 / Phase 1）状態

| Phase | 対象 | 状態 | 凍結日 | 備考 |
| :-: | :--- | :-: | :-: | :--- |
| **Phase 0** | 骨格・環境確認・`spec.md` v0.7 同期 | **`Frozen`** | `2026-12-01` | MCP `doctor` OK / `parts.sqlite` OK / `adx_reducer_pad` 本版 5 デバイス認識済 / `rev6/spec.md` v0.7 同期済 |
| **Phase 1** | [`1_architecture/`](../1_architecture/)（14 頁マニフェスト・14 点 `NT*` マップ・`AUD-05/07` 差分・NetPort 契約） | **`Unfrozen (v1.2)`** | — | `masafuro` 指示（2026-12-01）により v1.2 解凍：`J101.A9/B9`（`NT103/104`）・`U101.5/6`（`NT105/106`）の 4 点 `NT*` 追加（計 14 点、Constraint Region 0 化） |

---

## 2. Phase 2（`2_pages/`）14 頁凍結台帳（3M Parent ＋ 10 点 `NT*` Reducer Pad）

> [!TIP]
> **Phase 2 全 14 頁 `Frozen`（`2026-12-01 21:01`、`masafuro` 承認：[2_pages/approval.md](../2_pages/approval.md)）**。独立 Read-Only PDF 監査 14/14 頁 `FAIL: 0 / CLEARED`、実部品 60 点・`NT*` 10 点（BOM 混入 0 件）、R9 SHA-256 100% 一致。

| Page ID | ページフォルダ | 親部品（Ref / MPN / LCSC） | 搭載 `NT*` / v3 差分 | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| **`S01`** | [`S01_EFUSE_TPS259470`](../2_pages/S01_EFUSE_TPS259470/) | `U101` `TPS259470ARPWR` (`C3662799`) | **`NT101`** (`150_025`), **`NT105/106`** (`150_030`) | **`Audited (v1.2)`** | `PASS WITH NOTES` (`F:0/W:2`, Rev 1.2) | `25f6a94b` | — |
| **`S02`** | [`S02_USB_CH342K`](../2_pages/S02_USB_CH342K/) | `U402` `CH342K` (`C2826608`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:2`) | `1cc20330` | `2026-12-01` |
| **`S03`** | [`S03_USB_COM_16P`](../2_pages/S03_USB_COM_16P/) | `J401` `UC09-0B16F00P11` (`C36936538`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:2`) | `d7d6a462` | `2026-12-01` |
| **`S04`** | [`S04_USB_COM_ESD`](../2_pages/S04_USB_COM_ESD/) | `U401` `USBLC6-2SC6` (`C2827654`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `d0714a5f` | `2026-12-01` |
| **`S05`** | [`S05_USB_COM_DET`](../2_pages/S05_USB_COM_DET/) | `U404` `SN74LVC1G17DBVR(UMW)` (`C7394021`) | **`AUD-07` 解消** (`47k/47k`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:2`) | `7ec007a2` | `2026-12-01` |
| **`S06`** | [`S06_USB_POW_6P`](../2_pages/S06_USB_POW_6P/) | `J101` `HH 6P TYPE-C (Y026X)` (`C52711237`) | **`NT103/104`** (`150_070`) | **`Audited (v1.2)`** | `PASS WITH NOTES` (`F:0/W:3`, Rev 1.2) | `6fbd818e` | — |
| **`S07`** | [`S07_LDO_TPS70933`](../2_pages/S07_LDO_TPS70933/) | `U102` `TPS70933DBVR` (`C89347`) | **`NT102`** (`150_040`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `bb940db5` | `2026-12-01` |
| **`S08`** | [`S08_SENSE_TP181A2`](../2_pages/S08_SENSE_TP181A2/) | `U201` `TP181A2-CR` (`C2902350`) | **`NT201/202`** (`150_020`), **`NT203`** (`150_025`), **`NT204`** (`040_020`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:2`, Rev 1.1) | `950adb8d` | `2026-12-01` |
| **`S09`** | [`S09_MCU_ATTINY1616`](../2_pages/S09_MCU_ATTINY1616/) | `U301` `ATTINY1616-MNR` (`C507118`) | **`NT301`** (`040_020`) ＋ **`AUD-05` 解消** (`R304 10kΩ`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`, Rev 1.1) | `b3801f66` | `2026-12-01` |
| **`S10`** | [`S10_BUS_IDC20P`](../2_pages/S10_BUS_IDC20P/) | `CN301` `2.54-2*10P直牛角` (`C9039`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `064386a1` | `2026-12-01` |
| **`S11`** | [`S11_LED_SYS`](../2_pages/S11_LED_SYS/) | `LED501` `HVRTB-3433EPX` (`C5246356`) | **`NT501/502`** (`150_025`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:2`) | `347e5120` | `2026-12-01` |
| **`S12`** | [`S12_LED_DRV_Q501`](../2_pages/S12_LED_DRV_Q501/) | `Q501` `AO3400A` (`C20917`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `a5d9f56e` | `2026-12-01` |
| **`S13`** | [`S13_LED_MCU`](../2_pages/S13_LED_MCU/) | `LED502` `HVRTB-3433EPX` (`C5246356`) | **`NT503`** (`150_025`) | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `6f132726` | `2026-12-01` |
| **`S14`** | [`S14_LED_DRV_Q502`](../2_pages/S14_LED_DRV_Q502/) | `Q502` `AO3400A` (`C20917`) | — | **`Frozen`** | `PASS WITH NOTES` (`F:0/W:1`) | `9fbc152f` | `2026-12-01` |

---

## 3. 下流工程（Phase 3 〜 Phase 5）状態

| Phase | フォルダ | スコープ | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **Phase 3** | [`3_nets/`](../3_nets/) | 統合 SCH DRC 0・`One Net, One Rule` ルール注入・3-Way BOM・独立横断監査 | **`Audited (v1.2)`** | — | v1.2 更新・Gate 2 独立再監査 **`PASS WITH NOTES` (`F:0/W:2/P:7`, `CLEARED`)** 完了：14 `NT*` / 62 ネット / 11 NetClasses / Constraint Region 0 / `NT*` BOM 0 件 / 旧 `WARN-01` 閉合 / R9 14/14 `[FRESH]` |
| **Phase 4** | [`4_preplace/`](../4_preplace/) | 配線ゼロ・8858 機構ロック・AI ↔ 人間 GUI `Lock` 協働 Pre-Place | **`Ready (v1.2)`** | — | 74/74 配置完了（人間ロック 5 点 `0.000 mm` 全ロック保全・8858 §3.1 禁止帯 8/8 保全・配線 0・未配線 DRC `0`・**全 62 ネット×244 パッド出口ブロッカー `0`**） |
| **Phase 5** | [`5_route/`](../5_route/) | 非 GND 全 61 ネット配線・`NT*` 14/14 橋接同期（Constraint Region 0・Bottom 3 大聖域保全） | **`Ready to Resume`** | — | **v1.2 適用完了**：`J101.A9/B9` (`NT103/104`)・`U101.5/6` (`NT105/106`) 設置済 → 全 62 ネット出口ブロッカー `0` で人間実配線再開可 |
| **Phase 6** | `6_finish/` | GND ベタ・全ビア（コンデンサ/リターン/サーマル/スティッチング）・放熱・ティアドロップ・シルク・最終決定論＆独立 PCB/DFM 監査（`FAIL: 0`）・製造出図 | `Open` | — | Phase 5 凍結後に着手 |

---

## 4. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-01` | **立ち上げ** | `CORE-U_v3` 全体 | PBP v3.0 実戦第 1 号プロジェクト立ち上げ（Phase 2 自律連続生成＆バッチ検収特例適用）。 | `masafuro` |
| `2026-12-01` | **Phase 1 凍結** | `1_architecture/` | アーキテクチャ契約・14 頁マニフェスト・8 点 `NT*` マップ承認。 | `masafuro` |
| `2026-12-01` | **Phase 2 全頁到達** | `2_pages/S01..S14` | 全 14 頁を自律連続生成・独立 Read-Only PDF 監査全頁 `FAIL: 0 (CLEARED)`・アンドン 0 件で `Documented` 到達。バッチ人間検収へ提出。 | — |
| `2026-12-01` | **v1.1 改訂（`3V3` 強化）** | `1_architecture/`, `S08`, `S09` | 人間レビュー指摘に基づき、`3V3` 幹線 `0.40 mm` 厳格ロックのため `NT204` (`S08`, `040_020`)・`NT301` (`S09`, `040_020`) を追加（計 10 点 `NT*`）。両頁再描画・独立 PDF 再監査 `FAIL: 0 (CLEARED)` 完了。 | `masafuro` |
| `2026-12-01` | **Phase 2 全頁凍結** | `2_pages/S01..S14` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/01 21:01`）にて全 14 頁一括承認・`Frozen` 確定。Phase 3 へ移行。 | `masafuro` |
| `2026-12-01` | **Phase 3 到達** | `3_nets/` | 14 頁統合（`Sandbox_ADX_CORE_U_v3_INTEGRATED`）・SCH DRC `strictPass=true`・9 NetClass/58 ネット注入（未配線 DRC 0）・4 点 BOM 整合（60 実部品 / 30 品番、`NT*` 0 件）・Gate 2 独立横断監査 **`FAIL: 0 / WARN: 3 (CLEARED)`** 完了。人間検収（`3_nets/approval.md`）へ提出。 | — |
| `2026-12-01` | **Phase 3 凍結** | `3_nets/` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/01 21:37`）にて承認・`Frozen` 確定。Phase 4（`4_preplace/`）へ移行。 | `masafuro` |
| `2026-12-01` | **Phase 4 凍結** | `4_preplace/` | [4_preplace/approval.md](../4_preplace/approval.md)（`2026/12/01 22:33`）にて Rev 2 協働配置（人間ロック 5 点保全・8858 §3.1 禁止帯 8/8 厳密化・70/70 配置・未配線 DRC `0`）を承認・`Frozen` 確定。 | `masafuro` |
| `2026-12-01` | **v1.2 解凍（Reducer Pad 4 点追加）** | `1_architecture/`, `S01`, `S06`, `3_nets/`, `4_preplace/` | Phase 5 実配線にて全 58 ネット×233 パッドを全数監査した結果、出口幅不足ブロッカーは **`J101.A9/B9`（`0.701 mm`, 出口 `1.15 mm`）** と **`U101.5/6`（`0.300 mm`, 出口 `0.56–0.60 mm`）** のちょうど 4 パッドのみと特定。Constraint Region を全廃し真の `One Net, One Rule` を貫徹するため、`adx_reducer_pad.elibz` v1.1.0 へ `ADX_RED_150_070`・`ADX_RED_150_030` を追加の上、`S06` に `NT103/NT104`、`S01` に `NT105/NT106` を設置する v1.2 改訂を実施（他 12 頁 `S02..S05, S07..S14` は無変更・`Frozen` 維持）。 | `masafuro` |
