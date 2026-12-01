<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 独立 PDF 敵対的監査レポート：`S06_USB_POW_6P`（Gate 1）

- **対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S06_USB_POW_6P/`
- **親部品（3M Parent）**: `J101` — `HH 6P TYPE-C (Y026X)`（LCSC: `C52711237`）
- **対象 `sheet.json` SHA-256**: `e7bf1ff73c85d478351a729423d67ae552abe3bcf472fd85ae8db8252db75c43`
- **監査実施日**: 2026-12-01
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（`conversationId: 9c582bf7-3596-45a9-8e18-a51f84d86ab6`、図面拡大直接視覚読取・一次データ検証）

---

## 1. 監査結果サマリー（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 主な一次エビデンス所見 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `J101` 全 7 論理ピン・10 パッド（6 SMD＋4 SLOT）および `D101` 極性（Pin 1=K→`USB_POW_VBUS`, Pin 2=A→`GND`）が原本 PDF と完全一致。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`WARN`** | 電圧・電流・電力・`SMF12A` クランプ協調（$V_C \le 19.9\text{V} < 23\text{V}$ `U101` Rec / `< 28\text{V}` Abs Max）全適合。`WARN`: `J101` 動作上限 `+85℃` は Mode 1 理論仕様 `+85℃` に対しディレーティング `0℃`（非接続・§8 恒温槽実証必須）。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | Mode 1 逆流ゼロ、Mode 2/3 独立 `5.1 kΩ`×2 対応、12V 誤挿し安全（`SMF12A` 非導通＋`U101` OVLO 遮断）、負電圧クランプ成立。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`WARN`** | USB-IF 総入力容量 `C102(4.7µF)+S01 C101(0.1µF)=4.80µF << 10µF`、意図的 N.C. なし。`WARN`: `C102` 実厚最大 **`1.90 mm`**（`FC`）に対し EasyEDA 3D モデルが **`1.30 mm`**（`+0.60 mm` 過小表示）。 |
| **P2-05** | **Reducer Pad (`NT*`) 適合性** | **`PASS`** | 契約通り本頁 `NT* = 0` 点、`bom.csv` 混入 `0` 件。 |
| **P2-06** | **BOM・ネットリスト・DRC・視覚品質** | **`PASS`** | `drc.json` `strictPass=true`、`netlist_verify.json` `errors=0`（4/4）、BOM 5 点/4 品番完全一致、`schematic.png` 鮮明。 |
| **P2-07** | **下流地雷の明示抽出** | **`WARN`** | `J101` THT 脚長 **`0.95 mm` vs `1.6 mm` 板厚未貫通（PiP 必須）**、`Product Edge 2.60 mm`、`C102` 実厚 `1.90 mm` ＆ 1206 たわみ対策、`D101` マーキング `BE`・サージ直列順を抽出済。 |

---

## 2. 下流への申し送り事項（PCB / PCBA / 筐体 / 試験）
1. **サージ直列配置順 (`TOPO`)**: `J101.A9/B9 → D101.1 (SMF12A, マーキング BE) → C102.1 (4.7µF) → S01 U101.5`。
2. **`J101` THT 脚長 `0.95 mm` vs `1.6 mm` 板厚**: 裏面非貫通のため JLCPCB SMT での Pin-in-Paste スロット十分充填と初回試作の強度確認が必須。`Product Edge = 2.60 mm` 厳守。
3. **`C102` 実厚 `1.90 mm` ＆ 応力回避**: 3D 干渉確認は `1.90 mm` 基準。Type-C 挿抜応力・V カット・M3 座面から離隔配置。
4. **恒温槽実証**: `J101` (`+85℃` 上限) の Mode 1 稼働・12V 誤挿し試験を §8 で実施。

---

## 3. 総合判定 ＆ サインオフ

- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0` / `WARN: 3` / `PASS: 4`）
- **ゲート通過可否**: **`CLEARED`**
