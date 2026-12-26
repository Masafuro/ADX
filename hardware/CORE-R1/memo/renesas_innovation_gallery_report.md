<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Renesas Innovation Gallery 調査レポート（`CORE-R1` 検討資料）

- **作成日**: 2026-12-26
- **対象構想**: [concept.md](../concept.md)
- **関連方針**: [LINEUP.md](../../LINEUP.md) / [ADX-BUS-SPEC-v5.0](../../../docs/spec/ADX_PINOUT.md)
- **調査目的**: `CORE-R1` を「耐熱水準を維持した 32-bit 上位性能ボード／100台限定の“見せボード”（広告費的位置づけ）」として成立させるにあたり、Crowd Supply の **Renesas Innovation Gallery** の仕組み・条件・実績・コスト構造を確認する。

> [!NOTE]
> **スペック表記の補足**  
> 検討メモ中の「32MHz」は、`R7FA4M1AB3CFM#AA0` の公称仕様では **32-bit Arm Cortex-M4F / 最大 48MHz**（Flash 256KB / SRAM 32KB / Data Flash 8KB / 1.6〜5.5V / **-40℃〜+105℃** / LQFP64）です。

---

## 1. エグゼクティブ・サマリー

1. **プログラム自体は実在し、特典内容も魅力的**：  
   Renesas Innovation Gallery は Crowd Supply 上の Renesas 公式パートナープログラムで、**プロモーション支援・特別 BOM 価格・Crowd Supply 手数料の軽減・無償評価ツール・技術支援** を提供している。
2. **公開されている実績は“立ち上げ初期”の様相**：  
   調査時点で確認できた代表掲載案件（`Vectino` / `Shrike`）はいずれも **プレローンチ（Launching Soon / Coming Soon）** であり、**資金調達完了・発送済みの公開実績（調達額・バッカー数）は確認できなかった**。
3. **「100台限定・広告費扱い」との相性は“メリット半分・摩擦半分”**：  
   露出・実績づくりという観点では相性が良い一方、Crowd Supply の **米国倉庫一括納品（Mouser 物流必須）・審査・フルフィルメント固定費・認証確認** により、金銭以上に **工数（時間コスト）が広告費として重くなりやすい** 点に注意が必要。
4. **最大の論点は「RA4M1 が Renesas 側の推したいチップと合うか」**：  
   既知の掲載案件は `RA8M1`（Cortex-M85）や `ForgeFPGA` など **Renesas の最新・差別化製品** が目立つ。2023年登場・Arduino UNO R4 採用済みの `RA4M1` が Gallery 枠で歓迎されるかは事前確認が不可欠。

---

## 2. Renesas Innovation Gallery の概要と条件

公式ページ（`crowdsupply.com/brand/renesas` 等）から確認できるプログラム内容は以下の通り。

### 2.1 提供される特典（公開情報ベース）

| 項目 | 内容 | 公開情報の粒度 |
| :--- | :--- | :--- |
| **グローバル露出** | Renesas と Crowd Supply 双方のマーケティングチャネルでの紹介 | 明記あり |
| **特別 BOM 価格** | 対象プロジェクト向け部品の特別価格提供 | 明記あり（割引率・対象範囲は非公開） |
| **手数料軽減** | Crowd Supply 標準キャンペーン手数料の減額 | 明記あり（**具体的な `%` は非公開**） |
| **無償評価ツール** | 評価ボード・試作ツールの提供 | 明記あり |
| **設計・技術支援** | Renesas 側の専門リソース・エコシステム支援（`Renesas 365` 導線含む） | 明記あり |

### 2.2 応募資格・プロセス

1. **Renesas 製部品の採用**：1 点以上の Renesas 製品を設計に組み込んでいること。
2. **Crowd Supply 標準審査（Vetting）の通過**：EVT 相当の実機プロトタイプ、製造可能性、ユニットエコノミクス（MOQ と目標額の整合）などの審査を通ること。
3. **申請方法**：通常の Crowd Supply プロジェクト提案フォーム提出時に **「Renesas Innovation Gallery への参加希望」を明記** する。
4. **最終決定**：Renesas と Crowd Supply の **共同裁量（joint discretion）** で採択が決まる。

> [!IMPORTANT]
> **公開情報だけでは分からない点（要直接確認）**  
> 軽減後の手数料率、特別 BOM 価格が JLCPCB 調達にも効くのか／Mouser・正規代理店経由限定なのか、100台限定・単発ランの扱い、CE/FCC 等の認証要求水準、審査リードタイムは公開されていない。

---

## 3. 掲載実績とプロジェクト傾向

調査時点で公開検索により確認できた主要案件は以下の 2 件。

