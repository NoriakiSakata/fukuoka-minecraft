"""福岡市赤煉瓦文化館(旧日本生命保険九州支店、1909年)の外側。
輪郭の外枠、軒と屋根の高さ、八角の塔の中心はPLATEAU。PLATEAUは北と東の張り出しを小さく簡略にしているので(256m2)、
写真の割り付けと公表の建築面積(約282m2)に合わせて直した。窓の数、帯、玄関、塔の形は写真から決めた。
南と西の面、屋根の平らな所、塔のドームから上の高さは推定。中は床と明かりだけで、部屋は作らない。
u=北西の角から南への長さ、v=東への長さ で考える。東の面が玄関、北の面が昭和通りに向く。"""
import math
from fukuoka.landmarks.common import NB4, V, col, edge
ID = 'bldg_f375a460'
O = (2806.6, 382.1); _n = math.hypot(7.3, 20); DX, DZ = 7.3/_n, 20/_n      # 北西の角と、西の壁が延びる向き(南へ)
LEN, WID, SPLIT = 21.3, 15.1, 11.7            # 南北、東西、東の面で3つ窓の棟が始まる所
EAST, NORTH = 14.1, 0                         # 玄関の面と、北の張り出しの面
TOWER, DOME = (6.15, 9.25), (2817, 384)       # 八角の塔の中心(uvとマス)
TURRET = {(x, z) for x in range(2807, 2811) for z in range(381, 385)}-{(2807, 381), (2810, 381), (2807, 384), (2810, 384)}
EAVE = 14                                     # 軒の高さ
RED, STONE, BASE = 'bricks', 'polished_diorite', 'polished_andesite'
SLATE, CU, CUT, DARK = 'deepslate_tiles', 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper', 'dark_prismarine'
GLASS, LAMP = 'gray_stained_glass', 'ochre_froglight'
POST = 'diorite_wall[east=none,north=none,south=none,up=true,west=none]'
BANDS = (3, 7, 9)                         # 白い石の帯
slab = lambda b, t: f'{b}_slab[type={t}]'

def uv(c):
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DX+b*DZ, a*DZ-b*DX
def cell(u, v): return math.floor(O[0]+u*DX+v*DZ), math.floor(O[1]+u*DZ-v*DX)
def octagon(c, r):
    u, v = uv(c); a, b = abs(u-TOWER[0]), abs(v-TOWER[1]); return max(a, b, (a+b)*.7071) <= r
def rounded(p, q, r): return p <= 0 and q <= 0 and not (p > -r and q > -r and math.hypot(p+r, q+r) > r)      # 2つの面が丸い角でつながる
def plan(c):
    """どの棟か。lowは西の平屋"""
    u, v = uv(c)
    if c in TURRET: return 'turret'
    if octagon(c, 4.1): return 'tower'
    if not (0 <= u < LEN and 0 <= v < WID): return None
    if u >= SPLIT: return 'low' if v < (4.7 if u >= 13.2 else 1.2) else 'block'
    if u > 6.3 and v < 1.2: return 'low'
    if v <= TOWER[1] and rounded(v-9.4, NORTH-u, 1.8): return 'north'
    if u >= TOWER[0]-1 and rounded(7.6-u, v-EAST, 2.2): return 'porch'
    return 'north' if v < 9 and u < SPLIT or v < EAST and u > 9 else None

def nearest(cells, u, v): return min(cells, key=lambda c: (math.dist(uv(c), (u, v)), c))
def window(cells, u, v, low=True, high=True):
    """1階と2階の窓。1階は上に要石、2階は上に扇形の飾り"""
    c = nearest(cells, u, v)
    if low: col(c, 4, 6, GLASS); V[c[0], 8, c[1]] = STONE if low == 'key' else RED
    if high: col(c, 10, 12, GLASS); V[c[0], 13, c[1]] = 'chiseled_quartz_block'
    return c

