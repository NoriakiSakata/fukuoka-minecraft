"""福岡市のパンフレット(令和2年)の1階と2階の平面図から起こした間取り。図の画像そのものは入れていない。
座標は、平面図を4倍に拡大したときの点(px, py)。縮尺は敷地面積(597.85m2)から求め、PLATEAUの敷地(道路の縁)と隣の建物に合う所に置いた。
塔の中心はPLATEAUと1m以内で合う。PLATEAUの建物の輪郭は東と南が約2m小さいので、平面図を優先した。
地下の平面図は公開されていないので、1階と同じ壁の並びと推定した。"""
import math
from fukuoka.landmarks.common import NB4, edge
from fukuoka.streets.common import area
O = (2806.6, 382.1); _n = math.hypot(7.3, 20); DX, DZ = 7.3/_n, 20/_n      # 北西の角と、西の壁が延びる向き(南へ)
PPM, X0, Y0 = 53.5, 46, 315                                            # 1mあたりの点の数と、Oにあたる点
DOME, R = (2818, 384), 3                                             # 八角の塔の中心のマスと、中心から面まで
TURRET = {(x, z) for x in (2807, 2808, 2809) for z in (380, 381, 382)}

def at(px, py):
    """平面図の点 → マイクラの座標(小数)"""
    v, u = (px-X0)/PPM, (py-Y0)/PPM; return O[0]+u*DX+v*DZ, O[1]+u*DZ-v*DX
def back(c):
    """マスの真ん中 → 平面図の点"""
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return (a*DZ-b*DX)*PPM+X0, (a*DX+b*DZ)*PPM+Y0
def cells(*p): return area([at(*q) for q in p])
def octagon(r):
    o = set()
    for x in range(DOME[0]-5, DOME[0]+6):
        for z in range(DOME[1]-5, DOME[1]+6):
            a, b = x-DOME[0], z-DOME[1]; u, v = abs(a*DX+b*DZ), abs(a*DZ-b*DX)
            if max(u, v, (u+v)*.7071) <= r: o.add((x, z))
    return o
arc = lambda x, y, r, a, b, n=8: [(x+r*math.cos(math.radians(a+(b-a)*i/n)), y+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]

TOWER = octagon(R)
S1 = cells((100, 380), (100, 690), (200, 690), (200, 1020), (195, 1560), (915, 1560), (915, 1530), (972, 1530), (972, 1072), (920, 1072), (920, 1030), (865, 1030),
           *arc(755, 838, 110, 0, -90), (600, 728), (600, 505), *arc(465, 490, 85, 10, -80), (215, 312), (150, 300)) | TOWER | TURRET      # 1階の外形
ROOMS = {'cafe': cells((128, 390), (128, 600), (190, 662), (428, 662), (428, 585), (520, 505), (515, 470), (470, 430), (205, 335)), 'talk': octagon(R-.85),
         'hall': cells((240, 692), (428, 692), (428, 770), (500, 835), (568, 835), (568, 1020), (240, 1020)), 'genkan': cells((596, 835), (660, 835), (720, 780), (760, 765), (800, 790), (832, 840), (832, 1030), (596, 1030)),
         'back': cells((232, 1060), (382, 1060), (382, 1195), (232, 1195)), 'manager': cells((225, 1230), (382, 1230), (382, 1530), (225, 1530)),
         'office': cells((415, 1058), (885, 1058), (885, 1105), (937, 1105), (937, 1495), (880, 1495), (880, 1530), (415, 1530))}

def label(S):
    """{マス: 部屋の名前か 'wall'}。外周は必ず壁。部屋は壁が1マスの厚さになるまで広げ、部屋どうしは直接つながらないようにする"""
    rim = edge(S); L = dict.fromkeys(S, 'wall'); near = lambda c: {L.get((c[0]+a, c[1]+b), 'wall') for a, b in NB4}-{'wall'}
    order = ('talk', 'cafe', 'hall', 'genkan', 'back', 'manager', 'office')
    for n in order:
        for c in sorted((ROOMS[n] & S)-rim):
            if L[c] == 'wall' and not near(c)-{n} and (n == 'talk' or c not in TOWER): L[c] = n
    for _ in range(2):
        for n in order:
            for c in sorted(S-rim):
                if L[c] == 'wall' and near(c) == {n}: L[c] = n
    return L
L1 = label(S1)
_top = {c for c, k in L1.items() if k in ('cafe', 'talk', 'hall', 'genkan', 'office')}
S2 = {c for c in S1 if L1[c] not in ('back', 'manager') and any((c[0]+a, c[1]+b) in _top for a in (-1, 0, 1) for b in (-1, 0, 1))} | TURRET      # 南西の平屋を除いた2階の外形
L2 = {c: L1[c] for c in S2}
MID = (DOME[0]+.5, DOME[1]+.5)
def opening(L, p, a, b):
    """点pのあたりで、部屋aとbをつなぐ壁のマス"""
    q = at(*p); near = lambda c: math.dist((c[0]+.5, c[1]+.5), q); best = None
    for s in [c for c, k in L.items() if k == a and near(c) < 3]:
        for d, e in NB4:
            path = []
            for i in range(1, 5):
                c = (s[0]+d*i, s[1]+e*i); k = L.get(c)
                if k == 'wall': path.append(c); continue
                if k == b and path:
                    m = (len(path)*.6+sum(map(near, path))/len(path), path)
                    if best is None or m < best: best = m
                break
    assert best, (p, a, b); return best[1]
def outward(S, c):
    """外周のマスから外へ向かう向き。角では2つある"""
    return [d for d in NB4 if (c[0]+d[0], c[1]+d[1]) not in S]
def rim_at(S, p, tower=False):
    """点pにいちばん近い外周のマスと、外へ向かう向き。towerのときは、塔の中心から見た(西東, 北南)の向きをpにする"""
    q = (MID[0]+(p[1]*DX+p[0]*DZ)*R, MID[1]+(p[1]*DZ-p[0]*DX)*R) if tower else at(*p); best = None
    for c in edge(S):
        for d in outward(S, c):
            side = (c[0]+d[1], c[1]+d[0]), (c[0]-d[1], c[1]-d[0]); m = math.dist((c[0]+.5+d[0]*.3, c[1]+.5+d[1]*.3), q)+.8*sum(e not in S for e in side)
            if best is None or (m, c, d) < best: best = m, c, d
    return best[1], best[2]
