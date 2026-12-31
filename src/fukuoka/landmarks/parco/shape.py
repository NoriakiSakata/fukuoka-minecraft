"""福岡パルコの形。輪郭と高さはPLATEAU(本館と増築部は bdf0d9e4、新館は 59cefc1e)。
uは本館の西の壁から東へ、vは北の壁から南へ測った距離(m)。新館は通りの向かいなので、uがマイナスになる"""
import json, math
from fukuoka.paths import D
from fukuoka.streets.common import area
MAIN, NEW = 'bdf0d9e4', '59cefc1e'
O, DU, DV = (2478.6, 612.6), (.9524, -.3048), (.3048, .9524)
WID, SPLIT, LEN = 42.2, 67.7, 95.2            # 本館の幅、本館と増築部(西鉄福岡駅ビル)の境、南の端
NEW_E, NEW_W, NEW_S = -10.6, -43.5, 47        # 新館の東、西、南の壁
FLOORS = (-5, 0, 4, 8, 12, 16, 20, 24, 28)    # 本館の床。地下1階から8階。屋上は32
ROOF, ANNEX, TOP = 32, 28, 29                 # 屋上の高さ: 本館、増築部、新館
NEW_FLOORS = (-10, -5, 0, 5, 11, 16, 20, 24)  # 新館の床。地下2階から6階。4階と6階が、本館の5階と7階と同じ高さ
BRIDGE = (11.6, 18.2)                         # 空中通路の南北の範囲

def uv(c):
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DU[0]+b*DU[1], a*DV[0]+b*DV[1]
def at(u, v): return math.floor(O[0]+u*DU[0]+v*DV[0]), math.floor(O[1]+u*DU[1]+v*DV[1])
def split(B):
    """(本館と増築部のマス, 新館のマス, 建物データで空中通路になっているマス)"""
    by = {b['id'][5:13]: b['cells'] for b in B}; m = {c for c in by[MAIN] if uv(c)[0] > -.6}
    return m, set(by[NEW]), by[MAIN]-m
def tops(cells, i, low):
    """屋上から出ている塔や機械室。[(マス, 高さ)]"""
    S = next(b for b in json.load(open(f'{D}/lod2_landmarks.json')) if b['id'][5:13] == i)['s']; H = {}
    for k, r in S:
        h = max(p[2] for p in r[0])
        if k == 'RoofSurface' and h > low:
            for c in area([p[:2] for p in r[0]]) & cells: H[c] = round(h)
    return H
