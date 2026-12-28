# ハイブリッドLLMで作る外国語音声Podcast ── クラウドを「作家」、ローカルを「声優」にして開発ログから30分で英語番組を生成する

## やったこと

オープンソースのハードウェアプロジェクト [ADX](https://github.com/Masafuro/ADX) の開発進捗を、英語の音声 Podcast 番組として日々、細々と配信しています。

- **番組（Spotify）**: [Off the Breadboard](https://open.spotify.com/show/79cvRtpnEFaMkGB9mDjPpd)
- **開発リポジトリ**: https://github.com/Masafuro/ADX
- **音声生成スタジオ（自作 OSS）**: https://github.com/Masafuro/OmniCast

細かい仕上がりや品質については、まず上記の Spotify 番組を 30 秒ほど聴いていただくのが一番早いと思います。開発ログをもとに、**1 本あたり約 30 分**で 3〜5 分の英語番組（MP3）を生成し、これまでに 10 エピソードを公開しています。

日本語の Podcast であれば自分でマイクに向かって話せば済みますが、日本語で開発しながら海外リスナー向けに英語ネイティブなテンポと発音で毎回収録するのは現実的ではありません。そこで、**クラウド LLM を「放送作家」、ローカル LLM を「専属声優」**として役割分担させるハイブリッド構成で解決しました。

---

## 全体の仕組み

全体像はシンプルに次の流れだけです。

```mermaid
flowchart LR
    A["GitHub リポジトリ (ADX)<br/>Google Antigravity IDE で日々開発"] --> B["放送作家：クラウド LLM<br/>(Gemini 4 Neon)<br/>台本・概要欄を一気に生成"]
    B --> C["@DEV: 形式の英語台本<br/>(日本語対訳コメント付き)"]
    C --> D["専属声優＆収録ブース：ローカル LLM<br/>(OmniVoice + 自作 OmniCast)<br/>リテイク・通し再生・MP3 出力"]
    D --> E["英語 Podcast 完成<br/>(Spotify: Off the Breadboard)"]
```

1. **開発する**: [ADX](https://github.com/Masafuro/ADX) は日頃から **Google Antigravity IDE** を使って開発しています。
2. **台本を書く（クラウド LLM）**: Podcast を作るときは、リポジトリの資料や開発履歴をもとに **Gemini 4 Neon** に英語台本を書いてもらいます。
3. **音声を録って MP3 にする（ローカル LLM）**: 生成した台本を自作ツール [OmniCast](https://github.com/Masafuro/OmniCast)（バックエンドはローカル実行の [k2-fsa/OmniVoice](https://github.com/k2-fsa/OmniVoice)）にインポートし、リテイクと通し再生を繰り返して MP3 を生成します。
4. **公開する**: 書き出した MP3 を Spotify に投稿して完了です。

台本は次のように `@DEV:` の英語読み上げ行と、`#` の日本語対訳コメント（自分が内容を確認するためのメモ。音声生成時には無視される）を並べたシンプルなテキスト形式にしています。

```text
@DEV: We live in a world with the Arduino UNO and the four-dollar Raspberry Pi Pico. They are cheap, battle-tested, and sitting in stock everywhere on Earth.
# （世の中には、Arduino UNOやたった4ドルのRaspberry Pi Picoがある。安くて実績もあって、地球上のどこでも買える。）

# [PAUSE 0.4s]
@DEV: Here is the short answer. An Arduino UNO and a Pico are designed to be heroes on a breadboard. The second you try to put them inside a box, they start fighting you.
# （短い答えはこうだ。Arduino UNOもPicoも、ブレッドボードの上で英雄になるように設計されている。だが箱に入れようとした瞬間、あいつらは牙を剥いて抵抗してくるんだ。）
```

※ 台本ルールの詳細や実台本は [ADX/podcast](https://github.com/Masafuro/ADX/tree/main/podcast) に、Windows GPU マシンへの環境構築手順は [OmniCast/docs/setup_windows.md](https://github.com/Masafuro/OmniCast/blob/main/docs/setup_windows.md) にすべてまとめてあります。GPU が手元にない環境でも `omnicast --mock` で UI と一連の流れ自体は試せるようにしています。

<!-- [TODO: ここに OmniCast の画面スクリーンショットを 1 枚入れると、通し再生・ロック・リテイクのイメージが一瞬で伝わります] -->

---

## 基礎のおさらい：なぜ音声生成（OmniVoice）が「ローカル LLM」なのか

ここで一度、基礎のおさらいをしておきます。
「音声合成（TTS）ってローカル LLM なの？ 従来の読み上げソフトと何が違うの？」という疑問を持つ方も多いと思います。

従来の TTS は、テキストを音素に変換し、音響特徴量を予測し、ボコーダーで波形に戻すといった**多段パイプライン**が主流でした。それに対し、近年の音声生成モデルは**「音声も離散トークン列に変換し、テキストと同じ LLM（Transformer）の枠組みで生成する」**方向へ大きく進化しています。

今回ローカル側で使っている [k2-fsa/OmniVoice](https://github.com/k2-fsa/OmniVoice)（[arXiv:2604.00688](https://arxiv.org/abs/2604.00688)）は、まさにその代表例です。

```mermaid
flowchart LR
    T["テキスト入力<br/>(600+ 言語対応)"] --> M["Qwen3-0.6B ベースの<br/>Diffusion LLM (dLLM)<br/>音声トークンを並列デノイズ"]
    R["参照音声<br/>(Voice Cloning 用)"] --> M
    M --> C["ニューラル音声コーデック<br/>24kHz モノラル WAV へ復元"]
```

OmniVoice のアーキテクチャ上のポイントは 3 つあります。

1. **LLM バックボーンそのものを初期化に利用している（`Qwen3-0.6B`）**
   - Alibaba のオープンウェイト LLM である `Qwen3-0.6B`（約 6 億パラメータ）の事前学習済み重みで Transformer バックボーンを初期化しています。LLM が持つ言語理解や多言語知識をそのまま引き継げるため、**600 以上の言語**に対応し、英語ネイティブの自然な抑揚やゼロショットの声質クローン（Voice Cloning）が効きます。
2. **Diffusion Language Model（dLLM）による非自己回帰・並列生成**
   - テキスト LLM のように 1 トークンずつ左から順に生成するのではなく、マスク拡散（Masked Diffusion）によって複数の音声コードブックのトークンを**並列にデノイズして一括生成**します。そのため推論が非常に高速で、公式では RTF 最小 **0.025（実時間の最大 40 倍速）** が報告されています。
3. **0.6B クラスなので手元のローカル環境に余裕で載る**
   - パラメータ数が約 6 億と軽量なため、FP16 推論時の VRAM 消費は **3〜4 GB 程度**に収まります。公式でも NVIDIA GPU だけでなく Apple Silicon（`mps`）や Intel Arc（4 GB VRAM、`xpu`）での動作が確認されており、特別なサーバーがなくてもローカルで実用になります。

つまり今回の構成は、クラウドの巨大テキスト LLM と、ローカルの軽量 Audio Diffusion LLM（Qwen3-0.6B ベース）を組み合わせた、文字通りの**マルチモーダル・ハイブリッド LLM** になっています。

---

## ハイブリッド LLM としての役割分担

「ハイブリッド LLM」というと、同じテキスト処理（要約やコーディングなど）をクラウドとローカルで分け合う構成を思い浮かべがちですが、今回は**そもそも担当する職種を分けています**。

| 役割 | 担当モデル | 仕事の性質 | こちらを選ぶ理由 |
| :--- | :--- | :--- | :--- |
| **放送作家** | クラウド LLM<br>（Gemini 4 Neon） | 高コンテキスト・高推論・低頻度 | 大量の資料や Git 履歴を横断し、構成と自然な英語台本を一気に組み上げられる |
| **専属声優** | ローカル LLM<br>（OmniVoice ＋ OmniCast） | 低コンテキスト・単純処理・高頻度反復 | 課金や制限を気にせず、繰り返しのリテイクや通し再生で納得いくまで詰められる |

大量の資料や Git 履歴を追って台本を組み上げるのは、本来、あり得ないほど大変ですが、クラウド LLM はこれをサクッとやってのけます。ここは広いコンテキストと高い言語能力を持つクラウド側の独壇場です。

一方、クラウド LLM が作った台本を聴ける音声ファイルに仕上げる工程は、1 ブロックずつの処理自体は単純なものの、**繰り返しのリテイクや通しでの再生**が欠かせません。特に外国語（英語）の番組では、専門用語の発音や文の間の取り方を耳で確認しながら、気に入らない行だけを何度も差し替える作業が発生します。

クラウド TTS だとリテイクのたびに従量課金や制限が気になりますが、ローカル LLM であれば**追加コストゼロで納得いくまで何度でもやり直せます**。実際、OmniVoice の素の WebUI（Gradio）だけでは 20 ブロック前後の台本を差し替えながら仕上げるのが大変だったため、ブロック単位のテイク比較・ロック・間合い調整・`ffmpeg` 結合（MP3 出力）をまとめた [OmniCast](https://github.com/Masafuro/OmniCast) を自作したことで、開発ログから約 30 分で 1 本仕上げるループが安定して回るようになりました。

---

## 実行環境と生成速度の目安

ローカル推論（OmniVoice ＋ OmniCast）を動かしている手元の環境と、PoC 時点の生成速度の目安は以下のとおりです。

| 項目 | 内容 |
| :--- | :--- |
| **ローカル推論マシン** | Windows 11 Pro / Intel Core i9-14900K / RAM 128 GB / NVIDIA GeForce RTX 4090（VRAM 24 GB） |
| **音声モデル** | `k2-fsa/OmniVoice`（Qwen3-0.6B ベース dLLM / 24 kHz モノラル WAV 出力） |
| **生成速度（PoC 実測）** | 英語 5.0〜6.6 秒の音声を **約 1.5 秒**、日本語 11.7 秒の音声を **0.97 秒** で生成 |
| **これまでの生成実績** | 10 エピソード（計 193 ブロック / 6,966 語） |

※ 筆者は RTX 4090 のハイパワーなデスクトップ環境で動かしていますが、前述のとおり OmniVoice 自体は 0.6B クラス（VRAM 3〜4 GB 程度）なので、ミドルレンジの GPU でも十分動作します。

また、開発や台本生成（Antigravity IDE ＋ Gemini 4 Neon）を行うクライアント側には GPU が不要なので、普通のノート PC でも問題なく回せます（筆者はエージェントが自由に作業できる隔離環境として GPU なしの省電力ミニ PC を使っています）。

---

## おわりに

テキスト生成の精度やコストでクラウド LLM とローカル LLM を競わせるのではなく、**「膨大な文脈を編む作家（クラウド）」と「納得いくまで何度でも喋り直してくれる声優（ローカル）」** に役割を分けたことで、ハイブリッド LLM が日々の個人開発にちゃんと役立つツールになりました。

今回は手元の RTX 4090 デスクトップ環境を使っていますが、0.6B クラスのローカル音声 LLM とクラウド LLM を組み合わせるこのスタイルは、大容量メモリとローカル推論性能を備えた **Surface Laptop** のような 1 台のノート PC 上で完結させる用途にも非常に相性が良いと感じています。

OmniVoice は 600 以上の言語に対応しているため、英語に限らず自分の開発ログや技術記事を外国語音声として発信してみたい方は、ぜひ [OmniCast](https://github.com/Masafuro/OmniCast) や [Off the Breadboard](https://open.spotify.com/show/79cvRtpnEFaMkGB9mDjPpd) を覗いてみてください。
