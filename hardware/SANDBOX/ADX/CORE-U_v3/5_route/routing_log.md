<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 5 配線作業記録書（全 61 非 GND ネット チェックリスト）— `ADX CORE-U v3`（v1.3）

- **対象基板**: `Sandbox_ADX_CORE_U_v3_INTEGRATED`（8858 / 2 層 `FR4-TG155` `1.6 mm` `1oz` OSP）
- **参照指示書**: [routing_instruction.md](routing_instruction.md)（P0〜P5 優先順位・トポロジ・3 大聖域規約）
- **対象範囲**: 非 GND 全 **61 ネット** の配線完了 ＋ 全 **14 点 `NT*`** の橋接銅同期（`GND` 1 本は Phase 6 `6_finish/` で一括接続）

---

## 1. 進捗サマリー（Tier 別）

| 優先 | グループ | 完了 / 総数 | レイヤー方針 | ステータス |
| :-: | :--- | :-: | :-: | :-: |
| **P0** | 2A 電力幹線 ＆ 大電流ピン出口 | `0 / 7` | Top `[1]` のみ | 未着手 |
| **P1** | USB 差動対 ＆ 4 線ケルビン | `0 / 4` | Top `[1]` のみ | 未着手 |
| **P2** | 精密アナログ・狭小 IC 電源・高 Z 保護直近 | `0 / 12` | Top `[1]` 優先 | 未着手 |
| **P3** | 3.3V 電源幹線 ＆ USB-COM 局所電源 | `0 / 3` | Top 主体 | 未着手 |
| **P4** | ADX-BUS v5.0 ＆ MCU デジタル通信 | `0 / 15` | Top 主体 | 未着手 |
| **P5** | 低速 LED・PWM・異常通知・CC・長尺 DC 支線 | `0 / 20` | Top / Bottom 可 | 未着手 |
| **合計** | **非 GND 配線対象ネット** | **`0 / 61`** | — | **未着手** |
| **同期** | **14 点 `NT*` Reducer Pad 台形橋接銅** | `0 / 14` | `sync_reducer_pads.mjs` | 未実行 |

---

## 2. ネット別 配線チェックリスト（P0 → P5）

> **記入ルール**：配線完了後に `[x]` をチェックし、必要に応じて末尾 `実績:` に手法（手配線 / Auto）や Bottom ホップ長（例：`手配線, Topのみ` / `Auto, Bot 2.5mm`）を記入してください。

### P0：2A 電力幹線 ＆ 大電流ピン出口（7 本 — Top `[1]` 限定・手配線推奨）

- [x] **#01 `USB_POW_VBUS_A9`** (`POWER_1A_PIN`, `0.70 mm`, Top限定) — `J0601.A9 → N_NT0601.2`（`N_NT0602` と対称最短） | 実績:
- [x] **#02 `USB_POW_VBUS_B9`** (`POWER_1A_PIN`, `0.70 mm`, Top限定) — `J0601.B9 → N_NT0602.2`（`N_NT0601` と対称最短） | 実績:
- [x] **#03 `USB_POW_VBUS_U101`** (`POWER_U101_PIN`, `0.30 mm`, Top限定) — `N_NT0101.2 → U0101.5`（`<= 0.40 mm` 一直線スタブ厳守） | 実績:
- [x] **#04 `VBUS_EFUSE_U101`** (`POWER_U101_PIN`, `0.30 mm`, Top限定) — `U0101.6 → N_NT0102.2`（`<= 0.40 mm` 一直線スタブ厳守） | 実績:
- [x] **#05 `USB_POW_VBUS`** (`POWER_2A`, `1.50 mm`, Top限定) — `N_NT0601/N_NT0602 → N_D0601 → C0601 → N_C0101 → N_NT0101` 直列＋`NT1101`/`NT0103` 分岐 | 実績:
- [x] **#06 `VBUS_EFUSE`** (`POWER_2A`, `1.50 mm`, Top限定) — `N_NT0102 → N_C0102 → R0801.1`＋`R0801.1` 内縁から `K_NT0801.1` 独立引出し | 実績:
- [x] **#07 `VBUS_PROT`** (`POWER_2A`, `1.50 mm`, Top限定) — `R0801.2 → D0701 → CN1001.17-20` 直列＋`R0801.2` 内縁 `K_NT0802.1`＋`NT0701/NT0804/NT1102/NT1301` | 実績:

