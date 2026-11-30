<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S02: Dual USB-UART / SerialUPDI ブリッジ — `CH342K`

- **Page ID**: `S02` (`S02_USB_CH342K`)
- **親部品（3M Parent）**: `U402` — WCH **`CH342K`** (`C2826608`, ESSOP-10 + EP, 11/11 pins)
- **付随 2 端子部品**: 4 点（計 5 点・4 品番）
- **アーキテクチャ**: **WCH 公式デュアル電源（`VDD5=USB_COM_VBUS 5V` / `V3=100nF` / `VIO=3V3`）＋ `ATtiny1616` 直結**（議論記録: [discussion.md](discussion.md)）
- **ステータス**: **`Frozen`（凍結済：2026-11-30 / 承認者：`masafuro`）** — 承認書: [approval.md](approval.md)（ネットリスト 10/10 一致・エラー/浮きピン/グリッド警告 0・独立 PDF 監査 `PASS WITH NOTES`）

![S02_USB_CH342K Schematic](schematic.png)

---

## 1. 全体に対する位置づけ

本ページは、`ADX CORE-U (rev6)` の **Mode 3（Debug mode）用オンボード開発インターフェース** である。PC の USB ポート 1 本から 2 つの独立した仮想シリアルポート（**Port 0: SerialUPDI 焼込専用** ＋ **Port 1: UART コンソール／AI-Firmata 専用**）を同時に提供する。

```text
[上流: USB-COM 16P + USBLC6-2SC6 (PC専用5V)]     [本体電源: 3V3 (LDO)]
   │ USB_COM_VBUS (5V)   │ USB_COM_DP / DN             │ 3V3 (MCU共通)
   ▼                     ▼                             ▼
┌─────────────────────────────────────────────────────────────┐
│  S02: CH342K (WCH 公式デュアル電源・USB抜去でコア自動停止)      │
│  ・VDD5 = 5V / V3 = 100nF(内蔵3.3V) / VIO = 3V3(MCU同電位)   │
│  ・Port 0 (TXD0+BAT54WS / RXD0) → SerialUPDI 双方向単線      │
│  ・Port 1 (TXD1 / RXD1)         → 全二重 UART 3.3V           │
└──────────┬───────────────────────┬────────────────────┬─────┘
           │ MCU_UPDI (BI)         │ MCU_USB_TX (IN)    │ MCU_USB_RX (OUT)
           ▼                       ▲                    ▼
       [ATtiny1616 PA0 (47k PU)]  [PB2 (USART0 TX)]    [PB3 (USART0 RX, 100k PU)]
```

### 3 Mode 運用・電源非対称時の振る舞い
- **Mode 1（Full embedded：`-40〜+85℃`）／ Mode 2（Semi embedded）— `USB-COM` 未接続（`VDD5 = 0V`, `V3 = 0V`, `VIO = 3.3V`）**：
  - `V3 = 0V < VRV3 (2.5–2.9V)` により `CH342K` コアは自動停止。WCH Ver. 1E §5.2 に明記のとおり **`VIO` から `VDD5`/`V3` への逆流は一切ゼロ** で、`VIO` 消費電流は **`2 µA` typ（最大 `50 µA` @ 25℃、発熱 `< 0.2 mW`）** に留まる。
  - `VIO` と MCU `3V3` が完全同電位のため、従来の課題だった抜去時逆給電ラッチアップ（`FAIL-4`）は原理的に発生しない。
- **本体無通電時の先挿し（`VDD5 = 5V`, `V3 = 3.3V`, `VIO = 0V`）**：
  - `VIO = 0V < VRVIO (0.8–1.15V)` 検知により `CH342K` は自動ハードウェアリセット状態に留まり、無通電の `ATtiny1616` へ信号駆動・逆給電を行わない（PC への列挙も `CORE-U` 通電後に開始される）。
