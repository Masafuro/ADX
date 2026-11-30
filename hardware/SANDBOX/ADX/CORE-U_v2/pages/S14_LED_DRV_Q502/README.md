<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S14_LED_DRV_Q502 — ページ設計説明書

- **Page ID**: `S14`（全 14 ページ最終ページ）
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `Q502` — Alpha & Omega `AO3400A`（LCSC: [`C20917`](https://jlcpcb.com/parts/componentSearch?searchTxt=C20917)、SCH 3p / PCB 3p、SOT-23-3、`30V` / `5.7A`、`RDS(on) < 48mΩ @ 2.5V`、`-55〜+150℃`、Basic Part）
- **付随 2 端子部品**: 1 点（`R509` `1kΩ ±1%` ゲート直列制限抵抗 — 凍結済 `S13` 監査 `WARN-03` 勧告を実装）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 2 件 / NOTE 5 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独シート単ピンネット `LED_MCU_K` / `MCU_LED_PWM` / `GND` 由来の想定 `SHOWDANDLING` 3 件のみ） / [netlist_verify.json](netlist_verify.json)（4/4 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S14_LED_DRV_Q502` は、`S09_MCU_ATTINY1616` の `PB4`（`TCA0 WO1 Alt` ハードウェア PWM 出力、`MCU_LED_PWM`）を受けて、`S13_LED_MCU` のアンバー LED 共通カソード（`LED_MCU_K`）をローサイド駆動する N-ch MOSFET PWM ドライバページです。

- **ゲート直列抵抗 `R509 (1kΩ)` の二重保護効果（`S13` 監査 `WARN-03` 実装）**:
  1. **ADC 低ノイズ化（PWM 切替スパイク抑制）**: `AO3400A` のゲート容量 `C_iss ≈ 750 pF` を `ATtiny1616 PB4` から直駆動すると毎周期 `70–100 mA` 級の充放電スパイクが生じますが、`R509 = 1kΩ` を挟むことでピーク電流を **`3.15–3.33 mA`**（`PB4` 定格 `7.5 mA` の `44%`）へ抑制し、同一 MCU 上の `ADC0`（`PA5`/`PA7`）へのノイズ混入を防ぎます。
  2. **`+19.9 V` サージ時の `PB4` 保護**: `VBUS_PROT` に `+19.9 V` サージが入った際のミラー結合電流も `R509` により `≤ 2.1–2.5 mA`（`ATtiny1616` ESD クランプ上限 `±15 mA` の `1/6` 以下）へ安全制限されます。
  3. **分圧ロスゼロ ＆ リセット時確実消灯**: リセット時プルダウン抵抗 `R303 (100kΩ)` は `S09`（`PB4` 側）にあるため、HIGH 駆動時は `V_GS = 3.30 V` フル印加（`-40℃` 低温でも `+1.69 V` オーバードライブ）、リセット／Hi-Z 時は `R303 + R509 = 101 kΩ` で `V_G ≤ 112 mV ≪ 500 mV` となり確実に消灯します。

| 運用モード / PWM 状態 | `MCU_LED_PWM` (`PB4`) | `Q502` 状態 | `LED_MCU` 電流 / 損失 | マージン |
| :--- | :---: | :---: | :--- | :--- |
| **リセット / UPDI 書込 / 深睡眠 (`OFF`)** | Hi-Z (`S09 R303 100kΩ` PD) | **OFF 保証** (`V_G ≤ 112 mV`) | `0 mA`（`0 µW`） | `+388 mV` (`+85℃` `V_th` 余裕) |
| **`1 kHz` PWM 呼吸点滅 (`INFO`〜`ERROR`)** | `3.3 V` `1 kHz` PWM (`TCA0`) | `t_on=0.58µs`, `t_off=1.31µs` | `R509: 13.2 µW`, `Q502: 8.2 µW` | `1 LSB (3.91µs) > t_off_max`（完全単調 8-bit） |
| **全灯 (`CRITICAL` Duty 100%)** | `3.3 V` HIGH | **ON** (`V_DS(on) ≤ 0.35 mV`) | `4.40 mA @ 5V`（`Q502 ≤ 2.0 µW`） | `-55〜+150℃`（`+65℃` 温度余裕） |
| **`+19.9 V` `D103` サージ時** | LOW / HIGH / Hi-Z | `V_DS ≤ 19.9 V < 30 V` | ON 時 `26.5 mA` / OFF 時 `PB4 ≤ 2.5 mA` | 全定格に対し十分な余裕 |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_LED_MCU_K` | `LED_MCU_K` | **`IN`** | `S13_LED_MCU` (`OUT`, Frozen / `LED502.1/4`) | アンバー LED 共通カソード入力（`4.40 mA @ 5V`、`26.5 mA @ 19.9V` サージ）。`Q502.3 (D)` 接続。 |
| `P_MCU_LED_PWM` | `MCU_LED_PWM` | **`IN`** | `S09_MCU_ATTINY1616` (`OUT`, Frozen / `PB4` + `R303 100kΩ` PD) | `3.3 V` PWM 入力（推奨 **`1 kHz`**、上限 `2 kHz`）。`R509 (1kΩ)` 経由で `Q502.1 (G)` 駆動。 |
| `F_GND_Q502` | `GND` | Global | 全ページ共通 | `Q502.2 (S)` 帰路（`-1.5 V` 負過渡時はボディダイオードが `LED502` 逆電圧を軽減）。 |

---

## 3. 親部品 `Q502`（`AO3400A`）全 3 ピンの役割と接続根拠

根拠原本：[C20917_AO3400A.pdf](../../../CORE-U/parts_db/datasheets/C20917_AO3400A.pdf)（Alpha & Omega Rev.3, p.1–4）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `G` (Gate) | `Q502_GATE` | `R509.2` (`1kΩ` ← `MCU_LED_PWM`) | ゲート PWM 入力（`±12V` 耐圧、`R509` で `PB4` 充電スパイクを `3.3 mA` へ制限）。 |
| **2** | `S` (Source) | `GND` | `FLAG:F_GND_Q502` | ソース基準電位。負サージ時はボディダイオードが `LED_MCU_K ≥ -0.55 V` にクランプ。 |
| **3** | `D` (Drain) | `LED_MCU_K` | `PORT:P_LED_MCU_K` (`S13 LED502.1/4`) | ドレイン出力（`30V` 耐圧、`5.7A` 定格、`RDS(on) < 48mΩ @ 2.5V`）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。**全 2 品目とも既存 JLCPCB Basic Part（新規品番 0・拡張フィー \$0）**。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`Q502`** | 1 | `AO3400A` (Alpha & Omega) | [`C20917`](https://jlcpcb.com/parts/componentSearch?searchTxt=C20917) | **Basic** | SOT-23-3, `30V`, `5.7A`, `VGS ±12V`, `RDS(on)<48mΩ@2.5V`, `-55〜+150℃` | 1,279,406 | \$0.0614 | [PDF](../../../CORE-U/parts_db/datasheets/C20917_AO3400A.pdf) |
| **`R509`** | 1 | `0603WAF1001T5E` (UNI-ROYAL) | [`C21190`](https://jlcpcb.com/parts/componentSearch?searchTxt=C21190) | **Basic** | 0603, `1kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 35,991,507 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C21190_0603WAF1001T5E.pdf) |

- **ページ合計部品点数**: 2 点（ユニーク 2 品番、100 台時パーツ単価計 **\$0.0629/台**）。

---

## 5. 独立監査所見 ＆ 将来 PCB・PCBA・FW への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **SOT-23-3 キラリティ・リセット OFF 保証・`PB4` スパイク制限・`19.9V` ミラー自己クランプ安全証明・PWM 動的解析・BOM/Netlist/DRC すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下を引き継ぎます。

1. **[FW 必須設定（監査 WARN-01）]**:
   - `PORTMUX.CTRLC |= PORTMUX_TCA01_bm`（`PB4` = `TCA0 WO1 Alt`）を設定し、PWM 周波数は **`1 kHz`**（上限 `2 kHz`、**`≥ 20 kHz` 禁止**）とすること（`1 kHz` で 8-bit 呼吸点滅が完全単調動作）。
2. **[PCB / PCBA への引継ぎ]**:
   - `R509` は `Q502.1 (G)` 直近に配置して `Q502_GATE` ループを最小化し、`MCU_LED_PWM` 配線は `PA5`/`PA7`/`PA6` アナログ配線から離隔すること。
   - `Q502`（`-BR`：Pin 1 `G` 右下・Pin 3 `D` 左単独ピン）の向きを JLCPCB CPL 3D プレビューで確認すること。
3. **[試作確認（監査 WARN-02）]**:
   - `+85℃` 暗箱での `LED502` OFF 状態（`Q502` `I_DSS` リークによる微弱赤ゴースト有無）および MCU リセット／UPDI 書込み中の確実消灯を確認すること。
