<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP（Page-by-Page）ハードウェア開発標準 (`hardware/pbp/`)

**人間マネージャー × AI 設計パートナー × 独立監査 AI が協働し、安全・確実・再現可能に基板を設計・製造するための ADX 共通ハードウェア開発標準（v3.0）です。**

- **版数**: **v3.0**（2026-12-01 — `CORE-U_v2` Phase 1〜5 実証実験および `ADX Reducer Pad` ライブラリ本番化を経て、リポジトリ共通標準として策定）
- **適用対象**: `hardware/CORE-U/`, `hardware/CARD/`, `hardware/SANDBOX/ADX/CORE-U_v3/` を含む ADX 全ハードウェア開発プロジェクト
- **ライセンス**: ドキュメントは `CC-BY-4.0`（Tri-License 準拠）

---

## 1. ドキュメント構成（ロール別ガイド）

PBP 標準は、**「方法論（不変の原則）」** と **「監査基準」** と **「EDA 固有実戦知」** を明確に分離した 5 文書で構成されます。

| ファイル | 役割 | 主な読者・読むタイミング |
| :--- | :--- | :--- |
| **[README.md](README.md)** *(本書)* | 全体マップ・クイックスタート・新規プロジェクト立ち上げチェックリスト | 全員（最初に読む入口） |
| **[pbp_philosophy_and_spec.md](pbp_philosophy_and_spec.md)** | **開発哲学 ＆ 全体仕様** — なぜ PBP か、v1→v2→v3 の進化、人間 × AI 責任分界、3M Parent 則、One Net One Rule、全 5 Phase バトンタッチモデル | 人間マネージャー・設計参加前の全体理解 |
| **[pbp_rules.md](pbp_rules.md)** | **【現場規約 SSOT v3.0】** — 全 AI スレッド・人間が厳守する MUST / MUST NOT（R1〜R10、Phase 1〜5 の入出力・状態遷移・アンドン条件・Rework 2 クラス・SHA-256 鮮度管理・`approval.md` 不変原則） | **全設計 AI・監査 AI（スレッド開始時に必読）**・人間マネージャー |
| **[pbp_audit_playbook.md](pbp_audit_playbook.md)** | **独立敵対的監査プレイブック** — 別コンテキスト Read-Only AI が実施する Phase 2 単体 PDF 監査・Phase 3 横断＆BOM 3 点監査・Phase 5B PCB/Gerber/Drill/CPL/Reducer Pad バイナリ監査の統一合否基準 | **独立監査 AI（監査着手時に必読）**・設計 AI（事前自己点検） |
| **[pbp_easyeda_guide.md](pbp_easyeda_guide.md)** | **EasyEDA Pro × PBP 実戦運用ガイド** — 回路図作図規約、13×13 Safe Spacing・Region Rule、GUI `Lock` 協働プロトコル、Reducer Pad 同期＆検証 CLI、API/CPL/DFM 地雷回避集 | 設計 AI（EasyEDA スクリプト実装時）・人間（GUI 協働時） |
| **[pbp_naming_convention.md](pbp_naming_convention.md)** | **部品リファレンス記名規約（`[<Tag>_]<Prefix><PP><EE>`）** — 3M 親ページ番号 `<PP>` 連動採番、先頭制約タグ（`N_` 直近 / `K_` ケルビン）、タグ除去ベース一意性、EasyEDA Pro 実証結果 | 全設計 AI・監査 AI・人間（Phase 2〜5A） |

---

## 2. 全 5 Phase 開発フロー概要（v3.0 バトンタッチ標準）

```mermaid
flowchart LR
    P1["Phase 1\nアーキテクチャ & 頁分割\n(人間 × AI)"]
    P2["Phase 2\nPBP 回路図設計\n(AI + 独立PDF監査\n+ 1頁ごと人間凍結)"]
    P3["Phase 3\n統合・ネットレビュー\nOne Net, One Rule\n(AI注入 + 横断監査\n+ 人間凍結)"]
    P4["Phase 4\nPre-Place 配線ゼロ\n(AI仮置き ↔ 人間GUI Lock\n+ 人間凍結)"]
    P5A["Phase 5A\nPCB 実配線・ベタGND\nシルク・Reducer同期\n★ 人間主導"]
    P5B["Phase 5B\nDRC 0・バイナリ解析\n独立監査・製造出図\n★ AI主導 → 人間最終凍結"]

    P1 --> P2 --> P3 --> P4 --> P5A --> P5B
    P5B -. "FAIL 検出時 (アンドン)" .-> P5A
```