def akarenga(B, g):
    b = next(b for b in B if b['id'].startswith(ID)); other = {c for q in B if q is not b for c in q['cells']}
    box = [(x, z) for x in range(2800, 2835) for z in range(374, 408)]; P = {c: k for c in box if c not in other and (k := plan(c))}; S = set(P)
    main = {c for c in S if P[c] != 'low'}; low = S-main; rim = edge(main); tower = {c for c in main if P[c] == 'tower'}; block = {c for c in main if P[c] == 'block'}
    for x, z in b['cells']-S: col((x, z), 1, b['h'], 'air'); V[x, 0, z] = 'smooth_stone'
    out = lambda cells, taken: {(x+a, z+e) for x, z in cells for a in (-1, 0, 1) for e in (-1, 0, 1)}-taken-other
    # --- 壁と床。屋根裏は空けておく
    for c in S:
        x, z = c; V[x, 0, z] = 'smooth_stone'; top = EAVE if c in main else 5
        for y in range(1, max(b['h'], top)+1): V[x, y, z] = 'air'
        V[x, 1, z] = V[x, 2, z] = BASE
        if c in main:
            V[x, 8, z] = LAMP if x % 5 == 2 and z % 5 == 2 else 'spruce_planks'; V[x, 13, z] = LAMP if x % 5 == 2 and z % 5 == 2 else 'white_terracotta'
    for c in rim | edge(S):
        for y in range(3, (EAVE if c in main else 5)+1): V[c[0], y, c[1]] = STONE if y in BANDS and (c in main or y == 3) else RED
    # --- 西の平屋
    for x, z in low:
        u, v = uv((x, z)); h = 5 if v < 1.2 else 7 if v < 3 else 8
        if (x, z) in edge(S) or any((x+a, z+e) in low and uv((x+a, z+e))[1] < 1.2 <= v for a, e in NB4): col((x, z), 4, h-1, RED)
        V[x, h, z] = SLATE if v >= 1.2 else CUT
    # --- 窓
    E = {c for c in rim if P[c] in ('block', 'porch')}; N = {c for c in rim if P[c] == 'north'}
    front = {c for c in E if P[c] == 'block' and uv(c)[1] > WID-1.6}
    for u in (14, 16.5, 19): window(front, u, WID, 'key')
    for v in (4.6, 6.4, 8.2): window(N, NORTH, v, 'key' if v == 6.4 else True)
    window(E, 8.4, 13.2)                                             # 玄関の横の丸い角
    r = 4.1; d = r*.7071
    for du, dv in ((0, r), (-d, d), (-r, .9)): window(tower & rim, TOWER[0]+du, TOWER[1]+dv)
    for u in (15, 18.5): window({c for c in rim if P[c] == 'block' and uv(c)[1] < 6}, u, 4.7, False)
    for v in (7.5, 11.5): window({c for c in rim if uv(c)[0] > LEN-1.6}, LEN, v)
    for c in ((2808, 381), (2807, 382)): col(c, 4, 5, GLASS); col(c, 10, 11, GLASS)      # 丸い塔の細い窓
    # --- 角の石の柱。八角の塔は正面だけ、棟の端は壁の外に細く出す
    a = r/math.cos(math.pi/8)
    for t in (math.radians(112.5), math.radians(157.5)):             # 交差点に向く面の両わき
        c = nearest(tower, TOWER[0]+a*math.cos(t), TOWER[1]+a*math.sin(t))
        col(c, 5, EAVE, STONE)
    for cells, u, v in [(front, u, WID) for u in (12.3, 15.3, 17.7, 20.8)]+[(N, NORTH, v) for v in (3.8, 9)]:
        x, z = nearest(cells, u, v); p = (x+1, z) if cells is front else (x, z-1)
        if p not in S: col(p, 9, 13, POST)
    cornice(S, main, tower, out)
    roof(main, tower, block)
    crown(tower, S, out); turret(S, out)
    door = entrance(E, S); railing(S, door, other)
    x, z = door
    return dict(akarenga=(2834, 1, 372, 50, -24), akarenga_door=(x+8, 1, z, 90, -14))

def cornice(S, main, tower, out):
    """銅の軒。壁から1m出す"""
    body = main-TURRET-tower
    for c in out(body, main): V.setdefault((c[0], EAVE, c[1]), slab(CUT, 'top'))
    for c in edge(main)-TURRET-tower: V[c[0], EAVE, c[1]] = CUT

