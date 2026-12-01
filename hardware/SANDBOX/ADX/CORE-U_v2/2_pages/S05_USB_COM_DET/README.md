<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S05_USB_COM_DET — ページ設計説明書

- **Page ID**: `S05`
- **状態**: **`Frozen`**（Rev 2 再凍結：2026-12-01 08:48 JST、承認者：`masafuro` / Class-A 改名：`USB_COM_EN → USB_COM_DET` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `U404` — UMW `SN74LVC1G17DBVR(UMW)`（LCSC: [`C7394021`](https://jlcpcb.com/parts/componentSearch?searchTxt=C7394021)、SCH 5p / PCB 5p、SOT-23-5）
- **付随 2 端子部品**: 3 点（`R403` `47kΩ ±1%`、`R404` `100kΩ ±1%`、`C407` `100nF 50V X7R`）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独ページ境界 NetPort の想定 `SHOWDANDLING` 2 件のみ） / [netlist_verify.json](netlist_verify.json)（5/5 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S05_USB_COM_DET` は、PC 通信ポート `USB-COM` の挿抜（`USB_COM_VBUS` 5V の有無）を検知し、MCU（`ATtiny1616 PB5`）および Mode 3 表示 LED ドライバ（`Q501`）へノイズ耐性の高い 3.3V デジタル信号 **`USB_COM_DET`**（Active-HIGH）を出力する **1 チップ Mode 3 接続検知ページ** です。

- **大幅な回路簡素化（`S02` 議論合意）**: 旧 rev6 案で必要だったレベルシフト用 N-MOS (`Q401 AO3400A`)・`3V3` プルアップ抵抗・RC ディレイ回路をすべて廃止し、**5V トレラント ＆ パーシャルパワーダウン (`I_OFF`) 対応の非反転シュミットトリガバッファ `SN74LVC1G17DBVR` 1 個＋分圧抵抗 2 本** に統合しました。
- **無回り込み（Zero Backfeed）保証**: `U404` は `VCC` 非依存の 5V トレラント入力（`V_IN = 0〜5.5V`, `I_OFF ≤ 10µA @ VCC=0V`）を備えるため、本体無通電（`3V3 = 0V`）状態で `USB-COM` だけ先挿ししても `3V3` レールや `ATtiny1616 PB5` へ回り込み電流が流れません。
- **チャタリング防止**: `USB_COM_VBUS` 抜去時は `S02`/`S04` の `1.1µF` 容量が `147kΩ` で緩やかに放電しますが、`U404` のシュミットヒステリシス（`ΔVT ≥ 0.52V`）により単一の鋭いデジタルエッジを出力します。

| 運用モード | `USB_COM_VBUS` / `3V3` | 本ページ（`U404` / `R403` / `R404`）の挙動 | 消費電流・温度マージン |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド稼働） | `VBUS = 0V` / `3V3 = 3.3V` | `R404 (100kΩ)` が `INA = 0V` へ確実にプルダウン（最悪リークでも `≤ 0.10V << VT-_min 0.99V`）。`USB_COM_DET = LOW (0V)` 固定。 | 分圧 `0µA`、`U404 I_CC ≤ 10µA`。<br>全 4 部品 **`+40℃` 以上** の耐熱マージン。 |
| **Mode 2**（ベンチ給電） | `VBUS = 0V` / `3V3 = 3.3V` | 同上（`USB_COM_DET = LOW` 固定）。 | 同上。 |
| **Mode 3**（PC 接続・稼働） | `VBUS = 5V` / `3V3 = 3.3V` | `47k/100k` 分圧により `V_INA = 3.40V`（`4.75V` 最悪でも `3.16V >> VT+_max 2.12V`、余裕 `+1.04V`）。`USB_COM_DET = HIGH (3.3V)` を出力し、`PB5` 深睡眠復帰割込と `Q501` 青 LED を同時駆動。 | 分圧 `~34µA` (`0.17mW`)。 |
| **無通電先挿し異常時** | `VBUS = 5V` / **`3V3 = 0V`** | `U404` は `I_OFF` パーシャルパワーダウン状態（出力 Hi-Z、`I_OFF ≤ 10µA`）。`3V3`・`PB5` への寄生給電・回り込みゼロ。 | 分圧 `~34µA` のみ、本体側 `0mW`。 |

---

## 2. MCU・他ページ相互作用（NetPort 契約）

| NetPort ID | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_USB_COM_VBUS` | `USB_COM_VBUS` | **`IN`** | `S03_USB_COM_16P` (`OUT`, Frozen)<br>`S02_USB_CH342K` (`IN`, Frozen)<br>`S04_USB_COM_ESD` (`IN`, Frozen) | PC 5V VBUS 検知入力（`R403 47kΩ` へ接続）。本ページは VBUS 側へコンデンサを追加しないため、全体 VBUS 容量は `1.1µF << 10µF` を維持。 |
| `P_USB_COM_DET` | `USB_COM_DET` | **`OUT`** | `ATtiny1616` (`PB5`, 予定)<br>`Q501 AO3400A` (Gate, 予定) | 3.3V CMOS プッシュプル Active-HIGH（`V_OH ≥ 3.13V`, `V_OL ≤ 0.10V`, `±24mA @ 3V`）。無通電 (`3V3=0V`) 時は Hi-Z。 |
| *(Global NetFlag)* | `3V3` | Global | `LDO TPS70933` (予定), `S02`, `MCU` | `U404.5 (VCC)` ＋ ローカル `C407 (100nF)`。 |
| *(Global NetFlag ×3)* | `GND` | Global | 全シート共通 `GND` | `R404.2`, `U404.3`, `C407.2` の共通帰還。 |

---

## 3. 親部品 `U404`（`SN74LVC1G17DBVR`）全 5 ピンの役割と接続根拠

根拠原本：[C7394021_SN74LVC1G17DBVR_UMW.pdf](../../../CORE-U/parts_db/datasheets/C7394021_SN74LVC1G17DBVR_UMW.pdf)（UMW, Jan.2025, §3–§8 p.1–7）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `NC` | *(NC)* | **意図的 N.C.**（緑 `×`） | 原本 §3/§4 (p.1–2) にて内部非接続。EasyEDA ネイティブ N.C. フラグ付与済（PCB パッドも未接続維持）。 |
| **2** | `INA` | `USB_COM_DET_IN` | `R403.2`, `R404.1` | 5V トレラント・シュミットトリガ入力（`V_IN = 0〜5.5V`、`VCC` 非依存）。`47k/100k` 分圧で `5V → 3.40V` を受け、未接続時は `0V` 固定。 |
| **3** | `GND` | `GND` | 共通 `GND`（`F_GND_U404`） | 基準グラウンド。 |
| **4** | `OUTY` / `OUT` | `USB_COM_DET` | `PORT:P_USB_COM_DET` | 非反転 3.3V プッシュプル出力（`A=H → Y=H`）。Mode 3 検知信号として `ATtiny1616 PB5` と `Q501` ゲートを駆動。 |
| **5** | `VCC` | `3V3` | `FLAG:F_3V3_U404`, `C407.1` | 3.3V ロジック電源（推奨動作 `1.65〜5.5V`）。`C407 (100nF)` を直近配置してスイッチング電流を供給。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`U404`** | 1 | `SN74LVC1G17DBVR(UMW)` (UMW) | [`C7394021`](https://jlcpcb.com/parts/componentSearch?searchTxt=C7394021) | Extended | SOT-23-5, `VCC 1.65–5.5V`, 5V-tol `I_OFF ≤ 10µA`, `±24mA@3V`, **`-40〜+125℃`** *(LCSC属性 `-55℃`)* | 21,688 | \$0.0315 | [PDF](../../../CORE-U/parts_db/datasheets/C7394021_SN74LVC1G17DBVR_UMW.pdf) |
| **`R403`** | 1 | `0603WAF4702T5E` (UNI-ROYAL) | [`C25819`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25819) | Basic | 0603, `47kΩ ±1%`, `100mW`, `75V`, `±100ppm/℃`, `-55〜+155℃` | 4,611,922 | \$0.0036 | [PDF](../../../CORE-U/parts_db/datasheets/C25819_0603WAF4702T5E.pdf) |
| **`R404`** | 1 | `0603WAF1003T5E` (UNI-ROYAL) | [`C25803`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25803) | Basic | 0603, `100kΩ ±1%`, `100mW`, `75V`, `±100ppm/℃`, `-55〜+155℃` | 13,665,697 | \$0.0026 | [PDF](../../../CORE-U/parts_db/datasheets/C25803_0603WAF1003T5E.pdf) |
| **`C407`** | 1 | `CC0603KRX7R9BB104` (YAGEO) | [`C14663`](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) | Basic | 0603, `100nF ±10%`, `50V DC`, `X7R`, `-55〜+125℃` | 43,495,130 | \$0.0048 | [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |

- **ページ合計部品点数**: 4 点（ユニーク 4 品番、100 台時パーツ単価計 **\$0.0425/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 5 ピン・しきい値マージン・`I_OFF` 無回り込み・耐熱マージン（`+40℃` 以上）・BOM/DRC/フットプリントすべて OK（FAIL 0 件）** と判定されました。以下の重要申し送りを確実に下流へ引き継ぎます。

1. **[重要・下流 `Q501` LED ページ（監査 F-03①）] `Q501` ゲート `100kΩ` プルダウン追加**:
   - `3V3 = 0V`（電源立上がり過渡期や LDO シャットダウン時）に `U404.4` が `I_OFF` で Hi-Z となる際、`Q501 (AO3400A, V_GS(th) = 0.65V min)` ドレイン側に `VBUS_PROT = 5V` が存在するとミラー結合で過渡微点灯する恐れがあります。**将来の `Q501` ページに `USB_COM_DET` → `GND` の `100kΩ` ゲートプルダウン抵抗を配置**します（Mode 1/2 待機増 `0µA`、Mode 3 のみ `33µA`）。
2. **[下流 `ATtiny1616` MCU ページ（監査 F-03②）] `PB5` 誤出力競合保護の採否**:
   - `U404` と `ATtiny1616` は同一 `3V3` レールかつ `I_OFF` 保護済のため回り込み防止抵抗は不要ですが、FW 誤設定で `PB5` を出力にした際のプッシュプル衝突（`~40–60mA`）を防ぎたい場合は、MCU ページ側へ `1k〜10kΩ` 直列保護抵抗（0603 Basic）を追加する選択も有効です（MCU ページ設計時に最終確認）。
3. **[注記（監査 F-01 / F-02）] サージ時分圧上限と温度表記**:
   - `U401` の `8/20µs` サージクランプ時（`11–12V`）に `V_INA` が一時 `7.5–8.2V` となりますが、`R403 (47kΩ)` により電流は `≤ 106µA`（ラッチアップ耐量 `±100mA` の 1/900）へ制限されます。
   - LCSC 属性・図面表示は `-55℃~+125℃` ですが、UMW §7/§8 の正典保証範囲は **`-40℃〜+125℃`** として管理します。
4. **[将来 PCB / PCBA]**:
   - `C407 (100nF)` は `U404.5–U404.3` 最短配置＋直近 GND ビア、`R403`/`R404` は `U404.2` 直近配置、`U404.1 (NC)` パッドは銅箔未接続維持。JLCPCB CPL 3D プレビューで `U404`（Marking `C17J`）Pin 1 向きを必ず目視確認すること。
