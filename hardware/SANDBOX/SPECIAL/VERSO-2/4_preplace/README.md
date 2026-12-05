# VERSO-2 Gate 4 (`4_preplace`) — プレ配置 ＆ 協調レビューパッケージ

- **対象プロジェクト**: `Sandbox_VERSO2_INTEGRATED`（EasyEDA Pro 4.1.105）
- **基板外形 ＆ 層構成**: **`64.0 × 110.0 mm`** / **4 層**（JLCPCB `JLC04161H-7628`, `1.6 mm`, `1 oz`、片面 Top 実装）
- **配置フットプリント**: **127 / 127**（実部品 `124` ＋ `NT*` リデューサ `3`：`N_NT0101`, `N_NT0801`, `N_NT0802`）
- **Gate 4 不変条件**: 銅配線 `0` 本・ビア `0` 個・ベタ `0` 面・**ライブ非接続 PCB DRC エラー `0` 件**・Gate 3 ルール完全保持（NetClass `16/16`・DiffPair `4/4`・`Constraint Region = 0`）
- **独立 Read-Only 監査**: **`VERDICT: PASS`（`FAIL: 0` / `WARN: 0`）** — [audit.md](audit.md)

---

## 1. フロアプラン構造（下辺 USB-C → 上辺 V/Ω・COM の一本道フロー）

| ゾーン | Y 範囲 (mm) | 主構成要素 | 設計意図 |
| :--- | :---: | :--- | :--- |
| **Zone H (`HOST_OTG`)** | `0.0 .. 21.5` | `J0101` (USB-C, **Human-Locked `(32.0, 6.4, 0°)`**), `U0201` (USBLC6), `U0301` (TPS2553), `N_NT0101`, `R0401/02` | `J0101` を基板下辺内へはみ出しゼロで収めつつ、`J0101 → U0201 → R0401/02 → U0401` のゼロスタブ・ゼロ交差直線フローと十分な周辺クリアランスを確保（`TOPO-03`）。 |
| **Zone B (絶縁バリア)** | `22.0 .. 28.0` | `PS0501` (`B0505S-1WR3` SIP-4), `U0401` (`ADuM3160` SOIC-16W) | 全 4 層 **`6.00 mm`** 銅禁止領域（実測銅間 `7.099 mm`）。`PS0501` ピン 2–3 間は `Y=[24.85, 25.15]` の `0.30 mm` 禁止スリットでノッチ分割（`TOPO-01`）。 |
| **Zone P (絶縁電源)** | `31.0 .. 51.0` (左) | `N_C0503`, `D0501` (`SMAZ5V6`), `FB0501`, `U0601` (`3V3_DIG`), `U0701` (`3V3_ANA`), `TP0501/0601/0701` | `3V3_DIG` は右の MCU へ、`3V3_ANA` は左端静粛コリドーを直上しアナログ段へ供給。 |
| **Zone C (MCU ＆ UX)** | `36.0 .. 62.0` (中〜右) | `U0801` (`RP2354A` `rot=180`), `N_NT0801/02`, `L0801`, `N_C0805/06/11/12`, `Y0901` (`12MHz`), `TP0801..06`, `LED0801/02`, `BZ0801`, `SW1001` | `U0801` 下辺＝USB＋SMPS、右辺＝`SPI_ADC`、上辺＝12MHz 水晶（ゼロ交差 `14.1 mm`）＋ 2.54 mm ピッチ 4-pad SWD。ブザー・BOOTSEL を右辺配置。 |
| **Zone A1 (24-bit ADC)** | `67.0 .. 78.0` (中右) | `U1101` (`ADS131M04` `rot=180`), `C1106..08`, `N_C1105` | 下辺＝`SPI_ADC`（`Y0901` 東側を非交差直上）、上辺＝アナログ入力直結（`C1106..08` ピン直近 `2.79–3.87 mm`、`TOPO-05`）。 |
| **Zone A2–A4 (2 端子 AFE)** | `68.5 .. 108.7` | `J1201` (**Human-Locked `(32.0, 104.5, 180°)`**), `D1202` (`180°` 整合), 右＝`R1201/02` 1MΩ 分圧＋`D1201/1301`、左＝`R1401/02` 2kΩ 1W×2＋`U1401`＋`D1501`＋`U1701`/`U1801`/`U1601` | 上辺中央の `J1201`（3D 実機確認で電線挿入口を上辺向きへ `180°` 回転・ロック済）直下に `D1202` を `180°` 整合配置し、`J1_V_OHM` を `D1202` 下側で左＝抵抗保護系・右＝高圧分圧系へゼロ交差 T 分岐。 |

