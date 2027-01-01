<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G4` 承認書（Approval Record）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **対象 Gate**: **`G4`**（`8858 v0.2` 機構ロック・8 Prohibited Areas・229 穴プロト・全 16 部品＋3 TP 協働 Pre-Place）
- **ステータス**: **`Frozen`**
- **承認者**: ユーザー（ディレクター／検収者）
- **承認日時**: `2027-01-01 13:40 JST`（`2027-01-01T04:40:00Z`）
- **承認声明**: 「いいですね。内容、確認しました。G4、確かに。承認しました。」

---

## 凍結対象成果物 ＆ SHA-256

| ファイル | 役割 | SHA-256 |
| :--- | :--- | :--- |
| [4_preplace/preplace_plan.json](preplace_plan.json) | 確定 Pre-Place 座標・Hard Lock・3 TP・229 穴契約 | `228e4c1e1371518bba03904983a0b13e2a1003ae9112b6a65f9b58de031d801a` |
| [4_preplace/preplace_coords_live.json](preplace_coords_live.json) | EasyEDA Pro ライブ実測ピン座標（全 16 部品） | `332cce24e059108e74f12b64323463d88995515e571b6a0bbd206a33074932dd` |
| [4_preplace/preplace_ratsnest.png](preplace_ratsnest.png) | GND 非表示ラッツネスト検証図（未配線 DRC `0`） | *(凍結対象)* |
| [4_preplace/g4_preplace_report.md](g4_preplace_report.md) | G4 完了報告書 | *(凍結対象)* |
