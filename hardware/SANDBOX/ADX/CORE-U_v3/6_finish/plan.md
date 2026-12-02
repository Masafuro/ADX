<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 6（`6_finish/`）実施計画書（Rev 2）— 電気的フィニッシュ（GND ベタ・全ビア・銅箔凍結）

- **前提状態**: Phase 5（[`5_route/`](../5_route/)）**`Frozen`**（`2026-12-02`）
  - 非 GND 全 `61 / 61` ネット完了・`14 / 14` 点 `NT*` 橋接同期済・Live 非 Connection DRC `0` 件・残り未接続は **`GND` 61 パッドのみ**。
- **工程分離方針（1 Phase = 1 関心事）**:
  - **Phase 6（`6_finish/`）**：**電気的フィニッシュ（銅箔・ベタ・ビア・DRC 完全 `0`）に 100% 集中**して銅箔形状を凍結（`6_finish/approval.md`）。
  - **Phase 7（`7_silk/`）**：**シルク整理・3D 外観・製造データ一括出力・`verify_reducer_pads.py` 全 7 項目 PASS・別コンテキスト独立 PCB/DFM 敵対監査（`FAIL: 0`）・最終出図凍結（`7_silk/approval.md`）** へ完全移管。
- **確定方針（人間合意済）**:
  - **GND ベタ**：**案 A（ハイブリッド全面 GND ベタ）** — Bottom 全面 GND ＋ Top 全面 GND（`Keep Island = No`・`Via = Direct`・一般 SMD/THT `Pad = Spoke 0.25 mm`・EP `Direct`・8858 禁止帯 8 領域自動回避・Phase 3 `Safe Spacing` による USB 差動/アナログ自動離隔）。
- **協働スタイル（Phase 5 感想戦の知見を継続）**:
  - 各ステップごとに **自動スナップショット＋Live DRC ゲート＋高コントラスト PNG 可視化 → 人間確認／GUI 微調整 → 次ステップ** のループで進め、無理・違和感・上位起因の詰まりがあれば即アンドン停止する。

---

## 1. Phase 6（電気的フィニッシュ）完了条件（Exit Criteria）

1. **Live EasyEDA PCB DRC 完全 `0`（`totalErrors == 0`, `conn == 0`, `nonConn == 0`）** — `GND` 61 パッド含む全 62 ネット 100% 接続。
2. **全 14 点 `NT*` Reducer Pad 橋接維持 ＆ 再同期完了**（`sync_reducer_pads.mjs`：`14 / 14` 永続化＋ベタリビルド）。
3. **決定論 電気・銅箔・ビア検証 全項目 PASS**（`6_finish/copper_verification.json`）：
   - 人間 Lock 5/5（`CN1001, J0301, J0601, LED1101, LED1301`）ズレ `0.000 mm`
   - 全ビア穴径 `>= 0.30 mm`（JLCPCB 標準無料枠 100%）＆ Bottom ビア 100% テンティング
   - 8858 禁止帯 `8 / 8` 保全・Constraint Region `0` 個
   - `U0101` 直下 GND ビア `0` 本・`M1〜M4` 真下ビア `0` 本
   - R9 `source_sheets_sha256` **`[FRESH]`**（14 / 14 頁一致）
4. **正本レビュー画像 3 点**（`6_finish/finish_overview.png`, `6_finish/finish_top.png`, `6_finish/finish_bottom.png`）を出力・目視確認後、人間マネージャーが **`6_finish/approval.md`** で電気・銅箔を **`Frozen`** 確定。

---

## 2. 61 個の `GND` パッド分類 ＆ 接続戦略

| カテゴリ | 対象パッド（計 61 点） | 接続・ビア方針（すべて `0.30 / 0.60 mm` 標準無料ビア・Bottom テンティング） |
| :--- | :--- | :--- |
| **① THT 貫通ピン**（13 点） | `CN1001` (.1/.3/.5/.11/.16), `J0301` シェル (.17〜.20), `J0601` シェル (.7×4) | Bottom/Top 全面 GND ベタへ自動接続（`Spoke 0.25 mm`）。`J0301`/`J0601` シェル付近に ESD 放電用スティッチングビアを添える。 |
| **② IC 露出サーマルパッド (EP)**（2 点） | `U0901.21` (`1.65×1.65 mm`), `U0201.11` (`3.20×2.30 mm`) | **Direct 接続**＋はんだ吸い込み抑制の適正本数：<br>・`U0901.21`：対角 **2 本**（中心比 `±0.38, ±0.38 mm`）<br>・`U0201.11`：横 **2 本**（`1×2`, ピッチ `1.20 mm`） |
| **③ 放熱・静粛クリティカル IC**（2 点） | `U0701.2` (`TPS70933` SOT-23-5), `U0101.8` (`TPS259470` HotRod) | ・`U0701.2`：周囲空き帯へ Top GND ベタ＋サーマルビア **3〜4 本**（$R_{\theta JA}$ 低減）。<br>・`U0101.8`：**`U0101` 直下 GND ビア厳禁**（中央 Pin 5/6 は VBUS）。東側へ短く引き出して静かに専用ビア 1 本。 |
| **④ バイパス／フィルタ コンデンサ**（15 点） | `C0601.2`, `N_C0101.2`, `N_C0102.2`, `N_C0701.2`, `N_C0702.2`, `N_C0801.2`, `N_C0901.2`, `N_C0902.2`, `N_C0201.2`, `N_C0202.2`, `N_C0203.2`, `N_C0401.2`, `N_C0501.2`, `C0802.2`, `C0103.2` | **各コンデンサごとに専用 GND ビア 1 本**（パッド外 `0.6〜1.0 mm` ドッグボーン、幅 `0.30〜0.40 mm`、複数コンデンサ共有禁止）。 |
| **⑤ TVS / ESD / ダイオード / FET**（7 点） | `N_D0601.2` (`SMF12A`), `U0401.2` (`USBLC6`), `D0701.2`, `D0101.2`, `Q1201.2`, `Q1401.2`, `LED1101.1` | ・`N_D0601.2`：サージ帰還のため太短引き出し＋**並列 2 ビア**。<br>・`U0401.2`：`USB_COM_DP/DN` 差動線を傷つけない最短位置へ専用ビア。<br>・その他：パッド直近に専用ビア 1 本。 |
| **⑥ USB-C SMD GND・IC ピン・抵抗**（22 点） | `J0301` (.A1/.B12, .A12/.B1), `J0601` (.B12, .A12), `U0901.3`, `U0201.3`, `U0501.3`, `U0801.1/.2`, `R0102/0104/0105/0301/0302/0502/0601/0602/0803/0903/1201` (.2) | ドッグボーン短配線（`0.25〜0.30 mm`）＋直近ビア 1 本（`J0301.A1/B12`・`.A12/B1`・`U0801.1/2` の隣接ペアは最短で束ねて直近ビア）。 |

