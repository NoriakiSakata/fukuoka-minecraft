"""福岡市赤煉瓦文化館(旧日本生命保険九州支店、1909年)。地下1階、地上2階と、ドームをのせた塔屋。
間取りと敷地は福岡市のパンフレットの平面図、軒と屋根の高さはPLATEAU、外と中の見た目は写真(Wikimedia Commons)から決めた。
地下の間取り、南と西の面の飾り、屋根の平らな所は推定。間取りは plan.py、内装は interior.py、塀と鳥居は site.py、部品は parts.py。
東の面が玄関、北の面が昭和通りに向く。床の高さは、地下が-2、1階が2、2階が8、屋根裏が13。"""
import math
from fukuoka.landmarks.akarenga import interior, site
from fukuoka.landmarks.akarenga.parts import BASE, BOARD, CU, CUT, DARK, RED, SLATE, STONE, bars, col, linked, neg, post, slab, stairs, step
from fukuoka.landmarks.akarenga.plan import DOME, L1, S1, S2, TOWER, TURRET, edge, rim_at
from fukuoka.landmarks.common import NB4, V
STATUS = [dict(name='赤煉瓦文化館', level='inside', ids=('f375a460',), move=(112, -22)),
          dict(name='赤煉瓦文化館の便所', level='guess', ids=('63fd62e1',), label=False)]      # 作り込みの地図(render/progress.py)の記録
ID, SHED = 'bldg_f375a460', 'bldg_63fd62e1'   # 本館と、南の便所
EAVE = 14                                     # 軒の高さ(PLATEAUで13.6m)
BANDS = (3, 7, 9)                             # 白い石の帯
PANE, FAN = 'light_gray_stained_glass_pane', 'chiseled_quartz_block'
# 窓の真ん中(平面図の点)。1階、2階、地下
EAST, NORTH = [(972, y) for y in (1174, 1300, 1425)], [(297, 350), (372, 378), (448, 408)]
SOUTH, BACK = [(513, 1550), (782, 1550)], [(399, y) for y in (1148, 1255, 1363)]
WIN1 = EAST+NORTH+SOUTH+[(820, 775), (262, 1550), (200, 1306), (200, 1453), (205, 795), (205, 890), (100, 500)]
WIN2 = EAST+NORTH+SOUTH+BACK+[(820, 775), (865, 928), (205, 897), (100, 500)]
FACES = ((0, -1), (.7071, -.7071), (1, 0))    # 八角の塔の、外に出ている3つの面

def window(c, d, y0, y1, arch=False):
    """板ガラスを壁の真ん中に入れて、内と外にくぼみを作る。下は斜めの窓台、上はひさし"""
    col(c, y0, y1, bars(PANE, d)); V[c[0], y0-1, c[1]] = stairs(STONE, neg(d)); V[c[0], y1+1, c[1]] = FAN if arch else stairs(STONE, neg(d), True)
def shell():
    """床、壁、窓"""
    for c in S1:
        x, z = c; col(c, -3, -2, 'smooth_stone'); col(c, -1, 18, 'air'); V[x, 2, z] = 'smooth_stone'
        if c in S2: V[x, 8, z] = 'spruce_planks'; V[x, 7, z] = V[x, 13, z] = BOARD
    r1, r2 = edge(S1), edge(S2)
    for c, k in L1.items():
        if k == 'wall': col(c, -1, 1, 'stone_bricks'); col(c, 3, 6, RED if c in r1 else 'smooth_quartz')
        if k == 'wall' and c in S2: col(c, 7, 7, RED if c in r1 else 'smooth_quartz'); col(c, 9, 12, RED if c in r2 else 'smooth_quartz')
    for c in r1: col(c, -1, 2, BASE); V[c[0], 3, c[1]] = STONE; V[c[0], 7, c[1]] = STONE
    for c in r2: col(c, 8, EAVE, RED); V[c[0], 9, c[1]] = STONE
    for c in r1 & r2: V[c[0], 7, c[1]] = STONE
    used = set()
    for p in WIN1:
        c, d = rim_at(S1, p); used.add(c); window(c, d, 4, 6)
        if p in EAST+[NORTH[1]] and c in S2: V[c[0], 8, c[1]] = STONE                              # 要石
        if p in EAST+NORTH+SOUTH: V[c[0], 1, c[1]] = bars('iron_bars', d)                          # 地下の窓
    for p in WIN2: c, d = rim_at(S2, p); window(c, d, 10, 12, True)
    for f in FACES: c, d = rim_at(S2, f, True); window(c, d, 4, 6); window(c, d, 10, 12, True)
    for c, d in (((2808, 380), (0, -1)), ((2807, 381), (-1, 0))):                                  # 丸い塔の細い窓
        for y in (4, 5, 10, 11): V[c[0], y, c[1]] = bars(PANE, d)
