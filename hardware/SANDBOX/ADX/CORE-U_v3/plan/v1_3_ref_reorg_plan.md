<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 — v1.3 部品リファレンス記名規則再編 実装計画書

- **作成日**: 2026-12-02
- **対象プロジェクト**: `hardware/SANDBOX/ADX/CORE-U_v3/`（EasyEDA Pro 統合プロジェクト `Sandbox_ADX_CORE_U_v3_INTEGRATED`）
- **準拠規約**: [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（`[<Tag>_]<Prefix><PP><EE>`、v1.0 Draft）および [pbp_rules.md](../../../../pbp/pbp_rules.md)（PBP v3.0）
- **ステータス**: **実施済（Executed — 2026-12-02、推奨案 A×4 承認・v1.3 全単射等価証明 6/6 PASS）**

> [!IMPORTANT]
> **本再編の絶対条件（Pure Bijective Rename / 電気的 100% 等価）**
> v1.3 再編では **全部品 74 点（実部品 60 点 + Reducer Pad 14 点）のリファレンス文字列のみ** を 1:1 全単射で改名する。回路トポロジ、部品選定（LCSC / 30 種 / 120pc 単価 \$4.9771）、62 ネット構成、11 NetClass、DRC ルール、5 個の人間 Lock 座標、および 8 箇所の ADX 8858 §3.1 禁止エリアは **1 bit も変更しない**。

---

## 1. 目的と期待効果

Phase 5A の P0 試行配線レビューで露呈した「百番台連番による 3M 親ページ境界の曖昧さ（`S01/S06/S07` がすべて `100` 番台）」および「配置制約の不可視性（`C105`, `C201`, `NT201/NT202` の見落とし）」を根本解消する。

| 課題（v1.2 旧記名） | 解決後（v1.3 新記名 `[<Tag>_]<Prefix><PP><EE>`） |
| :--- | :--- |
| `U101 / J101 / U102` がすべて `100` 番台で区画不明 | `U0101` (`S01`) / `J0601` (`S06`) / `U0701` (`S07`) へ 1:1 分離 |
| `C105` や `C201` がどの IC に寄せるべきか PCB 上で即断不可 | **`N_C0702`**（`U0701` 直近）/ **`N_C0801`**（`U0801` 直近）が一目で判明 |
| `NT201 / NT202` が通常分岐 `NT203` と区別しにくい | **`K_NT0801 / K_NT0802`**（4 線ケルビン専用）vs `NT0804`（通常分岐） |
| `NT105 / NT106` が eFuse ピン直結必須だと分かりにくい | **`N_NT0101 / N_NT0102`**（`U0101` 直近 HotRod 出口） |

### タグ付与サマリー（全 74 部品）
- **3M 親部品（タグなし・`EE = 01` 固定）**: **14 点**
- **`K_`（Kelvin：4 線ケルビン必須）**: **2 点**（`K_NT0801`, `K_NT0802`）
- **`N_`（Near：親ピン直近 `<= 1〜3 mm` 必須）**: **19 点**（25.7% — デカップリング/安定化 MLCC 12 点、入口 TVS 1 点、IC/コネクタ直結 `NT*` 6 点）
- **無印子部品（Normal：当該ページ区画内配置）**: **39 点**（一般抵抗・ダイオード・通常分岐 `NT*` 等）
- **合計**: **74 点**（実部品 60 点 + `NT*` 14 点、タグ比率 `21/74 = 28.4%` — 推奨レンジ 20〜35% 内）

---

## 2. 全 74 部品 Old → New 完全対応表（レビュー対象 SSOT）

> [!NOTE]
> 各行のタグ（`N_` / `K_` / 無印）の妥当性をご確認いただき、追加・解除のご希望があれば実行前に反映します。

### S01: `S01_EFUSE_TPS259470`（13 点 — 親: `U0101`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U101` | **`U0101`** | — | `TPS259470ARPWR` | **[3M Parent]** Smart eFuse（HotRod VQFN-10、`EE=01` 固定） |
| `C101` | **`N_C0101`** | `N_` | `100nF 50V X7R` | `U0101` IN ローカル高周波バイパス（ピン直近 `<= 2 mm`） |
| `C103` | **`N_C0102`** | `N_` | `4.7uF 50V X7R` | `U0101` OUT 過渡出力バルク MLCC（ピン直近 `<= 3 mm`） |
| `C106` | **`C0103`** | — | `2.2nF 50V X7R` | DVDT ソフトスタート容量（`S01` 区画内配置） |
| `R103` | **`R0101`** | — | `47k 1%` | EN/UVLO 分圧上側 |
| `R104` | **`R0102`** | — | `20k 1%` | EN/UVLO 分圧下側 |
| `R105` | **`R0103`** | — | `47k 1%` | OVLO 分圧上側 |
| `R106` | **`R0104`** | — | `12k 1%` | OVLO 分圧下側 |
| `R107` | **`R0105`** | — | `1.2k 1%` | ILM 電流制限設定抵抗 |
| `D102` | **`D0101`** | — | `MMSZ5231BT1G 5.1V` | AUXOFF/FLT# 5.1V ツェナークランプ |
| `NT105` | **`N_NT0101`** | `N_` | `ADX_RED_150_030` | `U0101.5` HotRod IN ピン出口（`~0.4 mm` スタブ直結必須） |
| `NT106` | **`N_NT0102`** | `N_` | `ADX_RED_150_030` | `U0101.6` HotRod OUT ピン出口（`~0.4 mm` スタブ直結必須） |
| `NT101` | **`NT0103`** | — | `ADX_RED_150_025` | `USB_POW_VBUS_DIV` 幹線分岐入口（`S01` 区画内） |

### S02: `S02_USB_CH342K`（5 点 — 親: `U0201`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U402` | **`U0201`** | — | `CH342K` | **[3M Parent]** Dual CDC USB-UART ブリッジ（`EE=01` 固定） |
| `C402` | **`N_C0201`** | `N_` | `1uF 50V X7R` | `U0201` VDD5（5V）ローカルデカップリング（ピン直近必須） |
| `C403` | **`N_C0202`** | `N_` | `100nF 50V X7R` | `U0201.10` V3 内蔵 3.3V LDO 安定化容量（ピン直近必須） |
| `C404` | **`N_C0203`** | `N_` | `100nF 50V X7R` | `U0201.7` VIO（3V3）高周波バイパス（ピン直近必須） |
| `D402` | **`D0201`** | — | `BAT54WS-7-F` | SerialUPDI ショットキーダイオード（`S02` 区画内） |

### S03: `S03_USB_COM_16P`（3 点 — 親: `J0301`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `J401` | **`J0301`** | — | `UC09-0B16F00P11` | **[3M Parent / 人間 Lock]** USB-COM 16P Type-C（`(31.0, 6.57)`） |
| `R401` | **`R0301`** | — | `5.1k 1%` | USB-COM CC1 Rd プルダウン（`S03` 区画内） |
| `R402` | **`R0302`** | — | `5.1k 1%` | USB-COM CC2 Rd プルダウン（`S03` 区画内） |

### S04: `S04_USB_COM_ESD`（2 点 — 親: `U0401`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U401` | **`U0401`** | — | `USBLC6-2SC6` | **[3M Parent]** USB 2.0 ESD/TVS アレイ（`EE=01` 固定） |
| `C401` | **`N_C0401`** | `N_` | `100nF 50V X7R` | `U0401.5`（VBUS）ESD クランプ吸収バイパス（ピン直近必須） |

### S05: `S05_USB_COM_DET`（4 点 — 親: `U0501`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U404` | **`U0501`** | — | `SN74LVC1G17DBVR` | **[3M Parent]** シュミットトリガバッファ（`EE=01` 固定） |
| `C407` | **`N_C0501`** | `N_` | `100nF 50V X7R` | `U0501.5` VCC（3V3）デカップリング（ピン直近必須） |
| `R403` | **`R0501`** | — | `47k 1%` | `USB_COM_VBUS` 検出分圧上側 |
| `R404` | **`R0502`** | — | `47k 1%` | `USB_COM_VBUS` 検出分圧下側 |

### S06: `S06_USB_POW_6P`（7 点 — 親: `J0601`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `J101` | **`J0601`** | — | `HH 6P TYPE-C` | **[3M Parent / 人間 Lock]** USB-POW 6P Type-C（`(71.0, 5.5)`） |
| `R101` | **`R0601`** | — | `5.1k 1%` | USB-POW CC1 Rd プルダウン |
| `R102` | **`R0602`** | — | `5.1k 1%` | USB-POW CC2 Rd プルダウン |
| `D101` | **`N_D0601`** | `N_` | `SMF12A` | 入力一次サージ TVS（`J0601` 入口直後・下流分岐前に配置必須） |
| `C102` | **`C0601`** | — | `4.7uF 50V X7R` | `USB_POW_VBUS` 上流バルク MLCC（`S06` 区画内） |
| `NT103` | **`N_NT0601`** | `N_` | `ADX_RED_150_070` | `J0601.A9` 1A 並列ピン出口（ピン直近必須） |
| `NT104` | **`N_NT0602`** | `N_` | `ADX_RED_150_070` | `J0601.B9` 1A 並列ピン出口（ピン直近必須） |

### S07: `S07_LDO_TPS70933`（5 点 — 親: `U0701`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U102` | **`U0701`** | — | `TPS70933DBVR` | **[3M Parent]** 30V 150mA 3.3V 低 Iq LDO（`EE=01` 固定） |
| `C104` | **`N_C0701`** | `N_` | `4.7uF 50V X7R` | `U0701.1` IN 過渡抑制 MLCC（TI §8.1.1 ピン直近必須） |
| `C105` | **`N_C0702`** | `N_` | `4.7uF 50V X7R` | `U0701.5` OUT 安定化 MLCC（LDO 位相余裕確保・ピン直近必須） |
| `D103` | **`D0701`** | — | `SMF12A` | `VBUS_PROT` 2A 幹線上 下流 TVS（Mode 1 IDC 側保護・幹線配置） |
| `NT102` | **`NT0701`** | — | `ADX_RED_150_040` | `VBUS_PROT_LDO` 幹線分岐入口（`S07` 区画内） |

### S08: `S08_SENSE_TP181A2`（10 点 — 親: `U0801`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U201` | **`U0801`** | — | `TP181A2-CR` | **[3M Parent]** ハイサイド電流センスアンプ（`EE=01` 固定） |
| `R201` | **`R0801`** | — | `10mR 1% 1W` | 2A 幹線ハイサイド電流センスシャント（1206） |
| `R202` | **`R0802`** | — | `10k 1%` | `VBUS_PROT` 1/2 電圧センス分圧上側 |
| `R203` | **`R0803`** | — | `10k 1%` | `VBUS_PROT` 1/2 電圧センス分圧下側 |
| `C201` | **`N_C0801`** | `N_` | `100nF 50V X7R` | `U0801.3` V+（3V3）直近バイパス（`N_NT0803` 直前密着必須） |
| `C202` | **`C0802`** | — | `100nF 50V X7R` | `VBUS_VSENSE` RC アンチエイリアス容量（`S08`/ADC 側） |
| `NT201` | **`K_NT0801`** | `K_` | `ADX_RED_150_020` | **`R0801.1` 内側エッジ 4 線ケルビン IN+ タップ（幹線共有禁止）** |
| `NT202` | **`K_NT0802`** | `K_` | `ADX_RED_150_020` | **`R0801.2` 内側エッジ 4 線ケルビン IN- タップ（幹線共有禁止）** |
| `NT204` | **`N_NT0803`** | `N_` | `ADX_RED_040_020` | `U0801.3`（SC-70-6）3V3 給電ピン出口（ピン直近必須） |
| `NT203` | **`NT0804`** | — | `ADX_RED_150_025` | `VBUS_PROT_DIV` 幹線分岐入口（`S08` 区画内） |

### S09: `S09_MCU_ATTINY1616`（8 点 — 親: `U0901`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `U301` | **`U0901`** | — | `ATTINY1616-MNR` | **[3M Parent]** 8-bit AVR MCU（VQFN-20、`EE=01` 固定） |
| `C301` | **`N_C0901`** | `N_` | `100nF 50V X7R` | `U0901.4` VDD 高周波デカップリング（`N_NT0901` 直前密着必須） |
| `C302` | **`N_C0902`** | `N_` | `1uF 50V X7R` | `U0901.4` VDD ローカルバルク MLCC（`N_C0901` 隣接必須） |
| `NT301` | **`N_NT0901`** | `N_` | `ADX_RED_040_020` | `U0901.4`（VQFN-20）3V3 VDD ピン出口（`~1 mm` 直結必須） |
| `R301` | **`R0901`** | — | `47k 1%` | PA0 (`MCU_UPDI`) 弱プルアップ |
| `R302` | **`R0902`** | — | `100k 1%` | PB3 (`MCU_USB_RX`) プルアップ |
| `R303` | **`R0903`** | — | `100k 1%` | PB4 (`MCU_LED_PWM`) プルダウン |
| `R304` | **`R0904`** | — | `10k 1%` | PB5 (`USB_COM_DET`) 直列保護抵抗（AUD-05） |

### S10: `S10_BUS_IDC20P`（1 点 — 親: `CN1001`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `CN301` | **`CN1001`** | — | `ADX-BUS 20P` | **[3M Parent / 人間 Lock]** ADX-BUS IDC 20P（`(44.0, 51.0)`） |

### S11: `S11_LED_SYS`（8 点 — 親: `LED1101`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `LED501` | **`LED1101`** | — | `HVRTB-3433EPX` | **[3M Parent / 人間 Lock]** `LED_SYS` RGB LED（`(58.5, 4.5)`） |
| `R501` | **`R1101`** | — | `0R 0805` | `JP_PWR_LED` 省電力ジャンパ |
| `R502` | **`R1102`** | — | `2.2k 1%` | `LED_SYS` Green 電流制限抵抗 |
| `R503` | **`R1103`** | — | `1k 1%` | `LED_SYS` Blue 電流制限抵抗 |
| `R504` | **`R1104`** | — | `5.1k 1%` | `LED_SYS` Red 電流制限抵抗 |
| `R507` | **`R1105`** | — | `10k 1%` | `LED_SYS` Red ゴースト防止ブリード抵抗 |
| `NT501` | **`NT1101`** | — | `ADX_RED_150_025` | `USB_POW_VBUS_LED` 幹線分岐入口 |
| `NT502` | **`NT1102`** | — | `ADX_RED_150_025` | `VBUS_PROT_LED_SYS` 幹線分岐入口 |

### S12: `S12_LED_DRV_Q501`（2 点 — 親: `Q1201`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `Q501` | **`Q1201`** | — | `AO3400A` | **[3M Parent]** `LED_SYS` Blue ローサイド MOSFET（`EE=01` 固定） |
| `R508` | **`R1201`** | — | `100k 1%` | `Q1201` ゲートプルダウン |

### S13: `S13_LED_MCU`（4 点 — 親: `LED1301`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `LED502` | **`LED1301`** | — | `HVRTB-3433EPX` | **[3M Parent / 人間 Lock]** `LED_MCU` Amber LED（`(43.5, 4.5)`） |
| `R505` | **`R1301`** | — | `1k 1%` | `LED_MCU` Red 側電流制限抵抗 |
| `R506` | **`R1302`** | — | `2.2k 1%` | `LED_MCU` Green 側電流制限抵抗 |
| `NT503` | **`NT1301`** | — | `ADX_RED_150_025` | `VBUS_PROT_LED_MCU` 幹線分岐入口 |

### S14: `S14_LED_DRV_Q502`（2 点 — 親: `Q1401`）

| Old Ref | New Ref | Tag | 種別 / 値 | 役割 ＆ タグ選定根拠 |
| :--- | :--- | :---: | :--- | :--- |
| `Q502` | **`Q1401`** | — | `AO3400A` | **[3M Parent]** `LED_MCU` Amber PWM ローサイド MOSFET（`EE=01` 固定） |
| `R509` | **`R1401`** | — | `1k 1%` | `Q1401` ゲート直列電流制限抵抗 |

---

## 3. 影響範囲インベントリ（全ファイル・全ツール棚卸し）

### 3.1 PBP 規約・共通ライブラリ（2 ファイル）
1. `hardware/pbp/pbp_rules.md` ＆ `hardware/pbp/README.md`: [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md) への正式参照追加（PBP v3.1 反映）。
2. `hardware/library/reducer_pad/tools/sync_reducer_pads.mjs:291`: 未登録警告正規表現 `/^NT\d+/i` → `/^(?:[A-Z]_)?NT\d+$/i` へ更新（コア認識自体は `ADX_Type=ReducerPad` ベースのため既に互換済）。

### 3.2 `CORE-U_v3/scripts/` ツール群（10 スクリプト）

| スクリプト | 修正内容 |
| :--- | :--- |
| `check_sheets_static.py:99` | `startsWith("NT")` を `^(?:[NK]_)?NT\d{4}$` へ更新 ＋ **新記名規約チェッカ**（`<PP>` ページ一致・親 `EE=01`・タグ除去ベース一意性）を追加 |
| `build_schematic.mjs:1006` | BOM リーク検査正規表現を `/(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b\|ADX_RED_\|ADX_STAR_/i` へ更新 |
| `generate_final_bom.py:32` | 同上の BOM リーク正規表現更新 ＋ 特記事項内の旧 Ref 4 件更新 |
| `generate_top_block_diagram.py:96` | `NT` 判定正規表現更新 |
| `generate_net_rules.py` | `topology_and_dfm_constraints` 内の Ref 46 件を新 Ref へ更新 |
| `generate_preplace_plan.py` | 全 74 Ref 座標マップ・ボディ外接矩形特例（`CN1001, J0301, J0601`）・`COPPER_STUB_PAIRS`（`N_NT0101/N_NT0102 <-> U0101`）・`NT` 判定（L276/L282）を更新 |
| `inspect_pcb_footprints.mjs` | サマリー表示リスト＆ `NT` フィルタ（L221）更新 |
| `render_ratsnest_views.py` | ハイライト Ref ＆ `NT` 判定（L175）更新（`K_*` を強調色表示するオプションも可） |
| *(新規)* `scripts/reorg_v13_refs.py` | マッピング JSON（SSOT）から 14 頁 `sheet.json` ＋ ドキュメント参照を決定論一括変換するツール |
| *(新規)* `scripts/apply_v13_rename_easyeda.mjs` | 統合プロジェクト SCH Designator を **in-place 更新 → `importChanges()` → 座標/Lock/8858 禁止エリア検証** する安全同期ツール |
| *(新規)* `scripts/verify_v13_rename_equivalence.py` | v1.2 vs v1.3 の **ネットリスト全単射 100% 等価性・BOM 完全一致・0 リーク・5 Lock/8 禁止エリア維持** を自動証明する検証器 |

*(※ `update_integrated_v12.mjs`, `p3_p4_sync_v12_pcb.mjs`, `p5_0_apply_*.mjs` は v1.2 以前の歴史スクリプトのためアーカイブ扱いとし、v1.3 用クリーンなスクリプトで実行する)*

### 3.3 プロジェクト成果物（`1_` 〜 `5_`・`plan/`・`report/`）

| 階層 | 更新対象 | 変更方針 |
| :--- | :--- | :--- |
| **Phase 1** (`1_architecture/`) | `architecture_contract.md`, `parent_pages_manifest.json` | 14 親 Ref・14 `NT*` Ref を新記名へ更新 |
| **Phase 2** (`2_pages/S01..S14/`) | 各頁 `sheet.json`, `README.md`, `schematic.png`, `bom.csv`, `netlist.json`, `netlist_verify.json`, `drc.json`, `placed_pins.json` | 14 頁 `sheet.json` を機械変換 → 単独 SCH 再描画＆再検証（`errors=0`, `0 NT* leak`） |
| **Phase 3** (`3_nets/`) | 統合 `.eprj3` 14 回路図、`net_inventory.json`, `net_rules.json`, `final_bom.csv`, `bom_lock.md`, `net_review.md`, `README.md`, `cross_page_audit.md` | 統合 SCH `strictPass=true`・全再生成・R9 `14/14 [FRESH]` 更新 |
| **Phase 4** (`4_preplace/`) | 統合 `.eprj3` PCB、`preplace_plan.json`, `footprint_metrics.json`, `preplace_report.json`, `README.md`, ラッツネスト PNG | 5 人間 Lock 誤差 `0.000 mm` 維持・8 禁止エリア維持・62 ネット/244 パッド 0 ブロッカ確認 |
| **Phase 5** (`5_route/`) | `README.md`, `routing_instruction.md`, `routing_log.md` | 新 Ref 反映 ＋ P0 試行トラック 36 本の扱い確定後にクリーン再スタート |
| **横断** (`plan/`, `report/`) | `plan/freeze_ledger.md`, `report/top_block_diagram.md`, `report/pcb_layout_and_assembly_guide.md` | v1.3 改版履歴・新ブロック図更新（**既存 `approval.md` は R10 厳守で一切無編集**） |

---

## 4. 段階的実装手順（安全実行フロー）

### Step 0: 事前バックアップ ＆ マッピング SSOT 固定
1. `outputs/v12_baseline/` へ現在の 14 頁 `netlist.json`、`3_nets/final_bom.csv`、および **ライブ PCB の全 74 部品座標・回転・`locked`・8 禁止エリアのスナップショット** を保存する（等価検証の比較正本かつ完全ロールバック保険）。
2. 第 2 節の承認済み 74 件マッピングを `plan/v1_3_ref_map.json` として書き出し、以降の全スクリプトの単一正本（SSOT）にする。

### Step 1: PBP 規約 ＆ ツール先行アップデート
1. `hardware/pbp/pbp_rules.md` / `README.md` と `sync_reducer_pads.mjs:291` を更新。
2. `CORE-U_v3/scripts/` の静的チェッカ・BOM リーク検出・各種ジェネレータを新記名規則対応へ更新。

### Step 2: Phase 1 & Phase 2（14 ページ `sheet.json` 変換 ＆ スタンドアロン再描画）
1. `scripts/reorg_v13_refs.py` で全 14 頁 `sheet.json`（部品 Ref・ピン接続・テキスト注釈）を機械変換。
2. `check_sheets_static.py` を実行し、**新記名規約 74/74 PASS・静的エラー 0** を確認。
3. 14 ページを単独 EasyEDA CLI セッションで再描画し、`schematic.png`, `bom.csv`, `netlist.json`, `netlist_verify.json`, `drc.json`, `placed_pins.json` を再生成（`errors = 0`・`0 NT* BOM leak`・CLI セッション正常終了）。
4. 各頁 `README.md` の Ref 記載を更新。

### Step 3: Phase 3 & Phase 4（統合プロジェクト `Sandbox_ADX_CORE_U_v3_INTEGRATED` 安全同期）
> [!TIP]
> **EasyEDA Pro `uniqueId` 維持による無破壊 PCB リネーム戦略**
> 統合プロジェクトの 14 回路図シート上の各部品について、削除再配置ではなく **`sch_PrimitiveComponent.modify()` で `designator` プロパティのみを in-place 書き換え** する。これにより各部品の `uniqueId` が維持され、続く `pcb_Document.importChanges()` で **PCB 上の全 74 座標・回転・5 個の人間 Lock・8 箇所の 8858 禁止エリア・11 NetClass/DRC 設定を壊さずに Designator だけを 1:1 置換** できる。

1. ユーザー GUI セッション（`a21ec62d`）は未保存変更・競合防止のため、実行開始前に保存・一時クローズをご案内（または確認後に統合プロジェクトへ CLI 適用）。
2. 統合プロジェクトの 14 回路図へ `designator` in-place 更新を適用 → 統合 SCH DRC `strictPass = true (verbose = 0)`・統合 BOM CSV 0 リーク検証。
3. `importChanges()` 実行 → PCB 上の全 74 部品の Designator 置換・5 人間 Lock（`CN1001, J0301, J0601, LED1101, LED1301`）の `locked=true` ＆ 座標誤差 `0.000 mm`・8 禁止エリア・11 NetClass/DRC を読み戻し検証。
   - *(フォールバック: 万一 `importChanges()` で座標が動いた部品があれば、Step 0 スナップショットから自動復元＋再ロック)*
4. `sync_reducer_pads.mjs` で 14 個の Reducer Pad 形状・属性・DRC 0 を再確認。
5. （合意時）Phase 5A の試行 P0 トラック 36 本＋ビア 2 個をクリーン削除し、配線ゼロの Phase 4 完了状態へリセット。
6. `3_nets/`・`4_preplace/`・`5_route/`（`routing_instruction.md`, `routing_log.md` 含む）の全成果物を新 Ref で再生成。

### Step 4: 決定論的等価証明 ＆ 独立 Read-Only 監査（R3 / R9）
1. `scripts/verify_v13_rename_equivalence.py` を実行し、以下 6 項目を機械証明：
   - **ネットリスト全単射等価**: 62 ネットすべてについて、v1.2 接続ピン集合へ `v1_3_ref_map.json` を適用した結果 == v1.3 実出力ネットリストの接続ピン集合（差分 `0`）。
   - **BOM 完全一致**: LCSC 30 品番 × 合計 60 実部品の数量・単価・`0 NT* leak` が v1.2 と 100% 一致。
   - **記名規約 100% 適合**: 74/74 部品が `^(?:[NK]_)?[A-Z]{1,3}\d{4}$`・`<PP>` 一致・親 `EE=01`・タグ除去ベース一意。
   - **機構 Lock & 禁止エリア保護**: 5 個の人間 Lock `0.000 mm`・8 箇所の 8858 §3.1 禁止エリア 100% 維持。
   - **配線ルール & 出口窓**: 11 NetClass・0 Constraint Regions・62 ネット × 244 パッド 0 出口窓ブロッカ。
   - **R9 ハッシュ連鎖**: 全 14 頁 `sheet.json` SHA-256 鮮度 `14/14 [FRESH]`。
2. 独立 Read-Only サブエージェント（`research`）にて v1.3 クロスページ＆全単射等価監査を実施し、`3_nets/cross_page_audit.md` を更新（`FAIL: 0 / CLEARED`）。

---

## 5. 実行前のご確認事項（人間マネージャー判断ポイント）

本計画の実行に入る前に、以下 4 点の方針をご確認ください：

1. **全 74 部品マッピング ＆ `N_` / `K_` タグ割り当て（§2）**:
   - `K_` 2 点（`K_NT0801`, `K_NT0802`）、`N_` 19 点、無印 53 点の配分で問題ないか？（例：`S01` の `C0103` [2.2nF DVDT] や `R0105` [ILM] に `N_` を追加するか、現状のままシャープに絞るか）
2. **S12 / S14 ページフォルダ名の扱い**:
   - **案 A（推奨）**: `2_pages/S12_LED_DRV_Q501/`・`S14_LED_DRV_Q502/` のフォルダ名は既存 Git 履歴および凍結済み `approval.md`（R2 歴史的証跡不変性）維持のためそのまま残し、新プロジェクトから「フォルダ名にリファレンスを入れない」規約を適用する。
   - **案 B**: `S12_LED_DRV_SYS/`・`S14_LED_DRV_MCU/` へフォルダ名もリネームする（移行事実を `plan/freeze_ledger.md` へ記録）。
3. **既存 P0 試行配線（36 トラック＋2 ビア）の扱い**:
   - **案 A（推奨）**: v1.3 同期時に試行配線をクリーン消去し、新 Designator の配線ゼロ状態から Phase 5A（P0）を再スタートする。
   - **案 B**: 既存の 36 トラック＋2 ビアを残したまま Designator だけ置換する。
4. **独立監査の粒度**:
   - **案 A（推奨）**: 電気的 100% 等価を `verify_v13_rename_equivalence.py` で機械証明したうえで、独立 Read-Only サブエージェントによる **v1.3 一括クロスページ／リネーム等価監査**（`3_nets/cross_page_audit.md` 更新）を実施する。
   - **案 B**: 14 ページ個別の `audit.md` も全頁再実行する。
