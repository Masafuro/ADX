<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G5` 承認記録（Approval Record）

- **対象プロジェクト**: `ADX Carrier for QT Py`
- **対象 Gate**: `G5`（厳密 `Net Ranking` ＆ 小バッチ協働信号配線 — `5_route/`）
- **承認者**: ユーザー（Human Director）
- **承認日時**: `2027-01-01 14:00 JST`
- **状態**: **`Frozen`**

## 凍結対象成果物（SHA-256）

| ファイル | SHA-256 | 備考 |
| :--- | :--- | :--- |
| [5_route/net_ranking.json](net_ranking.json) | `ee043ac9b165c4b781fd22757153c6813cf69b8165c2ce3eae651cdc1b2b862c` | 厳密 1..16 順位表・3 バッチ定義 |
| [5_route/g5_route_audit.json](g5_route_audit.json) | `ea080be2623c33bbeed13ba7b11ff18c138cd20a5abdbdd5f1e9c17e61db5ad7` | 16/16 非 GND 配線・プロト侵入 0・ルール違反 0・非接続 DRC 0 |
| [5_route/route_live_dump.json](route_live_dump.json) | `09844d19bcc2a16883c65b9f0fd3746b938e8d6831df99f143c2582abcba513d` | EasyEDA Pro ライブ実測トラック 228 / ビア 28 (`L1=81.5%`) |
| [5_route/route_all_layers.png](route_all_layers.png) | *(visual)* | 全層 ＆ Bottom 層単独検証図 |
| [5_route/g5_route_report.md](g5_route_report.md) | *(report)* | Gate G5 完了報告書 |

## 承認条件・引継ぎ

- 左 229 穴プロト聖域へのトラック・ビア侵入 `0` 本を確認。
- TVS / バルク直下の幅 `8.3 mm` 直接 Bottom GND スーパーハイウェイ確保を確認。
- 本承認をもって Gate `G6`（Bottom 基準 GND ベタ・専用 SMD GND ビア・Total PCB DRC `0`）へ移行する。
