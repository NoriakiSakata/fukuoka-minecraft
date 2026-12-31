"""天神中央公園の、アクロス福岡の南に広がる広場。園路、石の格子、石の柱、小屋の位置は図面(plan.py)、木のある範囲は航空写真、形と色は写真から決めた。
売店は、県の資料(令和8年)で「売店跡地」になっているので建てない。南東の木立は、建物のデータでは高さ14mの建物になっているが、航空写真と写真では大きな木。
木の種類の割り当てと1本ずつの場所、ベンチの数、街灯の形の細部、地下駐車場の深さは推定。店名とマークは出さない"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, SIDE, V, col, dist, edge, fence, sign
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.landmarks.tenjin_central_park import plan as P
from fukuoka.landmarks.tenjin_central_park.fountain import fountain
from fukuoka.source.analyze import W
from fukuoka.streets.common import area
GONE, WOOD = ('51d2c71f', '0bfabec8'), '832a852f'                          # 売店の跡と、建物ではなく木立だった所
HUTS, WC, OFFICE, SHELTER, BOXES = ('71d4ffc3', '214a22d5', '60b81c91', 'ed3ac6c0', '1fd05617'), '82d1a01b', 'a1a7aa94', 'de7b2564', ('c974b895', '0d63219a', '360043d2')
STATUS = [dict(name='天神中央公園', level='photo', ids=(*HUTS, WC, OFFICE, SHELTER, *BOXES, *GONE, WOOD), move=(60, 30))]      # 作り込みの地図(render/progress.py)の記録
leaf = lambda n: n+'[persistent=true]'
near = lambda c, r=1: [(c[0]+a, c[1]+b) for a in range(-r, r+1) for b in range(-r, r+1)]
BACK = dict(east='west', west='east', north='south', south='north')

def site(g, by, taken):
    """公園の敷地と、川ぞいの岸"""
    mine = set().union(*(by[i]['cells'] for i in (*HUTS, WC, OFFICE, SHELTER, *BOXES, *GONE, WOOD)))
    ok = lambda c: c in mine or c not in taken and (g[c[1]*W+c[0]] == C.PARK or g[c[1]*W+c[0]] == C.LOT and P.uv(c)[0] > 408 and P.uv(c)[1] < 992)
    q = [P.at(750, 600)]; S = set(q); bank = {}
    while q:
        c = q.pop()
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n not in S and 2820 < n[0] < 3005 and 608 < n[1] < 792 and ok(n): S.add(n); q.append(n)
    for x, z in S:
        if any(g[(z+b)*W+x+a] == C.WATER for a, b in NB4): bank[x, z] = 1
    return S, set(bank)
def paving(S):
    """地面。石の格子、園路、土と草"""
    lawn, grass, cells = P.poly(P.LAWN), area(P.GRASS), lambda *q: P.poly(*q) & S; way = set()
    ring = {c for c, d in dist(S, lawn & S).items() if c not in lawn and d <= 5.6}
    line = lambda ps, r: {c for a, b in zip(ps, ps[1:]) for i in range(41) for c in near(P.at(a[0]+(b[0]-a[0])*i/40, a[1]+(b[1]-a[1])*i/40), 3) if abs(complex(*P.uv(c))-complex(a[0]+(b[0]-a[0])*i/40, a[1]+(b[1]-a[1])*i/40)) < r*P.M}
    river = (line(P.RIVER, 1.5) | set().union(*(line(l, 1.3) for l in P.LINKS))) & S
    noise = lambda c: math.sin(c[0]*.31+c[1]*.17)+math.sin(c[1]*.41-c[0]*.12)+((c[0]*7919+c[1]*104729) % 97)/97
    for c in S:                                                            # 木の下は、踏まれた土に草がまだらに残る
        V[c[0], 0, c[1]] = 'grass_block' if c in grass or noise(c) > 1.05 or c in lawn and noise(c) > .35 else 'packed_mud' if (c[0]*31+c[1]*17) % 6 else 'coarse_dirt'
    tone = lambda c: 'smooth_stone' if (c[0]*13+c[1]*29) % 9 < 2 else 'white_terracotta'
    for c in ring: V[c[0], 0, c[1]] = tone(c)
    for c in river-ring: V[c[0], 0, c[1]] = 'white_terracotta' if (c[0]*5+c[1]*3) % 4 else 'light_gray_terracotta'
    way |= ring | river; west, sw, diag = cells(P.WEST, P.W_), cells(P.SW, P.W_), cells(P.DIAG)
    corner = {c for c in S if abs(complex(*P.uv(c))-complex(414, 972)) < 17.8*P.M}
    for c in diag | west | sw: V[c[0], 0, c[1]] = tone(c)
    for c in corner:                                                       # 北西の角の、扇の形の石畳
        r = abs(complex(*P.uv(c))-complex(414, 972))/P.M; V[c[0], 0, c[1]] = 'polished_andesite' if r > 16.8 or 13 < r < 14 or 10.4 < r < 11.4 else tone(c)
    for c in west:
        if abs(P.uv(c)[0]-800) < 3: V[c[0], 0, c[1]] = 'polished_andesite'
    north = {c for c in S if P.uv(c)[0] < 462} | cells(P.SQUARES)
    for c in north-ring-corner-diag:
        u, v = P.uv(c); V[c[0], 0, c[1]] = 'smooth_stone' if (u-419) % 20.9 < 15.6 and (v-372) % 21.1 < 15.8 else 'polished_andesite'
    for c in cells(P.SHOP): V[c[0], 0, c[1]] = 'andesite'
    return lawn, ring, river, way | west | sw | diag | corner | north | cells(P.SHOP), corner

def hut(cells, S):
    """地下駐車場へ下りる階段の小屋。明るいタイルの箱に、段と手すりの付いた入口"""
    x0, x1 = min(c[0] for c in cells), max(c[0] for c in cells); z0, z1 = min(c[1] for c in cells), max(c[1] for c in cells); box = {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1) if len(cells) > .8*(x1-x0+1)*(z1-z0+1) or (x, z) in cells}
    wall = edge(box); mid = complex(2908, 688); inner = box-wall
    for c in box:
        for y in range(1, 5): V[c[0], y, c[1]] = ('calcite' if y % 2 else 'white_terracotta') if c in wall else 'air' if y < 4 else 'white_terracotta'
        V[c[0], 0, c[1]] = 'smooth_stone'; V[c[0], 5, c[1]] = 'air'
        if c in wall: V[c[0], 5, c[1]] = 'smooth_stone_slab[type=bottom]'
    doors = [(abs(complex(*c)-mid), c, d) for c in wall for d, (a, b) in SIDE.items() if (c[0]+a, c[1]+b) not in box and (c[0]-a, c[1]-b) in inner and all((c[0]+a*k, c[1]+b*k) in S for k in (1, 2, 3))]
    _, (x, z), d = min(doors); a, b = SIDE[d]
    for y in (1, 2): V[x, y, z] = 'air'
    V[x, 3, z] = 'gray_concrete'; V[x+a, 0, z+b] = 'smooth_stone'
    p, q = min(inner, key=lambda c: -abs(complex(*c)-complex(x, z))); V[p, 3, q] = 'ochre_froglight'
    for s in (-1, 1): V[x+a+b*s, 1, z+b+a*s] = fence('iron_bars', {d, BACK[d]})
    return box | {(x+a*k, z+b*k) for k in (1, 2, 3)}
def toilet(by, S):
    """公衆トイレ。クリーム色の壁、反った黒い屋根、水色の鉄の枠"""
    R = P.poly(((685, 283), (738, 283), (738, 314), (685, 314))) & S; e = edge(R); us = lambda c: P.uv(c)[0]; hall = {c for c in R if abs(us(c)-712) < 6}
    for c in by['cells']: col(c, 1, 5, 'air')
    for c in R:
        V[c[0], 0, c[1]] = 'smooth_stone'; col(c, 1, 3, 'calcite' if c in e and c not in hall or c not in hall and abs(abs(us(c)-712)-8.5) < 3 else 'air')
    for s in (-1, 1):                                                      # 通り抜けの両がわに、入口と洗面台
        c = min(R-e-hall, key=lambda c: abs(complex(*P.uv(c))-complex(712+s*9, 298))); x, z = c
        for n in near(c):
            if n in R-e and abs(us(n)-712) < 14: col(n, 1, 2, 'air')
        far = min(R-e, key=lambda c: abs(complex(*P.uv(c))-complex(712+s*21, 290))); V[far[0], 1, far[1]] = 'water_cauldron[level=3]'
    big = {n for c in R for n in near(c)} & S
    for c in big:
        t = abs(us(c)-712)/P.M; y, k = (4, 'bottom') if t > 4.2 else (5, 'bottom') if t > 1.8 else (5, 'top')
        V[c[0], y, c[1]] = f'deepslate_tile_slab[type={k}]'
        if y == 5 and c in e-hall: V[c[0], 4, c[1]] = 'calcite'
    lit = min(hall, key=lambda c: abs(complex(*P.uv(c))-complex(712, 298))); V[lit[0], 4, lit[1]] = 'ochre_froglight'
    for u in (704, 720):
        for v in (276, 321):
            c = P.at(u, v)
            if c in S: col(c, 1, 6, 'light_blue_concrete')
    for v in (276, 321):
        for u in range(704, 721, 2): c = P.at(u, v); V[c[0], 7, c[1]] = 'light_blue_concrete' if c in S else V.get((c[0], 7, c[1]), 'air')
    return big | {P.at(712+a, v) for a in range(-8, 9, 3) for v in range(268, 332, 3)}
def office(cells):
    """管理事務所。茶色い壁の2階建て。中と、外の階段は作らない"""
    e = edge(cells)
    for c in cells:
        for y in range(1, 7): V[c[0], y, c[1]] = 'air' if c not in e else 'light_gray_stained_glass' if y in (2, 5) and (c[0]+c[1]) % 4 == 0 else 'packed_mud'
        V[c[0], 0, c[1]] = 'smooth_stone'; V[c[0], 7, c[1]] = 'gray_concrete' if c in e else 'smooth_stone'
        if c not in e: V[c[0], 4, c[1]] = 'smooth_stone'
def shelter(cells, S):
    """ガラスの丸い屋根が3つ並ぶ休憩所"""
    us = {c: (c[0]+.5)*.967-(c[1]+.5)*.255 for c in cells}; lo, hi = min(us.values()), max(us.values()); w = (hi-lo+.01)/3; e = edge(cells)
    for c in cells:
        t = (us[c]-lo) % w/w; top = 4 if .28 < t < .72 else 3; col(c, 1, 5, 'air'); V[c[0], 0, c[1]] = 'polished_andesite'; V[c[0], top, c[1]] = 'light_gray_stained_glass' if .1 < t < .9 else 'gray_concrete'
        if top == 4 and c in e: V[c[0], 3, c[1]] = 'iron_bars[north=false,east=true,south=false,west=true]'
        if t <= .1 and c in e or c in (max(cells, key=lambda q: us[q]), min(cells, key=lambda q: us[q])): col(c, 1, 2, 'polished_deepslate_wall[up=true,north=none,east=none,south=none,west=none]'); V[c[0], 3, c[1]] = 'gray_concrete'
    mid = sorted(cells-e, key=lambda q: us[q])
    for c in mid[2:-2:2]: V[c[0], 1, c[1]] = 'spruce_slab[type=bottom]'
def ramps(S):
    """地下駐車場の入口と出口。道路からゆるく下り、シャッターで終わる。まわりはタイルの低い壁"""
    out = set()
    for ps in P.RAMPS:
        R = P.poly(ps, P.S_) & S; far = max(P.uv(c)[0] for c in R); gate = {c for c in R if far-P.uv(c)[0] < 5.3}; D = dist(R, gate); top = max(D.values())
        for c in R:
            t = min(8, int(D[c]/max(3, (top-3)/8.4))); y = -((t+1)//2); half = t % 2; x, z = c      # 半マスずつ下りる
            for k in range(y+1, 1): V[x, k, z] = 'air'
            V[x, y-1, z] = 'smooth_stone'; V[x, y, z] = ('smooth_stone_slab[type=bottom]' if half else 'green_terracotta')
            if D[c] > top-1.6:
                for k in range(y+1, 1): V[x, k, z] = 'light_gray_concrete' if k < 0 else 'gray_concrete'
        for c in {n for c in R for n in near(c)}-R:
            if c not in S or far-P.uv(c)[0] < 2: continue
            d = min((D[n] for n in near(c) if n in D), default=0); low = -min(4, int(d/max(3, (top-3)/8.4))//2+1)-1
            col(c, low, 0, 'white_terracotta'); V[c[0], 1, c[1]] = 'white_terracotta'; V[c[0], 2, c[1]] = 'polished_andesite_slab[type=bottom]'; out.add(c)
        out |= R
    return out
def lamp(c):
    """茶色い柱に、左右へ張り出す街灯"""
    x, z = c; col(c, 1, 4, fence('dark_oak_fence', ())); V[x, 5, z] = fence('dark_oak_fence', ('east', 'west')); V[x, 6, z] = fence('dark_oak_fence', ())
    for a, d in ((1, 'west'), (-1, 'east')): V[x+a, 5, z] = fence('dark_oak_fence', (d,)); V[x+a, 4, z] = 'lantern[hanging=true]'
def pillar(c, light=True):
    """旧県庁の門柱に似せた、角ばった石の柱と、つり下げた灯り"""
    x, z = c; V[x, 1, z] = 'polished_andesite'; col(c, 2, 4, 'andesite'); V[x, 5, z] = 'chiseled_stone_bricks'; V[x, 6, z] = 'smooth_stone_slab[type=bottom]'
    if light: V[x+1, 4, z] = fence('dark_oak_fence', ('west',)); V[x+1, 3, z] = 'lantern[hanging=true]'
def bench(c, look, free):
    """木のベンチ。lookの方を向いて座る"""
    a, b = SIDE[look]; cs = [(c[0]+b*k, c[1]+a*k) for k in (-1, 0, 1)]
    if all(free(q) for q in cs):
        for x, z in cs: V[x, 1, z] = f'spruce_stairs[facing={BACK[look]}]'
        return 1
    return 0

def trees(S, way, lawn, grass, keep, free, rnd):
    """木。川ぞいは桜、アクロスの前はケヤキ、ほかはクスノキ。南東の木立は特に大きい"""
    def grow(c, h, r, kinds, gap):
        if any(math.dist(c, q) < gap for q in put) or not all(free(n) for n in near(c)): return 0
        kind = rnd.choice(kinds); street_tree(*c, h, r, kind, rnd, keep)
        for x, z in near(c, r):                                            # 葉の上へ突き出た枝は切る
            for y in range(h-1, h+8):
                if V.get((x, y, z), '').startswith('dark_oak_fence'): V[x, y, z] = leaf(kind) if y == h-1 else 'air'
        V[c[0], 0, c[1]] = 'rooted_dirt'; put.append(c)
        if h > 13: col(c, 1, 6, 'oak_log[axis=y]')
        return 1
    put, n = [], dict(桜=0, ケヤキ=0, クスノキ=0, 大木=0); big = P.poly(((1190, 480), (1280, 480), (1240, 380), (1330, 300), (1470, 350), (1290, 490), (1190, 560)))
    for c in P.PLANTERS: n['ケヤキ'] += grow(c, 9+rnd.randrange(2), 4, ('azalea_leaves', 'oak_leaves'), 4)
    cs = sorted(S-way-grass); rnd.shuffle(cs)
    for c in cs:
        if c[0] > 2958 and c[1] > 744: n['大木'] += grow(c, 14+rnd.randrange(3), 6, ('dark_oak_leaves', 'oak_leaves'), 8.5)
    for c in cs:
        u, v = P.uv(c)
        if v < 392 and u < 1165: n['桜'] += grow(c, 7+rnd.randrange(3), 4, ('cherry_leaves',)*5+('oak_leaves',), 6.8)
        elif u < 600 and c not in lawn or c in lawn and u < 560: n['ケヤキ'] += grow(c, 9+rnd.randrange(3), 4, ('azalea_leaves', 'oak_leaves', 'azalea_leaves'), 7.2)
        elif not (c[0] > 2958 and c[1] > 744): n['クスノキ'] += grow(c, 9+rnd.randrange(4), rnd.choice((4, 4, 5)), ('oak_leaves', 'oak_leaves', 'dark_oak_leaves', 'azalea_leaves'), 7.4)
    return n

def central_park(B, g):
    by = {b['id'][5:13]: b for b in B}; taken = {c for b in B for c in b['cells']}; rnd = random.Random(1989); before = set(V)
    S, bank = site(g, by, taken); S -= {(x, z) for x, y, z in before if y in (0, 1)}      # アクロス福岡の池や生け垣は、そのまま残す
    lawn, ring, river, way, corner = paving(S); grass = area(P.GRASS); used = set()
    for i in (*GONE, WOOD, *BOXES):
        for c in by[i]['cells']: col(c, 1, max(by[i]['h'], 6), 'air')
    water = fountain(S); apron = P.poly(P.APRON, P.F_) & S; way |= apron
    for i in HUTS:
        for c in by[i]['cells']: col(c, 5, max(5, by[i]['h']), 'air')
        used |= hut(by[i]['cells'], S)
    used |= toilet(by[WC], S); office(by[OFFICE]['cells']); shelter(by[SHELTER]['cells'], S); used |= by[OFFICE]['cells'] | by[SHELTER]['cells']
    for i in BOXES:                                                        # 白い小さな箱(電気の設備や駐車場の詰め所)
        for c in by[i]['cells']: col(c, 1, 2, 'white_concrete'); V[c[0], 3, c[1]] = 'smooth_stone_slab[type=bottom]'; used.add(c)
    used |= ramps(S); solid = lambda c: (c[0], 1, c[1]) in V and V[c[0], 1, c[1]] != 'air'
    free = lambda c: c in S and c not in used and c not in water and not solid(c)
    # 川の岸の柵。石の柱の間に、茶色い格子
    rail = bank & S
    for i, (x, z) in enumerate(sorted(rail, key=lambda c: (c[1], c[0]))):
        on = {d for d, (a, b) in SIDE.items() if (x+a, z+b) in rail}
        V[x, 1, z] = 'polished_andesite' if z % 4 == 0 else fence('dark_oak_fence', on); V[x, 0, z] = 'smooth_stone'
        if z % 4 == 0: V[x, 2, z] = 'smooth_stone_slab[type=bottom]'
    for c in P.PILLARS:
        if free(c): pillar(c)
    for a, b in ((P.at(452, 326), P.at(452, 296)), (P.at(1378, 336), P.at(1378, 364))):      # 北東と南東の出入口の門柱
        for c in (a, b):
            if free(c): pillar(c, False)
    for x, y, r0, r1 in P.ARCS:                                            # 丸い石のベンチ
        o = complex(P.S_[0]+x*.3, P.S_[1]+y*.3)
        for c in near(P.at(o.real, o.imag), 4):
            w = complex(*P.uv(c))-o; t = math.degrees(math.atan2(w.imag, w.real)) % 360
            if 2 <= abs(w)/P.M < 3.1 and (t-r0) % 360 < r1-r0 and free(c): V[c[0], 1, c[1]] = 'smooth_stone_slab[type=bottom]'
    for c in P.LAMPS:
        if all(free(n) for n in ((c[0]-1, c[1]), c, (c[0]+1, c[1]))): lamp(c)
    for x, z in P.TABLES:                                                  # 石のテーブルと腰かけ
        if all(free(n) for n in near((x, z))):
            V[x, 1, z] = 'polished_andesite_slab[type=top]'
            for a, b in ((1, 0), (-1, 0)): V[x+a, 1, z+b] = 'smooth_stone_slab[type=bottom]'
    # 旧県庁の跡の碑と、石
    x, z = min((c for c in corner if all(free(n) for n in near(c))), key=lambda c: math.dist(c, (2850, 653)))
    for a, h in ((-1, 2), (0, 3), (1, 2)): col((x+a, z), 1, h, 'smooth_sandstone' if h == 3 else 'chiseled_sandstone')
    sign(x, 2, z+1, 'oak_wall_sign[facing=south]', ['旧福岡県庁跡', '明治9年から', '昭和56年まで', 'ここにありました'])
    for c in (P.at(640, 330), P.at(905, 330), P.at(1040, 330)):
        if free(c): V[c[0], 1, c[1]] = 'andesite'
    # ベンチは、園路の外がわから芝生を向く
    seats, o = 0, complex(*P.uv((2908, 686))); spot = sorted((c for c in S-way if any(n in ring for n in near(c)) and c not in lawn), key=lambda c: math.atan2(c[1]-686, c[0]-2908)); last = None
    for c in spot:
        if last and math.dist(c, last) < 8: continue
        w = o-complex(*P.uv(c)); k = bench(c, P.face(w.real, w.imag), free); seats += k; last = c if k else last
    # 道路ぞいの植え込みと、駐輪場
    hedge = {c for c in S-way if any(g[n[1]*W+n[0]] in (C.ROAD, C.LOT) and n not in S for n in near(c, 2)) and P.uv(c)[0] > 470 and P.uv(c)[1] > 400}
    for c in hedge:
        if free(c): V[c[0], 1, c[1]] = leaf('azalea_leaves' if (c[0]//5+c[1]//7) % 4 else 'flowering_azalea_leaves')
    racks = 0
    for u0, u1, v0, v1 in ((655, 703, 905, 958), (928, 962, 925, 962)):
        yard = P.poly(((u0, v0), (u1, v0), (u1, v1), (u0, v1))) & S; way |= yard
        for c in yard:
            if not free(c): continue
            V[c[0], 0, c[1]] = 'andesite'
            if c[1] % 2 == 0 and abs(P.uv(c)[1]-(v0+v1)/2) > 9 and all(n in yard for n in near(c)): V[c[0], 1, c[1]] = 'iron_bars[east=true,west=true,north=false,south=false]'; racks += 1
    n = trees(S, way-{*P.PLANTERS}, lawn, grass, used | {(x, z) for x, y, z in before if y == 1}, lambda c: free(c) and (c not in way or c in P.PLANTERS or any(math.dist(c, p) < 2 for p in P.PLANTERS)), rnd)
    for c in S-way-lawn:                                                   # 木の下の低い植え込み
        if free(c) and all(free(q) for q in near(c)) and not any(q in way for q in near(c)) and math.sin(c[0]*.5+c[1]*.23)+math.sin(c[1]*.47-c[0]*.2) > 1.35: V[c[0], 1, c[1]] = leaf('azalea_leaves' if rnd.random() < .8 else 'flowering_azalea_leaves')
    for x, z in S:                                                         # 物の下の草は土に変わるので、はじめから土にする
        b = V.get((x, 1, z), 'air')
        if V.get((x, 0, z)) == 'grass_block' and b != 'air' and 'leaves' not in b and 'fence' not in b: V[x, 0, z] = 'packed_mud'
        for y in range(1, 4): V.setdefault((x, y, z), 'air')
    print('天神中央公園の木', n, 'ベンチ', seats, '駐輪場の柵', racks)
    return {'park_plaza': (2908, 1, 706, 180, -10), 'park_fountain': (*[(q := P.at(1040, 455))[0], 1, q[1]], -15, -5)}