---

## 3. 実施ステップ（3 ステージ — 電気的フィニッシュ専念）

### Step 6.1：Bottom 全面 GND ベタ ＆ 61 パッド全 GND ビア接続
- 事前スナップショット保存（`outputs/snap_pre_p6_gnd_vias.json` + `--rollback`）。
- Bottom 層全面 GND ベタ（`88.0 × 58.0 mm`, 8858 禁止帯自動回避, `Keep Island = No`, `Via = Direct`, `Pad = Spoke 0.25 mm`）を生成。
- カテゴリ ②〜⑥ の全 48 SMD GND パッドへドッグボーン＋専用 `0.30 / 0.60 mm` ビアを配置。
- **ゲート**：Live PCB DRC **`totalErrors == 0`**（全 62 ネット 100% 接続！）達成 → 拡大レビュー PNG 確認・人間 GUI 微調整。

### Step 6.2：Top 全面 GND ベタ（案 A）＆ リターン／スティッチングビア ＆ ティアドロップ
- Top 層全面 GND ベタ（`Keep Island = No`, `Via = Direct`, 一般 `Pad = Spoke 0.25 mm`, EP `Direct`, 8858 禁止帯自動回避）を生成。
- **層遷移リターン GND ビア**（主要 L1↔L2 信号ビア近傍）および **スティッチングビア**（基板外周 8858 禁止帯内側 `~7 mm` 間隔、Bottom スリット両側、Top パッチ両端、`M1〜M4` 真下除外）を配置。
- 必要に応じてティアドロップ設定（パッド／ビア付け根補強）を適用。
- `sync_reducer_pads.mjs` 再同期（`14 / 14` 橋接維持＋ベタリビルド）→ Live PCB DRC **`totalErrors == 0`** 確認 → レビュー PNG 確認・人間 GUI 微調整（浮遊ヒゲ銅の除去等含む）。

### Step 6.3：電気的フィニッシュ最終検証 ＆ `6_finish/` 正本完備・凍結
- `6_finish/` へ電気的フィニッシュ正本一式を出力：
  - `6_finish/README.md`
  - `6_finish/sync_report.json`（`14 / 14` 同期証跡）
  - `6_finish/pcb_drc_report.json`（`totalErrors == 0`, `conn == 0`, `nonConn == 0`）
  - `6_finish/copper_verification.json`（Lock 5/5・全ビア `>= 0.30 mm`・テンティング・8858 禁止帯 8/8・聖域・`U0101`/`M1〜M4` 禁止チェック・R9 `[FRESH]`）
  - `6_finish/finish_overview.png` / `6_finish/finish_top.png` / `6_finish/finish_bottom.png`
- 人間マネージャーが **`6_finish/approval.md`** を作成して電気・銅箔を **`Frozen`** 確定 → **Phase 7（`7_silk/`）** へバトン渡し！

---

## 4. 次工程への引継ぎ：Phase 7（`7_silk/`）スコープ
- 銅箔・ビア・ベタは **`6_finish/` 凍結状態から 1 µm も動かさず**、以下に専念する：
  1. Top シルク整理（全 74 部品 0° 正立・パッド非重畳・`NT*` シルク整理・極性/Pin 1・機能ラベル・基板名/版数）＆ GUI / 3D 外観確認
  2. 製造データ一括出力（`7_silk/manufacturing/`：Gerber ZIP / Drill / BOM / 生 CPL）
  3. `verify_reducer_pads.py` 全 7 項目 PASS（クリーン UTF-8 CPL 生成 ＆ BOM 1:1 突合 ＆ Gerber マスク/ペースト開口 0 実証）
  4. **別コンテキスト独立 Read-Only PCB / DFM 敵対監査（`7_silk/pcb_audit.md`：`FAIL: 0` 必須）**
  5. 人間最終製造承認（`7_silk/approval.md`：`Frozen`）
