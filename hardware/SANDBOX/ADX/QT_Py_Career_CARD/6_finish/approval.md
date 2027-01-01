<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G6` 承認記録（Approval Record）

- **対象プロジェクト**: `ADX Carrier for QT Py`
- **対象 Gate**: `G6`（電気的フィニッシュ — Bottom 一枚岩ベタ GND・専用 SMD GND ビア・Total PCB DRC `0` — `6_finish/`）
- **承認者**: ユーザー（Human Director）
- **承認日時**: `2027-01-01 14:07 JST`
- **状態**: **`Frozen`**

## 凍結対象成果物（SHA-256）

| ファイル | SHA-256 | 備考 |
| :--- | :--- | :--- |
| [6_finish/g6_finish_audit.json](g6_finish_audit.json) | `501c77dea2ab6d2ba8f28cfb2918f7f40fb552dcc225a3ee82c0fcccd404c605` | Total DRC `0`・専用 SMD GND ビア 12 個・左プロト内包 `0/229`・G5 非 GND 不変 |
| [6_finish/g6_native_easyeda.png](g6_native_easyeda.png) | `adadac51b3a62188bf2736f77f83909df907d23293c7975e61246bd370bf5aaa` | EasyEDA Pro ライブ実描画図（Top ベタ無し） |
| [6_finish/g6_xray_verification.png](g6_xray_verification.png) | `a13cd191e5dab5664df63ebf5b47b5c636bca8e864a277b21cc31809502da316` | 高コントラスト X-ray 検証図 |
| [6_finish/g6_finish_report.md](g6_finish_report.md) | *(report)* | Gate G6 完了報告書 |

## 承認条件・引継ぎ

- 黄色い `×` マークは EasyEDA Pro の GND ラッツネスト非表示 UI バッジであることを拡大画像＋厳格モード DRC (`0/0`) にて確認済み。
- 本承認をもって Gate `G7`（Top ベタ GND・ステッチングビア・SMD ソケット補強・`copper_lock_sha256` 凍結）へ移行する。
