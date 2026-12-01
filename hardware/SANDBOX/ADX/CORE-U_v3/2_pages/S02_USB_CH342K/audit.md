<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立敵対的 PDF 監査レポート：`S02_USB_CH342K`（PBP v3.0 / Gate 1）

- **監査対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S02_USB_CH342K/`
- **親部品（3M Parent）**: `U402` — WCH `CH342K`（LCSC: `C2826608`, `ESSOP-10+EP`）
- **監査実施日**: 2026-12-01
- **監査ロール**: 設計コンテキスト隔離・Read-Only 独立監査 AI（`pbp_audit_playbook.md` v3.0 §1–§2 / `pbp_rules.md` v3.0 R1, R3 準拠）
- **対象 `sheet.json` SHA-256**: `1cc2033025be5b495569560ee8feacae4840938a881d00938918765d2e25b03b`
- **一次検証入力**:
  - 設計実出力: `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json`, `schematic.png`
  - 上位仕様・契約: `hardware/CORE-U/rev6/spec.md` (v0.7), `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`
  - 原本メーカー PDF（全実装部品 4 種＋関連境界 2 種を直接読取・画像確認）:
    - WCH `CH342` 手冊 Ver. 1E（`C2826608_CH342K.pdf`, 全 8 頁視覚読取）
    - Diodes Inc. `BAT54WS` DS30098 Rev. 14-2（`C124205_BAT54WS-7-F.pdf`, 全 5 頁視覚読取）
    - Samsung Electro-Mechanics MLCC Catalog（`C28323_CL21B105KBFNNNE.pdf`）
    - YAGEO General Purpose & High Cap. X7R V.26（`C14663_CC0603KRX7R9BB104.pdf`）
    - *(境界照合)* Tech Public `USBLC6-2SC6`（`C2827654_USBLC6-2SC6.pdf`, 全 4 頁視覚読取）、Microchip `ATtiny1616`（`C507118_ATTINY1616-MNR.pdf` §33, §37.11）

---

## 1. 監査サマリマトリクス（P2-01 〜 P2-07）

| ID | 検証カテゴリ | 判定 | 主な一次エビデンス・所見要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `U402` 全 11 ピン（`1..10`＋`EP=11/0#`）・WCH デュアル電源・`UD+/UD-` 直列抵抗なし・`D402` 極性（`K=1→TXD0` / `A=2→MCU_UPDI`）・Port 1 UART クロス結線すべて PDF 完全一致 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`WARN`** | 電圧・電流・電力・SerialUPDI/UART 雑音余裕・`PA0` `0.25 mA` シンク上限は全項目適合。**`AUD-04`**: Mode 1 (`+85℃`) で `VIO=3V3` 印加状態のため `CH342K` 動作上限 `+85℃` に対するディレーティング余裕 `0℃`（§8 恒温槽実証必須）。12V HV-UPDI 厳禁を確認 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`WARN`** | WCH 公式デュアル電源により Mode 1/2 逆流ゼロ（`~2 µA typ`）・`VIO=0V` 先挿し時自動ハードリセットを確認。**`AUD-06`**: `VDD5=0V/VIO=3V3` 時の `TXD0/TXD1` 出力状態表が PDF 非公開のため、初号機 Bring-Up で未接続電位・先挿し非回り込み・OTG 活線挿抜過渡を必須実測 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | 全 MLCC 50V X7R（DC バイアス・実厚妥当）、意図的 N.C. 0 ピン。単独 SCH DRC は Error 0 / Float 0（クロスページ単ピン NetPort 由来の `SHOWDANDLING` 警告 4 件のみ、配線幾何欠陥 0） |
| **P2-05** | **Reducer Pad (`NT*`) 適合性** | **`PASS`** | S02 は `POWER_2A` 幹線を持たず `NT*` 配置不要（0 点、`architecture_contract.md` 準拠）。`bom.csv` への `NT*` 混入 0 件 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `errors: []`（10 ネット・19 ピン 100% 一致）、BOM 5 点/4 品番完全突合、`schematic.png` 目視で文字重なり・極性誤り・視認阻害なし |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | `UD+/UD-` 差動・`C403` 最短配置・EP ビア・`D402` 極性 CPL 確認・0805 クラック・SerialUPDI 速度・深睡眠 `PB2` 状態・12V HV-UPDI 禁止を漏れなく抽出済 |

