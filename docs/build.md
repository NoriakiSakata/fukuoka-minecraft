# 作り方と詳しい説明

遊ぶだけなら、この手順は要りません。[README](../README.md)の配布マップを使ってください。

## データパックで作る

**今あるワールドには使わないでください。** 専用の新しいワールドを作ります。

対象は Java版 **26.4.1** です。試験は26.4と26.4.1の画面なしサーバーで行いました。

1. 新しいワールドを作る画面で、ゲームモードを「クリエイティブ」、ワールドタイプを「スーパーフラット」、構造物の生成を「オフ」にします。
2. スーパーフラットのカスタマイズで、プリセットに次を貼ります。

   ```text
   minecraft:bedrock,60*minecraft:stone,3*minecraft:dirt,minecraft:grass_block;minecraft:plains
   ```

3. [Releases](https://github.com/NoriakiSakata/fukuoka-minecraft/releases/latest)から次の4つのZIPをダウンロードし、データパックの画面で入れます。
   - `fukuoka_city.zip`(街。必須)
   - `fukuoka_subway.zip`(地下鉄)
   - `fukuoka_street.zip`(博多駅前と天神の道路、春吉橋、中洲の屋台街)
   - `fukuoka_landmark.zip`(博多駅、KITTE博多、キャナルシティ、ワンビル、大濠公園)
4. ワールドに入り、次の順に実行します。前のものが完成してから、次に進んでください。地層が違うワールドでは始まらず、何も変更しません。

   ```mcfunction
   /function fukuoka:city/start
   /function fukuoka:subway/start
   /function fukuoka:street/start
   /function fukuoka:landmark/start
   ```

街は約2〜3分、地下鉄、道路、作り込みはそれぞれ10秒ほどで完成しました(Apple製チップのMacで実測)。完成後のワールドは約300MBです。

止まってしまったときは、`start` を `resume` に変えて実行すると続きから作ります。更地に戻す機能はありません。

## 見て回る(データパックで作った場合)

| コマンド | 行き先 |
|---|---|
| `/function fukuoka:city/view/all` | 街の全体。`tenjin` `nakasu` `hakata` `ohori` もある |
| `/function fukuoka:subway/view/ohori` | 地下鉄のホーム。`tenjin` `nakasu` `hakata` もある |
| `/function fukuoka:landmark/view/front` | 博多駅の正面。`hall` `gate` `hall3` `platform` `shinkansen` `roof` もある |
| `/function fukuoka:landmark/view/ukimido` | 大濠公園の浮見堂。`ohori` `boathouse` `cafe` `museum` `garden` `kujira` `path` `jogging` もある |
| `/function fukuoka:landmark/view/canal` | キャナルシティの川側。`one` でワンビルにも行ける |
| `/function fukuoka:street/view/yatai` | 春吉橋から見た屋台街。`yatai_path` `yatai_plaza` `yatai_canal` `haruyoshi` `ekimae` `taihaku` `tenjin` `tenjin_cross` もある |

案内板と馬は配布マップだけのもので、データパックでは出ません。配布マップでは、このページの `/function` のコマンドは使えません。

## 建物を変えたあとに、案内板の地図を描き直す

案内板の地図は、街を変えても自動では変わりません。次の手順で、今の街に合わせて描き直せます。Python 3 と Pillow が必要です。

1. マイクラで「保存してタイトルへ戻る」を押し、ワールドを閉じます。
2. このリポジトリをダウンロードし、その中で次を実行します。

   ```bash
   python3 main.py map "ワールドのフォルダ"
   ```

3. ワールドを開き直します。

書き換えるのは地図の絵だけで、街のブロックは変えません。元の地図は、ワールドの中の `board_backup` に残ります。

## 自分で作り直す

Python 3 と Pillow が必要です。確認した環境は macOS、Python 3.14、Pillow 12.3 です。

1. [G空間情報センターの福岡市のページ](https://www.geospatial.jp/ckan/dataset/plateau-40130-fukuoka-shi-2024)から次の2つを入手し、`data/` に置きます。
   - `40130_fukuoka-shi_city_2024_citygml_2_op.zip`(993MB)
   - `40130_fukuoka-shi_2022_related.zip`(1MB)
2. 次を実行します。元データの読み込みから、データパックができるまで数分かかります。

   ```bash
   pip install -r requirements.txt
   python3 main.py build
   ```

できたデータパックは `dist/datapacks/` に入ります。一部だけ作り直すときは `python3 main.py build landmark` のように名前を付けます。案内板の文字を描く `board` は、macOSの書体を使います。

| コマンド | すること |
|---|---|
| `python3 main.py build` | データパックを作る |
| `python3 main.py check` | データパックをマイクラなしで検査する |
| `python3 main.py pack` | サーバーで街を建てて、配布ZIPを作る |
| `python3 main.py check server` | 配布ZIPをサーバーで開いて検査する |
| `python3 main.py render` | 立体図、間取り図、地図を `data/figures/` に描く |
| `python3 main.py view 出力先 plaza` | 見る場所の名前を付けて、予想図を描く |

### 検査と配布ZIP作りの準備

`check` と `pack` は、手元のマイクラのファイルを使います。`data/server/` に次の4つを置きます。サーバーを動かすので、[MinecraftのEULA](https://www.minecraft.net/eula)への同意が必要です。

| ファイル | 中身 |
|---|---|
| `java.txt` | 使うJavaの場所(1行) |
| `classpath.txt` | マイクラ 26.4.1 のjarと、そのライブラリの場所を `:` でつないだもの(1行) |
| `commands.json`、`blocks.json` | `java -cp "$(cat classpath.txt)" net.minecraft.data.Main --reports` を空のフォルダで実行すると、`generated/reports/` にできる |

## フォルダの分け方

| 場所 | 中身 |
|---|---|
| `main.py` | 入口。上のコマンドはすべてここから動く |
| `src/fukuoka/source/` | 元データを読み、座標を変えて集計する |
| `src/fukuoka/city/` | 街全体の道路、川、一般のビル。`pilot.py` は最初に作った天神の試作 |
| `src/fukuoka/subway/` | 地下鉄の経路、駅、線路 |
| `src/fukuoka/streets/` | 作り込んだ通り。通りごとに1フォルダで、入口は `build.py`。今は博多駅前(`hakata_ekimae/`)、天神(`tenjin/`)、中洲の屋台街(`nakasu_yatai/`)、春吉橋(`haruyoshi_bridge/`) |
| `src/fukuoka/landmarks/` | 作り込んだ場所。1棟(公園は1か所)ごとに1フォルダで、入口は `build.py` |
| `src/fukuoka/world/` | データパックの書き出し、ワールド作り、案内板、馬、配布ZIP |
| `src/fukuoka/render/` | 図と地図 |
| `assets/` | 案内板の絵、駅の絵、地図の色、範囲の設定 |
| `tests/` | 検査。`server/` は配布ZIPをサーバーで開いて調べるもの |

新しい建物を足すときは、`landmarks/` に建物の名前のフォルダ(英小文字と `_`)と `build.py` を作り、`landmarks/build.py` の `PARTS` に加えます。大きくなったら、同じフォルダの中で外装や内装に分けます。隣と敷地をゆずり合う建物は、隣の `build.py` から呼び出します。

## 博多駅周辺は、どこまで作ったか

完成ではなく、博多駅は1階の通路を中心に作った段階です。

| 場所 | どこまで作ったか | まだのところ |
|---|---|---|
| 博多駅 1階 | 通路、改札口、案内所、博多口のエスカレーターとエレベーター | 店の中、細かい設備。駅の中の地下鉄の階段は囲いだけ |
| 地下鉄の入口と2階デッキ | 大屋根の下の入口からホームまで。デッキは博多バスターミナルとKITTE博多の2階の入口まで | 両隣の建物の中は入口の部屋だけ |
| 博多駅 2階と3階 | 博多口の回廊、新幹線コンコース、ホーム、3階の広間の大まかな形 | 店、待合室などの細かい内装 |
| 博多駅 4階より上 | 外装と屋上(つばめの杜ひろば)だけ | 中は空洞 |
| 博多口と筑紫口の広場 | 大屋根、通路、木、タクシーの待機場、バス停の屋根、馬 | 置かれた美術作品、広告 |
| KITTE博多 | 外装と、ガラスごしに見える手前の7m | その奥の部屋、看板やロゴ |
| 広場を囲む19棟(博多バスターミナルを含む) | 外装(壁の色と窓)だけ | 中は空洞 |
| 西日本シティビル | 外装だけ | 中は空洞。北東の立体広場は大まかな形 |
| 明治公園 | 園路、大階段、芝生、店舗棟の外側と屋上 | 店舗棟の店の中、地下の駐輪場 |
| そのほかの街 | 外側だけ。色は用途ごとの仮のもの | 実物の外装と内装 |

## 実際の街と違うところ

- 地面は平らです。坂や、都市高速などの高架はありません。
- 建物は、博多駅の一部と大濠公園の主な建物を除いて、外側だけです。壁や窓の色は、博多駅の周りの20棟ほどを除いて、実在のビルの色ではありません。企業のロゴや看板は作っていません。
- 地下鉄の線路は縦横の直線をつないだ形で、実際より長くなっています。出口の位置と駅の造りは、博多口の入口のほかは創作です。
- 木や花、博多駅の細かな寸法などは創作や推定です。
- データは2024年度(駅と線路は2022年度)のものです。天神などの再開発で、今の街とは違う所があります。博多駅前の西日本シティビルと明治公園、天神のワンビルは、公開資料から足しました。

## 配布マップの版の決め方

公開する版は `v1.0.0` のように3つの数字で表す。

| 上げる数字 | どんなとき | 例 |
|---|---|---|
| 1つ目(メジャー) | 前のワールドと別物になるとき | 街の範囲を広げる、対応するマイクラの版が変わる |
| 2つ目(マイナー) | 見て分かる変化があるとき | 建物や駅を足す、作り直す |
| 3つ目(パッチ) | 小さな直し | 不具合や説明文を直す |

版を上げるときは、`src/fukuoka/world/pack.py` の説明文にある版の番号も変える。
