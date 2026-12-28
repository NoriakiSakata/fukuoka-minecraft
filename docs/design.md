# 福岡市マインクラフト化 設計図

作成日:2026-12-27(同日、フェーズ6の公開準備まで更新) / 対象:Minecraft Java版 26.4.1 / 地図:[map.html](map.html)

数字は、断りがなければプラトーのデータから計算した値です。確認できていないものには「推定」と書いています。

## 1. 決めたこと

4つとも依頼者が承認しました。

| # | 決めること | 内容 | 理由 |
|---|---|---|---|
| 1 | 建物の高さに使う値 | LOD1モデルの高さ | 「計測高さ」には、隣の高層棟やクレーンを拾ったらしい値がある(3章) |
| 2 | 建物の中の床 | 作らず、外側だけにする | コマンドと置くブロックを大きく減らせる(6章) |
| 3 | 範囲の端 | 4,880×1,760mの長方形 | チャンクにぴったり合う(4章) |
| 4 | 地下鉄の線形 | 縦横の直線をつないだ形 | 加速レールは曲がれず、斜めの線路では加速できない(7章) |

## 2. 入力データ

| ファイル | サイズ | 使うもの |
|---|---|---|
| `40130_fukuoka-shi_city_2024_citygml_2_op.zip`(v4) | 993MB(全部展開すると約19.5GB) | 範囲にかかる15メッシュの建物と道路、4メッシュの土地利用 |
| `40130_fukuoka-shi_2022_related.zip` | 1MB | 駅、鉄道、ランドマーク |

- 展開したのは約607MBだけです。
- 座標系は **EPSG:6697**(JGD2011の緯度・経度と標高)で、軸の順番は **緯度、経度、標高** です。読み込んだ全ファイルがこの座標系でした。
- 駅と鉄道は2022年度のデータです。2023年に延伸した七隈線の博多方面は入っていません。

### データの有無

| 種類 | 有無 | 対応 |
|---|---|---|
| 建物 | あり | 範囲内 **13,461棟**。うち1,864棟は屋根の形があるLOD2 |
| 道路 | あり(面の形だけ) | 範囲内4,422個、約190万m²。車線や歩道の区別はない |
| 水面 | 専用のモデルはない | 土地利用の「水面」(約67万m²)で代用する。川の名前と深さはない |
| 橋 | 専用のモデルはない | 道路に「橋梁」の区分が51個ある。橋の形や高さはない |
| 地形 | あり(範囲にかかる16ファイルで約350MB、展開すると約7.4GB) | 地面をY=0の平らにするので使わない |
| 公園・緑地 | 専用のモデルはない | 土地利用の「公共空地」(約67万m²)で代用する |

## 3. 建物の高さ

高さの値がない建物は **0棟** でした。ただし、値は2種類あり、大きく食い違います。

| | 計測高さ | LOD1の高さ(採用案) |
|---|---|---|
| 意味 | 建物の高さの属性値 | モデルの上面と下面の差。点群の中央値から作られている |
| 最高 | 133.4m | **107.2m** |
| 1階あたりの中央値(3階以上) | 3.85m | 3.21m |
| 1階あたり8mを超える棟(3階以上) | 188棟 | 20棟 |

- 2つの差が3mを超える建物は4,960棟、10mを超える建物は1,365棟です。
- 例:X=1053, Z=308の2階建ては、計測高さ93.9mに対しLOD1は6.1mです。すぐ隣に約95mの建物があります。
- LOD1にも弱点があります。低層部が広い建物では、塔の部分が実際より低くなります。目立つ建物は個別に直します。
- 階数が不明か0の建物は1,830棟です。高さ÷3.5mで補います。

| LOD1の高さ | 棟数 |
|---|---|
| 5m未満 | 2,312 |
| 5〜10m | 4,749 |
| 10〜20m | 3,073 |
| 20〜31m | 1,835 |
| 31〜45m | 1,286 |
| 45〜60m | 171 |
| 60〜100m | 34 |
| 100m以上 | 1 |

中央値は9.6mです。最高でもY=108前後で、高さの上限(Y=319)に収まります。10m²未満の小さな建物が445棟あります。

## 4. 座標と範囲

- 平面直角座標系 第2系(EPSG:6670)でメートルに変換する。変換式は [geo.py](../scripts/geo.py) にあり、別の計算式と縮尺が100万分の1未満の差で一致した。
- 原点(X=0, Z=0)は北緯33.5965、東経130.3715。平面直角座標では北 66,328.103m、東 −58,331.558m。
- X = 東向きの値 − 原点、Z = 原点 − 北向きの値。
- **範囲は X=0〜4879、Z=0〜1759(305×110チャンク)** とする。
- 指定の緯度・経度の四角は、座標系の北と真北のずれ(約0.33度)で少し傾く。この長方形なら、西端の最大約10mの三角形を除いて全部入る。
- 北西側には博多湾の海面が入る。

### 高さ方向(スーパーフラット)

| Y | 中身 |
|---|---|
| 1以上 | 建物 |
| 0 | 地面(草、道路、水面) |
| −3〜−1 | 土 |
| −63〜−4 | 石60段(地下鉄はY=−20前後) |
| −64 | 岩盤 |

水面は地面より1段低いY=−1です。川と池の深さはデータにないため、3ブロック(Y=−3〜−1)で仮置きしました(推定)。

## 5. 駅とランドマーク

| 場所 | X, Z | 確かさ |
|---|---|---|
| 大濠公園駅 | 749, 730 | 確認(駅の点と線路のずれ0.5m) |
| 赤坂駅(通過) | 1761, 839 | 確認 |
| 天神駅 | 2515, 596 | 確認(0.4m) |
| 中洲川端駅 | 3233, 228 | 確認(0.7m) |
| 祇園駅(通過) | 3979, 292 | 確認 |
| 博多駅(地下鉄) | 4567, 739 | 確認(0.5m) |
| 博多駅ビル | 4458〜4572, 627〜874 | 確認。LOD2あり、高さ56.2m |
| 大濠公園の池 | 212〜667, 811〜1502 | 確認。中の島の形もある |
| 大濠公園の外周 | 150〜710, 690〜1590 | **推定**。隣の緑地とつながっていて分けられない |
| 西鉄福岡(天神)駅 | 2575, 806 | 駅の点は確認。駅ビルの範囲は**推定** |
| パルコ | 2471〜2548, 604〜703 | **推定**。建物データに名前がない |
| キャナルシティ | 3592〜3765, 618〜963 | **推定**。同上 |
| 那珂川 | 3322〜3570, 676〜1014付近 | **推定**。水面に名前がない |
| ワンビル | 2581〜2678, 617〜691 | **推定**。完成後の形がない |
| 屋台街 | 3340〜3460, 630〜730 | **推定**。データがなく、一般知識による仮置き |

「確認」は、プラトーの中で複数のデータが一致したという意味です。現地や別の地図とは照合していません。

