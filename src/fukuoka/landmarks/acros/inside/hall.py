"""福岡シンフォニーホールとロビー。幅23.5m、舞台の奥行13.2m、床の傾き、2階席と3階席の高さ、シャンデリア10基の場所は、公式の寸法と断面図から。
座席は図のとおり3つのかたまりに分けたが、1mに1席なので、実際の1,867席より少ない。壁のひだの数、楽器の数、ロビーの階段の場所は推定"""
import math
from fukuoka.landmarks.acros.inside.engine import BACK, HOLES, around, flight, side
from fukuoka.landmarks.acros.shape import at, uv
from fukuoka.landmarks.common import NB4, SIDE, V, col, edge, fence, sign
U0, U1, BACK_V, FRONT, REAR, TOP = 66, 90, 27, 42, 76, 17                  # 西と東の壁、舞台の奥、舞台の前、客席の後ろ、天井の高さ
WOOD, RIB, CEIL, SEAT, DECK = 'mangrove_planks', 'stripped_mangrove_wood', 'smooth_sandstone', 'acacia', 'birch_planks'
CHANDELIER = [(u, v) for v in (61.6, 55.5, 49.5, 43.5, 34.3) for u in (72.5, 83.5)]
floor = lambda v: 0 if v < FRONT else -1 if v < 51 else 0 if v < 59 else 1 if v < 67 else 2
MID = (U0+U1)/2

def wall(c, y):
    """縦のひだのある赤茶の木の壁。2階と3階の高さに、灯りのともるくぼみ"""
    u, v = uv(c); t = round(u if v < BACK_V+1.5 or v > REAR-1.5 else v)
    if t % 4 == 1 and y == (floor(v)+3 if v >= FRONT else 4): return 'ochre_froglight'      # 下の壁の小さな灯り
    if t % 5 in (1, 2) and (6 < y < 10 or 11 < y < 15) and v < REAR-1.5: return 'ochre_froglight' if t % 5 == 1 and y in (7, 8, 9, 12, 13, 14) and y not in (9, 14) else RIB
    return RIB if t % 3 == 0 else WOOD
def seats(c, y, d): V[c[0], y, c[1]] = f'{SEAT}_stairs[facing={d}]'
def rail(cells, y):
    for c in cells: V[c[0], y, c[1]] = fence('mangrove_fence', {e for e in SIDE if side(c, e) in cells})
