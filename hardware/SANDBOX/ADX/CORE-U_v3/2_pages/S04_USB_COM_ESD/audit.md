<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 独立 PDF 監査レポート：`S04_USB_COM_ESD`（PBP v3.0 Gate 1）

- **対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S04_USB_COM_ESD/`
- **親部品（3M Parent）**: `U401` — TECH PUBLIC `USBLC6-2SC6`（LCSC: `C2827654`, `SOT-23-6`）
- **対象 `sheet.json` SHA-256**: `d0714a5f1d911f3fda8241ad4fc30f85dc2f7830108f90cf9ebb1b472f318e87`
- **監査実施日**: 2026-12-01
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（`conversationId: 6efb2b32-40a9-43be-beb4-4bc45bd5c89c`、スキャン PDF 全 4 頁直接視覚読取・一次データ検証）

---

## 1. チェックリスト監査サマリ（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 一次エビデンス要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | スキャン PDF p.1 ピン図と `netlist.json` 全 6 ピン（`1/6=DP`, `2=GND`, `3/4=DN`, `5=VBUS`）が 1:1 完全一致。`SOT-23-6`（EP なし）、3M Parent 適合。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`WARN`** | 温度（`-55〜+125℃`）・ESD（`±30kV`）・`C401`（50V X7R）適合。① `V_RWM = 5.0V max` vs USB `5.25/5.50V`（ただし `V_BR >= 6.0V` 保証、`WARN-01`）、② `V_C = 12V typ`（Max 未規定）vs `CH342K` 絶対最大 `6.0V`（`WARN-02`、ESD は `1.1µF` で吸収、雷サージ限界を明記）。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | Mode 1/2 全ピン `0V`（リーク `0µA`）、Mode 3 正常（`0.35pF`）、先挿し逆流なし、累計 VBUS 容量 `1.1µF`（USB 2.0 適合）。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `C401` 実厚 `0.8±0.1mm`（3D 一致）、実効 `~70–85nF`。意図的 N.C. `0` 件、DRC `strictPass = true`。 |
| **P2-05** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | 非対象頁（`NT* = 0`）、`bom.csv` 混入 `0` 件。 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `errors=0`（4/4）、`bom.csv` 2 点完全一致、`schematic.png` 配線交差 `0`・文字重なり `0`。 |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | ストレートスルー配線強制・ESD 帰路最小化・`180°` 誤実装時 VBUS-GND 短絡リスク・5V 専用（12V 誤挿し非対応）等を抽出済。 |

---

## 2. 下流への申し送り事項（PCB / PCBA / 検証）
1. **ストレートスルー配線強制（最重要）**: `J401` 直近へ `U401` を配置し、`J401 → U401.1 → U401.6 → U402.1` および `J401 → U401.3 → U401.4 → U402.2` をスタブ 0 mm のストレートスルー 90Ω 差動配線（`net_rules.json` / `PCB-AUD-05` 強制）。
2. **ESD 帰路ループ最小化**: `U401.2 (GND)` 最短ビア、`C401 (100nF)` を `U401.5–U401.2` 直近配置。
3. **PCBA 向き厳守**: マーキング `UL26`。**180° 誤実装で VBUS-GND が TVS 順方向短絡** するため CPL 回転・シルク Pin 1 マークを徹底。
4. **5V 専用運用 (`WARN-01/02`)**: `USB-COM` には 12V 誤挿し耐性なし（PC 5V 通信専用シルク明記）。Bring-Up で `5.25/5.50V` 印加時のリーク・発熱なしを確認。

---

## 3. 総合判定 ＆ サインオフ

- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0` / `WARN: 1` [詳細 2 件] / `PASS: 6`）
- **ゲート通過可否**: **`CLEARED`**