### P1：USB 差動対 ＆ 4 線ケルビン（4 本 — Top `[1]` 限定・手配線必須・Bottom 聖域 ①②）

- [x] **#08 `USB_COM_DP`** (`USB_DIFF_FS`, `0.25 mm / gap 0.15 mm`, Top限定) — `J0301.A6/B6 → U0401.1 → U0401.6 → U0201.1` 直進・スタブ 0 | 実績:
- [x] **#09 `USB_COM_DN`** (`USB_DIFF_FS`, `0.25 mm / gap 0.15 mm`, Top限定) — `J0301.A7/B7 → U0401.3 → U0401.4 → U0201.2` 直進・等長差 `<= 2 mm` | 実績:
- [x] **#10 `VBUS_EFUSE_SNS`** (`ANALOG_SENSE`, `0.20 mm`, Top限定) — `K_NT0801.2 → U0801.4`（`VBUS_PROT_SNS` と対称・等長並走） | 実績:
- [x] **#11 `VBUS_PROT_SNS`** (`ANALOG_SENSE`, `0.20 mm`, Top限定) — `K_NT0802.2 → U0801.5`（`VBUS_EFUSE_SNS` と対称・等長並走） | 実績:

### P2：精密アナログ・狭小 IC 電源・高 Z 保護直近（12 本 — Top `[1]` 優先）

- [x] **#12 `VBUS_ISENSE`** (`ANALOG_SENSE`, `0.20 mm`, Top貫通推奨) — `U0801.6 → U0901.8`（`U0901` 外 `>= 0.35 mm` 離隔） | 実績:
- [x] **#13 `VBUS_VSENSE`** (`ANALOG_SENSE`, `0.20 mm`, Top貫通推奨) — `R0802.2/R0803.1/C0802.1 → U0901.6`（`U0901` 外 `>= 0.35 mm` 離隔） | 実績:
- [x] **#14 `ADX_P01_AIN`** (`SIG_STD`, `0.20 mm`, Top優先) — `U0901.7 → CN1001.2`（PWM/USB/CLK から `>= 0.30 mm` 離隔） | 実績:
- [x] **#15 `3V3_MCU_VDD`** (`POWER_3V3_PIN`, `0.20 mm`, Top限定) — `N_NT0901.2 → U0901.4`（`~1 mm` 最短直結） | 実績:
- [x] **#16 `3V3_SENSE_V`** (`POWER_3V3_PIN`, `0.20 mm`, Top限定) — `N_NT0803.2 → U0801.3`（`~1 mm` 最短直結） | 実績:
- [x] **#17 `CH342_V3`** (`POWER_LOGIC`, `0.40 mm`, Top限定) — `N_C0202.1 → U0201.10`（最短直結） | 実績:
- [x] **#18 `EFUSE_EN`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `R0101.2 ↔ R0102.1 → U0101.1`（高 Z 最短直結） | 実績:
- [x] **#19 `EFUSE_OVLO`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `R0103.2 ↔ R0104.1 → U0101.2`（高 Z 最短直結） | 実績:
- [x] **#20 `EFUSE_ILM`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `U0101.9 → R0105.1`（最短直結） | 実績:
- [x] **#21 `EFUSE_DVDT`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `U0101.7 → C0103.1`（最短直結） | 実績:
- [x] **#22 `USB_COM_DET_IN`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `R0501.2 ↔ R0502.1 → U0501.2`（高 Z 最短直結） | 実績:
- [x] **#23 `MCU_USB_COM_DET`** (`HIGH_Z_PROT`, `0.20 mm`, Top優先) — `R0904.2 → U0901.9`（AUD-05 保護直後・最短直結） | 実績:

### P3：3.3V 電源幹線 ＆ USB-COM 局所電源（3 本 — Top 主体）

- [x] **#24 `VBUS_PROT_LDO`** (`POWER_LOGIC`, `0.40 mm+`, Top優先) — `NT0701.2 → N_C0701.1 → U0701.1`（直列・放熱重視） | 実績:
- [x] **#25 `3V3`** (`POWER_LOGIC`, `0.40 mm`, Top主体) — `U0701 → N_C0702 → N_C0801/N_NT0803 → N_C0902/N_C0901/N_NT0901 → N_C0501/U0501 → N_C0203/U0201`＋`R0901/R0902` | 実績:
- [x] **#26 `USB_COM_VBUS`** (`POWER_BRANCH`, `0.25 mm`, Top主体) — `J0301(A4/A9/B4/B9) → N_C0401/U0401.5 → N_C0201/U0201.4 → R0501.1` | 実績:

