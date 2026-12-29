"""大濠公園。池、島、浮見堂、園路、木。橋は bridges.py、カフェと売店は shops.py、美術館と能楽堂は halls.py、
日本庭園は garden.py、遊び場は play.py"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col, dist, edge, plant, put
from fukuoka.landmarks.ohori_park import bridges as br, garden, halls, play, shops
from fukuoka.landmarks.ohori_park.parts import connect, disk, floor, grow, note, octagon
from fukuoka.source.analyze import W
from fukuoka.source.geo import to_mc
UKI = (374, 969)                                # 浮見堂の中心(データの足元の中心)
START = (33.58552, 130.37888)                   # ジョギング路の「2000m」の印がある所(写真の撮影位置)。ここから反時計回り

def park(B, g):
    X0, Z0, X1, Z1 = 130, 690, 790, 1600; G = lambda c: g[c[1]*W+c[0]]; box = lambda c: X0 <= c[0] < X1 and Z0 <= c[1] < Z1
    def flood(s, ok):
        seen = {s}; st = [s]
        while st:
            c = st.pop()
            for a, b in NB4:
                n = (c[0]+a, c[1]+b)
                if n not in seen and box(n) and ok(n): seen.add(n); st.append(n)
        return seen
    pond = flood((320, 1100), lambda c: G(c) == C.WATER); pond |= flood((520, 1100), lambda c: G(c) == C.WATER)
    inner = flood((320, 1100), lambda c: G(c) not in (C.ROAD, C.BRIDGE)); assert len(inner) < 420000, len(inner)
    # 浮見堂へ渡る細い出っぱりは、島ではなく橋なので水に戻す
    spit = {c for c in inner if UKI[0]-6 <= c[0] <= 389 and 960 <= c[1] <= 976 and G(c) in (C.PARK, C.LOT) and sum(G((c[0], z)) in (C.PARK, C.LOT) for z in range(955, 982)) <= 9}
    pond |= spit
    build = {c for b in B for c in b['cells'] if box(c)}
    area = {(x, z) for x in range(X0, X1) for z in range(Z0, Z1)}
    road = {c for c in area if G(c) in (C.ROAD, C.BRIDGE)}
    d = dist(road | edge(inner), edge(inner))
    # 園路: 池側から れんが3m、植栽2.5m、ゴムチップ4.5m、アスファルト4.5m(公園の公式の寸法)
    ring = {c for c in road if d.get(c, 99) <= 15}; strip = []
    for c in ring:
        v = d[c]
        if v <= 3: b = 'bricks'
        elif v <= 5.6: b = 'grass_block' if G(c) == C.ROAD else 'bricks'
        elif v <= 9.6: b = 'smooth_sandstone'
        elif v <= 10.7: b = 'dark_prismarine'     # 自転車の道との境の、緑の線
        else: b = 'gray_concrete'
        V[c[0], 0, c[1]] = b
        if b == 'grass_block' and 4 <= v <= 4.9: strip.append(c)
    # 植栽帯は、出入りのために約24mごとに切る
    for c in [c for c in ring if V[c[0], 0, c[1]] == 'grass_block']:
        t = math.atan2(c[1]-1150, c[0]-430)*320 % 24
        if t < 3: V[c[0], 0, c[1]] = 'bricks'
    strip = [c for c in strip if V[c[0], 0, c[1]] == 'grass_block' and 5 < math.atan2(c[1]-1150, c[0]-430)*320 % 24 < 22]
    # 島: 細い所を橋にする
    isl = {c for c in inner if c not in spit and G(c) in (C.PARK, C.LOT) and 270 < c[0] < 500 and 815 < c[1] < 1425}
    land = set()
    core = {c for c in isl if all((c[0]+a, c[1]+b) in isl or (c[0]+a, c[1]+b) not in pond for a in range(-3, 4) for b in range(-3, 4) if a*a+b*b <= 10)}
    for c in core: land |= {(c[0]+a, c[1]+b) for a in range(-4, 5) for b in range(-4, 5) if a*a+b*b <= 17}
    shore = {c for c in isl if min(math.dist(c, p) for p in ((352, 823), (300, 1418))) < 6}
    near_mid = lambda c: 355 < c[0] < 490 or c[1] < 960 or c[1] > 1330
    bridge = {c for c in isl if c not in land and near_mid(c) and c not in shore}
    # 橋は、つながった形で十分長いものだけ。岸の出っぱりは残す
    # 南端は幅が4〜7mあって自動では見つからないので、岸までの細い所を範囲で指定する
    south = {c for c in isl if 1386 <= c[1] <= 1414 and 316 <= c[0] <= 347 and abs(c[0]+c[1]-1732) <= 7}; bridge -= south
    left, bridges = set(bridge), [south]
    while left:
        s = left.pop(); comp = {s}; st = [s]
        while st:
            c = st.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    n = (c[0]+a, c[1]+b)
                    if n in left: left.remove(n); comp.add(n); st.append(n)
        ends = {n for c in comp for a, b in NB4 for n in [(c[0]+a, c[1]+b)] if n in isl and n not in comp}
        groups = 0; el = set(ends)
        while el:
            groups += 1; st = [el.pop()]
            while st:
                c = st.pop()
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        n = (c[0]+a, c[1]+b)
                        if n in el: el.remove(n); st.append(n)
        if groups >= 2 and len(comp) >= 12: bridges.append(comp)
    span = set().union(*bridges)
    wide, made = br.build(bridges, pond)
    br.maizuru({c for c in area if G(c) == C.BRIDGE and 195 < c[0] < 235 and 880 < c[1] < 920}, {c for c in area if G(c) == C.WATER})
    # 島の中の道と、岸の石積み
    ends = {c for b in bridges if min(c[1] for c in b) < 900 or max(c[1] for c in b) > 1380 for c in b}      # 岸につながる2本
    isle = flood((405, 1000), lambda c: c in isl and c not in ends)-span
    for c in inner:
        if G(c) == C.PARK and c not in span and any((c[0]+a, c[1]+b) in pond and (c[0]+a, c[1]+b) not in wide for a, b in NB4): V[c[0], 0, c[1]] = 'stone_bricks'
    path = walk({c for c in isl | wide}, (352, 826), (305, 1412)); trail = set()
    for c in path:
        for n in disk(*c, 2.3):
            if n in isle and n not in build: trail.add(n); V[n[0], 0, n[1]] = 'smooth_sandstone'
    # 浮見堂: 八角形の床と朱色の柱と欄干、緑色の銅の屋根。写真を見て決めた
    ux, uz = UKI
    for c in {c for c in build if 364 <= c[0] <= 382 and 960 <= c[1] <= 978} | spit: col(c, -3, -1, 'water'); col(c, 0, 8, 'air')
    base = octagon(ux, uz, 4); floor(base, 0, 'smooth_stone')
    for x, z in edge(base): V[x, 1, z] = 'mangrove_fence'
    for a, b in ((3, 1), (3, -1), (-3, 1), (-3, -1), (1, 3), (-1, 3), (1, -3), (-1, -3)): col((ux+a, uz+b), 1, 4, 'red_concrete'); V[ux+a, -1, uz+b] = 'stone_bricks'; col((ux+a, uz+b), -3, -2, 'stone_bricks')
    floor(edge(octagon(ux, uz, 3)), 4, 'red_concrete')
    for y, q in enumerate((5, 4, 3, 2, 1, 1), 5): floor(octagon(ux, uz, q) if q > 1 else {(ux, uz)}, y, 'waxed_oxidized_cut_copper')
    V[ux, 4, uz] = 'sea_lantern'; V[ux, 11, uz] = 'lightning_rod[facing=up]'
    tx = min(x for x, z in isle if abs(z-uz) <= 1 and x > ux+4)           # 島の岸
    for x in range(ux+3, tx+1):
        for b in range(-2, 3):
            if abs(b) < 2: V[x, 0, uz+b] = 'smooth_stone'; col((x, uz+b), 1, 3, 'air')
            elif ux+4 < x < tx: V[x, 0, uz+b] = 'smooth_stone'; V[x, 1, uz+b] = 'polished_blackstone_wall' if (x-ux) % 5 == 0 else 'mangrove_fence'
    uki = {(x, z) for x in range(ux-6, tx+6) for z in range(uz-6, uz+7)}
    lx = min((c for c in trail if abs(c[1]-uz) <= 1), default=(tx, uz))[0]
    for x in range(tx, lx+1): put(x, 0, uz-1, x, 0, uz+1, 'smooth_sandstone'); put(x, 1, uz-1, x, 3, uz+1, 'air')
    # 施設。先に置いて、木はそのあとで空いた所に植える
    rnd = random.Random(12); lawn0 = {c for c in area if G(c) == C.PARK and c not in ring and c not in build}; far = dist(lawn0 | road | {c for c in inner if c not in pond}, ring)
    house, deck = shops.boathouse(B, pond); dock = shops.pier(pond, deck); busy = set(house) | dock
    for f in (shops.cafe, shops.terrace, shops.takaratei, shops.kiosk): busy |= f(B)
    busy |= shops.shelters(B, lawn0); lots = {(x, z) for x in range(675, 800) for z in range(1320, 1475) if G((x, z)) == C.LOT}
    hall = halls.museum(B, lots) | halls.noh(B, lawn0)
    halls.teahouse(B)
    # 島の中の小さな建物。データの高さ10mは木を測ったものとみて、低い小屋にする。3マスだけのものは消す
    for b in B:
        if all(385 <= x < 485 and 930 <= z < 1350 for x, z in b['cells']):
            for c in b['cells']: col(c, 1, b['h'], 'air'); V[c[0], 0, c[1]] = 'grass_block'
            if len(b['cells']) > 9:
                for c in b['cells']: V[c[0], 4, c[1]] = 'deepslate_tiles'; col(c, 1, 3, 'spruce_planks' if c in edge(b['cells']) else 'air')
    # 橋、売店、カフェへの出入り口では、植栽帯を切る
    gaps = ((353, 822), (304, 1414), (338, 826), (433, 803), (411, 806), (604, 1070), (494, 1518))
    for c in ring:
        if any(math.dist(c, p) < (14 if p[1] > 1050 else 9) and V[c[0], 0, c[1]] == 'grass_block' for p in gaps): V[c[0], 0, c[1]] = 'bricks'
    strip = [c for c in strip if V[c[0], 0, c[1]] == 'grass_block']
    busy |= play.kujira({c for c in lawn0 if 556 < c[0] < 624 and 838 < c[1] < 940 and far.get(c, 0) > 3}) | play.donguri({c for c in lawn0 if c in inner and c[0] < 290})
    yard, soil, walkway, gate = garden.garden(G, build, walk)
    # 白鳥と手こぎのボート
    nboat = shops.boats({c for c in pond if c in inner}, deck | dock | wide | {(x, z) for x in range(ux-8, tx+4) for z in range(uz-8, uz+9)}, dock, rnd)
    # ジョギング路の100mごとの印。2000mの写真の位置を起点に、反時計回りに1周を20等分する
    mid = {}
    for c in ring:
        if 7 <= d[c] <= 8.5: mid.setdefault(round(math.degrees(math.atan2(1150-c[1], c[0]-430)))%360, []).append(c)
    line = [(sum(c[0] for c in mid[k])/len(mid[k]), sum(c[1] for c in mid[k])/len(mid[k])) for k in sorted(mid)]; st = to_mc(*START)[:2]
    k = min(range(len(line)), key=lambda i: math.dist(line[i], st)); line = line[k:]+line[:k]; run = [0]
    for p, q in zip(line, line[1:]+line[:1]): run.append(run[-1]+math.dist(p, q))
    marks = {}; posts = set(); strip_ = set(strip)
    for m in range(20):
        i = min(range(len(line)), key=lambda i: abs(run[i]/run[-1]*20-m)); p, a, b = line[i], line[i-1], line[(i+1) % len(line)]; u = ((b[0]-a[0]), (b[1]-a[1])); L = math.hypot(*u); marks[(m or 20)*100] = (round(p[0]), round(p[1]))
        for c in ring:
            if 5.6 < d[c] <= 9.6 and abs((c[0]-p[0])*u[0]+(c[1]-p[1])*u[1])/L <= .6 and math.dist(c, p) < 9: V[c[0], 0, c[1]] = 'white_concrete'
        q = min(strip, key=lambda c: math.dist(c, p)); a, b = max(NB4, key=lambda n: n[0]*(p[0]-q[0])+n[1]*(p[1]-q[1]))
        V[q[0], 1, q[1]] = 'smooth_stone'; V[q[0], 2, q[1]] = 'smooth_stone'; note(q[0]+a, 2, q[1]+b, {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[a, b], ['', f'{(m or 20)*100} m']); posts.add(q)
    # 街灯: 植栽帯に約20mごと / ベンチ: 池のふちに約24mごと
    order = lambda c: math.atan2(c[1]-1150, c[0]-430); last = []
    for c in sorted(strip, key=order):
        if all(math.dist(c, p) >= 20 for p in last) and all(math.dist(c, p) > 5 for p in posts): last.append(c)
    for c in last: col(c, 1, 4, 'polished_blackstone_wall'); V[c[0], 5, c[1]] = 'sea_lantern'
    lamps = len(last); seats = []
    for c in sorted((c for c in ring if 1 <= d[c] <= 1.5), key=order):
        a, b = min(((1, 0), (0, 1)), key=lambda t: abs(t[0]*(c[0]-430)+t[1]*(c[1]-1150))); L = [(c[0]+a*i, c[1]+b*i) for i in (-1, 0, 1)]
        if all(q in ring and d[q] < 3 and (q[0], 1, q[1]) not in V and q not in busy for q in L) and all(math.dist(c, p) >= 24 for p in seats):
            seats.append(c); [V.__setitem__((q[0], 1, q[1]), 'dark_oak_slab') for q in L]
    # 中の島の東の岸の灯り。公式サイトの「東側800mに74基」に合わせて、同じ数を等間隔に置く
    east = sorted((c for c in isle if (c[0]+1, c[1]) in pond and c not in wide), key=lambda c: c[1]); east = [max((c for c in east if c[1] == z), key=lambda c: c[0]) for z in sorted({c[1] for c in east})]
    for i in range(74): c = east[i*(len(east)-1)//73]; V[c[0], 0, c[1]] = 'pearlescent_froglight'
    # 木: 位置のデータはないので創作。島は名前にちなんで、北から柳、松、花菖蒲に見立てた花
    zs = sorted(sum(c[1] for c in b)/len(b) for b in bridges); green = {c for c in area if G(c) == C.PARK and (c[0], 0, c[1]) not in V}
    fat = {(c[0]+a, c[1]+b) for c in trail for a in (-1, 0, 1) for b in (-1, 0, 1)}
    bad = build | uki | wide | busy | hall | grow(posts | set(last), 1)-set(strip) | walkway; cut = [z for z in zs if 1000 < z < 1330]; z1 = cut[0]; z2 = cut[-1]
    n = [plant([c for c in isle & green if c not in fat], 8, lambda c: ('willow' if (c[0]+c[1]) % 5 < 2 else 'pine') if c[1] < z1 else 'pine' if c[1] < z2 or (c[0]+c[1]) % 3 == 0 else 'cherry', rnd, 0, bad)]
    n.append(plant([c for c in strip if (c[0], 1, c[1]) not in V and all(math.dist(c, p) > 3 for p in posts | set(last))], 12, lambda c: 'willow' if c[0] > 520 and c[1] < 1200 and (c[0]+c[1]) % 2 else 'cherry' if (c[0]//60+c[1]//60) % 3 == 0 else 'broad', rnd, 0, bad))
    soil = {c for c in soil if V[c[0], 0, c[1]] == 'grass_block'}; n.append(plant(soil, 7, lambda c: 'broad' if c[0] > 690 or c[1] > 1572 else 'pine', rnd, 0, bad))
    wood = [c for c in green if c in inner and c[0] < 290 and 1150 < c[1] < 1245]; n.append(plant(wood, 6, lambda c: 'pine' if c[0] % 3 == 0 else 'broad', rnd, 0, bad))      # 野鳥の森
    lawn = [c for c in green if c not in isl and c not in yard and c not in wood and (c in inner or far.get(c, 99) <= 45) and min(c[0]-X0, c[1]-Z0) > 4]
    n.append(plant(lawn, 13, lambda c: 'pine' if (c[0]*7+c[1]*3) % 4 == 0 else 'broad', rnd, 0, bad))
    for c in isle & green:
        if c[1] > z2 and (c[0], 1, c[1]) not in V and rnd.random() < .3: V[c[0], 1, c[1]] = rnd.choice(('allium', 'blue_orchid', 'cornflower'))
    for c in strip:
        if (c[0], 1, c[1]) not in V and V[c[0], 0, c[1]] == 'grass_block': V[c[0], 1, c[1]] = 'azalea_leaves[persistent=true]' if rnd.random() < .6 else 'fern'
    connect()
    # 上がふさがった草は、ゲームの中で土に変わる。はじめから土にしておく
    clear_ = ('air', 'light', 'leaves', 'fern', 'allium', 'orchid', 'cornflower', 'fence', 'wall', 'sign', 'glass', 'bars', 'chain')
    for (x, y, z), b in list(V.items()):
        if y == 1 and V.get((x, 0, z), 'grass_block' if G((x, z)) == C.PARK else '') == 'grass_block' and not b.split('[')[0].endswith(clear_) and 'type=top' not in b: V[x, 0, z] = 'dirt'
    for x in range(300, 330):                 # さつき橋の南のたもとから園路へ
        for z in range(1404, 1430):
            if abs(x+z-1732) <= 3 and V.get((x, 0, z), 'grass_block') in ('grass_block', 'stone_bricks') and (x, z) not in wide and G((x, z)) in (C.PARK, C.ROAD): V[x, 0, z] = 'bricks'; col((x, z), 1, 3, 'air')
    print('公園', dict(池=len(pond), 園路=len(ring), 橋=made, 木=n, 街灯=lamps, 島の道=len(path), ベンチ=len(seats), ボート=nboat, 一周=round(run[-1]), 印=marks, 門=gate))
    return dict(ohori=(430, 120, 1560, 180, 32), ukimido=(392, 3, 985, 130, 0), boathouse=(398, 2, 836, -130, 0), cafe=(596, 2, 1078, -130, 0), museum=(736, 2, 1462, 180, -5), garden=(gate[0], 2, gate[1]+4, 180, 0), kujira=(588, 3, 930, 180, 0), path=(max(path, key=lambda c: c[1])[0], 2, 1405, 180, 0), jogging=(max(ring)[0]-8, 2, 1250, 180, 0))
def walk(cells, a, b, slow=()):
    """cellsの中の道順。なるべく岸から離れて歩く。slowは避けたいが、通ってもよい所"""
    import heapq
    a, b = (min(cells, key=lambda c: math.dist(c, p)) for p in (a, b)); e = dist(cells, edge(cells)); q = [(0, a)]; d = {a: 0}; pr = {}
    while q:
        v, c = heapq.heappop(q)
        if c == b: break
        if v > d[c]: continue
        for i, j in NB4:
            n = (c[0]+i, c[1]+j)
            w = v+1+6/(1+e.get(n, 0))+8*(n in slow)
            if n in cells and w < d.get(n, 1e9): d[n] = w; pr[n] = c; heapq.heappush(q, (d[n], n))
    out = [b]
    while out[-1] != a: out.append(pr[out[-1]])
    return out[::-1]
