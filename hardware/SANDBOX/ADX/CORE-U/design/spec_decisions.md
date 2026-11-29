<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# CORE-U (rev6) SANDBOX 確定設計判断 ＆ 5 マッス構成書（Milestone 3-1）

- **確定日**: 2026-11-29（サポーター承認済み）
- **親仕様書**: [CORE-U rev6 技術仕様書](../../../../CORE-U/rev6/spec.md)（v0.6） / [USB-POW 過電圧検討メモ](../../../../CORE-U/rev6/usb_pow_overvoltage_study.md)
- **準拠規格**: [8858 Form Factor](../../../../../docs/ja/8858_formfactor.md) / [`ADX-BUS-SPEC-v5.0`](../../../../../docs/spec/ADX_PINOUT.md)

---

## 1. 残課題 5 点の確定事項（凍結）

| # | 項目 | 確定仕様 | 設計上の必須チェック事項 |
| :-: | :--- | :--- | :--- |
| **1** | **上流 TVS / `FLT` 保護 / 下流 TVS** | ・上流 `USB_VBUS`：**単方向 `SMF12A`**（$V_{RWM}=12\text{V}$, $V_C=19.9\text{V} < 23\text{V}$, `1µA` 低リーク, `-55~+150℃`）<br>・`TPS259470 FLT`：絶対最大 `6.5V` を超えない保護（`5.1V` ツェナーまたは分圧／バッファ）を原本データシートから確定<br>・下流 `VBUS_PROT`：**同一型番 `SMF12A` を 1 個追加** | 上流 `USB_VBUS` 側 MLCC は **`25V` X7R 必須**。12V 誤挿し時も赤 LED 経路・`FLT` 保護素子が定格電力内で安全動作すること |
| **2** | **`LED_MCU` (`HVRTB-3433EPX` #2) の発光色** | **アンバー（R + G 並列、2 抵抗個別調整）** | `HVRTB-3433EPX` 原本データシートから `4.5V / -40℃` 低温時 $V_f$ 上昇と `5.5V / +85℃` 上限の両端で電流・電力を検証 |
| **3** | **§6.4 省電力任意オプション** | ・① `VBUS_VSENSE` 分圧：**標準 `10kΩ + 10kΩ` を維持**（高温精度・ノイズ耐性優先）<br>・② `LED_SYS` 緑の省電力オフ：**`0805 0Ω` 脱着式抵抗ブリッジ（`JP_PWR_LED`）を採用**（基板端寄りの作業しやすい位置に配置） | `0Ω` 取り外し／工場 DNP 時に緑 LED を安全停止でき、再ブリッジ時も直列制限抵抗が残るため LED 焼損リスクゼロ |
| **4** | **5 マッス ＝ 5 ページ・番台構成** | **1 ページ ＝ 1 マッス**、百の位をページ番号と揃えた番台制を採用（§2 参照） | ページ跨ぎはすべて `IN` / `OUT` / `BI` NetPort または Power/GND NetFlag で接続 |
| **5** | **未選定パーツの確定方法** | `3-2` 冒頭で JLCPCB PCBA 実在庫・温度定格・原本 PDF を実測選定し、`Our Basic Parts DB`（SQLite）へ全点入棚後、`3-3` の YAML レビューで人間承認 | 特に Type-C 6P / 16P（THT シェル固定＋LCP 高耐熱）は原本図面 PDF でシェル足・基板端オフセットを確認 |

---

## 2. 5 マッス ＝ 5 ページ ＆ 番台構成（Schematic 開発規則準拠）

| Page | ページ名 | 番台 | 中核部品（＋サブ中核） | 責務（機能範囲） |
| :-: | :--- | :---: | :--- | :--- |
| **1** | `P1_Power_Protect` | `100` 番台 | `U101` (`TPS259470ARPWR` `C3662799`), `U102` (`TPS70933DBVR` `C89347`), `J101` (`HH 6P TYPE-C` `C52711237`), `D101/D103` (`SMF12A` `C178259`), `D102` (`MMSZ5231BT1G` `C66198`) | 上流 `USB_VBUS` 保護 → eFuse（逆流阻止・OVLO `5.90V` typ・ILIM `~2.78A`・`FLT` 5.1V クランプ）→ `VBUS_EFUSE` 出力、下流 `VBUS_PROT` TVS ＆ 高耐圧 `3V3` LDO |
| **2** | `P2_Sense_Analog` | `200` 番台 | `U201` (`TP181A2-CR` `C2902350`), `R201` (`HoJLR1206-1W-10mR-1%` `C2903499`) | `VBUS_EFUSE` → シャント → `VBUS_PROT`（ケルビン 4 線計測 → `VBUS_ISENSE`）、および `VBUS_PROT` 1/2 分圧（→ `VBUS_VSENSE`） |
| **3** | `P3_MCU_Bus` | `300` 番台 | `U301` (`ATtiny1616-MNR` `C507118`), `CN301` (`C9039` 20P Eject Header) | メイン MCU・全 20 ピン配分・`ADX-BUS-SPEC-v5.0` 拡張バス接続・`PA0`/`PB3`/`PB4`/`PB5` 保護＆バイアス抵抗 |
| **4** | `P4_USB_Debug` | `400` 番台 | `U402` (`CH342K` `C2826608`), `U403` (`74HC4066D,653` `C5628`), `U401` (`USBLC6-2SC6` `C2827654`), `J401` (`UC09-0B16F00P11` `C36936538`), `Q402` (`AO3401A`), `Q401/Q403` (`AO3400A`) | `USB-COM` 接続検知（47k/100k 約 34µA）・`3V3_USB` パワーゲート遮断・Dual CDC (SerialUPDI + UART)・Mode 1/2 完全 Hi-Z 隔離 |
| **5** | `P5_LED_UI` | `500` 番台 | `LED501` (`LED_SYS`), `LED502` (`LED_MCU`)（`HVRTB-3433EPX` `C5246356` ×2）, `Q501/Q502` (`AO3400A` `C20917`) | ハード監視 3 色灯（緑＋`0805 0Ω` `R501`・青 `USB_COM_EN`・赤上流 `USB_VBUS`+`FLT`）＆ MCU PWM アンバー灯（`PB4`） |

---

## 3. ページ間インターフェース一覧（NetPort / NetFlag 契約）

| ネット名 | 種別 | 出力元（OUT / 供給） | 入力先（IN / 受給） | 備考 |
| :--- | :---: | :--- | :--- | :--- |
| `GND` | Ground Flag | 全ページ共通 | 全ページ共通 | 基準電位 |
| `3V3` | Power Flag | `P1` (`TPS70933` OUT) | `P2`, `P3`, `P4` | 内部ロジック・アナログ基準電源 |
| `VBUS_PROT` | Power Flag | `P2`（シャント出力）⇄ `P3` (`CN301` Pins 17-20) | `P1` (`LDO` IN / `D103`), `P2` (`VSENSE`), `P5` (`LED_SYS` G/B, `LED_MCU`) | 双方向 4.5〜5.5V システム幹線 |
| `USB_VBUS` | `OUT` → `IN` | `P1` (`USB-POW` 上流・TVS 後) | `P5` (`LED_SYS` 赤 LED アノード側) | eFuse 遮断中も赤異常灯を点灯させる上流 5V |
| `VBUS_EFUSE` | `OUT` → `IN` | `P1` (`TPS259470` OUT) | `P2` (`R201` シャント入口) | eFuse 出力 → シャント直結幹線（2A 太幅） |
| `EFUSE_FLT_N` | `OUT` → `IN` | `P1` (`TPS259470` `FLT` 保護後) | `P5` (`LED_SYS` 赤 LED 駆動) | Active-LOW 異常信号（≤6.5V 保護済み） |
| `VBUS_ISENSE` | `OUT` → `IN` | `P2` (`TP181A2-CR` OUT) | `P3` (`ATtiny1616 PA7`) | 1.00 V/A 電流計測信号 |
| `VBUS_VSENSE` | `OUT` → `IN` | `P2` (10k/10k 分圧＋0.1µF) | `P3` (`ATtiny1616 PA5`) | 0.50 V/V 幹線電圧計測信号 |
| `MCU_UPDI` | `BI` ⇄ `BI` | `P4` (`74HC4066D` ch1) | `P3` (`ATtiny1616 PA0`, 47k PU) | オンボード専用 SerialUPDI（IDC 非露出） |
| `MCU_USB_TX` | `OUT` → `IN` | `P3` (`ATtiny1616 PB2`) | `P4` (`74HC4066D` ch2 → `CH342K` RXD1) | `USART0 Def TxD` / SoftwareSerial TX |
| `MCU_USB_RX` | `OUT` → `IN` | `P4` (`74HC4066D` ch3 ← `CH342K` TXD1) | `P3` (`ATtiny1616 PB3`, 100k PU) | `USART0 Def RxD` / SoftwareSerial RX |
| `USB_COM_EN` | `OUT` → `IN` | `P4` (`Q403` ドレイン・3V3 PU) | `P3` (`10kΩ` 経由 → `PB5`), `P5` (`LED_SYS` 青 `Q501`) | Mode 3 検知（Active-HIGH、無通電時回り込み 0） |
| `MCU_LED_PWM` | `OUT` → `IN` | `P3` (`ATtiny1616 PB4`, 100k PD) | `P5` (`LED_MCU` 駆動 `Q502`) | `TCA0 WO1*` ハード PWM ステータス灯 |

---

## 4. Milestone 3-2 原本データシート検証による型番確定・アップグレード記録

1. **アナログスイッチ格上げ (`SN74LV4066APWR` → Nexperia `74HC4066D,653` [`C5628`])**：TI 原本 PDF にて `SN74LV4066APWR` の定格上限が `+85℃` と判明（Mode 1 要件 `+105℃` 未達）。`-40〜+125℃`・`125℃` 時リーク `≤ ±1.0 µA`・在庫 `64k` の `74HC4066D,653`（SO-14）へ切替。未使用 ch4（ピン 10/11/12）は GND 固定。
2. **USB Type-C 原本図面検証 (`C52711237` / `C36936538`)**：`C709357` (`KH-TYPE-C-16P`) は JLCPCB Web 表 `-40℃` に対し原本 PDF が `-30℃〜+85℃` だったため却下。`USB-POW` に `HH 6P TYPE-C (Y026X)` (`C52711237`)、`USB-COM` に `UC09-0B16F00P11` (`C36936538`) を選定（ともに原本 PDF にて LCP UL94 V-0・4 本 THT シェル足・`-40〜+85℃` 確認済み）。
3. **N-MOS 格上げ (`2N7002` → `AO3400A` [`C20917` Basic])**：`2N7002` は $V_{GS(th)}$ 最大 `2.5V` で 3.3V / `-40℃` 低温時の余裕が薄いため、Basic 品・`-55〜+150℃`・$V_{GS}=2.5\text{V}$ 保証の `AO3400A` へ統一。
4. **`TPS259470ARPWR` (`C3662799`) 6.5V 絶対最大保護 ＆ `4-1` 独立データシート監査反映**：
   - **`AUXOFF (3)` || `FLT# (4)` Wired-OR 接続（重要バグ修正）**：TI 原本 PDF (`ZHCSL91B` p.22 Fig 8-1 / p.36 Table 8-3 / p.37 Table 8-4) にて、OVLO/UVLO 時は `FLT#` ではなく **`AUXOFF` のみが LOW 出力**と判明。両オープンドレインを `EFUSE_FLT_N` へ Wired-OR することで、OVLO (`5.90V〜12V`)・UVLO・過電流・過熱・逆流の**全異常で赤 LED を確実点灯**させ、12V 誤挿し時も `V_FLT`/`V_AUXOFF ≈ 0V` を保証。
   - **`EN/UVLO (1)` マージン強化 (`47k / 20k` [`C25819`/`C4184` Basic])**：`V_UVLO(R)` 最悪 `4.16V < 4.50V`、`19.9V` TVS クランプ時も最悪 `6.02V < 6.5V`（`+0.48V` 余裕）。
   - **`OVLO (2)` (`47k / 12k`)**：公称 `5.90V` 遮断（最悪 `5.72〜6.11V` で `5.5V` 非誤遮断、ヒステリシス復帰 `5.20〜5.58V` は下流 CARD 保護優先として許容）。
   - **`DVDT (7)` ソフトスタート (`C106 = 2.2nF 50V X7R` [`C1604` Basic])**：立上り `~0.91 V/ms` (`~5.5 ms`) とし、外部 CARD `220µF` 接続時も突入電流 `~200mA` に抑制。
   - **`ILM (9)` (`1.2k`)**：制限約 `2.78A`。`FLT#/AUXOFF` には `5.1V` ツェナー `MMSZ5231BT1G` (`C66198`) クランプ＋Page 5 赤 LED 並列 `10kΩ` シャント抵抗（`R507`）により `5.5V/+70℃` 時の微点灯（ゴースト発光）を完全防止。
5. **`TPS70933DBVR` (`C89347`) EN ピン**：原本 PDF (`SBVS186G` Sec 7.4) より `EN (3)` の絶対最大定格は `7V` のため、`IN` へ直結せず **フローティング（内部 300nA プルアップで自動有効）** とする。IN/OUT には Basic `4.7µF 50V X7R` (`C29823`) を配置。
6. **`SMF12A` (`C178259`) 原本仕様補足**：Jingdao 原本 PDF Table 1 記載の逆リーク電流は `I_R ≤ 2.5 µA @ 12V, 25℃`（5.5V 定常では数 µA 以下で Mode 1 睡眠に支障なし）。

---

## 5. Milestone 4-2/4-3 独立データシート監査によるアンドン停止・確定反映（人間承認済）

1. **`Q402` (`AO3401A`) ソフトスタート ＆ `SN74LVC1G17DBVR` (`U404`, `C7394021`) シーケンサ化（FAIL-1 + WARN-2 + MED-2 解決）**：
   - 課題：無制御 P-MOS 瞬時オンで `3V3` が `-511〜-682mV` ドロップし `ATtiny1616` BOD リセットが発生、また `100kΩ` プルアップ駆動では `74HC4066D` 許容エッジ（`370 ns/V`）の 160 倍超過＋Mode 1 睡眠 `33µA` 消費。
   - 解決：`Q402` ゲートに `R407 (47kΩ)` ＋ミラー容量 `C405 (10nF 50V X7R, C57112 Basic)` を挿入（`3V3_USB` 立上り `~0.67ms`、突入 `~5.4mA`、`3V3` ドロップ `<5mV`）。`3V3_USB` に `R406 (100kΩ)` ブリード抵抗を追加し、`R408 (100kΩ) + C406 (100nF)` ＋高速放電ショットキー `D403 (BAT54WS-7-F)` 経由で `U404 (SN74LVC1G17DBVR, -40〜+125℃)` を駆動。`3V3_USB` 安定後 `~8〜10ms` で `<3ns/V` 急峻エッジ・フル `3.3V` 出力により `74HC4066D` を安全投入し、抜去時は `D403` で即遮断。Mode 1 睡眠消費も `33µA → <1µA` へ削減。
2. **SerialUPDI ショットキーダイオード化（FAIL-2 解決）**：
   - 課題：`ATtiny1616 PA0` は HV 耐圧パットのため `VOL2 ≤ 0.6V @ 0.25mA` と駆動力が弱く、`1kΩ` 抵抗方式では `CH342K RXD0` の `VIL ≤ 0.90V` を割れない恐れ＋`74HC4066D` `0.4V` 制約超過。
   - 解決：`R407 (1kΩ)` を Diodes Inc **`BAT54WS-7-F` (`C124205`, SOD-323, `-65〜+150℃`, `CT ≤ 10pF`, `VF ≤ 240mV @ 0.1mA`)** へ置換（`D402`: `K → TXD0`, `A → CH342_UPDI`）。`PA0` シンク電流を `≤ 0.16mA` へ低減し、`74HC4066D` ch1 端子も `1Z = CH342_UPDI` / `1Y = MCU_UPDI` へ整理（`ΔV_sw ≤ 25mV << 0.4V`）。
3. **`USB-COM` 側 ESD / 12V 誤挿し保護分離（FAIL-3 解決）**：
   - 課題：`USBLC6-2SC6` (`U401`) は `VRWM = 5V max` / `VBR = 6V min` のため、`USB_COM_VBUS` 直結では 9V/12V 誤挿しで焼損。
   - 解決：`U401.5` を `USB_COM_VBUS` から分離してローカル `C401 (100nF)` のみによる D+/D- フローティング・クランプ動作とし、`USB_COM_VBUS` 保護には P1 同一の **`SMF12A` (`D401`, `C178259`)** を配置。
4. **Mode 1 vs Mode 2 自己認識下限の現実整合（WARN-1・案 A 承認）**：
   - `TP181A2-CR` 原本 PDF の `V_OL = 10〜50mV` および `V_OS = ±13.25mV` により、無負荷 `6mA` 単独の Mode 2 識別は不感帯内。`10mΩ + TP181A2-CR`（0.1〜3.3A 計測・40mW 低損失）を維持し、Mode 2 自動判定下限を **`≥ 70〜100mA`（外部 CARD 負荷あり）** とする（後日 `hardware/CORE-U/rev6/spec.md` §6.1 へも反映）。
5. **Type-C THT シェル足長（MED-1・案 A 承認）**：
   - `J101 (C52711237, 0.95mm)`・`J401 (C36936538, 0.75mm)` は `1.6mm` 基板上で Paste-in-Hole（SMT リフロー充填）前提として SANDBOX を続行する。
