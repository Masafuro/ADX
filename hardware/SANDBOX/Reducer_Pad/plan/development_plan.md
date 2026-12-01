<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad 再利用可能ライブラリ 開発計画

- **作成日**: 2026-12-01
- **対象ディレクトリ**: `hardware/SANDBOX/Reducer_Pad/`
- **ゴール**: 基板発注を行わず、**任意の EasyEDA Pro プロジェクト（人間 GUI 設計 ＆ AI PBP 設計の両方）から再利用できる Reducer Pad 標準ライブラリ・カタログ・同期／監査ツール・運用規約** を完成させる。

---

## 開発フェーズ一覧

| Phase | 名称 | 主な成果物 | 完了条件（Definition of Done） |
| :-: | :--- | :--- | :--- |
| **Phase 0** | **技術スパイク（未知の潰し込み）** | `0_spikes/`（スクリプト・実測 JSON・考察） | ①ライブラリ作成/保存/再利用方式、②橋接銅の格納方式（FP内蔵 vs PCB同期）と `setDocumentSource` 副作用、③CPL/BOM/Gerber 出力、④移動・回転・裏面・ベタ合流の挙動がすべて一次データで確定していること |
| **Phase 1** | **仕様策定 ＆ 呼び径カタログ確定** | `spec/reducer_pad_spec.md`, `spec/catalog.json` | 最小ラインナップ（呼び径）、ピン規約（Pin 1=Wide / Pin 2=Thin）、パッド寸法・テーパ形状・マスク閉鎖・シルク/Document 表現・リファレンス規約（`NT*`）・ネット命名規約が合意・確定していること |
| **Phase 2** | **正式ライブラリ構築 ＆ カタログ統合** | `library/`（EasyEDA 資産・エクスポート）, DB/カタログ連携定義 | 専用 Symbol / Footprint / Device が EasyEDA Pro で 0 エラーで配置でき、別プロジェクトから再利用可能で、Git 上にも再現・バックアップ可能な資産が揃っていること |
| **Phase 3** | **汎用同期 ＆ 監査ツール開発** | `tools/sync_reducer_pads.mjs`, `tools/verify_reducer_pads.py` | 任意プロジェクトの PCB から `NT*` を自動検出し、位置・回転・表裏に追従した `isBridgingCopper` を冪等に生成/更新（既存 DRC ルール破壊ゼロ）でき、BOM/CPL/Gerber を機械監査できること |
| **Phase 4** | **再利用検証（テスト基板）＆ PBP 規約化** | `test_board/`, `report/reducer_pad_library_report.md` | 新規別プロジェクトへライブラリを呼び出し、GUI 編集（移動/回転/裏面/ベタ）＋厳格 `One Net, One Rule` で **PCB DRC `0`・負の対照テスト検知・BOM/CPL 除外・Gerber `.GTS`/`.GTP` 開口 `0`** を達成し、PBP 運用ガイドが完成していること |

---

## Phase 0 技術スパイク検証項目（最優先）

| Spike | 検証テーマ | 確認する事実 |
| :---: | :--- | :--- |
| **S0-1** | **ライブラリ API ＆ 配布形態** | `eda.lib_Symbol` / `lib_Footprint` / `lib_Device` / `lib_LibrariesList` の全メソッドと実動作。Project Library / Personal Library / エクスポートファイル（`.elibz` 等）のどこに置けば別プロジェクト（GUI ＆ CLI）から再利用できるか。 |
| **S0-2** | **橋接銅（`isBridgingCopper`）の格納方式 ＆ DRC 副作用** | ①フットプリント内部に `FILL(isBridgingCopper: true)` を埋め込めるか（または PCB 側同期方式が必須か）、②`setDocumentSource()` で `FILL` を書き換えた際に NetClass / `Safe Spacing` / Region Rule がリセットされないか。 |
| **S0-3** | **製造データ（BOM / CPL / Gerber）網羅検証** | `addIntoBom: false, addIntoPcb: true` のカスタム部品が **BOM・CPL（Pick & Place）・Gerber（`.GTL`/`.GBL`/`.GTS`/`.GBS`/`.GTP`/`.GBP`/`.GTO`）** にどう出力されるか。 |
| **S0-4** | **GUI 実用操作（回転・裏面反転・ベタ合流）耐性** | `NT*` を `0/90/180/270°` 回転・Bottom 層（Layer 2）反転し、同ネットベタおよび異ネットベタ（GND ベタ）を被せた状態でライブ DRC `0` かつ短絡検知安全弁が機能するか。 |

---

## 安全規約（EasyEDA Pro 操作）
- [agent/easyeda/agent_rules.md](../../../agent/easyeda/agent_rules.md) を厳守する。
- 本番プロジェクト・`CORE-U_v2` プロジェクトには一切触れず、`Sandbox_ReducerPad_*` 等の隔離プロジェクトのみを使用する。
- CLI で開いたセッションは必ず `finally` で `session.close(destroy: true)` する。
