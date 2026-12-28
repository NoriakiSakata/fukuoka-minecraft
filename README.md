# 福岡の街を1ブロック=1mで(Minecraft Java版データパック)

博多駅から中洲、天神、大濠公園まで、東西約4.9km・南北約1.8kmの街を、国の3D都市モデル(PLATEAU)から自動で作ります。

> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
> Minecraft公式の製品ではありません。MojangおよびMicrosoftの承認を受けておらず、関係もありません。

![博多駅の正面](docs/landmark_hakata_front.png)

| 大濠公園 | 中洲 |
|---|---|
| ![大濠公園](docs/landmark_ohori.png) | ![中洲](docs/city_nakasu.png) |

画像は、置くブロックの計画からPythonで描いた立体図です。ゲーム画面ではありません。

## できること

- **街:** 約1.3万棟のビル、道路、川、橋。建物の形と高さはPLATEAUのデータに合わせてあります。
- **地下鉄空港線:** トロッコで博多、中洲川端、天神、大濠公園の4駅を行き来できます。各駅で自動で止まります。
- **作り込んだ場所:** 博多駅(写真を参考にした外壁、大時計、大屋根、駅前広場、公式の構内図の並びに合わせた通路と改札口、2階の新幹線コンコース、3階の広間、在来線と新幹線のホーム、屋上庭園、広場を囲むビルの外壁)、2026年に完成した西日本シティビルと明治公園、大濠公園(島をつなぐ橋、浮見堂、園路)。
- **歓迎の案内板(配布マップだけ):** 博多駅前の道路に、幅26×高さ16ブロックの看板があります。額縁に入っているのは、街のブロックを真上から見たマイクラの地図です。
- **観光用の馬とポーション(配布マップだけ):** 博多駅の北側、タクシーの待機場の中に、鞍つきの足の速い馬5頭と、俊敏のポーションのチェストがあります。

![案内板の絵](docs/board.png)

## 遊び方

方法は2つあります。すぐ遊ぶなら配布マップ、自分のマイクラの中で街ができていく様子を見たいならデータパックを使ってください。

### 配布マップで遊ぶ(コマンド不要)

