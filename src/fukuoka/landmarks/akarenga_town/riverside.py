"""西鉄イン福岡の形と、交差点の角から川までの広場。
低い2階建てが北と西をかこみ、その奥に高い棟が立つ形は空中写真、暗い帯と窓、1階の駐車場は写真から。
高い棟と低い部分の境目の位置、低い部分の高さ(約10m)、駐車場の奥行き、木と花の数と位置、川ぞいの柵は推定。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.akarenga.parts import linked
from fukuoka.landmarks.common import NB4, V, car, edge
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.source.analyze import W
BAND, WALL, GLASS, LAMP, SEAM = 'gray_concrete', 'smooth_quartz', 'gray_stained_glass', 'ochre_froglight', 'white_terracotta'
TOP, PARK = 10, 24                            # 低い部分の高さと、駐車場の南北の長さ

def hotel(S, h, fl, st, t, rnd, skin):
    c, s = math.cos(t), math.sin(t)
    if s < 0: c, s = -c, -s
    run = {p: p[0]*c+p[1]*s for p in S}; n0 = min(run.values()); run = {p: a-n0 for p, a in run.items()}      # 北の端からの距離
    x0, x1 = {}, {}
    for x, z in S: x0[z] = min(x, x0.get(z, x)); x1[z] = max(x, x1.get(z, x))
    low = {p for p in S if run[p] < 8 or p[0]-x0[p[1]] < 6}; tower = S-low; rim = edge(S) & low; lot = {p for p in low if run[p] < PARK}
    skin(tower, h, fl, st, t, rnd, False); r0 = min(run[p] for p in tower)
    for x, z in edge(tower):                                        # 北は窓のない壁
        a = run[x, z]-r0
        for y in range(TOP+1, h+1):
            if a < 1.5: V[x, y, z] = WALL if y % 4 else 'white_concrete'
    core = tower
    for _ in range(3): core = core-edge(core)
    for x, z in core:
        for y in range(h+1, h+5): V[x, y, z] = 'white_concrete'
    for x, z in low:
        for y in range(TOP+2, h+2): V[x, y, z] = 'air'
        for y in range(1, 5): V[x, y, z] = 'air' if (x, z) in lot else WALL
        for y in range(5, TOP): V[x, y, z] = BAND
        V[x, TOP, z] = 'smooth_stone'; V[x, TOP+1, z] = 'air'
        if (x, z) in lot: V[x, 0, z] = 'white_concrete' if z % 3 == 0 and (x, z) not in rim else 'light_gray_concrete'; V[x, 5, z] = LAMP if x % 4 == 0 and z % 3 == 1 else BAND
    for x, z in rim:
        q = z if (x-1, z) not in S or (x+1, z) not in S else x; river = x == x1[z] and run[x, z] > 2; V[x, TOP+1, z] = BAND
        for y in (6, 7, 8): V[x, y, z] = WALL if q % 9 < 3 else GLASS
        if (x, z) not in lot: b = lambda y: GLASS if 30 < run[x, z] < 34 and y < 4 else WALL
        else: b = lambda y: WALL if river or q % 6 == 0 else 'air'
        for y in range(1, 5): V[x, y, z] = b(y)
    colors, used = ('red_concrete', 'white_concrete', 'black_concrete', 'light_gray_concrete'), 0      # とまっている車
    for z in range(min(p[1] for p in lot), max(p[1] for p in lot)):
        if z % 3 != 1: continue
        for x in range(x0.get(z, 0)+1, x0.get(z, 0)+4):
            cs = [(x+i, z+a) for i in range(4) for a in (0, 1)]
            if all(p in lot and p not in rim for p in cs):
                if used % 4 != 2: car(V, x, z, colors[used % 4], True)
                used += 1; break
    print('ホテル 高い棟', len(tower), '低い部分', len(low), '駐車の枠', used)

def corner(B, g):
    """交差点の南東の角。道路ぎわの花、木立、川ぞいの柵"""
    house = {c for b in B for c in b['cells'] if 2820 < c[0] < 2890 and 350 < c[1] < 450}; kind = lambda x, z: g[z*W+x]; rnd = random.Random(554)
    land = {(x, z) for x in range(2829, 2866) for z in range(359, 389) if kind(x, z) == C.LOT and (x, z) not in house}
    west = {z: min(x for x, k in land if k == z) for z in {z for x, z in land}}
    for x, z in land: V[x, 0, z] = SEAM if round(x*.89-z*.45) % 5 == 0 else 'smooth_sandstone'
    for x, z in land:
        if any((x, z+k) in house for k in (1, 2, 3)): V[x, 0, z] = 'smooth_stone'                 # 駐車場への出入り
    bank = {(x, z) for x, z in land if any(kind(x+a, z+b) == C.WATER for a in (-1, 0, 1) for b in (-1, 0, 1))}
    for p in bank: V[p[0], 0, p[1]] = 'smooth_stone'; V[p[0], 1, p[1]] = linked('iron_bars', p, bank)
    bed = {(x, z) for x, z in land-bank if 369 <= z <= 379 and x-west[z] < 2}                       # 道路ぎわの草花
    for x, z in bed: V[x, 0, z] = 'grass_block'; V[x, 1, z] = rnd.choice(('dandelion', 'dandelion', 'short_grass', 'orange_tulip', 'short_grass'))
    trees = ((2843, 366, 7), (2839, 371, 8), (2847, 372, 8), (2844, 378, 9), (2851, 379, 8))
    for x, z, h in trees:
        for a in range(-2, 3):
            for b in range(-2, 3):
                p = x+a, z+b
                if p in land-bank-bed and math.hypot(a, b) < 2.3: V[p[0], 0, p[1]] = 'grass_block'; V[p[0], 1, p[1]] = 'azalea_leaves[persistent=true]' if rnd.random() < .6 else 'short_grass'
    for x, z, h in trees: V.pop((x, 1, z), None); street_tree(x, z, h, 3, 'oak_leaves', rnd, house); V[x, 0, z] = 'grass_block'
    for x, z in ((2838, 365), (2839, 365), (2840, 365)):
        if (x, 1, z) not in V: V[x, 1, z] = 'smooth_quartz_slab[type=bottom]'                       # ベンチ
    print('角の広場', len(land), '柵', len(bank), '花', len(bed))
