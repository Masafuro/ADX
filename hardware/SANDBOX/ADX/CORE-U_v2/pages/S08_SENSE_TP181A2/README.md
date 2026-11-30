<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S08_SENSE_TP181A2 — ページ設計説明書

- **Page ID**: `S08`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `U201` — 3PEAK `TP181A2-CR`（LCSC: [`C2902350`](https://jlcpcb.com/parts/componentSearch?searchTxt=C2902350)、SCH 6p / PCB 6p、SC-70-6、ゲイン `100 V/V`）
- **付随 2 端子部品**: 5 点（`R201` `10mΩ ±1% 1W` シャント、`C201` `100nF` バイパス、および `VBUS_VSENSE` 分圧ブロック `R202`/`R203` `10kΩ ±1%` ＋ `C202` `100nF`）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独境界 NetPort `VBUS_ISENSE` の想定 `SHOWDANDLING` 1 件のみ） / [netlist_verify.json](netlist_verify.json)（6/6 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S08_SENSE_TP181A2` は、凍結済みの eFuse 出力 **`VBUS_EFUSE`**（`S01`）とシステム保護済幹線 **`VBUS_PROT`**（`S07` LDO・`CN301` IDC 20P・LED 系）を `10 mΩ 1 W` シャント抵抗 `R201` で橋渡しし、**ハイサイド供給電流計測（`VBUS_ISENSE` = `1.00 V/A`）** と **幹線電圧計測（`VBUS_VSENSE` = `0.50 V/V`）** を担うアナログ計測ページです。

- **ハイサイド電流計測（`R201` ＋ `U201` `TP181A2-CR`）**:
  - $R_{\text{shunt}} = 10\text{ m}\Omega \pm 1\%$（`1 W` 1206 合金、`TCR ±50 ppm/℃`）× ゲイン `100 V/V`（`±1%`）により、変換係数 **`1.00 V/A`**（線形計測上限 `~3.18 A`、`2.0 A` 連続時シャント損失わずか **`40 mW`**＝定格の `4%`）を実現します。
  - `U201` はコモンモード耐圧 **`-0.3 〜 +36 V`**（絶対最大 `42 V`、無電源時 `V+ = 0V` でも 36 V 耐性）・`-40〜+125℃` のため、Mode 1 の `D103` サージクランプ（`19.9 V`）や高温環境に対して十分な余裕を持ちます。
- **幹線電圧計測（`R202`/`R203` `10 kΩ ±1%` ＋ `C202` `100 nF`）**:
  - 確定設計判断（高温 ADC 精度・ノイズ耐性優先）に基づき、分圧比 `0.500 V/V`（`0〜6.60 V` フルスケール）、信号源インピーダンス $R_{\text{th}} = 5.0\text{ k}\Omega \le 10\text{ k}\Omega$（`ATtiny1616` ADC 推奨範囲内）、RC アンチエイリアスフィルタ $f_c \approx 318\text{ Hz}$ を構成しています。

| 運用モード | シャント電流 $I_{R201}$ | `VBUS_ISENSE` (`PA7`) | `VBUS_VSENSE` (`PA5`) | 消費・熱マージン |
| :--- | :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド・IDC 給電） | `0 A`（`S01` 逆流阻止） | `~0 V`（`VOL = 10–50 mV`） | `2.25〜2.75 V`（`4.5–5.5 V` 時） | `S08` 合計待機 `~430 µA typ`（`U201 IQ 120µA + IB 60µA + 分圧 250µA`）。全 6 部品 **`+40℃` 以上** マージン。 |
| **Mode 2**（ベンチ給電・最大 2.0 A） | `+0.07〜2.00 A` | `+0.07〜2.00 V`（`1.00 V/A`）<br>*(`≥ 70–100 mA` で確実自動判定)* | `2.25〜2.75 V` | `R201` 損失 `≤ 40 mW`（定格 `1 W` の `4%`）。 |
| **Mode 3**（PC デバッグ） | `+0.07〜2.00 A` | `+0.07〜2.00 V` | `2.25〜2.75 V` | 同上。 |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_VBUS_EFUSE` | `VBUS_EFUSE` | **`IN`** | `S01_EFUSE_TPS259470` (`OUT`, Frozen) | eFuse 保護済 5 V 入力（`R201.1` および `U201.4 IN+` へ接続）。 |
| *(Global Power Flag ×2)* | `VBUS_PROT` | Global | `S07_LDO_TPS70933` (Frozen), `CN301` IDC 20P, `LED_SYS`/`LED_MCU` | シャント下流（`R201.2`・`U201.5 IN-`）および `R202` 分圧入力。 |
| `P_VBUS_ISENSE` | `VBUS_ISENSE` | **`OUT`** | `ATtiny1616` (`PA7` / `ADC0 AIN7`, 予定) | `1.00 V/A`（`0〜3.18 A` 線形）。**最大容量負荷 `1 nF` 厳守**（下流へ直接コンデンサを追加しないこと）。 |
| `P_VBUS_VSENSE` | `VBUS_VSENSE` | **`OUT`** | `ATtiny1616` (`PA5` / `ADC0 AIN5`, 予定) | `0.500 V/V`（`0〜6.60 V FS`）。`5.5 V` 時 `2.75 V` のため **FW は必ず `REFSEL = VDD (3.3 V)`** を使用。 |
| *(Global Power/GND)* | `3V3`, `GND` | Global | `S07` (Frozen), 全ページ共通 | `U201.3 (V+)` ＋ `C201 (100 nF)`、`U201.1 (REF)`・`U201.2 (GND)`。 |

---

## 3. 親部品 `U201`（`TP181A2-CR`）全 6 ピンの役割と接続根拠

根拠原本：[C2902350_TP181A2-CR.pdf](../../../CORE-U/parts_db/datasheets/C2902350_TP181A2-CR.pdf)（3PEAK Rev.A.3, p.1–4, p.7–9）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `REF` | `GND` | 共通 `GND`（`F_GND_U201`） | 単方向計測リファレンス（$V_{\text{REF}} = 0\text{ V}$）。低インピーダンス GND 直結により CMRR 劣化を防止（p.8）。 |
| **2** | `GND` | `GND` | 共通 `GND`（`F_GND_U201`） | 負側電源・基準グラウンド。 |
| **3** | `V+` | `3V3` | `FLAG:F_3V3_U201`, `C201.1` | 電源入力（`2.7〜30 V`、Abs Max `42 V`）。推奨バイパス `0.01〜0.1 µF`（p.1, p.8）として `C201 = 100 nF` を直近配置。 |
| **4** | `IN+` | `VBUS_EFUSE` | `R201.1`, `PORT:P_VBUS_EFUSE` | シャント上流（eFuse 側）センス入力。Mode 2/3 給電時に正の差動入力電圧を得る（PCB で 4 線ケルビン内縁接続）。 |
| **5** | `IN-` | `VBUS_PROT` | `R201.2`, `FLAG:VBUS_PROT` | シャント下流（システム幹線側）センス入力（PCB で 4 線ケルビン内縁接続）。 |
| **6** | `OUT` | `VBUS_ISENSE` | `PORT:P_VBUS_ISENSE` | 電流比例アナログ出力（`1.00 V/A`、`V+` クランプ内蔵により `PA7` 過電圧リスクゼロ）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`U201`** | 1 | `TP181A2-CR` (3PEAK) | [`C2902350`](https://jlcpcb.com/parts/componentSearch?searchTxt=C2902350) | Extended | SC-70-6, `100 V/V ±1%`, `VOS ±100µV`, `VCM -0.3–36V`, `V+ 2.7–30V`, `IQ 120µA`, `IB 35µA`, `-40〜+125℃` | 1,361 | \$0.1946 | [PDF](../../../CORE-U/parts_db/datasheets/C2902350_TP181A2-CR.pdf) |
| **`R201`** | 1 | `HoJLR1206-1W-10mR-1%` (Milliohm) | [`C2903499`](https://jlcpcb.com/parts/componentSearch?searchTxt=C2903499) | Extended | 1206 合金, `10mΩ ±1%`, `1W (@70℃)`, `±50ppm/℃`, `-55〜+155℃` | 6,858 | \$0.0576 | [PDF](../../../CORE-U/parts_db/datasheets/C2903499_HoJLR1206-1W-10mR-1.pdf) |
| **`R202`, `R203`** | 2 | `0603WAF1002T5E` (UNI-ROYAL) | [`C25804`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25804) | Basic | 0603, `10kΩ ±1%`, `100mW`, `75V`, `±100ppm/℃`, `-55〜+155℃` | 38,783,428 | \$0.0017 | [PDF](../../../CORE-U/parts_db/datasheets/C25804_0603WAF1002T5E.pdf) |
| **`C201`, `C202`** | 2 | `CC0603KRX7R9BB104` (YAGEO) | [`C14663`](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) | Basic | 0603, `100nF ±10%`, `50V DC`, `X7R`, `-55〜+125℃` | 43,495,130 | \$0.0048 | [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |

- **ページ合計部品点数**: 6 点（ユニーク 4 品番、100 台時パーツ単価計 **\$0.2652/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB・FW への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 6 ピン配列・シャント極性・精度・耐熱・サージ耐性・BOM/Netlist/DRC すべて OK（FAIL 0 件）** と判定されました。以下を引き継ぎます。

1. **[最優先・将来 PCB（監査 WARN-2）] `R201` 4 線ケルビン配線 ＆ `U201` パッド外端スパン確認**:
   - `U201.4 (IN+)` / `U201.5 (IN-)` は `R201` の 2 A 主電流ポリゴンから分岐させず、**`R201` 両パッド内縁中央から対称・等長の 4 線ケルビン差動ペア** で最短配線すること（熱電対誤差回避のため発熱源 `U101` から離して配置）。
   - `U201` フットプリント `SC-70-6_L2.2-W1.3-P0.65-LS2.1-TL` の外端スパンが 3PEAK p.10 `E_max = 2.45 mm` に対し十分なトウフィレット（推奨外端間 `≥ 2.60 mm`）を持つことを PCB エディタで実寸確認すること。
2. **[下流 `ATtiny1616` MCU ページ（監査 NOTE-4）] `VBUS_ISENSE (PA7)` へ容量追加禁止**:
   - `TP181A2` 無発振最大容量負荷は **`1 nF`** のため、`VBUS_ISENSE` へ `10 nF / 100 nF` 等のフィルタコンデンサを直接追加しないこと。
3. **[FW ＆ 仕様書同期（監査 WARN-1 / NOTE-1 / NOTE-6）]**:
   - `PA5 (VBUS_VSENSE)` は必ず **`REFSEL = VDD (3.3 V)`** を使用（`INT25V` 不可）。`PA7` は `SAMPLEN` 延長＋`SAMPNUM` 加算平均推奨。
   - Mode 2 自動判定しきい値は `TP181` 低域デッドゾーン（`VOL = 10–50 mV`）を踏まえ **`≥ 70–100 mA`** とし、`spec.md §6.1` を後日同期更新する。Mode 1 待機予算に `S08` 合計 **`~430 µA typ`** を計上する。
