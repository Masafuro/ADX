<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S03_USB_COM_16P — ページ設計説明書

- **Page ID**: `S03`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `J401` — BXCONN `UC09-0B16F00P11`（LCSC: [`C36936538`](https://jlcpcb.com/parts/componentSearch?searchTxt=C36936538)、SCH 20p / PCB 20p）
- **付随 2 端子部品**: 2 点（`R401`, `R402` — 独立 `5.1kΩ ±1%` CC1/CC2 プルダウン抵抗）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（`strictPass = true`、エラー 0・警告 0・浮きピン 0） / [netlist_verify.json](netlist_verify.json)（6/6 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S03_USB_COM_16P` は、ADX CORE-U v2 の **PC 通信専用 USB 2.0 ポート（`USB-COM`）物理入口** を担うページです。主電源入力ポート（`USB-POW` / `J101`）およびフィールドバス給電（`IDC 20P`）とは **`VBUS` 電源系統を完全に分離** し、共通 `GND` のみを共有します（`S02` 合意アーキテクチャ）。

- **PC 通信専用前提**: `USB-COM` には PC / Android GOT 等の USB ホストのみが接続され、AC アダプター（12V 誤挿し等）の保護責務は `USB-POW`（`S01`）側に集約されています。
- **機械的耐振設計**: 4 本の THT 金属シェル脚（`17–20`）と高耐熱 LCP UL94 V-0 ハウジングを備えた 16P Type-C レセプタクルを採用し、Mode 1 フィールド稼働時の振動疲労を抑制します。

| 運用モード | `USB-COM` 状態 | 本ページ（`J401` / `R401` / `R402`）の挙動 | 温度条件 vs 定格 |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド稼働） | 未接続（開放） | 全ピン無通電（消費 0mW）。`USB_COM_VBUS = 0V`、`CC1/CC2` は `5.1kΩ` で GND 終端。防塵キャップ装着推奨（接点 `Au G/F` 保護）。 | `-40〜+85℃`（原本定格 `-40〜+85℃` 適合・未通電） |
| **Mode 2**（ベンチ給電） | 未接続（開放） | 同上（全ピン無通電、消費 0mW）。 | `0〜+55℃`（十分マージンあり） |
| **Mode 3**（PC デバッグ / 書込） | PC / GOT 接続（5V） | 独立 `5.1kΩ` Rd（`R401`/`R402`）が USB-C ホストへ UFP（Sink）を通知し、`USB_COM_VBUS`（5V）と可逆 `USB_COM_DP`/`DN` を下流（`S04` ESD → `S02` CH342K、`S05` Mode 3 検知）へ供給。負荷電流は ~10–25mA 程度（定格 3A の `<1%`）。 | `0〜+55℃`（最大 `-20〜+70℃` に対し 15〜30℃ マージン） |

---

## 2. MCU・他ページ相互作用（NetPort 契約）

本ページは 3 本の `NetPort` と共通 `GND` を介して USB-COM ブロック全体（`S02`, `S04`, `S05`）の起点となります。

| NetPort ID | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_USB_COM_VBUS` | `USB_COM_VBUS` | **`OUT`** | `S02_USB_CH342K` (`IN`, Frozen)<br>`S04_USB_COM_ESD` (`IN`, 予定)<br>`S05_USB_COM_DET` (`IN`, 予定) | PC USB ホスト供給 5V（`USB-POW` / `IDC 5V` とは厳密分離）。総デカップリング容量は `S02 (1µF)` + `S04 (100nF)` = `1.1µF`（USB 2.0 規格 `≤ 10µF` 厳守）。 |
| `P_USB_COM_DP` | `USB_COM_DP` | **`BI`** | `S04_USB_COM_ESD` (`BI`, 予定)<br>`S02_USB_CH342K` (`BI`, Frozen) | USB 2.0 Full-Speed 差動 `D+`（`A6`/`B6` 可逆結合）。`CH342K` 仕様により直列抵抗なし。 |
| `P_USB_COM_DN` | `USB_COM_DN` | **`BI`** | `S04_USB_COM_ESD` (`BI`, 予定)<br>`S02_USB_CH342K` (`BI`, Frozen) | USB 2.0 Full-Speed 差動 `D-`（`A7`/`B7` 可逆結合）。`CH342K` 仕様により直列抵抗なし。 |
| *(Global NetFlag ×5)* | `GND` | Global | 全シート共通 `GND` | 信号 GND（`A1, A12, B1, B12`）および 4 本の THT シェル脚（`17–20`）を共通 `GND` へ接続。 |

---

## 3. 親部品 `J401`（`UC09-0B16F00P11`）全 20 ピンの役割と接続根拠

根拠原本：[C36936538_UC09-0B16F00P11.pdf](../../../CORE-U/parts_db/datasheets/C36936538_UC09-0B16F00P11.pdf)（BXCONN p.1 `PIN DEFINE TABLE`）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| `A1`, `A12`, `B1`, `B12` | `GND` | `GND` | 共通 `GND` | USB Type-C 表裏 4 系統の信号・電源帰還 GND。全ピン接続で接触抵抗・インダクタンス低減。 |
| `A4`, `A9`, `B4`, `B9` | `VBUS` | `USB_COM_VBUS` | `PORT:P_USB_COM_VBUS` | 表裏 4 系統の VBUS 電源ピンを統合。PC からの 5V を `S02`/`S04`/`S05` へ供給。 |
| `A5` | `CC1` | `USB_COM_CC1` | `R401.1` → `GND` | 独立 `5.1kΩ ±1%` Rd プルダウン。e-Marked ケーブル（対向 CC に $R_a \approx 1\text{k}\Omega$）使用時も正常に 5V VBUS を要求（`CC1`/`CC2` の 1 本共有は USB-C 規格違反のため厳禁）。 |
| `B5` | `CC2` | `USB_COM_CC2` | `R402.1` → `GND` | 独立 `5.1kΩ ±1%` Rd プルダウン（`CC1` と完全分離）。 |
| `A6`, `B6` | `D+` (`Dp1`, `Dp2`) | `USB_COM_DP` | `PORT:P_USB_COM_DP` | USB 2.0 差動 `D+` 表裏可逆結合。 |
| `A7`, `B7` | `D-` (`Dn1`, `Dn2`) | `USB_COM_DN` | `PORT:P_USB_COM_DN` | USB 2.0 差動 `D-` 表裏可逆結合。 |
| `A8`, `B8` | `SBU1`, `SBU2` | *(NC)* | **意図的 N.C.**（緑 `×`） | USB 2.0 Full-Speed 通信モードでは Sideband Use 不使用のため未接続。ネイティブ N.C. フラグ付与済。 |
| `17`, `18`, `19`, `20` | `EH`（Shell THT ×4） | `GND` | 共通 `GND` | 4 本の SUS 金属シェル THT 固定脚。機械的耐振固定＋ESD シールド帰還経路として共通 `GND` へ直結。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`J401`** | 1 | `UC09-0B16F00P11` (BXCONN) | [`C36936538`](https://jlcpcb.com/parts/componentSearch?searchTxt=C36936538) | Extended | 16P+4 THT Shell, LCP UL94 V-0, `20V / 3A`, `10,000 cycles`, **`-40〜+85℃`** *(LCSC属性表記 `-45℃`)* | 7,666 | \$0.0453 | [PDF](../../../CORE-U/parts_db/datasheets/C36936538_UC09-0B16F00P11.pdf) |
| **`R401`, `R402`** | 2 | `0603WAF5101T5E` (UNI-ROYAL) | [`C23186`](https://jlcpcb.com/parts/componentSearch?searchTxt=C23186) | Basic | 0603, `5.1kΩ ±1%`, `100mW`, `75V` (`150V` max overload), `±100ppm/℃`, `-55〜+155℃` | 17,190,286 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C23186_0603WAF5101T5E.pdf) |

- **ページ合計部品点数**: 3 点（ユニーク 2 品番、100 台時パーツ単価計 **\$0.0483/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **電気回路・全 20 ピン結線・USB-C 準拠性・DRC・BOM 整合はすべて OK（FAIL 0 件）** と判定されました。以下の注記事項を確実に下流へ引き継ぎます。

1. **[重要・将来 PCB（監査 F-01）] `J401` THT シェル脚長 `1.2±0.05mm` vs `1.6mm` PCB**:
   - 原本図面上の推奨基板厚は `T: 1.0~1.2mm`（シェル脚 `1.2mm`、樹脂ボス `0.7mm`）です。`1.6mm` 基板では脚が裏面へ貫通せず `0.35〜0.45mm` 奥まるため、PCB 設計フェーズに入る前に ① `1.6mm` 基板＋Paste-in-Hole＆裏面フィレット補強、② 長脚（`≥ 1.8mm`）16P Type-C 品番への差し替え、③ 基板厚 `1.2mm` 化 のいずれを採るか最終決定します（現時点では旧 `spec_decisions.md` の Paste-in-Hole 方針を継承）。
2. **[注記（監査 F-02 / F-03）] 温度表記と接点保護**:
   - EasyEDA シンボルの LCSC ネイティブ属性が `-45℃~+85℃` と表示されますが、メーカー原本定格は **`-40℃~+85℃`** です（保存温度上限の別記載なし）。
   - 接点めっきが Gold Flash（`Au G/F`）のため、Mode 1 屋外・車載運用ではシリコン製 Type-C 防塵キャップ装着を標準手順とします。
3. **[下流 `S04` 申し送り（監査 F-04）] ESD 保護と VBUS 総容量**:
   - `S04_USB_COM_ESD`（`USBLC6-2SC6`）は `USB_COM_DP` / `USB_COM_DN` / `USB_COM_VBUS` の 3 本すべてを接続し、`J401` 物理直近へ配置します（直列抵抗は入れない）。VBUS 総容量は `S02 (1µF)` + `S04 (100nF)` = `1.1µF << 10µF` となります。
4. **[下流 `S05` 申し送り] Mode 3 接続検知**:
   - `S05_USB_COM_DET`（`SN74LVC1G17DBVR`）は `USB_COM_VBUS` から `10kΩ` 直列＋`100kΩ` プルダウン経由で受け、本体無通電（`3V3 = 0V`）先挿し時でも `PB5` への回り込みゼロを保証します。
5. **[将来 PCB レイアウト] フットプリント 1:1 照合 ＆ 差動・ESD 配線**:
   - 出図前に `USB-C_UC09-0B16F00P11` フットプリント（12 SMT パッド・2 位置決め穴 `Ø0.65mm`・4 シェル長穴）を原本 PDF p.1 と 1:1 照合すること。`A6/B6`・`A7/B7` の合流スタブは `< 2mm` とし、`90Ω` 差動ペアで `S04` をスルー通過して `S02` へ配線。シェル GND ビアと ESD 帰還電流は `PA5/PA7` アナログ計測領域から分離すること。
