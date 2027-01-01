<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G7` 承認記録（Approval Record — Copper Lock Frozen）

- **対象プロジェクト**: `ADX Carrier for QT Py`
- **対象 Gate**: `G7`（トータル銅箔フィニッシュ ＆ 銅箔ロック — `7_total_finish/`）
- **承認者**: ユーザー（Human Director）
- **承認日時**: `2027-01-01 14:12 JST`
- **状態**: **`Frozen`**

## 銅箔不変契約（Copper Lock）

- **`copper_lock_sha256`**: **`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`**
- 以後の Gate `G8`（UX・シルク・3D 目視）および Gate `G9`（製造出図・独立監査）では、銅箔プリミティブ（トラック・ビア・ベタ）を一切改変しないことを契約する。

## 凍結対象成果物

| ファイル | 備考 |
| :--- | :--- |
| [7_total_finish/copper_lock_snapshot.json](copper_lock_snapshot.json) | 全 241 トラック・66 ビア・2 ベタの正規化銅箔スナップショット |
| [7_total_finish/total_finish_report.json](total_finish_report.json) | 厳格 Total PCB DRC `0`・左プロト内包 `0/229` |
| [7_total_finish/g7_native_easyeda.png](g7_native_easyeda.png) | EasyEDA Pro ライブ実描画図（Top + Bottom 全銅箔） |
| [7_total_finish/g7_total_finish_report.md](g7_total_finish_report.md) | Gate G7 完了報告書 |