def stonework():
    """2階の石の柱は、壁の外に細く立てて、下を持ち送りで受ける。八角の塔の正面は太い柱"""
    for p in [(972, y) for y in (1090, 1237, 1363, 1500)]+[(240, 322), (490, 415), (865, 850)]:
        c, d = rim_at(S2, p); q = step(c, d)
        if q in S1 or (q[0], 12, q[1]) in V: continue
        V[q[0], 8, q[1]] = stairs(STONE, neg(d), True); col(q, 9, 12, post('diorite')); V[q[0], 13, q[1]] = stairs(STONE, neg(d), True)
    for a in (22.5, 67.5):
        c, d = rim_at(S2, (math.sin(math.radians(a))*1.05, -math.cos(math.radians(a))*1.05), True)
        if 'pane' not in V[c[0], 5, c[1]] and 'pane' not in V[c[0], 11, c[1]]: col(c, 6, EAVE, STONE)
def cornice(other):
    """銅の軒。逆さの階段で、壁から外へ段々に出す"""
    for c in edge(S2)-TURRET-TOWER: V[c[0], EAVE, c[1]] = CUT
    body = S2-TURRET-TOWER
    for c in body & edge(S2):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                q = c[0]+a, c[1]+b
                if q in S2 or q in other or (q[0], EAVE, q[1]) in V: continue
                on = [d for d in NB4 if step(q, d) in S2]; V[q[0], EAVE, q[1]] = stairs(CUT, on[0], True) if len(on) == 1 else slab(CUT, 'top')
def roof():
    """急な斜面はスレートの階段、上の縁は銅。高さはPLATEAU(軒13.6、上の縁16、南東の棟17)。屋根裏は塔屋へ歩ける"""
    e = S2-TURRET-TOWER; ring = []
    for _ in range(4): q = {c for c in e if any(step(c, d) not in e and step(c, d) not in TOWER for d in NB4)}; ring.append(q); e = e-q
    def slope(cs, y):
        for c in cs:
            up = [d for d in NB4 if step(c, neg(d)) not in S2 or step(c, neg(d)) in done]; V[c[0], y, c[1]] = stairs('deepslate_tile', up[0]) if len(up) == 1 else SLATE
    for c in ring[0]-edge(S2): V[c[0], 16, c[1]] = SLATE      # 丸い塔のとなり
    done = ring[0] | TURRET; slope(ring[1], 15); done |= ring[1]; slope(ring[2], 16)
    for c in ring[1]: V[c[0], EAVE, c[1]] = SLATE
    for c in ring[2]:                         # 角の段のすき間から屋根裏が見えないように埋める。らせん階段の上だけ空ける
        if abs(c[0]-2814) > 1 or abs(c[1]-388) > 2: V[c[0], 15, c[1]] = SLATE
    for c in ring[3]: V[c[0], 16, c[1]] = CUT
    for c in e: V[c[0], 16, c[1]] = SLATE
    hip = {c for c in e if L1[c] == 'office'}
    for c in hip: V[c[0], 17, c[1]] = slab(CUT) if c in edge(hip) else slab('deepslate_tile')
    for c in S1-S2:                           # 南西の平屋。2階の壁へ向かって高くなる
        near = min(abs(c[0]-q[0])+abs(c[1]-q[1]) for q in S2); y = 8 if near == 1 else 7; V[c[0], y, c[1]] = 'deepslate_tiles' if near < 3 else stairs('deepslate_tile', (1, 0))
        if c in edge(S1) and y == 8: V[c[0], 7, c[1]] = RED
def seal():
    """屋根の段差のすき間を、縦のスレートでふさぐ"""
    S = S2-TURRET; top = {c: max(y for y in range(EAVE, 19) if V.get((c[0], y, c[1]), 'air') != 'air') for c in S-TOWER}
    for c, t in top.items():
        for d in NB4:
            for y in range(top.get(step(c, d), t)+1, t):
                if V.get((c[0], y, c[1]), 'air') == 'air': V[c[0], y, c[1]] = SLATE
