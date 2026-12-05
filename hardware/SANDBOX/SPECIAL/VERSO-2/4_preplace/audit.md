# VERSO-2 Gate 4 (`4_preplace`) 独立 Read-Only 監査レポート (ANDON v0.5)

- **監査実施**: Independent Auditor G4 Pre-Place（Read-Only Subagent `8ed3c715-ef03-41e0-bdbd-c8a0d95a4355`）
- **監査対象スナップショット**: `appliedAt = 2026-12-05T02:50:46.778Z`（Round 3 人間 GUI 調整同期版、`Sandbox_VERSO2_INTEGRATED`）
- **最終判定（Round 3 完了時点）**: **`VERDICT: PASS`（`FAIL: 0` / `WARN: 0`）**

---

## 1. 監査項目別サマリ（全項目 PASS）

| # | 監査項目 | 判定 | 独立検証による定量エビデンス |
| :-: | :--- | :---: | :--- |
| **a** | **R9 鮮度保証 (`source_sheets_sha256`)** | **PASS** | `project_ref.json` / `net_rules.json` / `net_inventory.json` / `preplace_plan.json` / `preplace_report.json` および実ファイル `2_pages/*/sheet.json` の **18/18 シート SHA-256 完全一致**（不一致 `0`）。 |
| **b** | **4 層スタックアップ ＆ メカ仕様** | **PASS** | 銅層数 `afterCopper == 4`（Top / Inner1 / Inner2 / Bottom）、基板外形 `64.0 × 110.0 mm`（`outlineOk: true`）、M2.5 NPTH 取付穴 **4/4**（`Ø2.70 mm`）、Multi-Layer 禁止領域 **7/7 ロック済**（絶縁バリア 3 領域 + M2.5 キープアウト `R=3.2 mm` 4 領域）。 |
| **c** | **Gate 4 無配線不変条件** | **PASS** | `copperTrackCount == 0`、`viaCount == 0`、`liveNonConnDrcErrorCount == 0`、`placeErrors == []`、`unroutedAirwireCount == 357`。 |
| **d** | **Gate 3 ルール完全保持** | **PASS** | `preservedNetClassCount == 16/16`、`preservedDiffPairCount == 4/4`、`Constraint Region == 0`。 |
| **e** | **フットプリント一致 ＆ ライブ座標精度** | **PASS** | **127/127** 配置済（実部品 `124` + `NT*` リデューサ `3`：`N_NT0101`, `N_NT0801`, `N_NT0802`）、全数 Top Layer（`layer == 1`）、計画値との最大誤差 **`dx = 0.000 mm`, `dy = 0.000 mm`, `drot = 0.000°`**。 |
| **f** | **3D ボディ / パッド衝突 ＆ 取付穴検査** | **PASS** | 全 127 部品の 3D ボディ＋パッド干渉 **`0` 件**（データシート外形、`BZ0801` 12×12 mm・`PS0501` 保守外形込、最小間隔 `0.568 mm` `R0301↔U0301`、`N_C0902↔Y0901` 等移動群 `>= 0.751 mm`）。M2.5 取付穴侵入 **`0` 件**（最近接部品 `10.685 mm`）。 |
| **g** | **`TOPO-01` ガルバニック絶縁（実パッド座標）** | **PASS** | 全 **386/386** パッド実測（バリア `Y = [22.0, 28.0]`）：<br>• 非 `PS0501` `HOST_OTG` 最大銅端 `Y = 21.451 mm < 22.0 mm`、非 `PS0501` `ISO_MEAS` 最小銅端 `Y = 28.550 mm > 28.0 mm` → **実測銅間ギャップ `7.099 mm`（`>= 6.0 mm` 達成、違反 `0` 件）**。<br>• `PS0501`：`P1/P2` `Y = 21.191 / 23.731`（銅上端 `24.631 < 24.85`）、`P3/P4` `Y = 26.271 / 28.811`（銅下端 `25.371 > 25.15`）、SIP-4 ピッチ `2.540 mm`、Prohibit 領域重複 `0`。<br>• バリア跨ぎ部品は **`PS0501` と `U0401` の 2 点のみ**。 |
| **h.2** | **`TOPO-02` `RP2354A` SMPS ＆ 12MHz 水晶** | **PASS** | `L0801.P1 → U0801.P48 (VREG_LX) = 3.13 mm`、`L0801.P2 → N_C0806 = 2.89 mm`、`R0801 → U0801.P46 = 3.17 mm`、`N_C0811.P1 (DVDD) → U0801.P23 = 3.10 mm`、`XTAL_XIN = 5.11 mm`、`XTAL_XOUT = 6.91 mm <= 10.0 mm`（ゼロ交差、`XTAL_12M` 総 MST `14.1 mm`）。 |
| **h.3** | **`TOPO-03` USB-C ESD フロースルー** | **PASS** | `J0101 → U0201 (rot=180) → R0401/02 → U0401 P6/P7` ゼロスタブ・ゼロ交差直線配置。`N_C0201 → U0201 P5/P2 = 3.79 / 3.54 mm`。 |
| **h.4** | **`TOPO-04` `ADuM3160` バイパス ＆ 終端** | **PASS** | `R0401..04` 直近配置（`2.51–3.40 mm`）、ISO 側 USB 差動対もゼロ交差。バイパス `N_C0401..06` 全数 `<= 6.60 mm`（`<= 10 mm` 達成）。 |
| **h.5** | **`TOPO-05` `ADS131M04` 静粛域 ＆ HV 分圧** | **PASS** | `U1101 (rot=180)` でアナログ北向き・SPI 南向きに完全分離。`C1106..08` 直近配置（`2.79–3.87 mm`）。HV 抵抗間隔 `R1201↔R1202 = 4.50 mm`、`R1401↔R1402 = 6.43 mm`。AFE/HV と SPI 最近接距離 `5.80 mm`。 |
| **h.6** | **`TOPO-06` `NT*` リデューサパッド** | **PASS** | `N_NT0101` / `N_NT0801` / `N_NT0802` 全 3 点を正規遷移点に配置、BOM 混入 `0` 件、`Constraint Region == 0`。 |
| **i** | **ビジュアル目視監査（3 枚）** | **PASS** | 人間 GUI ロック済の `J0101`（`(32.0, 6.4, 0°)` 基板内収まり・はみ出しなし）および `J1201`（`(32.0, 104.5, 180°)` 3D 端子上辺向き）→ `D1202`（`180°` ゼロ交差）→ `R1402`/`R1201` の対称分岐、7 ロック禁止領域、余裕ある `HOST_OTG` 配置を目視確認済。 |

