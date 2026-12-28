<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX 8858 Form Factor v0.2 ドキュメント再編計画書

- **文書 ID**: `PLAN-ADX-DOC-002`
- **文書バージョン**: `v1.0`
- **作成日**: 2026-12-20
- **ステータス**: **全フェーズ（Phase 1〜4 ＆ 最終監査）実施完了**（2026-12-20）
- **上位規約**: [PLAN-ADX-DOC-001（リポジトリ区画憲法）](ADX_DOCUMENTATION_REALIGNMENT_PLAN.md) / [docs/README.md（Permalink 契約）](../../docs/README.md)
- **根拠となる新規設計成果物**:
  - [CORE-U v4 設計仕様提案書](../../hardware/CORE-U/v4/spec_proposal.md)
  - [ADX Reference CARD v1 構築計画・実績](../../hardware/CARD/Reference/v1/plan.md)（EasyEDA Pro DRC `0/0` PASS・Gerber 検証済）
  - [ADX 8858 v1 標準筐体 設計構想書（build123d Phase 1）](../../hardware/CARD/Reference/v1/enclosure/concept.md)（`96.0 × 90.0 × H24.0 mm`・`C3.0` 面取り・干渉 `0.0000 mm³`）
  - [PCB 用タイポグラフィルール](../../memo/REPORT/development/PCB_TYPOGRAPHY_RULES.md)（4 段階フォントスケール・90° ピンアサイン帯）

---

## 1. 背景と目的（Why Realign Now?）

現行の公開仕様書（`docs/en/8858_formfactor.md` / `docs/ja/8858_formfactor.md`）は **`v0.1-alpha`（2026-12-01）** の時点のまま停止しており、直近の設計検証で確定した以下の一連のブレイクスルーと大きく乖離している。

1. **基板メカニカルの刷新**：角部 `C0`（V カット前提）から **`R = 4.0 mm` フィレット** へ移行し、20P IDC を垂直 `(44.0, 51.0)` から **Right-Angle Eject Header（`C221002`）`(44.0, 47.0)` / `180°`（背面出し・案 B）** へ刷新。
2. **筐体アーキテクチャの確定**：タカチ `W=70 mm` 前提から、20P リボンケーブルを完全内蔵できる **`96.0 × 90.0 × H24.0 mm` スロットイン標準筐体**（交換式フロントプレート＋脱着リアカバー＋サポートゼロ FDM 造形、`build123d` 干渉ゼロ実証済）へ進化。
3. **量産 DFM とシルク設計の標準化**：深セン偏差値 50 工場を基準としたベンダー中立 DFM（ルーター外形＋タブ／向かい合わせ面付け、`FAB ID ZONE` 規約）および科学的根拠に基づく **PCB 4 段階タイポグラフィルール** を策定・`Reference CARD v1` で実装検証済み。

本計画では、`PLAN-ADX-DOC-001` で定めた **Permalink 契約（既存 URL 不動）** と **区画憲法（`docs/` は `memo/` に依存しない）** を厳守しつつ、全公開仕様・ガイドライン・ハードウェア案内・Web サイトを **`8858 Form Factor v0.2`** 基準へ段階的に引き直す。

---

## 2. `8858 v0.1-alpha` → `v0.2` 技術差分マスター（改訂の唯一基準）

改訂作業中の数値ブレを防ぐため、すべての文書は以下の差分表を SSOT として統一記述する。

### 2.1 不変・完全互換項目（`v0.1-alpha` 資産と 100% 互換）
| 項目 | 確定仕様 | 互換性 |
| :--- | :--- | :--- |
| **基板外形サイズ** | `88.0 × 58.0 mm`（板厚 `1.6 mm`） | 完全互換 |
| **M3 取付穴・座面クリアランス** | `Φ3.30 mm` NPTH × 4、ピッチ `76.0 × 46.0 mm`（端から `6.0 mm`）、座面禁止帯 `Φ10.0 mm` | 完全互換 |
| **カードガイド領域** | 左右端 `3.0 mm` 幅（直線部 `50.0 mm` がガイド溝へ係合） | 完全互換 |
| **前面 I/O Edge 幅** | 下辺中央 `66.0 mm`（`X = 11.0 〜 77.0 mm`） | 完全互換 |
| **光学アライメントマーカー** | `M1〜M3` ブルズアイ + `M4` DataMatrix ECC200（ピッチ `76.0 × 30.0 mm`・キラル表裏判別） | 完全互換 |
| **20P バス電気仕様** | **`ADX-BUS-SPEC-v5.0`**（`P01〜P11`, `VBUS 2×2`, `GND` 5 ピン, `4.5〜5.5V`） | **変更なし（非改変）** |

