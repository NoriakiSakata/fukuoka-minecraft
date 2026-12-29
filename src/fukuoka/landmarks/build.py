"""ランドマーク(博多駅、KITTE博多、大濠公園)のデータパックを作る。使い方: python3 main.py build landmark
先に source/lod2.py と city/build.py を実行しておく。出来上がりは dist/datapacks/fukuoka_landmark.zip。全域が完成したワールドで使う。"""
import json
from concurrent.futures import ProcessPoolExecutor
from fukuoka.paths import D
from fukuoka.city import build as C
from fukuoka.landmarks.common import NBT, V
from fukuoka.landmarks.hakata_station import build as hakata_station
from fukuoka.landmarks.kitte_hakata import build as kitte_hakata
from fukuoka.landmarks.ohori_park import build as ohori_park
from fukuoka.world.datapack import write
PARTS = {'kitte': kitte_hakata.kitte, 'park': ohori_park.park, 'station': hakata_station.station}      # 新しい場所を足すときは、ここに加える

def part(name):
    g, _ = C.ground_raster(); B = C.load_buildings(g); w = PARTS[name](B, g); return V, NBT, w
def main():
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(part, PARTS))     # 場所どうしは離れているので別々に作る
    view = {}
    kitte, station = (R[list(PARTS).index(n)][0] for n in ('kitte', 'station'))
    for p in kitte.keys() & station.keys(): del kitte[p]      # 駅前の広場と2階デッキに重なる所は、駅にゆずる
    for v, n, w in R: assert not V.keys() & v.keys(); V.update(v); NBT.update(n); view |= w
    for k in [k for k in NBT if not V.get(k, '').startswith('oak_wall_sign')]: del NBT[k]
    X = {f'view/{k}': [f'tp @s {x} {y} {z} {r} {p}'] for k, (x, y, z, r, p) in view.items()}
    info = write(V, NBT, 'landmark', 'land', '博多駅と大濠公園', '福岡市 博多駅と大濠公園 (非公式 / PLATEAU 福岡市2024年度を加工)', X, '博多駅と大濠公園が完成しました。/function fukuoka:landmark/view/front や view/ohori で見に行けます', tall=True)
    json.dump(dict(blocks=[[*k, v] for k, v in V.items()], view=view), open(f'{D}/landmark_expect.json', 'w')); print(info)
if __name__ == '__main__': main()
