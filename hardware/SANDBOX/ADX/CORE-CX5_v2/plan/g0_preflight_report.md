<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 0（G0）プリフライト検証レポート — ADX CORE-CX5 v2

- **実施日**: 2026-12-20
- **対象**: `hardware/SANDBOX/ADX/CORE-CX5_v2/`
- **状態**: **`IN_PROGRESS`（開発環境・疎通確認 PASS / 部品棚構築・オープン論点確定待ち）**

---

## 1. 環境プリフライト結果

| # | プリフライト項目 | 結果 | 詳細・証跡 |
| :-: | :--- | :---: | :--- |
| **1** | 正本コンセプト書 | **PASS** | [`hardware/CORE-CX5/rev2/concept.md`](../../../../CORE-CX5/rev2/concept.md)（DRAFT 作成済） |
| **2** | ANDON v0.5 ディレクトリ ＆ 計画書 | **PASS** | `1_architecture/`〜`9_release/`、`plan/development_plan.md`、`plan/freeze_ledger.md` 作成済 |
| **3** | EasyEDA Pro MCP Bridge (`127.0.0.1:3030`) | **PASS** | `agent/easyeda/ubuntu/check_bridge.sh` **4/4 ALL PASS**（`EasyEDA Pro v4.1.105.0339a6cd`、`/mcp` 応答・3 ツール確認済） |
| **4** | 共通 `ADX Reducer Pad` ライブラリ | **PASS** | `hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz` 存在確認済 |
| **5** | 部品棚 CLI ツール群 | **PASS** | `hardware/SANDBOX/ADX/CORE-U/tools/parts_db.py`、`jlcpcb_part_fetch.py`、`probe_easyeda_part.mjs` 存在確認済 |
| **6** | プロジェクト専用部品棚（`parts_db/parts.sqlite`） | **PENDING** | 下記 §2 の流用部品＋新規部品を登録・一次 PDF 取得・EasyEDA ピン実測する |
| **7** | `concept.md` §5 オープン論点確定 | **PENDING** | `CH217K` 逆流/放熱、余剰 GPIO・SDI 形式、廉価 LDO 選定、`ch32x035.md` §5 整合 |

---

## 2. 部品棚（`parts_db/parts.sqlite`）構築予定リスト

### 2.1 既存検証済み DB からそのまま流用できる候補

*(出典: `CORE-U/parts_db/parts.sqlite` / `Prototype_CARD/parts_db/parts.sqlite`)*

| 役割 | LCSC ID | 型番 / パッケージ | 備考 |
| :--- | :---: | :--- | :--- |
| 通信用 Type-C (16P) | `C36936538` | `UC09-0B16F00P11` (SMD) | `CORE-U` 検証済 |
| 電源用 Type-C (6P) | `C52711237` | `HH 6P TYPE-C (Y026X)` (SMD) | `CORE-U` 検証済 |
| USB ESD 保護 | `C2827654` | `USBLC6-2SC6` (SOT-23-6) | `CORE-U` 検証済 |
| 電源 TVS（要確認） | `C178259` | `SMF12A` (SOD-123FL) | `CORE-U` 検証済 |
| 3.3V LDO（上位案） | `C89347` | `TPS70933DBVR` (SOT-23-5) | 30V 耐圧・150mA。**爆安案（`AMS1117-3.3` 等 Basic LDO）と比較予定** |
| LED（Basic） | `C2297` / `C2296` | `KT-0805G` / `KT-0805Y` (0805) | `Prototype_CARD` 検証済・JLCPCB Basic |
| MLCC Basic 群 | `C14663`, `C28323`, `C29823` | 100nF (0603), 1uF (0805), 4.7uF (1206) | `CORE-U` 検証済・JLCPCB Basic |
| 抵抗 Basic 群 | `C23186`, `C25804`, `C21190`, `C4190` | 5.1kΩ, 10kΩ, 1kΩ, 2.2kΩ (0603) | `CORE-U` 検証済・JLCPCB Basic（`ISET` 用抵抗のみ追加要） |

### 2.2 新規ライブ取得・データシート検疫が必要な候補

| 役割 | 候補 LCSC / 型番 | 確認事項 |
| :--- | :--- | :--- |
| **メイン MCU** | `C7437027` (`CH32X035G8U6`, QFN-28) | 一次 PDF、ピン配列、`PC17` ROM BOOT / `PC16-17` 内蔵プルアップ、`EPAD` 寸法実測 |
| **20P Right-Angle IDC** | `C221002` (`Z-230011020209`) | 一次 PDF、`8858 v0.2` 極性・Pin 1 左下 `(32.570, 45.730) mm`・位置決めボス穴実測 |
| **`5V / 2A` 電流制限 SW** | `CH217K`（SOT-23-6, LCSC ID 照会） | **最重要**：`EN# = LOW` 時逆流阻止挙動、`Rds(on) 70mΩ`・`2A` 連続放熱、`ISET` 抵抗算出 |
| **廉価 3.3V LDO（比較候補）** | `AMS1117-3.3` / `ME6211` 等 Basic 品 | `TPS70933DBVR` との単価・Extended フィーダ費・ドロップアウト・最大定格比較 |
| **タクト SW × 2** | `BOOT` / `RESET` 用（前面操作） | 押しやすさ・前面 `66.0 mm` 配置・JLCPCB Basic/Preferred 優先 |
| **スライド SW × 1** | `POW_SW`（`CH217K EN#` 制御） | 信号スイッチなので小電流品でOK・前面操作性・在庫確認 |
| **`ISET` / プルダウン抵抗** | Basic 0603（選定値決定後） | `CH217K` 2.0〜2.5A 設定抵抗等 |