### 2.2 `v0.2` での主要変更・新規追加項目
| 項目 | 旧 `v0.1-alpha` (2026-12-01) | **新 `v0.2` (2026-12-20)** |
| :--- | :--- | :--- |
| **角部加工** | `C0`（直角・ストレート V カット前提） | **`R = 4.0 mm` 四隅フィレット**（直線辺 `80.0 × 50.0 mm`、スロットイン導入性・安全性向上） |
| **20P IDC コネクタ** | 垂直（Vertical）`(44.0, 51.0) mm` | **Right-Angle Eject Header**（基準品 `C221002` / Nextron `Z-230011020209`）**`(44.0, 47.0) mm`, `180°`（+Y 背面出し）** |
| **IDC 張り出し・ボス** | 基板内収容（張り出しなし） | ボディ `+3.48 mm`（`Y=61.48`）、閉ラッチ `+14.40 mm`（`Y=72.40`）、ケーブル曲げ包絡 `Y=83.5 mm`、位置決めボス `Φ2.80 × 2` (`(26.73, 46.47)` / `(61.27, 46.47)`) |
| **上下辺 Prohibited Area** | 全禁止（部品＋銅箔） | `EDGE_T` / `EDGE_B`（`0.508 mm`）は **銅箔禁止のみ（部品オーバーハング許可）** へ変更（`C221002` / USB-C `+1.0〜+1.5 mm` 突き出し適合） |
| **有効回路エリア / 想定搭載** | `66.0 × 44.0 mm`（Pi Zero / CM0 / CM4 記載あり） | `66.0 × 44.46 mm`（実質実装帯 `~36 mm`）。MCU・専用拡張 CARD＋標準筐体に焦点を明確化（Pi 系キャリア想定は削除・整理） |
| **標準筐体・奥行** | 奥行 `70 mm`・タカチ `MB7-5-10` 推奨 | **ケーブル内蔵スリム・スロットイン筐体 `96.0 × 90.0 × H24.0 mm`**（外壁 `C3.0` 面取り・交換式フロントプレート・脱着リアカバー・`build123d` パラメトリック公開）＋ 2 段 `H40` / PLC 縦挿し `H100×D90×20mm/slot` |
| **前面 I/O 突き出し規約** | 未規定 | USB Type-C 等の前面コネクタは基板下辺 `Y=0` から **`+1.0〜+1.5 mm` 突き出し** を推奨（前面クリアランス `1.0 mm` + プレート厚 `2.0 mm` と整合） |
| **パネル面付け & DFM** | `2×3 = 6 pcs` ストレート V カット（`186×184`） | **ルーター外形＋タブ（マウスバイト）／向かい合わせ（Head-to-Head）面付け**。特定工場依存を排した **ベンダー中立 DFM**（偏差値 50 工場基準＋`FAB ID ZONE` 規約） |
| **シルク・タイポグラフィ** | 未規定 | **4 段階フォントスケール**（`H1 2.70 / H2 2.00 / Body 1.50 / Caption 1.10 mm`, 最小線幅 `0.15 mm`）、90° 縦書き 1:1 ピンアサイン帯、`Φ7.0 mm` M3 ワッシャー円、4 階層 UX シルク |
| **公式リファレンス実装** | `hardware/CARD/Reference/concept.md`（CAD 更新待ち） | **`hardware/CARD/Reference/v1/`**（EasyEDA Pro テンプレート DRC `0/0` PASS・Gerber・`build123d` 筐体 STEP/STL 完備） |

---

## 3. 情報アーキテクチャ方針（区画憲法・互換性の扱い）

1. **既存 Permalink の絶対維持（移動・改名禁止）**
   - `docs/en/8858_formfactor.md`、`docs/ja/8858_formfactor.md`、`docs/en/adx_formfactor_guidelines.md`、`docs/ja/adx_formfactor_guidelines.md` は **パスを変えず中身を `v0.2` へ改訂** する。
2. **PCB タイポグラフィルールの `docs/` 公式昇格**
   - `docs/` から内部メモ（`memo/`）への依存リンクを避けるため、[memo/REPORT/development/PCB_TYPOGRAPHY_RULES.md](../../memo/REPORT/development/PCB_TYPOGRAPHY_RULES.md) をベースに公式ドキュメントを新設する：
     - **`docs/en/pcb_typography_rules.md`**（英語正本）
     - **`docs/ja/pcb_typography_rules.md`**（日本語版）
   - [docs/README.md](../../docs/README.md) の `[SSOT]` ナビゲーションへ登録する（`memo/` 側の調査レポートは根拠資料として保全）。
