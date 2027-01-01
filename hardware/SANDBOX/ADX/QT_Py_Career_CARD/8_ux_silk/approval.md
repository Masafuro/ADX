<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G8` 承認記録（Approval Record）

- **対象プロジェクト**: `ADX Carrier for QT Py`
- **対象 Gate**: `G8`（銅箔不変下 UX・シルク・ガイド整備 — `8_ux_silk/`）
- **承認者**: ユーザー（Human Director）
- **承認日時**: `2027-01-01 14:59 JST`
- **状態**: **`Frozen`**

## 銅箔不変検証結果

- **G7 凍結 `copper_lock_sha256`**: `9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`
- **G8 完了時 `copper_lock_sha256`**: **`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`**（完全一致・銅箔改変 `0`）
- **厳格モード Total PCB DRC**: **`0` 件**

## 凍結対象成果物

| ファイル | 備考 |
| :--- | :--- |
| [8_ux_silk/g8_gerber_top_bottom_verify.png](g8_gerber_top_bottom_verify.png) | 実製造 Gerber（`GTL+GTO+GKO` / `GBL+GBO+GKO` 反転）直接レンダリングによる層分離・反転向き・クリアランス最終証明 |
| [8_ux_silk/ux_silk_report.json](ux_silk_report.json) | 銅箔ロック一致・4 トークン規約・Zone D 16 部品 Assembly 退避監査 |
| [8_ux_silk/USER_GUIDE.md](USER_GUIDE.md) | 開発者向けユーザーガイド（電源・ピン表・プロト・CircuitPython） |
| [8_ux_silk/adx_qtpy.py](adx_qtpy.py) | CircuitPython 公式ピン定義ヘルパー |
| [8_ux_silk/g8_ux_silk_report.md](g8_ux_silk_report.md) | Gate G8 完了報告書 |

## 承認条件・引継ぎ

- EasyEDA Pro V4.1.105 の画面スクショ層分離挙動を [memo/note/easyeda_pro_api_quirks_and_gerber_verification.md](../../../../../../memo/note/easyeda_pro_api_quirks_and_gerber_verification.md) へ記録済み。
- 本承認をもって最終 Gate `G9`（`release_jlcpcb/` 製造出図・独立 Read-Only バイナリ/DFM 監査・`build123d` フロントプレート STEP/STL 設計・`SHA256SUMS.txt`）へ移行する。