---

## 2. 詳細監査結果（一次データ照合）

### P2-01：ピン配列 ＆ パッケージ照合 — **`PASS`**

1. **3M Parent 規約適合（R4.2）**:
   - 親部品 `U402`（`CH342K`, `C2826608`）のみが `max(sch_pin_count=11, pcb_pad_count=11) >= 3` を満たす単一親インスタンス。同居する `C402`, `C403`, `C404`, `D402` の 4 点はすべて 2 端子部品であることを確認。
2. **`U402` (`CH342K`, ESSOP-10+EP) 全 11 ピン 1 対 1 照合**（WCH `CH342` 手冊 Ver. 1E §3 p.1–2, §4 p.2 × `netlist.json` × `parts.sqlite` PCB パッド座標）:

| PDF ピン番号 | EasyEDA ピン番号 | PDF ピン名 | EasyEDA ピン名 | PDF 機能・制約 | 接続ネット (`netlist.json`) | 照合 |
| :-: | :-: | :--- | :--- | :--- | :--- | :-: |
| `1` | `1` | `UD+` | `UD+` | USB D+（**直列抵抗厳禁**） | `USB_COM_DP` (`PORT:P_USB_COM_DP`) | PASS |
| `2` | `2` | `UD-` | `UD-` | USB D-（**直列抵抗厳禁**） | `USB_COM_DN` (`PORT:P_USB_COM_DN`) | PASS |
| `3` | `3` | `GND` | `GND` | 公共 GND（必須接続） | `GND` | PASS |
| `4` | `4` | `VDD5` | `VDD5` | 5V 電源入力（外付退耦必須） | `USB_COM_VBUS` (`C402.1`, `PORT:P_USB_COM_VBUS`) | PASS |
| `5` | `5` | `TXD1` | `TXD1` | Port 1 送信出力（Idle HIGH） | `MCU_USB_RX` (`PORT:P_MCU_USB_RX`, OUT → MCU `PB3` RxD) | PASS |
| `6` | `6` | `RXD1` | `RXD1` | Port 1 受信入力（内蔵 PU） | `MCU_USB_TX` (`PORT:P_MCU_USB_TX`, IN ← MCU `PB2` TxD) | PASS |
| `7` | `7` | `VIO` | `VIO` | I/O 電源入力 1.8–5V（外付退耦必須） | `3V3` (`C404.1`, `FLAG:F_3V3_VIO`) | PASS |
| `8` | `8` | `TXD0` | `TXD0` | Port 0 送信出力（Idle HIGH） | `CH342_UPDI_TX` (`D402.1` Cathode) | PASS |
| `9` | `9` | `RXD0` | `RXD0` | Port 0 受信入力（内蔵 PU） | `MCU_UPDI` (`D402.2` Anode, `PORT:P_MCU_UPDI`) | PASS |
| `10` | `10` | `V3` | `V3` | 内蔵 3.3V LDO 出力（`VDD5>3.6V` 時は退耦のみ） | `CH342_V3` (`C403.1`) | PASS |
| `0 (EP)` | `11` | `GND` | `GND` | 底面 EP（任意だが接続推奨） | `GND` | PASS |

3. **フットプリント物理整合（`SSOP-10_L5.0-W3.9-P1.00-LS6.0-BL-EP`）**:
   - PDF p.2 仕様: 塑体幅 `3.9 mm (150 mil)`、ピッチ `1.00 mm (39 mil)`、底面 `0# GND` パッド付き。
   - `parts.sqlite` 実測パッド: Pin 1–5 (`dy=-2.649 mm`, `dx=-1.999..+1.999 mm`, 1.00 mm ピッチ)、Pin 6–10 (`dy=+2.649 mm`, 反時計回り `dx=+1.999..-1.999 mm`)、パッド `0.559 × 1.514 mm`（隣接隙間 `0.441 mm`）、中央 Pin 11 (EP) `3.200 × 2.301 mm`（リードパッド端まで `0.741 mm` 離隔）。PDF と完全一致。
