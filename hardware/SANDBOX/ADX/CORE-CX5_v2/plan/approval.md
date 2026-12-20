<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 0（G0）承認・凍結記録 — ADX CORE-CX5 v2

- **Gate**: **G0（コンセプト確定・部品棚構築・環境プリフライト）**
- **ステータス**: **`APPROVED / FROZEN`**
- **承認日**: 2026-12-20
- **承認者**: プロジェクトマネージャー（人間・チャット承認）

## 1. 凍結成果物と SHA-256

| 成果物 | パス | SHA-256 (先頭 16 桁) |
| :--- | :--- | :---: |
| 正本コンセプト書 | [`hardware/CORE-CX5/rev2/concept.md`](../../../../CORE-CX5/rev2/concept.md) | `1265d6f5d4bb4f64` |
| 開発計画書（ANDON v0.5） | [`plan/development_plan.md`](development_plan.md) | `068c79ff9206762b` |
| 部品棚 SQLite（21 active / 22 total） | [`parts_db/parts.sqlite`](../parts_db/parts.sqlite) | `fb48765cd625337a` |
| 部品棚レビュー YAML（重大異常 0） | [`parts_db/review_export.yaml`](../parts_db/review_export.yaml) | `87c1bb7970a2bf38` |
| プリフライトレポート | [`plan/g0_preflight_report.md`](g0_preflight_report.md) | — |

## 2. 確定済み主要判断（2026-12-20）

1. **MCU**：`CH32X035G8U6`（`C7437027`）— 在庫 4,560、水晶レス、非 5V トレラント、`QFN-28` は `RST` 不在、EPAD = EasyEDA Pin `29` (`GND`)。
2. **`5V / 2A` 電源スイッチ**：`SY6280AAAC`（`C207620`）＋ `RSET = 3.3kΩ`（`C22978`、`2.06A` typ）＋ IN/OUT `10µF`（`C15850`）。（`CH217K` はディスコンのため不採用。）
3. **3.3V LDO**：最安優先で `ME6211C33M5G-N`（`C82942`、`CE` Active-HIGH、入力定格 `6V` 留意）。
4. **20P Right-Angle IDC**：`C9144`（BOOMELE Box Header、在庫 9,003、`\$0.1761@100`、`C221002` とピン座標 0.000mm 一致）。
5. **`USB-COM VBUS`**：**案 A** — 本体電源と完全絶縁し `USBLC6-2SC6 Pin 5`＋直近 `100nF` のみに接続。
6. **`BOOT` / `RESET`**：`RESET` 廃止（`POW_SW` = `MSK12C02` 兼用）。`UF2 BOOT` (`PC0`) ＋ `ROM ISP BOOT` (`PC17`) の 2 個（`C720474`×2）。
7. **オンボード `SDI`（OSP 対策）**：`2.54mm 1×4P` ストレートピンヘッダ `C2905435`（`3V3/GND/SWDIO/SWCLK`）。余剰 GPIO は N.C.。
8. **SSOT 誤記是正**：[`docs/spec/mcu_mapping/ch32x035.md`](../../../../../docs/spec/mcu_mapping/ch32x035.md) 修正完了。

## 3. 下流申し送り（G1 / G4）

- **G1**：`SY6280AAAC` の放熱銅箔要件、`ME6211` `CE`→`VIN` 結線、`USB_COM_VBUS` の `USBLC6 Pin 5` 専用孤立ネット、`VBUS` 2A 幹線と支線の `NT*` 分離、`PC17` `ROM BOOT` 直列 `1kΩ` 回路を契約書へ明記すること。
- **G4**：`C9144` を `(44.0, 47.0) mm`, `rot=180°` 配置後、**キー溝向きと `Pin 1` 左下位置を EasyEDA 3D プレビューで必ず目視確認**すること。
