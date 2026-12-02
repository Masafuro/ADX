<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 8: `8_UX/` — エンドユーザー UX 多角レビュー・利用体験設計・最終ドキュメント

- **状態**: **`Approved & Release Ready`**（`masafuro` チェック・承認済 `2026-12-02` — UX シルク改訂反映・製造パッケージ再検証全ゲート PASS・ユーザー/開発者ドキュメント完備・JLCPCB 発注用 3 点セット [release_jlcpcb/](../release_jlcpcb/) 出力完了）
- **目的**: 回路・配線・DRC の「設計者目線」から一度完全に離れ、**「初めて `ADX CORE-U v3` を手に取るユーザー（エンドユーザー・ファームウェア開発者・システム組込者）」の視点** で製品を多角的に点検し、ドキュメント・運用ガイド・および実基板シルクの最終磨き上げを行う。

---

## 1. 成果物一覧（`8_UX/` 完結）

| ファイル | 対象読者 | 内容 |
| :--- | :--- | :--- |
| [USER_GUIDE.md](USER_GUIDE.md) | エンドユーザー・組込者 | 3 つの動作モード、最初の 5 分間（`USB-COM = DATA ONLY` 注意）、LED ステータス＆eFuse 赤異常復帰手順、`R1101` ダークモード、8858 機構・安全ガイド、トラブルシュート FAQ |
| [DEVELOPER_REFERENCE.md](DEVELOPER_REFERENCE.md) | FW / SW 開発者 | CH342K デュアル COM 割当（`CH0=SerialUPDI(PA0)`, `CH1=UART(PB2/3)`）、`pymcuprog` / `megaTinyCore` 書き込み手順、ATtiny1616 全 21 ピン＆ADX-BUS 20P 完全対応表、ADC 電圧/電流換算式、C コードスニペット（PWM LED・USB 検知・USART 切替）、3.3V LDO 熱ガイドライン |
| [UX_SILK_DELTA.md](UX_SILK_DELTA.md) | 設計・製造管理 | Phase 8 UX 検討に伴う Top/Bottom シルク改訂 Before/After 記録、銅箔ロック不変（`1c21f18b`）・DRC `0`・`verify_reducer_pads.py` 7/7・製造ゲート 11/11 再検証証跡 |

---

## 2. 5 つの UX 視点レビュー結果サマリー

| # | UX 視点 | 抽出した核心課題 | 実施した対策（シルク ＆ ドキュメント） |
| :-: | :--- | :--- | :--- |
| **1** | **開封・初回結線** | `USB-COM` だけ PC に挿すとポートは出るが電源が入らず「初期不良？」と誤認する | 表面＆裏面に **`DATA ONLY`** / **`5V 2A IN`** を明記 ＋ [USER_GUIDE.md](USER_GUIDE.md) §2 に最優先注記 |
| **2** | **状態視認性（LED）** | どの LED がマイコン制御でどのピンか、赤点灯時に何をすればよいか分かりにくい | 表面に **`MCU LED (PB4)`** / **`SYS LED (G/B/R)`**、裏面に **`PB4 (PIN10/TCA0)`**・**`COM(CYAN/PB5)`**・**`[G] 5V PWR LED`** を明記 ＋ 復帰手順表を整備 |
| **3** | **物理・機構・安全** | 8858 レール・M3 座面・20P IDC 向き・2A 時発熱・`R1101` 除去の影響 | [USER_GUIDE.md](USER_GUIDE.md) §4–5 に安全・機構・ダークモード手順を集約 |
| **4** | **開発者 Bring-Up** | CH342K で 2 つ出る COM のどちらが UPDI か、ADC 換算係数・PORTMUX が暗記不能 | 裏面シルクに **`CH0:UPDI(PA0) CH1:UART(PB2/3)`** および **`PA7: ISENSE 1.0V/A \| PA5: VSENSE 0.5V/V`** を刻印 ＋ [DEVELOPER_REFERENCE.md](DEVELOPER_REFERENCE.md) に全表＆C コード掲載 |
| **5** | **シルク最終差分** | 改訂に伴う銅箔・DRC・製造データの退行リスク | 冪等スクリプトで再出力し、銅箔ロック `1c21f18b` 100% 不変・DRC `0`・`verify_reducer_pads.py` 7/7・製造ゲート 11/11・実 Gerber 目視（[silk_top_gerber.png](../7_silk/silk_top_gerber.png) / [silk_bottom_gerber.png](../7_silk/silk_bottom_gerber.png)）完了 |