4. **デュアル電源構成 ＆ `UD+/UD-` 直列抵抗なし確認**:
   - `VDD5 = USB_COM_VBUS (5V)`、`V3 = 100 nF (C403)` のみ GND 接地（`VDD5` 非短絡・外部無負荷）、`VIO = 3V3 (C404)` とし、WCH Ver. 1E §5.2 p.3–4「USB+自供双供电」公式推奨構成に 100% 適合。
   - `UD+`/`UD-` に直列抵抗は一切なく、WCH Ver. 1E §3/§4「不能串接电阻，否则影响信号质量」を厳守。
5. **`D402` (`BAT54WS-7-F`, `SOD-323_L1.8-W1.3-LS2.5-RD`) 極性照合**:
   - `placed_pins.json`（`rot = 270`, Y 上向き座標）: `Pin 1` (`y = 520`, 下側) → `CH342_UPDI_TX` (`U402.8 TXD0`)、`Pin 2` (`y = 560`, 上側) → `MCU_UPDI` (`U402.9 RXD0` & `PORT:P_MCU_UPDI`)。
   - `schematic.png` 直接視覚確認: ショットキーカソードバーが下側 (`Pin 1`, `CH342_UPDI_TX`)、アノード三角形が上側 (`Pin 2`, `MCU_UPDI`) であり、`K=1→TXD0` / `A=2→MCU_UPDI` が回路図・ネットリスト・SOD-323 標準ピン番号（Pin 1 = Cathode Band = `-X`）すべてで一致。

---

### P2-02：絶対最大定格 ＆ ディレーティング — **`WARN`**（`AUD-04`）

#### (1) 部品別定格・ディレーティング再計算

| 部品 | パラメータ | 動作最悪値 | PDF 定格（絶対最大 / 推奨） | 余裕・判定 |
| :--- | :--- | :--- | :--- | :--- |
| **`U402`** (`CH342K`) | `VDD5` 電圧 | `4.50〜5.50 V`（USB 5V ±10%） | 推奨 `4.0〜5.5 V` / 絶最 `6.0 V` | 定常適合（`+0.5 V` 絶最余裕） |
| **`U402`** (`CH342K`) | `VIO` 電圧 | `3.234〜3.366 V`（3V3 ±2%） | 推奨 `1.7〜5.5 V` / 絶最 `6.0 V` | 十分余裕（`+2.63 V`） |
| **`U402`** (`CH342K`) | `V3` 外部負荷 | `0 mA`（`C403` のみ） | `ILDO <= 10 mA` | 100% 余裕 |
| **`U402`** (`CH342K`) | 消費電力 `P_D` | 最大 `5.5 V × 15 mA = 82.5 mW`（標準 `20 mW`） | ESSOP-10+EP（GND 放熱） | 自己発熱軽微（`< 5℃`） |
| **`U402`** (`CH342K`) | **周囲温度 `T_A`** | **Mode 1: `-40〜+85℃`（`VIO=3V3` 印加待機）**<br>Mode 3: `0〜+55℃`（最大目安 `-20〜+70℃`） | **動作 `T_A = -40〜+85℃`**<br>保存 `T_S = -55〜+125℃` | **`WARN` (`AUD-04`)**：Mode 1 `+85℃` にて**ディレーティング `0℃`**（下記詳述） |
| **`D402`** (`BAT54WS-7-F`) | 逆電圧 `V_R` | `3.366 V` | `V_RRM = V_R = 30 V` | 利用率 `11.2%`（8.9 倍余裕） |
| **`D402`** (`BAT54WS-7-F`) | 順電流 `I_F` | 最大 `0.156 mA` | `I_O = 100 mA` (`I_F = 200 mA`) | 利用率 `0.16%` |
| **`D402`** (`BAT54WS-7-F`) | 損失 `P_D` | `~0.05 mW` | `200 mW @ 25℃` → `104 mW @ 85℃` (`RθJA=625℃/W`) | `2000 倍` 余裕 |
| **`D402`** (`BAT54WS-7-F`) | 温度 `T_J, T_STG` | `-40〜+85℃` | `-65〜+150℃` | `+65℃` 余裕 |
| **`C402`** (`CL21B105KBFNNNE`) | 電圧・温度 | `5.5 V` / `-40〜+85℃` | `50 V` / X7R `-55〜+125℃` | 電圧利用率 `11%`・`+40℃` 余裕 |
| **`C403, C404`** (`CC0603KRX7R9BB104`) | 電圧・温度 | `3.366 V` / `-40〜+85℃` | `50 V` / X7R `-55〜+125℃` | 電圧利用率 `6.7%`・`+40℃` 余裕 |

