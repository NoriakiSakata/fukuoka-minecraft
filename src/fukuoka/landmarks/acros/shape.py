"""アクロス福岡の形。段の高さと輪郭は、PLATEAUのLOD2(屋根の面)から読む。
uは北西の角から北の壁に沿って東へ、vは南へ測った距離(m)。階段状の庭の段は、どれもuの向きに延びる"""
import json, math
from fukuoka.landmarks.common import NB4
from fukuoka.paths import D
from fukuoka.streets.common import area
ID, WING = '02d292a5', '975ebbad'             # 本体と、西の歩道に立つコンクリートの箱
O, DU, DV = (2804.6, 538.2), (.9623, -.2720), (.2720, .9623)
LEVEL = {4.5: 5, 10.9: 11, 14.8: 15, 18.4: 19, 22.7: 23, 27.1: 27, 31.4: 31, 35.3: 35, 39.3: 39, 43.3: 43, 47.2: 47, 52.0: 51, 54.6: 55, 60.9: 61, 61.8: 62}      # 屋根の面の高さ → 床の高さ
STEPS = (0, 5, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51)      # 庭の段
GATE = ((2873, 603), (2884, 600), (2897, 618), (2876, 624))      # 公園側の入口の、石張りの塊

def uv(c):
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DU[0]+b*DU[1], a*DV[0]+b*DV[1]
def at(u, v):
    """uvのある所のマス"""
    return math.floor(O[0]+u*DU[0]+v*DV[0]), math.floor(O[1]+u*DU[1]+v*DV[1])
def load(cells):
    """({マス: 床の高さ}, 吹き抜けのガラスの筒のマス, 入口の塊のマス)"""
    S = next(b for b in json.load(open(f'{D}/lod2_landmarks.json')) if b['id'][5:13] == ID)['s']; H = {}; tube = set()
    for k, r in S:
        if k != 'RoofSurface': continue
        top = max(p[2] for p in r[0]); ps = area([p[:2] for p in r[0]]) & cells
        if abs(top-51.0) < .3: tube |= ps
        elif round(top, 1) in LEVEL or min(abs(top-t) for t in LEVEL) < .12:
            h = LEVEL[min(LEVEL, key=lambda t: abs(t-top))]
            for c in ps: H[c] = max(h, H.get(c, 0))
    gate = area(GATE) & cells
    for c in tube | gate: H.pop(c, None)
    todo = cells-tube-gate-H.keys()           # 面のすき間は、隣の高さに合わせる
    while todo:
        new = {c: min(q) for c in todo if (q := [H[n] for a, b in NB4 if (n := (c[0]+a, c[1]+b)) in H])}
        if not new: tube |= {c for c in todo if any((c[0]+a, c[1]+b) in tube for a, b in NB4)}; gate |= todo-tube; break      # 筒か入口に囲まれたすき間
        H |= new; todo -= new.keys()
    return H, tube, gate
