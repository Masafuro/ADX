<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U MCP 開発ディレクトリ (`CORE-U_MCP`)

**ADX CORE-U v3**（`ATtiny1616` ＋ `CH342K` 2ch 分離 ＋ `TPS259470` eFuse ＋ オンボード `VDD`/`VBUS`/`IBUS` 計測）向けの **AI-Native HIL（Hardware-in-the-Loop）MCP サーバー ＆ エージェント FW** の開発ディレクトリです。

---

## ディレクトリ構成

```text
firmware/sandbox/CORE-U_MCP/
├── README.md        # 本ファイル（開発ディレクトリ総合案内）
├── CONCEPT.md       # 構想メモ（4本柱＋3層構成・1個ずつ進めるステップ計画）
├── FIELD_BRIDGE.md  # Field Bridge ガイド（v0.1 LAN HTTP 方式・起動/API/トラブルシュート）
├── v1/              # v1.0.0（ミニパワーオシロ ＋ M5 Button・Gate 1 PASS 済）
└── v2/              # ★現行 v2.0.0（CH0 UPDI 統合・Pattern B⇄A 往復・自己修復・Field Bridge）
    ├── README.md    # v2 配線・登録・ゼロタッチ自己修復デモ手順書
    ├── Makefile     # v2 FW ＋ Pattern A デモサンプル一括ビルド＆テスト
    ├── fw/          # ATtiny1616 エージェント FW v2.0.0 (C / ELF / HEX)
    ├── samples/     # Pattern A 実証用サンプル FW (demo_beacon / demo_hang_test)
    ├── server/      # MCP サーバー (`--remote` 対応) ＋ Field Bridge (`core_u_bridge.py` / `.bat`)
    └── results/     # 実機実験レポート・JSON・SVG 保存先
```

---

## バージョン履歴 ＆ 予定

| バージョン | ステータス | 主な内容 | パス |
| :---: | :---: | :--- | :--- |
| `v0.1.0` *(前身)* | 完了・アーカイブ | 初回ハンズオン実証（`CH1` UART・7ツール・ファン6点スイープ・`4.22 Ω` 回帰推定） | [hardware/CORE-U/v3/hands_on_review/mcp_experiment](../../../hardware/CORE-U/v3/hands_on_review/mcp_experiment) |
| **`v1` (`1.0.0`)** | **実機検証・Gate 1 PASS 済** | **ミニパワーオシロ（`CAP`: 1〜50 ms × 150 点、ドリフト 0 ms）＋ M5 Button 物理トリガ・全 9 ツール**（[技術レビュー](v1/REVIEW_REPORT.md)） | [v1/](v1/README.md) |
| **`v2` (`2.0.0`)** | **実機検証 ALL PASS 済** *(2026-12-16)* | **`CH0 (UPDI)` 統合（ペア自動検出・ヒューズ読出・`.hex` 書込・ゼロタッチ自律自己修復 `7.47 s`・`CH1` 生ログ観測）＋ v1 全機能（全 14 ツール、`VDD` 揺らぎ `0 mV`）**（[実機レポート](v2/results/windows_v2_self_recovery_report.md)） | [v2/](v2/README.md) |
| `v3` *(予定)* | 構想中 | 物理安全ガードレール（負荷別 Safe State・Soft-eFuse・Watchdog）＋ ADX-BUS 汎用解放（I²C / ADC・DAC / GPIO） | [CONCEPT.md](CONCEPT.md) |

---

## 関連ドキュメント

- 構想メモ: [CONCEPT.md](CONCEPT.md)
- Field Bridge ガイド（リモート運用・3 層構成）: [FIELD_BRIDGE.md](FIELD_BRIDGE.md)
- 市場調査＆ベンチマーク比較レポート: [MCU_MCP_ECOSYSTEM_AND_CORE_U_BENCHMARK_REPORT.md](../../../memo/REPORT/MCU_MCP_ECOSYSTEM_AND_CORE_U_BENCHMARK_REPORT.md)
- CORE-U AI フレンドリー構想書: [CORE-U_AI_friendly_microcontroller_board.md](../../../hardware/CORE-U/CORE-U_AI_friendly_microcontroller_board.md)
- CORE-U v3 ピン配置・開発者リファレンス: [DEVELOPER_REFERENCE.md](../../../hardware/SANDBOX/ADX/CORE-U_v3/8_UX/DEVELOPER_REFERENCE.md)
