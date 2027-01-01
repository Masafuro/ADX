<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G2` 承認書（Approval Record）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **対象 Gate**: **`G2`**（`Schematic Ranking`・順位付き PBP 4 頁回路図・独立 Read-Only 監査・人間原本レビュー）
- **ステータス**: **`Frozen`**
- **承認者**: ユーザー（ディレクター／検収者）
- **承認日時**: `2027-01-01 13:07 JST`（`2027-01-01T04:07:00Z`）
- **承認声明**: 「確認しました。現時刻 2027/01/01 13:07 をもって確かに G2 を承認しました。」

---

## 凍結対象成果物 ＆ SHA-256

| ファイル | 役割 | SHA-256 |
| :--- | :--- | :--- |
| [outputs/sch_netlist_easyeda.json](../outputs/sch_netlist_easyeda.json) | 統合回路図ネットリスト（16 要素・17/17 ネット一致） | `3d3c060db233aaad83e1b06f07cb1f451a8a2e0044cf9da26c3d5fb6c743488d` |
| [outputs/sch_bom_easyeda.csv](../outputs/sch_bom_easyeda.csv) | 回路図 BOM CSV（13 実装部品 / 11 ユニーク LCSC・リーク 0） | `f1d168c52c453d37776a9f705e15100b97c27287e27130ad8c8cbe9a7439f866` |
| [outputs/sch_drc_report.json](../outputs/sch_drc_report.json) | EasyEDA Pro 回路図 DRC（`strictPass: true, verbose: []`） | `e0e490e7a7a05b590817cd4b0edd2e77772375a4bdf438a73cf12b6d518c7581` |
| [2_pages/g2_audit_report.md](g2_audit_report.md) | 独立 Read-Only 監査報告書（`FAIL = 0`・全 6 項目 PASS） | *(凍結対象)* |
| `2_pages/S01..S04/schematic.png` | 全 4 頁回路図 PNG（EasyEDA Pro 原本同期済） | *(凍結対象)* |