- **Mode 3（Debug mode：`USB-POW` ＋ `USB-COM` 接続）**：
  - USB コアは `USB-COM` 5 V から独立給電されるため、本体 `3V3` へのホットプラグ負荷変動は **`0 mA`**（従来の `FAIL-1`・`FAIL-5` が原理的に消滅）。
- **GND 共通・5 V 分離の設計原則**：
  - 基板上は `USB-POW GND = IDC 20P GND = USB-COM GND` の共通 GND とし、**`USB_COM_VBUS (5V)` と本体側 `USB_VBUS / VBUS_PROT (5V)` は完全に分離**する。

---

## 2. MCU・他ページとの相互作用 ＆ インターフェース契約

### 2-1. ページ境界 NetPort / NetFlag（他ページとの接続契約）

| NetPort / Flag | 方向 | 接続先ページ | 電気的契約・期待動作 |
| :--- | :-: | :--- | :--- |
| **`USB_COM_VBUS`** | `IN` | 上流 `USB-COM 16P` / `USBLC6-2SC6` | PC USB 2.0 5 V（`4.5–5.25 V`、絶対最大 `6.0 V`、12 V 誤挿し対象外）。最大 `15 mA`（`4 mA` typ）。 |
| **`USB_COM_DP` / `DN`** | `BI` | 上流 `USBLC6-2SC6` / `USB-COM 16P` | USB 2.0 差動線。**直列抵抗は一切挿入禁止**（WCH §3/§4）。 |
| **`3V3`** *(Power Flag)* | 電源 | 本体 `TPS70933` LDO ＆ MCU 共通 | `CH342K VIO` 電源（`3.3 V ±1%`）。MCU と同一レールのため電位差 `0 V`。 |
| **`MCU_UPDI`** | `BI` | `ATtiny1616 PA0`（直結） | Port 0 双方向 SerialUPDI（`57.6–115.2 kbps`）。MCU 側 `47 kΩ` PU（これより強くしないこと）、総容量 `≤ 40–50 pF`。 |
| **`MCU_USB_TX`** | `IN` | `ATtiny1616 PB2`（直結） | Port 1 受信 ← MCU `USART0 Def TxD`。Mode 1/2 睡眠時は `PB2` を HIGH または Hi-Z に保つこと（LOW 駆動禁止）。 |
| **`MCU_USB_RX`** | `OUT` | `ATtiny1616 PB3`（直結） | Port 1 送信 → MCU `USART0 Def RxD`（MCU 側 `100 kΩ` PU）。`PB3` を出力設定にしないこと。 |

### 2-2. MCU（`ATtiny1616`）との相互作用
- **Port 0（SerialUPDI ⇄ `PA0`）の弱駆動対応**：
  - `ATtiny1616 PA0` は高電圧兼用パットゆえ出力駆動力が弱い（`VOL2 ≤ 0.6 V @ 0.25 mA`）。`D402`（`BAT54WS-7-F`, `K→TXD0`, `A→MCU_UPDI`）により `TXD0` LOW 駆動時は `V_UPDI ≤ 0.35 V @ 0℃`（`+630 mV` 余裕）、`PA0` LOW 駆動時は `D402` が `TXD0 (HIGH)` を逆阻止するため `PA0` シンク電流は `≤ 171 µA < 250 µA`（`+300 mV` 以上の余裕）に収まる。
  - `74HC4066D` をオミットしたことで直列抵抗・スイッチ容量も減り、立上り時間は `1.03 µs`（`115.2 kbps` の `11.9%`）まで改善している。
- **インサーキット 12 V HV-UPDI 厳禁**：
  - `CH342K RXD0`（絶対最大 `VIO + 0.5 V = 3.8 V`）が `PA0` へ直結されるため、`FUSE.SYSCFG0.RSTPINCFG = 0x1`（UPDI 有効）を維持し、`PA0` を GPIO / RESET へヒューズ変更しないこと。

---

