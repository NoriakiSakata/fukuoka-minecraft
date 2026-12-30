# 福岡の街を1ブロック=1mで(Minecraft Java版の配布マップ)

博多駅から中洲、天神、大濠公園まで、東西約4.9km・南北約1.8kmの街を、国の3D都市モデル(PLATEAU)をもとに作ったワールドです。

> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
> Minecraft公式の製品ではありません。MojangおよびMicrosoftの承認を受けておらず、関係もありません。

https://github.com/user-attachments/assets/73180c01-76c6-4f69-a500-7bf9556c4535

![博多駅から大濠公園までの街の地図](assets/board.png)

## どこまで作り込んだか

建物の形と高さは、どれも国のデータから作っています。そのうえで、手を入れた建物を色で分けました。

![どこまで作り込んだかの地図](assets/progress.png)

博多駅や大濠公園の施設は、内装もありますが、まだ途中で、広さや位置に推定が多く残っています。オレンジの建物は、写真が足りないので、色や窓の並びが実物と違います。

## 遊び方

1. [**配布マップ(ZIP)をダウンロード**](https://github.com/NoriakiSakata/fukuoka-minecraft/releases/latest/download/fukuoka-1block-1m.zip)して展開します。
2. 中の `fukuoka-1block-1m` フォルダを、マイクラの `saves` フォルダに入れます。
   - Windows: `%APPDATA%\.minecraft\saves`
   - macOS: `~/Library/Application Support/minecraft/saves`
3. Java版 **26.4.1** のシングルプレイで「福岡の街 1ブロック=1m」を開きます。

コマンドは要りません。博多駅の正面から始まります。

## 出典とライセンス

- **街のデータ:** [国土交通省 PLATEAU](https://www.mlit.go.jp/plateau/)「3D都市モデル(Project PLATEAU)福岡市(2024年度)」と、同2022年度の関連データセットを加工して作成しました。国土交通省や福岡市が作成したものではありません。利用条件は[PLATEAUのサイトポリシー](https://www.mlit.go.jp/plateau/site-policy/)をご覧ください。
- **参考にした資料:** [国土地理院の空中写真(全国最新写真)](https://maps.gsi.go.jp/development/ichiran.html)、[福岡博多屋台MAP](https://yokanavi.com/)、[福岡国道事務所の春吉橋の資料](https://www.qsr.mlit.go.jp/fukkoku/site_files/file/genba/08haruyosohi/haruyoshibashi_gaiyou_R4.3.pdf)、[福岡大学 景観まちづくり研究室](https://lacd.tec.fukuoka-u.ac.jp/project/haruyoshi/)、[Wikimedia Commons](https://commons.wikimedia.org/)の写真(写真そのものは入れていません)
- **使うとき:** 配布マップや図を使って作ったものを公開するときは、街のデータの出典と、加工したものであることを書いてください。
- **プログラム:** [MIT License](LICENSE)
