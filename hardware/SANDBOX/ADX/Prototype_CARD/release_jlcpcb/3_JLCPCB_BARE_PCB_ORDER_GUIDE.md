<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Prototype CARD v1.1 — JLCPCB Bare PCB（ENIG）発注パッケージ ＆ 発注手順書

- **製造対象**: **`ADX Prototype CARD v1.1`（Bare PCB：生基板のみ・PCBA 工場実装なし）**
- **独立バイナリ監査判定**: **`PASS WITH NOTES`（`FAIL: 0 / WARN: 2 / PASS: 10` — `CLEARED`）**（[../9_release/pcb_audit.md](../9_release/pcb_audit.md)）
- **最終銅箔不変ハッシュ（G7→G8→G9 不変証明）**: `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`

---

## 1. 同梱ファイル一覧 ＆ 発注時の使い方

| ファイル | JLCPCB 画面での扱い | 内容・仕様 | SHA-256（先頭 16 桁） |
| :--- | :--- | :--- | :---: |
| [1_ADX_Prototype_CARD_v1_gerber.zip](1_ADX_Prototype_CARD_v1_gerber.zip) | **アップロードする（Add Gerber file）** | 2 層 `88.0 × 58.0 mm`、原点 `(0,0)`、全 16 ファイル完備、G8 両面シルク反映済（`149,395 bytes`） | `3a88c8e0a030c58f` |
| [2_ADX_Prototype_CARD_v1_reference_bom.csv](2_ADX_Prototype_CARD_v1_reference_bom.csv) | **アップロード不要（手はんだ部品調達用）** | ユーザー任意手はんだ向け参考部品表（15 点 / 12 ユニーク LCSC、`NT*` 0 件）。`3_nets/reference_bom.csv` と同一 | `bb7805c6a851ce47` |
| [archive/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro](archive/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro) | **アップロード不要（保管用アーカイブ）** | EasyEDA Pro 最終凍結プロジェクトスナップショット（`172,917 bytes`） | `7dbbca3562f25d45` |

- **整合性検証**: [SHA256SUMS.txt](SHA256SUMS.txt) にて `sha256sum -c SHA256SUMS.txt` 全 3 ファイル `OK` 確認済。
- **PCB Assembly（PCBA）スイッチ**: **OFF（未選択）** のまま生基板のみ発注してください（本版 v1.1 は EasyEDA 製造 BOM = `0` 行契約）。

---

## 2. JLCPCB Bare PCB 発注画面 設定値チェックリスト

| 項目 | 推奨設定値 | 補足 |
| :--- | :--- | :--- |
| **Base Material / Layers** | **`FR-4` (`TG155`) / `2 Layers`** | 自動認識：`88.0 × 58.0 mm` |
| **PCB Thickness / Outer Copper** | **`1.6 mm` / `1 oz`** | 8858 規格標準 |
| **PCB Color / Silkscreen** | **`Green` / `White`** | クラシック緑 × 白シルク（任意暗色可） |
| **Surface Finish** | **`ENIG-RoHS`（無電解金めっき）** | **v1.1 推奨仕様**（ユニバーサル 598 パッドの長期酸化耐性・手はんだ性・平滑性最良） |
| **Via Covering** | **`Tented`** | 表裏 39/39 ビア 100% テンティング設計 |
| **Mark on PCB / Order Number** | **`Specify a location`** | 裏面左翼下部の枠付き **`JLCJLCJLCJLC`** 位置へ自動配置 |
| **Confirm Production file** | **`Yes`**（初回試作推奨） | 製造前 CAM プレビュー最終確認可 |
| **PCB Assembly (PCBA)** | **`OFF`** | Bare PCB 発注（部品は手はんだ） |

### 必須 PCB Remark（JLCPCB 備考欄コピペ用）
> [!IMPORTANT]
> 本基板は Top 層に 2 箇所の意図的な Net-Tie 銅箔橋接（`NT0201`, `NT0301`）を含みます。CAM エンジニアが誤って短絡エラーとして削除・確認保留しないよう、以下の英文を発注備考欄（PCB Remark）へ必ず貼り付けてください。

```text
Intentional net-tie copper bridges on Top Layer at (71.30, 41.00) mm [NT0201] and (65.59, 38.60) mm [NT0301] connecting wide/thin traces under solder mask (0 openings). Please keep copper bridges intact and do not treat as short-circuit errors. Standard silkscreen auto-clipping over solder mask is acceptable.
```

---

## 3. 独立監査からの実機受入・将来改訂向け申し送り（`WARN` 2 件）

独立 Read-Only バイナリ監査（[../9_release/pcb_audit.md](../9_release/pcb_audit.md)）にて `FAIL: 0 / CLEARED` を確認した一方、以下の軽微注記 2 件が記録されています（初回受入 G10 にて実機確認予定）：

1. **`CN0101` 実ドリル径（`PCB-AUD-08` `WARN`）**: `C9039` 標準フットプリント準拠の `Φ1.00 mm`（対角 `0.976 mm` に対し `+0.024 mm`）。初回実基板での挿入性を確認し、Rev 2 では `8858` 標準推奨 `Φ1.10 mm` への拡張を検討。
2. **微細シルク（`PCB-AUD-10` `WARN`）**: `N_C0303` マスク拡張縁への 5 ストローク微重畳（`8–48 µm`、銅箔非接触・JLCPCB CAM 自動クリップ対象）、`LED0201`/`LED0401` 右枠と `5V`/`3V` の軽微接触（判読可）、および一部 `< 0.15 mm` 細線あり。実基板到着後に印字鮮明度を確認し、Rev 2 で最小線幅 `>= 0.15 mm` へ統一推奨。

---

## 4. 関連ドキュメント
- ユーザー ＆ 手はんだ実装ガイド: [../USER_GUIDE.md](../USER_GUIDE.md)
- 独立バイナリ監査レポート: [../9_release/pcb_audit.md](../9_release/pcb_audit.md)
- Gate 9 検収サマリ: [../9_release/README.md](../9_release/README.md)