def auditorium(S):
    A = {c for c in S if U0 <= uv(c)[0] < U1 and BACK_V <= uv(c)[1] < REAR}; rim = edge(A); In = A-rim; n = 0
    for c in A:
        u, v = uv(c); f = floor(v); x, z = c
        for y in range(-2, TOP+2): V[x, y, z] = wall(c, y) if c in rim else 'air'
        col(c, -2, f, 'stone')
        if c in rim: continue
        V[x, f, z] = 'ochre_froglight' if v > FRONT+2 and round(v) % 4 == 0 and abs(abs(u-MID)-4.6) < .6 or v < FRONT and (round(u) in (U0+2, U1-2)) and round(v) % 3 == 0 else DECK if v < FRONT else 'spruce_planks' if abs(abs(u-MID)-4.6) < .9 else 'mangrove_planks'      # 通路の足元の灯り
        cof = round(u) % 4 == 0 or round(v) % 4 == 0; V[x, TOP+1, z] = CEIL if cof else 'white_terracotta' if (round(u)//4+round(v)//4) % 2 else 'smooth_quartz'      # 格子の天井
        if round(u) % 4 == 2 and round(v) % 4 == 2 or v < FRONT and round(u) % 2 == 0 and round(v) % 2 == 0: V[x, TOP+1, z] = 'ochre_froglight'      # 舞台の上は、照明を多く
        if v >= FRONT and floor(uv((x, z+1))[1]) > f and (x, z+1) in In: V[x, f+1, z] = 'mangrove_stairs[facing=south]'
        elif v >= FRONT+2 and v < REAR-3 and abs(abs(u-MID)-4.6) >= .9 and U0+2.2 < u < U1-2.2 and not 64 < v < 66: seats(c, f+1, 'south'); n += 1
    for c in In:                                                           # 舞台の前の立ち上がり
        v = uv(c)[1]
        if v < FRONT and uv((c[0], c[1]+1))[1] >= FRONT: V[c[0], 0, c[1]] = 'stripped_mangrove_wood'
    for y0, r0, st in ((5, 66, 3), (10, 68, 2.5)):                         # 2階席と3階席
        B = {}
        for c in In:
            u, v = uv(c); e = min(u-U0, U1-u)
            if v >= r0: B[c] = y0+min(2, int((v-r0)/st))
            elif e < (3.4 if v > FRONT else 2.2): B[c] = y0
        for c, f in B.items():
            u, v = uv(c); x, z = c; V[x, f, z] = WOOD
            for y in range(y0, f): V[x, y, z] = WOOD
            for y in range(f+1, y0+5 if y0 == 5 and v < 68 else TOP+1): V[x, y, z] = 'air' if y < 10 or c not in B or y0 == 10 else V.get((x, y, z), 'air')
        front = {c for c in B if B[c] == y0 and any(side(c, d) in In and side(c, d) not in B for d in SIDE)}; rail(front, y0+1)
        for c, f in B.items():
            u, v = uv(c); x, z = c
            if f == y0 and c not in front and round(u) % 3 == 0 and round(v) % 4 == 0: V[x, f, z] = 'ochre_froglight'      # 席の裏がわから、下を照らす灯り
            if c in front: V[x, f, z] = RIB; continue
            if B.get((x, z+1), f) > f: V[x, f+1, z] = 'mangrove_stairs[facing=south]'
            elif v >= r0+1 and v < REAR-2 and abs(abs(u-MID)-4.6) >= .9 and U0+3 < u < U1-3: seats(c, f+1, 'south'); n += 1
            elif FRONT+1 < v < r0-1 and min(u-U0, U1-u) < 2.1 and round(v) % 7 > 1 and any(side(c, d) in rim for d in ('east', 'west')): seats(c, f+1, 'west' if u < MID else 'east'); n += 1
    for u, v in CHANDELIER: chandelier(at(u, v))
    stage(In); return A, n
def chandelier(c):
    """丸い板の下に、四方八方へ光の枝がのびるシャンデリア"""
    x, z = c; col(c, 15, TOP, 'iron_chain[axis=y]'); V[x, 14, z] = 'smooth_quartz'
    for a, b in NB4: V[x+a, 14, z+b] = 'smooth_quartz_slab[type=top]'
    V[x, 12, z] = V[x, 13, z] = 'pearlescent_froglight'; V[x, 11, z] = 'end_rod[facing=down]'
    for d, (a, b) in SIDE.items():
        V[x+a, 12, z+b] = 'pearlescent_froglight'; V[x+2*a, 12, z+2*b] = f'end_rod[facing={d}]'; V[x+a, 11, z+b] = 'end_rod[facing=down]'; V[x+a, 13, z+b] = f'end_rod[facing={d}]'
    for a in (-1, 1):
        for b in (-1, 1): V[x+a, 12, z+b] = f'end_rod[facing={"east" if a > 0 else "west"}]'
def stage(In):
    """オーケストラの椅子。指揮台を囲む弧に並べる。奥に打楽器、手前にピアノ"""
    P = [c for c in In if BACK_V+1.5 < uv(c)[1] < FRONT-1]; o = (MID, FRONT-1.5)
    for c in P:
        u, v = uv(c); r = math.dist((u, v), o); a = math.degrees(math.atan2(o[1]-v, u-o[0]))
        if v < BACK_V+3.4 and abs(u-MID) < 7 and round(u) % 3 == 0: V[c[0], 1, c[1]] = 'red_terracotta' if round(u) % 2 else 'note_block'
        elif 12 < a < 168 and any(abs(r-k) < .5 for k in (3.6, 5.8, 8)) and (c[0]+c[1]) % 2 == 0 and v > BACK_V+4: V[c[0], 1, c[1]] = f'dark_oak_stairs[facing={"north" if 50 < a < 130 else "east" if a <= 50 else "west"}]'
    x, z = at(*o); V[x, 1, z] = 'mangrove_slab[type=bottom]'
    x, z = at(MID-7, FRONT-3)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): V[x+a, 1, z+b] = 'polished_blackstone_slab[type=top]'
    V[x-1, 1, z] = 'dark_oak_stairs[facing=west]'