| プロジェクト | 作成元 | 主な Renesas 部品 | 特徴・カテゴリ | ステータス / 調達実績 |
| :--- | :--- | :--- | :--- | :--- |
| **`Vectino`** | Tekenex | **`RA8M1`** (`R7FA8M1AHECBD`, Cortex-M85 480MHz, Helium MVE) | 産業向けオープンソース開発ボード。CAN-FD×2 / RS-485 / LIN / Modbus / I3C / USB 2.0 HS / ADC12・DAC12。`NextPCB Launchpad` 併用、CERN OHL。Arduino 的開発＋FSP 対応。 | **Launching Soon**（資金調達額・バッカー数は未公開） |
| **`Shrike`** | Vicharak | **`ForgeFPGA`** (`SLG47910V`, 1,120 LUTs) + RP2040 / RP2350 | 超小型（60×25mm）オープンソース FPGA＋MCU ボード。MicroPython から FPGA 書込可能。 | **Coming Soon**（資金調達額・バッカー数は未公開） |

### 実績から読み取れること

- **まだ成熟した実績カタログとは言い難い**：調達完了・出荷済みの成功数値が外から見えないため、「Gallery に載れば確実に何百台売れる」というデータ裏付けはまだない。
- **採用チップの傾向が明確**：`Vectino`（最新ハイエンド Cortex-M85）や `Shrike`（低コスト FPGA）のように、**Renesas が市場に新しく訴求したい戦略製品・ユニークな組み合わせ** が前面に出ている。
- **オープンソース・産業系との相性は良い**：`Vectino` は **「産業向け I/F（RS-485/CAN/Modbus）＋ CERN OHL ＋ Arduino 互換的 UX」** という構成であり、`ADX CORE-R1` の立ち位置と親和性がある。

### （参考）類似先例：`Microchip Get Launched`

Crowd Supply は過去にも半導体メーカー＋Mouser と組んだプログラム（例：`Microchip Get Launched`、`Qorvo RF Accelerator`）を展開してきた。

- `Microchip Get Launched` では `Sensor Watch` や `StereoPi V2` など多数の製品を輩出（部品割引・無償評価ボード・手数料軽減・相互プロモーションという構造は Renesas Innovation Gallery とほぼ同型）。
- ただし同プログラムの募集サイクルは一巡して収束している（2026年時点では積極的な新規募集としては案内されていない）。  
  ※ `ADX CORE-U` が `ATtiny1616`（Microchip 製）を採用しているため、将来的には他社プログラムの動向も含めて比較材料になる。

---

## 4. Crowd Supply 標準の手数料・物流制約

`Renesas Innovation Gallery` で手数料が軽減されたとしても、基本プラットフォームは Crowd Supply のままである点に注意が必要。

| 項目 | Crowd Supply 標準仕様 | `CORE-R1`（100台限定）への影響 |
| :--- | :--- | :--- |
| **調達方式** | All-or-Nothing（目標未達なら 0 円） | MOQ・原価に見合う現実的な目標額設定が必須 |
| **プラットフォーム手数料** | **12%**（Gallery 採択で軽減あり） | 軽減幅が分からないと正確な損益分岐点は計算不可 |
| **決済手数料** | **3.75%** | 標準で発生（合計最大 **15.75%**） |
| **フルフィルメント** | **Mouser Electronics 経由が必須**（輸出管理・国際規約対応）。1件ごとに固定費課金 | **全数を一括で米国倉庫へ納品する手間・国際送料・関税・固定費** が発生 |
| **米国内送料** | 製品価格に内包（US 送料無料が前提） | 販売単価設計に最初から組み込む必要がある |
| **審査要件** | EVT 試作済・BOM/MOQ 根拠の提示 | 試作前に申し込んでも審査通過しにくい |

---

## 5. `CORE-R1` 部品供給と競合価格の整理

### 5.1 `R7FA4M1AB3CFM#AA0` の流通状況

JLCPCB 在庫 `475` しか存在しないわけではなく、大手正規代理店にも流通在庫はある。

| 販路 | 参考単価 | 在庫目安 | 備考 |
| :--- | :---: | :---: | :--- |
| **JLCPCB Parts (`C1340737`)** | `$5.62` | `475` | [concept.md](../concept.md) 確認時点（PCBA 直結で楽） |
| **DigiKey** | 約 `¥1,052`（~$7 前後） | 1,500 以上 | 少量〜中量の正規ルート |
| **Mouser** | 約 `¥1,060` | 数百個 | Crowd Supply 親会社系ルート |

> **メモ**：100台限定なら JLCPCB 在庫だけで試作・歩留まり・予備（計 120〜130 個目安）は賄える。一方、Renesas 特別 BOM 価格が正規代理店／Mouser 経由限定であれば、JLCPCB での実装（持ち込み／Global Sourcing 等）と噛み合うか確認が必要。

