<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 開発計画書（PBP v3.0 実戦 ＋ Phase 2 自律連続生成実験）

- **作成日**: 2026-12-01
- **上位規約（SSOT）**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）
- **監査基準**: [hardware/pbp/pbp_audit_playbook.md](../../../../pbp/pbp_audit_playbook.md)（v3.0）
- **EasyEDA 実戦ガイド**: [hardware/pbp/pbp_easyeda_guide.md](../../../../pbp/pbp_easyeda_guide.md)（v3.0）
- **一元凍結台帳**: [plan/freeze_ledger.md](freeze_ledger.md)
- **コンセプトメモ**: [concept.md](../concept.md)

---

## 1. 全体 Phase 区画（Phase 0 〜 Phase 6）

| Phase | ディレクトリ | 主担当 | 進行方式 | 凍結ゲート（Exit Criteria） |
| :-: | :--- | :---: | :--- | :--- |
| **Phase 0** | `concept.md`, `plan/` | 人間 × AI | 事前整備 | 骨格作成・MCP `doctor`・`adx_reducer_pad.elibz` インポート確認・`rev6/spec.md` v0.7 同期 |
| **Phase 1** | `1_architecture/` | 人間 × AI | 厳格合意 | 14 頁 3M Parent マニフェスト・8 点 `NT*` Reducer Pad マップ・`AUD-05/07` 差分・NetPort 契約凍結 |
| **Phase 2** | `2_pages/S01..S14/` | **設計 AI ＋ 独立監査 AI** → 人間 | **自律連続生成** *(異常時即アンドン)* → **バッチ人間検収** | 14/14 頁が静的検証 0・DRC 0・Netlist 一致・`NT*` BOM 0 件・個別独立 PDF 監査 `FAIL: 0` で `Documented` 到達 → バッチ人間レビュー＆指摘反映 → 全頁 `approval.md` で `Frozen` |
| **Phase 3** | `3_nets/` | 設計 AI ＋ 独立監査 AI → 人間 | 3 軸レビュー＆ルール注入 | 統合 SCH DRC `strictPass = true`・妥協ゼロ `POWER_2A (min >= 1.20 mm)` ＆ ビア `>= 0.30 mm` 注入・未配線 DRC 0・3-Way Final BOM（`NT*` 0 件）・独立横断監査 `FAIL: 0` → `3_nets/approval.md` `Frozen` |
| **Phase 4** | `4_preplace/` | **人間 × AI 協働** | 配線ゼロ独立ゲート | 8858 外形/M3/キープアウト・AI 仮置き（`NT*` 入口配置込）↔ 人間 GUI `Lock` → AI `Lock` 尊重再整列・未配線 DRC 0 → `4_preplace/approval.md` `Frozen` |
| **Phase 5** | **`5_route/`** | **人間 × AI 協働** | **非 GND 全 57 ネット実配線 ＆ `NT*` 同期** | 局所 Region Rule（`U301`/`U101`/`J101_FANOUT`）証明 → 非 GND 全 57 ネット配線完了（Bottom 3 大聖域無傷・極小ジャンパ）→ `sync_reducer_pads.mjs` 10/10 同期・非 GND DRC 0 → `5_route/approval.md` `Frozen` |
| **Phase 6** | **`6_finish/`** | **人間 × AI ＋ 独立監査 AI** | **GND ベタ・全ビア・放熱・シルク・最終監査＆出図** | Bottom 全面 GND＋Top 放熱/必要ベタ（`Keep Island=No`）・全コンデンサ/リターン/サーマル/スティッチングビア・ティアドロップ・シルク・Live DRC 完全 `0`・`verify_reducer_pads.py` 全 7 PASS・汎用 DFM 検証・独立 PCB 監査 `FAIL: 0`（目標 `WARN: 0`）→ `6_finish/approval.md` `Frozen` |
| **Phase 7** | *(発注後)* | 人間（AI 支援） | 実機検証＆資産化 | JLCPCB 5 枚 PCBA 発注（CAM 備考に `NT*` Net-Tie 明記）・Bring-Up 実測・総括レポート ＆ 汎用監査スクリプト・PBP v3.1 昇格 |

---

## 2. 本プロジェクト実験特例：Phase 2 自律連続生成 ＆ バッチ人間検収プロトコル

PBP v3.0 の根幹（R1 アンドン・R3 ロール境界・R9 SHA-256・R10 人間のみ `approval.md` 作成）を完全に維持したまま、Phase 2 の人間承認ゲートを「毎頁（14 回）」から「全 14 頁 `Documented` 到達後のバッチ検収（1 回）」へ集約する。

