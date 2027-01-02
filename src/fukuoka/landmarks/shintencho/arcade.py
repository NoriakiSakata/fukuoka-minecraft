"""北通りと南通り。黒い天井、細長い蛍光灯、白と茶の市松の床、つるした緑と提灯の飾り(2024年と2023年の写真)。両わきの店は maps.py の並び"""
import math, random
from fukuoka.landmarks.akarenga_town.build import GLASS as DARK, rooftop, skin
from fukuoka.landmarks.common import V, col, edge
from fukuoka.landmarks.inside.engine import Level, around, box, lights, side, use
from fukuoka.landmarks.parco import shops
from fukuoka.landmarks.parco.floors import STYLES as PARCO
from fukuoka.landmarks.shintencho import maps
from fukuoka.landmarks.shintencho.shape import AXIS, CROSS, EAST, KITA, MID, MINAMI, NORTH, PLAZA, SOUTH, at, cells, uv
OPEN = ('arcade', 'plaza', 'lobby')
STYLES = PARCO | dict(arcade=dict(floor=lambda u, v: 'polished_diorite', wall='white_concrete', walled=False), plaza=dict(floor=lambda u, v: 'polished_granite', wall='white_concrete', walled=False),
    lobby=dict(floor=lambda u, v: 'polished_andesite', wall='smooth_quartz', walled=False))
CREAM, BRICK, PALE = ('smooth_sandstone', 'smooth_quartz', DARK, 'grid', 6), ('bricks', 'smooth_quartz', DARK, 'grid', 5), ('white_terracotta', 'light_gray_concrete', DARK, 'grid', 5)
LOUVER = ('light_gray_concrete', 'polished_andesite', DARK, 'blank', 6)      # 東館。写真の、灰色の細い横板の壁
CEIL, LOW = 8, 5                                                           # 天井の高さ。東館の中だけ低い
FRONT = ('bricks', 'smooth_quartz', 'mud_bricks', 'white_terracotta', 'bricks', 'stripped_dark_oak_wood', 'light_gray_terracotta')      # 通りに面した2階の壁
BAND = ('black_concrete', 'green_concrete', 'brown_concrete', 'red_concrete', 'blue_concrete', 'black_concrete', 'white_concrete')     # 店の上の帯。文字やマークは付けない

def blocks(by):
    """建物の外側。通りの側は、あとで店の壁にする"""
    for ids, st in ((NORTH, BRICK), (MID, PALE), (SOUTH, CREAM), (EAST, LOUVER)):
        for i in ids:
            b = by[i]; r = random.Random(i); fl = 5 if i in EAST else 3
            for c in b['cells']: col(c, 1, b['h'], 'air')                  # 元の箱の建物を空にする
            skin(b['cells'], b['h'], fl, st, AXIS, r)
            if i not in EAST: rooftop(b['cells'], b['h'], r, st)
def rooms():
    A = [('', box(-9, KITA[0], 130, KITA[1]), 'arcade', None), ('', box(-9, MINAMI[0], 130, MINAMI[1]), 'arcade', None), ('', box(CROSS[0], 0, CROSS[1], 41), 'arcade', None), ('', box(PLAZA[0], -22, PLAZA[1], 41), 'plaza', None), ('', box(8, 29.3, 19.2, 41), 'lobby', None)]
    for (u0, u1), (v0, v1), K in maps.ROWS:
        w = (u1-u0)/len(K); A += [(n, box(u1-w*(i+1), v0, u1-w*i, v1), k, None) for i, (n, k) in enumerate(K)]
    return A
