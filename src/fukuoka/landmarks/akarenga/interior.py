"""赤煉瓦文化館の中。部屋の並び、階段とらせん階段の位置、受付の窓口、暖炉は平面図と写真から。家具の数と置き方、地下は推定。
1階: 玄関(白黒の大理石)、階段室、応接室(カフェ)、談話室、事務室(エンジニアカフェ)、支店長室、裏玄関。2階: 医員室、診査室、会議室。"""
from fukuoka.landmarks.akarenga.parts import BOARD, bars, col, flap, neg, slab, stairs, step
from fukuoka.landmarks.akarenga.plan import L1, L2, S1, S2, at, edge, opening
from fukuoka.landmarks.common import NB4, V
DOORS1 = (((375, 677), 'cafe', 'hall'), ((458, 562), 'cafe', 'talk'), ((478, 790), 'talk', 'hall'), ((690, 790), 'talk', 'genkan'), ((582, 925), 'hall', 'genkan'), ((293, 1040), 'hall', 'back'),
          ((515, 1040), 'hall', 'office'), ((400, 1122), 'back', 'office'), ((297, 1213), 'back', 'manager'), ((390, 1370), 'manager', 'office'))
DOORS2 = (((375, 684), 'cafe', 'hall'), ((470, 562), 'cafe', 'talk'), ((475, 793), 'talk', 'hall'), ((693, 801), 'talk', 'genkan'), ((584, 941), 'hall', 'genkan'), ((518, 1050), 'hall', 'office'))
FLOOR1 = dict(cafe='dark_oak_planks', talk='dark_oak_planks', hall='crimson_planks', office='crimson_planks', manager='dark_oak_planks', back='polished_andesite')
FLOOR2 = dict(cafe='crimson_planks', talk='crimson_planks', hall='smooth_sandstone', genkan='smooth_sandstone', office='smooth_sandstone')
IRON = 'deepslate_tile'                         # 鉄の階段
W, E_, N, S = (-1, 0), (1, 0), (0, -1), (0, 1)
FLIGHT = [((x, 388), 3, S) for x in (2813, 2814)]+[((x, 389), 4, S) for x in (2813, 2814)]+[((x, 390), 5, S) for x in (2814, 2815)]+[((x, 391), 6, S) for x in (2814, 2815)]+[((2816, z), 7, E_) for z in (391, 392)]+[((2817, 392), 8, E_)]
LANDING = ((2814, 392), (2815, 392))
VOID = {(2813, 389), (2814, 389), (2815, 389), (2814, 390), (2815, 390), (2816, 390), (2817, 390), (2814, 391), (2815, 391), (2816, 391), *LANDING, (2816, 392)}
SPIRAL = (((2815, 388), 9, W), ((2815, 389), 10, S), ((2815, 390), 11, S), ((2814, 390), 12, W), ((2814, 389), 13, N))
free = lambda c, y: V.get((c[0], y, c[1]), 'air') == 'air'
room = lambda L, n: {c for c, k in L.items() if k == n}

def doorways():
    """部屋をつなぐ口。扉は開いたままの形にし、通れるようにする"""
    used = set()
    for L, D, y0 in ((L1, DOORS1, 3), (L2, DOORS2, 9), (L1, DOORS1, -1)):
        for p, a, b in D:
            for c in opening(L, p, a, b):
                used.add((c, y0)); col(c, y0, y0+2, 'air')
                if y0 > 0: V[c[0], y0+2, c[1]] = slab('dark_oak' if y0 == 3 else 'warped', 'top')
    return used
def floors():
    for L, D, y in ((L1, DOORS1, 2), (L2, DOORS2, 8)):
        for p, a, b in D:
            for c in opening(L, p, a, b): V[c[0], y, c[1]] = 'polished_andesite' if y == 2 else 'smooth_sandstone'
    for c, k in L1.items():
        x, z = c
        if k == 'genkan': V[x, 2, z] = 'polished_diorite' if (x+z) % 2 else 'polished_blackstone'
        elif k in FLOOR1: V[x, 2, z] = FLOOR1[k]
        if L2.get(c) in FLOOR2: V[x, 8, z] = FLOOR2[L2[c]]
def plaster(L, S, y, used):
    """広い部屋の外側の壁に、白い漆喰の壁を内側へ1マス足す。窓の前は空けて、深いくぼみにする"""
    rim = edge(S); done = set()
    for c in room(L, 'office'):
        q = [step(c, d) for d in NB4 if step(c, d) in rim]
        if not q or any((w, y) in used for w in q): continue
        glass = any('pane' in V.get((w[0], y+1, w[1]), '') for w in q)
        for t in range(y, y+(1 if glass else 4)):
            if free(c, t): V[c[0], t, c[1]] = 'smooth_quartz'
        if not glass and V.get((c[0], y, c[1])) == 'smooth_quartz': done.add(c)
    return done