#### (2) SerialUPDI ＆ Port 1 UART 論理レベル・`PA0` 駆動能力検証（一次 PDF 計算）
- **方向 A（`CH342K TXD0` → `D402` → `ATtiny1616 PA0`、LOW 駆動時）**:
  - プルアップ電流合計: 外部 `47 kΩ ±1%`（S09）`≤ 66 µA` ＋ `CH342K RXD0` 内蔵プルアップ `IPUP`（`VIO=3.3V`: typ `60 µA`, max `90 µA`）＝ 最大 **`156 µA` (`0.156 mA`)**。
  - `D402` 順方向電圧: `V_FM,max = 240 mV @ 0.1 mA` / `320 mV @ 1 mA`（`25℃`）、`-40℃` Fig. 1 にて `~350 mV @ 0.15 mA`。
  - `TXD0` `V_OL`: `≤ 0.40 V @ 8 mA`（実負荷 `0.156 mA` では `< 0.05 V`）。最悪値合算でも `MCU_UPDI` Low 電位 `≤ 0.40 + 0.32 = 0.72 V`（実効 `~0.25〜0.40 V`）であり、`ATtiny1616 PA0` `V_IL2,max = 0.3 × 3.234 V = 0.970 V` に対し **`+250 mV` 以上**、`CH342K RXD0` エコー受信 `V_IL,max = 0.90 V` に対し **`+180 mV` 以上**の雑音余裕を確保。
- **方向 B（`ATtiny1616 PA0` → `CH342K RXD0`、LOW 応答時）**:
  - `TXD0 = HIGH` のため `D402` 逆バイアス（逆リーク `I_R ≤ 2 µA @ 25V/25℃`, `3.3V/85℃` 推定 `≤ 5 µA`）。
  - `PA0` 総シンク電流: `66 µA (47 kΩ)` ＋ `90 µA (RXD0 IPUP max)` ＋ `5 µA (D402 I_R)` ＝ 最大 **`161 µA` (`0.161 mA`)** ＜ `ATtiny1616 PA0` 規定上限 **`0.25 mA` (`250 µA`)**（**`35.6%` 余裕**）。
  - `PA0` `V_OL2,max = 0.60 V` ＜ `CH342K RXD0` `V_IL,max = 0.90 V`（**`+300 mV` 余裕**）。
- **Port 1 UART（`TXD1→PB3`, `PB2→RXD1`）**:
  - `V_OH,CH342K ≥ 2.9 V > V_IH,MCU = 2.31 V`、`V_OL,CH342K ≤ 0.4 V < V_IL,MCU = 0.99 V`。
  - `V_OH,MCU ≥ 2.4 V > V_IH,CH342K = 1.9 V`、`V_OL,MCU ≤ 0.6 V < V_IL,CH342K = 0.9 V`。すべて適合。
- **12V HV-UPDI 厳禁確認**:
  - `CH342K` `VUART` 絶対最大定格は **`VIO + 0.5 V`（`~3.8 V`）**（PDF §6.1 p.5）。`U402.9 (RXD0)` が `MCU_UPDI` へ直結されているため、`12 V` HV-UPDI 印加は `U402` の即時破壊を招く。`PA0` の IDC 20P 非露出化・`FUSE.SYSCFG0.RSTPINCFG = 0x1` 固定・回路図注記 `NO 12V HV-UPDI` による禁止運用が必須。
