"""アクロス福岡と天神中央公園を囲む道路。市役所通り、明治通り(X2672より東、西大橋の手前まで)、エル通り、福博であい通り、ふれあい通り、川の東の県道、因幡町通りの東の細い道。
道の真ん中の線、車道の幅、横断歩道の場所は、国土地理院の空中写真から読んだ(ずれは1〜2m)。歩道の色、点字ブロック、エル通りの車止めは写真から。
車線の数の一部、信号機と照明の位置、街路樹の間隔、車は推定。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, car, fence
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.source.analyze import W
from fukuoka.streets.common import bus, lamp, stroke
from fukuoka.streets.signals import signal
WHITE, CURB, GUIDE = 'white_concrete', 'smooth_stone', 'yellow_terracotta'
# 名前: (真ん中の線, 車道の幅の半分, 真ん中からの車線の線の距離, 歩道の色と帯)
ROADS = dict(
    meiji=([(2664, 551.2), (2763, 526), (2861, 501), (2888, 494), (2945, 480), (2960, 475.5), (2975, 470), (3003, 454)], 8, (-4.8, 0, 3.2), ('polished_granite', 'smooth_sandstone')),
    hall=([(2777, 524), (2782, 538), (2796, 579), (2811, 623), (2817, 642), (2820, 651), (2835, 706), (2851, 766), (2856, 785), (2865, 828), (2870, 852)], 6.3, (-3.2, 0, 3.2), ('polished_andesite', 'smooth_stone')),
    eru=([(2676, 830), (2717, 820), (2736, 815), (2854, 783), (2876, 777), (2920, 764.5), (2932, 762), (2941, 763.5), (2952, 770), (2990, 804)], 5.4, (0,), ('white_terracotta', 'terracotta')),
    deai=([(2703, 673), (2766, 656), (2817, 642)], 4, (0,), ('white_terracotta', 'andesite')),
    fureai=([(2690, 682), (2694, 696), (2710.5, 757), (2724, 806), (2727, 818)], 5, (0,), ('polished_andesite', 'smooth_stone')),
    river=([(2961, 478), (2966, 492), (3002, 586), (3014, 617), (3028, 652), (3036, 671), (3043, 690), (3052, 709), (3066, 731)], 4.3, (0,), ('polished_andesite', 'white_terracotta')),
    back=([(2734, 535), (2737, 552), (2765, 652)], 2.6, (), ('polished_andesite', 'smooth_stone')))
# 横断歩道: (道, その場所のXかZ)。東西の道はX、南北の道はZ
CROSS = (('meiji', 2763), ('meiji', 2861), ('meiji', 2888), ('meiji', 2945), ('meiji', 2973), ('hall', 537), ('hall', 633), ('hall', 652), ('hall', 773), ('hall', 793), ('eru', 2843), ('eru', 2866), ('eru', 2737), ('deai', 2804), ('deai', 2758),
         ('fureai', 757), ('fureai', 805), ('river', 488), ('river', 612), ('back', 548))
EW = ('meiji', 'eru', 'deai')                                              # 東西に走る道
DIAGONAL = (((2847, 776), (2863, 792)), ((2862, 775), (2848, 793)))        # 市役所の南東の交差点は、斜めにも渡れる
# 信号機: (場所, 腕の向き, 歩行者用を付ける側, 青か)
SIGNALS = ((2794, 511, (0, 1), (1, 0), True), (2768, 536, (0, -1), (-1, 0), True), (2772, 516, (1, 0), (0, -1), False), (2791, 542, (-1, 0), (0, 1), False),
           (2806, 629, (1, 0), (0, -1), True), (2829, 656, (-1, 0), (0, 1), True), (2801, 653, (0, -1), (-1, 0), False),
           (2843, 769, (1, 0), (0, -1), True), (2865, 798, (-1, 0), (0, 1), True), (2869, 771, (0, 1), (1, 0), False), (2840, 794, (0, -1), (-1, 0), False),
           (2949, 470, (0, 1), (1, 0), True), (2940, 491, (0, -1), (-1, 0), True), (2894, 483, (0, 1), (1, 0), True), (2856, 512, (0, -1), (-1, 0), True))
MEIJI_BRIDGE = lambda x, z: 2898 <= x <= 2940 and 462 <= z <= 504          # 明治通りが薬院新川を渡る所。水の上も受け持つ

def span(p, q, d):
    """点から折れ線への(距離, 右左の符号の付いたずれ, 始まりからの長さ)"""
    best = None; s = 0
    for a, b in zip(q, q[1:]):
        l = math.dist(a, b); t = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/l/l)); c = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; r = math.dist(p, c)
        if best is None or r < best[0]: best = r, ((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))/l, s+l*t
        s += l
    return best
def scope(x, z, g):
    k = g[z*W+x]
    if k == C.BRIDGE: return MEIJI_BRIDGE(x, z)
    if k != C.ROAD: return False
    if x < 2703 and z < 700: return x >= 2672 and z < 575 or x < 2703 and z > 690      # 西は、ワンビルの周りの道路(streets/tenjin)が受け持つ
    if z > 700 and x < 2684 or z > 850: return False                       # 渡辺通りと国体道路
    return x < 3068 and z < 740 or x < 2990
def shiyakusho_dori(B, g):
    built = {c: b['h'] for b in B for c in b['cells'] if 2640 < c[0] < 3100 and 430 < c[1] < 890}; rnd = random.Random(1988); taken = {(p[0], p[2]) for p in V}
    near = {}
    for z in range(440, 852):
        for x in range(2660, 3070):
            if not scope(x, z, g) or (x, z) in built or (x, z) in taken: continue
            r = {n: s for n, (q, h, *_) in ROADS.items() if (s := span((x+.5, z+.5), q, h))[0] < 26}
            if r: n = min(r, key=lambda n: r[n][0]-ROADS[n][1]); near[x, z] = n, r
    lane = {c for c, (n, r) in near.items() if any(s[0] <= ROADS[m][1] for m, s in r.items())}; walk = near.keys()-lane
    # 交差点の角を丸くする
    for c in list(walk):
        if len([1 for m, s in near[c][1].items() if s[0] < ROADS[m][1]+2.4 and m != 'back']) > 1: lane.add(c); walk.discard(c)
    for c in lane: V[c[0], 0, c[1]] = 'gray_concrete'
    depth, todo = {c: 0 for c in lane}, list(lane)                         # 車道からの距離
    for c in todo:
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n in walk and n not in depth: depth[n] = depth[c]+1; todo.append(n)
    for c in walk:
        n, r = near[c]; a, b = ROADS[n][3]; d = depth.get(c, 9); s = round(r[n][2])
        if d > 7: V[c[0], 0, c[1]] = 'gray_concrete'; continue            # 歩道の奥へ入る細い道
        V[c[0], 0, c[1]] = CURB if d == 1 else (b if (c[0]*3+c[1]*5) % 7 < 3 else a) if n == 'eru' else b if s % 8 == 0 else a
        if d == 4 and n in ('hall', 'eru', 'meiji') and all(depth.get((c[0]+i, c[1]+j), 0) > 1 for i, j in NB4): V[c[0], 0, c[1]] = GUIDE      # 歩道に続く点字ブロック
    zebra = set()
    def paint(cs, b): 
        for c in cs: V[c[0], 0, c[1]] = b
    def mid(n, k):
        """道の真ん中の線の、XかZがkの点"""
        i = 0 if n in EW else 1; q = ROADS[n][0]; a, b = next((a, b) for a, b in zip(q, q[1:]) if min(a[i], b[i]) <= k <= max(a[i], b[i])); t = (k-a[i])/(b[i]-a[i]); return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t), math.atan2(b[1]-a[1], b[0]-a[0])
    stops = {}
    for n, k in CROSS:
        (x, z), t = mid(n, k); h = ROADS[n][1]+2.5; u = lambda c: (c[0]+.5-x)*math.cos(t)+(c[1]+.5-z)*math.sin(t); v = lambda c: (c[1]+.5-z)*math.cos(t)-(c[0]+.5-x)*math.sin(t)
        box = [c for c in lane if abs(c[0]-x) < 20 and abs(c[1]-z) < 20 and abs(v(c)) <= h]; cs = {c for c in box if abs(u(c)) <= 2.1}; zebra |= cs
        paint({c for c in cs if c[1 if n in EW else 0] % 2 == 0}, WHITE); stops[n, k] = box, u, v
        paint({c for c in walk if depth.get(c, 9) <= 2 and abs(u(c)) <= 2.1 and abs(v(c)) < h+3 and abs(c[0]-x) < 20 and abs(c[1]-z) < 20}, GUIDE)
    for a, b in DIAGONAL:
        line = {(x+i, z+j) for x, z in stroke([a, b]) for i in range(-2, 3) for j in (0,)} & lane-zebra; zebra |= line; paint({c for c in line if c[1] % 2 == 0}, WHITE)
    # 車線。交差点の中と横断歩道のまわりには引かない
    inside = {c for c in lane if sum(s[0] < ROADS[m][1]+4 for m, s in near[c][1].items()) > 1}
    plain = lane-zebra-inside-{(x+i, z+j) for x, z in zebra for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)}
    for n, (q, h, offs, _) in ROADS.items():
        for o in offs:
            side = [(a[0]-(b[1]-a[1])/math.dist(a, b)*o, a[1]+(b[0]-a[0])/math.dist(a, b)*o) for a, b in zip(q, q[1:]+[(2*q[-1][0]-q[-2][0], 2*q[-1][1]-q[-2][1])])]
            paint(stroke(side, None if o == 0 else (5, 5)) & plain, WHITE)
    for (n, k), (box, u, v) in stops.items():                              # 停止線。左側通行なので、近づく車のいる側だけ
        for s in (-1, 1): paint({c for c in box if 4 <= u(c)*s < 5 and v(c)*s > .6 and c not in inside and c not in zebra and near[c][0] == n}, WHITE)
    free = lambda c: c in walk and (c[0], 1, c[1]) not in V and V[c[0], 0, c[1]] != GUIDE
    def spot(x, z): return min(filter(free, walk), key=lambda c: (math.dist(c, (x, z)), c))
    for x, z, arm, side, go in SIGNALS: signal(*spot(x, z), arm, side, go)
    # 川を渡る所の欄干
    water = lambda x, z: g[z*W+x] == C.WATER; rail = {c for c in walk if MEIJI_BRIDGE(*c) and any(water(c[0]+a, c[1]+b) for a in (-1, 0, 1) for b in (-1, 0, 1))}
    for x, z in rail: V[x, 1, z] = CURB if x % 6 < 1 else fence('iron_bars', {d for d, (a, b) in dict(east=(1, 0), north=(0, -1), south=(0, 1), west=(-1, 0)).items() if (x+a, z+b) in rail})
    # 照明と街路樹と、エル通りの車止め
    n_lamp = n_tree = 0
    for name in ROADS:
        q, h, *_ = ROADS[name]; L = sum(math.dist(a, b) for a, b in zip(q, q[1:])); row = {}
        for c in walk:
            if near[c][0] == name and depth.get(c, 9) == 2: s = near[c][1][name]; row.setdefault((s[1] > 0, round(s[2])), c)
        for (right, s), (x, z) in sorted(row.items()):
            quiet = free((x, z)) and not any((x+i, z+j) in zebra for i in range(-5, 6) for j in range(-5, 6)) and not any((x+i, 5, z+j) in V for i in range(-3, 4) for j in range(-3, 4))
            if name == 'eru' and s % 3 == 0 and x > 2855 and free((x, z)): V[x, 1, z] = 'dark_oak_fence[east=false,north=false,south=false,west=false]'; continue
            if not quiet or name == 'back': continue
            if s % 32 == (0 if right else 16):
                a, b = min(NB4, key=lambda d: depth.get((x+d[0]*2, z+d[1]*2), 9)+(0 if (x+d[0]*2, z+d[1]*2) in depth else 9)); lamp(x, z, a, b); n_lamp += 1
            elif s % 10 == 5 and name in ('meiji', 'hall', 'fureai') and not MEIJI_BRIDGE(x, z) and all((x+i, z+j) not in built for i in (-3, 0, 3) for j in (-3, 0, 3)): street_tree(x, z, 7+rnd.randrange(2), 2, 'oak_leaves' if name != 'hall' else 'azalea_leaves', rnd, built); V[x, 0, z] = 'rooted_dirt'; n_tree += 1
    # 車とバス
    colors = ('white_concrete', 'black_concrete', 'light_gray_concrete', 'white_concrete', 'blue_concrete', 'red_concrete'); n_car = 0
    for name, o, gap in (('meiji', -6.3, 37), ('meiji', -2.4, 53), ('meiji', 1.6, 41), ('meiji', 5.6, 59), ('hall', -4.8, 43), ('hall', 1.6, 47), ('hall', 4.8, 61), ('eru', -2.6, 45), ('eru', 2.6, 39), ('deai', 2, 40), ('river', -2, 57), ('river', 2, 44), ('fureai', 2.4, 50)):
        q = ROADS[name][0]; s = 0
        for a, b in zip(q, q[1:]):
            l = math.dist(a, b)
            for i in range(int(l)):
                if (int(s)+i) % gap != gap//2: continue
                x, z = math.floor(a[0]+(b[0]-a[0])*i/l-(b[1]-a[1])/l*o), math.floor(a[1]+(b[1]-a[1])*i/l+(b[0]-a[0])/l*o); ew = name in EW
                cs = [(x+(k if ew else m), z+(m if ew else k)) for k in range(4) for m in (0, 1)]
                if all(c in plain and (c[0], 1, c[1]) not in V for c in cs): car(V, x, z, rnd.choice(colors), ew); n_car += 1
            s += l
    for x, z in ((2821, 668), (2837, 735)):                                # 市役所の前のバス停に止まるバス
        if all((x+a, z+i) in lane-zebra and (x+a, 1, z+i) not in V for a in range(3) for i in range(10)): bus(x, z, 'red_concrete')
    print('市役所通りのまわり 車道', len(lane), '歩道', len(walk), '照明', n_lamp, '街路樹', n_tree, '車', n_car)
    return dict(shiyakusho=(2842, 40, 640, 170, 30))