def dado(L, y, used, wood, rooms, lined):
    """壁の下のほうに貼る木の腰板"""
    for c, k in L.items():
        if k not in rooms or c in lined: continue
        for d in sorted(NB4, key=lambda d: sum(L.get((c[0]+d[1]*t, c[1]+d[0]*t), 'wall') == 'wall' for t in (-1, 1))):      # まっすぐ続く壁を先に選ぶ
            q = step(c, d)
            if L.get(q) != 'wall' and q not in lined or (q, y) in used or 'pane' in V.get((q[0], y+1, q[1]), '') or 'door' in V.get((q[0], y, q[1]), ''): continue
            if free(c, y): V[c[0], y, c[1]] = flap(wood, neg(d))
            break
def lamps():
    """花の形の灯りが下がるシャンデリア"""
    for y, L in ((6, L1), (12, L2)):
        for n in {k for k in L.values()}-{'wall'}:
            R = room(L, n); q = [c for c in R if not (n == 'hall' and c in VOID)]
            m = (sum(c[0] for c in q)/len(q), sum(c[1] for c in q)/len(q)); near = sorted(q, key=lambda c: ((c[0]-m[0])**2+(c[1]-m[1])**2, c))
            spots = near[:1] if len(R) < 60 else [min(R, key=lambda c: ((c[0]-m[0]-a)**2+(c[1]-m[1]-b)**2, c)) for a, b in ((-2.5, -2), (2.5, -2), (-2, 2.5), (2.5, 2.5))]
            for x, z in spots:
                if free((x, z), y): V[x, y, z] = 'lantern[hanging=true]'
    for c in sorted(room(L1, 'office') | room(L1, 'cafe') | room(L1, 'talk') | room(L1, 'hall') | room(L1, 'genkan') | room(L1, 'manager')):      # 地下
        if c[0] % 4 == 1 and c[1] % 4 == 1: V[c[0], 1, c[1]] = 'lantern[hanging=true]'
def main_stairs():
    """西の壁にそって上り、踊り場で東へ折れる鉄の階段と、三角の吹き抜けの手すり"""
    for x, z in VOID: V[x, 7, z] = V[x, 8, z] = 'air'
    V[2817, 7, 392] = 'air'
    for (x, z), y, d in FLIGHT: V[x, y, z] = stairs(IRON, d)
    for x, z in LANDING: V[x, 6, z] = slab(IRON, 'top')
    V[2816, 7, 391] = stairs(IRON, E_)
    for c, d in (((2813, 389), S), ((2814, 389), S), ((2815, 389), S), ((2816, 390), S), ((2817, 390), S)): V[c[0], 9, c[1]] = bars('iron_bars', d)
    V[2815, 3, 389] = 'mangrove_fence[east=false,north=false,south=false,west=false]'                  # 上り口の親柱
    # --- 屋根裏へのらせん階段
    for (x, z), y, d in SPIRAL:
        V[x, y, z] = stairs(IRON, d)
        for t in range(y+1, y+4):
            if t <= 15: V[x, t, z] = 'air'
    V[2814, 16, 390] = V[2813, 15, 390] = V[2814, 15, 391] = 'deepslate_tiles'      # 上りきる所は屋根が低いので、小さく持ち上げる
def fireplace(p, y, L, name):
    """大理石の縁と、赤い焚き口の暖炉"""
    q = at(*p); R = room(L, name); c = min(((a, d) for a in R for d in NB4 if L.get(step(a, d)) == 'wall'), key=lambda t: ((t[0][0]+.5-q[0])**2+(t[0][1]+.5-q[1])**2, t)); a, d = c; w = step(a, d); s = (d[1], d[0])
    V[w[0], y, w[1]] = 'bricks'
    V[a[0], y, a[1]] = 'campfire[facing=north,lit=false,signal_fire=false]'; V[a[0], y+1, a[1]] = slab('polished_blackstone')
    for k in (-1, 1):
        e = (a[0]+s[0]*k, a[1]+s[1]*k)
        if e in R: V[e[0], y, e[1]] = stairs('polished_blackstone', d); V[e[0], y+1, e[1]] = slab('polished_blackstone')
def counter():
    """玄関と事務室の間の受付。大理石の台の上に、木と鉄の格子の窓口"""
    n = 0
    for c in opening(L1, (695, 1040), 'genkan', 'office')+opening(L1, (655, 1040), 'genkan', 'office')+opening(L1, (735, 1040), 'genkan', 'office'):
        d = N; V[c[0], 3, c[1]] = 'polished_diorite'; V[c[0], 4, c[1]] = bars('iron_bars', d); V[c[0], 5, c[1]] = bars('iron_bars', d); V[c[0], 6, c[1]] = 'dark_oak_planks'; n += 1
    return n