3. **実機既存ボード（`CORE-U v3` / `Prototype CARD`）の正確な位置づけ**
   - **`CORE-U v3`** および **`Prototype CARD`** は `8858 v0.1-alpha`（`C0`＋垂直 IDC）で製造・検証済みの現行実機資産であるため、過去の検証ログや `CORE-U/v3/` 配下は **一切改変しない**。
   - `8858_formfactor.md` 内に **「`v0.1-alpha` からのマイグレーション ＆ 互換性マトリクス」** を設け、`CORE-U v3`（`v0.1-alpha` 実績機）と `Reference CARD v1` / `CORE-U v4`（`v0.2` 準拠）の関係を明快に示す。
4. **対象外（今回触らない範囲）**
   - `docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0` は電気仕様不変のため非改変）
   - `docs/spec/mcu_mapping/*`（MCU マッピング不変のため非改変）
   - `docs/blog/`（公開済み開発ログ・CDN 画像のため非改変）
   - `hardware/CORE-U/v3/`（実機検証済リビジョンのため非改変）
   - `hardware/VERSO-2/`（別ラインのため非改変）

---

## 4. 改訂対象ファイル一覧 ＆ 4 段階実行ロードマップ

**「日本語コア仕様で設計意図を確定 → 英語正本（SSOT）へ同期 → リポジトリ案内・Web サイトへ展開 → 機械監査」** の 4 フェーズで実施する。

### Phase 1：日本語コア規格の引き直し（レビュー基準の作成）
まず日本語で仕様表現・数値・図表を完全に固め、ユーザーレビューを通す。

| 対象ファイル | 操作 | 主な改訂内容 |
| :--- | :---: | :--- |
| `docs/ja/8858_formfactor.md` | **全面改訂** | ステータスを **`v0.2`** へ更新。`v0.1-alpha → v0.2` 進化表、角 `R=4.0`・Right-Angle `C221002` `(44.0, 47.0)` 座標・ボス・張り出し包絡、`COPPER_PROHIBIT` 修正、標準スロットイン筐体（`96×90×24` / `C3.0`）仕様、ルーター面付け＆ベンダー中立 DFM、`Reference CARD v1` リンクへ刷新。 |
| `docs/ja/pcb_typography_rules.md` | **新規作成** | `memo/REPORT/development/PCB_TYPOGRAPHY_RULES.md` を公開規格体裁へ整備（4 段階トークン・90° 縦書きピンアサイン帯・`Φ7.0` ワッシャー円・4 階層 UX シルク・`FAB ID ZONE` 規約）。 |
| `docs/ja/adx_formfactor_guidelines.md` | **改訂** | §4.1 Right-Angle Eject Header 標準化、§4.2 `8858 v0.2` 寸法・`R=4.0`・USB-C 突き出し規約、シルク＆タイポグラフィ参照セクション追加、§7 開発者チェックリスト更新。 |

> **レビューゲート G1**：Phase 1 完了時点でユーザー確認を実施し、数値・方針・表現に違和感がないことを確認してから Phase 2 へ進む。

---

### Phase 2：英語正本（SSOT）への完全同期 ＆ 旧規格バナー整備
Phase 1 で確定した内容を、すべての数値・座標・RFC 2119 レベルを 100% 一致させて英語正本へ反映する。

| 対象ファイル | 操作 | 主な改訂内容 |
| :--- | :---: | :--- |
| `docs/en/8858_formfactor.md` | **全面改訂** | 日本語版 `v0.2` と 1:1 完全同期（英語正本 SSOT）。 |
| `docs/en/pcb_typography_rules.md` | **新規作成** | 日本語版と 1:1 完全同期。 |
| `docs/en/adx_formfactor_guidelines.md` | **改訂** | 日本語版と 1:1 完全同期。 |
| `docs/en/8854_formfactor.md` / `docs/ja/8854_formfactor.md` | **軽微更新** | 冒頭誘導バナーの「Official Alpha / V-scoring / vertical IDC / W=70」表記を **`8858 Form Factor v0.2`** の現行要点へ更新（本文の旧規格記録は保持）。 |
| `docs/en/8748_formfactor.md` / `docs/ja/8748_formfactor.md` | **軽微更新** | 同上、冒頭誘導バナーのみ `v0.2` へ整合。 |
| `docs/README.md` | **追記** | `[SSOT]` ナビゲーションに `pcb_typography_rules.md`（EN / JA）と `8858 v0.2` 注記を追加。 |

---

### Phase 3：ハードウェア案内・リファレンス層の同期
設計本体（`hardware/`）の目次と規格間のリンク切れ・鮮度ズレを解消する。