def roof(main, tower, block):
    """急な斜面はスレート、上の縁は銅。高さはPLATEAU(軒13.6、上の縁16、南東の棟17)"""
    body = main-TURRET; rest = body-tower; e = body; ring = []
    for _ in range(4): q = edge(e); ring.append(q); e = e-q
    for c in ring[1]: V[c[0], EAVE, c[1]] = SLATE; V[c[0], 15, c[1]] = SLATE
    for c in ring[2]: col(c, 15, 16, SLATE)
    for c in ring[3]: V[c[0], 16, c[1]] = CUT
    for c in e: V[c[0], 15, c[1]] = SLATE; V[c[0], 16, c[1]] = SLATE
    hip = {c for c in e & block if uv(c)[1] > 7}
    for c in hip: V[c[0], 17, c[1]] = CUT if c in edge(hip) else SLATE
    # 屋根窓: 南東の棟と北の張り出しは三角、玄関の上は大きな半円
    x, z = nearest({c for c in ring[0] if c in block}, 16.5, WID)
    for k in (-1, 0, 1): col((x-1, z+k), 15, 16, CU if k else GLASS); V[x-2, 16, z+k] = CU
    V[x-1, 17, z] = CU; V[x-1, 17, z-1] = CUT+'_stairs[facing=south,half=bottom]'; V[x-1, 17, z+1] = CUT+'_stairs[facing=north,half=bottom]'
    x, z = nearest({c for c in ring[0] if c not in tower}, NORTH, 6.4)
    for k in (-1, 0, 1): col((x+k, z+1), 15, 16, CU if k else GLASS); V[x+k, 16, z+2] = CU
    V[x, 17, z+1] = CU; V[x-1, 17, z+1] = CUT+'_stairs[facing=east,half=bottom]'; V[x+1, 17, z+1] = CUT+'_stairs[facing=west,half=bottom]'
    x, z = nearest({c for c in ring[0] if c not in tower | block}, 10.4, EAST)
    for k in range(-2, 3):
        col((x, z+k), 15, 16 if abs(k) == 2 else 17, CU)
        for y in (15, 16): V[x-1, y, z+k] = CU
        if abs(k) < 2: V[x, 15, z+k] = GLASS; V[x, 16, z+k] = DARK
    V[x, 16, z] = GLASS; V[x, 18, z] = 'waxed_oxidized_lightning_rod[facing=up]'

def crown(tower, S, out):
    """八角の塔の上。手すりの付いた軒、黒ずんだ銅の胴、丸窓の付いたドーム、小さな灯り窓"""
    x0, z0 = DOME; disc = lambda r: {(x0+a, z0+b) for a in range(-5, 6) for b in range(-5, 6) if math.hypot(a, b) <= r}
    rim = edge(tower); over = out(tower, tower)
    for c in tower: col(c, EAVE, 15, RED if c in rim else SLATE)
    for c in over: V[c[0], EAVE, c[1]] = DARK+'_slab[type=top]'; V[c[0], 15, c[1]] = CUT
    for c in tower: V[c[0], 15, c[1]] = CUT
    on = edge(tower | over)
    for x, z in on:                                                  # 手すり
        link = [d for d, a, b in (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0)) if (x+a, z+b) in on]
        V[x, 16, z] = CU if len(link) == 2 and {*link} not in ({'east', 'west'}, {'north', 'south'}) and (x+z) % 2 else 'waxed_oxidized_copper_bars['+','.join(f"{d}={'true' if d in link else 'false'}" for d in ('east', 'north', 'south', 'west'))+']'
    for c in disc(2.9):
        for y in (16, 17): V[c[0], y, c[1]] = DARK
    for a, b in NB4: V[x0+2*a, 17, z0+2*b] = GLASS
    for c in disc(3.2): V[c[0], 18, c[1]] = CUT
    for y, r in ((19, 2.9), (20, 2.9), (21, 2.3), (22, 1.5)):                    # 斜めの筋は銅、間はスレート
        for c in disc(r): a, b = abs(c[0]-x0), abs(c[1]-z0); V[c[0], y, c[1]] = CU if a == b or y == 21 and a+b == 3 else SLATE
    for a, b in NB4: V[x0+2*a, 20, z0+2*b] = GLASS
    V[x0, 23, z0] = CU
    V[x0, 24, z0] = 'waxed_oxidized_lightning_rod[facing=up]'