def furnish():
    def seat(c, y, wood, d):
        if free(c, y): V[c[0], y, c[1]] = stairs(wood, d)
    def table(c, y, wood, top):
        if free(c, y) and free(c, y+1): V[c[0], y, c[1]] = f'{wood}_fence[east=false,north=false,south=false,west=false]'; V[c[0], y+1, c[1]] = f'{top}_carpet'
    # 1階: カフェのカウンターと席、談話室の席、エンジニアカフェの長い机
    for x in (2811, 2812, 2813): V[x, 3, 382] = 'dark_oak_planks' if x < 2813 else stairs('dark_oak', W)
    V[2811, 4, 382] = 'potted_fern'
    for c, d in (((2811, 385), W), ((2813, 384), E_)): seat(c, 3, 'spruce', d)
    table((2812, 385), 3, 'dark_oak', 'brown')
    table((2818, 384), 3, 'dark_oak', 'brown'); seat((2817, 384), 3, 'dark_oak', W); seat((2819, 384), 3, 'dark_oak', E_)
    O = room(L1, 'office')
    for z, y, cloth, wood in ((395, 3, 'brown', 'spruce'), (398, 3, 'brown', 'spruce')):
        for x in range(2821, 2826):
            if (x, z) in O and x != 2823: table((x, z), y, wood, cloth); seat((x, z-1), y, 'dark_oak', N)
    M = sorted(room(L1, 'manager')); table(M[len(M)//2], 3, 'dark_oak', 'green')
    # 2階: 医員室の丸い机、診査室の机、会議室はコの字に机を並べる
    table((2812, 383), 9, 'dark_oak', 'white'); table((2813, 383), 9, 'dark_oak', 'white')
    for c, d in (((2812, 382), N), ((2813, 382), N), ((2812, 384), S), ((2813, 384), S)): seat(c, 9, 'mangrove', d)
    table((2818, 384), 9, 'dark_oak', 'white'); seat((2817, 384), 9, 'mangrove', W); seat((2819, 384), 9, 'mangrove', E_)
    O = room(L2, 'office')
    for c in sorted(O):
        a = min(abs(c[0]-q[0])+abs(c[1]-q[1]) for q in edge(S2)); x, z = c
        if z >= 394 and a == 3 and x > 2820: table(c, 9, 'birch', 'light_gray')
        elif z >= 394 and a == 2 and x > 2820:
            d = next((d for d in NB4 if min(abs(step(c, d)[0]-q[0])+abs(step(c, d)[1]-q[1]) for q in edge(S2)) == 1), S); seat(c, 9, 'polished_blackstone', d)
def basement():
    """地下。空堀に面した窓から光が入る。間取りは1階と同じと推定し、中は物置きにする"""
    for c, k in L1.items():
        if k != 'wall': V[c[0], -2, c[1]] = 'stone_bricks' if k in ('hall', 'genkan') else 'smooth_stone'
    for c, b in (((2811, 383), 'barrel[facing=up,open=false]'), ((2812, 382), 'barrel[facing=up,open=false]'), ((2822, 393), 'bookshelf'), ((2823, 393), 'bookshelf'), ((2824, 393), 'bookshelf'), ((2826, 396), 'barrel[facing=up,open=false]'), ((2818, 384), 'barrel[facing=up,open=false]')):
        if L1.get(c, 'wall') != 'wall': V[c[0], -1, c[1]] = b
def build(door):
    floors(); used = doorways(); used |= {(c, 3) for c in opening(L1, (695, 1040), 'genkan', 'office')}
    main_stairs(); counter()
    fireplace((160, 630), 3, L1, 'cafe'); fireplace((640, 1525), 3, L1, 'office'); fireplace((350, 1500), 3, L1, 'manager'); fireplace((160, 630), 9, L2, 'cafe'); fireplace((640, 1525), 9, L2, 'office')
    basement(); w1, w2 = plaster(L1, S1, 3, used), plaster(L2, S2, 9, used); furnish(); lamps()
    dado(L1, 3, used, 'dark_oak', ('cafe', 'talk', 'office', 'manager'), w1); dado(L2, 9, used, 'warped', ('cafe', 'talk', 'genkan', 'office'), w2)
    x, z = door                                                      # 玄関の赤いじゅうたん
    for a in range(1, 5):
        if L1.get((x-a, z)) == 'genkan' and free((x-a, z), 3): V[x-a, 3, z] = 'red_carpet'
