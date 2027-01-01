<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G3` 承認書（Approval Record）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **対象 Gate**: **`G3`**（統合ネットリスト・`One Net, One Rule`・全パッド幅実測監査・3-Way BOM・独立横断監査）
- **ステータス**: **`Frozen`**
- **承認者**: ユーザー（ディレクター／検収者）
- **承認日時**: `2027-01-01 13:32 JST`（`2027-01-01T04:32:00Z`）
- **承認声明**: 「2027/01/01 13:32 にて、確かに G3 を承認しました。」

---

## 凍結対象成果物 ＆ SHA-256

| ファイル | 役割 | SHA-256 |
| :--- | :--- | :--- |
| [3_nets/net_rules.json](net_rules.json) | 4 NetClass (`VBUS_TRUNK`, `PWR_3V3`, `GND`, `SIGNAL`) ＆ PCB 注入確認 | `8af55629d94ec7d2ebf16ef6cc2684a7e8856ffd4b48e8e8497e66d92b1d8ad9` |
| [3_nets/pad_width_audit.json](pad_width_audit.json) | ライブ PCB 全 60 非 GND パッド幅実測監査（違反 `0`・`NT* = 0`） | `9c3e17757d46405fe47a62126ea7a15329826dae50705aedfcc09e259b6d4f34` |
| [3_nets/bom_3way_audit.json](bom_3way_audit.json) | 3-Way BOM 整合監査（11 LCSC / 13 実装・リーク `0`） | `23d129ec37efa8b2ac8c2b5249f631646cdf5c26ee600efc64e39366b9e12e03` |
| [3_nets/g3_integrated_audit.md](g3_integrated_audit.md) | 独立 Read-Only 横断監査報告書（`FAIL = 0`・5/5 PASS） | *(凍結対象)* |
