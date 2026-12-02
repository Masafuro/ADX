<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 仕様・工程凍結台帳（Freeze Ledger）

- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](development_plan.md)
- **Phase 2 状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`

---

## 1. 上流工程（Phase 0 / Phase 1）状態

| Phase | 対象 | 状態 | 凍結日 | 備考 |
| :-: | :--- | :-: | :-: | :--- |
| **Phase 0** | 骨格・環境確認・`spec.md` v0.7 同期 | **`Frozen`** | `2026-12-01` | MCP `doctor` OK / `parts.sqlite` OK / `adx_reducer_pad` v1.1.0（7 デバイス）認識済 / `rev6/spec.md` v0.7 同期済 |
| **Phase 1** | [`1_architecture/`](../1_architecture/)（14 頁マニフェスト・14 点 `NT*` マップ・`AUD-05/07` 差分・NetPort 契約） | **`v1.3 Synced`** | — | `masafuro` 承認（2026-12-02）：[v1_3_ref_reorg_plan.md](v1_3_ref_reorg_plan.md) に基づき全 74 部品を `[<Tag>_]<Prefix><PP><EE>` へ純粋 1:1 全単射改名（電気的 100% 等価証明済） |

---

## 2. Phase 2（`2_pages/`）14 頁凍結台帳（3M Parent 14 点 ＋ 14 点 `NT*` Reducer Pad / v1.3 記名準拠）

> [!NOTE]
> - **R2 歴史的証跡不変性の注記**: `S12_LED_DRV_Q501`・`S14_LED_DRV_Q502` のフォルダ名は、凍結済み [2_pages/approval.md](../2_pages/approval.md) のパス整合および Git 履歴保全のため **意図的に維持**（人間マネージャー承認済・案 A）。内部の 3M 親リファレンスは v1.3 規約準拠の `Q1201`・`Q1401` へ再編済。
> - **v1.3 等価性**: 全 14 頁・62 ネット・241 接続論理ピン・30 品番 / 60 実部品 BOM（`NT*` 0 リーク）は v1.2 凍結設計と 1:1 全単射で 100% 電気的等価（`verify_v13_rename_equivalence.py` 6/6 PASS）。

| Page ID | ページフォルダ | 親部品（v1.3 Ref / MPN / LCSC） | 搭載 `NT*` / 差分 | 状態 | 独立監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| **`S01`** | [`S01_EFUSE_TPS259470`](../2_pages/S01_EFUSE_TPS259470/) | `U0101` `TPS259470ARPWR` (`C3662799`) | **`N_NT0101/N_NT0102`** (`150_030`), **`NT0103`** (`150_025`) | **`v1.3 Synced`** | v1.2 PDF `F:0/W:2` ＋ v1.3 等価監査 | `fbc1dfba` | — |
| **`S02`** | [`S02_USB_CH342K`](../2_pages/S02_USB_CH342K/) | `U0201` `CH342K` (`C2826608`) | — | **`v1.3 Synced`** | v1.0 PDF `F:0/W:2` ＋ v1.3 等価監査 | `70adc869` | — |
| **`S03`** | [`S03_USB_COM_16P`](../2_pages/S03_USB_COM_16P/) | `J0301` `UC09-0B16F00P11` (`C36936538`) | — | **`v1.3 Synced`** | v1.0 PDF `F:0/W:2` ＋ v1.3 等価監査 | `4fb45f90` | — |
| **`S04`** | [`S04_USB_COM_ESD`](../2_pages/S04_USB_COM_ESD/) | `U0401` `USBLC6-2SC6` (`C2827654`) | — | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `62253ebb` | — |
| **`S05`** | [`S05_USB_COM_DET`](../2_pages/S05_USB_COM_DET/) | `U0501` `SN74LVC1G17DBVR(UMW)` (`C7394021`) | **`AUD-07` 解消** (`47k/47k`) | **`v1.3 Synced`** | v1.0 PDF `F:0/W:2` ＋ v1.3 等価監査 | `79903629` | — |
| **`S06`** | [`S06_USB_POW_6P`](../2_pages/S06_USB_POW_6P/) | `J0601` `HH 6P TYPE-C (Y026X)` (`C52711237`) | **`N_NT0601/N_NT0602`** (`150_070`) | **`v1.3 Synced`** | v1.2 PDF `F:0/W:3` ＋ v1.3 等価監査 | `fd59089d` | — |
| **`S07`** | [`S07_LDO_TPS70933`](../2_pages/S07_LDO_TPS70933/) | `U0701` `TPS70933DBVR` (`C89347`) | **`NT0701`** (`150_040`) | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `9682f863` | — |
| **`S08`** | [`S08_SENSE_TP181A2`](../2_pages/S08_SENSE_TP181A2/) | `U0801` `TP181A2-CR` (`C2902350`) | **`K_NT0801/K_NT0802`** (`150_020`), **`N_NT0803`** (`040_020`), **`NT0804`** (`150_025`) | **`v1.3 Synced`** | v1.1 PDF `F:0/W:2` ＋ v1.3 等価監査 | `a6e533bf` | — |
| **`S09`** | [`S09_MCU_ATTINY1616`](../2_pages/S09_MCU_ATTINY1616/) | `U0901` `ATTINY1616-MNR` (`C507118`) | **`N_NT0901`** (`040_020`) ＋ **`AUD-05` 解消** (`R0904 10kΩ`) | **`v1.3 Synced`** | v1.1 PDF `F:0/W:1` ＋ v1.3 等価監査 | `6eadcfd9` | — |
| **`S10`** | [`S10_BUS_IDC20P`](../2_pages/S10_BUS_IDC20P/) | `CN1001` `2.54-2*10P直牛角` (`C9039`) | — | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `f2b34c27` | — |
| **`S11`** | [`S11_LED_SYS`](../2_pages/S11_LED_SYS/) | `LED1101` `HVRTB-3433EPX` (`C5246356`) | **`NT1101/NT1102`** (`150_025`) | **`v1.3 Synced`** | v1.0 PDF `F:0/W:2` ＋ v1.3 等価監査 | `72fd4c48` | — |
| **`S12`** | [`S12_LED_DRV_Q501`](../2_pages/S12_LED_DRV_Q501/) | `Q1201` `AO3400A` (`C20917`) | *(フォルダ名 R2 保全)* | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `dc868f59` | — |
| **`S13`** | [`S13_LED_MCU`](../2_pages/S13_LED_MCU/) | `LED1301` `HVRTB-3433EPX` (`C5246356`) | **`NT1301`** (`150_025`) | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `8f4cf7cf` | — |
| **`S14`** | [`S14_LED_DRV_Q502`](../2_pages/S14_LED_DRV_Q502/) | `Q1401` `AO3400A` (`C20917`) | *(フォルダ名 R2 保全)* | **`v1.3 Synced`** | v1.0 PDF `F:0/W:1` ＋ v1.3 等価監査 | `e0bcffaa` | — |

---

## 3. 下流工程（Phase 3 〜 Phase 8）状態

| Phase | フォルダ | スコープ | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **Phase 3** | [`3_nets/`](../3_nets/) | 統合 SCH DRC 0・`One Net, One Rule` ルール注入・3-Way BOM・独立横断監査 | **`Audited (v1.3)`** | — | v1.3 同期 ＆ 独立 Read-Only 再監査 **`PASS WITH NOTES` (`F:0/W:3/P:7`, `CLEARED`)** 完了：74/74 記名規約適合・14 `NT*` / 62 ネット / 11 NetClasses / Constraint Region 0 / `NT*` BOM 0 件 / 120pc `\$4.9771` / Phase 3-4 全 8 SSOT JSON R9 14/14 `[FRESH]` |
| **Phase 4** | [`4_preplace/`](../4_preplace/) | 配線ゼロ・8858 機構ロック・AI ↔ 人間 GUI `Lock` 協働 Pre-Place | **`Ready (v1.3)`** | — | 74/74 座標 `max drift 0.0000mm` 保全・人間ロック 5 点（`CN1001, J0301, J0601, LED1101, LED1301`）`0.000mm` 保全・8858 §3.1 禁止帯 8/8 保全・試行トラック/ビア 0 化・非接続 DRC `0` |
| **Phase 5** | [`5_route/`](../5_route/) | 非 GND 全 61 ネット配線・`NT*` 14/14 橋接同期（Constraint Region 0・Bottom 3 大聖域保全） | **`Frozen`** | `2026-12-02` | [5_route/approval.md](../5_route/approval.md)（`2026/12/02 18:37`）承認・凍結完了：61/61 非 GND 完了・14/14 `NT*` 同期・非 Conn DRC `0`・450 トラック / 49 ビア（Top `83.1%`）・USB 差動差 `0.595 mm`・ケルビン差 `0.018 mm`・人間 Lock 5/5 `0.000 mm`・R9 `[FRESH]`。感想戦：[phase5_route_retrospective.md](../report/phase5_route_retrospective.md) |
| **Phase 6** | [`6_finish/`](../6_finish/) | 電気的フィニッシュ（案 A：Bottom＋Top 全面 GND ベタ・61 GND パッド全接続・サーマル/リターン/スティッチングビア・`NT*` 再同期・DRC 完全 `0`） | **`Frozen`** | `2026-12-02` | [6_finish/approval.md](../6_finish/approval.md)（`2026/12/02 19:17`）承認・凍結完了：62/62 ネット完全接続・Total DRC `0`・14/14 `NT*` 同期・503 トラック / 149 ビア・13/13 ゲート PASS・R9 `[FRESH]`・銅箔不変ハッシュ `1c21f18b` 確定 |
| **Phase 7** | [`7_silk/`](../7_silk/) | シルク設計・製造出図（Gerber/Drill/BOM/CPL）・`verify_reducer_pads.py` 全 7 項目 PASS・独立 PCB/DFM 敵対監査 | **`Frozen`** | `2026-12-02` | [7_silk/approval.md](../7_silk/approval.md)（`2026/12/02 20:54`）承認・凍結完了：Hero 16/Asm 58 仕分け・Top/Bottom シルク実実装・原点 `(0,0)` 正規化・`verify_reducer_pads.py` 7/7 PASS・製造ゲート 11/11 PASS・銅箔不変 `1c21f18b`・独立監査 [pcb_audit.md](../7_silk/pcb_audit.md)（`PCB-AUD-06` 案 A 公式 Waiver 受領） |
| **Phase 8** | [`8_UX/`](../8_UX/) | 最終工程：エンドユーザー UX 多角検討（初回起動・操作性・安全/誤配線防止・FW/開発者体験・ユーザードキュメント・シルク過不足最終点検 ＆ JLCPCB 発注パッケージ確定） | **`Approved & Released`** | `2026-12-02` | `masafuro` 最終承認完了：UX シルク改訂（`DATA ONLY` / `5V 2A IN` / `MCU LED (PB4)` / `SYS LED (G/B/R)` / `CH0:UPDI(PA0) CH1:UART(PB2/3)` / `PA7:1.0V/A`・`PA5:0.5V/V`）を銅箔不変 (`1c21f18b`)・DRC `0`・7/7＆11/11 全ゲート PASS で反映済。[USER_GUIDE.md](../8_UX/USER_GUIDE.md)・[DEVELOPER_REFERENCE.md](../8_UX/DEVELOPER_REFERENCE.md)・[UX_SILK_DELTA.md](../8_UX/UX_SILK_DELTA.md) ＆ 最終発注 3 点セット [release_jlcpcb/](../release_jlcpcb/) 完備 |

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
| `2026-12-01` | **v1.2 解凍（Reducer Pad 4 点追加）** | `1_architecture/`, `S01`, `S06`, `3_nets/`, `4_preplace/` | Phase 5 実配線にて全 58 ネット×233 パッドを全数監査した結果、出口幅不足ブロッカーは `J101.A9/B9`・`U101.5/6` の 4 パッドのみと特定。Constraint Region を全廃するため `adx_reducer_pad.elibz` v1.1.0 へ `ADX_RED_150_070`・`ADX_RED_150_030` を追加し、`S06`/`S01` へ計 4 点 `NT*` を設置（計 14 点 `NT*`）。独立再監査 **`FAIL: 0 / CLEARED`**。 | `masafuro` |
| `2026-12-02` | **v1.3 再編（PBP 記名規約 v1.0 適用）** | 全 14 頁・`1_`〜`5_`・`Sandbox_ADX_CORE_U_v3_INTEGRATED` | Phase 5A P0 試行配線レビューの知見に基づき、PBP 標準記名規約 [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（`[<Tag>_]<Prefix><PP><EE>`：`N_` 直近 19 点 / `K_` ケルビン 2 点 / 親 `EE=01` 14 点）を制定し、全 74 部品を純粋 1:1 全単射でインプレース改名（[v1_3_ref_reorg_plan.md](v1_3_ref_reorg_plan.md)・推奨案 A×4 承認）。試行トラック 38 本・ビア 2 個をクリーン消去、全 74 PCB 座標 `max drift 0.0000mm`・人間ロック 5 点・8858 禁止帯 8/8 保全、`S12_LED_DRV_Q501`/`S14_LED_DRV_Q502` フォルダ名 R2 保全。 | `masafuro` |
| `2026-12-02` | **Phase 5 凍結** | `5_route/` | [5_route/approval.md](../5_route/approval.md)（`2026/12/02 18:37`）にて承認・`Frozen` 確定。非 GND 全 61/61 本配線完了（450 トラック・49 ビア・Top `83.1%`・非 Conn DRC `0`）・14/14 `NT*` 橋接同期済・R9 `[FRESH]`。感想戦＆ノウハウを [phase5_route_retrospective.md](../report/phase5_route_retrospective.md) に整理完了。Phase 6（`6_finish/`）へ移行。 | `masafuro` |
| `2026-12-02` | **Phase 6 凍結** | `6_finish/` | [6_finish/approval.md](../6_finish/approval.md)（`2026/12/02 19:17`）にて承認・`Frozen` 確定。案 A（Bottom＋Top 全面 GND ベタ）・全 62/62 ネット接続・503 トラック / 149 ビア・14/14 `NT*` 橋接再同期・Total DRC `0`・13/13 ゲート PASS・銅箔不変ハッシュ `1c21f18b` 確定。Phase 7（`7_silk/`）へ移行。 | `masafuro` |
| `2026-12-02` | **Phase 7 完了・Phase 8 新設** | `7_silk/`, `8_UX/` | Phase 7 シルク実装・製造データ一式出力・`verify_reducer_pads.py` 7/7 PASS・製造ゲート 11/11 PASS・独立 Read-Only 監査（[7_silk/pcb_audit.md](../7_silk/pcb_audit.md)）完了。`PCB-AUD-06`（MCU 周囲の低速/DC L2 ジャンパ 9 箇所 `>= 5 mm`）を案 A（公式 Waiver）で受領し Phase 7 を完了。続けて最終工程 **Phase 8（`8_UX/`：エンドユーザー UX 多角検討・ドキュメント・シルク最終点検）** を新設。 | `masafuro` |
| `2026-12-02` | **全 8 工程完了・最終出図凍結** | `7_silk/`, `8_UX/`, `release_jlcpcb/` | [7_silk/approval.md](../7_silk/approval.md)（`2026/12/02 20:54`）および Phase 8 最終承認受領。UX シルク改訂反映済の JLCPCB 発注用 3 点セット（`1_ADX_CORE_U_v3_gerber.zip` / `2_ADX_CORE_U_v3_bom.csv` / `3_ADX_CORE_U_v3_cpl.csv`）・最終 `.epro` アーカイブ・`SHA256SUMS.txt`・発注手順書を [release_jlcpcb/](../release_jlcpcb/) に確定。全工程完了。 | `masafuro` |