def turret(S, out):
    """北西の丸い塔と、とがったスレートの屋根"""
    for c in TURRET: col(c, EAVE, 15, RED); V[c[0], 12, c[1]] = STONE; V[c[0], 13, c[1]] = RED; V[c[0], EAVE, c[1]] = STONE; V[c[0], 16, c[1]] = SLATE
    for c in out(TURRET, TURRET): V[c[0], 15, c[1]] = slab(CUT, 'top')
    q = [(2808, 382), (2809, 382), (2808, 383), (2809, 383)]
    for c in q: col(c, 17, 18, SLATE); V[c[0], 19, c[1]] = CU
    for x, z in TURRET-set(q): V[x, 17, z] = 'deepslate_tile_stairs[facing='+('south' if z == 381 else 'north' if z == 384 else 'east' if x == 2807 else 'west')+',half=bottom]'
    for y in (20, 21): V[2809, y, 383] = 'waxed_oxidized_lightning_rod[facing=up]'

def entrance(E, S):
    """東の玄関。石の柱と三角の屋根、2mを上る石段(実物は5段。ここでは階段ブロック2段)"""
    x, z = nearest(E, 10.4, EAST)
    V[x, 3, z] = 'waxed_oxidized_copper_door[facing=west,half=lower,hinge=left,open=false]'; V[x, 4, z] = 'waxed_oxidized_copper_door[facing=west,half=upper,hinge=left,open=false]'
    V[x, 5, z] = GLASS; V[x, 6, z] = 'chiseled_quartz_block'; V[x+1, 6, z] = LAMP
    for k in (-1, 1):
        for y in (3, 4, 5): V[x+1, y, z+2*k] = POST
        V[x+1, 6, z+2*k] = V[x+1, 6, z+k] = STONE
        V[x+1, 7, z+k] = f'polished_diorite_stairs[facing={"south" if k < 0 else "north"},half=bottom]'
    V[x+1, 7, z] = STONE; V[x+1, 8, z] = slab(STONE, 'bottom')
    for k in range(-2, 3):
        for i, h in enumerate((2, 2, 1)):
            p = (x+1+i, z+k)
            if p in S: continue
            V[p[0], 0, p[1]] = 'smooth_stone'
            if h == 2: V[p[0], 1, p[1]] = BASE
            V[p[0], h, p[1]] = BASE if i == 0 else 'polished_andesite_stairs[facing=west,half=bottom]'
    return x, z

def railing(S, door, other):
    """北と東の、石の台に載った煉瓦の柱と銅の柵。壁との間は空堀なので通れない"""
    near = lambda n: {(x+a, z+b) for x, z in S for a in range(-n, n+1) for b in range(-n, n+1) if math.hypot(a, b) <= n+.3}
    ring = near(3)-near(2)-other; ok = lambda c: uv(c)[0] < 7 or uv(c)[1] > EAST and c[1] < door[1]-2
    F = sorted((c for c in ring if ok(c) and uv(c)[1] > 0), key=lambda c: math.atan2(c[1]-390, c[0]-2814)); on = set(F)
    for i, (x, z) in enumerate(F):
        V[x, 0, z] = 'smooth_stone'; V[x, 1, z] = BASE
        if i % 5 == 0 or i == len(F)-1: V[x, 2, z] = RED; V[x, 3, z] = slab(STONE, 'bottom'); continue
        link = [d for d, a, b in (('east', 1, 0), ('north', 0, -1), ('south', 0, 1), ('west', -1, 0)) if (x+a, z+b) in on]
        V[x, 2, z] = 'waxed_oxidized_copper_bars['+','.join(f"{d}={'true' if d in link else 'false'}" for d in ('east', 'north', 'south', 'west'))+']'
