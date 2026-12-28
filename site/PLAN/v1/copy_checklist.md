# ARLE.cc 表記統一チェックリスト

気になる項目に `[x]` を入れてください（別案があればメモ欄にどうぞ）。
確定したら `site/src/data/site.ts`（および必要ならルート URL）にまとめて反映します。

---

## 1. `Gallery` / `Other Projects` / `Exhibition` の統一

### 1-1. 表示名（ナビ・扉 02・ページ見出し・CTA）
- [x] **`Gallery` / `ギャラリー` に統一**（おすすめ）
- [ ] `Projects` / `プロジェクト` に統一
- [ ] その他: 

### 1-2. 扉 02 の右上サブラベル（現在は `EXHIBITION` / `展示室`）
- [ ] `WORKS & MEDIA` / `作品・メディア`
- [ ] `PROJECTS & MEDIA` / `プロジェクト・メディア`
- [ ] `EXHIBITION` / `展示室`（現状維持）
- [x] 空欄にする（`02 // GALLERY` だけ）
- [ ] その他: 

### 1-3. URL パス（現在は `/projects/`・`/ja/projects/`）
- [x] **`/gallery/`・`/ja/gallery/` に変更**（おすすめ：表示名と一致）
- [ ] `/projects/`・`/ja/projects/` のまま維持

---

## 2. `About` の表記（`.cc` 有無・`<title>`）

### 2-1. 日本語ナビの表示（現在は `ARLEについて`）
- [ ] `ARLE.cc について`
- [x] `About`（英語統一：`ADX ↗` / `Gallery` / `About` / `Contact` にするなら別記）
- [ ] `概要`
- [ ] その他: 

### 2-2. 日本語 `<title>` と見出し
- [x] 見出し `ARLE.cc について` ／ `<title>` `About — ARLE.cc`
- [ ] 見出し `概要` ／ `<title>` `概要 — ARLE.cc`
- [ ] 見出し `ARLE.cc について` ／ `<title>` `ARLE.cc について`（現状維持）
- [ ] その他: 

---

## 3. 日本語ページの eyebrow（上部マイクロラベル）
現在: `/` は日本語、`About` は英語、`/projects/` は日本語、`/contact/` は日本語＋フォーム内英語。

- [x] **全ページ英語の銘板ラベルに統一**（`ENTRANCE` / `GALLERY` / `ABOUT` / `CONTACT`、`DIRECT CONTACT`・`EMAIL`・`OPERATOR` もそのまま）
- [ ] **日本語版はすべて日本語に統一**（`エントランス` / `ギャラリー` / `概要` / `お問い合わせ`、`直接連絡`・`メール`・`運営`）
- [ ] その他: 

### 3-1. `ARLE.CC` の大文字/小文字（eyebrow 内）
- [ ] `ARLE.CC // ...`（モノスペース大文字・現状維持）
- [x] `ARLE.cc // ...`（ロゴと同じ小文字 `.cc` に統一）

---

## 4. ブランドの肩書き（トップ・About vs フッター）
現在: トップ・About は `applied hardware lab` / `応用ハードウェア・ラボ`、フッターは `independent hardware label` / `独立ハードウェアレーベル`。

- [x] **`applied hardware lab` / `応用ハードウェア・ラボ` に統一**（おすすめ）
- [ ] `independent hardware label` / `独立ハードウェアレーベル` に統一
- [ ] 使い分けを維持（現状のまま）
- [ ] その他: 

---

## 5. 古川企画の説明（日本語・About vs フッター）
現在: フッターは `組込開発ファーム`、About は `組込システム開発ファーム`。

- [x] `組込システム開発ファーム` に統一
- [ ] `組込開発ファーム` に統一
- [ ] その他: 

---

## 6. 細かい文言・記号の統一

### 6-1. Door 01（ADX）と `VERSO` の CTA
現在:
- Door 01: EN `Open GitHub ↗` ／ JA `GitHub を開く ↗`
- VERSO: EN `Open Repository ↗` ／ JA `GitHub を開く ↗`

- [x] 両方 `Open GitHub ↗` / `GitHub を開く ↗` に統一
- [ ] 両方 `Open Repository ↗` / `リポジトリを開く ↗` に統一
- [ ] 現状維持

### 6-2. YouTube カードのタイトル
現在: EN `ARLE.cc on YouTube` ／ JA `ARLE.cc YouTube`

- [x] EN `ARLE.cc on YouTube` ／ JA `YouTube（@arle_dot_cc）`
- [ ] EN `YouTube (@arle_dot_cc)` ／ JA `YouTube（@arle_dot_cc）`
- [ ] EN `ARLE.cc YouTube` ／ JA `ARLE.cc YouTube`
- [ ] 現状維持

### 6-3. Contact（英語）のプライバシー同意文のピリオド
現在: `I agree to the Privacy Policy (Furukawa Kikaku) ↗.`（`↗` の直後に `.`）

- [x] 末尾のピリオドを外す（`I agree to the Privacy Policy (Furukawa Kikaku) ↗`）
- [ ] `↗` をリンクの外／後ろから消す（`I agree to the Privacy Policy (Furukawa Kikaku).`）
- [ ] 現状維持

### 6-4. About `01 // PRACTICE` の見出し
現在: `Two places, one lab.` / `1 つのラボ、2 つの場。`（ADX が GitHub 外リンクになったため比喩をどうするか）

- [ ] 現状維持（`Two places, one lab.` / `1 つのラボ、2 つの場。`）
- [x] 変更: 例 `An open standard, and the work around it.` / `オープン規格と、その周辺の実践。`
- [ ] その他: 

### 6-5. 扉 02 の説明文（`Gallery` に揃える場合）
現在: EN `Works, channels, and stories beyond ADX—arranged with quiet space to look closer.` ／ JA `ADX 以外の作品・チャンネル・物語を、余白とともに静かに眺める一覧。`

- [ ] このまま維持
- [x] 少し実態に寄せて短く調整（例: `Open hardware projects, videos, and audio stories beyond ADX.` / `ADX 以外のハードウェア、動画、音声コンテンツ。`）
- [ ] その他: 
