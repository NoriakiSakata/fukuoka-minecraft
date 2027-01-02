"""ランドマーク(博多駅、KITTE博多、大濠公園、ワンビル、キャナルシティ、赤煉瓦文化館、アクロス福岡、福岡パルコ、新天町)のデータパックを作る。使い方: python3 main.py build landmark
先に source/lod2.py と city/build.py を実行しておく。出来上がりは dist/datapacks/fukuoka_landmark.zip。全域が完成したワールドで使う。"""
import json
from concurrent.futures import ProcessPoolExecutor
from fukuoka.paths import D
from fukuoka.city import build as C
from fukuoka.landmarks.common import ENT, NBT, V
from fukuoka.landmarks.acros import build as acros
from fukuoka.landmarks.akarenga import build as akarenga
from fukuoka.landmarks.akarenga_town import build as akarenga_town
from fukuoka.landmarks.canal_city import build as canal_city
from fukuoka.landmarks.city_hall_town import build as city_hall_town
from fukuoka.landmarks.hakata_station import build as hakata_station
from fukuoka.landmarks.kitte_hakata import build as kitte_hakata
from fukuoka.landmarks.ohori_park import build as ohori_park
from fukuoka.landmarks.one_fukuoka_bldg import build as one_fukuoka_bldg
from fukuoka.landmarks.parco import build as parco
from fukuoka.landmarks.parco_town import build as parco_town
from fukuoka.landmarks.shintencho import build as shintencho
from fukuoka.world.datapack import write
PARTS = {'kitte': kitte_hakata.kitte, 'park': ohori_park.park, 'station': hakata_station.station, 'one': one_fukuoka_bldg.one_fukuoka, 'canal': canal_city.canal, 'akarenga': akarenga.akarenga, 'town': akarenga_town.town, 'acros': acros.acros, 'cityhall': city_hall_town.city_hall_town, 'parco': parco.parco, 'parcotown': parco_town.parco_town, 'shintencho': shintencho.shintencho}      # 新しい場所を足すときは、ここに加える

def part(name):
    V.clear(); NBT.clear(); ENT.clear()                    # 同じプロセスで続けて作ることがある
    g, _ = C.ground_raster(); B = C.load_buildings(g); w = PARTS[name](B, g); return V, NBT, w, ENT
def main():
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(part, PARTS))     # 場所どうしは離れているので別々に作る
    view = {}
    kitte, station = (R[list(PARTS).index(n)][0] for n in ('kitte', 'station'))
    for p in kitte.keys() & station.keys(): del kitte[p]      # 駅前の広場と2階デッキに重なる所は、駅にゆずる
    for v, n, w, e in R: assert not V.keys() & v.keys(); V.update(v); NBT.update(n); ENT.update(e); view |= w
    for k in [k for k in NBT if not (V.get(k, '').startswith('oak_wall_sign') or '_shelf[' in V.get(k, ''))]: del NBT[k]
    X = {f'view/{k}': [f'tp @s {x} {y} {z} {r} {p}'] for k, (x, y, z, r, p) in view.items()}
    info = write(V, NBT, 'landmark', 'land', '博多駅と大濠公園とワンビルとキャナルシティと赤煉瓦文化館とアクロス福岡と福岡パルコと新天町と福岡市役所の周り', '福岡市 博多駅と大濠公園とワンビルとキャナルシティと赤煉瓦文化館とアクロス福岡と福岡パルコと新天町 (非公式 / PLATEAU 福岡市2024年度を加工)', X, '博多駅と大濠公園とワンビルとキャナルシティと赤煉瓦文化館とアクロス福岡と福岡パルコと新天町と福岡市役所の周りが完成しました。/function fukuoka:landmark/view/front や view/ohori や view/one や view/canal や view/akarenga や view/acros や view/parco や view/shintencho や view/city_hall で見に行けます', tall=True, entities=ENT)
    json.dump(dict(blocks=[[*k, v] for k, v in V.items()], view=view, entities=[[*k, c[1].split()[1]] for k, c in ENT.items()]), open(f'{D}/landmark_expect.json', 'w')); print(info)
if __name__ == '__main__': main()