---

## 2. Round 1 → Round 2 是正履歴

| ID | Round 1 指摘内容 | Round 2 是正処置 ＆ 確認結果 |
| :--- | :--- | :--- |
| **`WARN-1`** | `R0901` が `Y0901` 北側で `XTAL_XOUT` 経路長 `11.35 mm`・交差あり、`N_C0811` が `rot=0` で GND 側近接。 | `Y0901` を `rot=90°`・`R0901` を `rot=270°` で直線配置し `XTAL_XOUT = 6.91 mm`（ゼロ交差・総 MST `14.1 mm`）へ短縮。`N_C0811` を `rot=180°` へ回転し `DVDD → P23 = 3.10 mm` へ改善。**CLEARED** |
| **`WARN-2`** | `preplace_plan.json` の `keepout_r_mm: 4.0` と EasyEDA Pro 実禁止領域 `R=3.2 mm` のメタデータ差異。 | `keepout_r_mm: 3.2`（実禁止領域一致）＋ `placement_guard_r_mm: 4.0` へ同期。**CLEARED** |
| **Round 3 (GUI Sync)** | 人間ディレクターによる `J0101` の基板内移動・ロック（`(32.0, 6.4, 0°)`）および `J1201` の 3D 向き反転・ロック（`(32.0, 104.5, 180°)`）に伴う周辺最適化。 | 絶縁バリア・`PS0501`・`U0401` を `+2.0 mm` シフト（`Y = [22.0, 28.0]`）して `HOST_OTG` の余裕を確保、`D1202` を `180°` 合わせて `J1201→D1202→R1402/R1201` をゼロ交差化、`J0101`/`J1201` ロック保持。独立再監査 **`PASS (FAIL: 0 / WARN: 0)`**。 |

---

## 3. G5 配線フェーズへの引継ぎ事項（Informational）

1. **L2 プレーン切り欠き（`TOPO-02` / `TOPO-05`）**: `RP2354A` `MCU_VREG_LX` 直下および `499kΩ` 高圧分圧ノード（`R1201`/`R1202` `VDIV_HV_MID`）直下に Layer 2 `GND_ISO` 抜きを設けること。
2. **SMPS `CFILT` 独立 GND ビア**: `N_C0812` の GND は `N_C0805`/`N_C0806` PGND と共用せず `U0801` EP へ独立帰還すること。
3. **`SPI_ADC` vs `XTAL_12M` 保護**: `SPI_ADC` バスは `Y0901`/`N_C0901` の東側（`X >= 41 mm`）へ通線し、`>= 0.30 mm` ガード間隔と `Y0901` 直下無傷 L2 `GND_ISO` を維持すること。
4. **細ピンファンアウト（G3 `WARN-2` 引継）**: `U0801`（`0.201 mm`）および `U1101`（`0.363 mm`）ピンは NetClass `min_width` で引き出し後に標準幅へ拡幅すること（`Constraint Region = 0` 厳守）。
5. **G4 凍結後の部品ロック**: `4_preplace/approval.md` 承認後、G5 開始時に `HARD_MECH`（`J0101`, `J1201`）と `HARD_ISO`（`PS0501`, `U0401`）をロックすること。
