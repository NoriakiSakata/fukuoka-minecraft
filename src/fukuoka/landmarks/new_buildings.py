"""PLATEAU(2024年度)のあとに完成した建物。landmarks/hakata/station.py から使う。
西日本シティビル(2026年3月竣工): 敷地の面積、階数、高さ59.7mは公表値。輪郭は敷地から、壁の割り付けは写真からの推定。
明治公園(2026年8月開園): 店舗棟の形と芝生の位置は福岡市の平面図、4階建てと立体園路の総延長226mは公表値。階の高さ、園路の道筋と高さは推定。
名前、ロゴ、店、置かれた美術作品は作らない。"""
import math, random
from fukuoka.city import build as C
from fukuoka.source.analyze import W
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
GG, LB, LG = 'gray_stained_glass', 'light_blue_stained_glass', 'light_gray_stained_glass'
TILE, SOFFIT = 'stripped_oak_wood', 'stripped_spruce_wood'
BANK, PARK = (4325, 840), (4265, 910)         # 敷地の中の1点
edge = lambda cells: {c for c in cells if any((c[0]+a, c[1]+b) not in cells for a, b in NB4)}
def lot(g, s):
    """道路に囲まれた敷地"""
    q, S = [s], {s}
    while q:
        x, z = q.pop()
        for a, b in NB4:
            n = (x+a, z+b)
            if n not in S and g[n[1]*W+n[0]] not in (C.ROAD, C.BRIDGE): S.add(n); q.append(n)
        assert len(S) < 7000
    return S
def shrink(cells, n):
    for _ in range(n): cells = cells-edge(cells)
    return cells
def rounded(cells, r):
    """角を丸める"""
    core = shrink(cells, r); D = [(a, b) for a in range(-r, r+1) for b in range(-r, r+1) if a*a+b*b <= r*r+1]
    return {(x+a, z+b) for x, z in edge(core) for a, b in D} & cells | core
def col(V, c, y0, y1, b):
    for y in range(y0, y1+1): V[c[0], y, c[1]] = b

def bank(V, g, keep):
    A = lot(g, BANK); S = A-keep; T = rounded(shrink(A, 1), 9); e = edge(T); TOP = 57
    ne = (max(x for x, z in T), min(z for x, z in T)); far = lambda c: math.hypot(c[0]-ne[0], c[1]-ne[1])
    low = lambda c: 5+max(0, round(4*(1-far(c)/40)))                 # 北東の角へ向かって、軒下が高くなる
    G = {c for c in shrink(T, 3) if far(c) > 27}-keep                 # 1階。北東は広場にする
    for c in S: V[c[0], 0, c[1]] = 'polished_diorite' if c[0] % 6 and c[1] % 6 else 'smooth_stone'
    for c in edge(G):
        t = c[0]+c[1]; col(V, c, 1, low(c), LG if t % 6 else 'polished_deepslate')
    for c in T:
        V[c[0], low(c)+1, c[1]] = 'ochre_froglight' if c not in G and c[0] % 5 == 0 and c[1] % 5 == 0 else SOFFIT
        V[c[0], TOP, c[1]] = 'smooth_stone'
    for x, z in ((ne[0]-9, ne[1]+22), (ne[0]-22, ne[1]+9), (ne[0]-11, ne[1]+11)):
        for a in (0, 1):
            for b in (0, 1): col(V, (x+a, z+b), 1, low((x+a, z+b)), TILE)
    R = [T, shrink(T, 1), shrink(T, 2)]; e1, e2 = edge(R[1]), edge(R[2])
    for x, z in e:
        out = [(a, b) for a, b in NB4 if (x+a, z+b) not in T]; t = z if out[0][0] else x; inn = (x-out[0][0], z-out[0][1]); b0 = low((x, z))+1
        for y in range(b0, 61):
            if 35 <= y <= 38: V[x, y, z] = 'air'; continue          # 9階の切れ込み
            if y in (b0, 34, 39, 60): V[x, y, z] = TILE; continue
            tile = t % 5 == 0 if y < 34 and (y < 20 or t % 10) else t % 5 in (0, 1)
            if tile or len(out) > 1 or inn not in e1: V[x, y, z] = TILE if tile else GG
            elif t % 5 == 4: V[x, y, z] = 'air'; V[inn[0], y, inn[1]] = GG          # のこぎり状のへこみ
            else: V[x, y, z] = 'gray_concrete' if (y-b0) % 4 == 0 else LB if t % 5 == 2 else GG
    for c in T-shrink(T, 4): V[c[0], 34, c[1]] = V[c[0], 39, c[1]] = 'smooth_stone' if c not in e else TILE
    for c in e2: col(V, c, 35, 38, LG if (c[0]+c[1]) % 6 else 'black_concrete')
    for c in shrink(T, 12): V[c[0], 60, c[1]] = 'light_gray_concrete'
    for c in edge(shrink(T, 12)): col(V, c, 58, 60, 'light_gray_concrete')
    ring = S-shrink(A, 1)                                              # 歩道ぞいの植え込み。入口は空ける
    for c in ring:
        if c not in T and (c[0]+c[1]) % 14 < 8 and far(c) > 20: V[c[0], 0, c[1]] = 'grass_block'; V[c[0], 1, c[1]] = 'azalea_leaves[persistent=true]' if (c[0]*7+c[1]) % 4 else 'flowering_azalea_leaves[persistent=true]'
    return S, T

