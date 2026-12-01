<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Reducer Pad 再利用可能ライブラリ 開発・検証完了レポート

- **完了日**: 2026-12-01
- **正式配置**: `hardware/library/reducer_pad/`（`hardware/SANDBOX/Reducer_Pad/` より昇格）
- **仕様・成果物**:
  - 標準仕様・カタログ: [reducer_pad_spec.md](../spec/reducer_pad_spec.md) / [catalog.json](../spec/catalog.json)
  - 本版 `.elibz` ライブラリ: [adx_reducer_pad.elibz](../easyeda/adx_reducer_pad.elibz)（[manifest.json](../easyeda/manifest.json)）
  - ツール群: [build_library_elibz.py](../tools/build_library_elibz.py) / [sync_reducer_pads.mjs](../tools/sync_reducer_pads.mjs) / [verify_reducer_pads.py](../tools/verify_reducer_pads.py)
  - R&D・E2E 実機検証証跡: [phase0_spike_report.md](../../../SANDBOX/Reducer_Pad/0_spikes/phase0_spike_report.md) / [run_e2e_verification.mjs](../../../SANDBOX/Reducer_Pad/test_board/run_e2e_verification.mjs) / [e2e_verification_summary.json](../../../SANDBOX/Reducer_Pad/test_board/e2e_verification_summary.json)

---

## 1. 開発過程で判明した技術制約と設計判断の記録

| 発見・アンドン事項 | 一次データ根拠 | 採用した設計解決策 |
| :--- | :--- | :--- |
| **① EasyEDA Pro の橋接銅はフットプリント内蔵不可** | [s0_6b_embed_epcb_anatomy.json](../../../SANDBOX/Reducer_Pad/0_spikes/s0_6b_embed_epcb_anatomy.json) / S0-6C：内蔵 `FILL` は `FOOTPRINT_NET`（単一ネット専用）扱いとなり、`isBridgingCopper` を書き込んでも破棄され `Clearance Error in the same footprint` が必ず残る。 | **選択肢 A（`SYNC` 型 `.elibz` ＋ 一括同期 CLI ＋ 未橋接 `FAIL` 監査）** を正式採用。 |
| **② 既製 0805 流用のペーストマスク漏れ** | [s0_4_gerber.zip](../../../SANDBOX/Reducer_Pad/0_spikes/s0_4_gerber.zip)：既製 R0805 は Layer 7 にペーストポリゴンが直描きされており、パッド膨張 `-3937` でも `.GTP`/`.GBP` に開口が残る。 | 専用 `.efoo` をゼロから定義（Layer 7/8 ペースト直描きゼロ・シルクゼロ・Assembly 輪郭のみ）し、表裏とも開口 `0` を達成。 |
| **③ `addIntoBom: false` でも CPL には出力される** | [s0_4_cpl.xlsx](../../../SANDBOX/Reducer_Pad/0_spikes/s0_4_cpl.xlsx)：BOM からは完全除外されるが、`getPickAndPlaceFile()` には `NT*` が出力される。 | [verify_reducer_pads.py](../tools/verify_reducer_pads.py) に CPL 除外フィルタ＆BOM 100% 突合・クリーン UTF-8 CPL CSV 生成を標準内蔵。 |
| **④ `FILL.width` センチネルは EasyEDA 保存時に正規化される** | Phase 4 Pass 1 セルフチェックで即時検知（`0.197` が正規化され `persistedManagedCount: 0` で自動停止）。 | センチネルハックを廃止し、**検出 `NT*` 群の `[Pad1Net, Pad2Net]` ネットペア一致** でツール管理橋接銅を識別（EasyEDA バージョン不変＆人間の手動橋接銅を完全保護）。 |
| **⑤ CLI `sch_PrimitiveComponent.create` の `addIntoBom` 既定値罠** | [s0_6_embed_proof.json](../../../SANDBOX/Reducer_Pad/0_spikes/s0_6_embed_proof.json)：`addIntoBom` に `undefined` を渡すと JS API 既定値 `true` が `device.json` の `"no"` を上書きする。 | CLI 配置時は必ず明示的に `addIntoBom = false` を渡す規約を仕様化＋BOM 混入を `CHK-04` で自動検知。 |

---

## 2. Phase 4 実機エンドツーエンド検証結果（全 7 シナリオ完全合格）