- **`WARN`（`AUD-04`）**:
  - Mode 1（`-40〜+85℃` 理論仕様）では `VDD5 = 0V` であっても `VIO = 3V3` が連続印加されるため、`CH342K` には保存温度（`+125℃`）ではなく**動作周囲温度上限 `T_A,max = +85℃`（熱ディレーティング余裕 `0℃`）**が適用される。`VIO` 待機電流は `~2 µA typ` (`≤ 50 µA max @ 25℃`, `P_D < 0.2 mW`) で自己発熱ほぼゼロのため定格違反（`FAIL`）ではないが、`+85℃` 高温時の `VIO` リーク増大と連続曝露後の常温復帰を `spec.md §8.1` 恒温槽試験で必須実証すること。
- ***(NOTE — `USB-COM` 過電圧境界)***:
  - 上流 `U401` (`USBLC6-2SC6`, `V_RWM = 5 V`, `V_BR ≥ 6 V`, `V_C = 11–12 V @ 1–6 A 8/20 µs`) は IEC 61000-4-2 ESD 保護（±30 kV）用途であり、`C402 (1 µF)` との協調で ESD パルスは十分減衰されるが、`USB-POW` のような 12V 誤挿し保護は持たない。`USB-COM` への定常 `> 5.5 V` 印加は禁止（CC 5.1 kΩ×2 による 5V Sink 固定が前提）。

---

### P2-03：多モード ＆ 過渡・逆流解析 — **`WARN`**（`AUD-06`）

WCH `CH342` 手冊 Ver. 1E §5.1, §5.2, §5.4 に基づき、デュアル電源 `(VDD5, VIO)` の全 4 状態を検証した：

1. **Mode 1 / Mode 2（`VDD5 = 0 V`, `VIO = 3.3 V` — `USB-COM` 未接続・本体稼働）**:
   - PDF §5.2 p.3–4 に「`V3` と `VDD5` が `0 V` であっても `VIO` から `VDD5`/`V3` へは逆流せず、I/O 無負荷・High/浮遊時の `VIO` 電流は `2 µA typ`（`ISLP ≤ 50 µA max`）」と明記。
   - **深睡眠時の FW 注意**: MCU 側が `PB2 (MCU_USB_TX)` を Low 固定すると、`U402.6 (RXD1)` の内蔵プルアップ（`IPUP = 15〜90 µA @ 3.3V`）へ常時電流が流出する。深睡眠時は `PB2` を High または入力無効化すること。
2. **Mode 3 先挿し（`VDD5 = 5.0 V`, `VIO = 0 V` — `USB-COM` 単独先挿し・本体無通電）**:
   - PDF §5.4 p.5 に「`V3 < VRV3` または `VIO < VRVIO`（`0.8〜1.15 V`）時、自動ハードウェアリセット」と明記。`VIO = 0 V` により I/O レベルシフタ側電源が遮断され、無通電 MCU (`3V3`) への信号線経由回り込みを防止。なお、この状態ではリセット保持されるため PC からの USB 列挙は本体 5V 給電（`3V3` 立上り後 `TRSTD = 9〜25 ms`）まで開始されない。
3. **Mode 3 通常稼働（`VDD5 = 5.0 V`, `VIO = 3.3 V`）**:
   - `CH342K` コア電流（`4〜15 mA`）はすべて PC 側 `USB_COM_VBUS` から自給され、本体 `VBUS_PROT`/`3V3` への負荷ステップは `0 mA`。
4. **`WARN`（`AUD-06` — Bring-Up 実測必須項目）**:
   - WCH データシートには `VDD5 = 0 V, VIO = 3.3 V`（コア非通電・リセット状態）における `TXD0` / `TXD1` の厳密な出力インピーダンス／電位仕様表および活線挿抜過渡時のグリッチ挙動が明記されていない。仮に `TXD0` が一瞬でも Low を引くと `D402` 経由で `PA0 (MCU_UPDI)` が Low へ引かれ不要電流（`~70 µA`）や誤 UPDI クロック要求が生じるリスクがある。初号機 Bring-Up にて以下 3 点をオシロスコープ実測必須とする（`spec.md §4.3 / §8.4` 連動）：
     1. Mode 1/2（`VDD5 = 0V, VIO = 3V3`）での `TXD0` / `TXD1` / `PA0` / `PB3` 実電位および `VIO` 待機電流
     2. `USB-COM` 単独先挿し（`VDD5 = 5V, 3V3 = 0V`）時の `3V3`・`PA0`・`PB2`・`PB3` 非回り込み（`≈ 0 V` / `0 µA`）
     3. PC（Win/Linux/macOS）および Android OTG 活線挿抜時の過渡波形・誤リセット有無・安定列挙