def dormer(p, wide):
    """屋根窓。wideは玄関の上の大きな半円"""
    c, d = rim_at(S2, p); i = neg(d); s = (d[1], d[0]); a = step(c, i); at = lambda k, n=0: (a[0]+s[0]*k+i[0]*n, a[1]+s[1]*k+i[1]*n)
    w = 2 if wide else 1
    for k in range(-w, w+1):
        q, r = at(k), at(k, 1); V[q[0], 15, q[1]] = V[q[0], 16, q[1]] = CU if k else bars(PANE, d)
        if r in S2: V[r[0], 15, r[1]] = DARK; V[r[0], 16, r[1]] = CUT; V[r[0], 17, r[1]] = slab(CUT)
    side = {1: neg(s), -1: s}
    if wide:
        for k in (-1, 1): q = at(k); V[q[0], 16, q[1]] = V[q[0], 15, q[1]] = DARK; q = at(2*k); V[q[0], 16, q[1]] = stairs(CUT, side[k]); q = at(k); V[q[0], 17, q[1]] = stairs(CUT, side[k])
    else:
        for k in (-1, 1): q = at(k); V[q[0], 17, q[1]] = stairs(CUT, side[k])
    q = at(0); V[q[0], 17, q[1]] = CUT; V[q[0], 18, q[1]] = 'waxed_oxidized_lightning_rod[facing=up]' if wide else slab(CUT)
def crown(other):
    """八角の塔の上。持ち送りと手すり、黒ずんだ銅の胴、丸窓のドーム、灯り窓。中は塔屋の小部屋"""
    x0, z0 = DOME; disc = lambda r: {(x0+a, z0+b) for a in range(-5, 6) for b in range(-5, 6) if math.hypot(a, b) <= r}
    out = {c for c in edge(S2) if c in TOWER}; over = {(x+a, z+b) for x, z in out for a in (-1, 0, 1) for b in (-1, 0, 1)}-S2-other
    for c in out: col(c, EAVE, 14, RED); V[c[0], 15, c[1]] = CUT
    for c in over:
        on = [d for d in NB4 if step(c, d) in S2]; V[c[0], EAVE, c[1]] = stairs('dark_prismarine', on[0], True) if len(on) == 1 else 'dark_prismarine_slab[type=top]'; V[c[0], 15, c[1]] = CUT
    for c in TOWER-out: V[c[0], 16, c[1]] = CUT                       # この下は屋根裏
    deck = over | out; on = edge(deck | TOWER) & deck
    for i, c in enumerate(sorted(on, key=lambda c: math.atan2(c[1]-z0, c[0]-x0))):                  # 手すりと、その上の丸い飾り
        if i % 4 == 0: V[c[0], 16, c[1]] = CU; V[c[0], 17, c[1]] = 'waxed_oxidized_copper_lantern[hanging=false]'
        else: V[c[0], 16, c[1]] = linked('waxed_oxidized_copper_bars', c, on)
    body, room = disc(2.9), disc(1.5)
    for c in body-room: col(c, 16, 17, DARK)
    for c in room: V[c[0], EAVE, c[1]] = 'spruce_planks'; col(c, 15, 17, 'air')
    for d in NB4: q = step(DOME, d, 2); col(q, 16, 17, bars(PANE, d))
    col((x0-2, z0), EAVE, 16, 'air'); V[x0-2, 17, z0] = CUT            # 屋根裏からの入口
    for c in disc(3.2)-body:
        i = [d for d in NB4 if step(c, d) in body]; V[c[0], 18, c[1]] = stairs(CUT, i[0], True) if len(i) == 1 else slab(CUT, 'top')
    for c in body: V[c[0], 18, c[1]] = CUT
    V[x0, 17, z0] = 'lantern[hanging=true]'
    for y, r in ((19, 2.9), (20, 2.9), (21, 2.3), (22, 1.5)):          # 斜めの筋は銅、間はスレート。角は階段で丸める
        for c in disc(r):
            a, b = c[0]-x0, c[1]-z0; rib = abs(a) == abs(b) or y == 21 and abs(a)+abs(b) == 3; k = 'waxed_oxidized_cut_copper' if rib else 'deepslate_tile'
            d = (0, -1 if b > 0 else 1) if abs(b) > abs(a) else (-1 if a > 0 else 1, 0); corner = abs(a) == abs(b) == 2
            if y == 22: V[c[0], y, c[1]] = CU if (a, b) == (0, 0) else slab(k)
            else: V[c[0], y, c[1]] = stairs(k, d) if y == 21 and max(abs(a), abs(b)) == 2 or y == 20 and corner else CU if rib else SLATE
    for d in NB4: q = step(DOME, d, 2); V[q[0], 20, q[1]] = bars(PANE, d)                              # ドームの丸窓
    V[x0, 23, z0] = CU
    for y in (24, 25): V[x0, y, z0] = 'waxed_oxidized_lightning_rod[facing=up]'