[run_e2e_verification.mjs](../../../SANDBOX/Reducer_Pad/test_board/run_e2e_verification.mjs) により、隔離された新規 EasyEDA Pro プロジェクト上で全 7 シナリオを一気通貫検証した（[e2e_verification_summary.json](../../../SANDBOX/Reducer_Pad/test_board/e2e_verification_summary.json)）：

| シナリオ | 検証内容 | 実測結果 | 判定 |
| :---: | :--- | :--- | :-: |
| **T1** | 本版 `adx_reducer_pad.elibz` の EasyEDA `extractLibInfo()` 認識 | **5 デバイス / 2 シンボル / 5 フットプリント** エラーゼロ認識 | **PASS** |
| **T2〜T3** | 別プロジェクトから `ADX_RED_150_020_SYNC` 3 点（Top 0° / Top 90° / Bottom 180°）＋実部品 4 点＋Top/Bottom GND ベタ＋人間手動橋接銅 1 点を配置し、`sync_reducer_pads.mjs` Pass 1 実行 | `Detected: 3`, `Created/Patched/Persisted: 3/3/3`, `Manual preserved: 1`, **Live PCB DRC Errors: `0`** | **PASS** |
| **T4** | 人間 GUI 編集（`NT1` 移動）を模擬し、`sync_reducer_pads.mjs` Pass 2 再実行（冪等性検証） | `Removed stale: 3`, `Manual preserved: 1`, `Created/Patched/Persisted: 3/3/3`, **Live PCB DRC Errors: `0`** | **PASS** |
| **T5** | BOM / CPL / Gerber 出力に対し `verify_reducer_pads.py` 実行 | **全 7 監査項目 `PASS` (`FAIL: 0`)**：`CHK-01`〜`CHK-07` すべて合格。[e2e_cpl_clean.csv](../../../SANDBOX/Reducer_Pad/test_board/e2e_cpl_clean.csv) に実部品 `R1..R4` のみ出力＆BOM 完全一致。`.GTS/.GBS/.GTP/.GBP` の Reducer Pad 位置開口 **`0`**、`.GTL/.GBL` の連続銅箔ポリゴン **3/3 幾何確認**。 | **PASS** |
| **T6** | **【負の対照：断線検知】** `--clean-only` で橋接銅を除去した未橋接 PCB に対し `verify_reducer_pads.py` 実行 | **Exit Code `1` (`FAIL`)** — `CHK-02` および `CHK-07` が `NT1, NT2, NT3` 全 3 件の断線をピンポイント座標付きで即座に検知。 | **PASS** |
| **T7a** | **【負の対照：One Net, One Rule 強制】** `NET_W1`（`TRK_WIDE min=1.20 mm`）へ違法な `0.20 mm` 配線を仮引き | EasyEDA Live DRC が即座に `Physical Error (TRK_WIDE)` を発報。 | **PASS** |
| **T7b** | **【負の対照：裏面安全弁】** Bottom 層 `NT3` 橋接銅へ第 3 ネット `GND` を接触 | EasyEDA Live DRC が即座に `Clearance Error (Fill Region to Track)` を発報。 | **PASS** |

---

## 3. 次期 PBP 開発規約（v2.1 / v3.0）への組み込みチェックリスト

今後の ADX 基板開発（次期 `CORE-U`・各種拡張 CARD）で本ライブラリを再利用する際は、以下の 4 点を PBP ルールへ組み込むだけで運用できる：

1. **環境準備**：作業 PC の EasyEDA Pro へ [easyeda/adx_reducer_pad.elibz](../easyeda/adx_reducer_pad.elibz) を 1 回インポートしておく。
2. **Phase 2（回路図）**：太線幹線から細線支線が分岐する入口（支線側ページ）に `ADX_RED_*`（または 1 点接地に `ADX_STAR_TIE_2P`）を `NT*` として配置（CLI 配置時は `addIntoBom: false` を明示）。
3. **Phase 3〜5A（ルール注入・人間実配線）**：各ネットへ妥協のない `One Net, One Rule` を適用し、人間の GUI 配置・配線完了後（および途中の任意タイミング）に `sync_reducer_pads.mjs` を実行して全 `NT*` の橋接銅を一括同期。
4. **Phase 5B（AI 完了監査・出図）**：`verify_reducer_pads.py` を必須ゲートとして実行し、全 7 項目 `PASS` とクリーン CPL 生成を確認してから製造承認へ渡す。