| 対象ファイル | 操作 | 主な改訂内容 |
| :--- | :---: | :--- |
| `hardware/README.md` | **改訂** | `ADX Reference CARD v1`（`8858 v0.2` マスターテンプレート＋`build123d` 標準筐体 Phase 1）および `CORE-U v4`（次期 `v0.2` 移行設計中）の記載を追加。`CORE-U v3` が現行実機検証済フラッグシップである旨は明示維持。 |
| `hardware/LINEUP.md` | **改訂** | 関連規格・Wave 1 補足として `8858 v0.2` リファレンス（基板テンプレート＋標準筐体）と `CORE-U v4` 位置づけを追記（`v1.2` へ更新）。 |
| `hardware/CARD/Reference/v0/concept.md` | **ヘッダ追記** | 冒頭に「本資料は `v0.1-alpha`（垂直 IDC）検討版。現行 `8858 v0.2` 実装は `v1/plan.md` および `v1/enclosure/concept.md` を参照」の案内バナーを追加。 |

---

### Phase 4：玄関口 README ＆ 公開サイト（`site/`）同期 ＋ 最終監査
リポジトリ最上位の玄関口と `ARLE.cc`（Astro Starlight）を同期し、機械チェックで完了を保証する。

| 対象ファイル | 操作 | 主な改訂内容 |
| :--- | :---: | :--- |
| `README.md` | **改訂** | `Open Enclosure` 説明の `Pure C0 rectangle / straight V-cut` 表記を `8858 v0.2`（`R=4.0 mm`、Right-Angle Eject Header、標準スロットイン筐体）へ刷新。`PCB Typography Rules` へのリンク追加。 |
| `docs/ja/README.md` | **改訂** | 同上（日本語玄関口の同期）。 |
| `site/src/content/docs/adx/standards.mdx` | **改訂** | `8858 Form Factor` を **`v0.2`** へ更新し、`PCB Typography & Silkscreen Rules` 行を Active Specifications 表に追加。 |
| `site/src/content/docs/adx/index.mdx` | **改訂** | `Open Enclosure` 行の `v0.1-alpha / C0` 表記を `v0.2` へ同期。 |
| `site/src/content/docs/ja/adx/index.mdx` | **改訂** | 同上（日本語概要ページの同期）。 |

---

## 5. 完了条件・検証ゲート（Definition of Done）

Phase 4 完了時に以下の自動・目視チェックをすべてパスすること：

1. **旧仕様残存監査（grep チェック）**
   - `README.md`, `docs/en/8858_formfactor.md`, `docs/ja/8858_formfactor.md`, `docs/en/adx_formfactor_guidelines.md`, `docs/ja/adx_formfactor_guidelines.md`, `site/src/` 内で、`51.0` / `MB7-5-10` / `Vカット` / `V-Scoring` / `C0` / `v0.1-alpha` が **「旧版との比較・互換履歴」以外の現役仕様記述として残っていないこと**。
2. **日英数値・座標の完全一致**
   - `88.0 × 58.0`, `R=4.0`, `(44.0, 47.0)`, `61.48`, `72.40`, `83.5`, `Φ2.80`, `96.0 × 90.0 × 24.0`, `C3.0`, `2.70 / 2.00 / 1.50 / 1.10`, `0.15` が EN/JA 全文書で一字一句一致していること。
3. **リンク・Permalink 検証**
   - 新設・更新したすべての相対 Markdown リンクが存在するファイルを指しており、かつ `docs/README.md` の不動パスが一切移動・削除されていないこと。
4. **Web サイトビルド確認**
   - `site/` の Astro ビルド（またはリンクチェック）でエラーが出ないこと。

---

## 6. 承認前確認事項（ユーザー判断ポイント）

実行（Phase 1 着手）前に、以下の 2 点をご確認いただきたい：

1. **標準筐体仕様の配置先**:
   - `96.0 × 90.0 × H24.0 mm` スロットイン標準筐体の寸法・公差は、まず **`8858_formfactor.md` 内の筐体セクション（§2 / §8）** に要点統合＋ `hardware/CARD/Reference/v1/enclosure/concept.md` へ詳細リンクする構成でよいか？（将来 Phase 2/3 で大きくなったら `docs/en/8858_enclosure.md` へ独立分離も可能）
2. **`PCB Typography Rules` の `docs/` 昇格**:
   - 上記 Phase 1〜2 の通り、`docs/ja/pcb_typography_rules.md` および `docs/en/pcb_typography_rules.md` として独立公開規格に昇格させる方針でよいか？（それとも `adx_formfactor_guidelines.md` の 1 章として統合する方が好みか？）
