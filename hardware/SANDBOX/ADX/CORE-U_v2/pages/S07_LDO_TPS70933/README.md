<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S07_LDO_TPS70933 — ページ設計説明書

- **Page ID**: `S07`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `U102` — TI `TPS70933DBVR`（LCSC: [`C89347`](https://jlcpcb.com/parts/componentSearch?searchTxt=C89347)、SCH 5p / PCB 5p、SOT-23-5）
- **付随 2 端子部品**: 3 点（`D103` `SMF12A` IDC サージ保護 TVS、`C104` `4.7µF 50V X7R` 入力容量、`C105` `4.7µF 50V X7R` 出力安定化容量）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（`strictPass = true`、エラー 0・警告 0・浮きピン 0） / [netlist_verify.json](netlist_verify.json)（3/3 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S07_LDO_TPS70933` は、保護済み 5 V 主幹線 **`VBUS_PROT`**（Mode 1: IDC 20P 受電 / Mode 2・3: `USB-POW` → `S01` eFuse → `S08` 10mΩ シャント経由）から、ボード全体（`ATtiny1616`・`CH342K VIO`・`SN74LVC1G17`・`TP181A2`）へ供給する **超低静止電流 3.3 V レギュレータ（`3V3`）ページ** です。

- **高耐圧・超低 $I_Q$・逆流防止**:
  - 入力定格 **`2.7〜30 V`**（絶対最大 `32 V`）、静止消費電流 **`1 µA` typ**、**逆流防止機能（`VOUT > VIN` 時の逆流漏れ `10 nA` typ）** を備え、`-40〜+125℃` 接合温度を保証する産業用 LDO です。
  - 入口に Mode 1 IDC バスからのサージ・負過渡対策として `D103 (SMF12A)`（`VRWM = 12 V`, `VC_max = 19.9 V << 30 V`）を配置しています。
- **最重要設計制約（Pin 3 `EN` フローティング）**:
  - TI SBVS186G §7.4 (p.14) の明示警告に従い、**Pin 3 (`EN`) は必ずフローティング（未接続）** とします（内蔵 `300 nA` プルアップで自動有効化）。`EN` には `6.5 V` 内部ツェナ（絶対最大 `7 V`）があるため、**決して `VBUS_PROT`（サージ時 `19.9 V`）へ接続してはなりません**。

| 運用モード | `VBUS_PROT` 給電元 | `3V3` 負荷目安 | 本ページ（`U102` / `D103` / `C104-105`）の挙動・熱マージン |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド稼働） | `IDC 20P` (`4.5〜5.5 V`) | `4〜10 mA`（深睡眠 `< 0.5 mA`） | `D103` が IDC バスサージを `≤ 19.9 V` にクランプ。`U102` は `+85℃ / 5.5V / 10mA` で $T_J \approx \mathbf{89.7\text{℃}}$（`125℃` に対し **`+35.3℃`** 余裕）。 |
| **Mode 2**（ベンチ給電） | `USB-POW` → `S01` → `S08` | `6〜15 mA` | `S01` ソフトスタート（`0.91 V/ms`）と協調し、突入電流わずか **`~13.5 mA`** で静かに起動。 |
| **Mode 3**（PC デバッグ） | `USB-POW` → `S01` → `S08` | `10〜20 mA`（ピーク `≤ 50 mA`） | `4.50 V` 最低入力でも `50 mA` 時のドロップアウト余裕 **`+517 mV`**。 |
| **本体無通電（`VBUS_PROT = 0V`）** | なし | `0 mA` | 逆流防止（`10 nA` typ）により `3V3` → `VBUS_PROT` 間の逆流を遮断。 |

---

## 2. MCU・他ページ相互作用（電源幹線契約）

| ネット名 | 種別 | 本ページでの役割 | 接続先ページ | 電気的仕様・注意事項 |
| :--- | :---: | :--- | :--- | :--- |
| **`VBUS_PROT`** | Global Power Flag | **入力（Consumer）＋ IDC サージ保護** | `S08_SENSE_TP181A2`（`VBUS_EFUSE` → 10mΩ シャント出力）、`CN301` IDC 20P、`LED_SYS`/`LED_MCU` | 通常 `4.5〜5.5 V`、`D103` クランプ `≤ 19.9 V`。`C104 (4.7µF)`＋`S01 C103 (4.7µF)` でボード内 `VBUS` バルク計 `9.4µF`。 |
| **`3V3`** | Global Power Flag | **供給元（Producer）** | `S02_USB_CH342K` (Frozen), `S05_USB_COM_DET` (Frozen), `ATtiny1616`, `S08_SENSE_TP181A2` | `3.3 V ±1%`（`3.267–3.333 V`）、連続設計上限 **`≤ 42 mA`**（+85℃ 20℃熱ディレーティング基準）、総容量 `~5.1–6.5 µF << 47 µF` 安定上限。 |
| **`GND`** | Global Ground Flag | 共通基準 | 全シート共通 `GND` | `C105` GND は PCB 上で `U102.2 (GND)` へ最短直結。 |

---

## 3. 親部品 `U102`（`TPS70933DBVR`）全 5 ピンの役割と接続根拠

根拠原本：[C89347_TPS70933DBVR.pdf](../../../CORE-U/parts_db/datasheets/C89347_TPS70933DBVR.pdf)（TI SBVS186G, §5 p.4, §7.4 p.14, §8.1.1 p.15）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `IN` | `VBUS_PROT` | `F_VBUS_PROT`, `D103.1`, `C104.1` | 入力電源（推奨 `2.7〜30 V`、絶対最大 `32 V`）。`C104 (4.7 µF 50 V X7R)` で `>10 V` 過渡を抑制。 |
| **2** | `GND` | `GND` | 共通 `GND`（`F_GND_U102`） | 基準グラウンド。放熱補助のため GND 銅箔を広く確保。 |
| **3** | `EN` | *(NC)* | **意図的 N.C.**（緑 `×`） | **重要**: 内蔵 `300 nA` プルアップでフローティング常時有効。絶対最大 `7 V`（内部 `6.5 V` ツェナ）のため `IN` 接続厳禁（TI §7.4）。 |
| **4** | `NC` | *(NC)* | **意図的 N.C.**（緑 `×`） | 内部非接続（TI §5 Table 5）。ネイティブ N.C. フラグ付与済。 |
| **5** | `OUT` | `3V3` | `C105.1`, `F_3V3_OUT` | 3.3 V ±1% 定電圧出力。`C105 (4.7 µF 50 V X7R)` で実効 `~2.8–3.4 µF`（安定要件 `1.5〜47 µF`, ESR `0〜0.2 Ω` 充足）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`U102`** | 1 | `TPS70933DBVR` (Texas Instruments) | [`C89347`](https://jlcpcb.com/parts/componentSearch?searchTxt=C89347) | Extended | SOT-23-5, `2.7–30V` in, `3.3V ±1% / 150mA`, `Iq 1µA`, 逆流防止 `10nA`, `-40〜+125℃` | 210,652 | \$0.2313 | [PDF](../../../CORE-U/parts_db/datasheets/C89347_TPS70933DBVR.pdf) |
| **`D103`** | 1 | `SMF12A` (Shandong Jingdao) | [`C178259`](https://jlcpcb.com/parts/componentSearch?searchTxt=C178259) | Extended | SOD-123FL, 単方向 TVS (`1=C, 2=A`), `VRWM=12V`, `VC≤19.9V@10.1A`, `200W`, `-55〜+150℃` | 41,806 | \$0.0260 | [PDF](../../../CORE-U/parts_db/datasheets/C178259_SMF12A.pdf) |
| **`C104`, `C105`** | 2 | `1206B475K500NT` (Fenghua) | [`C29823`](https://jlcpcb.com/parts/componentSearch?searchTxt=C29823) | Basic | 1206, `4.7µF ±10%`, `50V DC`, `X7R`, `-55〜+125℃`（実厚最大 `1.90mm`） | 845,771 | \$0.0443 | [PDF](../../../CORE-U/parts_db/datasheets/C29823_1206B475K500NT.pdf) |

- **ページ合計部品点数**: 4 点（ユニーク 3 品番、100 台時パーツ単価計 **\$0.3459/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 5 ピン・`EN` フローティング・`D103` 極性・位相安定性・突入協調・BOM/DRC/フットプリントすべて OK（FAIL 0 件）** と判定されました。以下を下流ページ・将来 PCB へ引き継ぎます。

1. **[最優先・将来 PCB（監査 WARN-01）] `D103 (SMF12A)` の IDC 20P 入口直近配置**:
   - Mode 1（`USB-POW = 0V`）時は `S01 TPS259470 OUT` 絶対最大定格が `21.0 V`（`D103` クランプ `19.9 V` に対し `1.1 V` 余裕）となるため、`D103` は `CN301 (IDC 20P)` 入口直近に低インダクタンス配置＋直下マルチ GND ビアとすること。
2. **[下流 `S08_SENSE_TP181A2` / MCU（監査 WARN-02）] `VBUS_VSENSE (PA5)` 分圧抵抗の見直し**:
   - `19.9 V` サージ時の `PA5` 注入電流と深睡眠時の `3V3` 持ち上がりを抑えるため、次ページ `S08` の `VBUS_VSENSE` 分圧は **`100 kΩ / 100 kΩ`**（注入 `0.16 mA`）採用を検討すること。
3. **[システム電力バジェット（監査 WARN-03 / WARN-04）]**:
   - `4.50 V` / `+85℃` 環境下での `3V3` 連続消費は **`≤ 42 mA`**（20℃熱ディレーティング基準）、ピーク **`≤ 50 mA`** を遵守（実負荷 `4–20 mA` に対し十分余裕）。
4. **[将来 PCB（監査 NOTE-01 / NOTE-02 / NOTE-04）]**:
   - `U102.3 (EN)` パッドは配線・テストパッド一切禁止とし Pin 2 (`GND`) とのソルダーマスクダムを確保。`C105` GND は `U102.2` へ最短直結。
   - `C104`/`C105` 実厚最大 `1.90 mm` に対し筐体 Z クリアランス `≥ 2.2 mm` 確保。下流 LED ページの電流制限抵抗は `≥ 470 Ω` を維持。
