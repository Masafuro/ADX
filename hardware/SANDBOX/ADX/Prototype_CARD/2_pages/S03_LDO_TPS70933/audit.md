<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立敵対的 PDF 監査レポート：`S03_LDO_TPS70933`（`ADX Prototype CARD`）

- **監査対象ページ**: `2_pages/S03_LDO_TPS70933`（親部品：`U0301` / `TPS70933DBVR` / `C89347`）
- **監査実施日**: 2026-12-03
- **監査ロール**: 独立 Read-Only 敵対的ハードウェア監査 AI（PBP R3 / ANDON Development 隔離コンテキスト）
- **適用規約**: `hardware/pbp/pbp_audit_playbook.md` v3.0（§1–§2: `P2-01`〜`P2-07`）、`hardware/pbp/pbp_naming_convention.md` v1.0、`docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0` §4.1 / §4.5）、`hardware/SANDBOX/ADX/Prototype_CARD/concept.md`
- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL: 0 / WARN: 2 / PASS: 5`**
- **ゲート通過可否**: **`CLEARED`**（`FAIL = 0`。下記 2 件の `WARN` を人間マネージャーが認知・下流申し送りすることを条件に凍結可）

---

## 1. 一次検証入力データ ＆ R9 鮮度確認

設計側要約に一切依拠せず、以下の実ディスク一次ファイルおよび原本メーカー PDF 全頁を直接読取・再計算した。

| 種別 | 対象ファイル（実ディスク検証済） | SHA-256（先頭 16 桁） / 鮮度・整合 |
| :--- | :--- | :--- |
| **シート SSOT** | `2_pages/S03_LDO_TPS70933/sheet.json` | `654dc849b03a8e0c...`（`project_ref.json` と 100% **`[FRESH]`**） |
| **生ネットリスト** | `2_pages/S03_LDO_TPS70933/netlist.json` | 6 インスタンス（実部品 5 ＋ `NT0301` 1）、5 ネット |
| **ネット突合** | `2_pages/S03_LDO_TPS70933/netlist_verify.json` | `ok: true`、`errors: []`（5/5 ネット一致） |
| **単独 SCH DRC** | `2_pages/S03_LDO_TPS70933/drc.json` | Error `0`・浮遊ピン `0`・`SHOWDANDLING` warn `2`（`strictPass: false`） |
| **生 BOM** | `2_pages/S03_LDO_TPS70933/bom.csv` | 4 行 / 実部品 5 点、`NT*` 混入 **`0` 件** |
| **実描画画像** | `2_pages/S03_LDO_TPS70933/schematic.png` | マルチモーダル直接目視監査済 |
| **原本 PDF ①** | `parts_db/datasheets/C89347_TPS70933DBVR.pdf` (TI SBVS186G, Nov 2015) | `e296f2d753ea26c4...`（`parts.sqlite` と一致） |
| **原本 PDF ②** | `parts_db/datasheets/C29823_1206B475K500NT.pdf` (FH General MLCC A0005) | `705023d3be045414...`（`parts.sqlite` と一致） |
| **原本 PDF ③** | `parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf` (YAGEO X7R V.26) | `61a606825ab314ea...`（`parts.sqlite` と一致） |
| **原本 PDF ④** | `parts_db/datasheets/C17477_0805W8F0000T5E.pdf` (UNI-ROYAL V.3) | `11cd644d5d8a34a6...`（`parts.sqlite` と一致） |

---

## 2. Gate 1 チェックリスト総括（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 実測エビデンス要約 |
| :-: | :--- | :-: | :--- |
| **`P2-01`** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `U0301` (`TPS70933DBVR`, DBV SOT-23-5) 全 5 ピンが TI SBVS186G §5 (p.4) と 100% 一致（`TPS709A`/`TPS709B` との誤認なし）。記名規約全 6 要素適合。 |
| **`P2-02`** | **絶対最大定格 ＆ ディレーティング** | **`WARN`** | 電圧・温度・電流定格は全品適合（`V_IN` 30V/32V は `ADX-BUS-SPEC-v5.0` §4.5 完全適合）。ただし **①高温環境での熱ディレーティング**（$5.5\,\text{V}/150\,\text{mA}$ で $P_D=330\,\text{mW}, \Delta T=+70^\circ\text{C} \Rightarrow T_A \ge 70^\circ\text{C}$ で $T_J>125^\circ\text{C}$）および **②$V_{\text{BUS}}=4.5\,\text{V}$ 最悪ドロップアウト余裕**（$V_{\text{DO,max}}=1.40\,\text{V} > 1.20\,\text{V}$）の 2 点に運用上限定義が必要。 |
| **`P2-03`** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | 通常起動（`EN` 浮遊自動 ON）、ホットプラグ過渡（`IN` 32V 耐圧・`EN` 孤立）、外部 3.3V 逆給電（`R0301` 切離し可＋内蔵逆流防止 $10\,\text{nA}$ typ）、出力短絡（無期限保護）、Bare DNP モードすべて安全。 |
| **`P2-04`** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | 出力容量は最悪ディレーティング後も $C_{\text{eff,min}} \ge 2.70\,\mu\text{F} \gg 1.5\,\mu\text{F}$（上限 $47\,\mu\text{F}$ 内・ESR $\ll 0.2\,\Omega$）。`U0301.3 (EN)`・`U0301.4 (NC)` 双方に PDF 根拠とネイティブ緑 `×` あり。DRC Error 0・浮遊ピン 0。 |
| **`P2-05`** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | `NT0301` (`ADX_RED_150_040`) の Pin 1 (`W` `1.50 mm`) → `VBUS`、Pin 2 (`T` `0.40 mm`) → `VBUS_LDO_IN` で向き正常。`add_into_bom: false` かつ `bom.csv` 混入 **`0` 件**。 |
| **`P2-06`** | **BOM・ネットリスト・視覚品質** | **`WARN`** | `netlist_verify` Error `0`、`bom.csv` 100% 一致、R9 `[FRESH]`。ただし **`schematic.png` で水平配置 `R0301` の属性 `150V` 上を `3V3` 緑ワイヤが横断重畳**（判読は可能）。また単独 `drc.json` にクロスページ電源 2 ネット由来の `SHOWDANDLING` warn 2 件あり（Phase 3 統合で 0 化要確認）。 |
| **`P2-07`** | **下流地雷の明示抽出** | **`PASS`** | PCB/PCBA/機構/ユーザー向け下流地雷 8 件（`EN` スタブ禁止、2 層放熱銅箔＆電流上限、出力容量累計 $47\,\mu\text{F}$ 上限、`C29823` 実厚 `1.90 mm` vs 3D `1.3 mm`、手はんだ熱衝撃、マーキング `SDG` 検品等）を抽出・明記済。 |

---

## 3. 詳細検証結果（一次エビデンス ＆ 独立再計算）

### 3.1 `P2-01`: 親部品 `U0301` 全ピン照合・パッケージ・記名規約

TI SBVS186G §5 **Pin Configuration and Functions**（PDF p.4）より、注文品番 **`TPS70933DBVR`**（Addendum p.21：SOT-23, DBV, 5-pin, Marking **`SDG`**, ACTIVE）は標準 **`TPS709: DBV Package`** に該当し、サーマルパッドは存在しない。

| Pin | PDF 定義 (`TPS709` DBV, p.4) | I/O | `netlist.json` (`gge3`) 実接続 | 回路図 `×` / 状態 | 判定 |
| :-: | :--- | :-: | :--- | :--- | :-: |
| **1** | **`IN`**（Unregulated input） | I | `VBUS_LDO_IN` (`NT0301.2`, `N_C0301.1`) | 接続済（Pin 1 ドットあり） | **PASS** |
| **2** | **`GND`**（Ground） | — | `GND` | 接続済 | **PASS** |
| **3** | **`EN`**（Enable; 浮遊で自動 ON、最大 `< 6.5 V`） | I | `""`（未接続・完全孤立） | **ネイティブ緑 `×` 付与済** | **PASS** |
| **4** | **`NC`**（No internal connection） | — | `""`（未接続） | **ネイティブ緑 `×` 付与済** | **PASS** |
| **5** | **`OUT`**（Regulated output; $\ge 2.2\,\mu\text{F}$ ceramic） | O | `3V3_LDO_OUT` (`N_C0302.1`, `N_C0303.1`, `R0301.1`) | 接続済 | **PASS** |

- 部品リファレンス記名規約（`pbp_naming_convention.md` v1.0）に対し全 6 要素（`U0301`, `N_C0301`, `N_C0302`, `N_C0303`, `R0301`, `NT0301`）が **6/6 適合**。

---

### 3.2 `P2-02`: 絶対最大定格・熱計算・ドロップアウト再計算（**`WARN`**）

| 部品 | パラメータ | 一次 PDF 定格（推奨 / 絶対最大） | 本設計最悪条件 | マージン / 判定 |
| :--- | :--- | :--- | :--- | :--- |
| **`U0301`** (`TPS70933DBVR`) | $V_{\text{IN}}$ | $2.7\text{–}30\,\text{V}$ / $-0.3\text{–}32\,\text{V}$ (p.5) | $4.5\text{–}5.5\,\text{V}$ (`ADX-BUS v5.0`) | **$5.45\times$**（§4.5 $\ge 10\,\text{V}$ 適合）**PASS** |
| **`U0301`** | $V_{\text{EN}}$ | $0\text{–}6.5\,\text{V}$ / $-0.3\text{–}7\,\text{V}$ (p.5, §7.4) | 浮遊（内部 $300\,\text{nA}$ PU） | 過電圧印加ゼロ **PASS** |
| **`U0301`** | $V_{\text{OUT}}$ | $3.3\,\text{V} \pm 1\%$ (DC, $-40\text{–}+85^\circ\text{C}$, p.6) / 絶対最大 $7\,\text{V}$ | $3.267\text{–}3.333\,\text{V}$ | **PASS** |
| **`U0301`** | $T_J$ | $-40\sim+125^\circ\text{C}$ / 絶対最大 $150^\circ\text{C}$ (p.5) | $R_{\theta JA}=212.1\,^\circ\text{C/W}$ | $5.5\,\text{V}$ 時：$T_A=50^\circ\text{C}\Rightarrow 150\,\text{mA}$ 可、$70^\circ\text{C}\Rightarrow \le 118\,\text{mA}$、$85^\circ\text{C}\Rightarrow \le 85\,\text{mA}$ **`WARN`** |
| **`N_C0301` / `N_C0302`** (`C29823`) | 定格電圧 / 温度 | $50\,\text{V}$ / X7R $-55\sim+125^\circ\text{C}$ | $5.5\,\text{V}$ / $3.3\,\text{V}$ | $9.1\times$ / $15.2\times$ **PASS** |
| **`N_C0303`** (`C14663`) | 定格電圧 / 温度 | $50\,\text{V}$ / X7R $-55\sim+125^\circ\text{C}$ | $3.3\,\text{V}$ | $15.2\times$ **PASS** |
| **`R0301`** (`C17477`) | ジャンパ電流 / 温度 | **$2\,\text{A}$ 定格（過負荷 $5\,\text{A}$）** / $-55\sim+155^\circ\text{C}$ | 最大 $150\,\text{mA}$（短絡時 $500\,\text{mA}$） | $13.3\times$ 余裕 **PASS** |

- **$V_{\text{BUS,min}} = 4.5\,\text{V}$ 時のドロップアウト余裕**: $I_{\text{OUT}} = 150\,\text{mA}$ 時の最大ドロップアウト $V_{\text{DO,max}} = 1.40\,\text{V}$ に対し利用可能ヘッドルーム $1.20\,\text{V}$（室温 typ $0.96\,\text{V}$ では維持、最悪条件での定電圧保証上限は概算 $\sim 120\,\text{mA}$）。

---

### 3.3 `P2-03`〜`P2-06`: 多モード・出力容量・`NT0301`・視覚品質

- **出力容量安定性**: $C_{\text{eff,min}} \ge 2.70\,\mu\text{F} \gg 1.5\,\mu\text{F}$（公称 $4.8\,\mu\text{F} \ll 47\,\mu\text{F}$ 上限）。ESR $\ll 0.2\,\Omega$。
- **物理実厚差**: `C29823`（`1206B475K500NT` `FC`）実厚最大 **`1.90 mm`**（3D モデル `1.3 mm` 比 `+0.60 mm`）、`U0301` 最大 **`1.45 mm`**（3D モデル `1.1 mm` 比 `+0.35 mm`）。
- **`NT0301`**: `ADX_RED_150_040`、Pin 1 (`W` `1.50 mm`) → `VBUS`、Pin 2 (`T` `0.40 mm`) → `VBUS_LDO_IN`、`bom.csv` リーク **`0` 件**。
- **`P2-06` `WARN` 所見**: `schematic.png` で水平配置 `R0301` の属性 `150V` 行を `3V3` 緑ワイヤが軽微横断（判読可能）。単独 `drc.json` の `SHOWDANDLING` 2 件（`$1N1`, `$1N8`）はクロスページ電源 `VBUS` / `3V3` 由来のため Phase 3 統合 DRC で `0` 化を確認する。

---

### 3.4 `P2-07`: 下流（G3〜G8 / ユーザー文書）への地雷申し送り

1. **`U0301.3 (EN)` 完全孤立**: パッドへスタブ・ビア・テストパッドを一切付けないこと（$300\,\text{nA}$ 高インピーダンス・フラックス洗浄注意）。
2. **放熱 ＆ 運用上限明記**: `U0301.2 (GND)` を広大な GND ベタ＋サーマルビアへ直結し、G7 `USER_GUIDE.md` に $5.5\,\text{V}$ 連続時の温度別電流上限（$50^\circ\text{C}: 150\,\text{mA}$ / $70^\circ\text{C}: \le 115\,\text{mA}$ / $85^\circ\text{C}: \le 85\,\text{mA}$）および $4.5\,\text{V}$ ドロップアウト（$\sim 120\,\text{mA}$）を明記。
3. **直近配置**: `N_C0301`・`N_C0302`・`N_C0303` を `U0301` ピン直近（$\le 2\,\text{mm}$）配置、`N_C0302/03` GND を `U0301.2` へ最短直結。
4. **出力容量上限 `$47\,\mu\text{F}$`**: 残余約 $42\,\mu\text{F}$ である旨を G3 確認＆ユーザー文書明記。
5. **実厚・検品・手はんだ**: `C29823` 実厚 `1.90 mm`・手はんだ $\le 350^\circ\text{C}/3\,\text{s}$、TI 正品 Marking **`SDG`** 検品（`TPS709A/B` 代替厳禁）、`NT0301` 橋接同期＆JLCPCB CAM 備考明記。

---

## 4. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目内訳**: **`FAIL: 0 / WARN: 2 / PASS: 5`**
- **ゲート通過可否**: **`CLEARED`**
- **サインオフ宣言**: 独立 Read-Only 監査 AI として 4 種の原本メーカー PDF・SSOT 規格・実ディスク生出力一式を直接検証・再計算した結果、`FAIL` 欠陥は **0 件** であることを確認した。残存 `WARN` 2 件（熱／ドロップアウト運用境界、`R0301` 軽微表示重畳＆統合 DRC 確認）を人間マネージャーが認知することを条件に **`S03_LDO_TPS70933` の Gate 2 通過（`CLEARED`）** を宣言する。
