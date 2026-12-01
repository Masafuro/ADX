<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S01: スマート eFuse 保護回路 — `TPS259470ARPWR`

- **Page ID**: `S01` (`S01_EFUSE_TPS259470`)
- **親部品（3M Parent）**: `U101` — TI **`TPS259470ARPWR`** (`C3662799`, QFN-10 `2×2 mm`, 10/10 pins)
- **付随 2 端子部品**: 9 点（計 10 点・9 品番）
- **ステータス**: **`Frozen`（Rev 2 再凍結済：2026-12-01 08:48 JST / 承認者：`masafuro` / Class-A 改名：`USB_VBUS → USB_POW_VBUS`）** — 承認書: [approval.md](approval.md)（SCH DRC `strictPass = true`・ネットリスト 8/8 一致・独立 PDF 監査 `PASS WITH NOTES` 継承）

![S01_EFUSE_TPS259470 Schematic](schematic.png)

---

## 1. 全体に対する位置づけ

本ページは、`ADX CORE-U (rev6)` の主電源経路における **「入口保護・過電圧遮断・過電流制限・真逆流阻止」** を一手に担う関所ブロックである。

```text
[上流ページ: USB-POW 6P + SMF12A TVS]
        │  USB_POW_VBUS (IN)
        ▼
┌──────────────────────────────────────────┐
│  S01: TPS259470ARPWR (本ページ)           │
│  ・UVLO (<=4.16V) / OVLO (~5.90V)         │
│  ・電流制限 (~2.78A) / ソフトスタート (~5.5ms) │
│  ・真の逆流阻止 (Mode 1 外部受電保護)      │
│  ・異常通知 (AUXOFF || FLT# Wired-OR)     │
└───────┬──────────────────────────┬───────┘
        │ VBUS_EFUSE (OUT)         │ EFUSE_FLT_N (OUT)
        ▼                          ▼
[下流: 10mΩ シャント/計測 → VBUS_PROT]  [外部ページ: LED_SYS 赤(障害表示)]
```

### 3 Mode 運用における振る舞い
- **Mode 1（Full embedded mode：`USB-POW` 非接続・IDC 20P 外部受電）**：
  - 下流 `VBUS_EFUSE` に `4.5〜5.5 V` が印加され、上流 `USB_POW_VBUS` は `0 V` となる。
  - `U101` 内蔵のバック・トゥ・バック FET による**真の逆流阻止（True Reverse Current Blocking）**により、外部受電が `USB-POW` コネクタへ逆流するのを完全に遮断する（オフ時漏れ `4.86 µA` typ は入力分圧抵抗 `31.4 kΩ` 相当で GND へ逃がされ、`USB_POW_VBUS < 0.31 V` に抑え込まれる）。
- **Mode 2 / Mode 3（`USB-POW` 給電・最大 `2.0 A` 連続）**：
  - `4.5〜5.5 V` の正規入力を低損失（`RON = 28.3 mΩ` typ、最大 `45 mΩ`）で通過させ、起動時の突入電流をソフトスタート（`~5.5 ms`）で抑える。
  - 規格外の高電圧誤挿し（例：12 V DC）には `OVLO` が約 `1.2 µs` で即座に遮断し、後段の `VBUS_PROT` / 拡張 CARD / MCU を守る。

---

## 2. MCU・他ページとの相互作用 ＆ インターフェース契約

### 2-1. ページ境界 NetPort（他ページとの接続契約）

| NetPort | 方向 | 接続先ページ（想定） | 電気的契約・期待動作 |
| :--- | :-: | :--- | :--- |
| **`USB_POW_VBUS`** | `IN` | 上流 `USB-POW 6P` ページ | 通常 `4.5〜5.5 V` / 最大 `2.0 A` 連続。上流に単方向 `SMF12A` TVS（`VRWM=12 V`, `VC_max=19.9 V`）と `≥ 1 µF`（`4.7 µF`）バルク容量を近接配置すること（USB-IF 準拠 `≤ 10 µF`）。 |
| **`VBUS_EFUSE`** | `OUT` | 下流 `10 mΩ シャント / TP181A2-CR` ページ | 保護済 5 V 幹線出力（`2.0 A` 連続通電、`~2.78 A` 電流制限）。Mode 1 では下流側から最大 `5.5 V` が印加される（逆流阻止対象）。 |
| **`EFUSE_FLT_N`** | `OUT` | 外部 `LED_SYS`（赤・障害表示）ページ | アクティブ LOW のオープン・ドレイン異常信号（`AUXOFF || FLT#` Wired-OR）。`D102` により最大 `~5.7 V` 以下（`< 6.5 V` 絶対最大）へクランプ済み。**※下流ページへの必須制約は §5 を参照。** |

