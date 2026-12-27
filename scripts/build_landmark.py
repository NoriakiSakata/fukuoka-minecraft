"""ランドマーク第1弾(博多駅と大濠公園)のデータパックを作る。使い方: python3 scripts/build_landmark.py
先に parse_lod2.py と build_city.py を実行しておく。出来上がりは datapacks/fukuoka_landmark.zip。全域が完成したワールドで使う。"""
import collections, json, math, os, random, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_city as C
from build_subway import cells_of  # noqa: F401  (線路の部品と同じ考え方)
from analyze import D, W, H, spans
from detail_pack import write
V, NBT = {}, {}
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def put(x0, y0, z0, x1, y1, z1, b):
    for x in range(min(x0, x1), max(x0, x1)+1):
        for z in range(min(z0, z1), max(z0, z1)+1):
            for y in range(y0, y1+1): V[x, y, z] = b
def col(c, y0, y1, b):
    for y in range(y0, y1+1): V[c[0], y, c[1]] = b
def edge(cells): return {c for c in cells if any((c[0]+a, c[1]+b) not in cells for a, b in NB4)}
def sign(x, y, z, block, lines):
    V[x, y, z] = block; NBT[x, y, z] = '{front_text:{messages:'+json.dumps((lines+['']*4)[:4], ensure_ascii=False)+',color:"black",has_glowing_text:1b}}'

# ------------------------------------------------------------------ 博多駅
STREET = 3.4                                  # 駅前の地面の標高。ここをY=0とみなす
sh = lambda z: round(-0.06*(z-700))           # 線路とホームは南へ行くほど西へ寄る。u = x-sh(z) で考える
BED, PLAT = 5, 6                              # 在来線(2階): 路盤 / ホームの床(立つ高さは7)
SBED, SPLAT = 12, 13                          # 新幹線(3階): 路盤 / ホームの床(立つ高さは14)
HZ0, HZ1 = 776, 789                           # 中央の通路(1階)
# 在来線4面8線: (u左, u右, 北端, 南端, 階段の中心u)
PLATS = [(4507, 4519, 630, 796, 4513), (4528, 4542, 608, 868, 4535), (4552, 4563, 588, 868, 4557), (4569, 4577, 545, 868, 4573)]
TR = [[(533, 4536), (628, 4509), (800, 4499), (843, 4507), (1003, 4516)], [(533, 4541), (628, 4526), (868, 4512), (1003, 4520)], [(533, 4546), (628, 4529), (868, 4515), (1003, 4524)],
      [(533, 4551), (600, 4551), (868, 4535), (1003, 4531)], [(533, 4556), (600, 4555), (868, 4539), (1003, 4536)], [(533, 4565), (586, 4572), (868, 4555), (1003, 4543)],
      [(533, 4570), (586, 4574), (868, 4557), (1003, 4548)], [(533, 4589), (868, 4569), (1003, 4558)]]
SPL = [(4580, 4587), (4595, 4602), (4610, 4617)]; STR = [4578, 4589, 4593, 4604, 4608, 4619]      # 新幹線3面6線(u)
def at(poly, z):
    for (a, x), (b, y) in zip(poly, poly[1:]):
        if a <= z <= b: return round(x+(y-x)*(z-a)/(b-a))
def rails(xs, y, ok):
    """{z: x} の線路を置く。1マスずれる所は曲がった線路でつなぐ"""
    for z, x in xs.items():
        n = xs.get(z+1, x)
        if not ok(x, z): continue
        if n == x or not ok(n, z): V[x, y, z] = 'rail[shape=north_south]'
        else: V[x, y, z] = f'rail[shape=north_{"west" if n < x else "east"}]'; V[n, y, z] = f'rail[shape=south_{"east" if n < x else "west"}]'
