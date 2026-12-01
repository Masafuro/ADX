<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX 共通ハードウェアライブラリ (`hardware/library/`)

本ディレクトリは、ADX の全 Core ボード・拡張 CARD 群で横断的に再利用する共通 CAD ライブラリ・標準部品定義・検証ツールを管理します。

## 収録ライブラリ一覧

| ライブラリ | 概要 | 対応 EDA | リンク |
| :--- | :--- | :---: | :--- |
| **ADX Reducer Pad** | 真の `One Net, One Rule` を実現する論理異径接手（`1.50→0.20/0.25/0.40 mm`, `0.40→0.20 mm`）および 1 点接地 `Star-Tie` の標準 `.elibz` ライブラリ ＋ 一括橋接銅同期・監査ツールキット | EasyEDA Pro | [reducer_pad/README.md](reducer_pad/README.md) |

## ライセンス（Tri-License 準拠）
- **ハードウェア設計データ（`.elibz` 等）**: `CERN-OHL-P-2.0`
- **ユーティリティスクリプト（`tools/`）**: `MIT`
- **ドキュメント・仕様書（`.md`）**: `CC-BY-4.0`
