<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 5 (`5_route/`): 厳密 `Net Ranking` ＆ 39/39 非 GND 配線・`NT*` 同期成果物

- **プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`（`projectUuid`: `ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045`）
- **ステータス**: **`REVIEW_READY`**（非 GND **39/39 ネット完全開通**・**非接続 DRC `0`**・`NT*` ブリッジ **7/7 同期済**・残存未配線は **G6/G7 予約の `GND` 55 パッドのみ**）

---

## 1. 成果物一覧

| ファイル | 内容 | SHA-256（先頭 16 桁） |
| :--- | :--- | :---: |
| [`net_ranking.md`](net_ranking.md) | 厳密 `Net Ranking`（同率なし `#01 → #39`） | `43185b097256c4ad` |
| [`all_routed_report.json`](all_routed_report.json) | 全 39 ネット配線・ビア・ライブ DRC 実測エクスポート | `b44520932e6b3557` |
| [`reducer_sync_report.json`](reducer_sync_report.json) | `sync_reducer_pads.mjs` による `NT*` 7/7 橋接同期証跡 | `4e2aad504c2a2bb1` |
| [`route_full_l1_l2.png`](route_full_l1_l2.png) | 全幅 88×58 mm 高コントラスト L1/L2 配線図 | `aac09989e71325d7` |
| [`route_zoom_clusters.png`](route_zoom_clusters.png) | 2 パネル拡大（Switchbox/USB_FS ＆ 電源/SY6280/ME6211） | `564ab93fa5865d5e` |
| [`route_native_easyeda.png`](route_native_easyeda.png) | EasyEDA Pro ネイティブ 2D 画面 | — |

---

## 2. 検証結果（実測・リロード後 DRC）

| チェック項目 | 結果 | 備考 |
| :--- | :---: | :--- |
| **配線完了率（非 GND）** | **PASS (`39/39`)** | トラック **`238` 本**（L1 実線＋L2 破線）/ 貫通ビア **`42` 個**（`0.60/0.30 mm`, `viaType="NORMAL"`） |
| **非接続 DRC（Clearance / Track / Via / DiffPair）** | **PASS (`0` 件)** | `One Net, One Rule`・`Constraint Region = 0` 完全維持 |
| **差動ペア `USB_FS`（`USB_DP`/`USB_DN`）** | **PASS (`≤10 mil`)** | Top L1 のみ・ビア 0・`J0501 → U0601 → U0701` 直線・`R0901` 直近配置（F-02） |
| **コプラナー保護 `COPLANAR_SIG`** | **PASS (`0.30 mm` clr)** | `P01_AIN` / `P02_EXTCLK` を `CN1001` 外側／上側から進入させ `Pin 1/3/5` ガード帯を完全開放 |
| **オプション A `USB_COM_VBUS` 絶縁** | **PASS** | `J0501.{A4,A9,B4,B9} → U0601.5 → N_C0601.1` のみ（`5V`/`3V3` との接続ゼロ） |
| **ADX Reducer Pad (`NT*`) 橋接同期** | **PASS (`7/7`)** | `NT0101, NT0102, NT0201, NT0202, NT0301, NT0401, NT0701`（`READY=7 / Created=7 / Persisted=7`） |
| **残存 `Connection Error`** | **`GND` `55` 件のみ** | G6/G7 の Bottom 基準 GND プレーン・QFN EPAD ＆ `SY6280AAAC` サーマルビア・SMD 専用 GND ビアへ送る |

---

## 3. 主要ルート構成と工夫点

1. **2 層マンハッタン・スイッチボックス（`U0701` → `CN1001`）**：
   `ADX_P01..P11` の 11 本を「L1 縦列 ↔ L2 専用横ストリート（1.2 mm ピッチ）↔ L1 縦列」で構成し、**層内交差ゼロ・直交通過** を実現。
2. **2A 電源幹線（右側直線・ビア 0）**：
   `J0101` の A9/B9 から `0.70 mm` 分流で `J0101.7` スロット中央（`Y=3.38`）を抜け `NT0101/0102` へ合流、`1.20 mm` で `N_C0201 → NT0201 → U0201 (SY6280) → NT0202 → N_C0202 → NT0401 → CN1001.17-20` へ直結。
3. **監査事項 F-01〜F-04 の反映**：
   - `F-01`：`N_C0401`（`1µF`）を `U0401.1` 直近接続。
   - `F-02`：`R0901`（`1kΩ`）を `U0701.27` (`USB_DP`) 直近に配置し、`ROM_BOOT_SW` を分離。
   - `F-04`：`NT0201/0202 → U0201.5/1` ネックはエッジ間約 `0.28 mm`（`≤1.0 mm`）。
4. **注意（実装検証で見つけた EasyEDA Pro 挙動）**：
   - 同一セッション内の `pcb_Drc.check` は新規作成ビアの接続キャッシュを即時更新しない場合があるため、**保存 → リロード後** に `nonGndConn: []` および `sync_reducer_pads.mjs` で `GND=55` のみを実測確認済。

---

## 4. ご確認・承認チェックリスト

- [ ] [`route_full_l1_l2.png`](route_full_l1_l2.png) / [`route_zoom_clusters.png`](route_zoom_clusters.png) または EasyEDA Pro GUI 上で配線形状・`NT*` 橋接をご確認ください。
- [ ] 問題なければ **`5_route/approval.md`** にてご承認いただければ、**Gate 6（`6_finish/`：Bottom 基準 GND プレーン・QFN EPAD サーマルビア・`SY6280AAAC` 放熱ビア・SMD 専用 GND ビア・**Total DRC = 0**）** へ進みます。
