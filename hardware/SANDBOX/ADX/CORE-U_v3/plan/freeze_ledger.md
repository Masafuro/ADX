<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 仕様・工程凍結台帳（Freeze Ledger）

- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [plan/development_plan.md](development_plan.md)（Phase 2 自律連続生成 ＆ バッチ人間検収特例）
- **Phase 2 状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`
  - *(自律連続生成の到達上限は `Documented`。`Frozen` は人間マネージャーによる `approval.md` 発行時のみ)*

---

## 1. 上流工程（Phase 0 / Phase 1）状態

| Phase | 対象 | 状態 | 凍結日 | 備考 |
| :-: | :--- | :-: | :-: | :--- |
| **Phase 0** | 骨格・環境確認・`spec.md` v0.7 同期 | **`Frozen`** | `2026-12-01` | MCP `doctor` OK / `parts.sqlite` OK / `adx_reducer_pad` 本版 5 デバイス認識済 / `rev6/spec.md` v0.7 同期済 |
| **Phase 1** | [`1_architecture/`](../1_architecture/)（14 頁マニフェスト・8 点 `NT*` マップ・`AUD-05/07` 差分・NetPort 契約） | **`Frozen`** | `2026-12-01` | 人間承認済（[1_architecture/approval.md](../1_architecture/approval.md) / `masafuro` `2026/12/01 19:37`） |

---

## 2. Phase 2（`2_pages/`）14 頁凍結台帳（3M Parent ＋ `NT*` Reducer Pad）

> [!NOTE]
> **全 14 頁が `Documented` 到達（独立 PDF 監査 14/14 頁 `FAIL: 0 / CLEARED`、アンドン停止 0 件、`NT*` BOM 混入 0 件、`sheet.json` SHA-256 100% 一致）**。現在、人間マネージャーによる **バッチ検収 ＆ `approval.md` 発行待ち**（[report/phase2_batch_review.md](../report/phase2_batch_review.md)）。

| Page ID | ページフォルダ | 親部品（Ref / MPN / LCSC） | 搭載 `NT*` / v3 差分 | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| **`S01`** | [`S01_EFUSE_TPS259470`](../2_pages/S01_EFUSE_TPS259470/) | `U101` `TPS259470ARPWR` (`C3662799`) | **`NT101`** (`150_025`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `947bb05e` | — |
| **`S02`** | [`S02_USB_CH342K`](../2_pages/S02_USB_CH342K/) | `U402` `CH342K` (`C2826608`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:2`) | `1cc20330` | — |
| **`S03`** | [`S03_USB_COM_16P`](../2_pages/S03_USB_COM_16P/) | `J401` `UC09-0B16F00P11` (`C36936538`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:2`) | `d7d6a462` | — |
| **`S04`** | [`S04_USB_COM_ESD`](../2_pages/S04_USB_COM_ESD/) | `U401` `USBLC6-2SC6` (`C2827654`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `d0714a5f` | — |
| **`S05`** | [`S05_USB_COM_DET`](../2_pages/S05_USB_COM_DET/) | `U404` `SN74LVC1G17DBVR(UMW)` (`C7394021`) | **`AUD-07` 解消** (`47k/47k`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:2`) | `7ec007a2` | — |
| **`S06`** | [`S06_USB_POW_6P`](../2_pages/S06_USB_POW_6P/) | `J101` `HH 6P TYPE-C (Y026X)` (`C52711237`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:3`) | `e7bf1ff7` | — |
| **`S07`** | [`S07_LDO_TPS70933`](../2_pages/S07_LDO_TPS70933/) | `U102` `TPS70933DBVR` (`C89347`) | **`NT102`** (`150_040`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `bb940db5` | — |
| **`S08`** | [`S08_SENSE_TP181A2`](../2_pages/S08_SENSE_TP181A2/) | `U201` `TP181A2-CR` (`C2902350`) | **`NT201/202`** (`150_020`), **`NT203`** (`150_025`), **`NT204`** (`040_020`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:2`, Rev 1.1) | `950adb8d` | — |
| **`S09`** | [`S09_MCU_ATTINY1616`](../2_pages/S09_MCU_ATTINY1616/) | `U301` `ATTINY1616-MNR` (`C507118`) | **`NT301`** (`040_020`) ＋ **`AUD-05` 解消** (`R304 10kΩ`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`, Rev 1.1) | `b3801f66` | — |
| **`S10`** | [`S10_BUS_IDC20P`](../2_pages/S10_BUS_IDC20P/) | `CN301` `2.54-2*10P直牛角` (`C9039`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `064386a1` | — |
| **`S11`** | [`S11_LED_SYS`](../2_pages/S11_LED_SYS/) | `LED501` `HVRTB-3433EPX` (`C5246356`) | **`NT501/502`** (`150_025`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:2`) | `347e5120` | — |
| **`S12`** | [`S12_LED_DRV_Q501`](../2_pages/S12_LED_DRV_Q501/) | `Q501` `AO3400A` (`C20917`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `a5d9f56e` | — |
| **`S13`** | [`S13_LED_MCU`](../2_pages/S13_LED_MCU/) | `LED502` `HVRTB-3433EPX` (`C5246356`) | **`NT503`** (`150_025`) | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `6f132726` | — |
| **`S14`** | [`S14_LED_DRV_Q502`](../2_pages/S14_LED_DRV_Q502/) | `Q502` `AO3400A` (`C20917`) | — | **`Documented`** | `PASS WITH NOTES` (`F:0/W:1`) | `9fbc152f` | — |

---

## 3. 下流工程（Phase 3 〜 Phase 5）状態

| Phase | フォルダ | スコープ | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **Phase 3** | `3_nets/` | 統合 SCH DRC 0・`One Net, One Rule` ルール注入・3-Way BOM・独立横断監査 | `Open` | — | Phase 2 全頁 `Frozen` 後に着手 |
| **Phase 4** | `4_preplace/` | 配線ゼロ・8858 機構ロック・AI ↔ 人間 GUI `Lock` 協働 Pre-Place | `Open` | — | — |
| **Phase 5A** | `5_route/` *(前半)* | 人間主導 PCB 実配線・ベタ GND・シルク・`sync_reducer_pads.mjs`・Live DRC 0 | `Open` | — | — |
| **Phase 5B** | `5_route/` *(後半)* | `verify_reducer_pads.py`・汎用 PCB/DFM 検証・独立 PCB 監査（`FAIL: 0`）・出図凍結 | `Open` | — | — |

---

## 4. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-01` | **立ち上げ** | `CORE-U_v3` 全体 | PBP v3.0 実戦第 1 号プロジェクト立ち上げ（Phase 2 自律連続生成＆バッチ検収特例適用）。 | `masafuro` |
| `2026-12-01` | **Phase 1 凍結** | `1_architecture/` | アーキテクチャ契約・14 頁マニフェスト・8 点 `NT*` マップ承認。 | `masafuro` |
| `2026-12-01` | **Phase 2 全頁到達** | `2_pages/S01..S14` | 全 14 頁を自律連続生成・独立 Read-Only PDF 監査全頁 `FAIL: 0 (CLEARED)`・アンドン 0 件で `Documented` 到達。バッチ人間検収へ提出。 | — *(検収待ち)* |
| `2026-12-01` | **v1.1 改訂（`3V3` 強化）** | `1_architecture/`, `S08`, `S09` | 人間レビュー指摘に基づき、`3V3` 幹線 `0.40 mm` 厳格ロックのため `NT204` (`S08`, `040_020`)・`NT301` (`S09`, `040_020`) を追加（計 10 点 `NT*`）。両頁再描画・独立 PDF 再監査 `FAIL: 0 (CLEARED)` 完了。 | `masafuro` 指示 → 検収待ち |