def walkway(put, P):
    """立体園路と大階段。公式の写真と全体図の形に合わせる。高さは床の上面で表し、地面は1、半ブロックきざみ。
    東と南は高さ6で、店舗棟の2階とつながる。西は南から北へ上って高さ9になり、3階とつながる。大階段は9から踊り場の5を通って地面へ下りる"""
    RAIL = 'iron_bars[north=true,south=true,east=true,west=true]'
    low, high = {}, {}
    def path(M, pts):
        """pts: (x, z, 半分の幅, 高さ)。間は直線でつなぐ"""
        q = [tuple(a+(b-a)*i/20 for a, b in zip(p, r)) for p, r in zip(pts, pts[1:]) for i in range(21)]
        for z in range(884, 944):
            for x in range(4246, 4288):
                d, h = min((math.hypot(x+.5-a, z+.5-b)-w, h) for a, b, w, h in q)
                if d <= 0 and P(x, z) and (x, z) not in M: M[x, z] = math.floor(h*2+.01)/2
        return sum(math.dist(p[:2], r[:2]) for p, r in zip(pts, pts[1:]))
    east = [(4280.8+.9*math.sin((z-885)/7), z, 2.7+.5*math.sin((z-885)/5), 6) for z in range(885, 921, 3)]
    south = [(4266.5+14.3*math.cos(t/20*math.pi), 920+15.6*math.sin(t/20*math.pi), 2.8+.7*math.sin(t/20*math.pi), 6) for t in range(21)]
    west = [(4252.2, 918, 2.7, 6), (4251.7, 906, 2.7, 9), (4251.7, 886, 2.7, 9)]
    L = path(low, east+south+west)
    # 大階段: 上の段、踊り場、下の段。上は幅17、芝生の側へまっすぐ細くなって下は幅4の、三角の形
    span = lambda x: range(889+round(2*(x-4255)/17), 906-round(11*(x-4255)/17))
    for i in range(8):
        for z in span(4255+i): low[4255+i, z] = 8.5-i/2
    for x in (4263, 4264, 4265):
        for z in range(889, span(x).stop): low[x, z] = 5
        for z, h in ((888, 5), (887, 5.5), (886, 6), (885, 6)): low[x, z] = h      # 踊り場から店舗棟の2階へ
    for i in range(7):
        for z in span(4266+i): low[4266+i, z] = 4.5-i/2
    L += path(low, [(4264.5, 899, 1.8, 5), (4263, 905, 1.8, 5), (4260.5, 911, 1.8, 5.5), (4258.5, 916, 1.8, 5.5), (4256.5, 921, 1.8, 6), (4254.5, 925, 1.8, 6)])       # 芝生の西を回る低い園路
    for x in (4260, 4261, 4262):                                       # 南西の出入口。階段で地面へ
        for z in range(937, 943): low.setdefault((x, z), 6)
    for i in range(9):
        for z in (940, 941, 942): low[4259-i, z] = 5.5-i/2
    for x in range(4249, 4270):                                        # 高い園路から3階へ渡る橋
        for z in (885, 886, 887):
            if P(x, z): high[x, z] = 9
    for z in (885, 886, 887):
        for x in range(4246, 4256): low.pop((x, z), None)
    L += 32+18
    free = {(4273, z) for z in range(889, 900)} | {(4250, z) for z in (940, 941, 942)} | {(x, 884) for x in range(4263, 4266)} | {(x, 884) for x in range(4277, 4286)}
    for M, other, free in ((low, high, free), (high, low, {(4267, 884), (4268, 884)})):
        for (x, z), h in M.items():
            n = math.floor(h); half = h % 1 == .5; rail = False
            for a, b in NB4:
                k = (x+a, z+b)
                if k not in free and not any(k in m and abs(m[k]-h) <= 1 for m in (M, other)): rail = True
            if n > 1: put(x, n-1, z, 'white_concrete' if rail else 'polished_diorite')
            for y in range(n, n+3):
                if M is high or not (x, z) in high or y < 8: put(x, y, z, 'air')
            if half: put(x, n, z, 'white_concrete' if rail else 'polished_diorite_slab[type=bottom]')
            if rail: put(x, n+half, z, RAIL)
            if rail and M is low and 4255 <= x <= 4272 and z in span(x):  # 大階段の柵は両側だけ。段の上に直接立てる
                for y in range(n, n+1+half): put(x, y, z, RAIL)
    for x in (4267, 4268): put(x, 9, 884, 'air'); put(x, 8, 884, 'polished_diorite')
    # 斜めの白い柱を2本ずつ
    def legs(x, z, h, a, b):
        for o in (-1, 1):
            for y in range(1, math.floor(h)-1):
                k = 1 if y <= h/2 else 0; q = (x+a*o*(1+k), z+b*o*(1+k))
                if P(*q) and not (q in low and low[q] < y+2): put(q[0], y, q[1], 'white_concrete')
    for z in range(890, 920, 7): legs(4281, z, 6, 0, 1)
    for t in range(2, 20, 4):
        a = t/20*math.pi; legs(int(4266.5+14.3*math.cos(a)), int(920+15.6*math.sin(a)), 6, 1 if 6 < t < 14 else 0, 0 if 6 < t < 14 else 1)
    for z in range(888, 919, 6): legs(4251, z, low.get((4251, z), 6), 0, 1)
    for x, z in ((4258, 892), (4258, 898), (4264, 891), (4264, 896), (4258, 903), (4262, 908), (4259, 915)): legs(x, z, low.get((x, z), 5), 0, 1)
    for x, z in ((4258, 886), (4268, 886)): [put(x, y, z, 'white_concrete') for y in range(1, 8)]
    for x in range(4256, 4277):                                        # 階段の下と、わきの植え込み
        for z in range(886, 902):
            if P(x, z) and (low.get((x, z), 0) >= 6.5 and (x, z) not in high or math.hypot(x-4274.5, z-896.5) < 3 and (x, z) not in low):
                put(x, 0, z, 'grass_block'); put(x, 1, z, 'azalea_leaves[persistent=true]' if (x*7+z*3) % 5 < 2 else 'fern')
    return {**low, **high}, L