### P4：ADX-BUS v5.0 ＆ MCU デジタル通信（15 本 — Top 主体・Auto-Route 好適）

- [x] **#27 `ADX_P02_CLK`** (`SIG_STD`, `0.20 mm`) — `U0901.2 → CN1001.4`（アナログ線から離隔） | 実績:
- [x] **#28 `ADX_P03_DE`** (`SIG_STD`, `0.20 mm`) — `U0901.5 → CN1001.6` | 実績:
- [x] **#29 `ADX_P04_TX`** (`SIG_STD`, `0.20 mm`) — `U0901.20 → CN1001.7` | 実績:
- [ ] **#30 `ADX_P05_RX`** (`SIG_STD`, `0.20 mm`) — `U0901.1 → CN1001.8` | 実績:
- [ ] **#31 `ADX_P06_SCL`** (`SIG_STD`, `0.20 mm`) — `U0901.14 → CN1001.9` | 実績:
- [ ] **#32 `ADX_P07_SDA`** (`SIG_STD`, `0.20 mm`) — `U0901.13 → CN1001.10` | 実績:
- [ ] **#33 `ADX_P08_CS`** (`SIG_STD`, `0.20 mm`) — `U0901.18 → CN1001.12` | 実績:
- [ ] **#34 `ADX_P09_MOSI`** (`SIG_STD`, `0.20 mm`) — `U0901.17 → CN1001.13` | 実績:
- [ ] **#35 `ADX_P10_MISO`** (`SIG_STD`, `0.20 mm`) — `U0901.16 → CN1001.14` | 実績:
- [ ] **#36 `ADX_P11_SCK`** (`SIG_STD`, `0.20 mm`) — `U0901.15 → CN1001.15`（`ANALOG_SENSE` から `>= 0.35 mm` 離隔） | 実績:
- [ ] **#37 `MCU_UPDI`** (`SIG_STD`, `0.20 mm`) — `U0201.9/D0201.2 → R0901.2 → U0901.19` | 実績:
- [ ] **#38 `CH342_UPDI_TX`** (`SIG_STD`, `0.20 mm`) — `U0201.8 → D0201.1` | 実績:
- [ ] **#39 `MCU_USB_TX`** (`SIG_STD`, `0.20 mm`) — `U0901.12 → U0201.6` | 実績:
- [ ] **#40 `MCU_USB_RX`** (`SIG_STD`, `0.20 mm`) — `U0201.5 → R0902.2 → U0901.11` | 実績:
- [ ] **#41 `USB_COM_DET`** (`SIG_STD`, `0.20 mm`) — `U0501.4 → R0904.1 / R1201.1 → Q1201.1` | 実績:

### P5：低速 LED・PWM・異常通知・CC・長尺 DC 支線（20 本 — Top/Bottom 可・聖域回避）