---

## 3. 新規ボードプロジェクト立ち上げクイックスタート

新しい Core / CARD プロジェクト（例：`hardware/SANDBOX/ADX/CORE-U_v3/`）を PBP v3.0 で開始する際の最小手順です。

1. **共通前提の環境確認（初回 1 回）**
   - EasyEDA Pro へ [adx_reducer_pad.elibz](../library/reducer_pad/easyeda/adx_reducer_pad.elibz) がインポート済みであることを確認する（手順：[hardware/library/reducer_pad/README.md](../library/reducer_pad/README.md)）。
   - EasyEDA Pro MCP ブリッジの運用安全規約（[agent/easyeda/agent_rules.md](../../agent/easyeda/agent_rules.md)）および `doctor` 疎通を確認する。
2. **プロジェクト骨格の作成**
   - プロジェクトルートに `concept.md`、`plan/freeze_ledger.md`、`report/`、`scripts/`、`outputs/` および工程ディレクトリ（`1_architecture/`, `2_pages/`, `3_nets/`, `4_preplace/`, `5_route/`）を用意する（標準構造：[pbp_rules.md](pbp_rules.md) R2）。
   - `concept.md` および `plan/freeze_ledger.md` 先頭に「適用規約：[hardware/pbp/pbp_rules.md](pbp_rules.md)（v3.0）」を明記する。
3. **AI スレッド開始時の必須インプット**
   - **設計 AI スレッド**: [pbp_rules.md](pbp_rules.md) ＋ [pbp_easyeda_guide.md](pbp_easyeda_guide.md) ＋ 対象ボードの `concept.md` / `plan/freeze_ledger.md` を通読してから着手する。
   - **独立監査 AI スレッド（必ず別コンテキスト・Read-Only）**: [pbp_rules.md](pbp_rules.md)（R1, R3）＋ [pbp_audit_playbook.md](pbp_audit_playbook.md) ＋ 一次データ（原本メーカー PDF・生 JSON・Gerber/Drill/CPL/BOM）のみを与えて実行する。

---

## 4. 関連共通資産・実証アーカイブ

- **共通 CAD ライブラリ**:
  - [ADX Reducer Pad Library](../library/reducer_pad/README.md) — 標準仕様書（[reducer_pad_spec.md](../library/reducer_pad/spec/reducer_pad_spec.md)）、`.elibz`、同期 CLI（[sync_reducer_pads.mjs](../library/reducer_pad/tools/sync_reducer_pads.mjs)）、監査 CLI（[verify_reducer_pads.py](../library/reducer_pad/tools/verify_reducer_pads.py)）
- **EasyEDA Pro ブリッジ規約**:
  - [agent/easyeda/agent_rules.md](../../agent/easyeda/agent_rules.md) / [operation_manual.md](../../agent/easyeda/operation_manual.md)
- **ADX 物理・バス規格（SSOT）**:
  - [8858 フォームファクタ仕様書](../../docs/ja/8858_formfactor.md) / [ADX-BUS-SPEC-v5.0](../../docs/spec/ADX_PINOUT.md)
- **PBP v3.0 の実証根拠となった一次レポート（`CORE-U_v2` ＆ `Reducer Pad`）**:
  - [CORE-U v2 PBP 開発手法実験 総括レポート](../SANDBOX/ADX/CORE-U_v2/report/core_u_v2_pbp_experiment_summary.md)
  - [Phase 2 PBP 回路図開発レポート ＆ 感想戦](../SANDBOX/ADX/CORE-U_v2/report/phase2_pbp_schematic_report.md)
  - [Reducer Pad R&D レポート](../SANDBOX/ADX/CORE-U_v2/report/reducer_pad_rd_report.md) / [ライブラリ検証完了レポート](../library/reducer_pad/report/reducer_pad_library_report.md)
  - [Phase 4 人間 × AI 協働 Pre-Place レポート](../SANDBOX/ADX/CORE-U_v2/report/phase4_collaborative_preplace_report.md)
  - [Phase 5 独立 PCB / DFM 監査レポート（Rev 2・`FAIL: 0`）](../SANDBOX/ADX/CORE-U_v2/5_route/pcb_audit.md)