def lobby(S, H, A):
    """ロビー。1階は吹き抜けの大きな広間で、2本の階段が2階席の廊下へのぼる。奥にクロークと飲み物のカウンター"""
    ok = lambda c, y: H.get(c, 0) > y+1; L = {c for c in S if 67 <= uv(c)[0] < 95 and REAR <= uv(c)[1] < 94 and ok(c, 6) and c not in A}; rim = edge(L)-{c for c in edge(L) if any(n in A for n in (side(c, d) for d in SIDE))}
    tops = {c: min(14, H[c]-2) for c in L}
    for c in L:
        u, v = uv(c); x, z = c; col(c, 0, 1, 'stone'); V[x, 2, z] = 'polished_granite' if (round(u)//3+round(v)//3) % 2 else 'smooth_quartz'; t = tops[c]
        for y in range(3, t+1): V[x, y, z] = ('ochre_froglight' if y == 5 and round(u+v) % 6 == 0 else 'smooth_quartz' if y % 4 else 'white_concrete') if c in rim else 'air'
        V[x, t+1, z] = 'ochre_froglight' if c not in rim and round(u) % 5 == 0 and round(v) % 4 == 0 else 'white_concrete'
        for d in SIDE:                                                     # 天井の段差をふさぐ
            q = side(c, d)
            if q in tops and tops[q] < t:
                for y in range(tops[q]+1, t+1): V[x, y, z] = 'white_concrete'      # 低いほうのマスに置くと、庭の段の上へはみ出す
        if v < REAR+1.2:                                                   # ホールの後ろの壁の、表がわ
            for y in range(3, t+1): V[x, y, z] = 'air'
    up = {c for c in L if uv(c)[1] < 83}; low = {c for c in up if H[c] >= 17 and uv(c)[1] < 82}
    for F, y, block in ((up, 7, 'polished_granite'), (low, 12, 'polished_granite')):
        lip = {c for c in F if any(side(c, d) in L and side(c, d) not in F for d in SIDE)}-rim
        for c in F-rim: V[c[0], y, c[1]] = block if c not in lip else 'smooth_quartz'
        for c in lip: V[c[0], y+1, c[1]] = fence('iron_bars', {e for e in SIDE if side(c, e) in lip})
        for c in F-rim-lip:
            if round(uv(c)[0]) % 5 == 0 and round(uv(c)[1]) == 79: V[c[0], y, c[1]] = 'ochre_froglight'
    for u in (72, 85): flight(u, 87, 'north', 5, 2, 3, 'polished_diorite')
    flight(76, 80.5, 'east', 5, 7, 2, 'polished_diorite')
    for u in (71, 75.5, 80.5, 85): opening(A, u, REAR, 2)                  # 正面の4つの扉
    for y in (7, 12):
        for u in (71.5, 84.5): opening(A, u, REAR, y)
    for c in L-rim:                                                        # 天井のステンドグラスと、カウンター
        u, v = uv(c); x, z = c
        if v > 91 and V.get((x, 3, z)) == 'air' and (68.5 < u < 76 or 79 < u < 92): V[x, 3, z] = 'air' if v > 92.4 else 'birch_planks' if u < 77 else 'dark_oak_planks'
        if 76 < u < 81 and 84 < v < 88: V[x, tops[c]+1, z] = ('yellow_stained_glass', 'light_blue_stained_glass', 'ochre_froglight', 'lime_stained_glass')[(x+z*2) % 4]
        elif v < 90 and 84 < v and round(u) in (69, 93) and (x+z) % 3: V[x, 3, z] = 'dark_oak_stairs[facing=west]' if u < 77 else 'dark_oak_stairs[facing=east]'
    return L
def opening(A, u, v, y):
    """ホールの後ろの壁にあける扉"""
    c = min((c for c in edge(A) if uv(c)[1] > v-2), key=lambda c: math.dist(uv(c), (u, v-.6)))
    for n in around(c, 1):
        for k in range(-1, 3):
            q = (n[0], n[1]+k)
            if abs(q[0]-c[0]) <= 1 and v-1.8 < uv(q)[1] < v+1.6:
                for t in (1, 2): V[q[0], y+t, q[1]] = 'air'
                V[q[0], y, q[1]] = 'mangrove_planks'
def entrance(S):
    """吹き抜けの広間からロビーへ上がる、2段の階段"""
    for z in range(at(64, 79)[1]-1, at(64, 79)[1]+2):
        x0 = at(64, 79)[0]
        for i in range(-1, 8):
            x = x0+i; f = 0 if i < 0 else 1 if i == 0 else 2; col((x, z), 0, f, 'polished_diorite')
            if i in (0, 1): V[x, f, z] = 'polished_diorite_stairs[facing=east]'
            for y in range(f+1, 5+(i > 0)): V[x, y, z] = 'air'
