<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 5: 厳密 `Net Ranking`・小バッチ協働配線・`NT*` 同期（`5_route/`）

- **状態**: **`Review Ready`**（全 18/18 非 GND ネット 100% 接続・**Top 層（L1）100%・ビア `0`・Bottom 層（L2）分断 `0`**・`NT0201`/`NT0301` 橋接銅 2/2 同期・非接続 PCB DRC **`0` 件** → 人間確認／`5_route/approval.md` 待ち）
- **対象 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（PCB UUID: `4a0de1a7f0ae4aa8`）
- **最終更新日**: 2026-12-03

---

## 1. Gate 5 定量検証サマリ（複雑化アンドン 0 件・一発達成）

| 項目 | 実測結果 | 根拠ファイル |
| :--- | :--- | :--- |
| **厳密 `Net Ranking`** | 非 GND 全 **18 ネット**（同率なし `#01 → #18`、2 バッチ分割）確定 | [net_ranking.json](net_ranking.json) |
| **非 GND ネット接続率** | **18/18 ネット（100%）** 接続完了（残エアワイヤは G6 対象の `GND` 27 ピンのみ） | [batch2_report.json](batch2_report.json) |
| **層構造 ＆ ビア数** | **Top 層（L1）100%（98 セグメント）・Bottom 層（L2）`0` セグメント・信号ビア `0` 個**（Bottom GND プレーン完全無傷！） | [batch2_report.json](batch2_report.json) |
| **配線幾何品質** | 非 45° セグメント **`0` 件**・`< 0.05 mm` 微小スタブ **`0` 件**・無面取り 90° ベント **`0` 件**（`3V3` 2 箇所も 45° 面取り済） | [batch2_report.json](batch2_report.json) |
| **`NT*` Reducer Pad 橋接同期** | **`2/2`（`NT0201`, `NT0301`）** 同一層テーパ橋接銅同期済（マスク/ペースト開口 `0`） | [sync_report.json](sync_report.json) |
| **ライブ PCB DRC（非接続）** | **非接続エラー `0` 件**（全 6 NetClass・13×13 離隔・Constraint Region `0` 完全適合） | [batch2_report.json](batch2_report.json) / [sync_report.json](sync_report.json) |

---

## 2. レビュー用高コントラスト図 ＆ 成果物一覧

- **全基板高コントラスト配線図（Top L1）**: [route_full_l1.png](route_full_l1.png)
- **ADX-BUS ハープ配列 ＆ Smart Zone 拡大図**: [route_zoom_harp_smartzone.png](route_zoom_harp_smartzone.png)
- **同率なし厳密序列 SSOT**: [net_ranking.json](net_ranking.json)
- **バッチ 1 配線ログ（`#01..#06`）**: [batch1_report.json](batch1_report.json)
- **バッチ 2 配線ログ（`#07..#18` ＆ 全トラック出力）**: [batch2_report.json](batch2_report.json)
- **`NT0201`/`NT0301` 橋接同期レポート**: [sync_report.json](sync_report.json)

---

## 3. 設計ハイライト

1. **ゼロ交差 `1.27 → 2.54 mm` ADX-BUS v5.0 対称ハープ配列（`TOPO-01` 完全達成）**:
   - `CN0101` の全偶数ピンを奇数パートナーの `+1.27 mm` 右側へ抜くことで、全 11 信号（`P01..P11`）＋ `VBUS` だけでなく、**G6 で敷設する Top 層コプレーナ GND ガード 5 本（Pins `1, 3, 5, 11, 16`）の専用チャネルまで 100% 予約済み**。
2. **`VBUS` 2A–3A トリプル並列 45° 幹線（`TOPO-02`）**:
   - `CN0101.17–20`（2×2 格子）と `J0201.33–40`（2×4 格子）を `1.50 mm × 3 本` の 45° 並列幹線（実効幅 `>= 4.5 mm`）で結合し、`NT0301.1` / `NT0201.1` へ直結。
3. **Smart Zone 低インダクタンス LDO ループ（`TOPO-03 / TOPO-04`）**:
   - `U0301.3 (EN)`・`U0301.4 (NC)` はスタブ・ビア一切なしの完全孤立。`N_C0301..03` は全点 `<= 1.60 mm` 直結。`3V3` は `0.50 mm` 幅で `R0301 → J0401 → R0401` および開放帯 `r=14` 経由で `R0202/R0201` へユニバーサル穴に一切触れず直結。

---

## 4. 次のアクション（人間確認 ＆ Gate 5 承認）

上記高コントラスト図および EasyEDA Pro GUI をご確認いただき：
- GUI 側で配線美観を微調整された場合はお知らせください（ライブ座標を再読込して検証します）。
- 問題なければ `hardware/SANDBOX/ADX/Prototype_CARD/5_route/approval.md` を作成してください。承認を確認次第、**Gate 6（`6_finish/`：Bottom 全面 GND ベタ・Top コプレーナ GND ガード＆放熱ベタ・LDO サーマルビア・`NT*` 再同期・Total DRC `0`・銅箔不変ハッシュロック）** へ進行します。
