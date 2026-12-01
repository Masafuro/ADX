<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3 全 47 ネット横断レビュー記録（`net_review.md`）

- **レビュー実施日**: 2026-12-01
- **承認・意思決定者**: `masafuro`（人間マネージャー）
- **対象ソース**: `2_pages/S01..S14/sheet.json`（全 14 頁 `Frozen`・うち 6 頁は Class-A 改名 Rev 2 再承認済）
- **対応 SSOT**: [net_inventory.json](net_inventory.json) / [net_rules.json](net_rules.json) / [project_ref.json](integrated/project_ref.json)

---

## 1. レビュー 3 軸の合意結果

| 軸 | テーマ | 合意・対応内容 | ステータス |
| :-: | :--- | :--- | :-: |
| **軸 A** | **ネット命名規則の一貫性** | 軽微な命名揺れ 2 件を **Class-A 軽量リワーク** で正式改名：<br>① `USB_VBUS → USB_POW_VBUS`（`S01`, `S06`, `S11`）<br>② `USB_COM_EN → USB_COM_DET`（`S05`, `S09`, `S12`）<br>6 頁の解凍→再描画→PNG 目視→電気等価性検証→Rev 2 再承認→14 頁再統合（DRC `strictPass=true`・47/47 ネット一致・`[FRESH]`）を完了。 | **確定・完了** |
| **軸 B** | **構造的なネット漏れ・基板要素** | ① **四隅 M3 取付穴**：`8858_formfactor.md` 規定の NPTH `Φ3.30mm`（非電気・R=5.0mm Keep-out）のため回路図ネット不要（Phase 4 側で配置）。<br>② **テストポイント（TP）**：OSP 実装前提かつ `CN301`（IDC 20P）およびオンボード `CH342K`（UPDI）で主要観測が可能なため、専用 TP 部品・新規ページは追加しない。 | **確定** |
| **軸 C-1** | **PCB 層構成（スタックアップ）** | **2 層（`FR4-TG155` / 1.6mm / 外層 1oz / OSP）** で進行確定。<br>理由：① 過去 CORE-U 設計との直接比較が可能、② 120 枚量産原価キャップ（`\$6.50`・残枠 `\$1.53`）内に収容、③ `CH342K` は USB 2.0 Full-Speed (`12 Mbps`)・59 部品片面実装のため 2 層で十分成立。**4 層化は将来の検討課題**として記録。 | **確定** |
| **軸 C-2** | **7 NetClass・差動ペア・離隔・色分け** | 下記 7 NetClass（全 47 ネット 100% 網羅）＋ 差動ペア `DIFF_USB_COM` ＋ ネット間離隔ルール ＋ トポロジ/DFM 制約 7 項目で合意。2 層前提に合わせて `POWER_2A` 標準幅を `1.50mm`、`USB_DIFF_FS` を `0.25mm / gap 0.15mm`（短尺・無スタブ・Bottom ベタ GND 連続優先）へ最適化。 | **確定** |

---

## 2. 全 47 ネットの NetClass 割当一覧（2 層 1oz / FR4-TG155 / OSP — Rev 2: Pad / Track 分離済）

> **Rev 2 改訂（`AUD-01` / `AUD-02` / `AUD-03` 反映）**: EasyEDA Pro の `Safe Spacing` 13×13 行列において、**微細ピッチ SMD パッド間 / トラック↔SMD パッド（`0.15 mm`、JLCPCB 1oz 最小 `0.127 mm` 適合）** と **配線間・銅箔間クリアランス（`0.18–0.35 mm`）** を明確に分離した。これにより全 59 部品の未配線ライブ PCB DRC で **パッド間違反 0 件** を実証している（[pcb_rules_applied.json](integrated/pcb_rules_applied.json)）。

| NetClass | ネット数 | 対象ネット | 線幅 `min / def / max` | ビア `外径 / 穴` | 配線離隔 / Pad 離隔 | EasyEDA 色 |
| :--- | :-: | :--- | :---: | :---: | :---: | :---: |
| **`GND_PLANE`** | 1 | `GND` | `0.25 / 0.50 / 3.00 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `#2E7D32` |
| **`POWER_2A`** | 3 | `USB_POW_VBUS`, `VBUS_EFUSE`, `VBUS_PROT` | `0.20 / 1.50 / 5.00 mm` | `0.70 / 0.35 mm` | `0.25 / 0.15 mm` | `#D32F2F` |
| **`POWER_LOGIC`** | 3 | `3V3`, `USB_COM_VBUS`, `CH342_V3` | `0.20 / 0.40 / 1.50 mm` | `0.60 / 0.30 mm` | `0.20 / 0.15 mm` | `#F57C00` |
| **`USB_DIFF_FS`** | 2 | `USB_COM_DP`, `USB_COM_DN` | `0.20 / 0.25 / 0.35 mm` | `0.50 / 0.25 mm` | `0.30 / 0.15 mm` | `#7B1FA2` |
| **`ANALOG_SENSE`** | 2 | `VBUS_ISENSE`, `VBUS_VSENSE` | `0.18 / 0.25 / 0.50 mm` | `0.55 / 0.30 mm` | **`0.35` / `0.15 mm`** | `#00838F` |
| **`HIGH_Z_PROT`** | 6 | `EFUSE_EN`, `EFUSE_OVLO`, `EFUSE_ILM`, `EFUSE_DVDT`, `EFUSE_FLT_N`, `USB_COM_DET_IN` | `0.15 / 0.20 / 0.40 mm` | `0.55 / 0.30 mm` | `0.20 / 0.15 mm` | `#F9A825` |
| **`SIG_STD`** | 30 | `ADX_P01_AIN`*(※)*〜`ADX_P11_SCK`, `MCU_UPDI`, `MCU_USB_TX/RX`, `CH342_UPDI_TX`, `USB_COM_DET`, `MCU_LED_PWM`*(※)*, `USB_COM_CC1/2`, `USB_POW_CC1/2`, `LED_*` (8), `Q502_GATE` | `0.15 / 0.20 / 0.50 mm` | `0.55 / 0.30 mm` | `0.18 / 0.15 mm`<br>*(※ 個別 `0.30 / 0.15 mm`)* | `#1976D2` |
| **合計** | **47** | **全 47 ネット 100% 網羅（未割当 0 / 重複 0）** | — | — | — | — |

