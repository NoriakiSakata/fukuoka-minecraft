"""作り込みに使う建物のLOD2(屋根と壁の面)を取り出す。data/lod2_landmarks.json に書き出す。使い方: python3 main.py build source"""
import glob, json
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from fukuoka.paths import D
from fukuoka.source.citygml import G, loc, rings
from fukuoka.source.geo import to_mc
BOX = [(4380, 480, 4730, 1110), (140, 680, 780, 1620), (2790, 500, 2960, 650), (2430, 590, 2550, 700)]      # 博多駅、大濠公園、アクロス福岡、福岡パルコ

def one(path):
    out = []
    for _, e in ET.iterparse(path, events=('end',)):
        if loc(e) != 'Building': continue
        base = next((min(p[2] for r in rings(c) for p in r[0]) for c in e if loc(c) == 'lod1Solid'), None)
        S = [[loc(x), r] for x in e.iter() if loc(x) in ('RoofSurface', 'WallSurface', 'OuterFloorSurface', 'OuterCeilingSurface', 'ClosureSurface') for r in rings(x)]
        if S:
            c = to_mc(*S[0][1][0][0][:2])
            if any(a <= c[0] < d and b <= c[1] < f for a, b, d, f in BOX):
                out.append(dict(id=e.get(G+'id'), z0=base, s=[[k, [[[round(v, 2) for v in (*to_mc(p[0], p[1]), p[2]-base)] for p in q] for q in r]] for k, r in S]))
        e.clear()
    return out
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: R = [b for o in ex.map(one, glob.glob(f'{D}/extracted/citygml/udx/bldg/*.gml')) for b in o]
    json.dump(R, open(f'{D}/lod2_landmarks.json', 'w')); print(len(R), sum(len(b['s']) for b in R))