---

### P2-04：受動部品・意図的 N.C. 妥当性 — **`PASS`**

1. **MLCC 実効容量・DC バイアス・実厚（3D モデル差）**:
   - **`C402`**（Samsung `CL21B105KBFNNNE`, `C28323`, `0805 1 µF ±10% 50V X7R`）: `5 V` 印加時の DC バイアス低下は `< 10%`（実効 `~0.9 µF`、WCH 推奨 `C1 = 1 µF` 適合）。PDF p.4/5/27 の厚さコード `F` は公称 `1.25 ± 0.10 mm`（**最大 `1.35 mm`**）。EasyEDA 3D モデル `C0805_L2.0-W1.3-H1.3`（`1.30 mm`）との差は `+0.05 mm` で機構上問題なし。
   - **`C403` / `C404`**（YAGEO `CC0603KRX7R9BB104`, `C14663`, `0603 100 nF ±10% 50V X7R`）: `3.3 V` 印加時の DC バイアス低下は `< 5%`（実効 `~95 nF`、WCH 推奨 `C2 = 0.1 µF` および Fig 7.4 `VIO = 0.1 µF` 適合）。PDF p.3/5 Table 3 の寸法コード `DA` は `1.6×0.8×0.8 ± 0.1 mm`（**最大厚 `0.90 mm`**）。EasyEDA 3D モデル `C0603_L1.6-W0.8-H0.8`（`0.80 mm`）と公称一致。
2. **意図的 N.C. ピン**:
   - `sheet.json` `intentional_nc: []`（0 ピン）。`U402` 全 11 ピンおよび受動部品全 8 ピンの計 19 ピンすべてが有効ネットへ結線されており、根拠なき N.C. や浮遊ピンは 0。
3. **単独 SCH DRC（`drc.json`）解析**:
   - Error: **`0`**、Floating Pin: **`0`**、Warning: **`4`**（すべて `SHOWDANDLING`: `$1N7, $1N8, $1N13, $1N14`、`strictPass: false`）。
   - `sheet.json` 全 24 本のワイヤを幾何グラフ解析した結果、斜め線 `0`・ゼロ長線 `0`・未分割 T 字 `0`・未接続線端 `0` を確認。上記 4 件の `SHOWDANDLING` は、単独ページ描画ゆえ他頁（`S03`/`S04`/`S09`）へ接続する「1 部品ピン＋1 NetPort」ネット 4 本（`USB_COM_DP`, `USB_COM_DN`, `MCU_USB_TX`, `MCU_USB_RX`）に対する EasyEDA Pro 単独 DRC の構造的警告であり、回路欠陥ではない（Phase 3 全頁統合で `0` 件・`strictPass = true` となることを要確認）。

---

### P2-05：Reducer Pad (`NT*`) 適合性 — **`PASS`**（配置対象外を確認）

- `architecture_contract.md §2–3` の通り、S02 は `POWER_2A` 大電流幹線（`USB_POW_VBUS` / `VBUS_EFUSE` / `VBUS_PROT`）を一切含まず、`USB_COM_VBUS`（`≤ 15 mA`）および `3V3`（`≤ 10 mA`）のみのため、`NT*` 配置数 `0` は仕様適合。
- `bom.csv` 内の `NT*` 混入は **`0` 件**。

---

### P2-06：BOM・ネットリスト・視覚品質 — **`PASS`**

1. **ネットリスト突合（`netlist_verify.json` × `netlist.json` × `sheet.json`）**:
   - `netlist_verify.json`: `ok: true`, `errors: []`, `expectedNetCount: 10`, `actualNetCount: 10`。
   - 独立 Python スクリプトで `netlist.json` と `sheet.json` を全量再突合し、全 10 ネット・全 19 ピンの **100% 一致** を確認。
2. **BOM 突合（`bom.csv` × `sheet.json` × `netlist.json`）**:
   - 全 5 部品（4 ユニーク LCSC 品番：`C2826608` ×1, `C28323` ×1, `C14663` ×2, `C124205` ×1）について、Ref・数量・MPN・LCSC 番号・フットプリント・`Add into BOM = yes` が完全一致。
