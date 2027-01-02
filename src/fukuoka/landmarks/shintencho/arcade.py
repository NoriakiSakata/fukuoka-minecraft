"""北通りと南通り。黒い天井、細長い蛍光灯、白と茶の市松の床、つるした緑と提灯の飾り(2024年と2023年の写真)。両わきの店は stores.py の並び"""
import math, random
from fukuoka.landmarks.akarenga_town.build import GLASS as DARK, rooftop, skin
from fukuoka.landmarks.common import V, col, edge, fence
from fukuoka.landmarks.inside.engine import Level, around, box, lights, side, use
from fukuoka.landmarks.parco import shops
from fukuoka.landmarks.parco.floors import STYLES as PARCO
from fukuoka.landmarks.shintencho import stores
from fukuoka.landmarks.shintencho.shape import AXIS, CROSS, EAST, KITA, MID, MINAMI, NORTH, PLAZA, SOUTH, at, cells, uv
OPEN = ('arcade', 'plaza', 'lobby')
STYLES = dict(PARCO) | dict(arcade=dict(floor=lambda u, v: 'polished_diorite', wall='white_concrete', walled=False), plaza=dict(floor=lambda u, v: 'polished_granite', wall='white_concrete', walled=False),
    lobby=dict(floor=lambda u, v: 'polished_andesite', wall='smooth_quartz', walled=False))
CREAM, BRICK, PALE = ('smooth_sandstone', 'smooth_quartz', DARK, 'grid', 6), ('bricks', 'smooth_quartz', DARK, 'grid', 5), ('white_terracotta', 'light_gray_concrete', DARK, 'grid', 5)
LOUVER = ('light_gray_concrete', 'polished_andesite', DARK, 'blank', 6)      # 東館。写真の、灰色の細い横板の壁
CEIL = 8                                                                   # 天井の高さ

def blocks(by):
    """建物の外側。通りの側は、あとで店の壁にする"""
    for ids, st in ((NORTH, BRICK), (MID, PALE), (SOUTH, CREAM), (EAST, LOUVER)):
        for i in ids:
            b = by[i]; r = random.Random(i); fl = 5 if i in EAST else 3
            for c in b['cells']: col(c, 1, b['h'], 'air')                  # 元の箱の建物を空にする
            skin(b['cells'], b['h'], fl, st, AXIS, r)
            if i not in EAST: rooftop(b['cells'], b['h'], r, st)
LOBBY = ((5.5, 29.3, 8.5, 41), (-.5, 34.6, 10, 41))                     # 社員食堂への入口と階段の部屋
def rooms():
    A = [('', box(-9, KITA[0], 130, KITA[1]), 'arcade', None), ('', box(-9, MINAMI[0], 130, MINAMI[1]), 'arcade', None), ('', box(CROSS[0], 0, CROSS[1], 41), 'arcade', None), ('', box(PLAZA[0], -22, PLAZA[1], 41), 'plaza', None), ('', lambda u, v: any(a <= u < c and b <= v < d for a, b, c, d in LOBBY), 'lobby', None)]
    n = 0
    for (u0, u1), (v0, v1), K in stores.ROWS:
        w = (u1-u0)/len(K)
        for i, k in enumerate(K): A.append((k['label'], box(u1-w*(i+1), v0, u1-w*i, v1), stores.key(n), None)); n += 1
    return A
def store(L, r):
    """その部屋の店の設定。店でなければNone"""
    k = L.info[r][1]; return stores.TABLE[int(k[4:])] if k.startswith('shin') else None
def ground(by):
    use(uv, at); stores.register(STYLES); S = set().union(*(by[i]['cells'] for i in NORTH+MID+SOUTH+EAST)) | cells(-.5, KITA[0], 84.5, KITA[1]) | cells(-.5, MINAMI[0], 84.5, MINAMI[1]) | cells(PLAZA[0], -20, PLAZA[1], 37.4)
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
    for c in L.wall | L.door:
        u, v = uv(c); r = L.R[c]
        if not any(side(c, d) in L.R and L.info[L.R[side(c, d)]][1] == 'arcade' for d in ('north', 'south', 'east', 'west')): continue
        k = store(L, r); m = round(u) % 5
        if not k: continue
        V[c[0], 4, c[1]] = k['band']
        for y in range(5, CEIL): V[c[0], y, c[1]] = DARK if y == 6 and m in (1, 2, 3) else k['upper']
def hang(x, y, z, n):
    for k in range(n): V[x, y-k, z] = 'iron_chain[axis=y,waterlogged=false]'
