<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S04_USB_COM_ESD — ページ設計説明書

- **Page ID**: `S04`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `U401` — TECH PUBLIC `USBLC6-2SC6`（LCSC: [`C2827654`](https://jlcpcb.com/parts/componentSearch?searchTxt=C2827654)、SCH 6p / PCB 6p、SOT-23-6）
- **付随 2 端子部品**: 1 点（`C401` — YAGEO `100nF 50V X7R` 0603、Pin 5 `USB_COM_VBUS` 局所バイパス／ESD クランプ用）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（`strictPass = true`、エラー 0・警告 0・浮きピン 0） / [netlist_verify.json](netlist_verify.json)（4/4 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S04_USB_COM_ESD` は、PC 通信専用ポート `USB-COM`（`S03`: `J401`）と USB-UART ブリッジ `CH342K`（`S02`: `U402`）の間に挿入する **USB 2.0 高速 ESD・サージ保護ページ** です。

- **標準 VBUS 直結トポロジの採用**: `S02` 議論で合意した「`USB-COM` は PC 5V 通信専用（12V 誤挿し保護は `USB-POW` / `S01` 側へ集約）」方針に基づき、旧構想の「Pin 5 フローティング・クランプ」を廃止し、`USBLC6-2SC6` 本来の **Pin 5 (`VBUS`) → `USB_COM_VBUS` 直結 ＋ `C401` (`100nF`) バイパス** の標準構成へ回帰しました。これにより D+/D- のみならず `USB_COM_VBUS` 自身も内部 TVS（`±30kV` IEC 61000-4-2 / `150W` `8/20µs`）で直接保護されます。
- **超低容量・高耐熱**: 接合容量 `0.35 pF typ` (`IO-IO`) のため USB 2.0 Full-Speed 通信品質への影響はゼロ、かつ `U401`/`C401` ともに **`-55〜+125℃`** 定格のため Mode 1 (`+85℃`) に対し **`+40℃` の動作マージン** を確保します。

| 運用モード | `USB-COM` 状態 | 本ページ（`U401` / `C401`）の挙動 | 温度条件 vs 定格 |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド稼働） | 未接続（開放） | `USB_COM_VBUS = 0V`、消費 0mW。外乱 ESD が `J401` 端子に飛び込んだ場合も下側ステアリングダイオード＋`C401`＋内部 TVS でクランプ。 | `-40〜+85℃` に対し `-55〜+125℃`（**+40℃ マージン**） |
| **Mode 2**（ベンチ給電） | 未接続（開放） | 同上（無通電・0mW、待機 ESD 保護有効）。 | `0〜+55℃`（+70℃ マージン） |
| **Mode 3**（PC デバッグ / 書込） | PC 接続（5V） | `USB_COM_VBUS`（`4.75–5.25V`）印加時リーク `≤ 80nA`（`VRWM = 5V`, `VBR ≥ 6V`）。活線挿抜時の接触/気中 ESD（最大 `±30kV`）を `GND` へバイパスし、下流 `CH342K` (`S02`)・`SN74LVC1G17` (`S05`) を保護。 | `0〜+55℃`（+70℃ マージン） |

---

## 2. MCU・他ページ相互作用（NetPort 契約）

本ページは Frozen 済みの `S03_USB_COM_16P` および `S02_USB_CH342K` と 3 本の `NetPort` で完全整合します。

| NetPort ID | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_USB_COM_VBUS` | `USB_COM_VBUS` | **`IN`** | `S03_USB_COM_16P` (`OUT`, Frozen)<br>`S02_USB_CH342K` (`IN`, Frozen)<br>`S05_USB_COM_DET` (`IN`, 予定) | PC 5V VBUS を `U401.5` と `C401 (100nF)` へ接続。総容量は `S02 (1µF)` + `S04 (100nF)` = **`1.1µF << 10µF`**（USB 2.0 規格適合）。 |
| `P_USB_COM_DP` | `USB_COM_DP` | **`BI`** | `S03_USB_COM_16P` (`BI`, Frozen)<br>`S02_USB_CH342K` (`BI`, Frozen) | `U401.1`・`U401.6`（内部直結 `I/O1`）へ接続。PCB 上は `J401 → Pin 1 → Pin 6 → U402` の直通スルー配線とする（直列抵抗なし）。 |
| `P_USB_COM_DN` | `USB_COM_DN` | **`BI`** | `S03_USB_COM_16P` (`BI`, Frozen)<br>`S02_USB_CH342K` (`BI`, Frozen) | `U401.3`・`U401.4`（内部直結 `I/O2`）へ接続。PCB 上は `J401 → Pin 3 → Pin 4 → U402` の直通スルー配線とする（直列抵抗なし）。 |
| *(Global NetFlag ×2)* | `GND` | Global | 全シート共通 `GND` | `U401.2 (GND)` および `C401.2` の低インダクタンス ESD 帰還先。 |

---

## 3. 親部品 `U401`（`USBLC6-2SC6`）全 6 ピンの役割と接続根拠

根拠原本：[C2827654_USBLC6-2SC6.pdf](../../../CORE-U/parts_db/datasheets/C2827654_USBLC6-2SC6.pdf)（TECH PUBLIC, p.1–2, p.4）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `I/O1` | `USB_COM_DP` | `PORT:P_USB_COM_DP`, `U401.6` | `D+` 側 ESD ステアリングダイオード入力（Pin 6 と内部短絡）。`J401` 側からの直通入口。 |
| **2** | `GND` | `GND` | 共通 `GND`（`F_GND_U401`） | 内部 TVS アノードおよび下側ステアリングダイオード基準 GND。PCB で直近ビア接地必須。 |
| **3** | `I/O2` | `USB_COM_DN` | `PORT:P_USB_COM_DN`, `U401.4` | `D-` 側 ESD ステアリングダイオード入力（Pin 4 と内部短絡）。`J401` 側からの直通入口。 |
| **4** | `I/O2` | `USB_COM_DN` | `PORT:P_USB_COM_DN`, `U401.3` | `D-` 側スルー配線出口（`U402.2` 方面）。 |
| **5** | `VBUS` | `USB_COM_VBUS` | `PORT:P_USB_COM_VBUS`, `C401.1` | 内部単方向 TVS カソード（`VRWM = 5V`, `VBR ≥ 6V`, `VC = 11V@1A / 12V typ@6A`）。PC 5V 専用前提で `USB_COM_VBUS` へ直結し、局所 `C401 (100nF)` で高周波クランプ効率を最大化。 |
| **6** | `I/O1` | `USB_COM_DP` | `PORT:P_USB_COM_DP`, `U401.1` | `D+` 側スルー配線出口（`U402.1` 方面）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`U401`** | 1 | `USBLC6-2SC6` (TECH PUBLIC) | [`C2827654`](https://jlcpcb.com/parts/componentSearch?searchTxt=C2827654) | Extended | SOT-23-6, `VRWM=5V`, `VBR≥6V`, `±30kV` ESD, `150W/6A`, `0.35pF typ`, `-55〜+125℃` (`Tstg +150℃`) | 176,144 | \$0.0358 | [PDF](../../../CORE-U/parts_db/datasheets/C2827654_USBLC6-2SC6.pdf) |
| **`C401`** | 1 | `CC0603KRX7R9BB104` (YAGEO) | [`C14663`](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) | Basic | 0603, `100nF ±10%`, `50V DC`, `X7R`, `-55〜+125℃` | 43,495,130 | \$0.0048 | [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |

- **ページ合計部品点数**: 2 点（ユニーク 2 品番、100 台時パーツ単価計 **\$0.0406/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 6 ピン・熱定格・VBUS 総容量・BOM・DRC・外観・SOT-23-6 フットプリントすべて OK（FAIL 0 件）** と判定されました。以下の注記事項を引き継ぎます。

1. **[設計境界（監査 F-01）] PC 5V 専用前提とシルク表記**:
   - `U401` Pin 5 は `USB_COM_VBUS` へ直結しているため、PC 5V USB（`4.75–5.25V`, 最悪 `5.5V`）では安全だが、6V 超の規格外 AC アダプタ誤挿し耐性はありません。PCB 上の `J401` 近傍へ **`USB-COM (PC 5V ONLY)`** 等の明瞭なシルク表記を必須推奨とします。
2. **[将来 PCB（監査 F-02 / F-06）] 直近配置と手動スルー配線の徹底**:
   - `U401` は `J401` (`S03`) 出口直近（`≤ 5 mm` 以内）に配置し、`U401.1`/`6` および `U401.3`/`4` が同一ネット名であるため、レイアウト時に手動で **`J401 → Pin 1 → Pin 6 → U402`**（`D-` も `3 → 4`）の **90Ω 差動直通スルー配線（スタブなし・直列抵抗なし）** を必ず検証すること。
   - `U401.2 (GND)` はパッド直近へ低インダクタンス GND ビア、`C401 (100nF)` は `U401.5`–`U401.2` の最短ループ（`≤ 2–3 mm`）へ配置すること。
3. **[下流 `S05` 連携（監査 F-07）] VBUS 総容量上限**:
   - 現在 `USB_COM_VBUS` の合計静電容量は `S02 (1µF) + S04 (100nF) = 1.1µF` です。次ページ `S05_USB_COM_DET` では VBUS 側へ大容量コンデンサを追加せず、USB 2.0 規格 `≤ 10µF` を余裕で維持します。
