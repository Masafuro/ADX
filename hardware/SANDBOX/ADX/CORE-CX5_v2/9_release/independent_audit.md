<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 9 独立バイナリ・DFM 監査レポート（`CORE-CX5_v2`）

- **監査ロール**: `Independent Release Auditor`（Read-Only `research` サブエージェント）
- **実施日**: 2026-12-21
- **総合判定**: **`PASS WITH ADVISORIES`（ブロッキング問題 `0` 件）**

---

## チェックリスト結果

| 項目 | 判定 | 独立確認エビデンス |
| :--- | :---: | :--- |
| **Copper Lock Hash** | **PASS** | `f9d7826d87ba415f00a5d3b9451f06e0ad7dc27abd6db66406e6438ef6d04a53`（G7 / G8 / G9 全一致） |
| **DRC / Reducer / R9** | **PASS** | Live DRC = `0`（`tracks=282, vias=106, pours=2`）／ `reducer_pad_audit.json` = `7/7 PASS`（`NT*` マスク・ペースト開口 `0`）／ `pcb_rules_verification.json` = `10/10 PASS` ／ R9 `11/11` 鮮度一致 |
| **Gerber Archive** | **PASS** | `ADX_CORE_CX5_v2_gerber.zip`（`174,343` bytes, `sha256=9d42907f...ccd863cd`, 16 ファイル）。`.GTL/.GBL/.GTS/.GBS/.GTO/.GBO/.GKO/.GTP/.DRL` 完備、裏面 `.GBP` なし（片面 Top 実装一致） |
| **外形（`.GKO`）** | **PASS** | `88.000 × 58.000 mm`, 原点 `(0, 0)`, 四隅 `R=4.000 mm` |
| **ドリル・ビア（`.DRL`）** | **PASS** | マイクロドリル `<0.30 mm` ゼロ。ビア `106` 本すべて `Φ0.30 mm`（両面テンティング `100%`）。PTH `142`（`0.3:106, 0.4:4, 0.5:4, 0.6:4, 1.1:24`）。NPTH `8`（M3 `Φ3.30 mm` ×4 四隅 + `SW0301` `Φ0.90` ×2 + `J0501` `Φ0.65` ×2） |
| **シルク線幅** | **PASS** *(note)* | `.GBO`: 最小 `0.150 mm`（違反 `0`）。`.GTO`: 全ユーザーシルク `≥0.150 mm`。`0.100–0.1016 mm` は `U0701` QFN-28 ベンダー標準フットプリント角マーク `10` 線分のみ |
| **BOM & `parts.sqlite`** | **PASS** *(note)* | `20` 行 / `34` 点、`NT*` 混入 `0`。全 `20` LCSC ID が `active` & `is_buyable=1`（`Basic 10` / `Extended 10`） |
| **CPL & Preplace 整合** | **PASS** | `34` 行、`0` `NT*`、Top のみ、`4_preplace/preplace_plan.json` と誤差 `>0.05 mm / >0.5°` ゼロ |
| **`.epro` 保全** | **PASS** | `254,398` bytes（`sha256=ff48bb0b...5198af`, 有効 ZIP、`project2.json` + `.epru` `2.08 MB` 内包） |
| **OSP / `USB_COM_VBUS` 絶縁** | **PASS** | 露出テストパッドゼロ。`FlyingProbeTesting.json`（`NET_12`）にて `USB_COM_VBUS` が `J0501.A4/A9/B4/B9`・`U0601.5`・`N_C0601.1` **のみ**に接続されていることを独立確認。意図的 NC 全数単ピン確認済 |
| **シルク目視・規格整合** | **PASS** | `3.3V ONLY!`, `NOT 5V TOL.`, `USB-COM`/`COM`, `USB-POW`/`5V/2A`/`POW`, `PC18`/`PC19`, `PB6`/`PB7`, `PWR 3V3`, `ADX` ロゴ, `ARLE.cc` ロゴ（`.GBO` 反転 L→R 正読確認）, `FAB ID ZONE (14×3 mm)`, `M1–M4`, `Φ7.0` ワッシャ円 |
| **IDC 20P ピンアウト整合** | **PASS** | `docs/spec/mcu_mapping/ch32x035.md` および `FlyingProbeTesting.json` と完全一致（表=`PA1..PA5/PB8..PB12`、裏=`AIN..SCK`、`1▲` 正位置） |
| **既知所見（`F-01..F-07`）** | **PASS** | `F-01`/`F-06`/`F-07` 文書反映済、`F-02`（`R0901=1kΩ` 直近配置）、`F-04`（`U0201` 放熱ビア `3` 本・`U0701` EPAD `2×2` ビア）を実データ確認済 |

---

## 非ブロッキング Advisory（`release_jlcpcb/ORDER_NOTES.md` へ全反映済）

1. **BOM CSV 区切り形式**: EasyEDA 原本はタブ区切り（TSV）のため、`release_jlcpcb/ADX_CORE_CX5_v2_bom_jlcpcb.csv` では **カンマ区切り UTF-8 CSV（`Comment,Designator,Footprint,LCSC Part Number`）へ変換済**。
2. **TH / ハイブリッド混載区分**: `CN1001`/`J1101`（純 TH）、`J0101`/`J0501`/`SW0801`/`SW0901`（SMD+TH 固定脚）、`SW0301`（SMD+NPTH ペグ）の発注時手はんだ／ウェーブ区分確認。
3. **Extended フィーダー料**: `Extended 10` 種分の標準手数料を原価へ反映済（[`report/jlcpcb_cost_estimate.md`](../report/jlcpcb_cost_estimate.md)）。
4. **SMT 向きプレビュー**: `U0701`, `U0201`, `U0401`, `U0601`, `LED0401/0701/0702`, `J0101/J0501` の向きを JLCPCB 画面で目視確認。
5. **`U0701` QFN-28 0.4mm / `0.10mm` 角マーク**: ベンダー標準角マークのみ `0.15 mm` 未満（機能影響なし）、EPAD `.GTP` 開口バランスを DFM プレビュー確認。
6. **OSP 指定**: 発注時に `HASL` ではなく **`OSP`** を明示選択。
7. **在庫**: 全 `20` 品番在庫潤沢（最小: `C720474` `3,026` 個、`C7437027` `4,560` 個）。
8. **`M1–M4` 文字なし**: 光学マーカー図形自体は正しく配置済、文字表記なし（仕様適合）。
9. **差分更新記録（2026-12-21 `M4` `5×5 mm` ベタ正方形）**: 再出力後、`copper_lock_sha256`（`f9d7826d87ba415f...`）・`Total DRC = 0`・`verify_reducer_pads.py` `7/7`・`verify_phase9_release.py` `10/10` が再 PASS し、`.GTO` `poly[3]`（`5.000×5.000 mm`, `X=[79.500,84.500], Y=[11.500,16.500]`）および `.GBO` `M4` 域ストローク `0` 件を確認済（新 Gerber ZIP `sha256=cc3bbb46a52f8637...`）。
