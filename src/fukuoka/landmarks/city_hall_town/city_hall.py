"""福岡市役所の本庁舎と、西側のふれあい広場。輪郭と高さはPLATEAU。窓の列、縦の深い切れ込み、15階の広い窓は、東と西の写真の割合から決めた。
1階の通路、車寄せの屋根、広場の人工芝の形は写真と航空写真から。中、北と南の面の窓の数、広場の木は推定"""
import math
from fukuoka.landmarks.common import NB4, V, col, edge
from fukuoka.streets.common import area
HALL, PORCH, ANNEX = 'b82af9aa', '51a45b03', '54b08612'
WALL, SEAM, DARK, SKY = 'smooth_quartz', 'white_concrete', 'gray_stained_glass', 'light_blue_stained_glass'
TURN = math.atan2(-37, 130)                                                # 長い辺の、南北からの傾き
TURF = ((2715, 718), (2761, 706), (2774, 757), (2730, 769))
# 東の面の窓。南の端から測った割合(始まり、終わり、窓の数)
BAYS = ((.094, .19, 1), (.293, .698, 8), (.733, .771, 1), (.805, .896, 1)); SLIT = (.225, .26)

def at(c):
    """(南の端からの割合に使う長さ, 東西の位置)"""
    a = math.atan2(110, 36); x, z = c[0]+.5, c[1]+.5; return -(x*math.cos(a)+z*math.sin(a)), x*math.sin(a)-z*math.cos(a)
