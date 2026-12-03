<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 8 検収パッケージ（`8_ux_silk/` — 多角 UX・両面シルク・ユーザーガイド）

- **状態**: **`Review Ready`**（人間マネージャーによる最終検収・`8_ux_silk/approval.md` 作成待ち）
- **実施日**: `2026-12-03`
- **対象プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（PCB UUID: `4a0de1a7f0ae4aa8`）
- **最終銅箔不変ハッシュ（G7 凍結基準）**:
  - 期待値: `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
  - G8 後実測: **`25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`**（**`copper_lock_unchanged: true` — 1 ビット改変なし**）
- **ライブ Total PCB DRC**: **`0` 件**（全ルール完全クリーン）

---

## 1. 成果物一覧

| ファイル | 内容 | 状態 |
| :--- | :--- | :-: |
| [ux_review.md](ux_review.md) | 4 ペルソナ（初見ユーザー／Bare PCB 手はんだ実装者／筐体組込エンジニア／FW・回路開発者）による多角 UX レビュー ＆ 両面シルク座標仕様 | 完了 |
| [silk_verification.json](silk_verification.json) | 銅箔不変 SHA-256 照合・Total PCB DRC `0` 件・Designator 仕分け数・シルクプリミティブ数の機械検証レポート（`gate_pass: true`） | **`PASS`** |
| [silk_top_only.png](silk_top_only.png) | Top Silkscreen（Layer 3）＋ Top Copper 単独実写ビュー | 目視検証済 |
| [silk_bottom_flipped.png](silk_bottom_flipped.png) | Bottom Silkscreen（Layer 4）＋ Bottom Copper **物理反転正視ビュー**（裏面から実基板を見た向き） | 目視検証済 |
| [silk_assembly_top.png](silk_assembly_top.png) | Top Silkscreen（Layer 3）＋ Top Assembly（Layer 9：`NT0201`/`NT0301` 退避確認）ビュー | 目視検証済 |
| [../USER_GUIDE.md](../USER_GUIDE.md) | ユーザー ＆ 開発者ガイド（`ADX-BUS v5.0` ピン配・LDO 熱ディレーティング・`47µF` 容量上限・`R0201/02` スニークパス注意・手はんだ熱制限・8858 機械仕様） | 完了 |
| [../scripts/run_phase8_ux_silk.mjs](../scripts/run_phase8_ux_silk.mjs) | 冪等 Gate 8 適用・検証・3 ビュー撮影スクリプト | 完了 |

---

## 2. 実施内容サマリ ＆ 自己視覚監査での即時改善

1. **Designator 仕分け（Bare PCB 手はんだ UX 最適化）**:
   - 実部品 **15/15 点**（`CN0101`, `J0201`, `J0401`, `U0301`, `N_C0301..03`, `R0301`, `R0201..04`, `R0401`, `LED0201`, `LED0401`）を **Layer 3（Top Silkscreen）** へ `0°` 正立・パッド＆ビア完全非重畳で配置（Designator 文字列非改変）。
   - 基板銅箔橋接デバイス **`NT0201`・`NT0301` の 2/2 点のみ Layer 9（Top Assembly）** へ退避し、手はんだ時に「何を載せるのか」と迷うリスクを完全排除。
2. **Top Silkscreen（Layer 3 — 試作計器フェース）**:
   - 初回レンダーの目視監査にて `CN0101` 左右マウント耳との重畳・`J0201` 枠接触を検知し、即座に第 2 パスで全面ブラッシュアップ：
     - `CN0101` 上部のクリア帯（`Y = 55.50〜57.37 mm`）へ **`CN0101` ＋ `ADX` ロゴ ＋ `PROTOTYPE CARD v1.1 | BUS v5.0 IO:3.3V` ＋ `VBUS 5V (4.5-5.5V)`** を一直線の計器ヘッダとして整列（左右耳・M3 コーナー干渉ゼロ）。
     - `J0201` 全 20 列 1:1 正立ピンラベル（`G P1 G P2 … 5V`）を `CN0101`・`J0201` 間の中心（`Y = 45.55 mm`）へ配置＋`CN0101.1` 直下に **`1 ▲`**。
     - Smart Zone の `LED0201 (5V)` / `LED0401 (3V)` カソード `K` 縦バー、`J0401` 左脇 `+3V3` / `GND`、左右翼 `SMD 1.27`、左行記号 `A`〜`M`、下辺 5.08 mm ピッチ列番号 `1, 3, 5, …, 25` を配置。
3. **Bottom Silkscreen（Layer 4 — 裏面リファレンス ＆ メモ面）**:
   - 実寸 1:1 `CN0101` 20P ピン配表（上端クリアランス `0.90 mm` 確保）＋ `ADX-BUS v5.0 (GPIO 3.3V / VBUS 5V)` ＋ `J0401` 裏面 **`3V3 (+)` / `GND (-)`** ＋ 下辺列番号 `1, 3, 5, …, 25`。
   - **裏面左翼（100% パッド・ビアゼロ平面）**: 油性ペン記入枠（`PROJ:` / `REV:` / `DATE:`）＋ 余裕高 `10.5 mm` の **`JLC ORDER / JLCJLCJLCJLC`** 隔離枠（文字欠けゼロ）。
   - **裏面右翼（100% パッド・ビアゼロ平面）**: `ADX` ロゴ ＋ 仕様／LDO ディレーティング／クレジット 4 行 ＋ `ARLE.cc` ロゴ（物理反転正視にて正常読取確認済）。
4. **G2/G3 独立監査申し送りの `USER_GUIDE.md` 完全収容**:
   - `U0301` 温度別連続電流上限・`4.5V` ドロップアウト目安・`3V3` 残余容量 `~42 µF` 上限・`R0201/R0202` 任意実装時スニーク電流（`0.57–0.76 mA`）・手はんだ熱制限（`CN0101` `+220℃/10s`, `LED` `300℃/3s/超音波洗浄厳禁`, `C29823` 実厚 `1.90 mm`）を網羅記載。

---

## 3. 人間マネージャー検収チェック項目（G8 凍結条件）

1. [silk_top_only.png](silk_top_only.png) / [silk_bottom_flipped.png](silk_bottom_flipped.png) / [silk_assembly_top.png](silk_assembly_top.png) の視認性・配置・向き・ロゴ品位に問題がないか。
2. [../USER_GUIDE.md](../USER_GUIDE.md) の内容（安全警告・ピン配・LDO 境界・手はんだ条件）に過不足がないか。
3. 問題なければ **`8_ux_silk/approval.md`** を作成・署名いただくことで Gate 8 を凍結し、最終 Gate 9（`9_release/`：Gerber/Drill 出図・`verify_reducer_pads.py`・定量バイナリ監査・独立 Read-Only PCB 監査 `pcb_audit.md`・`release_jlcpcb/` Bare PCB 発注パッケージ生成）へ進みます。
