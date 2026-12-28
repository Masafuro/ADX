# EasyEDA Spark 2026 申請・プロジェクト作成用メモ

## 1. スケジュールと基本ルール（注意事項）
* **最終提出期限:** 2026年12月31日（UTC+8）まで
* **使用ツール:** 必ず **EasyEDA Pro** で設計すること（Standard版は対象外）
* **複数基板・パーツの扱い:**
  * 1つの EasyEDA Pro プロジェクト（`.epro`）内に複数の回路図・PCB（基板）を含めることが可能。
  * 別プロジェクトとして複数応募することも可能。
* **材料費補助（80%スポンサーシップ）の流れ:**
  1. 発注前に設計データを完成させ、`Project Status` を **Ongoing（開発中）** にして OSHWLab に公開（Publish）する。
  2. 公開データをもとに材料費補助（クーポン）を申請・審査を受ける（約80%補助・税金は自己負担）。
  3. 発行されたクーポンを使って JLCPCB / JLC3DP / JLCCNC / JLCMC などで発注する。
  4. 実物が完成したら、同じプロジェクトページに完成写真や動画を追加し、`Project Status` を **Completed（完成）** に更新する。

---

## 2. OSHWLab 提出フォーム入力項目（下書きテンプレート）

### カバー画像（Cover Image）※必須（どちらか1枚以上）
* **要件:** 推奨アスペクト比 `23:16`、ファイルサイズ `1MB以下`
* [ ] **PCB 3D image（基板の3D画像）:** 発注前は EasyEDA Pro の3Dプレビュー画像をアップロード
* [ ] **Product image（完成写真）:** 実物完成後にアップロード（両方ある場合はこちらが優先表示される）

### 基本設定 ※すべて必須
* **Project name（プロジェクト名）:**
  `（ここに英語のプロジェクト名を入力）`
* **License（ライセンス）:**
  `CERN-OHL-P-2.0` / `MIT` / `CC BY-SA 4.0` などから選択
* **Project Status（開発状況）:**
  * [x] `Ongoing` (It means your project needs improvement) ※発注前・クーポン申請時はこっち
  * [ ] `Completed` (Project completed and validated) ※実物完成・動作確認後に変更
* **Project tags（タグ）:**
  * 必須: `Spark 2026`
  * その他該当タグ: （例: `ESP8266/32`, `IoT`, `Sensor_Module`, `Power_Module` など）

### プロジェクト概要（Project Summary）※必須・文字数制限あり
* **制約:** **半角100〜150文字以内**（厳密にカウントされるため注意）
* **下書き（英語）:**
  ```text
  （ここに100〜150文字の英語概要を記述）