### 2-2. MCU（`ATtiny1616`）およびシステム全体との相互作用
- **MCU 非依存の自律保護（ハードウェア完結）**：
  - `EN/UVLO` は MCU GPIO に繋がない。MCU 起動前やファームウェア異常時でも、電源投入だけで安全に自動起動・自動遮断・自動リトライ（`tRST = 110 ms` typ）を行う設計としている。
- **障害表示のハードウェア直結**：
  - 12 V 誤挿し等で `VBUS_PROT` / `3V3` が遮断され MCU が完全に落ちている状態でも、`USB_POW_VBUS` 側から直接赤 LED を点灯させるため、`EFUSE_FLT_N` は MCU を介さず `LED_SYS` 回路へ直結する。
- **後段 LDO・MCU・拡張 CARD の起動安定化**：
  - `DVDT` コンデンサ（`2.2 nF`）による `~5.5 ms` のソフトスタートにより、下流のバルク容量（計 `10〜15 µF`）への充電突入電流を `~10–30 mA` に抑え、上流 USB 電源の瞬時ドロップを防ぐ。
- **Mode 1 時の MCU 動作保証**：
  - Mode 1 では IDC 20P 経由で外部受電して MCU が稼働するが、`U101` が逆流を完全に止めるため、未接続の `USB-POW` 端子に電圧が漏れ出ず、消費電力ロスも極小に保たれる。

---

## 3. 親部品 `U101`（`TPS259470ARPWR`）全 10 ピンの役割と設計根拠

`TPS259470A` バリアント（可変 OVLO・アクティブ電流制限・`AUXOFF`・`FLT#`・Auto-Retry 版）の全ピン仕様（TI `TPS25947` データシート `ZHCSL91B` 準拠）：

| Pin | ピン名 | 接続ネット | 期待される働き・設計定数と根拠 |
| :-: | :--- | :--- | :--- |
| **1** | `EN/UVLO` | `EFUSE_EN` | イネーブル兼低電圧ロックアウト設定。`R103 (47 kΩ)` / `R104 (20 kΩ)` で分圧し、立上り閾値 `4.02 V` typ（最大 **`4.160 V < 4.5 V`**）で正規 5 V 入力を確実に有効化。`19.9 V` サージ時も最大 **`6.024 V < 6.5 V` 絶対最大定格**に収める。 |
| **2** | `OVLO/OVCSEL` | `EFUSE_OVLO` | 過電圧遮断閾値設定。`R105 (47 kΩ)` / `R106 (12 kΩ)` で分圧し、立上り閾値 `5.90 V` typ（最小 **`5.720 V > 5.5 V`**・最大 `6.115 V`）。定常 `5.5 V` で誤遮断せず、12 V 誤挿し時は `1.2 µs` typ で高速遮断。`19.9 V` サージ時も最大 `4.112 V << 6.5 V`。 |
| **3** | `PG/AUXOFF` | `EFUSE_FLT_N` | **オープン・ドレイン出力（`0A` 版では `AUXOFF` 機能）**。**OVLO / UVLO / ソフトスタート中**に LOW を出力（TI Table 8-4）。Pin 4 `FLT#` 単体では OVLO 時に LOW にならないため、Pin 4 と Wired-OR 接続して過電圧異常も漏れなく赤 LED へ伝える。 |
| **4** | `FLT#/PGTH` | `EFUSE_FLT_N` | **オープン・ドレイン出力（`0A` 版では `FLT#` 機能）**。**過電流（OC）・サーマルシャットダウン（TSD）・ILM 異常・逆流阻止（RCB）**時に LOW を出力（TI Table 8-3）。Pin 3 と Wired-OR 接続。 |
| **5** | `IN` | `USB_POW_VBUS` | 主電源入力（定格 `2.7〜23 V`、絶対最大 `28 V`）。`C101 (100 nF 50 V)` を最至近へ配置して高周波インピーダンスを低減。HotRod QFN の主要放熱ピン。 |
| **6** | `OUT` | `VBUS_EFUSE` | 保護済主電源出力。`C103 (4.7 µF 50 V 1206 X7R)` を近接配置して負荷急変・遮断時の電圧変動を吸収。HotRod QFN の主要放熱ピン。 |
| **7** | `DVDT` | `EFUSE_DVDT` | 出力スルーレート（ソフトスタート）設定。`C106 (2.2 nF 50 V X7R)` により `SR ≈ 0.91 V/ms`（`0→5 V` 約 `5.5 ms` typ）。動作中 `VIN + 5 V` 付近まで昇圧されるため `50 V` 定格品を選定。 |
| **8** | `GND` | `GND` | デバイス基準グラウンド。すべての設定抵抗・コンデンサ・ツェナーの基準点。 |
| **9** | `ILM` | `EFUSE_ILM` | 電流制限値設定。`R107 (1.2 kΩ 1%)` により `ILIM = 3334 / 1200 =` **`2.78 A` typ**（最悪下限 `2.45 A > 2.0 A` 連続負荷、高速トリップ `~5.58 A` typ）。`85℃ / 2.0 A` 連続時の発熱は `0.18 W`（`TJ ≤ 98.4℃ < 105℃` 20℃ ディレーティング基準達成）。 |
| **10** | `ITIMER` | **N.C. (`×`)** | 過電流ブランキング時間設定。TI Table 6-1 に従い**意図的に開放（ネイティブ N.C. フラグ付与）**とし、最速の過電流応答（`tLIM = 400 µs` typ）とする。 |

