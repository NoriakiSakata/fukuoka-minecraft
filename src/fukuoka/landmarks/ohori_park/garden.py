"""日本庭園。池と流れの形、門のおよその位置はデータと写真から。石、木、道、滝の位置は創作"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col, dist, edge, put
from fukuoka.landmarks.ohori_park.parts import floor, note
STATUS = [dict(name='日本庭園の建物', level='guess', ids=('683d1b4a',), label=False)]      # 作り込みの地図(render/progress.py)の記録
GATE = (657, 1477)

def garden(G, build, walk):
    box = lambda c: 583 <= c[0] <= 716 and 1474 <= c[1] <= 1592
    ok = lambda c: box(c) and (G(c) in (C.PARK, C.WATER) or c in build or c[0] >= 640 and G(c) == C.LOT)
    A = {(660, 1535)}; st = [(660, 1535)]
    while st:
        c = st.pop()
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n not in A and ok(n): A.add(n); st.append(n)
    water = {c for c in A if G(c) == C.WATER}; land = A-water-build; rim = edge(A)-water; rnd = random.Random(7)
    for x, z in land: V[x, 0, z] = 'grass_block'
    for c in water: col(c, -3, -1, 'water')
    # 外周: 瓦をのせた白い塀。門のまわりは板塀
    g = min(rim-build, key=lambda c: math.dist(c, GATE))
    for x, z in rim-build:
        n = math.dist((x, z), g)
        if n <= 1.5: V[x, 0, z] = 'andesite'
        elif n <= 9: col((x, z), 1, 3, 'spruce_planks')
        else: V[x, 1, z] = 'light_gray_concrete'; V[x, 2, z] = 'white_concrete'; V[x, 3, z] = 'deepslate_tiles'
    post = sorted((c for c in rim-build if 1.5 < math.dist(c, g) <= 3), key=lambda c: c[0]); a, b = post[0], post[-1]
    for c in (a, b): col(c, 1, 6, 'spruce_log')
    n = max(abs(b[0]-a[0]), abs(b[1]-a[1])); [V.__setitem__((round(a[0]+(b[0]-a[0])*i/n), 5, round(a[1]+(b[1]-a[1])*i/n)), 'spruce_log') for i in range(n+1)]
    # 道: 門から池のまわりを一周する。流れをまたぐ所は木の橋
    d = dist(A, water); ring = {c for c in land-rim if 4.5 <= d.get(c, 99) < 7.5 and c[0] > 632}; P = set()
    inner = A-rim-build
    for t in ((636, 1512), (600, 1512), (640, 1555), (690, 1556)):
        for x, z in walk(inner, min(inner, key=lambda c: math.dist(c, g)), min(inner, key=lambda c: math.dist(c, t)), water): P |= {(x+i, z+j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & inner
    for i in (-1, 0, 1):                      # 門の内側と外側を、道につなぐ
        for k in range(-4, 5):
            for c in ((g[0]+i, g[1]+k), (g[0]+k, g[1]+i)):
                if c in inner and math.dist(c, g) < 5: P.add(c)
    P |= ring
    for x, z in P:
        if (x, z) in water:
            V[x, 0, z] = 'spruce_planks'
            if any((x+i, z+j) in water-P for i, j in NB4): V[x, 1, z] = 'spruce_fence'
        else: V[x, 0, z] = 'smooth_sandstone'
    # 岸の石、池の中の石、丸い刈り込み
    bad = P | rim | build
    for c in sorted(land-bad):
        e = d.get(c, 99)
        if e <= 1.5 and rnd.random() < .6: col(c, 1, rnd.choice((1, 1, 1, 2)), rnd.choice(('andesite', 'stone', 'cobblestone', 'mossy_cobblestone')))
        elif e > 2 and rnd.random() < .035:
            for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
                q = (c[0]+i, c[1]+j)
                if q in land-bad and (q[0], 1, q[1]) not in V: V[q[0], 1, q[1]] = rnd.choice(('azalea_leaves[persistent=true]', 'azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]'))
        elif e <= 3 and rnd.random() < .1: V[c[0], 1, c[1]] = 'blue_orchid'
    for x, z in ((664, 1536), (666, 1537), (672, 1540)):
        if (x, z) in water: col((x, z), -3, 1, 'andesite'); V[x+1, 0, z] = 'stone'
    # 滝: 池の南東の岸に積んだ岩から落とす
    f = max((c for c in land-bad if d.get(c, 99) <= 1), key=lambda c: c[0]+c[1]-abs(c[0]-684)); fx, fz = f; Q = {(fx+i, fz+j) for i in range(-2, 5) for j in range(-2, 5)} & land-P-rim-build
    for x, z in Q: col((x, z), 1, max(1, 5-round(math.dist((x, z), (fx+1, fz+1)))), 'andesite' if (x+z) % 3 else 'mossy_cobblestone')
    col(f, 1, 3, 'light_blue_stained_glass')
    lx, lz = min(land-bad-Q, key=lambda c: abs(d.get(c, 99)-3)+math.dist(c, (645, 1522))/9); col((lx, lz), 1, 2, 'andesite_wall'); V[lx, 3, lz] = 'sea_lantern'; V[lx, 4, lz] = 'andesite_slab'      # 石灯籠
    return A, land-bad-Q, P, g