**ワンビルは今のデータでは作れません。** 該当する場所の建物は高さ2.0m、用途不明で、建設中の状態とみられます。公開情報では地上19階、高さは約97mとするものと約92mとするものがあります([Impress Watch](https://www.watch.impress.co.jp/docs/news/1657324.html)、[福岡市](https://www.city.fukuoka.lg.jp/jutaku-toshi/kaihatsu/shisei/tbbb_bldg.html))。第2弾の前に正式な値を確かめます。

## 6. 生成方法と見積もり

### 26.4.1での決まりごと

手元にある26.4本体から読み取りました。26.4.1本体はまだ入っていませんが、データパックの形式番号はどちらも129.0です。

| 項目 | 値 |
|---|---|
| `pack.mcmeta` | `min_format` と `max_format` を 129 にする |
| `/fill` の上限 | 32,768ブロック(`max_block_modifications`) |
| 一度に実行できるコマンド | 65,536(`max_command_sequence_length`) |
| `/forceload` の上限 | 1回256チャンク |

### 進め方

1. 範囲を160m四方の341区画に分ける。1区画は100チャンクで、`/forceload` の上限に収まる。地面1段(25,600ブロック)も1回の `/fill` で塗れる。
2. 1区画ごとに「forceload → 読み込みを待つ → 生成 → forceload解除」を行う。
3. `schedule` で次の処理へつなぎ、65,536コマンドの上限を避ける。
4. `/fill` は `strict` を付け、周囲のブロックの更新を減らす。

建物は次の順に置きます。色と窓の形は、用途で選ぶテンプレートで変えます。実在のビルの色ではありません。

1. 輪郭を1mのマス目に直し、屋根を置く。
2. 壁を「仮のブロック」(紫のコンクリート)で立てる。柱だけは本物の壁で立てる。
3. 各階の窓の高さで、建物を囲む箱の中の仮のブロックを、1〜数コマンドでガラスに置き換える。
4. 残った仮のブロックを、壁に置き換える。

### 試作後の見積もり(外側だけ)

| | フェーズ1の見積もり | 試作後 |
|---|---|---|
| 建物のコマンド | 約78.4万 | **約68.6万**(試作と同じスクリプトで全棟を計算) |
| 地面のコマンド | 約9.7万 | 約9.7万 |
| ファイルの大きさ | 約48MB | 約42MB(建物は計算で37MB、地面は推定) |
| 処理の速さ | 毎秒5千〜2万コマンド(仮定) | **毎秒約1.7万〜2.9万コマンド(実測)** |
| 全域の実行時間 | 5〜15分 | **3〜8分(推定)** |

速さは、画面なしの試験サーバー(26.4、このMac)で測りました。全域の時間には、チャンクの読み込みの見込みを含みます。ゲーム画面を開いたままだと遅くなる可能性があります。30分を大きく下回るので、構造物ファイル方式には切り替えず、このまま進めることを提案します。

試作後の見積もりも記録として残しています。全域の実際の結果は9章にあります。

### フェーズ1時点の見積もり(記録)

| | A. 外側だけ(おすすめ) | B. 各階の床も作る |
|---|---|---|
| 地面(道路、水面、公園) | 約9.7万 | 約9.7万 |
| 屋根 | 約18.2万 | 約18.2万 |
| 壁 | 約27.3万 | 約27.3万 |
| 窓の帯 | 約32.9万 | 約32.9万 |
| 床 | 0 | 約75.0万 |
| **コマンド数** | **約88万** | **約163万** |
| 置くブロック数 | 約1,800万 | 約3,200万 |
| ファイルの大きさ(推定、1行55文字) | 約48MB | 約90MB |
| 実行時間(推定) | 5〜15分 | 10〜30分 |

- 実行時間は、毎秒5千〜2万コマンドと、3.4万チャンクの読み込みを仮定した **推定** です。試作で実測して直します。
- 地下鉄と、ランドマークの作り込みは含みません。
- コマンドが多い主な理由は、道路が斜めで、壁が階段状の短い線に分かれるためです。

### 重すぎた場合の代替案

1. **窓を減らす**:20m未満の建物は、窓の帯を1階おきにする。
2. **小さな建物を省く**:10m²未満の445棟を作らない。
3. **構造物ファイル(.nbt)に切り替える**:Pythonで完成形を作り、`/place template` で置く。48m四方に分けると約3,800列、コマンドは1万前後に減る見込み(推定)。ブロックを1つずつ指定できるので、ランドマークにも向く。

Aで試作し、全域の換算が30分を超えるなら3に切り替えることを提案します。

## 7. 地下鉄空港線(作成済み)

![天神駅のホーム](subway_platform.png)

`datapacks/fukuoka_subway.zip` です。全域(9章)が完成したワールドに、あとから追加します。

| 区間 | 実際の線路 | 作った線路 | 乗車時間(試験サーバーでの実測) |
|---|---|---|---|
| 大濠公園 → 天神 | 1,842m | 2,208m | 約4分36秒 |
| 天神 → 中洲川端 | 837m | 1,086m | 約2分14秒 |
| 中洲川端 → 博多 | 1,675m | 2,219m | 約4分34秒 |
| 合計 | 4,354m | 5,513m | 約11分24秒(停車時間を除く) |

- **線形:** 縦横の直線だけでつないだ。実際の線路からのずれは最大約50m。フェーズ1の見積もり(約5,050m)より長いのは、線路に沿わせるために曲がり角を増やしたため。
- **複線:** 東行きと西行きの線路が8m離れて並び、大濠公園と博多の先でつながって一周する。
- **駅:** 大濠公園、天神、中洲川端、博多。赤坂と祇園は通過し、駅は作っていない。
- **深さ:** 線路はY=−20。指定どおりの値で、実際の深さは公開資料で確認できなかった。
- **出口:** 各駅に2か所。建物、車道、水面、これから作り込む博多駅ビルとワンビルの場所を避けて自動で選んだ。**実際の出口の位置ではない。** 例外は博多駅の南側の出口で、博多口の大屋根の北の端に置いた(下の「地下鉄の入口と2階デッキ」)。
- **駅の造りと色は創作。** 駅名の表示だけを付け、ロゴや実在の看板は作っていない。

### 使い方

1. 全域が完成したワールドを閉じ、ワールドの `datapacks` フォルダに `fukuoka_subway.zip` を入れて開き直す。
2. `/function fukuoka:subway/start` を実行する。
3. ホームで、向かいの壁の緑のブロックの上にあるボタンを押し、トロッコを呼んで乗る。
4. 金のブロックの上のボタンで出発する。次の駅で自動で止まる。しゃがむと降りられる。

| コマンド | 内容 |
|---|---|
| `/function fukuoka:subway/start` | 地下鉄を作る。完成後にもう一度実行すると同じ形に作り直すので、駅や線路に加えた変更は消える |
| `/function fukuoka:subway/resume` | 止まってしまったときに、続きから作る |
| `/function fukuoka:subway/view/tenjin` | 天神駅のホームへ移動する。`ohori`、`nakasu`、`hakata` もある |
| `/function fukuoka:subway/clear_carts` | 読み込まれている範囲のトロッコを、**自分で置いたものも含めて**すべて消す |

### 仕組み

- 空のトロッコは減速が速いため、加速レールを5マスごとに置いた。
- 駅の手前で3段上り、下り坂の加速レールを切っておくと、そこで止まる。ボタンを押すと動力が入って下り始める。

### 試験の結果(26.4の画面なしサーバー)

| 確かめたこと | 結果 |
|---|---|
| 全コマンドの文法、上限、読み込み範囲、線路のつながり | 問題なし |
| 8か所の出口からホームまで歩けるか | すべて歩ける(計算上) |
| 一周8区間の走行 | 乗客あり(豚で代用)、乗客なしとも、すべての停車位置で止まり、再び出発した |
| 完成した街への追加 | 約9秒で完成。地下鉄5,912か所と街7,000か所の抜き取りがすべて一致 |
| 途中で止めて再起動し、`resume` を実行 | 続きから完成し、5,912か所すべて一致 |
| forceloadの解除 | 0チャンクになった |
| 人が乗ったときの動き | **まだ確かめていない**(見た目と26.4.1での動作は、あとで配布マップで確認した) |

## 8. 最初の試作範囲(作成済み)

**X=2480〜2687、Z=592〜799(208m四方、13×13チャンク)**

200mちょうどではチャンクの途中で切れるため、208mにしました。

- 端にかかる建物は、途中で切らずに全部作る。そのため建物は31棟、読み込む範囲は418チャンク(X=2432〜2735、Z=544〜895)になった。forceloadは256チャンク以内の2回に分けた。
- 天神駅、渡辺通り、パルコとワンビルの場所(どちらも推定)が入る。
- ワンビルの場所は空き地にした。
- コマンドは3,389、置くブロックは約27万。
- 道路の車線、歩道、街路樹はデータにないため作っていない。舗装するのは208m四方の中だけ。

![試作の立体図](pilot_preview.png)

この図は、データパックの中身をPythonで再現したもので、ゲームのスクリーンショットではありません。

### 使い方

1. マイクラ 26.4.1 で新しいワールドを作る。ゲームモードはクリエイティブ、ワールドタイプはスーパーフラット、構造物の生成はオフ。
2. スーパーフラットのカスタマイズで、プリセットに次を貼る。

   ```text
   minecraft:bedrock,60*minecraft:stone,3*minecraft:dirt,minecraft:grass_block;minecraft:plains
   ```

3. 作成画面の「データパック」に `datapacks/fukuoka_pilot` フォルダを入れて、有効にする。
4. ワールドに入り、次のコマンドを使う。

| コマンド | 内容 |
|---|---|
| `/function fukuoka:pilot/start` | 天神を作る |
| `/function fukuoka:pilot/tp` | 全体が見える場所へ移動する |
| `/function fukuoka:pilot/clear` | 更地に戻す |

地層が違うワールドや、すでに試作があるワールドでは、何も変えずに中止します。

### 試験の結果(26.4の画面なしサーバー)

| 確かめたこと | 結果 |
|---|---|
| 文法、ブロック名、`/fill` の上限 | 問題なし(全行) |
| 計画どおりのブロックか | 抜き取り1,000か所すべて一致 |
| forceloadの解除 | 0チャンクになった |
| 2回続けて実行 | 2回目は中止された |
| 更地に戻す | 抜き取り1,000か所すべて一致 |
| 地層が違うワールドで実行 | 中止され、調べた場所は変わらなかった |
| ゲーム画面での見た目、26.4.1での動作 | このときは未確認(あとで配布マップで確認した) |

## 9. 全域(作成済み)

![上から見た全域](city_top.png)

![中洲と那珂川](city_nakasu.png)

![博多駅の周り](city_hakata.png)

図はどれも、データパックの中身をPythonで再現したものです。ゲームのスクリーンショットではありません。

| 項目 | 値 |
|---|---|
| 建物 | 13,614棟(端にかかる建物も切らずに含む) |
| 道路 | 約187万m² |
| 川、池、海 | 約67万m² |
| 橋(下に水が通る道路) | 約2.8万m² |
| 公園、緑地 | 約61万m² |
| `/fill` の数 | 804,222 |
| 置くブロック | 約3,415万(仮の壁の置き換えを含む) |
| 配布ファイル | `datapacks/fukuoka_city.zip`(8.6MB) |
| 実行時間 | **2分35秒**(試験サーバー2台を同時に動かしたときの実測) |
| 完成後のワールド | 約300MB |

### 仕組み

- 341区画を端から順に作る。次の区画を先に読み込み、終わった区画のforceloadは解除する。1回のforceloadは256チャンク以内で、同時に読み込むのは最大397チャンク。
- 水面に接する「橋梁」区分の道路と、水面に重なる道路は、下に水を通して橋にする。
- 50個分の `/fill` を、マクロ関数の引数としてまとめて渡す。普通に書くと、コマンドだけで約2GBのメモリを使い続けた。

### 使い方

1. 8章と同じ手順で新しいワールドを作り、データパックに `datapacks/fukuoka_city.zip` を入れる。
2. ワールドに入り、次のコマンドを使う。

| コマンド | 内容 |
|---|---|
| `/function fukuoka:city/start` | 全域を作る。進み具合は画面下に出る |
| `/function fukuoka:city/resume` | 止まってしまったときに、続きから作る |
| `/function fukuoka:city/view/tenjin` | 天神へ移動する。`hakata`、`nakasu`、`ohori`、`all` もある |

- 途中でワールドを閉じても、開き直せば自動で続きから進む。
- 更地に戻す機能はない。やり直すときは新しいワールドを作る。
- 中が暗い建物に敵が湧かないように、`spawn_monsters` を `false` にする。
- 試作があるワールドでは始まらない。先に `/function fukuoka:pilot/clear` を実行する。

### 試験の結果(26.4の画面なしサーバー、メモリ上限2GB)

| 確かめたこと | 結果 |
|---|---|
| 全コマンドの文法、上限、読み込み範囲 | 問題なし |
| 計画どおりのブロックか | 抜き取り7,000か所すべて一致 |
| 途中で止めて再起動 | 自動で続きから進み、7,000か所すべて一致 |
| 実行中に `resume` を押す | 壊れずに完成した |
| forceloadの解除 | 0チャンクになった |
| 地層が違うワールド、試作があるワールド | 始まらない。地層が違うワールドの地面は変わらなかった |
| ゲーム画面での見た目と重さ、26.4.1での動作 | このときは未確認(あとで配布マップで確認した) |

### 今の限界

- **高架がない。** 都市高速、JR、西鉄の高架は作っていない(JRは博多駅の構内だけ10章で作った)。都市高速とみられる「高架橋」区分の道路(約0.9万m²)は地面に描いている。
- **線路、車線、歩道、街路樹がない。** 線路は中心線の位置だけ、ほかはデータがない。
- **地面は平ら。** 福岡城跡や南側の坂は再現していない。
- **橋の下は船で通れない。** 水面のすぐ上が橋の路面になっている。
- **広い低層部を持つ高層ビルは、低くなることがある。** LOD1の高さが中央値のため。

## 10. ランドマーク第1弾:博多駅と大濠公園(作成済み)

![博多駅の正面](landmark_hakata_front.png)
![大濠公園](landmark_ohori.png)

`datapacks/fukuoka_landmark.zip` です。全域(9章)が完成したワールドに、あとから追加します。地下鉄(7章)とはどちらが先でもかまいません。

### どこまでが本物か

| 場所 | データや公開情報に基づくもの | 創作・推定 |
|---|---|---|
| 博多駅ビル | 輪郭と高さ56m。屋上に庭園と小さな列車があること。写真から、壁の構成(縦の板、屋根つき歩道の突き当たりに大時計のあるガラス面、大屋根の後ろの低い階のガラス、張り出した軒)と筑紫口側の横長の窓 | 板の間隔、階の高さ、時計の大きさと高さ、北と南の壁、屋上の配置 |
| 駅前の大屋根 | 位置と曲面の形(LOD2)。写真から、白い鉄骨の格子と枝分かれする柱 | 柱の本数と位置 |
| 駅前の広場 | 屋根つきの歩道と小屋の位置と高さ。写真から、しま模様の舗装、木の位置、タクシーの待機場と区画、道路ぞいのバス停の屋根 | しまの幅、街灯の位置、車の数と色、木の細かい位置、小屋のうち写真にないものの見た目 |
| 在来線ホーム | 上屋の位置と高さ。2階にあり、4面8線であること | ホームの端の位置、線路の曲がり方、階段の位置、ベンチと看板。床と天井の色は写真から |
| 新幹線ホーム | 駅舎と上屋の形。3階にあり、3面6線であること | ホームの端の位置、線路と階段の位置、柵の切れ目。床の色と柵は写真から |
| 1階のコンコース | 東西の口を結ぶ通路があること。写真から、床のしま、柱の色、改札機の列 | 広さ、位置、柱と改札機の数、きっぷ売り場、案内所、水のエレベーター |
| 3階の広間 | 写真から、白地に青い模様の柱、明るい天井、窓 | 位置、広さ、吹き抜けからの階段、ベンチ |
| 大濠公園の池と島 | 輪郭。4つの橋で島がつながること | 橋の造りと色 |
| 園路 | 池側から、れんが3m、植栽2.5m、ゴムチップ4.5m、アスファルト4.5m | ゴムチップの色、街灯 |
| 浮見堂 | 位置。朱色であること | 屋根の形と色、柱の数 |
| 木と花 | なし | すべて創作。島の名前(柳島、松島、菖蒲島)にちなんだ |

公開情報の出どころ:[大濠公園 公式サイト](https://www.ohorikouen.jp/map/)(園路)、[福岡市の公園計画資料](https://www.city.fukuoka.lg.jp/jutaku-toshi/koenkeikaku/midori/documents/03.centralpark-kihonkeikaku-siryouhen04.pdf)(園路)、[クロスロードふくおか](https://www.crossroadfukuoka.jp/spot/12492)(浮見堂)、[tabi-mag](https://tabi-mag.jp/fu0092/)(島と橋)、[クロスロードふくおか](https://www.crossroadfukuoka.jp/spot/11835)(駅の屋上庭園)、[駅探](https://ekitan.com/transit/article/station/hakata)(駅の階の構成)、[ニコニコ大百科](https://dic.nicovideo.jp/a/%E5%8D%9A%E5%A4%9A%E9%A7%85)(ホームの面数と線数)。検索結果の要約で確かめたもので、元のページは読み込んでいない。

### 博多駅の外装と駅前

![博多口の広場から](look_plaza.png)
![南の上空から](look_south.png)
![タクシー乗り場のロータリー](look_rotary.png)
![筑紫口](look_east_high.png)

置くブロックの計画から描いた予想図で、ゲーム画面ではない。

- `scripts/hakata_exterior.py` が作る。建物の輪郭と高さはデータのまま。写真は見た目の参考だけに使い、画像は入れていない。
- 縦の板は1mおき。すき間は壁を1m奥に下げて影を付けた。
- 大時計は直径11m。1ブロック1mでは数字を描けないので、実際より大きく、目印だけにした。
- 建物の「博多駅」の文字は、1ブロック1mでは大きくなりすぎるため作らず、入口の看板にした。企業のロゴ、店の看板、広告もない。
- 予想図は `scripts/look.py` で描く。

26.4.1の画面なしサーバーで街全体を作り直し、抜き取り16,964か所がすべて一致した。地下鉄も8区間すべてで停車した。駅前から全ホームと東口まで、計算上は歩ける。ゲーム画面での見た目はまだ確かめていない。

写真はすべてWikimedia Commonsのもの。撮影時期が違うため、今の駅と異なる所があるかもしれない。

| 参考にした所 | 写真 | 撮影者 | 利用条件 |
|---|---|---|---|
| 正面の外壁、入口まわり | [JR Hakata City the entrance at Hakata-guchi 1-1 Hakata-eki](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_entrance_at_Hakata-guchi_1-1_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 広場のしま模様、案内板、並木、大屋根 | [Hakata Exit Station Square and JR Hakata City Hakata-eki-c](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_and_JR_Hakata_City_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| 大屋根の骨組みと柱 | [Hakata Exit Station Square the canopy Hakata-eki-chūōgai H](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_the_canopy_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 大時計、正面の段の構成、軒 | [JR Hakata City the Hakata Large Clock seen from Hakata Exi](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_Hakata_Large_Clock_seen_from_Hakata_Exit_Station_Square_Hakata-ku_Fukuoka_20241121.jpg) | Hirho | CC BY-SA 4.0 |
| 外壁の縦の板、タクシー乗り場と広場の配置 | [Hakata Exit Station Square S from Hakata Bus Terminal 2023](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_S_from_Hakata_Bus_Terminal_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 広場の南側のガラスの小屋 | [Hakata Exit Station Square N from the pedestrian deck of K](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_N_from_the_pedestrian_deck_of_Kitte_Hakata_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 軒の明かり | [Hakata Exit Station Square the S view from the N side Haka](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_the_S_view_from_the_N_side_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20250110.jpg) | Hirho | CC BY-SA 4.0 |
| タクシー乗り場の屋根、植え込み、タクシー | [Hakata Exit Station Square the taxi stand Hakata-eki-chūōg](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_the_taxi_stand_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230801.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口の駅前の車道 | [Chikushi Exit Station Square W from Hakata Station Chikush](https://commons.wikimedia.org/wiki/File:Chikushi_Exit_Station_Square_W_from_Hakata_Station_Chikushi-guchi_INT_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口の屋根の下 | [Chikushi Exit Station Square E from the entrance Hakata-ek](https://commons.wikimedia.org/wiki/File:Chikushi_Exit_Station_Square_E_from_the_entrance_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口側の外壁 | [Hakata Station (JR) 20160405](https://commons.wikimedia.org/wiki/File:Hakata_Station_(JR)_20160405.JPG) | そらみみ (Soramimi) | CC BY-SA 4.0 |
| 大屋根の格子、外壁の板とすき間 | [JR Hakata City monument of undulating roof](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_monument_of_undulating_roof.jpg) | Lc055a | CC BY-SA 3.0 |

### 博多口の配置を写真に合わせる

![正面の上空から](look_air.png)
![タクシーの待機場](look_pool.png)

依頼者が示した、博多口を正面の上空から写した写真に配置を合わせた。写真は見ただけで、リポジトリには入れていない。小屋の足元9か所を手がかりに写真の画素を座標へ直し、位置を読んだ(駅前の地面で1〜3mほどの誤差)。

| 直した所 | 前 | 今 | ほかに照らした物 |
|---|---|---|---|
| 大時計のガラス面 | 大屋根の真上(Z=767〜796) | 屋根つき歩道の突き当たり(Z=703〜731) | 2023年と2024年の写真 |
| 大屋根の後ろの壁 | 上までガラス | 低い階と中ほどの高さだけガラス、上は縦の板 | 2023年の写真 |
| タクシーの待機場 | 丸い緑地 | 区画のある待機場。約27m×30m | OpenStreetMap、2011年と2023年の写真 |
| バス停の屋根 | Z=724まで | Z=745まで | OpenStreetMap |
| 広場の木 | 格子状に11本 | 写真の位置に約20本 | |
| 2階デッキのふくらみ、エスカレーター、地下鉄の入口 | | 約10m南へ | 粗い見積もり |

- 写真は、緑の屋根の小屋ができる前(2023年7月より前)のもの。小屋は今のデータのまま残した。
- **バス停の屋根が今もZ=745まであるかは確かめていない。** PLATEAUの2024年度のデータではZ=724で切れる。
- 案内板の前の見通しをふさぐ木2本は省いた。

### 博多バスターミナルとKITTE博多の外観

![博多バスターミナル](look_busterm.png)
![KITTE博多](look_kitte_n.png)

`scripts/hakata_around.py` の `bus` と `glass`。輪郭と高さはデータのまま。壁の色と窓の並びを写真に合わせた。

- 博多バスターミナル: 先の丸い白い壁、上の縦長の窓、青い枠の縦の格子、東の端のガラス。通り側は銀色の細かい格子の壁と外の階段。1階の上をめぐる帯と、バスの通る坂の口
- KITTE博多: 白い縦の線の入った淡いガラス面、塔のように分かれる角、上の3つの階の横の帯。2階と3階の下の張り出しと緑の帯。東の面は灰色の市松
- 店の広告と建物の名前は作らず、無地の壁にした。窓の間隔と階の高さは推定

| 参考にした所 | 写真 | 撮影者 | 利用条件 |
|---|---|---|---|
| 博多バスターミナルの通り側の銀色の壁 | [Hakata Bus Terminal 20180905](https://commons.wikimedia.org/wiki/File:Hakata_Bus_Terminal_20180905.jpg) | そらみみ | CC BY-SA 4.0 |
| 博多バスターミナルの丸い先、縦長の窓、青い枠 | [Hakata Bus Terminal the view ENE from the intersection 20230](https://commons.wikimedia.org/wiki/File:Hakata_Bus_Terminal_the_view_ENE_from_the_intersection_20230801.jpg) | Hirho | CC BY-SA 4.0 |
| タクシーの待機場と屋根つき歩道(2011年) | [Hakata station square and taxi pool](https://commons.wikimedia.org/wiki/File:Hakata_station_square_and_taxi_pool.jpg) | Lc055a | CC BY-SA 3.0 |
| 博多バスターミナルの線路側の壁 | [JR Hakata City and Hakata Bus Terminal the E side Hakata-eki](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_and_Hakata_Bus_Terminal_the_E_side_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| KITTE博多のガラス面と角 | [KITTE-Hakata Fukuoka Japan beta](https://commons.wikimedia.org/wiki/File:KITTE-Hakata_Fukuoka_Japan_beta.jpg) | Krkrkrme | CC BY-SA 4.0 |
| KITTE博多の低い階の張り出しと緑の帯 | [Kitte Hakata SE from Hakata Station Hakata Exit INT 9-1 Haka](https://commons.wikimedia.org/wiki/File:Kitte_Hakata_SE_from_Hakata_Station_Hakata_Exit_INT_9-1_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20250110.jpg) | Hirho | CC BY-SA 4.0 |
| KITTE博多の東の市松の壁 | [Kitte Hakata and JR Hakata City the E side Hakata-eki-chūōga](https://commons.wikimedia.org/wiki/File:Kitte_Hakata_and_JR_Hakata_City_the_E_side_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| KITTE博多の軒の細い板 | [Kitte Hakata at Hakata Post Office Intersection 9-1 Hakata-e](https://commons.wikimedia.org/wiki/File:Kitte_Hakata_at_Hakata_Post_Office_Intersection_9-1_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230912.jpg) | Hirho | CC BY-SA 4.0 |

配置の確認には © OpenStreetMap contributors の地図データも見た(データは取り込んでいない)。

### 博多駅の内装

![吹き抜け](look_hall.png)
![1階のコンコース](look_concourse.png)
![在来線の改札口](look_gate.png)
![3階の広間](look_hall3.png)
![在来線ホーム](look_platform.png)

置くブロックの計画から描いた予想図で、ゲーム画面ではない。看板、ベンチ、改札機の上の板は、実際はもっと薄い。

- `scripts/hakata_interior.py` が作る。
- 改札、通路、階段の並びは、次の「博多駅の間取り」で作り直した。
- 柱の草木の絵は作品なので写さず、2種類のブロックを混ぜた単純な模様にした。
- 店、広告、列車名や発車時刻は作っていない。

26.4.1の画面なしサーバーで街全体を作り直し、抜き取り16,963か所と、内装に絞った5,000か所がすべて一致した。看板やカーペットなど外れやすい物も落ちていない。地下鉄は8区間すべてで停車した。駅前から改札、全ホーム、3階の広間、東口まで、計算上は歩ける。ゲーム画面での見た目はまだ確かめていない。

| 参考にした所 | 写真 | 撮影者 | 利用条件 |
|---|---|---|---|
| 1階コンコースの床のしま、青緑色の柱、天井 | [JR-Hakata-STA 1F-Interior](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_1F-Interior.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| コンコースの奥行き、しまの向き | [Concourse, Hakata Station, Fukuoka - Jan 24, 2014](https://commons.wikimedia.org/wiki/File:Concourse,_Hakata_Station,_Fukuoka_-_Jan_24,_2014.jpg) | Simon Im | CC BY-SA 2.0 |
| 改札機の列、発車案内、改札の中の様子 | [JR-Hakata-STA Central-Gate](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Central-Gate.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 3階の広間の柱、床、天井、窓 | [JR-Hakata-STA 3F Inside](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_3F_Inside.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 改札機の色、係員の窓口 | [JR-Hakata-STA Hakata-City-3F-Gate](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Hakata-City-3F-Gate.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 在来線ホームの赤い床、黄色い線、階段の囲い、茶色の天井 | [JR-Hakata-STA Home3-4](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Home3-4.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 在来線ホームの天井と柱 | [JR-Hakata-STA Home5-6](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Home5-6.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 新幹線ホームの床と待合の柱 | [JR-Hakata-STA Platform13-14](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Platform13-14.jpg) | MaedaAkihiko | CC BY-SA 4.0 |
| 新幹線ホームの柵 | [JR-Hakata-STA Platform11-12](https://commons.wikimedia.org/wiki/File:JR-Hakata-STA_Platform11-12.jpg) | MaedaAkihiko | CC BY-SA 4.0 |

### 博多駅の間取り

![間取りの平面図](floormap.png)

置くブロックの計画から描いた平面図(`scripts/draw_floormap.py`)。上が西(博多口)、右が北で、公式の構内図と同じ向き。

| 中央改札口 | 新幹線中央改札口 |
|---|---|
| ![中央改札口](look_gate_c.png) | ![新幹線中央改札口](look_gate_s.png) |

| 中央通路 | 新幹線コンコース | 3階改札の中 |
|---|---|---|
| ![中央通路](look_passage.png) | ![新幹線コンコース](look_second.png) | ![3階改札の中](look_third.png) |

`scripts/hakata_floormap.py` が作る。次の並びを構内図に合わせた。

- 1階の通路の南に中央改札口、北に北改札口、南東に新幹線中央改札口。真ん中に案内所と地下鉄の階段
- 改札の中を東西に走る2本の通路(中央通路、北通路)と、両側から各ホームへ上る階段。1・2番ホームは南へ届かないので、中央通路の南側にだけ階段がない
- 通路の東の端から、中央乗換口と北乗換口を通って2階の新幹線コンコースへ。ホームへの階段は4か所ずつ
- 北東のひかり広場口、南の端の待合室とトイレ、東側の駅長室
- 3階の広間から改札を通って1〜6番ホームへ下りる階段

#### 博多口の吹き抜け

![エスカレーター](look_hall.png)
![2階の回廊](look_hall_top.png)
![エレベーターの扉](look_lift.png)

`scripts/hakata_atrium.py` が作る。JR博多シティの公式フロアガイドと写真に合わせた。

- 西へ上るほど開く2組のエスカレーター(半ブロックの段)。1階から2階へ
- 2組の間に中央エレベーター。扉は博多口側。水の柱で、1階、2階、屋上に止まる。左から上り、下り、上り、下りの順(北から)
- 上りの水流は体を床より1マス高い所まで持ち上げるので、2階と屋上の扉は3マスの高さにした。2階で降りるときは、扉のほう(西)へ歩き続けながら乗る
- 2階は、半円の吹き抜けを囲む回廊。西は外の2階デッキ、東はカフェの席、北の階段から3階の広間へ
- エレベーターの数(4基)は、写真で確かめた3基と依頼者の記憶から。寸法、2階の高さ、3階への階段は推定。画面の絵は自作の風景

#### 地下鉄の入口と2階デッキ

![広場から見た入口とエスカレーター](look_entrance.png)
![駅ビル側から見た地下鉄の入口](look_entrance_e.png)
![デッキからバスターミナルを見る](look_deck_n.png)

`scripts/hakata_deck.py` と、`subway_plan.py`・`build_subway.py` の博多駅の部分が作る。

- 大屋根の北の端に、入口が2つ並ぶ。左(北)の大きいガラス屋根は2階デッキへ上るエスカレーター、右(南)の低いガラスの囲いは地下鉄へ下りる階段
- 地下鉄の入口は**駅ビルのほう(東)に口が開く**。広場側はガラスでふさがり、駅ビル側へ回って、広場のほうへ下りる。階段の下で折り返し、駅ビルの下の通路で改札階とホームへつながる
- 博多口の1階とデッキの下は、天井が高くて天井の明かりが床まで届かない。エレベーターの扉の上に明かりの帯を付け、頭の上に見えない明かり(light)を並べた(`hakata_atrium.py` の `glow`)
- 2階デッキは駅ビルの正面ぞいに約230m。北は道路をまたいで博多バスターミナル、南はKITTE博多の2階へ入る。両隣の建物の中は、入口の小さな部屋だけ
- 広場へ下りるエスカレーターは、KITTE博多の近くにももう1つある
- 地下鉄は別のデータパックなので、入口に重なる所はランドマーク側が何も置かない

フロアガイドで確かめたのは、デッキが両隣へつながることと、広場から上る所があること。**推定**は、入口とエスカレーターの正確な位置、どちらのガラス屋根が地下鉄か(入口の向きは依頼者の指摘で直した)、デッキの幅と高さ、入口の部屋。フロアガイドにある3階へ直接上るエスカレーターと、北寄りの上り口は省いた。

構内図と違う所、推定した所:

- 構内図は縮尺どおりではないので、長さ、幅、位置、階段や改札機の数は推定。1階の通路の幅は14mから26mに広げた。
- 中2階の通路は、線路までの高さが足りないので1階の高さに作った。
- 博多口の中央を除いて、エスカレーターは普通の階段にし、エレベーターは省いた。改札口のうち、マイング口、阪急百貨店側の専用口、7・8番のりば直通の口も省いた。
- 西の端の2つの改札口は、隣のビルではなく1階の通路につないだ。3階の改札も、構内図では南側だが広間に近い北側に付けた。
- 店の区画は場所だけで、位置と数は推定。店名は入れていない。
- 駅の中の地下鉄の階段は囲いだけで、下りられない。博多口の入口を使う。

改札は飾りだが、ふさぐと中へ入れない並びになっていることを確かめた。

| 資料 | 使ったこと |
|---|---|
| [JR西日本 博多駅の構内図](https://eki.jr-odekake.net/premises?id=0910127) | 各階の通路、改札、階段の並び |
| JR博多シティ フロアガイド [1階](https://www.jrhakatacity.com/floor/floorguide/?area=area1&floor=1f)、[2階](https://www.jrhakatacity.com/floor/floorguide/?area=area1&floor=2f) | 博多口のエスカレーター、エレベーター、吹き抜け、2階デッキの並び |
| Commonsの写真 [1](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_interior_of_the_elevator_passing_through_the_1st_floor_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20240806.jpg)、[2](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_interior_of_the_elevator_passing_through_the_2nd_floor_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20240806.jpg)、[3](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_interior_of_the_elevator_passing_through_the_5th_floor_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20240806.jpg)、[4](https://commons.wikimedia.org/wiki/File:JR_Hakata_City_the_priority_elevator_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20240806_165016.jpg)(Hirho、CC BY-SA 4.0) | エレベーターの扉、箱の造り、2階のカフェ |
| [福岡市地下鉄 博多駅の立体図](https://subway.city.fukuoka.lg.jp/eki/stations/hakata.php) | 博多口のまわりの出口と、改札階、ホームのつながり |
| [JR九州 博多駅の構内図(2024年10月)](https://www.jrkyushu.co.jp/railway/station/1191771_1601.html) | 今の改札の名前、中2階の通路とホームの関係 |

図は見て並びを読み取っただけで、画像はリポジトリにもマップにも入れていない。

26.4.1の画面なしサーバーで街全体を作り直し、駅の内装と駅の周りを5,000か所ずつ調べて、すべて計画と一致した。地下鉄は8区間すべてで停車した。全ホームと各部屋まで、計算上は歩ける。ゲーム画面での見た目はまだ確かめていない。

### 博多駅の周りのビル

![博多口の西側](look_west.png)
![博多口の南側](look_kitte.png)
![筑紫口の北側](look_chikushi_n.png)
![筑紫口の南側](look_chikushi_s.png)

- `scripts/hakata_around.py` が作る。写真で確かめられた20棟だけ、壁の色と窓割りを変えた。輪郭と高さはPLATEAUのまま。
- 窓と柱の間隔は推定。筑紫口の南のビルの、屋上の丸い部屋は位置と大きさも推定。
- 看板、広告、企業名は作っていない。

| 参考にした所 | 写真 | 撮影者 | 利用条件 |
|---|---|---|---|
| 広場の西の、銅色の2棟と赤れんが色のビル | [Fukuoka Center Bldg and Fukuoka Asahi Bldg Hakata-ekimae 2](https://commons.wikimedia.org/wiki/File:Fukuoka_Center_Bldg_and_Fukuoka_Asahi_Bldg_Hakata-ekimae_2-ch%C5%8Dme_Hakata-ku_Fukuka_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 広場の正面。銅色の壁の暗い帯、西の緑と白のビル | [Hakata-ekimae Dōri the view from Hakata Station Hakata-ku ](https://commons.wikimedia.org/wiki/File:Hakata-ekimae_D%C5%8Dri_the_view_from_Hakata_Station_Hakata-ku_Fukuoka_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 北の茶色のビル、バスターミナルの白い壁 | [Hakata Exit Station Square N from the pedestrian deck of K](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_N_from_the_pedestrian_deck_of_Kitte_Hakata_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 茶色のビルの四角い窓、バスターミナルの銀色の壁 | [Kūkō Dōri the NE view from Hakata Station Pedestrian Bridg](https://commons.wikimedia.org/wiki/File:K%C5%ABk%C5%8D_D%C5%8Dri_the_NE_view_from_Hakata_Station_Pedestrian_Bridge_Hakata-eki-ch%C5%AB%C5%8Dgai_and_Hakata-ekimae_1-ch%C5%8Dme_Hakata-ku_Fukuoka_20250624.jpg) | Hirho | CC BY-SA 4.0 |
| 南のガラスのビルと、その隣の銀色のビル | [Kitte Hakata SE from Hakata Station Hakata Exit INT 9-1 Ha](https://commons.wikimedia.org/wiki/File:Kitte_Hakata_SE_from_Hakata_Station_Hakata_Exit_INT_9-1_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230801.jpg) | Hirho | CC BY-SA 4.0 |
| 南西の暗い色のビル | [Hakata Exit Station Square S from Hakata Bus Terminal 2023](https://commons.wikimedia.org/wiki/File:Hakata_Exit_Station_Square_S_from_Hakata_Bus_Terminal_20230725.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口の北側の2棟 | [Chikushi Exit Station Square N from the south end Hakata-e](https://commons.wikimedia.org/wiki/File:Chikushi_Exit_Station_Square_N_from_the_south_end_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口の南側。桃色の壁、黒い低層部、屋上の丸い部屋 | [Chikushi Exit Station Square S from the N end Hakata-eki-c](https://commons.wikimedia.org/wiki/File:Chikushi_Exit_Station_Square_S_from_the_N_end_Hakata-eki-ch%C5%AB%C5%8Dgai_Hakata-ku_Fukuoka_20230811.jpg) | Hirho | CC BY-SA 4.0 |
| 筑紫口の東側。暗いガラスのビルと段々の緑 | [View in front of Chikushi Entrance of Hakata Station 2](https://commons.wikimedia.org/wiki/File:View_in_front_of_Chikushi_Entrance_of_Hakata_Station_2.jpg) | そらみみ | CC BY-SA 4.0 |
| 筑紫口の東側に並ぶ5棟 | [View in front of Chikushi Entrance of Hakata Station (JR)](https://commons.wikimedia.org/wiki/File:View_in_front_of_Chikushi_Entrance_of_Hakata_Station_(JR).JPG) | そらみみ | CC BY-SA 4.0 |

### データのあとに完成した建物

![西日本シティビル](look_bank.png)
![明治公園](look_meiji.png)
![明治公園の大階段と園路](look_meiji_photo.png)
![明治公園の空中の園路](look_meiji_deck.png)

PLATEAUは2024年度のデータなので、西日本シティビル(2026年3月竣工)の場所は空き地、明治公園(2026年8月開園)の場所は前の公園と建物になっていた。`scripts/hakata_new.py` で作り直した。

| 建物 | 資料で確かめたこと | 推定 |
|---|---|---|
| 西日本シティビル | 敷地(公表5,230㎡、データ5,220㎡)、14階建て、高さ59.7m(ゲームでは60ブロック) | 輪郭の丸み、壁の割り付け、軒下の高さ。中は空洞 |
| 明治公園 | 敷地(公表 約3,600㎡、データ3,617㎡)、店舗棟の形と位置、4階建て、園路が芝生を囲むこと | 階の高さ、園路の高さと幅、坂と階段の位置、木 |

園路は公式の写真と全体図に合わせた。東と南は2階の高さ、西は南から上って3階の高さになり、店舗棟へ橋で渡る。高い所から大階段が踊り場をはさんで芝生のわきへ下り(上は幅17m、下は幅4mの三角形で、柵は両側だけ)、踊り場からは芝生の西を回る低い園路が分かれる。南西の角にも階段がある。総延長は公表で226m、ゲームでは約195m。公園は店舗棟の屋上まで歩いて上れる。

| 建物 | 資料 | 使ったこと |
|---|---|---|
| 西日本シティビル | [福岡地所の計画概要(2023年3月)](https://fukuokajisho.com/news/430/) | 敷地面積、階数、9階の切れ込み、角を持ち上げた形 |
| 西日本シティビル | [フクリパの竣工記事(2026年4月)](https://fukuoka-leapup.jp/biz/202604.77460) | 高さ59.7m、竣工日、完成後の外観 |
| 明治公園 | [公園の公式サイト](https://meiji-park.jp/) | 5つの庭、園路の輪、店舗棟の外観 |
| 明治公園 | [福岡市の事業ページにある施設の平面図](https://www.city.fukuoka.lg.jp/jutaku-toshi/park-pfi/shisei/meiji_seibikannriunneijigyou.html) | 店舗棟の形と位置、芝生の位置 |
| 明治公園 | [Impress Watchの記事(2026年5月)](https://www.watch.impress.co.jp/docs/news/2111679.html) | 4階建て、開園日 |

看板とカーペットなど外れやすい物を含む5,000か所を、駅の周りに絞って調べ、すべて計画と一致した。ゲーム画面での見た目はまだ確かめていない。

### 使い方

| コマンド | 内容 |
|---|---|
| `/function fukuoka:landmark/start` | 博多駅と大濠公園を作る。もう一度実行すると同じ形に作り直すので、2か所に加えた変更は消える |
| `/function fukuoka:landmark/resume` | 止まってしまったときに、続きから作る |
| `/function fukuoka:landmark/view/front` | 博多駅の正面へ移動する |
| 同じ `view/` の `around` `chikushi` `meiji` | 博多口の周りのビル、筑紫口、明治公園へ移動 |
| 同じ `view/` の `gate_c` `passage` `shinkansen2` | 中央改札口、中央通路、2階の新幹線コンコース |
| 同じ `view/` の `hall` `gate` `hall3` `platform` `shinkansen` `roof` `hakata` | 吹き抜け、在来線の改札口、3階の広間、在来線ホーム、新幹線ホーム、屋上、上空 |
| 同じ `view/` の `ohori` `ukimido` `path` `jogging` | 公園の上空、浮見堂、南の橋、園路 |

博多口の中央エレベーターは水の柱で、看板に上りか下りかを書いた。1階、2階、屋上で乗り降りできる。下りの底は熱いブロックなので、サバイバルでは傷を受ける。

### 試験の結果(26.4の画面なしサーバー)

| 確かめたこと | 結果 |
|---|---|
| 全コマンドの文法、上限、読み込み範囲、線路の足元、地下鉄との重なり | 問題なし |
| 駅前から在来線4面・新幹線3面・東口まで、北岸から島を通って浮見堂と南岸まで歩けるか | すべて歩ける(計算上) |
| 街 → ランドマーク → 地下鉄の順に作る | ランドマークは約12秒。抜き取りはランドマーク9,130か所、地下鉄2,000か所、街2,323か所すべて一致 |
| 途中で止めて再起動し、`resume` を実行 | 続きから完成した |
| 時間がたっても崩れないか(通常の約33分ぶんを早送り) | 草、花、線路、水のエレベーターなど8,938か所すべて一致 |
| 街がないワールド | 始まらない |
| forceloadの解除 | 0チャンクになった |
| 水のエレベーターが動くか(26.4.1) | 防具立てを乗せ、上りは約6秒で屋上、下りは約9秒で1階に着いた。人が2階で降りられるかは**まだ確かめていない** |

### 今の限界

- 線路は飾りで、電車は走らない。線路は駅の構内で途切れる。
- 新幹線の3つ目のホームと一部の線路は、駅の南側だけにある。北側はデータの建物の幅に収まらない。
- 駅ビルの中は、1階のコンコース、吹き抜け、3階の広間のほかは空洞。改札機は形だけで、いつでも通れる。店は作っていない。
- 地下鉄の博多駅とは駅の中ではつながっていない。博多口の大屋根の下の入口から乗り換える。

### 配布マップ(完成済みのワールド)

コマンドなしで遊べるように、作り終えたワールドを `dist/fukuoka-1block-1m.zip`(41.3MB、展開後は約200MB)にまとめた。`dist/` はgitに入れない。

- `scripts/build_world.py` が画面なしサーバーで新しいワールドを作り、街、地下鉄、作り込みの順に完成させる(26.4.1で137秒)。起動には、MinecraftのEULAへの同意が必要。
- `scripts/pack_world.py` がZIPにする。ワールド名、アイコン、説明ファイルを付け、データパックとプレイヤーの記録は入れない。
- 開始地点は博多駅の正面。クリエイティブ、ピースフル、朝、動物も敵も湧かない設定。コマンドは使える。
- 展開し直したものを、データパックなしの26.4.1サーバーで検査した。抜き取り16,968か所がすべて一致し、地下鉄も乗客(豚)ありで一周できた。
- 依頼者がゲームで開き、問題がないことを確認した。GitHubのReleasesで公開している。

### 駅前の案内板(配布マップだけ)

- 場所は博多駅前の道路、X=4397、Z=768〜793。駅を背にすると正面に見える。開始時の向きも案内板に合わせた。
- 幅26×高さ16ブロック。光る額縁に地図を入れ、表に看板4段と地図9段(24×13=312枚)、裏に看板だけ(96枚)を付けた。
- 看板と駅名は `scripts/draw_board.py` が描き、`docs/board_labels.png` に保存する。看板の影絵のビルは、PLATEAUの実際の高さ。
- 地図は `scripts/update_map.py` が、完成したワールドのブロックを読んで描く。色と明るさの決め方はゲームの地図と同じ(縮尺1、1ドット=2×2ブロック)。駅名、現在地、出典を重ねた完成図が `docs/board.png`。
- 街の外は紙の色で塗る。地図の区切りの位置も、ゲームが作る地図と同じ。
- 地図は固定してあり、手に持って歩いても変わらない。街を変えたら `python3 scripts/update_map.py <ワールド>` で描き直す。ワールドが開いているとき、案内板がないワールドのときは、何も書かずに止まる。
- `scripts/map_colors.json` は、26.4.1のブロックごとの地図の色の一覧。新しいブロックが増えたバージョンでは、足す必要がある。
- ゲーム本体に描かせた地図と8か所で比べ、駅名などを重ねた所を除いてすべて一致した。
- `scripts/build_board.py` が地図を `data/minecraft/maps/` に書き、額縁を置く。データパックには地図の絵を入れられないため、データパックで作った街には案内板はない。

### 観光用の馬とポーション(配布マップだけ)

- 場所は博多駅の北側のロータリー、X=4421〜4444、Z=696〜700。タクシーの待機場の南の端。
- 馬は5頭。鞍つきで、だれでもすぐ乗れる。速さは自然に生まれる馬の最高値(秒速約14ブロック)。
- チェストに俊敏のポーションが27本(8分用14本、速い1分30秒用13本)。
- 開始地点のそばに、場所を示す看板がある。`scripts/build_horses.py` が置く。

## 11. 守ること

- 別の既存サーバーのフォルダには読み書きしない。
- 試すのは新しいクリエイティブのワールドだけ。
- `data/` とワールドは `.gitignore` に入れる。コミットとpushは頼まれたときだけ。
- 企業のロゴと看板は作らない。
- READMEに、プラトーの出典、加工した旨、マイクラ非公式の表示を入れる。`docs/map.html` にも同じ表示を入れてある。利用条件は[PLATEAUのサイトポリシー](https://www.mlit.go.jp/plateau/site-policy/)で確認済み。

## 12. 作り直す手順

外部のライブラリはPillowだけです。元データの入手方法は[README](../README.md)にあります。

```bash
python3 scripts/extract.py
python3 scripts/parse_citygml.py
python3 scripts/analyze.py
python3 scripts/build_map.py
python3 scripts/build_pack.py
python3 scripts/build_city.py
python3 scripts/subway_plan.py
python3 scripts/build_subway.py
python3 scripts/draw_subway.py
python3 scripts/parse_lod2.py
python3 scripts/build_landmark.py
python3 scripts/draw_landmark.py
python3 scripts/look.py docs    # 予想図
python3 scripts/draw_board.py
```
