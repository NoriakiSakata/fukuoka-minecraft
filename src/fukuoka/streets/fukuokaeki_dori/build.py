"""福岡パルコの周りの道路。本館と新館のあいだの福岡駅通り、北の明治通り(X2516より西)、新館の西の通り。
道の真ん中の線、車道の幅、横断歩道は国土地理院の空中写真から(ずれは1〜2m)。福岡駅通りの歩道の色、車止め、点字ブロックは写真から。
西の通りの歩道、信号機と照明の位置、街路樹の間隔、車は推定。通りの上の空中通路の下は、landmarks/parco が受け持つ"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, car
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.source.analyze import W
from fukuoka.streets.common import lamp, stroke
from fukuoka.streets.shiyakusho_dori.build import span
from fukuoka.streets.signals import signal
WHITE, CURB, GUIDE = 'white_concrete', 'smooth_stone', 'yellow_terracotta'
# 名前: (真ん中の線, 車道の幅の半分, 歩道の色と帯)
ROADS = dict(meiji=([(2380, 621.5), (2404, 616), (2450, 607.3), (2500, 593.3), (2516, 589.5)], 7, ('white_terracotta', 'andesite')),
    eki=([(2472, 606), (2473.5, 611.5), (2503, 704), (2508, 720)], 2.6, ('polished_granite', 'terracotta')),
    nishi=([(2427, 610), (2430.5, 621), (2445, 674)], 2.8, ('polished_andesite', 'smooth_stone')))
CROSS = (('meiji', 2405.5), ('eki', 613), ('nishi', 623), ('eki', 700))    # 横断歩道
SIGNALS = ((2402, 625, (0, -1), (1, 0), True), (2409, 606, (0, 1), (-1, 0), True))
def paving(c):
    """福岡駅通りの、点cの路面。空中通路の下でも同じ模様にする"""
    d, o, s = span((c[0]+.5, c[1]+.5), ROADS['eki'][0], 0)
    if d <= 2.6: return 'gray_concrete'
    if d <= 3.6: return CURB
    return ROADS['eki'][2][1 if round(s) % 4 == 0 else 0]

def fukuokaeki_dori(B, g):
    built = {c for b in B for c in b['cells']}; taken = {(p[0], p[2]) for p in V}; rnd = random.Random(1936); near = {}
    for z in range(575, 722):
        for x in range(2380, 2520):
            if g[z*W+x] != C.ROAD or (x, z) in built or (x, z) in taken: continue
            r = {n: s for n, (q, h, _) in ROADS.items() if (s := span((x+.5, z+.5), q, h))[0] < (17 if n == 'meiji' else 9)}
            if r: n = min(r, key=lambda n: r[n][0]-ROADS[n][1]); near[x, z] = n, r
    lane = {c for c, (n, r) in near.items() if any(s[0] <= ROADS[m][1] for m, s in r.items())}; walk = near.keys()-lane; depth, todo = {c: 0 for c in lane}, list(lane)
    for c in todo:
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n in walk and n not in depth: depth[n] = depth[c]+1; todo.append(n)
    for c in lane: V[c[0], 0, c[1]] = 'gray_concrete'
    for c in walk:
        n, r = near[c]; a, b = ROADS[n][2]; d = depth.get(c, 9); s = round(r[n][2])
        V[c[0], 0, c[1]] = CURB if d == 1 else GUIDE if d == 3 and n != 'nishi' and all(depth.get((c[0]+i, c[1]+j), 0) > 1 for i, j in NB4) else b if s % (4 if n == 'eki' else 6) == 0 else a
    zebra = set()
    for n, k in CROSS:
        i = 0 if n == 'meiji' else 1; q = ROADS[n][0]; a, b = next((a, b) for a, b in zip(q, q[1:]) if min(a[i], b[i]) <= k <= max(a[i], b[i])); t = (k-a[i])/(b[i]-a[i]); x, z = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; w = math.atan2(b[1]-a[1], b[0]-a[0])
        u = lambda c: (c[0]+.5-x)*math.cos(w)+(c[1]+.5-z)*math.sin(w); v = lambda c: (c[1]+.5-z)*math.cos(w)-(c[0]+.5-x)*math.sin(w); half = ROADS[n][1]+(2 if n == 'meiji' else 1)
        cs = {c for c in lane if abs(u(c)) <= 1.9 and abs(v(c)) <= half}; zebra |= cs
        for c in cs:
            if c[1 if n == 'meiji' else 0] % 2 == 0: V[c[0], 0, c[1]] = WHITE
        for c in walk:
            if depth.get(c, 9) <= 2 and abs(u(c)) <= 1.9 and abs(v(c)) < half+3: V[c[0], 0, c[1]] = GUIDE
    plain = lane-{(x+i, z+j) for x, z in zebra for i in range(-2, 3) for j in range(-2, 3)}; m = ROADS['meiji'][0]
    mouth = {c for c in lane if len([1 for n, s in near[c][1].items() if s[0] < ROADS[n][1]+2]) > 1}
    for o in (-3.5, 0, 3.5):                                               # 明治通りの車線
        for c in stroke([(x, z+o) for x, z in m], None if o == 0 else (5, 5)) & (plain-mouth): V[c[0], 0, c[1]] = WHITE
    free = lambda c: c in walk and (c[0], 1, c[1]) not in V and V[c[0], 0, c[1]] != GUIDE
    spot = lambda x, z: min(filter(free, sorted(walk)), key=lambda c: math.dist(c, (x, z)))
    for x, z, arm, sd, go in SIGNALS: signal(*spot(x, z), arm, sd, go)
    posts = trees = cars = 0
    for c in sorted(walk):                                                 # 福岡駅通りの丸い頭の車止め、ところどころの照明
        n, r = near[c]; s = round(r[n][2])
        if n == 'eki' and depth.get(c) == 1 and s % 3 == 0 and free(c) and not any((c[0]+i, c[1]+j) in zebra for i in range(-3, 4) for j in range(-3, 4)) and not any((c[0]+a, 1, c[1]+b) in V for a, b in NB4): V[c[0], 1, c[1]] = 'granite_wall'; posts += 1
    for x, z, dx, dz in ((2479, 640, 1, 0), (2496, 662, -1, 0), (2494, 688, 1, 0)):
        c = spot(x, z)
        for y in range(1, 6): V[c[0], y, c[1]] = 'dark_oak_fence[east=false,north=false,south=false,west=false]'
        V[c[0], 6, c[1]] = 'sea_lantern'
    for x, dz in ((2392, 1), (2440, 1), (2488, 1), (2416, -1), (2462, -1)):
        i = next(i for i in range(len(m)-1) if m[i][0] <= x <= m[i+1][0]); zc = m[i][1]+(m[i+1][1]-m[i][1])*(x-m[i][0])/(m[i+1][0]-m[i][0]); c = spot(x, zc-8.5*dz)
        if all((c[0], y, c[1]) not in V for y in range(1, 10)): lamp(*c, 0, dz)
    for x in (2398, 2422, 2434, 2464, 2476, 2494):                         # 北の歩道の街路樹
        i = next(i for i in range(len(m)-1) if m[i][0] <= x <= m[i+1][0]); zc = m[i][1]+(m[i+1][1]-m[i][1])*(x-m[i][0])/(m[i+1][0]-m[i][0]); c = spot(x, zc-9.5)
        if all((c[0]+a, c[1]+b) not in built and (c[0]+a, 5, c[1]+b) not in V for a in (-2, 0, 2) for b in (-2, 0, 2)): street_tree(*c, 8, 3, 'oak_leaves', rnd, built); V[c[0], 0, c[1]] = 'rooted_dirt'; trees += 1
    for x, o in ((2388, -5.4), (2418, 1), (2426, 4.4), (2440, -2), (2452, 4.4), (2460, 1), (2484, -5.4), (2490, 1)):
        i = next(i for i in range(len(m)-1) if m[i][0] <= x <= m[i+1][0]); zc = m[i][1]+(m[i+1][1]-m[i][1])*(x+2-m[i][0])/(m[i+1][0]-m[i][0]); z = math.floor(zc+o); cs = [(x+k, z+j) for k in range(4) for j in (0, 1)]
        if all(c in plain and (c[0], 1, c[1]) not in V for c in cs): car(V, x, z, rnd.choice(('white_concrete', 'black_concrete', 'light_gray_concrete', 'yellow_concrete')), True); cars += 1
    print('福岡駅通りのまわり 車道', len(lane), '歩道', len(walk), '車止め', posts, '街路樹', trees, '車', cars)
    return dict(fukuokaeki=(2473, 1, 603, -17, -5))
