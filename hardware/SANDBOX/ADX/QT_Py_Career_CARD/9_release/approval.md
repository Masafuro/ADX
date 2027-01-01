<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G9` 承認記録（Approval Record）

- **対象プロジェクト**: `ADX Carrier for QT Py`（v1.0 / `8858 Form Factor v0.2` / `ADX-BUS v5.0`）
- **対象 Gate**: `G9`（製造出図・独立 Read-Only 監査・フロントプレート・JLCPCB 発注パック — `9_release/` & `release_jlcpcb/`）
- **承認者**: ユーザー（Human Director）
- **承認日時**: `2027-01-01 15:24 JST`
- **状態**: **`Frozen`**

## 最終検証・監査サマリ

- **独立 Read-Only バイナリ・DFM 監査**（[9_release/pcb_audit.md](pcb_audit.md)）: **`PASS（17 / 17 PASS, FAIL = 0）`**
- **銅箔ロック不変性（`copper_lock_sha256`）**: **`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`**（G7・G8・`.epro` 直接再計算 100% 一致）
- **厳格モード Total PCB DRC**: **`0` 件**
- **発注パック区分（改訂版 `8858 v0.2 §7.2`）**: **Layer B（JLCPCB 専用発注パック）**
  - Top `M4 (82.0, 14.0)` の `5.0 × 5.0 mm` 白ベタ枠は JLCPCB **`Mark on PCB = 2D Barcode only / 5×5 mm / Specify Position`** ＋ **`Confirm Production File = Yes`**（`qrt` 層確認）として運用確定。
  - 裏面 `FAB ID ZONE` は完全空白（注文番号文字列未焼き込み）。

## 凍結対象成果物

| ファイル | SHA-256（先頭 12 桁） | 備考 |
| :--- | :---: | :--- |
| [release_jlcpcb/ADX_Carrier_for_QT_Py_v1_gerber.zip](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_gerber.zip) | `4ed486edd751...` | 製造用 Gerber ＋ 335 穴 Excellon ドリル一式（`88×58 mm, 2L`） |
| [release_jlcpcb/ADX_Carrier_for_QT_Py_v1_bom_jlcpcb.csv](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_bom_jlcpcb.csv) | `7182542ac124...` | JLCPCB PCBA 用 BOM（11 LCSC 品番 / 13 実装部品 / DNP 混入 `0`） |
| [release_jlcpcb/ADX_Carrier_for_QT_Py_v1_cpl_jlcpcb.csv](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_cpl_jlcpcb.csv) | `41be91b6af73...` | JLCPCB PCBA 用 CPL（Top 片面 13 部品限定 / 位置誤差 `0.0000 mm`） |
| [release_jlcpcb/ADX_Carrier_for_QT_Py_v1_final.epro](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_final.epro) | `56cc719afaeb...` | EasyEDA Pro プロジェクト完全スナップショット |
| [release_jlcpcb/SHA256SUMS.txt](../release_jlcpcb/SHA256SUMS.txt) | — | 上記 4 ファイル `sha256sum -c` 全件 `OK` |
| [9_release/pcb_audit.md](pcb_audit.md) | — | 独立 Read-Only 監査報告書（`PASS 17/17, FAIL = 0`） |
| [9_release/g9_gerber_release_verify.png](g9_gerber_release_verify.png) | — | 最終実 Gerber ＋ 335 穴レンダリング検証図 |
| [9_release/enclosure/adx_qtpy_front_standard.step](enclosure/adx_qtpy_front_standard.step) | — | `8858 v1` 標準 2 穴フロントプレート（`.stl` / `4view.png` 同梱・干渉 `0.000000 mm³`） |
| [9_release/enclosure/adx_qtpy_front_terminal.step](enclosure/adx_qtpy_front_terminal.step) | — | `8858 v1` 端子台拡張 3 穴フロントプレート（`.stl` / `4view.png` 同梱・干渉 `0.000000 mm³`） |
| [9_release/g9_release_report.md](g9_release_report.md) | — | Gate G9 完了報告書 ＆ JLCPCB 発注設定チェックリスト |

## 承認条件・引継ぎ

- 本承認をもって設計〜製造出図の全工程（**`G0`〜`G9`**）が **`Frozen`** 完了となり、JLCPCB への製造発注が可能となる。
- 基板到着後は、最終ポストファブ工程 **`G10`（`10_bringup/`：実機受入検査・電気／熱／STEMMA QT・I2C／20P ADX-BUS・QT Py 嵌合・フロントプレート組立実測）** を実施し、次版フィードバックを記録する。
