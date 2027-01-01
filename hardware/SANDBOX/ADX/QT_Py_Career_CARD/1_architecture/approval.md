<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G1` 承認書（Approval Record）

- **対象ボード**: `ADX Carrier for QT Py`（`8858 v0.2` / `ADX-BUS-SPEC-v5.0` / `Light CARD` プロファイル）
- **対象 Gate**: **`G1`**（アーキテクチャ契約・PBP 親頁マニフェスト・`v1.3` 記名マップ・NetPort・非 BOM 契約）
- **ステータス**: **`Frozen`**
- **承認者**: ユーザー（ディレクター／検収者）
- **承認日時**: `2027-01-01 12:40 JST`（`2027-01-01T03:40:00Z`）
- **承認声明**: 「2027/01/01 12:40 をもって G1 確かに承認しました。」

---

## 凍結対象成果物 ＆ SHA-256

| ファイル | 役割 | SHA-256 |
| :--- | :--- | :--- |
| [1_architecture/parent_pages_manifest.json](parent_pages_manifest.json) | PBP 4 親頁マニフェスト・NetRules・ボード機構契約 | `e2f31f4de74eb746de1de1f5507ad6c70770f777da096ebf63b3a1099e1b03b1` |
| [1_architecture/architecture_contract.md](architecture_contract.md) | G1 アーキテクチャ契約書（`N_C0201` QT Py 真下直近配置追記済） | `876c531acebf92c069c9dc91d36bde23173e1ba22c22d0f523719824e46579bd` |

---

## G1 確定主要契約（G2〜G9 の不変基準）

1. **4 親頁 PBP 構成**: `S01_BUS_BOX20P` (`CN0101`), `S02_QTPY_SLOT` (`J0201/J0202`), `S03_FRONT_QT` (`J0301`), `S04_BREAKOUT_16P` (`J0401`)。
2. **BOM 厳密契約**: 実装 BOM `13` 点（THT 1 ＋ Top SMT 12、ユニーク LCSC `10` 品番）＋ DNP `2` 点 (`R0301/R0302`) ＋ 未実装 `J0401` `1` 点 ＝ 回路図全 `16` 要素・全 `17` ネット・意図的 NC `0`。
3. **Reducer Pad & SJ ゼロ契約**: `LED0101` (`0805`) を `VBUS` 側、`R0101` (`0603`) を `GND` 側配置することで `NT* = 0`・`SJ = 0`。
4. **`N_` 直近配置契約**: `N_D0101`, `N_C0101`, `N_C0102`（`CN0101`/`F0101` VBUS 直近）、`N_C0201`（`J0201.3 (3V)`・`J0201.2 (GND)` 直近、QT Py 真下 Top 層 `~1.5 mm`）。