def park(V, g, keep, tree):
    S = lot(g, PARK)-keep; rnd = random.Random(8); sx = lambda z: round(-(z-880)*.045); put = lambda x, y, z, b: V.__setitem__((x+sx(z), y, z), b)
    P = lambda x, z: (x+sx(z), z) in S
    for c in S: col(V, c, 1, 19, 'air'); V[c[0], 0, c[1]] = 'polished_diorite' if (c[0]*3+c[1]*5) % 11 else 'andesite'
    lawn = {(x, z) for z in range(896, 930) for x in range(4256, 4281) if abs((x-4268)/(7+min(1, (z-896)/14)*4))**2.3+abs((z-913)/15.5)**2.3 <= 1 and P(x, z)}
    for x, z in lawn: put(x, 0, z, 'grass_block')
    for z in range(852, 945):                                          # 縁の木立
        for x in range(4246, 4289):
            if P(x, z) and not (P(x-2, z) and P(x+2, z)) and 886 < z < 928: put(x, 0, z, 'grass_block'); put(x, 1, z, 'azalea_leaves[persistent=true]' if rnd.random() < .7 else 'fern')
    # --- 店舗棟: 市の平面図の、西へ伸びる曲がった形。4階建てと屋上
    shape = {(x, z) for z in range(851, 882) for x in range(4252, 4285) if P(x, z) and P(x+1, z) and P(x, z-1) and math.hypot(x-4257, z-861) > 13 and (z > 872 or x > 4266) and not (z < 856 and x < 4270)}
    F = [shape, shape, {c for c in shrink(shape, 1) if c[0] >= 4264}, {c for c in shrink(shape, 2) if c[0] >= 4265}]
    for k, cs in enumerate(F):
        y0 = k*4+1; e = edge(cs); slab = {c for c in shape if c[0] >= 4263} if k >= 1 else cs
        for x, z in cs:
            for y in range(y0, y0+4): put(x, y, z, 'air')
        for x, z in e:
            for y in range(y0, y0+3): put(x, y, z, 'white_concrete' if (x+z) % 7 == 0 else LG)
        for x, z in (shape if k == 0 else slab): put(x, y0+3, z, 'white_concrete' if (x, z) in edge(shape) else 'smooth_stone')
        if k == 0: continue
        for x, z in cs:                                                # 上の階は縁に木の床と緑
            if (x, z) not in e and (x+z) % 6 == 0 and x % 3 == 0: put(x, y0+2, z, 'air')
        for x, z in slab-cs:
            if (x, z) in edge(slab) and z < 880: put(x, y0, z, 'iron_bars[north=true,south=true,east=true,west=true]')
            elif rnd.random() < .12 and z < 879: put(x, y0, z, 'azalea_leaves[persistent=true]')
    for x, z in shape:                                                 # 2階の床の高さを、輪の床(y=5)にそろえる
        put(x, 5, z, 'smooth_stone') if (x, z) not in edge(shape) else None
    west = {c for c in shape if c[0] < 4263}
    for x, z in west:                                                  # 西の低い所の屋根は、開けた庭
        for y in range(5, 13): put(x, y, z, 'air')
        put(x, 5, z, 'grass_block' if (x+z) % 5 else 'smooth_stone')
        if (x, z) in edge(shape) and z < 881: put(x, 6, z, 'iron_bars[north=true,south=true,east=true,west=true]')
    roof = {c for c in shape if c[0] >= 4263}
    for x, z in roof:
        put(x, 16, z, 'white_concrete' if (x, z) in edge(roof) else 'grass_block' if z < 872 else 'smooth_stone'); put(x, 17, z, 'iron_bars[north=true,south=true,east=true,west=true]' if (x, z) in edge(roof) and not (z == 881 and x >= 4281) else 'air')
        if (x, z) in shrink(roof, 2) and z < 870 and rnd.random() < .25: put(x, 17, z, 'azalea_leaves[persistent=true]')
    # --- 南の外階段: 2階(y5)→3階(y8)→4階(y12)→屋上(y16)
    for x in range(4250, 4286):
        for z in (882, 883, 884):
            if P(x, z): put(x, 5, z, 'smooth_stone'); [put(x, y, z, 'air') for y in range(6, 22)]
    y = 5
    for x0, n in ((4263, 3), (4270, 4), (4278, 4)):
        for i in range(n):
            y += 1
            for z in (882, 883): put(x0+i, y, z, 'smooth_quartz_stairs[facing=east]')
            put(x0+i, y+1, 884, 'iron_bars[east=true,west=true]'); put(x0+i, y, 884, 'white_concrete')
        for x in range(x0+n, x0+n+(4 if n == 3 else 4 if x0 == 4270 else 3)):
            for z in (882, 883): put(x, y, z, 'smooth_stone')
            put(x, y, 884, 'white_concrete'); put(x, y+1, 884, 'iron_bars[east=true,west=true]')
            for z in (880, 881):
                if y == 16 or x < x0+n+2: [put(x, q, z, 'air') for q in range(y+1, y+4)]; put(x, y, z, 'smooth_stone')
    for x in range(4252, 4286):
        if P(x, 885): put(x, 5, 885, 'white_concrete'); put(x, 6, 885, 'iron_bars[east=true,west=true]')
    deck, L = walkway(put, P)
    for x in range(4266, 4270):                                        # 1階の入口
        for y in (1, 2, 3): put(x, y, 881, 'air')
    for x in range(4252, 4286, 8):
        if P(x, 884): [put(x, q, 884, 'white_concrete') for q in range(1, 5)]
    # --- 地下駐輪場の入口の小屋と、南東の花壇の門
    for z in range(931, 941):
        for x in range(4267, 4274):
            if P(x, z):
                wall = x in (4267, 4273) or z in (931, 940)
                for y in (1, 2): put(x, y, z, (LG if (x+z) % 4 else 'white_concrete') if wall and not (z == 940 and 4269 <= x <= 4271) else 'air')
                put(x, 3, z, 'light_gray_concrete')
    for i, (x, z) in enumerate((x, z) for z in range(938, 947, 2) for x in range(4277, 4287, 3)):
        if P(x, z):
            for y in range(1, 2+i % 3): put(x, y, z, 'white_concrete')
            put(x, 2+i % 3, z, 'flowering_azalea_leaves[persistent=true]')
    # --- 木: 位置は推定。園路にはかけない
    path = {(x+sx(z)+a, z+b) for x, z in deck for a in (-1, 0, 1) for b in (-1, 0, 1)} | {(x+sx(z), z) for x, z in shape}
    def grow(x, z, kind):                                              # 葉は空気のマスに置けないので、いったん空ける
        gap = [k for a in range(-5, 6) for b in range(-5, 6) if (x+a, z+b) not in path for k in [(x+a, y, z+b) for y in range(1, 16)] if V.get(k) == 'air']
        for k in gap: del V[k]
        tree(x, z, kind, rnd)
        for k in gap: V.setdefault(k, 'air')
    last = []
    for x, z in sorted(lawn, key=lambda c: rnd.random()):
        if 4260 < x < 4277 and 902 < z < 925 and all(math.dist((x, z), p) >= 9 for p in last) and len(last) < 9: last.append((x, z)); grow(x+sx(z), z, 'small')
    for x, z in ((4252, 856), (4258, 862), (4253, 868)):
        if P(x, z): grow(x+sx(z), z, 'broad')
    return S, L
