<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S12_LED_DRV_Q501 — ページ設計説明書

- **Page ID**: `S12`
- **状態**: **`Frozen`**（Rev 2 再凍結：2026-12-01 08:51 JST、承認者：`masafuro` / Class-A 改名：`USB_COM_EN → USB_COM_DET` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `Q501` — Alpha & Omega `AO3400A`（LCSC: [`C20917`](https://jlcpcb.com/parts/componentSearch?searchTxt=C20917)、SCH 3p / PCB 3p、SOT-23-3、`30V` / `5.7A`、`RDS(on) < 48mΩ @ 2.5V`、`-55〜+150℃`、Basic Part）
- **付随 2 端子部品**: 1 点（`R508` `100kΩ ±1%` ゲートプルダウン抵抗 — 凍結済 `S05` 監査 F-03 勧告を実装）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 2 件 / NOTE 3 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独境界ネット `LED_SYS_B_K` 由来の想定 `SHOWDANDLING` 1 件のみ） / [netlist_verify.json](netlist_verify.json)（3/3 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S12_LED_DRV_Q501` は、Mode 3（PC デバッグ / `USB-COM` 接続）検知信号 **`USB_COM_DET`**（`S05 U404` 出力、`3.3V` ロジック）を受けて、`S11_LED_SYS` の青 LED カソード（`LED_SYS_B_K`）をローサイド駆動する N-ch MOSFET スイッチページです。これにより、MCU ピンを消費せずハードウェアのみで `LED_SYS` を **緑 → シアン（緑＋青）** へ切り替えます。

- **3.3V ロジック余裕駆動 ＆ 高耐圧・高耐熱**:
  - `AO3400A` は `VGS(th) = 1.05 V typ`（最大 `1.45 V @ 25℃`、`~1.71 V @ -40℃`）、`RDS(on) < 48 mΩ @ VGS = 2.5 V` のため、`3.3V` 駆動で完全に飽和 ON し（`VDS(on) ≤ 0.20 mV`・損失 `0.64 µW`）、`VDS_max = 30 V` は `S07 D103` の `19.9 V` サージクランプに対しても `+10.1 V` の余裕を持ちます。
  - `-55〜+150℃` 定格により Mode 1（`+85℃`）に対し **`+65℃` の耐熱マージン** を確保しています。
- **ゲートプルダウン抵抗 `R508 (100kΩ)`（`S05` 監査 F-03 対応）**:
  - `3V3 = 0 V` や起動／遮断過渡期に `S05 U404.4` が `I_OFF` Hi-Z になっても `Q501` ゲートが浮遊して青 LED が誤点灯しないよう `100kΩ` で `GND` に固定します。Mode 1/2 では消費電流 **`0 µA`**、Mode 3 点灯時の負荷もわずか **`33 µA`**（`U404` `24 mA` 駆動の `0.14%`）で `S09 PB5` の論理しきい値へ一切影響を与えません。

| 運用モード | `USB_COM_DET` (`Q501.1`) | `Q501` 状態 | `LED_SYS` 青電流 | `S12` 消費・マージン |
| :--- | :---: | :---: | :---: | :--- |
| **Mode 1**（フィールド・IDC 給電、`+85℃`） | `0 V` (LOW) | **OFF** | `0 mA`（`R508` 電流 `0 µA`） | `-55〜+150℃`（`+65℃` マージン） |
| **Mode 2**（ベンチ・USB-POW のみ） | `0 V` (LOW) | **OFF** | `0 mA`（`R508` 電流 `0 µA`） | 同上 |
| **Mode 3**（PC デバッグ・USB-COM 接続） | `3.3 V` (HIGH) | **ON** (`RDS(on) ≈ 30–65 mΩ`) | `2.29 mA @ 5.0V`（緑とシアン合成） | `R508`: `33 µA` (`0.11 mW`)、`Q501`: `0.64 µW` |
| **起動・無電源過渡期**（`3V3 = 0V`） | Hi-Z → `R508` で `0 V` 保持 | **OFF 保証** | `0 mA` | 浮遊誤点灯防止（`S05` 監査 F-03 対応済） |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_LED_SYS_B_K` | `LED_SYS_B_K` | **`IN`** | `S11_LED_SYS` (`OUT`, Frozen / `LED501.3 B-`) | 青 LED カソード入力（`2.29 mA @ 5V`、`17.1 mA @ 19.9V` サージ）。`Q501.3 (D)` 接続。 |
| `P_USB_COM_DET` | `USB_COM_DET` | **`IN`** | `S05_USB_COM_DET` (`OUT`, Frozen), `S09_MCU_ATTINY1616` (`IN`, Frozen / `PB5`) | `3.3V` ロジック制御入力。`Q501.1 (G)` + `R508 (100kΩ PD)`。過減衰（`ζ > 1.0`）により `PB5` リンギングなし。 |
| `F_GND_Q501`, `F_GND_R508` | `GND` | Global | 全ページ共通 | `Q501.2 (S)` および `R508.2` 帰路。 |

---

## 3. 親部品 `Q501`（`AO3400A`）全 3 ピンの役割と接続根拠

根拠原本：[C20917_AO3400A.pdf](../../../CORE-U/parts_db/datasheets/C20917_AO3400A.pdf)（Alpha & Omega Rev.3, p.1–4）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `G` (Gate) | `USB_COM_DET` | `PORT:P_USB_COM_DET`, `R508.1` | ゲート制御入力（`±12V` 耐圧、`VGS(th)=1.05V typ`、`R508 100kΩ` PD 付）。 |
| **2** | `S` (Source) | `GND` | `FLAG:F_GND_Q501` | ソース基準電位。ボディダイオード（`GND→D`）が `-1.5V` 負過渡時の青 LED 逆電圧を軽減。 |
| **3** | `D` (Drain) | `LED_SYS_B_K` | `PORT:P_LED_SYS_B_K` (`S11 LED501.3`) | ドレイン出力（`30V` 耐圧、`5.7A` 定格、`RDS(on) < 48mΩ @ 2.5V`）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。**全 2 品目とも JLCPCB Basic Part（拡張フィー \$0）**。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`Q501`** | 1 | `AO3400A` (Alpha & Omega) | [`C20917`](https://jlcpcb.com/parts/componentSearch?searchTxt=C20917) | **Basic** | SOT-23-3, `30V`, `5.7A`, `VGS ±12V`, `RDS(on)<48mΩ@2.5V`, `-55〜+150℃` | 1,279,406 | \$0.0614 | [PDF](../../../CORE-U/parts_db/datasheets/C20917_AO3400A.pdf) |
| **`R508`** | 1 | `0603WAF1003T5E` (UNI-ROYAL) | [`C25803`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25803) | **Basic** | 0603, `100kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 13,665,697 | \$0.0026 | [PDF](../../../CORE-U/parts_db/datasheets/C25803_0603WAF1003T5E.pdf) |

- **ページ合計部品点数**: 2 点（ユニーク 2 品番、100 台時パーツ単価計 **\$0.0640/台**）。

---

## 5. 独立監査所見 ＆ 将来 PCB・試作への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **SOT-23-3 ピン配列＆キラリティ・電気／サージ／耐熱マージン・容量性ゲート過減衰・BOM/Netlist/DRC すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下を引き継ぎます。

1. **[PCB レイアウト（監査 N-01）]**:
   - `S05 U404.4` → `R508.1` / `Q501.1 (G)` は連続 GND プレーン上で `< 30 mm`（`L < 30 nH`）に短く配線し過減衰（`ζ > 1.0`）を維持すること。`R508` は `Q501.1/2` 直近配置、`S09 PB5` への配線は `Q501` 充放電帰路と分離すること。
2. **[PCBA 確認]**:
   - `Q501`（`SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`：Pin 1 `G` 右下・Pin 3 `D` 左単独ピン）の向きを JLCPCB CPL 3D プレビューで確認すること。
3. **[試作ベンチ確認（監査 W-01 / W-02）]**:
   - `+85℃` 暗箱・`R501 (JP_PWR_LED)` DNP 条件での青ゴースト発光有無・深睡眠 `IQ` 確認、および USB-COM ホットプラグ時の `PB5` 端波形確認を推奨。