def roofs(b):
    """LOD2の屋根の面から {(x,z): 高さ}"""
    h = {}; off = b['z0']-STREET
    for k, r in b['s']:
        if k != 'RoofSurface': continue
        o = r[0][:-1]; n = [0, 0, 0]
        for p, q in zip(o, o[1:]+o[:1]): n = [n[0]+(p[1]-q[1])*(p[2]+q[2]), n[1]+(p[2]-q[2])*(p[0]+q[0]), n[2]+(p[0]-q[0])*(p[1]+q[1])]
        if abs(n[2]) < 1e-6: continue
        c = [sum(p[i] for p in o)/len(o) for i in range(3)]
        for z, s, e in spans([[p[:2] for p in q[:-1]] for q in r]):
            for x in range(s, e): h[x, z] = max(h.get((x, z), -9), c[2]-(n[0]*(x+.5-c[0])+n[1]*(z+.5-c[1]))/n[2]+off)
    return h

def station(B, g):
    L2 = {b['id'][5:13]: b for b in json.load(open(f'{D}/lod2_landmarks.json'))}; by = {b['id'][5:13]: b for b in B}
    jr, sk = by['46d02246']['cells'], by['8f439747']['cells']
    # 建て替えるもの: ホームの上屋、新幹線の駅舎、駅前の大屋根と、高架の上に載っている小さな建物
    gone = ['acf2ba9c', '661edde1', 'fff0b66d', 'd6bc56eb', '8f439747', 'b0d92def', '7c0c9b99', '51da3a07', '7ab1e217', 'd18867bf', '74d28a5a', '65d2a2d0', 'bb30ac84', 'af964f52']
    for i in gone:
        for c in by[i]['cells'] if i in by else (): col(c, 1, by[i]['h']+1, 'air')
    keep = {c for b in B if b['id'][5:13] not in gone+['46d02246'] for c in b['cells']}
    canopy = {}
    for i in ('661edde1', 'fff0b66d', 'd6bc56eb', 'acf2ba9c'): canopy |= roofs(L2[i])
    high = {c for c, h in canopy.items() if h > 16 and c[1] >= 533}; hall = roofs(L2['8f439747'])
    lot = lambda x, z: g[z*W+x] == C.LOT and (x, z) not in keep
    # 高架の範囲
    deck = {(x, z) for z in range(533, 1004) for x in range(at(TR[0], z)-3, at(TR[7], z)+3) if lot(x, z)}
    sdeck = {c for c in sk | high} | {(u+sh(z), z) for z in range(735, 776) for u in range(4575, 4592)} | {(u+sh(z), z) for z in range(533, 595) for u in range(4583, 4608) if lot(u+sh(z), z)}
    sdeck -= jr | keep
    # --- 駅ビル(外側だけ)。正面は西
    side = {}
    for c in edge(jr):
        ew = (c[0]-1, c[1]) not in jr or (c[0]+1, c[1]) not in jr; ns = (c[0], c[1]-1) not in jr or (c[0], c[1]+1) not in jr
        t = c[1] if ew else c[0]; front = (c[0]-1, c[1]) not in jr and c[0] < 4470 and 758 <= c[1] <= 826; side[c] = front
        for y in range(1, 57):
            if ew and ns and t % 6 == 0 or y >= 53 or y % 13 == 0 and not front: b = 'white_concrete'
            elif front: b = 'white_concrete' if t % 8 == 0 else 'light_gray_concrete' if y % 10 == 0 else 'light_blue_stained_glass'
            elif t % 6 == 0: b = 'white_concrete'
            else: b = 'light_gray_concrete' if y % 4 == 0 and y > 8 else 'light_blue_stained_glass'
            V[c[0], y, c[1]] = b
    # --- 新幹線の駅舎。屋根の高さはLOD2のまま
    for c in sk:
        h = round(hall.get(c, 18.2)); V[c[0], h, c[1]] = 'light_gray_concrete'
        up = min([round(hall[c[0]+a, c[1]+b]) for a, b in NB4 if (c[0]+a, c[1]+b) in hall]+[h])
        if up < h: col(c, up, h, 'light_gray_concrete')
    for c in edge(sk):
        h = round(hall.get(c, 18.2)); t = c[0]+c[1]
        for y in range(1, h+1): V[c[0], y, c[1]] = 'white_concrete' if y in (1, 11, 12) or y >= h-1 or t % 7 == 0 else 'light_gray_stained_glass'
    # --- 在来線の高架。建物の中を通る所は壁を抜く
    inside = jr | sk
    for c in deck:
        roof_y = SBED-1 if c in sdeck or c in sk else 12
        V[c[0], BED, c[1]] = 'andesite'; col(c, PLAT, roof_y, 'air')
        if c in jr: V[c[0], 13, c[1]] = 'sea_lantern' if c[0] % 7 == 0 and c[1] % 9 == 0 else 'light_gray_concrete'
    for c in edge(deck):
        out = [(c[0]+a, c[1]+b) for a, b in NB4 if (c[0]+a, c[1]+b) not in deck]
        if c in inside and all(o in inside for o in out): col(c, 1, SBED-1 if c in sk else 13, 'light_gray_concrete')
        else: col(c, 1, BED, 'light_gray_concrete'); col(c, PLAT, PLAT+1, 'white_concrete')
    for c in canopy:
        if c in deck and c not in high and c not in sdeck and c not in jr: V[c[0], 13, c[1]] = 'white_concrete' if c[1] % 6 == 0 else 'light_gray_stained_glass'
    for i, (a, b, n, s, m) in enumerate(PLATS):
        for z in range(n, s+1):
            for u in range(a, b+1):
                c = (u+sh(z), z)
                if c in deck: V[c[0], PLAT, z] = 'yellow_concrete' if u in (a+1, b-1) else 'smooth_quartz'; col(c, PLAT+1, 10, 'air')
            if z % 12 == 0 and not 764 <= z <= 792 and ((m+sh(z), z) in canopy or (m+sh(z), z) in jr or (m+sh(z), z) in sdeck):
                col((m+sh(z), z), PLAT+1, SBED-1 if (m+sh(z), z) in sdeck else 12, 'white_concrete'); V[m+sh(z), 10, z+1] = V[m+sh(z), 10, z-1] = 'sea_lantern'
    for t in TR: rails({z: at(t, z) for z in range(534, 1003)}, PLAT, lambda x, z: (x, z) in deck)
    # --- 新幹線の高架
    ed = edge(sdeck)
    for c in sdeck:
        V[c[0], SBED, c[1]] = 'andesite'
        if c not in ed or c in high: col(c, SPLAT, 16, 'air')
        if c in high and c not in sk: V[c[0], 17, c[1]] = 'white_concrete' if c[1] % 6 == 0 else 'light_gray_stained_glass'
    for c in ed:
        out = [(c[0]+a, c[1]+b) for a, b in NB4 if (c[0]+a, c[1]+b) not in sdeck]
        if c not in sk: col(c, SPLAT, SPLAT+1, 'white_concrete')
        if c not in sk and c not in deck and c not in jr: col(c, 1, SBED-1, 'light_gray_concrete')
        if c in sk and any(o[1] > 985 for o in out): col(c, SPLAT, 16, 'air')      # 南の端は線路の出口
    for c in edge(sk):                         # 駅舎の内と外で高架がつながる所は壁を抜く
        if any((c[0]+a, c[1]+b) in sdeck and (c[0]+a, c[1]+b) not in sk for a, b in NB4): col(c, SPLAT, 16, 'air')
    ok = lambda x, z: (x, z) in sdeck and ((x, z) not in ed or z < 536 or z > 985 or (x, z) in edge(sk) and V.get((x, SPLAT, z)) == 'air')
    for a, b in SPL:
        for z in range(560, 986):
            if a == 4610 and z < 774 or a == 4595 and z < 590: continue
            for u in range(a, b+1):
                c = (u+sh(z), z)
                if c in sdeck and c not in ed: V[c[0], SPLAT, z] = 'yellow_concrete' if u in (a+1, b-1) else 'white_concrete'
            m = ((a+b)//2+sh(z), z)
            if z % 12 == 0 and not 784 <= z <= 810 and m in sdeck and m not in ed and (m in sk or m in high): col(m, SPLAT+1, 16, 'light_gray_concrete'); V[m[0], 16, z+1] = V[m[0], 16, z-1] = 'sea_lantern'
    for u in STR: rails({z: u+sh(z) for z in range(533, 1000) if not (u >= 4604 and z < 774 or u == 4578 and z < 740)}, SPLAT, ok)
    # --- 1階の通路。西の吹き抜けから東口まで、まっすぐ歩ける
    wx = lambda z: min(x for x, q in jr if q == z); west = {z: wx(z) for z in range(765, 800)}; ex = {z: max(x for x, q in sk if q == z) for z in range(HZ0-1, HZ1+2)}
    for z in range(768, 798):
        for x in range(west[z]+1, 4497): col((x, z), 1, 19, 'air'); V[x, 0, z] = 'polished_andesite' if (x+z) % 8 == 0 else 'polished_diorite'; V[x, 20, z] = 'sea_lantern' if x % 6 == 0 and z % 6 == 0 else 'white_concrete'
    for z in (767, 798):
        for x in range(west[z]+1, 4498): col((x, z), 1, 20, 'smooth_quartz'); col((x, z), 5, 16, 'white_concrete' if x % 5 == 0 else 'light_blue_stained_glass')
    for z in range(767, 799): col((4497, z), 1, 20, 'smooth_quartz')
    for z in range(HZ0-1, HZ1+2):
        for x in range(4497 if z in (HZ0-1, HZ1+1) else west[z], ex[z]+1):
            if z in (HZ0-1, HZ1+1): col((x, z), 1, 4, 'white_concrete' if x % 6 == 0 else 'smooth_quartz'); continue
            V[x, 0, z] = 'polished_andesite' if z in (HZ0+3, HZ1-3) else 'polished_diorite'; col((x, z), 1, 4, 'air')
            if x >= 4497: V[x, BED, z] = 'sea_lantern' if x % 6 == 0 and z in (HZ0+3, HZ1-3) else V.get((x, BED, z)) if (x, z) in deck else 'white_concrete'
    # --- 階段
    def label(x, y, z, f, t): sign(x, y, z, f'oak_wall_sign[facing={f}]', t)
    for _, _, _, _, m in PLATS:
        c = m+sh(772)
        for i in range(1, 7):
            z = HZ0-i; put(c-1, i, z, c+1, 11, z, 'air'); put(c-1, 0, z, c+1, i-1, z, 'smooth_stone'); put(c-1, i, z, c+1, i, z, 'smooth_quartz_stairs[facing=north]')
            for t in (-2, 2): put(c+t, 1, z, c+t, PLAT, z, 'smooth_quartz'); put(c+t, 7, z, c+t, 7, z, 'glass' if i < 6 else 'air')
        put(c-2, 7, HZ0, c+2, 7, HZ0, 'glass'); label(c+3, 3, HZ0, 'south', ['', '在来線ホーム', '(2階)'])
    for a, b in SPL:
        c = (a+b)//2+1+sh(796) if a == 4580 else (a+b)//2+sh(796)
        for i in range(1, 14):
            z = HZ1+i; put(c-1, i, z, c+1, 16, z, 'air'); put(c-1, 0, z, c+1, i-1, z, 'smooth_stone'); put(c-1, i, z, c+1, i, z, 'smooth_quartz_stairs[facing=south]')
            for t in (-2, 2): put(c+t, 1, z, c+t, SPLAT, z, 'smooth_quartz'); put(c+t, 14, z, c+t, 14, z, 'glass' if i < 13 else 'air')
        put(c-2, 14, HZ1, c+2, 14, HZ1, 'glass'); label(c+3, 3, HZ1, 'north', ['', '新幹線ホーム', '(3階)'])
    # --- 正面: 大屋根(LOD2の曲面)と時計
    for (x, z), h in roofs(L2['b0d92def']).items():
        V[x, round(h), z] = 'white_concrete' if x % 6 == 0 or z % 8 == 0 else 'light_blue_stained_glass'
    cn = roofs(L2['b0d92def']); xs = sorted({x for x, _ in cn})
    for z in (765, 782, 800, 818):
        row = sorted(x for x, q in cn if q == z)
        for x in (row[2], row[-4]):
            for a in (0, 1): col((x+a, z), 1, round(cn[x+a, z])-1, 'white_concrete')
    fx = min(west[z] for z in range(776, 789))-1; cy, cz = 38, 782
    for a in range(-5, 6):
        for b in range(-5, 6):
            r = math.hypot(a, b)
            if r <= 5.4: V[fx, cy+b, cz+a] = 'gray_concrete' if r > 4.4 else 'white_concrete'; col((fx+1, cz+a), cy+b, cy+b, 'white_concrete')
    for a, b in ((0, 0), (1, 1), (2, 2), (3, 2), (-1, 1), (-2, 1)): V[fx, cy+b, cz+a] = 'black_concrete'     # 10時10分ごろ
    label(west[773]-1, 3, 773, 'west', ['', '博多駅', 'Hakata', ''])
    # --- 屋上の庭
    e = edge(jr); d = dist(jr, e)
    for c in jr:
        V[c[0], 55, c[1]] = 'smooth_stone'; V[c[0], 56, c[1]] = 'white_concrete' if c in e else 'smooth_stone' if d[c] <= 4 or d[c] % 14 == 0 else 'grass_block'
        if c in e: col(c, 57, 58, 'white_concrete' if (c[0]+c[1]) % 8 == 0 else 'glass')
    loop = cells_of([(4478, 806), (4496, 806), (4496, 830), (4478, 830)]); n = len(loop)
    put(4476, 56, 804, 4498, 56, 832, 'smooth_stone'); put(4480, 56, 808, 4494, 56, 828, 'grass_block')
    nm = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
    for i, (x, z) in enumerate(loop):
        s = {nm[p[0]-x, p[1]-z] for p in (loop[i-1], loop[(i+1) % n])}
        V[x, 57, z] = 'rail[shape='+('east_west' if s == {'east', 'west'} else 'north_south' if s == {'north', 'south'} else '_'.join(sorted(s, key=('north', 'south', 'east', 'west').index)))+']'
    # 水のエレベーター。左が上り、右が下り
    for x, up in ((4470, True), (4475, False)):
        z = 770; put(x-1, 1, z-1, x+1, 59, z+1, 'glass'); put(x, 1, z, x, 57, z, f'bubble_column[drag={"false" if up else "true"}]'); V[x, 0, z] = 'soul_sand' if up else 'magma_block'; V[x, 58, z] = V[x, 59, z] = 'air'; V[x, 60, z] = 'sea_lantern'
        for y in (1, 57): sign(x, y+1, z+1, 'oak_wall_sign[facing=south]' if False else 'oak_wall_sign[facing=east]', ['屋上へ' if up else '1階へ', '(上り)' if up else '(下り)']); V[x, y, z+1] = 'oak_wall_sign[facing=east]'
    rnd = random.Random(5); taken = {(x, z) for x in range(4466, 4500) for z in range(766, 834)}
    plant([c for c in jr if V[c[0], 56, c[1]] == 'grass_block' and d[c] > 7 and c not in taken], 11, lambda c: 'small', rnd, 56, set())
    for c in jr:
        if V[c[0], 56, c[1]] == 'grass_block' and (c[0], 57, c[1]) not in V and rnd.random() < .06: V[c[0], 57, c[1]] = rnd.choice(('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy'))
    return dict(front=(4405, 24, 782, -90, -2), platform=(4535+sh(705), 7, 705, 180, 5), shinkansen=(4598+sh(850), 14, 850, 180, 5), roof=(4500, 57, 800, 90, 10), hall=(4490, 1, 783, -90, 0), hakata=(4330, 95, 1010, -135, 25))

# ------------------------------------------------------------------ 木と距離
def dist(cells, src):
    """srcからの道のり(斜めは1.4)。cellsの中だけを通る"""
    import heapq
    d = {c: 0 for c in src}; q = [(0, c) for c in src]; heapq.heapify(q)
    while q:
        v, c = heapq.heappop(q)
        if v > d[c]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (c[0]+a, c[1]+b); w = v+(1.414 if a and b else 1)
                if (a or b) and n in cells and w < d.get(n, 1e9): d[n] = w; heapq.heappush(q, (w, n))
    return d
def tree(x, z, kind, rnd, y0=0):
    lf = {'broad': 'oak_leaves', 'small': 'birch_leaves', 'pine': 'spruce_leaves', 'willow': 'azalea_leaves', 'cherry': 'cherry_leaves'}[kind]+'[persistent=true]'
    lg = {'broad': 'oak_log', 'small': 'birch_log', 'pine': 'spruce_log', 'willow': 'oak_log', 'cherry': 'cherry_log'}[kind]
    h = {'broad': 6, 'small': 4, 'pine': 7, 'willow': 6, 'cherry': 5}[kind]+rnd.randrange(3 if kind != 'small' else 2); L = {}
    if kind == 'pine':
        for y, r in ((h-4, 2.3), (h-2, 2.9), (h-1, 1.5), (h, 2.0), (h+1, 1.0)): L |= {(a, y, b): 1 for a in range(-3, 4) for b in range(-3, 4) if math.hypot(a, b) <= r}
    else:
        R = {'small': 2.1, 'cherry': 2.9}.get(kind, 3.1)
        L = {(a, y, b): 1 for a in range(-4, 5) for b in range(-4, 5) for y in range(h-2, h+4) if math.sqrt(a*a+b*b+((y-h)*1.3)**2) <= R}
        if kind == 'willow': L |= {(a, y, b): 1 for a in range(-3, 4) for b in range(-3, 4) if 2.7 <= math.hypot(a, b) <= 3.2 and (a+b) % 2 == 0 for y in range(2+rnd.randrange(2), h)}
    for a, y, b in L: V.setdefault((x+a, y0+y, z+b), lf)
    V[x, y0, z] = 'dirt'
    for y in range(1, h+1): V[x, y0+y, z] = lg
def plant(cells, gap, kind, rnd, y0, bad):
    """cellsの中から、互いにgapマス以上離して木を植える。badの上には枝もかけない"""
    cs = sorted(cells); rnd.shuffle(cs); grid = collections.defaultdict(list); n = 0
    for x, z in cs:
        k = (x//gap, z//gap)
        if any(math.hypot(x-a, z-b) < gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid[k[0]+i, k[1]+j]): continue
        if any((x+a, z+b) in bad for a in range(-3, 4) for b in range(-3, 4)) or (x, y0+1, z) in V: continue
        grid[k].append((x, z)); tree(x, z, kind((x, z)), rnd, y0); n += 1
    return n

# ------------------------------------------------------------------ 大濠公園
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

def part(name):
    g, _ = C.ground_raster(); B = C.load_buildings(g); w = globals()[name](B, g); return V, NBT, w
def main():
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(part, ('park', 'station')))     # 2か所は離れているので別々に作る
    view = {}
    for v, n, w in R: assert not V.keys() & v.keys(); V.update(v); NBT.update(n); view |= w
    for k in [k for k in NBT if not V.get(k, '').startswith('oak_wall_sign')]: del NBT[k]
    X = {f'view/{k}': [f'tp @s {x} {y} {z} {r} {p}'] for k, (x, y, z, r, p) in view.items()}
    info = write(V, NBT, 'landmark', 'land', '博多駅と大濠公園', '福岡市 博多駅と大濠公園 (非公式 / PLATEAU 福岡市2024年度を加工)', X, '博多駅と大濠公園が完成しました。/function fukuoka:landmark/view/front や view/ohori で見に行けます', tall=True)
    json.dump(dict(blocks=[[*k, v] for k, v in V.items()], view=view), open(f'{D}/landmark_expect.json', 'w')); print(info)
if __name__ == '__main__': main()