## 3. 親部品 `U402`（`CH342K`）全 11 ピンの役割と設計根拠

WCH `CH342` データシート（Ver. 1E §3〜§7）に基づく ESSOP-10 + 底面パッド（Pin 11 = `0#`）の全ピン設計：

| Pin | ピン名 | 接続ネット | 期待される働き・設計根拠 |
| :-: | :--- | :--- | :--- |
| **1** | `UD+` | `USB_COM_DP` | USB 2.0 `D+` 差動データ（内蔵 `1.5 kΩ` プルアップ・直列抵抗禁止）。 |
| **2** | `UD-` | `USB_COM_DN` | USB 2.0 `D-` 差動データ（直列抵抗禁止）。 |
| **3** | `GND` | `GND` | 必須グラウンド接続（USB バス基準 GND）。 |
| **4** | `VDD5` | `USB_COM_VBUS` | USB 側 5 V コア電源入力（`4.0–5.5 V`、絶対最大 `6.0 V`）。`C402 (1 µF)` を至近配置。`USB-COM` 抜去で `0 V` となりコア自動停止。 |
| **5** | `TXD1` | `MCU_USB_RX` | Port 1 UART 送信出力（3.3 V ロジック）→ `ATtiny1616 PB3 (RxD)` へ直結。 |
| **6** | `RXD1` | `MCU_USB_TX` | Port 1 UART 受信入力（内部プルアップ `15–90 µA` 対 `VIO`）← `ATtiny1616 PB2 (TxD)` から直結。 |
| **7** | `VIO` | `3V3` | **シリアル I/O 専用電源（MCU `3V3` 共通）**。`C404 (100 nF)` を至近配置。`VDD5=0V` でも逆流ゼロ（`2 µA` typ）、`VIO=0V` で自動リセット。 |
| **8** | `TXD0` | `CH342_UPDI_TX` | Port 0 送信出力 → `D402` カソード (`Pin 1`) へ接続し、単線 SerialUPDI 衝突を防止。 |
| **9** | `RXD0` | `MCU_UPDI` | Port 0 受信入力（内部プルアップ `15–90 µA`）。`D402` アノード (`Pin 2`) と合流し `ATtiny1616 PA0` へ直結。 |
| **10** | `V3` | `CH342_V3` | **内蔵 3.3 V レギュレータ出力（外部負荷接続禁止）**。WCH §5.2/§7.1 準拠で `C403 (100 nF)` 対 GND のみ接続。 |
| **11** | `GND (0# EP)` | `GND` | ESSOP-10 底面サーマル／GND パッド（WCH §3 推奨）。PCB でサーマルビア経由 GND プレーンへ接続。 |

---

## 4. ページ内パーツ一覧と役割（全 5 点・4 品番）

| Ref | Qty | 型番 (MPN) | LCSC | 区分 | 本ページでの役割 | 温度 / 耐圧 | 100pc 単価目安 | リンク |
| :--- | :-: | :--- | :---: | :-: | :--- | :--- | :-: | :--- |
| **`U402`** | 1 | `CH342K` | `C2826608` | Ext | **[親]** Dual CDC USB-UART ブリッジ（ESSOP-10+EP、デュアル電源） | 動作 `-40〜+85℃`<br>保存 `-55〜+125℃` / `6.0V max` | `\$0.9285` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C2826608) · [PDF](../../../CORE-U/parts_db/datasheets/C2826608_CH342K.pdf) |
| `C402` | 1 | `CL21B105KBFNNNE` | `C28323` | Basic | `VDD5 (USB_COM_VBUS)` バルク退耦 `1 µF 50 V X7R` 0805 | `-55〜+125℃` / `50V` | `\$0.0207` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C28323) · [PDF](../../../CORE-U/parts_db/datasheets/C28323_CL21B105KBFNNNE.pdf) |
| `C403, C404` | 2 | `CC0603KRX7R9BB104` | `C14663` | Basic | `C403`: `V3` 内蔵 3.3 V 退耦 / `C404`: `VIO (3V3)` 退耦（`100 nF 50 V X7R`） | `-55〜+125℃` / `50V` | `\$0.0048` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) · [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |
| `D402` | 1 | `BAT54WS-7-F` | `C124205` | Ext | SerialUPDI ショットキー（`K→TXD0`, `A→MCU_UPDI`, `CT ≤ 10 pF`） | `-65〜+150℃` / `30V` | `\$0.0862` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C124205) · [PDF](../../../CORE-U/parts_db/datasheets/C124205_BAT54WS-7-F.pdf) |

