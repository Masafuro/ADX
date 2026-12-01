<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S06_USB_POW_6P — ページ設計説明書

- **Page ID**: `S06`
- **状態**: **`Frozen`**（Rev 2 再凍結：2026-12-01 08:49 JST、承認者：`masafuro` / Class-A 改名：`USB_VBUS → USB_POW_VBUS` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `J101` — HH `HH 6P TYPE-C (Y026X)`（LCSC: [`C52711237`](https://jlcpcb.com/parts/componentSearch?searchTxt=C52711237)、SCH 7p / PCB 10p、6P Power-Only + 4 THT シェル脚）
- **付随 2 端子部品**: 4 点（`R101`/`R102` 独立 `5.1kΩ ±1%` CC Rd、`D101` `SMF12A` 単方向 TVS、`C102` `4.7µF 50V X7R` バルク容量）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（`strictPass = true`、エラー 0・警告 0・浮きピン 0） / [netlist_verify.json](netlist_verify.json)（4/4 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S06_USB_POW_6P` は、ADX CORE-U v2 の **主電源入力ポート（`USB-POW`、5.0 V DC / 定格 2.0 A / 10 W）** と初段サージ／逆極性保護・バルク容量を担う電源入口ページです。凍結済みの下流ページ **`S01_EFUSE_TPS259470`**（スマート eFuse）と対になって、以下の多段保護を構成します。

- **12 V 誤挿し耐性 ＋ サージ・負電圧保護協調**:
  - `D101` に単方向 TVS **`SMF12A`**（`VRWM = 12 V`, `VBR = 13.3–14.7 V`, `VC_max = 19.9 V @ 10.1 A`, `200 W`, `-55〜+150℃`）を採用しています。
  - 万一 12 V 固定出力の非準拠 Type-C アダプタを誤挿ししても、`SMF12A` は焼損せず（`IR ≤ 2.5 µA`）、下流 `S01 (TPS259470)` の OVLO（`5.90 V`）が `1.2 µs` で負荷を完全遮断します。
  - 雷サージ・静電気（正方向）時は `≤ 19.9 V` にクランプして `S01`（`IN` 絶対最大 `28 V`、`EN/UVLO` `≤ 6.024 V < 6.5 V`）を保護し、負過渡／逆極性印加時は単方向 TVS の順方向ダイオード（`IFSM = 20 A`）が `-0.7〜-1.2 V` へクランプします。
- **USB-IF 突入容量遵守**: 上流 `C102 (4.7 µF 50 V X7R)` と下流 `S01 C101 (100 nF)` の合計は **`4.8 µF << 10 µF`**（USB-IF 突入電流制限準拠かつ `S01` 推奨 `≥ 1 µF` を充足）。

| 運用モード | `USB-POW` 状態 | 本ページ（`J101` / `R101-102` / `D101` / `C102`）の挙動 | 温度・電力マージン |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド稼働・IDC 給電） | 未接続（開放） | `S01` の真の逆流阻止（True Reverse Blocking）により `USB_POW_VBUS < 0.31 V`（ほぼ `0 V`）。本ページ全部品無通電（0 mW）。防塵キャップ装着推奨。 | `-40〜+85℃`（`D101/C102/R` は `+40〜+70℃` 余裕、`J101` は `-40〜+85℃` LCP 無通電適合） |
| **Mode 2 / Mode 3**（ベンチ / 開発給電） | 5.0 V AC アダプタ接続（最大 2.0 A） | 独立 `5.1 kΩ ±1%` Rd（`R101`/`R102`）で 5 V VBUS を要求し、`USB_POW_VBUS` 経由で `S01` へ最大 `2.0 A` 給電（`J101` 定格 `3 A` の `66.7%`）。`D101` は待機、`C102` が負荷急変を吸収。 | `0〜+55℃`（最大 `+70℃` に対し `J101` `+15℃`、周辺部品 `+55〜+85℃` 余裕） |
| **12 V 誤挿し異常時** | 12 V 誤印加 | `D101 (SMF12A)` は `VRWM = 12 V < 13.3 V` で無傷非導通。下流 `S01` OVLO が `1.2 µs` で遮断し赤 LED 警告点灯。 | `C102 (50 V)`・`J101 (20 V)`・`D101` いずれも安全域内 |

---

## 2. MCU・他ページ相互作用（NetPort 契約）

| NetPort ID | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_USB_POW_VBUS` | `USB_POW_VBUS` | **`OUT`** | `S01_EFUSE_TPS259470` (`IN`, Frozen) | 主電源入力幹線（通常 `4.5〜5.5 V` / 最大 `2.0 A`、`12 V` 誤挿し耐性あり、`SMF12A` クランプ `≤ 19.9 V`）。`USB_COM_VBUS` とは厳密分離。 |
| *(Global NetFlag ×6)* | `GND` | Global | 全シート共通 `GND` | 信号・電源 GND（`A12/B12`）、4 本 THT シェル脚（`7`）、`R101/R102`、`D101` アノード、`C102` を共通 `GND` へ接続。 |

---

## 3. 親部品 `J101`（`HH 6P TYPE-C (Y026X)`）全ピンの役割と接続根拠

根拠原本：[C52711237_HH_6P_TYPE-C_Y026X.pdf](../../../CORE-U/parts_db/datasheets/C52711237_HH_6P_TYPE-C_Y026X.pdf)（HH, p.1 ピン表 ＆ 推奨 PCB レイアウト）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| `A5` | `CC1` | `USB_POW_CC1` | `R101.1` (`5.1 kΩ ±1%`) → `GND` | 独立 UFP Rd プルダウン（E-Marked USB-C ケーブルでも正常に 5 V 給電要求）。 |
| `B5` | `CC2` | `USB_POW_CC2` | `R102.1` (`5.1 kΩ ±1%`) → `GND` | 独立 UFP Rd プルダウン（`CC1` と完全分離）。 |
| `A9`, `B9` | `VBUS` | `USB_POW_VBUS` | `D101.1 (C)`, `C102.1`, `PORT:P_USB_POW_VBUS` | 表裏 2 系統の VBUS 電源ピン（合計定格 `3 A / 20 V`）。 |
| `A12`, `B12` | `GND` | `GND` | 共通 `GND` | 表裏 2 系統の電源帰還 GND。 |
| `7` *(PCB ×4 穴)* | `EH`（Shell THT ×4） | `GND` | 共通 `GND` | 4 本の `SUS201` 金属シェル THT 固定脚（回路図上は Pin `7` 統合、PCB 上 4 長穴すべて `GND` 接地）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`J101`** | 1 | `HH 6P TYPE-C (Y026X)` (HH) | [`C52711237`](https://jlcpcb.com/parts/componentSearch?searchTxt=C52711237) | Extended | 6P+4 THT Shell, LCP UL94 V-0, `20V / 3A`, `3,000 cycles`, `-40〜+85℃` | 15,327 | \$0.0368 | [PDF](../../../CORE-U/parts_db/datasheets/C52711237_HH_6P_TYPE-C_Y026X.pdf) |
| **`D101`** | 1 | `SMF12A` (Shandong Jingdao) | [`C178259`](https://jlcpcb.com/parts/componentSearch?searchTxt=C178259) | Extended | SOD-123FL, 単方向 TVS (`1=C, 2=A`), `VRWM=12V`, `VBR=13.3–14.7V`, `VC≤19.9V@10.1A`, `200W`, `-55〜+150℃` | 41,806 | \$0.0260 | [PDF](../../../CORE-U/parts_db/datasheets/C178259_SMF12A.pdf) |
| **`C102`** | 1 | `1206B475K500NT` (Fenghua) | [`C29823`](https://jlcpcb.com/parts/componentSearch?searchTxt=C29823) | Basic | 1206, `4.7µF ±10%`, `50V DC`, `X7R`, `-55〜+125℃`（実厚最大 `1.90mm`） | 845,771 | \$0.0443 | [PDF](../../../CORE-U/parts_db/datasheets/C29823_1206B475K500NT.pdf) |
| **`R101`, `R102`** | 2 | `0603WAF5101T5E` (UNI-ROYAL) | [`C23186`](https://jlcpcb.com/parts/componentSearch?searchTxt=C23186) | Basic | 0603, `5.1kΩ ±1%`, `100mW`, `75V`, `±100ppm/℃`, `-55〜+155℃` | 17,190,286 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C23186_0603WAF5101T5E.pdf) |

- **ページ合計部品点数**: 5 点（ユニーク 4 品番、100 台時パーツ単価計 **\$0.1101/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全ピン配列・`D101` 極性・凍結済 `S01` 保護協調・BOM/DRC/ネットリストすべて OK（FAIL 0 件）** と判定されました。将来 PCB 設計フェーズへ以下を引き継ぎます。

1. **[最優先・機構（監査 WARN-1）] `J101` THT シェル脚長 `0.95 mm` vs `1.6 mm` PCB**:
   - 原本図面の脚長は `0.95 (+0.05/-0.10) mm` であり、`1.6 mm` 基板では裏面貫通しません（`S03` の `J401` `1.2 mm` と共通課題）。PCB 設計前に ① `1.6 mm` 基板＋JLCPCB Paste-in-Hole（PiH）過大印刷、② `1.0〜1.2 mm` 基板化、③ 長脚（`≥ 1.8 mm`）6P Type-C への代替 のいずれかを確定すること。
2. **[最優先・サージ配線（監査 WARN-2）] `J101 → D101 → C102 → S01 C101 → U101.5/R103` 直列最短配置**:
   - `19.9 V` クランプ時の `S01 EN/UVLO` 許容オーバーシュート上限 `21.4 V` を守るため、`D101` はスタブなしの直列通過配置とし、両端子へ `≥ 5 mm²` の銅箔ランド＋複数 GND ビアを接続すること。
3. **[信頼性（監査 WARN-3 / NOTE-4）] `C102 (1206)` の曲げ割れ回避 ＆ 高さ余裕**:
   - eFuse 上流の無保護幹線上のため、`C102` は長手方向を基板端と平行に配置し `J101`/M3 固定穴の曲げ応力帯を回避すること。実厚最大 `1.90 mm` に対し筐体 Z クリアランス `≥ 2.2 mm` を確保。
4. **[フットプリント照合（監査 WARN-4）]**:
   - PCB エディタ上で `TYPE-C-SMD_TYPE-C-6P` の 4 長穴すべてが Pin `7` (`GND`) に接続され原本 p.1 寸法と一致すること、および `SOD-123F_L2.8-W1.8-LS3.7-RD`（`D101`）の Pin 1 カソードシルク・CPL 回転角を照合すること。
5. **[運用（監査 NOTE-1）]**: Mode 1 屋外・高湿環境ではシリコン防塵キャップ装着を推奨。