---

## 2. 定量検証サマリ

- **最小 3D ボディ / パッド間隔**: `0.751 mm`（計画スクリプト基準、`R0301↔U0301` 実パッド基準 `0.568 mm`、全 127 部品衝突 `0` 件）
- **M2.5 取付穴**: 4 隅 `(4.5, 4.5)`, `(59.5, 4.5)`, `(4.5, 105.5)`, `(59.5, 105.5)`（`Ø2.70 mm` NPTH + `R=3.2 mm` ロック済 Prohibit、最近接部品 `10.685 mm`）
- **主要 `TOPO` 実測値**:
  - `TOPO-01`: バリア違反 `0`、ドメイン違反 `0`、一般部銅間 `7.099 mm >= 6.0 mm`
  - `TOPO-02`: `L0801 → P48 = 3.13 mm`、`N_C0811.P1 → P23 = 3.10 mm`、`XTAL_XIN = 5.11 mm`、`XTAL_XOUT = 6.91 mm <= 10.0 mm`（`XTAL_12M` 総 MST `14.1 mm`）
  - `TOPO-03/04`: `USB_DIFF_HOST` 総 MST `25.2 mm`、`USB_DIFF_ISO` 総 MST `26.7 mm`（全対ゼロ交差）
  - `TOPO-05`: `C1106/07/08 → U1101 = 2.90 / 2.79 / 3.87 mm`、`ANA_HV_60V` 総 MST `42.7 mm`
- **全 71 非 GND ネット総 MST 長**: **`1,045.8 mm`**（GUI 調整前より `-11.5 mm` 短縮）

---

## 3. 成果物一覧 ＆ 目視確認ファイル

- [preplace_full.png](preplace_full.png) — EasyEDA Pro 2D ネイティブ基板ビュー（外形・7 ロック禁止領域・実シルク確認用）
- [preplace_ratsnest_sig.png](preplace_ratsnest_sig.png) — 全 71 非 GND ネット NetClass 別カラー MST ラッツネスト全体図
- [preplace_zoom_blocks.png](preplace_zoom_blocks.png) — 4 ブロック拡大詳細図（Top HV/AFE・ADS131M04・MCU/SMPS/XTAL・HOST/ISO バリア）
- [preplace_plan.json](preplace_plan.json) — 決定論的配置計画 SSOT（R9 18 シート SHA-256 付）
- [preplace_report.json](preplace_report.json) — EasyEDA Pro ライブリードバック ＆ DRC 検証証跡
- [footprint_metrics.json](footprint_metrics.json) — 全 127 フットプリント / 386 パッド幾何メトリクス
- [audit.md](audit.md) — 独立 Read-Only 監査レポート（`PASS`, `FAIL: 0, WARN: 0`）

---

## 4. 人間ディレクター協調微調整手順（任意）

EasyEDA Pro GUI 上で部品位置や向きを直接微調整したい場合は、配置移動＋保存後に下記コマンドで差分を安全に吸い上げられます（`sync_preplace_from_gui.mjs` はユーザー GUI タブを閉じずに Read-Only で座標を取得します）。

```bash
node hardware/SANDBOX/SPECIAL/VERSO-2/scripts/sync_preplace_from_gui.mjs
```

問題なければ **`hardware/SANDBOX/SPECIAL/VERSO-2/4_preplace/approval.md`** にて G4 凍結をご承認ください。承認後、G5（`5_route/` 配線フェーズ）へ進行します。
