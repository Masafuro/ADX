<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G0` 承認書（Approval Record）

- **対象ボード**: `ADX Carrier for QT Py`（`8858 v0.2` / `ADX-BUS-SPEC-v5.0` / `Light CARD` プロファイル）
- **対象 Gate**: **`G0`**（コンセプト・環境プリフライト・検証済み部品棚）
- **ステータス**: **`Frozen`**
- **承認者**: ユーザー（ディレクター／検収者）
- **承認日時**: `2027-01-01 12:22 JST`（`2027-01-01T03:22:00Z`）
- **承認声明**: 「現時刻2027/01/01 12:22を持って、たしかにG0承認いたしました。」

---

## 凍結対象成果物 ＆ SHA-256

| ファイル | 役割 | SHA-256 |
| :--- | :--- | :--- |
| [0_concept/parts_shelf.json](parts_shelf.json) | 検証済み部品棚（実装 12 品番・全品在庫 ≥ 8,361 ＋ 非 BOM パターン 5 種） | `f01103b1b2100dcfc5805797a1d735feaa4fc53380b78c65a4dd3df64b79134c` |
| [concept.md](../concept.md) | 仕様構想書（`v1.2`・G0 実測同期版） | `4ee782663cec9eb180af39644ba9de2f06b0c2c481ec27585629452c2a720870` |
| [0_concept/g0_preflight_and_shelf.md](g0_preflight_and_shelf.md) | G0 プリフライト・実測・ANDON 解決報告書 | *(凍結対象)* |
| [adx_pcba_qtpy_carrier_master.png](../adx_pcba_qtpy_carrier_master.png) | マスター 4 面検証図（`v2.3`） | *(凍結対象)* |

---

## G0 確定主要条件（下流 Gate の不変制約）

1. **実装構成**: THT 1 点（`C9144`）＋ 片面 Top SMT 14 点 ＋ DNP 2 点（`C23162`）＋ 非 BOM パターン 5 種（`SJ` カットジャンパ全廃 = 0 個）。
2. **在庫・BOM 基準**: 全 12 品番 JLCPCB 在庫 ≥ 8,361 個、Extended 5 種 / Basic 6 種、BOM 原価約 `$1.21`（@100枚）。
3. **実測機構ロック基準**:
   - `C9144` (`CN0101`): `(44.0, 47.0)` `rot=180°`、`Pin 1 = (32.570, 45.730)`、背面 `+1.46 mm` 張り出し。
   - `C42379199` (`J0201/J0202`): `H=5.0 mm` SMD 千鳥足（パッド全幅 `6.00 mm`）、`QT Py` 総高 `12.30 mm`（天面余裕 `+1.10 mm`）、裏面貫通穴 `0`。
   - `C160404` (`J0301`): `Xc = 50.60 mm`, `rot=0°`（Top View 左→右 = `1:GND, 2:3V3, 3:SDA, 4:SCL`）。
4. **電源安全仕様**: Mode A（PC USB 給電）システム合計上限 `500 mA`（ADX-BUS 目安 `≤ 350 mA`）、`F0101` = `C208467`（BOURNS `1812` `24V/750mA`）、`N_D0101` = `C2980406`（`SMF6.0A`）、`3V3` はローカル専用（ADX-BUS 非配電）。
