# AT16-UNO 開発フローチャート（ANDON 開発 `G0〜G9`・Light CARD 版）

- **作成日**: 2026-12-23
- **方針**: 独自フローを再発明せず、実戦検証済みの **ANDON 開発（`G0〜G9`・`Light CARD` プロファイル）** をそのまま背骨に使う。
- **上位参照**:
  - [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)
  - [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)
  - [board_concept.md](../board_concept.md) / [video_concept.md](../video_concept.md) / [video_plan.md](../video_plan.md)
  - **ANDON 開発チートシート（Public Gist・EN / JA）**: https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be

> **動画との相性**: Gate ごとに「単一関心事の有限区画」と「確認する 1 画面」が決まっているため、**開発のゲート＝収録の Take／チャプター＝EasyEDA Pro の見せ場** としてそのまま一致する。

---

## 1. 全体フロー（`EP01`: G0〜G9 ／ `EP02`: G10）

```mermaid
flowchart LR
    G0["G0: Concept & Parts\n企画・揺らぎ・部品棚"]
    G1["G1: Architecture & Naming\n頁分割・記名・基準策定"]
    G2["G2: Schematic\nPBP回路図・EasyEDA確認"]
    G3["G3: Net, Rules & BOM\nルール・Tier・BOM凍結"]
    G4["G4: Pre-Place\n外形/M3/LED 仮置⇄Lock"]
    G5["G5: Signal Route\n小バッチ協働配線"]
    G6["G6: Electrical Finish\nBottom GND・DRC 0"]
    G7["G7: Total Copper Finish\nTopベタ・貫通ビア・ロック"]
    G8["G8: UX & Silk\n線画アート・ピン表記・3D"]
    G9["G9: Release & Order\n製造出図・発注フロー"]
    G10["G10: Bring-Up (EP02)\n実物検品・実装・動作"]

    G0 --> G1 --> G2 --> G3 --> G4 --> G5 --> G6 --> G7 --> G8 --> G9 -.-> G10
```

---

## 2. Gate 別マップ（ツール × 動画の見せ方 × EasyEDA 画面）

| Gate | `AT16-UNO` での実体（Light 版） | 主ツール | 動画での扱い（EP01 / EP02） | 確保する EasyEDA / 証跡画面 |
| :---: | :--- | :--- | :--- | :--- |
| **G0** | コンセプト対話・仕様の揺らぎ整理・部品棚（`ATtiny1616-MNR` / `CH342K` 等＋一次 PDF） | Antigravity | **Take 1**（対話のハイライト・意思決定） | `board_concept.md` / 部品棚 |
| **G1** | アーキテクチャ・親頁分割・記名規約（`N_` 等）・`Reducer Pad`（`easyeda-reducer-pad`）導入契約・電気/端子/作図基準策定 | Antigravity | **Take 1**（要点のみ抜粋） | 頁マニフェスト・基準メモ |
| **G2** | PBP 回路図作成（`Schematic Ranking`）→ **原本レビュー**（問題があれば差し戻し） | **Antigravity → EasyEDA Pro** | **EasyEDA 見せ場①** | **回路図全体／ブロック別レビュー画面** |
| **G3** | 配線幅・クリアランス・パッド幅確認（`One Net, One Rule` / `Reducer Pad` 境界検証）・電気的 Priority Tier・BOM 凍結 | Antigravity | `II PAUSED` 要点カード（軽く通過） | `net_rules.json` / BOM |
| **G4** | **Pre-Place**：外形（初代 UNO）・M3 穴・コネクタ・**LED 位置** 仮置 ⇄ 人間 GUI `Lock` | **Antigravity ⇄ EasyEDA Pro** | **★EasyEDA 見せ場②**（揺らぎの物理化） | **配置確定（Hard Lock）2D 画面** |
| **G5** | **Signal Route**：厳密 `Net Ranking` 順の小バッチ協働配線 ⇄ GUI 微調整 | **Antigravity ⇄ EasyEDA Pro** | **★EasyEDA 見せ場③** | **配線完了 2D 画面**（＋高コントラスト PNG） |
| **G6** | **Electrical Finish**：Bottom 基準 GND ベタ・専用ビア・Total DRC `0` | Antigravity → EasyEDA Pro | 透視確認カット（短め） | **Top ベタなし透視画面・DRC `0/0/0`** |
| **G7** | **Total Copper Finish**：Top GND ベタ・貫通ビア・銅箔不変ハッシュロック | Antigravity → EasyEDA Pro | 軽く通過（or G6 と連続） | **最終銅箔 2D 画面** |
| **G8** | **UX & Silk**：銅箔ロック不変のもと **シルク線画＋LED 演出・ピン表記・開発シルク**・3D 確認 | **EasyEDA Pro**（＋AI） | **★EasyEDA 見せ場④**（主役カット） | **シルク 2D・3D ビュー回転（B-roll 保険 10s）** |
| **G9** | ガーバー / BOM / CPL 出力・`Reducer Pad` 橋接/マスク/CPL 除外監査（`verify_reducer_pads.py`）→ 製造サイトで発注 | **EasyEDA Pro → ブラウザ** | **発注 Take**（ゆっくり `33s+`） | **監査結果 → ガーバー出力 → 発注 4 ステップ画面** |
| **G10** | 実機受入・発色／シルク線画確認・実装・通電・動作確認 | 実写俯瞰 | **EP02 本編** | 実物マクロ・点灯動画 |

---

## 3. 収録・運用メモ

1. **「行き来」は `G2`（原本レビュー）・`G4`（仮置⇄`Lock`）・`G5`（小バッチ配線）だけに閉じる**
   - 他の Gate ではツール間を往復しないため、撮影も集中もしやすい。
2. **各 Gate の通過画面はそのまま `02_intro` の B-roll 素材になる**
   - `G2` 回路図 / `G4` 配置 / `G5` 配線 / `G6` DRC `0/0/0` / `G8` シルク線画＋3D 回転を 3〜10 秒ずつ静かに押さえておけば、本編完成後に本物の `AT16-UNO` だけで `02_intro` を組める。
3. **原本は Public Gist に分離**
   - 各 Gate のプロンプト・応答全文は `shoot_log.md` → サニタイズ → Public Gist で公開し、動画本編では判断のポイント（アンドン）に集中する。
4. **動画上の見せ方（押し付けない）**
   - `G0〜G9` の理論を冒頭で講義せず、「**こう区切るとレビューしやすくて、やり直しが減る**」という実利ベースで見せる。