### 2.1 自律連続生成ループ（`S01 → S14` 上流順直列）
各頁について AI は以下を人待ちなしで順番に実行する：
1. `1_architecture/` 凍結契約と上流監査引継ぎメモ（`outputs/audit_handoff_notes.md`）を参照し、`2_pages/SXX/sheet.json` を作成。
2. オフライン静的検証（3M Parent・斜め線 0・ショート 0・未分割 T 字 0・切断 0・`NT*` Pin 1/2 向き整合）を 0 エラーで通過（`StaticOK`）。
3. EasyEDA Pro へ単体描画し、**DRC 実行前**に `schematic.png` を出力（`Rendered`）。`NT*` 配置時は必ず明示的に `addIntoBom = false` を渡す。
4. `netlist_verify.json`（`errors = 0`）・`drc.json`（Error 0 / Float 0）・`bom.csv`（`NT*` 0 件）を確認し、`schematic.png` を視覚自己点検する。
5. 設計スレッドから完全隔離された Read-Only `research` サブエージェントを起動し、原本メーカー PDF × 実出力データのみによる独立 PDF 監査（`2_pages/SXX/audit.md`）を実施（`Audited`）。
6. 監査判定が `PASS` または `PASS WITH NOTES`（**`FAIL = 0`**）であることを確認し、下流への申し送り事項を `outputs/audit_handoff_notes.md` へ追記、`2_pages/SXX/README.md` を完成させて **`Documented`** とする（**AI は `approval.md` を作成せず、`Frozen` にしない**）。

### 2.2 Phase 2 即時アンドン条件（1 件でも該当したら残頁へ進まず即停止）
1. 独立 PDF 監査で **`FAIL >= 1`** が出た。
2. 同一頁の作図・視覚調整・エラー修正が **2 周目** に入る。
3. Phase 1 凍結契約からの逸脱（部品追加/変更、定数変更、NetPort 追加/改名、`NT*` 追加/削除）が必要になった。
4. `bom.csv` への `NT*` 混入、`netlist_verify.json` `errors > 0`、単独 DRC エラー／浮遊ピン `> 0` が発生した。
5. EasyEDA Pro MCP の通信障害・セッション不整合が発生した。

### 2.3 全 14 頁 `Documented` 到達後のバッチ人間検収
1. AI は全 14 頁横断の静的閉合検証（`--strict-cross-page` 100% 閉合）および自動生成トップブロック図、全頁ダッシュボード表、監査 `WARN/NOTE` ハイライト一覧をまとめて人間マネージャーへ提出する。
2. 人間マネージャーは全体俯瞰＋各頁 `schematic.png` / 要点を確認し、指摘がある頁のみ差し戻し（修正 → 再監査）、問題ない全頁に対して `2_pages/SXX/approval.md` を発行して `Frozen` とする。

---

## 3. 進捗トラッカー

- [x] **P0-1**: 骨格作成・`concept.md`・`development_plan.md`・`freeze_ledger.md`
- [x] **P0-2**: 環境プリフライト（MCP `doctor` OK / `parts.sqlite` OK / **`adx_reducer_pad` 本版 5 デバイス認識済**）
- [x] **P0-3**: `hardware/CORE-U/rev6/spec.md` v0.7 差分同期
- [x] **P1-1 / P1-2**: Phase 1 アーキテクチャ契約・14 頁マニフェスト・8 点 `NT*` マップ **`Frozen`**（`1_architecture/approval.md` `2026/12/01 19:37`）
- [x] **P2-1 / P2-2**: Phase 2 パイプライン整備 ＆ 14 頁自律連続生成・v1.1 `3V3` 強化（全 10 点 `NT*`）・バッチ人間検収 **`Frozen`**（`2_pages/approval.md` `2026/12/01 21:01`）
- [x] **P3-1 〜 P3-4**: Phase 3 統合・`One Net, One Rule` 注入・3-Way BOM・独立横断監査 **`Frozen`**（`3_nets/approval.md` `2026/12/01 21:37`）
- [x] **P4-1 〜 P4-3**: Phase 4 協働 Pre-Place（Rev 2・8858 §3.1 禁止帯 8/8・70/70 配置・未配線 DRC 0） **`Frozen`**（`4_preplace/approval.md` `2026/12/01 22:33`）
- [ ] **P5-0 〜 P5-3**: Phase 5（`5_route/`）3 局所 Region Rule 証明・非 GND 全 57 ネット配線・`NT*` 10/10 橋接同期・リターンパス確認・`Frozen`（**着手中**）
- [ ] **P6-1 〜 P6-4**: Phase 6（`6_finish/`）GND ベタ・全ビア・放熱・ティアドロップ・シルク・Live DRC 完全 0・`verify_reducer_pads.py` ＆ 独立 PCB/DFM 監査（`FAIL: 0`）・最終 `Frozen`
- [ ] **P7-1 〜 P7-3**: JLCPCB 発注・実機 Bring-Up・総括＆PBP 汎用ツール昇格
