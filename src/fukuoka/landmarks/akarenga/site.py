"""赤煉瓦文化館の敷地。北、西、南の空堀(ドライエリア)、煉瓦の塀、柵、門、便所と、西の参道の石の鳥居。
並びは福岡市の平面図、見た目は写真から。塀の高さ、門の細かい形、植木の数は推定。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.akarenga.parts import BASE, CUT, RED, STONE, bars, col, flap, linked, neg, post, slab, stairs, step
from fukuoka.landmarks.akarenga.plan import S1, at, back, cells, edge
from fukuoka.landmarks.common import NB4, V, fence
from fukuoka.source.analyze import W
SITE = cells((33, 40), (678, 262), (980, 572), (980, 1975), (25, 1975))
SHED = cells((100, 1768), (392, 1768), (392, 1975), (100, 1975))
PAVE = 'polished_granite'                       # 赤みのある歩道

def line(*p):
    """折れ線の通るマス。辺でつながる並びにする"""
    o = []
    for a, b in zip(p, p[1:]):
        a, b = at(*a), at(*b); n = math.ceil(math.dist(a, b)*8)
        for i in range(n+1):
            c = (math.floor(a[0]+(b[0]-a[0])*i/n), math.floor(a[1]+(b[1]-a[1])*i/n))
            if o and c != o[-1] and c[0] != o[-1][0] and c[1] != o[-1][1]: o.append((c[0], o[-1][1]))
            if not o or c != o[-1]: o.append(c)
    return list(dict.fromkeys(o))
def build(g, other, door):
    lot = {(x, z) for x in range(2790, 2842) for z in range(370, 414) if g[z*W+x] == C.LOT and (x, z) not in other}; keep = {(p[0], p[2]) for p in V if p[1] >= 1}
    # 道路の向かい側(東)は、akarenga_town/riverside.py が受け持つ
    own = SITE-S1-other; paved = {c for c in lot if c not in SITE and 2803 <= c[0] <= 2836 and c[1] < 407 and not (c[0] > 2828 and c[1] < 389) and back(c)[0] > -30}
    for c in paved-S1: V.setdefault((c[0], 0, c[1]), PAVE)
    for c in own: V.setdefault((c[0], 0, c[1]), 'polished_andesite')
    rail = [c for c in line((190, 240), (218, 162), (362, 212), (498, 257), (650, 310), (790, 452), (932, 596), (932, 755)) if c not in S1]
    wall = [c for c in line((100, 672), (38, 690), (38, 1968), (100, 1968)) if c not in S1 | other]
    steps = {(p[0], p[2]) for p in V if p[1] == 1 and p[0] > door[0] and abs(p[2]-door[1]) <= 2}
    # --- 空堀。地下の窓の前だけ地面を2m下げる
    north = cells((218, 162), (650, 310), (932, 596), (932, 790), (860, 830), (700, 800), (300, 600), (150, 262)); west = cells((38, 690), (230, 690), (230, 1050), (38, 1050)); south = cells((395, 1540), (900, 1540), (900, 1632), (395, 1632))
    pit = ((north | west) & own-set(rail)-set(wall)-steps) | {c for c in south & own if c not in wall}
    for c in pit: col(c, -1, 0, 'air'); V[c[0], -2, c[1]] = 'smooth_stone'
    for x, z in {step(c, d) for c in pit for d in NB4}-pit-S1: V[x, -1, z] = BASE; V.setdefault((x, 0, z), BASE)
    ramp = sorted((c for c in south & pit), key=lambda c: back(c)[0]); w = ramp[0]; run = [w]                # 南の空堀へ下りる石段。西の端から東へ
    while len(run) < 3:
        n = [q for q in ((run[-1][0]+1, run[-1][1]), (run[-1][0], run[-1][1]-1)) if q in pit]; run.append(n[0])
    for c in [c for c in pit & south if c[0] == run[0][0]]: V[c[0], 0, c[1]] = stairs(BASE, (-1, 0)); V[c[0], -1, c[1]] = BASE
    for c in [c for c in pit & south if c[0] == run[0][0]+1]: V[c[0], -1, c[1]] = stairs(BASE, (-1, 0))
    dock = min((c for c in edge(S1) if any(step(c, d) in pit & south for d in NB4) and c[0] > run[0][0]+1), key=lambda c: c[0]); col(dock, -1, 0, 'air')      # 地下の入口
    inner = next((step(dock, d) for d in NB4 if step(dock, d) in S1-edge(S1)), step(dock, (0, -1))); col(inner, -1, 0, 'air')
    way = next(n for n, d in dict(east=(1, 0), west=(-1, 0), north=(0, -1), south=(0, 1)).items() if step(dock, d) == inner)
    for y, h in ((-1, 'lower'), (0, 'upper')): V[inner[0], y, inner[1]] = f'spruce_door[facing={way},half={h},hinge=left,open=false]'      # 地下の扉
    lip = {(c[0]+a, c[1]+b) for c in pit & south for a in (-1, 0, 1) for b in (-1, 0, 1)}-pit-S1-other
    for c in lip:
        if c[0] > run[0][0]: V[c[0], 1, c[1]] = linked('waxed_oxidized_copper_bars', c, lip)
    # --- 北の柵。石の台、煉瓦の柱、唐草の代わりの銅の柵
    posts = [min(rail, key=lambda c: math.dist((c[0]+.5, c[1]+.5), at(*p))) for p in ((218, 162), (362, 212), (498, 257), (650, 310), (790, 452), (932, 596), (932, 755))]; on = set(rail)
    for c in rail:
        V[c[0], -1, c[1]] = V[c[0], 0, c[1]] = V[c[0], 1, c[1]] = BASE
        if c in posts: col(c, 2, 2, RED); V[c[0], 3, c[1]] = slab(STONE)
        else: V[c[0], 2, c[1]] = linked('waxed_oxidized_copper_bars', c, on)
    # --- 西の高い煉瓦塀と、塀ぎわの渡り廊下の屋根
    for c in wall: V[c[0], 0, c[1]] = V[c[0], 1, c[1]] = BASE; col(c, 2, 4, RED); V[c[0], 5, c[1]] = slab(STONE)
    walk = {c for c in cells((38, 1185), (175, 1185), (175, 1768), (38, 1768)) & own if c not in wall}
    for c in walk:
        V[c[0], 4, c[1]] = slab('deepslate_tile', 'top')
        if c in edge(walk) and back(c)[0] > 110 and c[1] % 3 == 0: col(c, 1, 3, 'dark_oak_fence[east=false,north=false,south=false,west=false]')
    # --- 裏玄関の石段
    side = min((c for c in edge(S1) if any(step(c, d) in own for d in NB4)), key=lambda c: math.dist((c[0]+.5, c[1]+.5), at(200, 1125))); q = step(side, (-1, 0))
    col(side, 3, 5, 'air'); leaf = step(side, (1, 0))                  # 壁の角なので、扉は1m奥に付ける。手前だと、板の横を通り抜けられる
    V[leaf[0], 3, leaf[1]] = 'spruce_door[facing=east,half=lower,hinge=left,open=false]'; V[leaf[0], 4, leaf[1]] = 'spruce_door[facing=east,half=upper,hinge=left,open=false]'; V[leaf[0], 5, leaf[1]] = bars('light_gray_stained_glass_pane', (1, 0))
    if q in own: col(q, 0, 2, BASE); a, b = step(q, (0, 1)), step(q, (0, 1), 2); V[a[0], 1, a[1]] = BASE; V[a[0], 2, a[1]] = stairs(BASE, (0, -1)); V[b[0], 1, b[1]] = stairs(BASE, (0, -1))
    # --- 便所。煉瓦の小さな平屋と、換気の小屋根
    shed = SHED-other; rim = edge(shed)
    for c in shed: col(c, 1, 3, RED if c in rim else 'air'); V[c[0], 0, c[1]] = 'smooth_stone'; V[c[0], 4, c[1]] = 'deepslate_tiles' if c not in rim else stairs('deepslate_tile', next(neg(d) for d in NB4 if step(c, d) not in shed))
    for c in rim: V[c[0], 1, c[1]] = BASE
    core = shed-rim; mid = sorted(core)[len(core)//2]
    for c in core: V[c[0], 5, c[1]] = slab('deepslate_tile')
    V[mid[0], 5, mid[1]] = CUT; V[mid[0], 6, mid[1]] = slab(CUT)
    for px, py in ((250, 1768), (320, 1768), (392, 1840)):
        q = at(px, py); c = min(rim, key=lambda c: math.dist((c[0]+.5, c[1]+.5), q)); d = next(d for d in NB4 if step(c, d) not in shed); V[c[0], 2, c[1]] = bars('light_gray_stained_glass_pane', d)
    # --- 南東の門。煉瓦の柱と緑の扉
    gate = [c for c in line((965, 1580), (965, 1960)) if c not in S1 | other]; on = set(gate)
    for c in gate:
        py = back(c)[1]; V[c[0], 0, c[1]] = BASE
        if 1665 < py < 1920: V[c[0], 1, c[1]] = V[c[0], 2, c[1]] = linked('waxed_oxidized_copper_bars', c, on)
        else: col(c, 1, 2, RED); V[c[0], 3, c[1]] = slab(STONE)
    front(set(rail), S1, steps, other)
    torii(other, set(rail) | S1 | set(wall), g)
def front(rail, S1, steps, other):
    """玄関の両わき。南は石の車止めと鎖、案内の柱。北は石碑と標識。柵の外に黒い車止め"""
    put = lambda c, y, b: (c[0], y, c[1]) not in V and c not in steps and c not in other and V.__setitem__((c[0], y, c[1]), b)
    z1 = max(z for x, z in steps); line_ = [(max(x for x, k in S1 | SITE if k == z)+1, z) for z in range(z1+3, z1+13) if any(k == z for x, k in S1)]
    for i, c in enumerate(line_):
        run = 0 < i < len(line_)-1 and line_[i-1][0] == c[0] == line_[i+1][0] and i % 2
        put(c, 1, 'iron_chain[axis=z]' if run else post('andesite'))
    pole = (max(x for x, z in steps if z == z1)+1, z1+1)
    for y in (1, 2): put(pole, y, post('polished_deepslate'))                                       # 案内の柱
    z0 = min(z for x, z in steps); stone = (max(x for x, z in rail | S1 if z == z0-3)+1, z0-3)
    put(stone, 1, post('granite')); put(stone, 2, 'waxed_weathered_cut_copper_slab[type=bottom]')    # 石碑
    sign = (max(x for x, z in rail | S1 if z == z0-1)+2, z0-1)
    for y in (1, 2, 3): put(sign, y, post('diorite'))
    put(sign, 4, 'heavy_core')                                                                       # 丸い標識
    for i, c in enumerate(sorted(rail)):
        if i % 4 == 1:
            for d in ((0, -1), (1, 0)):
                q = step(c, d)
                if q not in rail | S1 | SITE and c[1] < z0-3: put(q, 1, post('polished_blackstone')); break
def torii(other, busy, g):
    """参道の入口の石の鳥居(明治35年)と、奥の石柱と灯籠、両わきの植木。柱の間は約4m、高さは約5.5m"""
    z = 379; a, b = 2800, 2805; G = 'andesite'
    for x in (a, b): col((x, z), 1, 5, 'andesite_wall[east=none,north=none,south=none,up=true,west=none]'); V[x, 1, z] = 'polished_andesite'
    for x in range(a-1, b+2): V[x, 4, z] = 'polished_andesite_slab[type=top]'
    for x in (2802, 2803): V[x, 5, z] = 'andesite_wall[east=low,north=none,south=none,up=true,west=low]'
    for x in range(a-1, b+2): V[x, 6, z] = 'polished_andesite'
    for x, d in ((a-2, (-1, 0)), (b+2, (1, 0))): V[x, 6, z] = stairs('polished_andesite', d, True); V[x, 7, z] = 'polished_andesite_slab[type=bottom]'
    for x in (a-1, b+1): V[x, 7, z] = 'polished_andesite_slab[type=bottom]'
    for x in (2801, 2807):                       # 奥の石柱と、石灯籠
        for y, k in ((1, BASE), (2, 'andesite_wall[east=none,north=none,south=none,up=true,west=none]'), (3, 'andesite_wall[east=none,north=none,south=none,up=true,west=none]'), (4, 'polished_andesite_slab[type=bottom]')):
            if (x, 383) not in busy | other: V[x, y, 383] = k
    for x, zz in ((2800, 382), (2806, 381)):
        if (x, zz) in busy | other: continue
        V[x, 1, zz] = 'stone_brick_wall[east=none,north=none,south=none,up=true,west=none]'; V[x, 2, zz] = 'lantern[hanging=false]'; V[x, 3, zz] = 'stone_brick_slab[type=bottom]'
    rnd = random.Random(35)
    for x0, z0, r, h in ((2807, 378, 1.5, 4), (2797, 380, 1.5, 3)):                                      # 丸く刈った木
        for x in range(x0-2, x0+3):
            for zz in range(z0-2, z0+3):
                for y in range(1, h+2):
                    if math.hypot(x-x0, zz-z0, (y-h/2-.7)*.75) <= r+.2*rnd.random() and (x, zz) not in busy | other and V.get((x, y, zz), 'air') == 'air' and not 2800 <= x <= 2805: V[x, y, zz] = 'spruce_leaves[persistent=true]'
        V[x0, 0, z0] = 'dirt'; V[x0, 1, z0] = 'spruce_log'