### 5.2 比較対象となる既製 RA4M1 ボードの実勢価格

| 製品 | 参考価格（USD） | 主な特徴 |
| :--- | :---: | :--- |
| **Arduino UNO R4 Minima** | 約 **$20.00** | 公式エコシステム、5V 動作、MCU は同一の `RA4M1` |
| **Seeed Studio XIAO RA4M1** | 約 **$5.90〜$6.90** | 超小型・低価格、`RA4M1` 採用互換ボード |

---

## 6. 「100台限定の“見せボード”（広告費扱い）」視点での評価

「将来ラインナップの柱ではなく、**耐熱水準（-40℃〜+105℃）維持 × 32-bit 上位性能の“見せボード”／広告費**」と割り切る前提で見ると、評価は以下のように整理できる。

### 強み（通る・効く可能性がある点）
- **ストーリーの明確さ**：`CORE-U`（8-bit / 超小型常時稼働）の上位ショーケースとして、`8858 v0.2` 標準筐体・eFuse 保護・電力計測・Open Control（CLI / MCP）・`CERN-OHL-P-2.0` が揃った「現場仕様 32-bit ボード」は、`Vectino` 等と同様に Crowd Supply の文脈に合いやすい。
- **実績ベースの存在**：ゼロからの机上構想ではなく、`CORE-U v3` の実機検証・製造フローが既に回っている点は、Crowd Supply 審査で強い信用材料になる。
- **広告効果の割り切り**：売上回収を目標にしないなら、Renesas 公式チャネル＋Crowd Supply での掲載・100台の海外出荷実績は「海外向け名刺／信用構築」として一定の価値がある。

### リスク・要警戒ポイント
- **チップ鮮度の問題**：`Vectino`（`RA8M1`）や `Shrike`（`ForgeFPGA`）に比べ、`RA4M1` は既に Arduino UNO R4 で広く普及しているため、Renesas 側にとって「今 Gallery 枠を使ってまで推す新規性」が弱く見える可能性がある。
- **“時間という広告費”の重さ**：100台だけの単発ランでも、英語ページ制作・審査対応・`arduino-renesas-bootloader`＋カスタム `boards.txt` 整備・初回書込治具・米国倉庫一括納品・バッカーサポートの工数は **1,000台売る場合とほぼ同じくらいかかる**。
- **3.3V バス統一との説明コスト**：`ADX-BUS v5.0` は 3.3V のため、「UNO R4 ベースなのに 5V ロジックではない」理由を明確に示さないと誤解・不満の元になる。
- **100台完売後の再生産・Mouser 在庫期待とのズレ**：Crowd Supply は通常キャンペーン後の継続流通（Mouser 在庫化）も視野に入れるプラットフォームなので、「100台限定・単発終了」を許容するかは確認が必要。

---

## 7. 次の一手：提出前に確認すべき質問リスト

いきなり基板設計に入る前に、Crowd Supply の事前相談／提案フォームで以下 5 点を **白黒つける** のが最小コスト。

1. **`RA4M1` 単体の `CORE-R1` は Renesas Innovation Gallery の対象になり得るか？**（もし別型番—例：より新しい RA 系等—の方が採択されやすいなら教えてほしい）
2. **「初回 100台限定（単発または需要次第で再検討）」の規模でも、Gallery 採択および通常審査を通過できるか？**
3. **Gallery 採択時の具体的なメリット水準**：軽減後の手数料 `%`、特別 BOM 価格の適用対象（JLCPCB 等の CM 調達に使えるか）、無償ツール提供の有無。
4. **100台規模での Mouser フルフィルメント固定費・米国倉庫納品要件の概算**（1台あたりいくら乗るか）。
5. **必須となる認証要件**（CE / FCC / UKCA 等。非無線・産業ボードとしてどの水準が求められるか）。

---

## 参考情報（出典）

- Crowd Supply — Renesas Innovation Gallery: `https://www.crowdsupply.com/brand/renesas`
- Crowd Supply — Vectino (Tekenex): `https://www.crowdsupply.com/tekenex/vectino`
- Crowd Supply — Shrike (Vicharak / Renesas ForgeFPGA): `https://www.crowdsupply.com/` (`Shrike`)
- Crowd Supply Campaign Guide（手数料・物流・目標額設計）: `https://www.crowdsupply.com/guide`
- DigiKey / Mouser — `R7FA4M1AB3CFM#AA0` 製品・在庫情報
- Arduino UNO R4 Minima / Seeed Studio XIAO RA4M1 公式価格情報