3. **作図規約 ＆ `schematic.png` 直接視覚監査**:
   - `placed_pins.json` / `sheet.json` 全 6 アサーション `True`、全座標 5/10 グリッド適合、全要素 `Y >= 315 >= 225`（A4 表題欄回避）。
   - `schematic.png` 目視確認: 全ネイティブ属性（定数・耐圧・温度範囲・LCSC 番号・Basic/Extended 区分）の視認性良好、文字重なり `0` 件、`D402` ショットキー極性記号明瞭、重要注記（`NO series resistors on UD+/UD-`、`NO 12V HV-UPDI` 等）すべて判読良好、DRC マーカー残存なしのクリーン出力。
   - *(参考所見)*: `parts.sqlite` 内の `C2826608` `notes` 欄に旧設計（3.3V 単一電源・`AO3401A` 遮断）の旧メモが残存しているが、S02 実成果物には一切影響なし。

---

### P2-07：下流地雷の明示抽出 — **`PASS`**

原本メーカー PDF および回路解析から抽出した下流工程（Phase 3〜5B / PCBA / FW / Bring-Up）への必達事項を §4 に集約した。

---

## 3. 総合判定 ＆ ゲート通過可否

- **総合判定**: **`PASS WITH NOTES`**
- **項目別集計**: **`FAIL: 0` / `WARN: 2` / `PASS: 5`**（全 7 カテゴリ検証完了）
  - 残存 `WARN` 2 件はいずれも `spec.md` v0.7 既知・計画済の実証管理項目（**`AUD-04`**: Mode 1 `+85℃` での `CH342K VIO` 熱ディレーティング `0℃` 恒温槽実証、**`AUD-06`**: `CH342K` デュアル電源未接続ピン電位・先挿し非回り込み・OTG 活線挿抜の Bring-Up 実測）であり、回路図・定数・ネットリスト・BOM の設計欠陥は `0` 件である。
- **ゲート通過可否**: **`CLEARED`**（`FAIL = 0` のため PBP v3.0 Gate 1 通過可。人間マネージャーによる `WARN` 2 件の認知をもって `S02_USB_CH342K` 凍結可能）

---

## 4. 下流への申し送り事項

### Phase 3（統合・ルール注入）
1. **統合 SCH DRC 収束確認**: S02 単独 DRC で検出されたクロスページ NetPort 由来の `SHOWDANDLING` 警告 4 件（`USB_COM_DP`, `USB_COM_DN`, `MCU_USB_TX`, `MCU_USB_RX`）が、全 14 頁統合ビルドで **`0` 件（`strictPass = true`）** へ解消されることを必須確認すること。
2. **NetClass 割当**: `USB_COM_DP` / `USB_COM_DN` は `USB_DIFF_FS`（差動ペア `90 Ω`・直列抵抗なし・最小ビア穴径 `>= 0.30 mm`）、`MCU_UPDI` は短尺・低寄生容量配線として扱うこと。

### Phase 4〜5A（PCB 配置・実配線）
3. **`UD+` / `UD-` 差動配線（WCH Ver. 1E §3, §4, §7.1）**: 直列抵抗を絶対に挿入せず、`U401` (`USBLC6-2SC6`) から `U402.1/2` へ最短・平行等長配線し、直下および両側に連続 GND リファレンスを配置すること。
4. **デカップリング最短ループ（WCH Ver. 1E §7.1）**: `C402`（`U402.4 VDD5`）、**特に `C403`（`U402.10 V3` 内蔵 LDO 出力）**、`C404`（`U402.7 VIO`）を該当ピン直近へ配置し、最短経路で GND ベタへ落とすこと。
5. **`U402` EP（Pin 11 / `0#`）の GND 接続 ＆ ビア規定**: EP（`3.20 × 2.30 mm`）を GND 接続し、サーマル/GND ビアを配置する場合は穴径 `>= 0.30 mm`・Bottom 100% テンティングを厳守すること（リードパッドとの離隔 `0.741 mm`）。
6. **0805 MLCC (`C402`) 基板たわみクラック防止（Samsung PDF p.76–79）**: V カット辺・M3 ねじ座面近傍の曲げ応力集中帯を避け、近接する場合は長辺を分割線と平行に配置すること。
7. **`MCU_UPDI` の隔離・短尺化**: `U402.9`/`D402.2` → `U301.19 (PA0)` は最短配線とし、IDC 20P 側へ一切引き回さないこと（ノイズ結合・寄生容量増大の防止）。