---

## 5. 試作検証・ファーム・他ページへの申し送り事項（独立監査 [audit.md](audit.md) より）

1. **【試作ベンチ確認・必須】`VDD5=0V, VIO=3.3V` 時および挿抜時の `TXD0`/`MCU_UPDI` 挙動実測**：
   - WCH 原本 PDF にリセット中 `TXD0` の出力インピーダンス明記がないため、試作機で Mode 1/2 待機中および `USB-COM` 活線挿抜時に `TXD0` が LOW へ落ちず `PA0` が `~3.3 V` を維持することをオシロで実測確認すること。
2. **【ファームウェア・睡眠電流】`PB2` を LOW 駆動で眠らせないこと**：
   - `CH342K RXD1` には `VIO` への内部プルアップ（`15–90 µA`）があるため、Mode 1/2 睡眠時は `PB2` を **Output HIGH** または **Input-Disabled/Hi-Z** とすること。また `PB3` を出力に設定しないこと。
3. **【ファームウェア・ヒューズ】12 V HV-UPDI 禁止 ＆ `OSC20M` 3V 校正**：
   - `FUSE.SYSCFG0.RSTPINCFG = 0x1` を厳守（12 V 印加で `U402` 破損）。Port 1 UART は `ATtiny1616` 工場 3V `OSC20M` 校正を使用すること。
4. **【MCU ページ向け】`PA0` プルアップは `47 kΩ` を維持**：
   - `10 kΩ` 等へ強めると `PA0` の `250 µA` 弱駆動定格を超過する。総容量 `≤ 40–50 pF` を維持すること。
5. **【将来 PCB / 上流ページ向け】配置・差動・リンギング対策**：
   - `C402`/`C403`/`C404` を Pins `4`/`10`/`7` 至近へ配置し、Pin 11 EP をビアで GND プレーンへ接続。
   - `USB_COM_DP`/`DN` は `90 Ω` 差動ペア＋GND ガード・直列抵抗なし。上流側 `USBLC6-2SC6` ＋ バルク容量で USB 挿抜リンギングが `U402.4` 絶対最大 `6.0 V` を超えないようにすること。
6. **【単体 DRC 警告の整理】**：
   - 単体 [drc.json](drc.json) の `SHOWDANDLING` 4 件は相手ページ未結合の 1 ピン境界 NetPort 4 本（`USB_COM_DP`, `USB_COM_DN`, `MCU_USB_TX`, `MCU_USB_RX`）による正常警告（エラー 0・浮きピン 0・グリッド警告 0）。

---

## 6. 本フォルダ内の関連成果物

- アーキテクチャ議論・決定記録: [discussion.md](discussion.md)
- シート定義（SSOT）: [sheet.json](sheet.json)
- 回路図 PNG: [schematic.png](schematic.png)
- EasyEDA 出力 BOM: [bom.csv](bom.csv)
- SCH DRC レポート: [drc.json](drc.json)
- ネットリスト ＆ SSOT 突合結果: [netlist.json](netlist.json) / [netlist_verify.json](netlist_verify.json)
- 実測ピン座標: [placed_pins.json](placed_pins.json)
- 独立 PDF 監査レポート: [audit.md](audit.md)
- 人間マネージャー承認書（凍結証跡）: [approval.md](approval.md)
