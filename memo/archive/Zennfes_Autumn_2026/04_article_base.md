# ハイブリッドLLMで作る外国語音声Podcast ── クラウドを「作家」、ローカルを「声優」にして開発ログから30分で英語番組を生成する


## やったこと
開発：https://github.com/Masafuro/ADX
リポジトリの開発進捗を

Off the Breadboard
https://open.spotify.com/show/79cvRtpnEFaMkGB9mDjPpd

の英語のPodcast番組として日々、細々と配信しています。

## 仕組み

開発：https://github.com/Masafuro/ADX
は、Google Antigravity IDEで日頃から開発しています。
Podcastを作る時は、そこから台本をGemini 4 Neonに作ってもらい、

OmniCast
  https://github.com/Masafuro/OmniCast

を使ってmp3を生成して、Spotifyに投稿しています。

###　ハイブリッドLLMなところ。

大量の資料やGit履歴を追って台本を組み上げるのは、本来、あり得ないほど大変ですがクラウドLLMはこれをサクッとやってのけます。
一方、クラウドLLMが作った台本を音声ファイルにするには、音声生成の繰り返しのリテイクや通しでの再生が必要で、これにはローカルLLMが最適です。僕はRTX4090のハイパワーな環境を使っていますが、Surface LaptopはこのようなハイブリッドLLMによるコンテンツ生成をするには非常によいデバイスとなるのではないでしょうか？