---

## 4. ページ内パーツ一覧と役割（全 10 点・9 品番）

| Ref | Qty | 型番 (MPN) | LCSC | 区分 | 本ページでの役割 | 温度 / 耐圧 | 100pc 単価目安 | リンク |
| :--- | :-: | :--- | :---: | :-: | :--- | :--- | :-: | :--- |
| **`U101`** | 1 | `TPS259470ARPWR` | `C3662799` | Ext | **[親]** スマート eFuse（OVLO/UVLO/電流制限/真逆流阻止） | `-40〜+125℃` / `28V` | `\$0.8793` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C3662799) · [PDF](../../../CORE-U/parts_db/datasheets/C3662799_TPS259470ARPWR.pdf) |
| `C101` | 1 | `CC0603KRX7R9BB104` | `C14663` | Basic | `IN` 局所高周波バイパス（`100 nF X7R` 0603） | `-55〜+125℃` / `50V` | `\$0.0048` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) · [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |
| `R103, R105` | 2 | `0603WAF4702T5E` | `C25819` | Basic | `EN/UVLO`・`OVLO` 上側分圧抵抗（`47 kΩ ±1%`） | `-55〜+155℃` / `75V` | `\$0.0036` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C25819) · [PDF](../../../CORE-U/parts_db/datasheets/C25819_0603WAF4702T5E.pdf) |
| `R104` | 1 | `0603WAF2002T5E` | `C4184` | Basic | `EN/UVLO` 下側分圧抵抗（`20 kΩ ±1%`） | `-55〜+155℃` / `75V` | `\$0.0018` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C4184) · [PDF](../../../CORE-U/parts_db/datasheets/C4184_0603WAF2002T5E.pdf) |
| `R106` | 1 | `0603WAF1202T5E` | `C22790` | Basic | `OVLO` 下側分圧抵抗（`12 kΩ ±1%`） | `-55〜+155℃` / `75V` | `\$0.0016` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C22790) · [PDF](../../../CORE-U/parts_db/datasheets/C22790_0603WAF1202T5E.pdf) |
| `D102` | 1 | `MMSZ5231BT1G` | `C66198` | Ext | `EFUSE_FLT_N` 過電圧クランプ（`5.1 V` 500 mW ツェナー、`< 6.5 V` 保護） | `-55〜+150℃` / `5.1V` | `\$0.0360` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C66198) · [PDF](../../../CORE-U/parts_db/datasheets/C66198_MMSZ5231BT1G.pdf) |
| `R107` | 1 | `0603WAF1201T5E` | `C22765` | Basic | `ILM` 電流制限設定抵抗（`1.2 kΩ ±1%` → `~2.78 A`） | `-55〜+155℃` / `75V` | `\$0.0034` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C22765) · [PDF](../../../CORE-U/parts_db/datasheets/C22765_0603WAF1201T5E.pdf) |
| `C106` | 1 | `0603B222K500NT` | `C1604` | Basic | `DVDT` ソフトスタート容量（`2.2 nF 50 V X7R`） | `-55〜+125℃` / `50V` | `\$0.0109` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C1604) · [PDF](../../../CORE-U/parts_db/datasheets/C1604_0603B222K500NT.pdf) |
| `C103` | 1 | `1206B475K500NT` | `C29823` | Basic | `OUT` バルク容量（`4.7 µF 50 V X7R` 1206、DC バイアス低下小） | `-55〜+125℃` / `50V` | `\$0.0443` | [JLCPCB](https://jlcpcb.com/parts/componentSearch?searchTxt=C29823) · [PDF](../../../CORE-U/parts_db/datasheets/C29823_1206B475K500NT.pdf) |

---

## 5. 他ページ・将来工程への申し送り事項（独立監査 [audit.md](audit.md) より）

1. **【重要・外部 LED ページ向け】`AUXOFF` (Pin 3) の 12 V 連続シンク電流制限**：
   - 12 V 誤挿し（OVLO）時は `FLT#` が Hi-Z となり **`AUXOFF` 単独で LOW を引く**が、TI データシートに連続シンク電流の上限規定がない。外部 LED ページでは 12 V 印加時のシンク電流を **`≤ 2〜3 mA`** に抑えるか、小信号 MOSFET 経由で LED を駆動すること。
2. **【重要・外部 LED ページ向け】`D102` ソフトニー漏れ電流による微発光対策**：
   - `5.5 V / +85℃` の正常動作時に `5.1 V` ツェナーの微漏れで高効率赤 LED がゴースト発光する恐れがあるため、外部 LED ページで **赤 LED 並列に `10 kΩ` ブリード抵抗** を必ず設けること。また、`EFUSE_FLT_N` を LED の `Vf` 降下なしに裸で `5.5 V` へプルアップしないこと（推奨上限 `5.0 V`）。
3. **【上流ページ向け】`USB_POW_VBUS` 側の TVS ＆ バルク容量**：
   - 上流 `USB-POW` ページに単方向 `SMF12A` TVS（負電圧保護も兼用）および `≥ 1 µF`（`4.7 µF`）バルク容量を近接配置し、`19.9 V` クランプ時のオーバーシュートが `21.4 V` を超えないようにすること。
4. **【運用仕様】起動時の一瞬点灯と OVLO ヒステリシス**：
   - 電源投入のソフトスタート中（`~5.5 ms`）は `AUXOFF` が LOW になるため赤 LED が一瞬光る（正常動作）。
   - `5.4〜5.5 V` 高め電源で瞬間スパイクにより OVLO が作動した場合、復帰閾値 `5.20〜5.36 V` を下回るまで遮断を維持する（電源再投入で復帰）。
5. **【将来 PCB 向け】配置・熱設計メモ**：
   - `ILM`（`U101.9` ↔ `R107`）は最短配線とし寄生容量 **`< 50 pF`** を厳守。
   - Pin 5 (`IN`)・Pin 6 (`OUT`) に広めの銅箔＋サーマルビアで放熱経路を確保。

---

## 6. 本フォルダ内の関連成果物

- シート定義（SSOT）: [sheet.json](sheet.json)
- 回路図 PNG: [schematic.png](schematic.png)
- EasyEDA 出力 BOM: [bom.csv](bom.csv)
- SCH DRC レポート（`strictPass = true`）: [drc.json](drc.json)
- ネットリスト ＆ SSOT 突合結果: [netlist.json](netlist.json) / [netlist_verify.json](netlist_verify.json)
- 実測ピン座標: [placed_pins.json](placed_pins.json)
- 独立 PDF 監査レポート: [audit.md](audit.md)
- 人間マネージャー承認書（凍結証跡）: [approval.md](approval.md)
