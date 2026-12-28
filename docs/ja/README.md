<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX (Advanced Devices eXtended)

<p align="center">
  <strong>[ <a href="../../README.md">English</a> | 日本語 ]</strong><br>
  <a href="https://arle.cc">🌐 <strong>公式ブランドサイト (ARLE.cc)</strong></a> &nbsp;|&nbsp;
  <a href="https://hackaday.io/project/205547-adx-enclosure-native-modular-hardware-standard">🛠 <strong>Hackaday.io プロジェクト</strong></a>
</p>

<p align="center">
  <img src="../images/hero_no_photo.svg" alt="ADX: Build, Mount, and Run Your Board Anywhere." width="100%">
</p>

## Build, Mount, and Run Your Board Anywhere.

> **Open Board. Open Enclosure. Open Control.**  
> 基板を作って、箱に据え付けて、あらゆる物理空間と環境で動かし続けるためのオープン・モジュラーハードウェア規格（`8858` 筐体規格 ＋ `ADX-BUS v5.0`）。専用 IDE やクローズドな制御系に縛られず、人間にも AI にも開かれた運用を目指しています。

**ADX** は、グローバルハードウェアブランド **[ARLE.cc](https://arle.cc)**（長崎県佐世保市の組込開発ファーム「古川企画」発）が開発するオープンハードウェアエコシステムです。

---

## 目的別クイックナビゲーション

| やりたいこと | 主なドキュメント | リンク |
| :--- | :--- | :--- |
| 🚀 **フラッグシップ実機 `CORE-U v3` を使う** | 実機検証済コア（`ATtiny1616` + `CH342K` + eFuse + 電力計測）公式ハブ | [ADX CORE-U v3 ハブ](../../hardware/CORE-U/v3/README.md) |
| 🤖 **Open Control（CLI / MCP）を試す** | 600B ミニパワーオシロ・ゼロタッチ UPDI 自己修復・Field Bridge | [CORE-U × MCP Sandbox](../../firmware/sandbox/CORE-U_MCP/README.md) |
| 🔌 **拡張基板（CARD）を設計する** | 共通 20 ピンバス厳密仕様（`ADX-BUS-SPEC-v5.0` 英語 SSOT） | [ADX 20 ピンバス仕様書 (SSOT)](../spec/ADX_PINOUT.md) |
| 📦 **筐体やマウントを設計する** | `88.0 × 58.0 mm` 寸法・M3 クリアランス・カードガイド・光学マーカー | [8858 フォームファクタ仕様書](8858_formfactor.md) |
| 🗺️ **ハードウェアラインナップを見る** | 現行アクティブ構成・Wave 戦略・次期 CARD 候補 | [ハードウェアラインナップ計画書](../../hardware/LINEUP.md) |
| 📚 **`docs/` の区画と SSOT 境界を確認する** | `[SSOT]` 規格・`[Media]` 読み物・`[Web/PWA]` ツールの分類ルール | [docs/ 区画契約書](../README.md) |

---

## 1. なぜ ADX なのか：3 つの層すべてを Open に

従来の開発ボードは「回路図だけ Open」で、筐体への固定・現場配線・保護・復旧は使い手に丸投げされてきました。逆に産業用 PLC は筐体や保護が堅牢な一方、回路・筐体・制御ソフト（専用 IDE やラダー）のすべてがクローズドです。

**ADX は、この 3 つの層を一気通貫で Open にします：**

1. **Open Board（開かれた回路 / `CERN-OHL-P-v2`）** — `ADX-BUS v5.0` 共通 20 ピンバス（底面 `VBUS 5V/2A〜3A`・GND シールド・専用 RS-485 方向制御 `UART_DE`・書込線のバス非露出）と電源保護・観測設計。
2. **Open Enclosure（開かれた筐体 / `8858 Form Factor v0.2`）** — `88.0 × 58.0 mm`（四隅 `R = 4.0 mm`）、M3 取付穴（`Φ10.0 mm` 座面クリアランス）、左右 `3.0 mm` カードガイド、片辺 `66.0 mm` I/O 集約、Right-Angle ラッチ付き IDC、およびケーブル内蔵スロットイン標準筐体（`96 × 90 × H24 mm`）。
3. **Open Control（開かれた制御 / `MIT`）** — 専用 IDE に閉じ込めず、ベアメタル C・素の CLI・MCP（Model Context Protocol）・HTTP ブリッジなどから直接書き込み・観測・制御できるソフトウェアハンドリング。

> **大切な切り分け（規格 vs. コア実装）：**  
> **ADX** 自体は汎用的なオープン・モジュラーハードウェア規格であり、「MCP 専用規格」ではありません。物理ボタンなしでのゼロタッチ自己修復やオンボード電力オシロといった特性は、独立 2ch USB ブリッジ（`CH342K`：`CH0` UPDI / `CH1` UART）と `VBUS`/`IBUS` 計測回路を物理基板に備えた **`ADX CORE-U v3` 固有の性質** であり、「蓋を閉じたまま運用・復旧できるハードウェア」が AI 時代の制御とどう噛み合うかを実証する最初のモデルです。

---

## 2. 共通規格とエコシステム構成

```text
       ════════════════════════════════════════════════════════════════════
                         【 ADX オープンハードウェア規格 】
         ・8858 フォームファクタ v0.2 (88.0 × 58.0 mm / 角 R4.0 / Right-Angle IDC)
         ・四隅 M3 取付穴 (76.0 × 46.0 mm ピッチ / Φ10.0 mm 座面クリアランス)
         ・片辺集約 I/O Edge (66.0 mm 幅) ＋ スロットイン標準筐体 (96×90×24 mm)
         ・ADX-BUS-SPEC-v5.0 (P01〜P11 3.3V 信号・UART_DE・底面 5V VBUS)
       ════════════════════════════════════════════════════════════════════
                                       │
            ┌──────────────────────────┴──────────────────────────┐
            ▼                                                     ▼
   【 フラッグシップ Core 】                             【 モジュール式 CARD 】
     ・ADX CORE-U v3 (実機検証済 / ATtiny1616)              ・ADX Prototype CARD (8858 試作基板)
       - Dual Type-C: USB-POW (5V/2A) + USB-COM (DATA)      ・ADX 5V Drive I/O CARD (次期有力候補)
       - CH342K 物理分離 CH0 (UPDI) + CH1 (UART)            ・ADX Reference CARD ＆ Wave 2 拡張群
       - TPS259470 eFuse + PA5/PA7 VBUS/IBUS 計測
       - Open Control 実証: MCP v2 + 600B オシロ + Field Bridge
```

- **8858 フォームファクタ（`v0.2`）**: [日本語仕様書](8858_formfactor.md) | [English Specification](../en/8858_formfactor.md)
- **ADX 20 ピンバス（`v5.0`）**: [英語 SSOT](../spec/ADX_PINOUT.md) | [設計解説ガイド (日本語)](ADX_pinout.md) | [Architecture Guide (EN)](../en/ADX_pinout.md)
- **フォームファクタ開発ガイドライン（RFC 2119）**: [日本語](adx_formfactor_guidelines.md) | [English](../en/adx_formfactor_guidelines.md)
- **PCB シルクスクリーン・タイポグラフィルール（`v1.0`）**: [日本語](pcb_typography_rules.md) | [English](../en/pcb_typography_rules.md)

---

## 3. リポジトリ全体マップ

| ディレクトリ | 役割（ゾーン） | 主な中身 |
| :--- | :--- | :--- |
| [`docs/`](../README.md) | **外部公開・パーマリンク起点** | `[SSOT]` 規格・ガイド（`spec/`, `en/`, `ja/`）、`[Media]` Hackaday 記事＆CDN 画像（`blog/`）、`[Web/PWA]` GitHub Pages ツール |
| [`hardware/`](../../hardware/README.md) | **ハードウェア設計本体** | 現役基板（[`CORE-U/v3/`](../../hardware/CORE-U/v3/README.md), [`CARD/`](../../hardware/CARD/)）、[`LINEUP.md`](../../hardware/LINEUP.md)、共通 CAD [`library/`](../../hardware/library/)、[`SANDBOX/`](../../hardware/SANDBOX/)、[`archive/`](../../hardware/archive/) |
| [`firmware/`](../../firmware/README.md) | **ファームウェア ＆ Open Control** | 現役主力 [`sandbox/CORE-U_MCP/`](../../firmware/sandbox/CORE-U_MCP/README.md)（ベアメタル C・MCP サーバー・Field Bridge）、[`archive/`](../../firmware/archive/) |
| [`software/`](../../software/) | **ホスト側アプリ・ツール** | 現役ツール（`tools/`）、アプリ、[`archive/`](../../software/archive/) |
| [`site/`](../../site/README.md) | **公式ブランドサイト** | **[ARLE.cc](https://arle.cc)**（Astro Starlight） |
| [`media/`](../../media/) | **メディア制作（非 SSOT）** | *Off the Breadboard* 音声台本（[`podcast/`](../../media/podcast/README.md)）および動画制作ライン（[`video/`](../../media/video/)） |
| [`brand/`](../../brand/README.md) | **ブランド資産（非 OSS）** | ブランド別公式ロゴ・アーカイブ・ドラフト（`adx/`, `arle-cc/`, `furukawakikaku/`） |
| [`agent/`](../../agent/easyeda/README.md) | **開発自動化インフラ** | EasyEDA Pro MCP 自動設計ブリッジ ＆ PoC |
| [`memo/`](../../memo/README.md) | **社内ワークスペース** | 計画（`PLAN/`）・調査と ANDON 理論（`REPORT/`）・戦略・規範・思想・カフェ・履歴アーカイブ |

---

## 4. ブランド ＆ ガバナンス

- **ブランド ＆ 製造元**: **[ARLE.cc](https://arle.cc)** — 現場と筐体のために設計されたオープンハードウェアブランド。
- **エンジニアリング母体**: **古川企画 (Furukawa Kikaku)** — 長崎県佐世保市の組込システム開発ファーム（[furukawakikaku.jp](https://furukawakikaku.jp)）。
- **ライセンス体系（Tri-License）**:
  - **ハードウェア設計データ**: [CERN-OHL-P-v2](../../LICENSES/CERN-OHL-P-2.0.txt)（Permissive）
  - **ファームウェア ＆ ソフトウェア**: [MIT License](../../LICENSES/MIT.txt)
  - **ドキュメント ＆ 規格仕様書**: [CC-BY-4.0](../../LICENSES/CC-BY-4.0.txt)