def turret(other):
    """北西の丸い塔。角は塀のブロックで丸く見せ、とがったスレートの屋根をのせる"""
    x0, z0 = 2808, 381; ring = TURRET-{(x0, z0)}
    for c in TURRET: col(c, EAVE, 15, RED if c in ring else 'air')
    for a, b in ((-1, -1), (1, -1), (-1, 1)):
        c = (x0+a, z0+b); on = {'west' if a > 0 else 'east': 'tall', 'south' if b < 0 else 'north': 'tall'}
        for y in range(3, 16): V[c[0], y, c[1]] = post('diorite' if y in (3, 7, 9, 13) else 'brick', **on)
    for d in NB4:
        q = step((x0, z0), d)
        if q in edge(S1): V[q[0], 13, q[1]] = STONE
    for a in range(-2, 3):
        for b in range(-2, 3):
            q = (x0+a, z0+b)
            if q in TURRET or q in other or abs(a) == abs(b) == 2: continue
            i = [d for d in NB4 if step(q, d) in TURRET]; V[q[0], 15, q[1]] = stairs(CUT, i[0], True) if len(i) == 1 else slab(CUT, 'top')
    for c in TURRET:
        a, b = c[0]-x0, c[1]-z0; V[c[0], 16, c[1]] = SLATE; V[c[0], 17, c[1]] = SLATE if (a, b) == (0, 0) else stairs('deepslate_tile', (-a, -b)) if a == 0 or b == 0 else slab('deepslate_tile')
    V[x0, 18, z0] = SLATE; V[x0, 19, z0] = CU
    for y in (20, 21): V[x0, y, z0] = 'waxed_oxidized_lightning_rod[facing=up]'
def entrance():
    """東の玄関。細い石の柱、三角の屋根、アーチ、石段"""
    (x, z), d = rim_at(S1, (865, 928)); assert d == (1, 0), d
    top = {k: max(a for a, b in S1 if b == z+k) for k in range(-2, 3)}; p = x+1
    for y, h in ((3, 'lower'), (4, 'upper')): V[x, y, z] = f'waxed_oxidized_copper_door[facing=west,half={h},hinge=left,open=false]'
    V[x, 5, z] = bars(PANE, d); V[x, 6, z] = STONE; V[p, 5, z] = 'lantern[hanging=true]'
    for k in (-1, 1):
        if top[k] < p: col((p, z+k), 3, 5, post('diorite'))
        V[p, 6, z+k] = STONE; V[p, 7, z+k] = stairs(STONE, (0, -k))
    V[p, 6, z] = STONE; V[p, 7, z] = STONE; V[p, 8, z] = slab(STONE)
    for k in range(-2, 3):
        for i, y in enumerate((2, 2, 1)):
            q = p+i, z+k
            if q in S1: continue
            V[q[0], 0, q[1]] = 'smooth_stone'
            if y == 2: V[q[0], 1, q[1]] = BASE
            V[q[0], y, q[1]] = BASE if i == 0 else stairs(BASE, (-1, 0))
    return x, z

def akarenga(B, g):
    own = [b for b in B if b['id'].startswith((ID, SHED))]; other = {c for q in B if q not in own for c in q['cells'] if 2780 < c[0] < 2850 and 360 < c[1] < 420}
    for b in own:
        for c in b['cells']: col(c, 1, b['h'], 'air'); V[c[0], 0, c[1]] = 'smooth_stone'
    shell(); cornice(other); roof(); seal(); crown(other); turret(other); stonework()
    for p, w in ((EAST[1], False), (NORTH[1], False), ((865, 928), True)): dormer(p, w)
    door = entrance(); interior.build(door); site.build(g, other, door)
    for p in [p for p in V if (p[0], p[2]) in other]: del V[p]
    x, z = door
    return dict(akarenga=(2836, 1, 371, 48, -22), akarenga_door=(x+8, 1, z, 90, -14), akarenga_hall=(2818, 3, 389, 110, -20), akarenga_torii=(2801, 1, 369, -6, -8))