def city_hall(cells, h):
    P = {c: at(c) for c in cells}; s0, s1 = min(p[0] for p in P.values()), max(p[0] for p in P.values()); L = s1-s0; rim = edge(cells); ring = edge(cells-rim)
    mids = {}                                                              # その位置での、東西の真ん中
    for c, (s, t) in P.items(): mids.setdefault(round(s), []).append(t)
    side = {}
    for c in rim:
        s, t = P[c]; q = mids[round(s)]; e = min(s-s0, s1-s); side[c] = 'end' if e < 1.6 and min(q)+1.5 < t < max(q)-1.5 else 'east' if t > (min(q)+max(q))/2 else 'west'
    ends = {}
    for c in rim:
        if side[c] == 'end': ends.setdefault(P[c][0]-s0 < 2, []).append(P[c][1])
    top = h-8                                                              # いちばん上の窓(15階)の下の端
    def kind(c, y):
        """'wall', 'open'(奥まった窓), 'sky'(15階の青い窓), 'slit'"""
        s, t = P[c]; k = (top-y) % 4; row = (top-y)//4 if y <= top else -1
        if side[c] == 'end':
            q = ends[s-s0 < 2]; f = (t-min(q))/max(1, max(q)-min(q)); lim = .17 if y < top-3 else .3; return 'open' if lim < f < 1-lim and 9 < y <= top+1 and (top+1-y) % 4 < 2 else 'wall'
        f = (s-s0)/L
        if SLIT[0] < f < SLIT[1] and y <= top+1: return 'slit'
        for a, b, n in BAYS:
            if not a <= f < b or y > top+2 or y <= 9: continue
            w = (f-a)/(b-a)*n; pillar = n > 1 and (w % 1)*(b-a)/n*L < 1.1
            if y >= top: return 'wall' if pillar else 'sky' if n > 1 else 'open' if y < top+2 else 'wall'
            return 'open' if (top-1-y) % 4 in (2, 3) and not pillar else 'wall'
        return 'wall'
    deep = {}                                                              # 壁ぎわの内側のマスから、いちばん近い外の壁
    for c in ring: deep[c] = min((n for a in (-1, 0, 1) for b in (-1, 0, 1) if (n := (c[0]+a, c[1]+b)) in rim), key=lambda n: math.dist(n, c))
    for c in rim:
        for y in range(1, h+2):
            k = kind(c, y); V[c[0], y, c[1]] = 'air' if k in ('open', 'slit') else SKY if k == 'sky' else SEAM if y % 4 == 1 and round(P[c][0]) % 6 == 0 else WALL
    for c in ring:
        w = deep[c]
        for y in range(1, h):
            k = kind(w, y); b = 'gray_concrete'
            if k == 'open': b = 'light_gray_concrete' if (top-1-y) % 4 == 3 else DARK
            elif k == 'slit': b = DARK if y % 4 in (1, 2) else 'gray_concrete'
            elif k == 'sky' and round(P[c][0]) % 3 == 0: b = 'ochre_froglight'
            V[c[0], y, c[1]] = b
    back = edge(cells-rim-ring)
    for c in back: col(c, 1, h-1, 'gray_concrete')
    for c in back:
        if round(P[c][0]) % 5 == 0:
            for y in range(top-1, 9, -8): V[c[0], y, c[1]] = 'ochre_froglight'
    for c in cells-rim: V[c[0], h, c[1]] = 'smooth_stone'
    # 1階。外の壁を2マス引っこめて、柱の並ぶ通路にする
    inner = cells-rim-ring
    for c in rim | ring:
        s, t = P[c]; f = (s-s0)/L
        for y in range(1, 5): V[c[0], y, c[1]] = 'polished_blackstone' if c in rim and round(s) % 8 == 0 else 'air'
        V[c[0], 5, c[1]] = 'ochre_froglight' if c in ring and round(s) % 8 == 4 else 'smooth_stone'; V[c[0], 0, c[1]] = 'polished_andesite'
        for y in (6, 7, 8): V[c[0], y, c[1]] = 'light_gray_concrete' if c in rim and y != 7 else 'white_concrete' if c in rim else 'gray_concrete'
    for c in back:
        for y in range(1, 5): V[c[0], y, c[1]] = 'light_gray_stained_glass' if round(P[c][0]) % 4 else 'smooth_stone'
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n in inner-back: col(n, 1, 4, 'white_concrete')
    # 屋上。塔屋と機械を、短い辺の向きの列に置く
    core = cells
    for _ in range(4): core = core-edge(core)
    for c in core:
        f = (P[c][0]-s0)/L
        if .52 < f < .6: V[c[0], h+1, c[1]] = 'light_gray_concrete' if (c[0]//2+c[1]//3) % 3 else 'white_concrete'
        elif .36 < f < .47 and round(P[c][1]) % 4: V[c[0], h+1, c[1]] = 'polished_deepslate_slab[type=bottom]'
        elif .61 < f < .72: col(c, h+1, h+3, WALL)
def porch(cells):
    """東の正面の車寄せ。とがった灰色の屋根"""
    x1 = {}
    for x, z in cells: x1[z] = max(x, x1.get(z, 0))
    zs = sorted(x1); 
    for x, z in cells:
        col((x, z), 1, 6, 'air'); V[x, 0, z] = 'polished_deepslate'; V[x, 6, z] = 'gray_concrete' if (x, z) in edge(cells) else 'light_gray_concrete'
    for z in zs[4:-3:9]: x = min(a for a, b in cells if b == z); col((x, z), 1, 5, 'polished_blackstone_wall[up=true,north=none,east=none,south=none,west=none]')
def plaza(cells, ground):
    """西側のふれあい広場。人工芝と、白い大きな屋根"""
    turf = {c for c in area(TURF) if ground(c)}
    for c in turf: V[c[0], 0, c[1]] = 'smooth_stone' if c in edge(turf) else 'green_concrete' if (c[0]-c[1]//4)//6 % 2 else 'green_terracotta'
    e = edge(cells); posts = sorted(e)[::9]
    for c in cells: col(c, 1, 5, 'air'); V[c[0], 0, c[1]] = 'polished_andesite'; V[c[0], 6, c[1]] = 'white_concrete' if c in e else 'smooth_quartz'
    for c in posts: col(c, 1, 5, 'andesite_wall[up=true,north=none,east=none,south=none,west=none]')
    return turf