def street(L, opened):
    """床、天井、灯り、飾り"""
    for c in opened:
        k = L.info[L.R[c]][1]; u, v = uv(c); x, z = c
        if k != 'arcade': continue
        s = next((v-sum(q)/2 for q in (KITA, MINAMI) if q[0] <= v < q[1]), None); top = CEIL
        V[x, 0, z] = 'polished_diorite' if s is None or abs(s) >= 3.3 else 'light_gray_terracotta' if abs(s) >= 2.6 or (x+z) % 2 and abs(s) < 2 else 'polished_diorite'
        if PLAZA[0] <= u < PLAZA[1]: continue
        if s is None and not (CROSS[0] <= u < CROSS[1]): continue
        for y in range(1, top): V[x, y, z] = 'air'
        V[x, top, z] = 'black_concrete'
        if u < PLAZA[1]: V[x, top+1, z] = 'light_gray_concrete' if round(u) % 6 else 'gray_concrete'
    for a, b in (KITA, MINAMI):
        m = (a+b)/2
        for i in range(60):                                                # 蛍光灯。2mおき。2023年の写真では、通りをまたぐ白い灯りが、すき間なく続く
            u = 1+2*i
            if PLAZA[0]-1 < u < PLAZA[1]+1 or u > 119: continue
            x, z = at(u, m)
            for q in range(-2, 3):
                if V.get((x, CEIL, z+q)) == 'black_concrete': V[x, CEIL, z+q] = 'sea_lantern'
        for i, u in enumerate((*range(5, 69, 8), 92, 100, 108, 116)):                            # 緑の鉢と、提灯の格子を、かわりばんこにつるす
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
OUT = dict(box=('barrel[facing=up]', ('brown_carpet', 'white_carpet', 'red_carpet', 'potted_fern')), book=('chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]', ('light_blue_carpet', 'yellow_carpet', 'red_carpet')), fruit=('barrel[facing=up]', ('melon', 'pumpkin', 'hay_block[axis=y]')),
    tea=('spruce_planks', ('green_carpet', 'flower_pot', 'potted_bamboo')), shoe=('white_concrete', ('gray_carpet', 'brown_carpet', 'black_carpet')), umbrella=('barrel[facing=up]', ('potted_red_mushroom', 'potted_warped_fungus', 'potted_crimson_fungus')), barrel=('barrel[facing=up]', ('lantern[hanging=false,waterlogged=false]', 'brown_carpet')))
RACK = ('black', 'red', 'white', 'blue', 'light_gray', 'green', 'purple')
def wagons(L, opened):
    """店の前に出した、品物の台、服のラック、ひさし、のれん。通り道はふさがない"""
    n = 0
    for c in sorted(opened):
        u, v = uv(c); x, z = c; s = next((v-sum(q)/2 for q in (KITA, MINAMI) if q[0] <= v < q[1]), None)
        if s is None or u < 1.5 or u > 119: continue
        d = next((d for d in ('north', 'south') if side(c, d) in L.R and L.info[L.R[side(c, d)]][1].startswith('shin')), None)
        if not d: continue
        k = store(L, L.R[side(c, d)]); w = side(c, d)
        if k['awning']: V[x, 4, z] = ('red_wool' if (x+z) % 2 else 'white_wool') if k['awning'] == 'stripe' else k['awning']+'_wool'
        if k['cloth'] and V.get((w[0], 3, w[1])) in ('glass', 'air', 'smooth_quartz') : V[w[0], 3, w[1]] = k['cloth']+'_wool'      # のれん。入口の上に下がる布
        if not k['out'] or PLAZA[0]-1.5 < u < PLAZA[1]+1.5 or CROSS[0]-1 < u < CROSS[1]+1 or any(t in L.door for t in around(c, 1)) or V.get((x, 1, z)) != 'air' or 'sign' in V.get((x, 2, z), ''): continue
        n += 1
        if k['out'] == 'rack': V[x, 1, z] = fence('spruce_fence', set()); V[x, 2, z] = RACK[n % 7]+'_wool'
        elif n % 4: b, t = OUT[k['out']]; V[x, 1, z] = b; V[x, 2, z] = t[n % len(t)]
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
def glow(L, opened):
    """店の中の天井の灯りと、通りに張り出す、光る袖看板。色だけで、文字は入れない"""
    warm = {n for n, (_, k, _) in L.info.items() if k.startswith('shin') and (store(L, n)['kind'] in stores.EAT or store(L, n)['floor'] in ('dark_oak_planks', 'oak_planks'))}
    for c, n in L.R.items():
        k = L.info[n][1]; u, v = uv(c)
        if (k.startswith('shin') or k == 'lobby') and c not in L.wall and round(u) % 3 == 1 and round(v) % 3 == 1 and V.get((c[0], 4, c[1])) == 'smooth_quartz': V[c[0], 4, c[1]] = 'ochre_froglight' if n in warm else 'sea_lantern'
    done = []
    for c in sorted(opened):
        u, v = uv(c); x, z = c; d = next((d for d in ('north', 'south') if side(c, d) in L.R and L.info[L.R[side(c, d)]][1].startswith('shin')), None)
        if L.info[L.R[c]][1] != 'arcade' or not d or PLAZA[0]-1 < u < PLAZA[1]+1 or any(V.get((x, y, z)) != 'air' for y in (4, 5, 6)) or any(abs(u-a) < 3.5 and abs(v-b) < 2 for a, b in done): continue
        n = L.R[side(c, d)]; done.append((u, v)); V[x, 5, z] = 'ochre_froglight' if n in warm else 'sea_lantern'; V[x, 6, z] = store(L, n)['band']
def stall(L):
    """間口が3mの鯛焼き屋。通りから見える奥に、火の入ったかまどと、品物の棚を置く(並べ方は想像)"""
    for n, (_, k, _) in L.info.items():
        if not k.startswith('shin') or store(L, n)['kind'] != 'fish': continue
        C = {c for c in L.R if L.R[c] == n}; free = {c for c in C if V.get((c[0], 1, c[1])) == 'air' and V.get((c[0], 2, c[1])) == 'air'}; front = max(c[1] for c in free)
        for i, (x, z) in enumerate(sorted(c for c in free if c[1] > front-4 and side(c, 'north') in C-free)):
            V[x, 1, z-1] = 'smoker[facing=south,lit=true]'
            for y in (2, 3): shops.shelf(x, y, z-1, 'south', k, i+y)
            V[x, 4, z+1] = 'ochre_froglight'
def furnish(L):
    hold = shops.noren; shops.noren = lambda L, r: None                    # のれんは wagons で、店ごとの色にする
    shops.furnish(L); shops.noren = hold; lights()