def ground(by):
    use(uv, at); S = set().union(*(by[i]['cells'] for i in NORTH+MID+SOUTH+EAST)) | cells(-.5, KITA[0], 84.5, KITA[1]) | cells(-.5, MINAMI[0], 84.5, MINAMI[1]) | cells(PLAZA[0], -20, PLAZA[1], 37.4)
    keep = {c: [V.get((c[0], y, c[1])) for y in range(1, 5)] for c in edge(S)}
    L = Level(0, 3, rooms(), STYLES, S, set(), hall=True); opened = {c for c, r in L.R.items() if L.info[r][1] in OPEN}
    for c in opened & L.wall: L.wall.discard(c); L.door.add(c); col(c, 1, 3, 'air')
    for c, q in keep.items():                                              # 外の壁は、建物の外側の見た目に戻す。通りに面した店は、ガラスの窓と柱
        if c in L.wall:
            for y, b in zip(range(1, 5), q):
                if b and b != 'air': V[c[0], y, c[1]] = 'glass' if y < 4 and b == DARK else b
    return L, opened
def doors(L):
    """外の道に面した店の、外側の口"""
    for r, (n, k, d) in L.info.items():
        if k in OPEN: continue
        for lo, hi, axis, want in ((38, 42, 1, True), (118, 125, 0, True)):      # 南の天神サザン通りと、東の福岡駅通り
            q = sorted(c for c, i in L.R.items() if i == r and c in L.wall and lo < uv(c)[axis] < hi and all(V.get((c[0], y, c[1])) == 'glass' for y in (1, 2)) and any(side(c, e) in L.R and side(c, e) not in L.wall for e in ('north', 'west')))
            for c in q[len(q)//2:len(q)//2+2]: col(c, 1, 2, 'air'); L.wall.discard(c); L.door.add(c)
def fronts(L, by):
    """通りに面した2階の壁と、店の上の帯"""
    wall = set().union(*(edge(by[i]['cells']) for i in NORTH+MID+SOUTH))
    for c in wall:
        u, v = uv(c); r = L.R.get(c); near = [s for s in (KITA, MINAMI) if s[0]-1.6 <= v < s[1]+1.6]
        if not near and not CROSS[0]-1.5 < u < CROSS[1]+1.5 or r is None or c[0] == 0: continue
        if not any(n in L.R and L.info[L.R[n]][1] == 'arcade' for n in around(c, 1)) or L.info[r][1] in OPEN: continue
        V[c[0], 4, c[1]] = BAND[r % len(BAND)]; m = round(u) % 5
        for y in range(5, CEIL): V[c[0], y, c[1]] = DARK if y == 6 and m in (1, 2, 3) else FRONT[r*3 % len(FRONT)]
def tube(x, y, z, n, along='z'):
    """蛍光灯。エンドロッドを横に並べる"""
    for k in range(n): V[(x, y, z+k) if along == 'z' else (x+k, y, z)] = f'end_rod[facing={"south" if along == "z" else "east"}]'
def hang(x, y, z, n):
    for k in range(n): V[x, y-k, z] = 'iron_chain[axis=y,waterlogged=false]'
def street(L, opened):
    """床、天井、灯り、飾り"""
    for c in opened:
        k = L.info[L.R[c]][1]; u, v = uv(c); x, z = c
        if k != 'arcade': continue
        s = next((v-sum(q)/2 for q in (KITA, MINAMI) if q[0] <= v < q[1]), None); top = LOW if u > PLAZA[1]-.5 else CEIL
        V[x, 0, z] = 'polished_diorite' if s is None or abs(s) >= 3.3 else 'gray_terracotta' if abs(s) >= 2.6 or (x+z) % 2 and abs(s) < 2 else 'polished_diorite'
        if PLAZA[0] <= u < PLAZA[1]: continue
        if s is None and not (CROSS[0] <= u < CROSS[1]): continue
        for y in range(1, top): V[x, y, z] = 'air'
        V[x, top, z] = 'black_concrete'
        if top == CEIL: V[x, top+1, z] = 'light_gray_concrete' if round(u) % 6 else 'gray_concrete'
    for a, b in (KITA, MINAMI):
        m = (a+b)/2
        for i in range(30):                                                # 蛍光灯。4mおき
            u = 2+4*i
            if PLAZA[0]-1 < u < PLAZA[1]+1 or u > 119: continue
            x, z = at(u, m); tube(x, (LOW if u > PLAZA[1] else CEIL)-1, z-2, 4)
        for i, u in enumerate(range(5, 69, 8)):                            # 緑の鉢と、提灯の格子を、かわりばんこにつるす
            x, z = at(u, m); x += 1
            if i % 2:
                for p in range(-1, 2):
                    for q in range(3): V[x, 5+q, z+p] = 'lime_wool' if (p+q) % 2 else ('ochre_froglight', 'pearlescent_froglight')[(p+q+i) // 2 % 2]
            else:
                hang(x, 7, z, 1); V[x, 4, z] = 'green_concrete'
                for p in range(-2, 3):
                    for q in range(-2, 3):
                        for y in (5, 6):
                            if abs(p)+abs(q) <= (2 if y == 6 else 1) and V.get((x+p, y, z+q)) == 'air': V[x+p, y, z+q] = 'flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]' if (p*3+q+i) % 7 == 0 else 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
def canopy(L):
    """南の天神サザン通りに面した、緑色の瓦のひさしと、抜け道の入口の白い壁(2025年の写真)。歩道の上なので、柱は立てない"""
    out = {}
    for c, r in L.R.items():
        u, v = uv(c)
        if 38 < v < 41 and u < 71 and (c[0], c[1]+1) not in L.R: out[c] = u
    for (x, z), u in out.items():
        gate = CROSS[0]-1.5 <= u < CROSS[1]+1.5
        for d in (1, 2): V[x, 4, z+d] = ('black_stained_glass' if gate else 'oxidized_cut_copper') if d == 1 else 'black_stained_glass' if gate else 'oxidized_cut_copper_slab[type=bottom,waterlogged=false]'
        if gate:
            for y in range(5, 12): V[x, y, z] = 'white_concrete'
def wagons(L, opened):
    """店の前に出した、品物の台。通り道はふさがない"""
    n = 0
    for c in sorted(opened):
        u, v = uv(c); s = next((v-sum(q)/2 for q in (KITA, MINAMI) if q[0] <= v < q[1]), None)
        if s is None or PLAZA[0]-1.5 < u < PLAZA[1]+1.5 or u < 1.5 or u > 119 or CROSS[0]-1 < u < CROSS[1]+1: continue
        d = next((d for d in ('north', 'south') if side(c, d) in L.wall), None)
        if not d or any(t in L.door for t in around(c, 2)) or V.get((c[0], 1, c[1])) != 'air' or 'sign' in V.get((c[0], 2, c[1]), ''): continue
        n += 1
        if n % 3: V[c[0], 1, c[1]] = 'barrel[facing=up]'; V[c[0], 2, c[1]] = ('potted_fern', 'red_carpet', 'candle', 'yellow_carpet', 'potted_azalea_bush', 'light_blue_carpet')[n % 6]
def parking(E, h):
    """東館の屋上の駐車場(公式の概要)。車の数と色は想像"""
    r = random.Random(1972); S = E-edge(E); S = S-edge(S)
    for x, z in S: V[x, h, z] = 'white_concrete' if x % 4 == 0 and z % 14 < 5 else 'gray_concrete'
    for x in range(min(c[0] for c in S), max(c[0] for c in S)):
        for z in range(min(c[1] for c in S), max(c[1] for c in S)):
            if x % 4 == 1 and z % 14 == 0 and r.random() < .7 and {(x+a, z+b) for a in range(2) for b in range(5)} <= S:
                k = r.choice(('white', 'light_gray', 'black', 'red', 'blue'))+'_concrete'
                for a in (0, 1):
                    for b in range(4): V[x+a, h+1, z+b] = k
                    for b in (1, 2): V[x+a, h+2, z+b] = 'black_stained_glass'
def furnish(L): shops.furnish(L); lights()