- [ ] **#42 `MCU_LED_PWM`** (`SIG_STD`, `0.20 mm`) — `U0901.10 → R0903.1 → R1401.1`（`U0901` 外アナログから `>= 0.30–0.35 mm` 離隔） | 実績:
- [ ] **#43 `EFUSE_FLT_N`** (`HIGH_Z_PROT`, `0.20 mm`) — `U0101.3/4 → D0101.1 → LED1101.4 / R1105.2` | 実績:
- [ ] **#44 `Q502_GATE`** (`SIG_STD`, `0.20 mm`) — `R1401.2 → Q1401.1` | 実績:
- [ ] **#45 `LED_MCU_K`** (`SIG_STD`, `0.20 mm`) — `LED1301.1/4 → Q1401.3` | 実績:
- [ ] **#46 `LED_MCU_R_A`** (`SIG_STD`, `0.20 mm`) — `R1301.2 → LED1301.5` | 実績:
- [ ] **#47 `LED_MCU_G_A`** (`SIG_STD`, `0.20 mm`) — `R1302.2 → LED1301.6` | 実績:
- [ ] **#48 `LED_SYS_B_K`** (`SIG_STD`, `0.20 mm`) — `LED1101.3 → Q1201.3` | 実績:
- [ ] **#49 `LED_SYS_B_A`** (`SIG_STD`, `0.20 mm`) — `R1103.2 → LED1101.2` | 実績:
- [ ] **#50 `LED_SYS_G_JP`** (`SIG_STD`, `0.20 mm`) — `R1101.2 → R1102.1` | 実績:
- [ ] **#51 `LED_SYS_G_A`** (`SIG_STD`, `0.20 mm`) — `R1102.2 → LED1101.6` | 実績:
- [ ] **#52 `LED_SYS_R_A`** (`SIG_STD`, `0.20 mm`) — `R1104.2 → LED1101.5 / R1105.1` | 実績:
- [ ] **#53 `USB_POW_VBUS_DIV`** (`POWER_BRANCH`, `0.25 mm`) — `NT0103.2 → R0103.1 → R0101.1` | 実績:
- [ ] **#54 `USB_POW_VBUS_LED`** (`POWER_BRANCH`, `0.25 mm`) — `NT1101.2 → R1104.1` | 実績:
- [ ] **#55 `VBUS_PROT_DIV`** (`POWER_BRANCH`, `0.25 mm`) — `NT0804.2 → R0802.1` | 実績:
- [ ] **#56 `VBUS_PROT_LED_SYS`** (`POWER_BRANCH`, `0.25 mm`) — `NT1102.2 → R1101.1 → R1103.1`（長尺 DC・聖域回避） | 実績:
- [ ] **#57 `VBUS_PROT_LED_MCU`** (`POWER_BRANCH`, `0.25 mm`) — `NT1301.2 → R1302.1 → R1301.1`（最長 DC・聖域回避） | 実績:
- [ ] **#58 `USB_COM_CC1`** (`SIG_STD`, `0.20 mm`) — `J0301.A5 → R0301.1`（聖域 ① 非侵入） | 実績:
- [ ] **#59 `USB_COM_CC2`** (`SIG_STD`, `0.20 mm`) — `J0301.B5 → R0302.1`（聖域 ① 非侵入） | 実績:
- [ ] **#60 `USB_POW_CC1`** (`SIG_STD`, `0.20 mm`) — `J0601.A5 → R0601.1`（`N_NT0602` 下を約 `3 mm` 極短 Bottom ホップ想定） | 実績:
- [ ] **#61 `USB_POW_CC2`** (`SIG_STD`, `0.20 mm`) — `J0601.B5 → R0602.1`（`N_NT0601` 下を約 `3 mm` 極短 Bottom ホップ想定） | 実績:

### 除外（Phase 6 `6_finish/` へ引継ぎ）：GND 基準プレーン（1 本）

- [ ] **#62 `GND`** (`GND_PLANE`, 61 パッド) — **Phase 5 では配線しない（`Ignore Network` 指定）**。Phase 6 で Bottom 全面 GND ベタ＋直近ビア＋サーマルビア＋スティッチングビアにて一括接続。

---

## 3. 全 14 点 `NT*` Reducer Pad 橋接銅同期 ＆ Phase 5 完了チェック

- [ ] `sync_reducer_pads.mjs` 実行済（全 14 点 `NT0103/N_NT0101/N_NT0102/NT0701/N_NT0601/N_NT0602, K_NT0801/K_NT0802/N_NT0803/NT0804, N_NT0901, NT1101/NT1102/NT1301` の `isBridgingCopper: true` 台形銅箔生成・`Persisted: 14/14`）
- [ ] 非 GND 未配線（Airwire）：**`0` 件**（未接続は `GND` のみ）
- [ ] Bottom 3 大聖域（`USB_DIFF_FS`, `R0801/U0801` ケルビン, `U0101`/`U0901` 直下）の Bottom 跨ぎ：**`0` 本**
- [ ] `U0101.5/6`–`N_NT0101/N_NT0102` スタブ長 `<= 0.40 mm` 維持確認済
- [ ] Live PCB DRC（非 Connection エラー）：**`0` 件**
- [ ] AI ライブレビュー完了 → `5_route/approval.md` にて Phase 5 **`Frozen`** → Phase 6 (`6_finish/`) へ移行

---

## 4. 作業セッション履歴（Work Session Log）

| 日時 | 担当 | 実施範囲（Priority / ネット） | 手法 | 非 GND 残未配線 | 非 Conn DRC | 所見・気づき |
| :--- | :-: | :--- | :-: | :-: | :-: | :--- |
| `2026-12-01` | AI | v1.2 4 点 `NT*` 設置・74 配置・出口ブロッカー 0 証明・指示書＆記録書作成 | Prep | `61 / 61` | `0` | 準備完了（配線開始前） |
| | | | | | | |
