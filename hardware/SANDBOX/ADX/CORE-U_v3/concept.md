<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U PBP 開発実験 第 3 回（`CORE-U_v3`）

- **適用規約**: [hardware/pbp/pbp_rules.md](../../../pbp/pbp_rules.md)（PBP v3.0 標準）＋ 本プロジェクト実験特例（Phase 2 自律連続生成 ＆ バッチ人間検収）
- **ターゲット仕様（SSOT）**: [hardware/CORE-U/rev6/spec.md](../../../CORE-U/rev6/spec.md) / [ADX-BUS-SPEC-v5.0](../../../../docs/spec/ADX_PINOUT.md) / [8858 Form Factor](../../../../docs/ja/8858_formfactor.md)
- **共通ライブラリ**: [hardware/library/reducer_pad/README.md](../../../library/reducer_pad/README.md)（`adx_reducer_pad.elibz`）
- **部品 DB 資産**: [hardware/SANDBOX/ADX/CORE-U/parts_db/parts.sqlite](../CORE-U/parts_db/parts.sqlite)（33 品番・原本 PDF 一式）
- **開始日**: 2026-12-01

---

## 1. 第 3 回開発の目的（Why `CORE-U_v3`?）

第 2 回（`CORE-U_v2`）で確立した **PBP v3.0 共通標準**（[hardware/pbp/](../../../pbp/README.md)）を、初めて Phase 0 〜 Phase 5B（実機 JLCPCB PCBA 試作発注レディ）まで全工程通して実戦実証する第 1 号プロジェクトである。

### 今回挑戦する 4 つの柱
1. **真の `One Net, One Rule` の初実証（`ADX Reducer Pad` 全面投入）**
   - 2A 主幹線（`USB_POW_VBUS` / `VBUS_EFUSE` / `VBUS_PROT`）から細線支線が分岐する全入口へ標準 Reducer Pad（`NT101`〜`NT503`・計 8 点、`addIntoBom = false`）を配置し、`POWER_2A` の `minWidth >= 1.20 mm`（妥協ゼロ）を CAD リアルタイム DRC で 100% 強制する。
2. **Phase 2「自律連続生成（ハードアンドン付き）→ バッチ人間検収」の実証（PBP v3.1 候補）**
   - Phase 1 で 14 頁マニフェスト・NetPort 契約・`NT*` マップを人間と完全凍結した上で、Phase 2 は `S01 → S14` を人待ちなしで連続生成（各頁で静的検証 0・EasyEDA 描画・Netlist 一致・単独 DRC 0・`NT*` BOM 0 件・**別コンテキスト独立 PDF 監査 `FAIL = 0`** を通過し `Documented` 到達）。異常時は即アンドン停止し、全頁完了後に人間がまとめてバッチ検収・`approval.md` 凍結する。
3. **v2 横断監査（`cross_page_audit.md`）残存所見のクリーンアップ**
   - **`AUD-05` 解消**: `USB_COM_DET` → `ATtiny1616 PB5` 間に `10 kΩ` 直列保護抵抗（`R304`、`C25804` 既存 Basic、追加フィーダ `\$0`）を挿入し、FW 誤出力時のバス衝突を物理防止。
   - **`AUD-07` 解消**: `S05` 分圧抵抗 `R403 / R404` を `47 kΩ / 47 kΩ`（`C25819` 既存 Basic、追加フィーダ `\$0`）へ最適化し、`U401` `12 V` サージクランプ時も `U404.2` を `6.11 V < 7.0 V`（絶対最大定格未満）へ厳密収束。
   - **`AUD-08` 解消**: [hardware/CORE-U/rev6/spec.md](../../../CORE-U/rev6/spec.md) を現行確定構成（v0.7）へ同期。
   - **標準ビア径統一**: Phase 3 最初から全 NetClass の最小ビア穴径を JLCPCB 2 層標準無料枠（`>= 0.30 mm`）に統一。
4. **Stage 5A（人間実配線）→ Stage 5B（AI 完了監査・製造出図）のバトンタッチ初実証**
   - 2 層 `FR4-TG155` 1.6 mm 1oz OSP を継続して v2（AI 実配線）と直接比較しつつ、人間実配線＋`sync_reducer_pads.mjs`＋`verify_reducer_pads.py`＋汎用 PCB/Gerber/Drill 監査＋独立敵対監査で **`FAIL: 0 / WARN: 0` の完全 `PASS`** と JLCPCB 5 枚 PCBA 発注可能状態の達成を目指す。
