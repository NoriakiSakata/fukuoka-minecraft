# 作り方

遊ぶだけなら、この手順は要りません。[README](../README.md)の配布マップを使ってください。

## データパックで作る

**今あるワールドには使わないでください。** 専用の新しいワールドを作ります。

対象は Java版 **26.4.1** です。

1. 新しいワールドを作る画面で、ゲームモードを「クリエイティブ」、ワールドタイプを「スーパーフラット」、構造物の生成を「オフ」にします。
2. スーパーフラットのカスタマイズで、プリセットに次を貼ります。

   ```text
   minecraft:bedrock,60*minecraft:stone,3*minecraft:dirt,minecraft:grass_block;minecraft:plains
   ```

3. [Releases](https://github.com/NoriakiSakata/fukuoka-minecraft/releases/latest)から次の4つのZIPをダウンロードし、データパックの画面で入れます。
   - `fukuoka_city.zip`(街。必須)
   - `fukuoka_subway.zip`(地下鉄)
   - `fukuoka_street.zip`(博多駅前と天神の道路、春吉橋、中洲の屋台街)
   - `fukuoka_landmark.zip`(博多駅、KITTE博多、キャナルシティ、ワンビル、大濠公園、赤煉瓦文化館、アクロス福岡と天神中央公園、福岡市役所と周りのビル、福岡パルコと周りのビル)
4. ワールドに入り、次の順に実行します。前のものが完成してから、次に進んでください。地層が違うワールドでは始まらず、何も変更しません。

   ```mcfunction
   /function fukuoka:city/start
   /function fukuoka:subway/start
   /function fukuoka:street/start
   /function fukuoka:landmark/start
   ```

全部で3分ほどかかります。止まってしまったときは、`start` を `resume` に変えて実行すると続きから作ります。更地に戻す機能はありません。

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
| `python3 main.py progress` | どこまで作り込んだかの地図(`assets/progress.png`)を描く。記録が変わったときは `build landmark` のあとに自動で描き直す |
| `python3 main.py view 出力先 plaza` | 見る場所の名前を付けて、予想図を描く |

### 検査と配布ZIP作りの準備

`check` と `pack` は、手元のマイクラのファイルを使います。`data/server/` に次の4つを置きます。サーバーを動かすので、[MinecraftのEULA](https://www.minecraft.net/eula)への同意が必要です。

| ファイル | 中身 |
|---|---|
| `java.txt` | 使うJavaの場所(1行) |
| `classpath.txt` | マイクラ 26.4.1 のjarと、そのライブラリの場所を `:` でつないだもの(1行) |
| `commands.json`、`blocks.json` | `java -cp "$(cat classpath.txt)" net.minecraft.data.Main --reports` を空のフォルダで実行すると、`generated/reports/` にできる |

### まとめて準備する

`python3 weekly/prepare.py` を実行すると、上の元データ、マイクラのサーバー、Javaを公式の配布元から取り、`data/` に置きます(約830MB)。macOSとLinuxで使えます。サーバーを動かすので、[MinecraftのEULA](https://www.minecraft.net/eula)への同意が必要です。ランドマークを週に1つ作る手順は [weekly/GUIDE.md](../weekly/GUIDE.md) にあります。

## フォルダの分け方

| 場所 | 中身 |
|---|---|
| `main.py` | 入口。上のコマンドはすべてここから動く |
| `src/fukuoka/source/` | 元データを読み、座標を変えて集計する |
| `src/fukuoka/city/` | 街全体の道路、川、一般のビル |
| `src/fukuoka/subway/` | 地下鉄の経路、駅、線路 |
| `src/fukuoka/streets/` | 作り込んだ通り。通りごとに1フォルダで、入口は `build.py`。今は博多駅前(`hakata_ekimae/`)、天神(`tenjin/`)、中洲の屋台街(`nakasu_yatai/`)、春吉橋(`haruyoshi_bridge/`) |
| `src/fukuoka/landmarks/` | 作り込んだ場所。1棟(公園は1か所)ごとに1フォルダで、入口は `build.py` |
| `src/fukuoka/world/` | データパックの書き出し、ワールド作り、案内板、馬、配布ZIP |
| `src/fukuoka/render/` | 図と地図 |
| `assets/` | 案内板の絵、駅の絵、地図の色、範囲の設定 |
| `weekly/` | ランドマークを週に1つ作るときの手順書と、準備、予想図、確認用のワールドのプログラム |
| `tests/` | 検査。`server/` は配布ZIPをサーバーで開いて調べるもの |

新しい建物を足すときは、`landmarks/` に建物の名前のフォルダ(英小文字と `_`)と `build.py` を作り、`landmarks/build.py` の `PARTS` に加えます。大きくなったら、同じフォルダの中で外装や内装に分けます。隣と敷地をゆずり合う建物は、隣の `build.py` から呼び出します。作った建物の番号と段階は、同じファイルの `STATUS` に書きます。`build landmark` を動かすと、READMEの作り込みの地図にも反映されます。書き方と段階は `src/fukuoka/render/progress.py` にあります。
