"""大濠公園。池、島をつなぐ橋、浮見堂、園路、木"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col, dist, edge, plant, put
from fukuoka.source.analyze import W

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
        elif v <= 10.2: b = 'terracotta'
        else: b = 'gray_concrete'
        V[c[0], 0, c[1]] = b
        if b == 'grass_block' and 4 <= v <= 4.9: strip.append(c)
    # 植栽帯は、出入りのために約24mごとに切る
    for c in [c for c in ring if V[c[0], 0, c[1]] == 'grass_block']:
        t = math.atan2(c[1]-1150, c[0]-430)*320 % 24
        if t < 3: V[c[0], 0, c[1]] = 'bricks'
    strip = [c for c in strip if V[c[0], 0, c[1]] == 'grass_block' and 5 < math.atan2(c[1]-1150, c[0]-430)*320 % 24 < 22]
    # 島: 細い所を橋にする
    isl = {c for c in inner if G(c) in (C.PARK, C.LOT) and 270 < c[0] < 500 and 815 < c[1] < 1425}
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
    wide = {(c[0]+a, c[1]+b) for c in span for a in (-1, 0, 1) for b in (-1, 0, 1)} & (pond | span)
    for c in wide:
        col(c, -3, -1, 'water'); V[c[0], 0, c[1]] = 'smooth_stone' if c in span else 'stone_bricks'
    for c in wide:
        if any((c[0]+a, c[1]+b) in pond and (c[0]+a, c[1]+b) not in wide for a, b in NB4): V[c[0], 1, c[1]] = 'stone_brick_wall'
    # 島の中の道と、岸の石積み
    ends = {c for b in bridges if min(c[1] for c in b) < 900 or max(c[1] for c in b) > 1380 for c in b}      # 岸につながる2本
    isle = flood((405, 1000), lambda c: c in isl and c not in ends)-span
    for c in inner:
        if G(c) == C.PARK and c not in span and any((c[0]+a, c[1]+b) in pond and (c[0]+a, c[1]+b) not in wide for a, b in NB4): V[c[0], 0, c[1]] = 'stone_bricks'
    path = walk({c for c in isl | wide}, (352, 826), (305, 1412)); trail = set()
    for c in path:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (c[0]+a, c[1]+b)
                if n in isle and n not in build: trail.add(n); V[n[0], 0, n[1]] = 'packed_mud'
    # 浮見堂: データの足元(X366〜378, Z966〜972)に、朱色の柱と屋根
    ux, uz = 371, 969
    old = {c for c in build if 364 <= c[0] <= 380 and 962 <= c[1] <= 976}
    for c in old: col(c, 1, 8, 'air')
    put(ux-4, -3, uz-4, ux+4, -1, uz+4, 'water'); put(ux-4, 0, uz-4, ux+4, 0, uz+4, 'smooth_stone')
    for a in (-4, 0, 4):
        for b in (-4, 0, 4):
            if a or b: put(ux+a, -3, uz+b, ux+a, -1, uz+b, 'stone_bricks')
    for a in range(-4, 5):
        for b in range(-4, 5):
            if max(abs(a), abs(b)) == 4: V[ux+a, 1, uz+b] = 'air'
            if max(abs(a), abs(b)) == 3: V[ux+a, 1, uz+b] = 'mangrove_fence'
    for a in (-3, 3):
        for b in (-3, 3): put(ux+a, 1, uz+b, ux+a, 3, uz+b, 'red_concrete')
    put(ux-3, 4, uz-3, ux+3, 4, uz+3, 'red_concrete'); put(ux-2, 4, uz-2, ux+2, 4, uz+2, 'air'); V[ux, 4, uz] = 'sea_lantern'
    for i, r in enumerate((4, 3, 2, 1)): put(ux-r, 5+i, uz-r, ux+r, 5+i, uz+r, 'deepslate_tiles')
    V[ux, 9, uz] = 'gold_block'
    tx = min(x for x, z in isle if abs(z-uz) <= 1 and x > ux+4)           # 島の岸
    for x in range(ux+3, tx+1):
        for b in (-1, 0, 1):
            if x > ux+4 and (x, uz+b) in pond: put(x, -3, uz+b, x, -1, uz+b, 'water')
            V[x, 0, uz+b] = 'smooth_stone'; V[x, 1, uz+b] = 'mangrove_fence' if b and x > ux+3 and x < tx else 'air'
    uki = {(x, z) for x in range(ux-6, tx+6) for z in range(uz-6, uz+7)}
    lx = min((c for c in trail if abs(c[1]-uz) <= 1), default=(tx, uz))[0]
    for x in range(tx, lx+1): put(x, 0, uz-1, x, 0, uz+1, 'packed_mud'); put(x, 1, uz-1, x, 3, uz+1, 'air')
    # 木: 位置のデータはないので創作。島は名前にちなんで、北から柳、松、花菖蒲に見立てた花
    rnd = random.Random(12); zs = sorted(sum(c[1] for c in b)/len(b) for b in bridges); green = {c for c in area if G(c) == C.PARK and (c[0], 0, c[1]) not in V}
    fat = {(c[0]+a, c[1]+b) for c in trail for a in (-1, 0, 1) for b in (-1, 0, 1)}
    bad = build | uki | wide; cut = [z for z in zs if 1000 < z < 1330]; z1 = cut[0]; z2 = cut[-1]
    n = [plant([c for c in isle & green if c not in fat], 8, lambda c: 'willow' if c[1] < z1 else 'pine' if c[1] < z2 else 'cherry', rnd, 0, bad)]
    n.append(plant(strip, 12, lambda c: 'cherry' if (c[0]//60+c[1]//60) % 3 == 0 else 'broad', rnd, 0, bad))
    far = dist((green | ring | road), ring); lawn = [c for c in green if c not in isl and (c in inner or far.get(c, 99) <= 45) and min(c[0]-X0, c[1]-Z0) > 4]
    n.append(plant(lawn, 13, lambda c: 'pine' if (c[0]*7+c[1]*3) % 4 == 0 else 'broad', rnd, 0, bad))
    for c in isle & green:
        if c[1] > z2 and (c[0], 1, c[1]) not in V and rnd.random() < .3: V[c[0], 1, c[1]] = rnd.choice(('allium', 'blue_orchid', 'cornflower'))
    for c in strip:
        if (c[0], 1, c[1]) not in V and V[c[0], 0, c[1]] == 'grass_block': V[c[0], 1, c[1]] = 'azalea_leaves[persistent=true]' if rnd.random() < .6 else 'fern'
    # 街灯: 園路の外側に約20mごと
    lamps = 0; last = []
    for c in sorted((c for c in ring if 10.2 < d[c] <= 11.2), key=lambda c: math.atan2(c[1]-1150, c[0]-430)):
        if all(math.dist(c, p) >= 20 for p in last): last.append(c); col(c, 1, 3, 'andesite_wall'); V[c[0], 4, c[1]] = 'sea_lantern'; lamps += 1
    print('公園', dict(池=len(pond), 園路=len(ring), 橋=[(len(b), round(min(c[1] for c in b)), round(max(c[1] for c in b))) for b in sorted(bridges, key=lambda b: min(c[1] for c in b))], 木=n, 街灯=lamps, 島の道=len(path)))
    return dict(ohori=(430, 120, 1560, 180, 32), ukimido=(392, 3, 985, 130, 0), path=(max(path, key=lambda c: c[1])[0], 2, 1405, 180, 0), jogging=(max(ring)[0]-8, 2, 1250, 180, 0))
def walk(cells, a, b):
    """cellsの中の道順。なるべく岸から離れて歩く"""
    import heapq
    a, b = (min(cells, key=lambda c: math.dist(c, p)) for p in (a, b)); e = dist(cells, edge(cells)); q = [(0, a)]; d = {a: 0}; pr = {}
    while q:
        v, c = heapq.heappop(q)
        if c == b: break
        if v > d[c]: continue
        for i, j in NB4:
            n = (c[0]+i, c[1]+j)
            if n in cells and v+1+6/(1+e[n]) < d.get(n, 1e9): d[n] = v+1+6/(1+e[n]); pr[n] = c; heapq.heappush(q, (d[n], n))
    out = [b]
    while out[-1] != a: out.append(pr[out[-1]])
    return out[::-1]
