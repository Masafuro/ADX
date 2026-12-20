<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 7 (`7_total_finish/`): トータル銅箔フィニッシュ・`copper_lock_sha256` 確定

- **プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`（`projectUuid`: `ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045`）
- **ステータス**: **`REVIEW_READY`**（表裏 GND 対称ベタ・**Total PCB DRC = `0`**・`NT*` **7/7 最終同期済**）
- **不変銅箔ロックハッシュ (`copper_lock_sha256`)**:
  ```text
  f9d7826d87ba415f00a5d3b9451f06e0ad7dc27abd6db66406e6438ef6d04a53
  ```
  *(Gate 8 シルク作業・Gate 9 製造出図時に銅箔が 1 バイトも変更されていないことを検証する正本ハッシュ)*

---

## 1. 成果物一覧

| ファイル | 内容 |
| :--- | :--- |
| [`total_finish_report.json`](total_finish_report.json) | G7 適用統計・`copper_lock_sha256`・DRC 実測 |
| [`copper_lock_snapshot.json`](copper_lock_snapshot.json) | 全トラック `282` / 全ビア `106` / ベタ `2` 正規化スナップショット |
| [`reducer_sync_report.json`](reducer_sync_report.json) | `NT*` 7/7 最終橋接同期＋**リロード後 Total DRC = `0`** 証跡 |
| [`g7_native_easyeda.png`](g7_native_easyeda.png) | EasyEDA Pro ネイティブ 2D 画面（Top L1 + Bottom L2 GND ベタ＋ビア 106） |

---

## 2. 検証結果（実測）

| チェック項目 | 結果 | 備考 |
| :--- | :---: | :--- |
| **表裏銅箔バランス** | **PASS** | `GND_TOP_REF`（L1）＝ `GND_BOT_REF`（L2）完全 1:1 対称ポリゴン（反り防止・EMI シールド） |
| **スティッチングビア追加** | **PASS (`+32` 個)** | 衝突ゼロ事前検証済・全ビア **`106` 個**（信号 `42` ＋ GND/サーマル `32` ＋ スティッチ `32`） |
| **全トラック / ベタ数** | **`282` / `2`** | G6 の非 GND / GND 配線を完全保持（変更ゼロ） |
| **`NT*` Reducer Pad 最終同期** | **PASS (`7/7`)** | `READY=7 / Created=7 / Persisted=7` |
| **Live Total PCB DRC** | **PASS (`0` 件)** | `sync_reducer_pads.mjs` 再同期・リロード後 **`0` エラー** |

---

## 3. ご確認・承認チェックリスト

- [ ] [`g7_native_easyeda.png`](g7_native_easyeda.png) または EasyEDA Pro GUI（`Sandbox_ADX_CORE_CX5_v2_91596`）にて表裏ベタ・ビア配置をご確認ください。
- [ ] 問題なければ **`7_total_finish/approval.md`** にてご承認いただければ、**Gate 8（`8_ux_silk/`：4 段階タイポグラフィ・`3.3V ONLY` / `ADX-BUS v5.0` 警告・90° ピン表・`Φ7.0 mm` ワッシャ円・光学マーカー `M1〜M4`・`USER_GUIDE.md`・銅箔ハッシュ不変検証）** へ進みます。
