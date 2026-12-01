<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad Library (`hardware/library/reducer_pad`)

**EasyEDA Pro で真の `One Net, One Rule` を実現するための、再利用可能な標準 Reducer Pad（異径接手 / 論理ネットタイ）ライブラリ ＆ 一括同期・監査ツールキット**

- **ステータス**: **`Production Ready`**（Phase 0〜4 実機 E2E 検証 PASS）
- **仕様書（SSOT）**: [spec/reducer_pad_spec.md](spec/reducer_pad_spec.md) / [spec/catalog.json](spec/catalog.json)
- **本版ライブラリ（EasyEDA Pro）**: [easyeda/adx_reducer_pad.elibz](easyeda/adx_reducer_pad.elibz)（マニフェスト: [easyeda/manifest.json](easyeda/manifest.json)）
- **検証完了レポート**: [report/reducer_pad_library_report.md](report/reducer_pad_library_report.md)
- **R&D 証跡アーカイブ**: [hardware/SANDBOX/Reducer_Pad/](../../SANDBOX/Reducer_Pad/README.md)

---

## 標準 7 ラインナップ（`easyeda/adx_reducer_pad.elibz` v1.1.0）

| Device Name | Symbol | 用途 | Pin 1 (Wide) | Pin 2 (Thin) | 中心間 Pitch | BOM |
| :--- | :--- | :--- | :---: | :---: | :---: | :-: |
| **`ADX_RED_150_020`** | `ADX_SYM_REDUCER_2P` | 2A 幹線 → ケルビン計測・微細ピン | `1.50 mm` | `0.20 mm` | `1.40 mm` | No |
| **`ADX_RED_150_025`** | `ADX_SYM_REDUCER_2P` | 2A 幹線 → 分圧・LED・標準支線 | `1.50 mm` | `0.25 mm` | `1.40 mm` | No |
| **`ADX_RED_150_030`** | `ADX_SYM_REDUCER_2P` | 2A 幹線 → HotRod QFN 等 `0.30 mm` 大電流 IC ピン | `1.50 mm` | `0.30 mm` | `1.40 mm` | No |
| **`ADX_RED_150_040`** | `ADX_SYM_REDUCER_2P` | 2A 幹線 → LDO 入力・中電流分岐 | `1.50 mm` | `0.40 mm` | `1.40 mm` | No |
| **`ADX_RED_150_070`** | `ADX_SYM_REDUCER_2P` | 2A 幹線 → Type-C VBUS（`0.70 mm` 並列 1A ピン） | `1.50 mm` | `0.70 mm` | `1.40 mm` | No |
| **`ADX_RED_040_020`** | `ADX_SYM_REDUCER_2P` | `3V3` 幹線 → 細信号・狭小ピン | `0.40 mm` | `0.20 mm` | `1.00 mm` | No |
| **`ADX_STAR_TIE_2P`** | `ADX_SYM_STARTIE_2P` | `AGND ↔ DGND` 1 点接地・スター結線 | `0.50 mm` | `0.50 mm` | `1.00 mm` | No |

---

## クイックスタート（再利用手順）

### 1. 初回セットアップ（1 回のみ）
EasyEDA Pro GUI で **「ファイル → インポート → EasyEDA (Professional)」** を開き、[easyeda/adx_reducer_pad.elibz](easyeda/adx_reducer_pad.elibz) をローカルライブラリへインポートします。

*(仕様改訂後に `.elibz` を再ビルドする場合)*:
```bash
python3 hardware/library/reducer_pad/tools/build_library_elibz.py
```

### 2. 回路図・PCB 配置（人間 GUI ＆ AI PBP 両対応）
- 回路図上に `ADX_RED_*` / `ADX_STAR_TIE_2P`（`NT*`）を配置し、Pin 1 に太線側ネット、Pin 2 に細線側ネットを接続します。
  - **注意（AI/CLI 配置時）**：`sch_PrimitiveComponent.create()` へ明示的に `addIntoBom = false` を渡してください。
- PCB 上で自由に配置・回転・裏面反転（Bottom Layer）・実配線を行います。

### 3. 一括橋接銅同期（何度でも再実行可能・冪等）
配置・配線・移動・回転の後に、以下の 1 コマンドで全 `NT*` の台形橋接銅（`isBridgingCopper: true`）を一括生成／更新します：
```bash
node hardware/library/reducer_pad/tools/sync_reducer_pads.mjs \
  --session <sessionId> \
  --report sync_report.json
```
- 確認だけ行う場合：`--dry-run`
- ツール生成の橋接銅だけ掃除する場合：`--clean-only`

### 4. フェイルセーフ監査 ＆ 製造用クリーン CPL 生成
出図前に必ず実行し、**未橋接断線・BOM 混入・CPL 混入・マスク/ペースト開口** を機械検証します：
```bash
python3 hardware/library/reducer_pad/tools/verify_reducer_pads.py \
  --sync-report sync_report.json \
  --bom bom.csv \
  --cpl cpl_raw.xlsx \
  --out-clean-cpl cpl_clean.csv \
  --gerber gerber.zip \
  --out-json audit_report.json
```

---

## ディレクトリ構成

```text
hardware/library/reducer_pad/
├── README.md                           # 本ファイル（クイックスタート）
├── spec/
│   ├── reducer_pad_spec.md             # 標準仕様書 (SSOT)
│   └── catalog.json                    # 呼び径カタログ定義 (SSOT)
├── easyeda/
│   ├── adx_reducer_pad.elibz           # EasyEDA Pro 本版ライブラリ (5デバイス)
│   └── manifest.json                   # 決定論 UUID・SHA-256 マニフェスト
├── tools/
│   ├── build_library_elibz.py          # 本版 .elibz 決定論ビルダー (MIT)
│   ├── sync_reducer_pads.mjs           # 一括橋接銅同期 CLI (MIT)
│   └── verify_reducer_pads.py          # 断線FAIL監査・Gerber幾何検証・CPLフィルタ (MIT)
└── report/
    └── reducer_pad_library_report.md   # 最終検証レポート＆PBP規約反映ガイド
```