---

## 3. 差動ペア・重要離隔の CAD 強制方式・トポロジ制約・将来改訂メモ

- **差動ペア `DIFF_USB_COM`**：`USB_COM_DP` / `USB_COM_DN`（線幅 `0.25mm` [min `0.20` / max `0.35`] / ギャップ `0.15mm` [max `0.20`] / 他ネット離隔 `0.30mm` / 長さ差 `≤ 2.0mm` / 総長 `≤ 25mm`、`J401 → U401 → U402` 一直線スルー・無スタブ・直下 Bottom GND 無分断）。
  - *EasyEDA Pro API 実証注記*：`createDifferentialPair("DIFF_USB_COM", "USB_COM_DP", "USB_COM_DN")` 登録済。EasyEDA Pro の `overwriteNetRules()` は個別ネット行の `"Differential Pair"` 項目を `"default"` に保持する仕様のため、アクティブ既定ルール `differentialPair` (`isSetDefault: true`) と名前付きルール `DIFF_USB_COM` の双方へ同一パラメータを同期注入し、DRC 強制を担保した。
- **重要ネット間クリアランス 4 ルールの CAD 強制方式（`AUD-02` 解消）**：
  - EasyEDA Pro の `overwriteNetByNetRules()`（Beta API）がペイロードを受理せず空配列を維持する仕様を検証で確認したため、**EasyEDA が `max(ruleA, ruleB)` で確実に DRC 強制するネイティブ `overwriteNetRules()` の NetClass / 個別ネット `Safe Spacing` バインド** により全 4 件を厳格強制した（いずれも `Pad 離隔 = 0.15 mm` 分離済）：
    1. `CLR_USB_DIFF_TO_ALL` (`0.30 mm`)：`USB_DIFF_FS` → `CLR_USB_DIFF_FS`（Track `0.30 mm` / Pad `0.15 mm`）
    2. `CLR_ANALOG_TO_NOISY` (`0.35 mm`)：`ANALOG_SENSE` (`VBUS_ISENSE`/`VBUS_VSENSE`) → `CLR_ANALOG_SENSE`（Track **`0.35 mm`** / Pad `0.15 mm` — 全他ネットに対し `≥ 0.35 mm` を厳格強制）
    3. `CLR_POWER_2A_TO_SIG` (`0.25 mm`)：`POWER_2A` → `CLR_POWER_2A`（Track `0.25 mm` / Pad `0.15 mm`）
    4. `CLR_AIN_TO_PWM` (`0.30 mm`)：個別ネット上書き **`ADX_P01_AIN` → `CLR_030MM`** および **`MCU_LED_PWM` → `CLR_030MM`**（Track `0.30 mm` / Pad `0.15 mm`、リードバック確認済）
- **Phase 4 必達トポロジ制約（`TOPO-01`〜`TOPO-07`）**：[net_rules.json](net_rules.json) に構造化記録済（`TOPO-01` のピン番号誤記を `U201.4 (IN+) / U201.5 (IN-)` へ訂正済：`AUD-03` 解消）。
- **異幅配線分岐（`branch_rules`）と PBP v2.1 Reducer Pad への将来送客**：
  - `POWER_2A`（`USB_POW_VBUS`, `VBUS_EFUSE`, `VBUS_PROT`）は 2A 幹線（`≥ 1.50 mm`）と細線分岐（ケルビン検出 `0.20 mm`・TVS/分圧/LED 分岐 `0.20–0.40 mm`）が同一ネットに共存するため、CORE-U v2 では `TRK_POWER_2A.min = 0.20 mm` を維持し、Phase 4 で `TOPO-01` / `branch_rules` チェックリストで手動管理する。
  - 将来版（PBP v2.1）では、Lab 実証を完了した専用異径接手部品 **Reducer Pad（`isBridgingCopper: true` + `addIntoBom: false` + 全面ソルダーマスク被覆）** を導入し、幹線（`min=1.50 mm`）と細線分岐（`min=0.20 mm`）を DRC で機械的に完全分離する方針である（詳細：[reducer_pad_rd_report.md](../report/reducer_pad_rd_report.md)）。