1. [**fukuoka-1block-1m.zip をダウンロード**](https://github.com/NoriakiSakata/fukuoka-minecraft/releases/latest/download/fukuoka-1block-1m.zip)します(約41MB、展開後は約200MB)。
2. 展開して、中の `fukuoka-1block-1m` フォルダをマイクラの `saves` フォルダに入れます。
   - Windows: `%APPDATA%\.minecraft\saves`
   - macOS: `~/Library/Application Support/minecraft/saves`
3. Java版 **26.4.1** のシングルプレイで「福岡の街 1ブロック=1m」を開きます。博多駅の正面から始まります。

#### 建物を変えたあとに、案内板の地図を描き直す

案内板の地図は、街を変えても自動では変わりません。次の手順で、今の街に合わせて描き直せます。Python 3 と Pillow が必要です。

1. マイクラで「保存してタイトルへ戻る」を押し、ワールドを閉じます。
2. このリポジトリをダウンロードし、その中で次を実行します。

   ```bash
   python3 scripts/update_map.py "ワールドのフォルダ"
   ```

3. ワールドを開き直します。

書き換えるのは地図の絵だけで、街のブロックは変えません。元の地図は、ワールドの中の `board_backup` に残ります。

配布マップにデータパックは入っていないので、下の `/function` のコマンドは使えません。

### データパックで作る

**今あるワールドには使わないでください。** 専用の新しいワールドを作ります。

対象は Java版 **26.4.1** です。試験は26.4と26.4.1の画面なしサーバーで行いました。

1. 新しいワールドを作る画面で、ゲームモードを「クリエイティブ」、ワールドタイプを「スーパーフラット」、構造物の生成を「オフ」にします。
2. スーパーフラットのカスタマイズで、プリセットに次を貼ります。

   ```text
   minecraft:bedrock,60*minecraft:stone,3*minecraft:dirt,minecraft:grass_block;minecraft:plains
   ```

3. データパックの画面で、[`datapacks/`](datapacks) の3つのZIPを入れます。
   - `fukuoka_city.zip`(街。必須)
   - `fukuoka_subway.zip`(地下鉄)
   - `fukuoka_landmark.zip`(博多駅と大濠公園)
4. ワールドに入り、次の順に実行します。前のものが完成してから、次に進んでください。地層が違うワールドでは始まらず、何も変更しません。

   ```mcfunction
   /function fukuoka:city/start
   /function fukuoka:subway/start
   /function fukuoka:landmark/start
   ```

街は約2〜3分、地下鉄と作り込みはそれぞれ10秒ほどで完成しました(Apple製チップのMacで実測)。完成後のワールドは約300MBです。

止まってしまったときは、`start` を `resume` に変えて実行すると続きから作ります。更地に戻す機能はありません。

### 見て回る(データパックで作った場合)

| コマンド | 行き先 |
|---|---|
| `/function fukuoka:city/view/all` | 街の全体。`tenjin` `nakasu` `hakata` `ohori` もある |
| `/function fukuoka:subway/view/ohori` | 地下鉄のホーム。`tenjin` `nakasu` `hakata` もある |
| `/function fukuoka:landmark/view/front` | 博多駅の正面。`hall` `gate` `hall3` `platform` `shinkansen` `roof` もある |
| `/function fukuoka:landmark/view/ukimido` | 大濠公園の浮見堂。`ohori` `path` `jogging` もある |

### 地下鉄の乗り方

1. ホームの壁にある緑のブロックの上のボタンを押し、出てきたトロッコに乗ります。
2. 金のブロックの上のボタンで出発します。
3. 次の駅で自動で止まります。しゃがむと降りられます。

## 博多駅周辺は、どこまで作ったか

完成ではなく、博多駅は1階の通路を中心に作った段階です。

| 場所 | どこまで作ったか | まだのところ |
|---|---|---|
| 博多駅 1階 | 通路、改札口、案内所、博多口のエスカレーターとエレベーター | 店の中、細かい設備。駅の中の地下鉄の階段は囲いだけ |
| 地下鉄の入口と2階デッキ | 大屋根の下の入口からホームまで。デッキは博多バスターミナルとKITTE博多の2階の入口まで | 両隣の建物の中は入口の部屋だけ |
| 博多駅 2階と3階 | 博多口の回廊、新幹線コンコース、ホーム、3階の広間の大まかな形 | 店、待合室などの細かい内装 |
| 博多駅 4階より上 | 外装と屋上庭園だけ | 中は空洞 |
| 博多口と筑紫口の広場 | 大屋根、通路、木、タクシーの待機場、バス停の屋根、馬 | 置かれた美術作品、広告 |
| 広場を囲む20棟(博多バスターミナルとKITTE博多を含む) | 外装(壁の色と窓)だけ | 中は空洞 |
| 西日本シティビル | 外装だけ | 中は空洞。北東の立体広場は大まかな形 |
| 明治公園 | 園路、大階段、芝生、店舗棟の外側と屋上 | 店舗棟の店の中、地下の駐輪場 |
| そのほかの街 | 外側だけ。色は用途ごとの仮のもの | 実物の外装と内装 |

## 実際の街と違うところ

- 地面は平らです。坂や、都市高速などの高架はありません。
- 建物は、博多駅の一部を除いて外側だけです。壁や窓の色は、博多駅の周りの20棟ほどを除いて、実在のビルの色ではありません。企業のロゴや看板は作っていません。
- 地下鉄の線路は縦横の直線をつないだ形で、実際より長くなっています。出口の位置と駅の造りは、博多口の入口のほかは創作です。
- 木や花、博多駅の細かな寸法などは創作や推定です。どこまでが本物かは[設計図](docs/design.md)の10章にまとめました。
- データは2024年度(駅と線路は2022年度)のものです。天神などの再開発で、今の街とは違う所があります。博多駅前の西日本シティビルと明治公園だけは、公開資料から足しました。

## 自分で作り直す

Python 3 と Pillow が必要です。確認した環境は macOS、Python 3.14、Pillow 12.3 です。

1. [G空間情報センターの福岡市のページ](https://www.geospatial.jp/ckan/dataset/plateau-40130-fukuoka-shi-2024)から次の2つを入手し、`data/` に置きます。
   - `40130_fukuoka-shi_city_2024_citygml_2_op.zip`(993MB)
   - `40130_fukuoka-shi_2022_related.zip`(1MB)
2. 次の順に実行します。全部で約3分かかります。

   ```bash
   pip install -r requirements.txt
   python3 scripts/extract.py
   python3 scripts/parse_citygml.py
   python3 scripts/parse_lod2.py
   python3 scripts/analyze.py
   python3 scripts/build_map.py
   python3 scripts/build_pack.py
   python3 scripts/build_city.py
   python3 scripts/subway_plan.py
   python3 scripts/build_subway.py
   python3 scripts/build_landmark.py
   python3 scripts/draw_board.py   # 案内板の看板と駅名。macOSの書体を使う
   ```

作り方の詳しい説明は[設計図](docs/design.md)、制作の過程と失敗は[制作記録](docs/devlog.md)にあります。`docs/map.html` をブラウザで開くと、建物を高さで色分けした地図を見られます。

## 出典とライセンス

- 出典:[国土交通省 PLATEAU](https://www.mlit.go.jp/plateau/)「3D都市モデル(Project PLATEAU)福岡市(2024年度)」と、同2022年度の関連データセット。**これらを加工して作成**しました。国土交通省や福岡市が作成したものではありません。
- PLATEAUのデータには[公共データ利用規約(第1.0版)](https://www.digital.go.jp/resources/open_data/public_data_license_v1.0)が適用され、CC BY 4.0に従った利用も認められています。詳しくは[PLATEAUのサイトポリシー](https://www.mlit.go.jp/plateau/site-policy/)をご覧ください。
- データを加工したもの(`datapacks/` のデータパック、`docs/` の地図と図)を使うときは、上の出典と、加工したものであることを書いてください。
- `scripts/` のプログラムは [MIT License](LICENSE) です。