### Phase 5B / PCBA 製造
8. **`D402` (`BAT54WS-7-F`, `SOD-323_L1.8-W1.3-LS2.5-RD`) 極性・CPL 回転確認**: カソードバンド（Pin 1、マーキング `L9` / `L̄9`）が `U402.8 (TXD0)` 側へ接続されることをシルク表示および JLCPCB 3D PCBA プレビューで二重目視確認すること。
9. **実装プロセス・MSL**: `BAT54WS-7-F`・`CC0603KRX7R9BB104` は MSL Level 1。MLCC リフローピーク `260℃` 厳守・洗浄時熱衝撃 `ΔT < 100℃`（Samsung PDF p.78–79）。`CH342K` は PDF に MSL 未記載のため JLCPCB 標準管理に従うこと。

### ファームウェア・Bring-Up・運用（`spec.md §8` 連動）
10. **`12V HV-UPDI` 絶対禁止**: `FUSE.SYSCFG0.RSTPINCFG = 0x1` を維持し、外部 12V HV プログラマを絶対に印加しないこと（`U402.9` `VUART` 絶対最大 `VIO + 0.5 V` 超過で即時破壊）。
11. **SerialUPDI ボーレート推奨**: `PA0` 弱プルアップ（`47 kΩ`）＋バス総容量（`~23 pF`、`D402 ≤ 10 pF` 含む）による立上り時定数 `τ ≈ 0.6–1.4 µs` のため、SerialUPDI 通信速度は **`115200 〜 230400 bps`** を推奨する（`>= 460800 bps` 使用時は波形確認必須）。
12. **Mode 1 深睡眠時の `PB2` 状態管理**: `U402.6 (RXD1)` 内蔵プルアップ（`15–90 µA`）からのリーク電流を防ぐため、深睡眠中は `PB2 (MCU_USB_TX)` を High 出力または入力（プルアップ/無効）に維持すること。
13. **`AUD-04` ＆ `AUD-06` 実機実証（必須）**:
    - **`AUD-04`**: Mode 1 `+85℃` 連続恒温槽試験にて `CH342K VIO` 待機リークおよび常温復帰後の UPDI/UART 2 ポート正常動作を実証すること。
    - **`AUD-06`**: 初号機 Bring-Up にて Mode 1/2 未接続時の `TXD0/TXD1/PA0/PB3` 電位、`USB-COM` 単独先挿し時の `3V3` 非回り込み、および PC / Android OTG 活線挿抜過渡波形をオシロスコープ実測すること。
14. **運用仕様注記**: `USB-COM` のみ接続（本体未給電、`VIO = 0 V`）時は `CH342K` がハードウェアリセット状態となるため、PC 認識は本体 5V 給電後に開始される。また `USB-COM` ポートへ `5.5 V` 超の電圧を印加しないこと。

---

## 5. 独立監査サインオフ宣言（Explicit Sign-Off Statement）

本独立 Read-Only 監査 AI は、設計 AI の主張・要約に一切依存せず、`S02_USB_CH342K` の実ディスク上の生ファイル一式（`sheet.json` SHA-256: `1cc2033025be5b495569560ee8feacae4840938a881d00938918765d2e25b03b`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`placed_pins.json`、`schematic.png`）および全実装部品の原本メーカー PDF を自ら直接読取・再計算した結果に基づき、以下を宣言する。

- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`）
- **Gate 1 通過可否**: **`CLEARED`**
- **条件**: 残存 `WARN` 2 件（`AUD-04`: Mode 1 `+85℃` 恒温槽実証、`AUD-06`: デュアル電源未接続電位・OTG 活線挿抜 Bring-Up 実測）を下流実証計画（`spec.md §8`）へ引き継ぐこと。
