"""博多駅の外装と駅前の景観。build_landmark.py から使う。
輪郭と高さはPLATEAUのデータのまま。色、窓割り、舗装、木などは写真を見て決めた(写真の一覧は docs/design.md)。企業のロゴや看板は作らない。"""
import json, math, random
from analyze import D, W
import build_city as C
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
BAY = (767, 796)                              # 中央のガラス面のZ
CY, CZ = 30, 782                              # 大時計の中心
# 屋根つきの歩道に変える細長い建物 / ガラスの小屋(地下への入口など)に変える建物
ROOFS = ('7aaf5144', '0c6dbf3a', '19ff4d7a', '7c10ace9', '61d65567', '696b4e2c', 'c9d31724', '0f41bd4a', '3f6ee7c1', 'c858ff86', '385dbc1c', '4b1f70e5', '68d032ca')
HUTS = ('756c846d', 'd1b88553', 'ca23b431', '974cbd63', 'ac6f92d2')
KEEP_OUT = ((4392, 764, 4431, 798), (4405, 694, 4436, 708))      # 案内板への見通しと、馬の囲い。背の高い物を置かない
edge = lambda cells: {c for c in cells if any((c[0]+a, c[1]+b) not in cells for a, b in NB4)}

def facade(V, jr):
    """駅ビルの壁。左右は白い縦の板と暗いすき間、中央は大きなガラス面"""
    e = edge(jr)
    for x, z in e:
        out = [(a, b) for a, b in NB4 if (x+a, z+b) not in jr]; a, b = out[0]; west = (-1, 0) in out; t = z if a else x
        bay = west and x < 4470 and BAY[0] <= z <= BAY[1]; east = out == [(1, 0)]; inner = (x-a, z-b)
        for y in range(1, 57):
            if y >= 53: v = 'light_gray_concrete' if y < 55 else 'white_concrete'
            elif bay:                         # 下から: 入口、銅色の帯、デッキ、明るいテラス、ガラス面
                v = 'light_gray_stained_glass' if y <= 6 else 'brown_terracotta' if y <= 8 else 'smooth_stone' if y <= 10 else 'yellow_stained_glass' if y <= 15 else 'waxed_cut_copper' if y <= 17 else 'gray_concrete' if y == 18 else \
                    'white_concrete' if (y-19) % 4 == 0 else 'light_gray_concrete' if (z-BAY[0]) % 7 == 0 else 'light_blue_stained_glass' if (y-19) % 4 == 1 else 'light_gray_stained_glass'
                if y == 16 and z % 5 == 0: v = 'ochre_froglight'
            elif east: v = 'white_concrete' if t % 6 == 0 or y % 13 == 0 else 'light_gray_concrete' if y % 4 == 0 and y > 8 else 'light_blue_stained_glass'
            elif y <= 5: v = 'polished_deepslate' if t % 6 == 0 else 'white_stained_glass'
            elif y <= 18: v = 'gray_concrete' if t % 6 == 0 or y in (6, 7, 12, 18) else 'gray_stained_glass'
            elif y >= 47: v = 'light_gray_concrete' if t % 2 else 'gray_concrete'
            elif t % 2 and len(out) == 1:     # すき間は1m奥の暗い壁にする。輪郭は板の位置に残る
                if inner in jr and inner not in e: V[inner[0], y, inner[1]] = 'cyan_terracotta' if (y+t//2*4) % 9 == 0 else 'gray_concrete'; v = 'air'
                else: v = 'gray_concrete'
            else: v = 'white_concrete'
            V[x, y, z] = v

def front(V, jr, canopy):
    """正面の軒、デッキ、大時計、大屋根"""
    west = {}
    for x, z in jr: west[z] = min(x, west.get(z, 9999))
    zs = [z for z in west if west[z] < 4470 and 632 <= z <= 836]
    for z in zs:                              # 外へ向かって少し上がる、すじの入った軒
        for i in range(1, 5): V[west[z]-i, 54+(i+1)//2, z] = 'smooth_stone' if z % 2 else 'light_gray_concrete'
        if z % 4 == 0: V[west[z]-1, 54, z] = 'ochre_froglight'
        if BAY[0]-3 <= z <= BAY[1]+3:
            for i in (1, 2, 3): V[west[z]-i, 9, z] = 'smooth_stone'
            V[west[z]-3, 10, z] = 'iron_bars[north=true,south=true]'
            if z % 4 == 0: V[west[z]-2, 8, z] = 'ochre_froglight'
    for z in (773, 790):
        for y in range(10, 18): V[west[z]-1, y, z] = 'light_gray_concrete'
    fx = min(west[z] for z in range(CZ-5, CZ+6))-1       # 大時計。針と輪だけで、向こうのガラスが見える
    for a in range(-6, 7):
        for b in range(-6, 7):
            r = math.hypot(a, b)
            if 4.4 < r <= 5.4: V[fx, CY+b, CZ+a] = 'gold_block'
            elif 3.2 < r <= 4.4: V[fx, CY+b, CZ+a] = 'blue_concrete'
    for i in range(0, 12, 3): V[fx, CY+round(4*math.cos(i*math.pi/6)), CZ+round(4*math.sin(i*math.pi/6))] = 'white_concrete'
    for a, b in ((0, 0), (1, 1), (2, 1), (-1, 1), (-1, 2)): V[fx, CY+b, CZ+a] = 'black_concrete'
    # 大屋根: 白い鉄骨の格子と、枝分かれする斜めの柱
    e = edge(set(canopy))
    for (x, z), h in canopy.items():
        rib = x % 5 == 0 or z % 5 == 0 or (x, z) in e; V[x, round(h), z] = 'white_concrete' if rib else 'glass'
        if z % 5 == 0 and (x, z) not in e: V[x, round(h)-1, z] = 'iron_bars[east=true,west=true]'
        if x % 10 == 0 and z % 10 == 0: V[x, round(h)-1, z] = 'sea_lantern'
    for z in (769, 795, 814):
        for x in (4449,):
            for y in range(1, 5): V[x, y, z] = 'white_concrete'
            for dx, dz in ((-8, -6), (-8, 6), (7, -6), (7, 6)):
                q = (x+dx, z+dz)
                if q not in canopy: q = min(canopy, key=lambda c: math.dist(c, q))
                top = round(canopy[q])-1
                for y in range(4, top+1):
                    k = (y-4)/(top-4); p = (x+round((q[0]-x)*k), y, z+round((q[1]-z)*k))
                    if V.get(p, 'air') in ('air', 'iron_bars[east=true,west=true]'): V[p] = 'white_concrete'
    return west

def covered(V, by, g, taken):
    """屋根つきの歩道と、ガラスの小屋"""
    for i in ROOFS:
        b = by[i]; cs, h = b['cells'], b['h']; e = edge(cs); last = []
        for x, z in sorted(cs, key=lambda c: (c[1], c[0])):
            if (x, z) in taken: continue
            for y in range(0, h+1): V[x, y, z] = 'air'
            V[x, 0, z] = 'polished_andesite' if (x+z) % 2 else 'stone_bricks'
            V[x, h, z] = 'white_concrete' if (x, z) in e or (x+z) % 5 else 'glass'
            if (x, z) not in e and x % 6 == 0 and z % 6 == 0: V[x, h, z] = 'sea_lantern'
        for c in sorted(e, key=lambda c: (c[1], c[0])):                      # 柱は縁に約6mごと
            if c not in taken and all(math.dist(c, p) >= 6 for p in last):
                last.append(c)
                for y in range(1, h): V[c[0], y, c[1]] = 'white_concrete'
    for i in HUTS:
        b = by[i]; cs, h = b['cells'], b['h']; e = edge(cs); f = edge(cs-e)
        for x, z in cs-taken:
            t = x+z
            for y in range(1, h): V[x, y, z] = 'air' if (x, z) not in e else 'white_concrete' if t % 5 == 0 else 'light_gray_stained_glass'
            V[x, h, z] = 'light_gray_concrete' if (x, z) in e | f else 'moss_block'

def car(V, x, z, c):
    """南北向きの車。長さ4、幅2"""
    for i in range(4):
        for a in (0, 1): V[x+a, 1, z+i] = c
    for i in (1, 2):
        for a in (0, 1): V[x+a, 2, z+i] = 'black_stained_glass'

def green(V, cells, tree, rnd, gap, taken):
    """植え込み: 縁石の内側に低い木、間に高い木"""
    e = edge(cells); last = []
    for x, z in sorted(cells):
        if (x, z) in taken: continue
        V[x, 0, z] = 'smooth_stone' if (x, z) in e else 'grass_block'
        if (x, z) not in e: V[x, 1, z] = 'azalea_leaves[persistent=true]' if rnd.random() < .8 else 'flowering_azalea_leaves[persistent=true]'
    for c in sorted(cells-e, key=lambda c: rnd.random()):
        if all(math.dist(c, p) >= gap for p in last): last.append(c); tree(c[0], c[1], 'broad', rnd)

def plazas(V, by, g, built, tree):
    """博多口の広場、タクシー乗り場のロータリー、筑紫口の駅前"""
    rnd = random.Random(11); sub = {(b[0], b[2]) for b in json.load(open(f'{D}/subway_expect.json'))['blocks'] if b[1] >= -1}
    taken = {(x+a, z+b) for x, z in sub for a in (-1, 0, 1) for b in (-1, 0, 1)}
    kind = lambda x, z: g[z*W+x]; far = lambda x, z, n: all((x+a, z+b) not in built and (x+a, z+b) not in taken for a in range(-n, n+1) for b in range(-n, n+1))
    clear = lambda x, z: any(a <= x <= c and b <= z <= d for a, b, c, d in KEEP_OUT)
    covered(V, by, g, taken)
    # 博多口: 駅へ向かう濃淡のしま模様
    for z in range(712, 843):
        for x in range(4398, 4466):
            if kind(x, z) == C.LOT and ((x, z) not in built or (x, z) in by['b0d92def']['cells']) and (x, z) not in sub:
                V[x, 0, z] = 'polished_diorite' if z % 11 in (0, 1, 5) else 'andesite' if z % 11 in (3, 8) else 'polished_andesite'
    for z0, z1 in ((728, 758), (800, 820)):   # 木かげのベンチ。中央の見通しは空ける
        for z in range(z0, z1, 9):
            for x in (4414, 4424, 4434):
                if not all(far(x+a, z+b, 1) for a in range(-3, 4) for b in range(-3, 4)) or clear(x, z): continue
                tree(x, z, 'broad', rnd)
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        if a or b: V[x+a, 1, z+b] = 'smooth_quartz_slab[type=bottom]'
    for x in range(4406, 4436, 10):           # 街灯
        for z in (725, 760, 799):
            if far(x, z, 1) and not (z > 764 and z < 798):
                for y in range(1, 5): V[x, y, z] = 'andesite_wall'
                V[x, 5, z] = 'sea_lantern'
    for x in (4418, 4420, 4422):              # 広場の案内板(文字なし)
        for y in (1, 2, 3): V[x, y, 800] = 'white_concrete' if y != 2 else 'light_blue_concrete'
    # ロータリー: 丸い植え込みと、客を待つタクシー
    isl = {(x, z) for x in range(4410, 4452) for z in range(655, 692) if ((x-4434)/13)**2+((z-673)/9)**2 <= 1 and far(x, z, 2) and kind(x, z) == C.ROAD}
    green(V, isl, tree, rnd, 7, taken)
    for i, z in enumerate((678, 684, 690, 696, 702)):
        if all(far(4454+a, z+b, 0) for a in (0, 1) for b in range(4)): car(V, 4454, z, ('black_concrete', 'white_concrete', 'black_concrete', 'red_concrete', 'black_concrete')[i])
    # 筑紫口: 車道、植え込み、車
    lot = {(x, z) for x in range(4641, 4677) for z in range(698, 736) if kind(x, z) == C.LOT and far(x, z, 1)}
    for x, z in lot: V[x, 0, z] = 'white_concrete' if x in (4650, 4666) and z % 5 < 2 else 'gray_concrete'
    green(V, {(x, z) for x, z in lot if 4655 <= x <= 4661 and 704 <= z <= 729}, tree, rnd, 7, taken)
    for x, z, c in ((4644, 704, 'black_concrete'), (4644, 711, 'white_concrete'), (4644, 718, 'black_concrete'), (4670, 709, 'light_gray_concrete')): car(V, x, z, c)

def chikushi(V, by, sk):
    """筑紫口側の駅ビル。横長の窓が帯のように並ぶ灰色の壁"""
    b = next(v for k, v in by.items() if k.startswith('d1b9df')); cs, h = b['cells'], b['h']; under = by['c9d31724']['cells']
    zn = min(z for _, z in cs)
    for x, z in edge(cs):
        out = [(x+a, z+c) for a, c in NB4 if (x+a, z+c) not in cs]
        if all(o in sk for o in out): continue
        t = z if (x+1, z) in out or (x-1, z) in out else x
        for y in range(1, h):
            if y <= 5: v = 'polished_andesite' if t % 6 == 0 else 'white_stained_glass'
            elif y <= 8: v = 'brown_terracotta' if y < 8 else 'light_gray_concrete'
            elif z < zn+9 or y >= h-2: v = 'light_gray_concrete'
            else: v = 'gray_stained_glass' if (y-9) % 5 in (2, 3) and t % 8 else 'smooth_stone' if (y-9) % 5 == 4 else 'light_gray_concrete'
            V[x, y, z] = v
