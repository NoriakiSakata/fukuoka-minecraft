"""博多駅の外装と駅前の景観。landmarks/hakata_station/build.py から使う。
輪郭と高さはPLATEAUのデータのまま。色、窓割り、舗装、木などは写真を見て決めた。企業のロゴや看板は作らない。"""
import json, math, random
from fukuoka.paths import D
from fukuoka.landmarks.common import car
from fukuoka.source.analyze import W
from fukuoka.city import build as C
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
BAY, LOW = (703, 731), (767, 796)             # 大時計のあるガラス面のZ(屋根つき歩道の突き当たり) / 大屋根の後ろのZ
CY, CZ = 28, 717                              # 大時計の中心
# 屋根つきの歩道に変える細長い建物 / ガラスの小屋(地下への入口など)に変える建物
ROOFS = ('7aaf5144', '0c6dbf3a', '19ff4d7a', '7c10ace9', '61d65567', '696b4e2c', 'c9d31724', '0f41bd4a', '3f6ee7c1', 'c858ff86', '385dbc1c', '4b1f70e5', '68d032ca')
HUTS = ('756c846d', 'd1b88553', 'ca23b431', '974cbd63', 'ac6f92d2')
# 写真から位置を読んだ広場の木(博多口を正面の上空から写した写真。誤差は1〜3m)。案内板への見通しをふさぐ2本は省いた
# 駅前の木。国土地理院の空中写真から読んだ位置。北は茂った木立、南は細い木の2列
TREES = ((4408, 718), (4447, 718), (4453, 717), (4407, 727), (4413, 726), (4420, 728), (4427, 726), (4433, 728), (4453, 725), (4417, 734), (4424, 735), (4431, 734),
         (4438, 736), (4445, 733), (4451, 735), (4413, 741), (4419, 743), (4427, 742), (4434, 741), (4441, 743), (4448, 741), (4431, 749), (4438, 751), (4445, 749), (4411, 664), (4409, 671), (4408, 693),
         (4413, 688), (4407, 700))
YOUNG = ((4407, 777), (4415, 777), (4423, 777), (4407, 790), (4415, 790), (4423, 790), (4419, 803), (4419, 811))
edge = lambda cells: {c for c in cells if any((c[0]+a, c[1]+b) not in cells for a, b in NB4)}

def facade(V, jr):
    """駅ビルの壁。白い縦の板と暗いすき間。大時計の所は大きなガラス面、大屋根の後ろは低い階だけガラス"""
    e = edge(jr)
    for x, z in e:
        out = [(a, b) for a, b in NB4 if (x+a, z+b) not in jr]; a, b = out[0]; west = (-1, 0) in out; t = z if a else x
        bay = west and x < 4470 and BAY[0] <= z <= BAY[1]; low = west and x < 4470 and LOW[0] <= z <= LOW[1]; east = out == [(1, 0)]; inner = (x-a, z-b)
        for y in range(1, 57):
            if y >= 53: v = 'light_gray_concrete' if y < 55 else 'white_concrete'
            elif bay:                         # 下から: 入口、銅色の帯、デッキ、明るいテラス、ガラス面
                v = 'light_gray_stained_glass' if y <= 6 else 'brown_terracotta' if y <= 8 else 'smooth_stone' if y <= 10 else 'yellow_stained_glass' if y <= 15 else 'waxed_cut_copper' if y <= 17 else 'gray_concrete' if y == 18 else \
                    'white_concrete' if (y-19) % 4 == 0 else 'light_gray_concrete' if (z-BAY[0]) % 7 == 0 else 'light_blue_stained_glass' if (y-19) % 4 == 1 else 'light_gray_stained_glass'
                if y == 16 and z % 5 == 0: v = 'ochre_froglight'
            elif low and (y <= 18 or 773 <= z and y <= 30):                       # 灰色の柱と、暗いガラス
                v = 'light_gray_stained_glass' if y <= 6 else 'gray_concrete' if y <= 8 or y in (18, 30) else 'smooth_stone' if y <= 10 else 'gray_stained_glass'
                if (z-LOW[0]) % 8 == 0 and not (y <= 4 and 780 <= z <= 786): v = 'gray_concrete' if y > 10 else 'polished_deepslate'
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
    for z in (709, 725):                      # ガラス面の下のテラスの柱
        for y in range(10, 18): V[west[z]-1, y, z] = 'light_gray_concrete'
    for y in range(19, 58): V[west[768]-1, y, 768] = 'gray_concrete'     # 大屋根の北の端の上に立つ、細い柱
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
    for z in (778, 811):
        for x in (4449,):
            for y in range(1, 5): V[x, y, z] = 'white_concrete'
            for dx, dz in ((-8, -8), (-8, 8), (7, -8), (7, 8)):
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

def green(V, cells, tree, rnd, gap, taken):
    """植え込み: 縁石の内側に低い木、間に高い木"""
    e = edge(cells); last = []
    for x, z in sorted(cells):
        if (x, z) in taken: continue
        V[x, 0, z] = 'smooth_stone' if (x, z) in e else 'grass_block'
        if (x, z) not in e: V[x, 1, z] = 'azalea_leaves[persistent=true]' if rnd.random() < .8 else 'flowering_azalea_leaves[persistent=true]'
    for c in sorted(cells-e, key=lambda c: rnd.random()):
        if all(math.dist(c, p) >= gap for p in last): last.append(c); tree(c[0], c[1], 'broad', rnd)

def taxi_pool(V, kind, far, tree, rnd):
    """タクシーの待機場。車の区画、中の木、南の植え込み、北の中州、道路側の石畳。位置は写真から読んだ"""
    road = lambda x, z, n=0: kind(x, z) == C.ROAD and far(x, z, n)
    for z in (674, 677, 680, 683, 689):       # 列ごとの区画。車は東西向き
        for k in range(6):
            x = 4420+5*k
            for i in range(4): V[x+i, 0, z] = V[x+i, 0, z+3] = 'white_concrete'
            if rnd.random() < .85: car(V, x, z+1, rnd.choices(('white_concrete', 'yellow_concrete', 'black_concrete', 'light_gray_concrete', 'red_concrete'), (55, 18, 14, 10, 3))[0], True)
    def strip(cs, trees):
        for x, z in cs:
            if road(x, z): V[x, 0, z] = 'grass_block'; V[x, 1, z] = 'azalea_leaves[persistent=true]'
        for x, z in trees: tree(x, z, 'small', rnd)
    strip([(x, 687) for x in range(4420, 4449)], ((4426, 687), (4434, 687), (4442, 687)))
    strip([(x, z) for x in range(4421, 4449) for z in (701, 702)], ((4426, 702), (4442, 702)))
    strip([(x, 666+(x-4418)//8+a) for x in range(4418, 4450) for a in (0, 1)], ((4427, 667), (4438, 668), (4445, 669)))
    for i, c in enumerate(('yellow_concrete', 'black_concrete', 'white_concrete', 'black_concrete', 'yellow_concrete')):      # 歩道ぞいの乗り場で待つ車
        x = 4419+6*i
        if all(far(x+a, z, 0) for a in range(4) for z in (704, 705)): car(V, x, 704, c, True)
    for x in range(4398, 4413):               # 道路側の石畳
        for z in range(669, 706):
            if road(x, z): V[x, 0, z] = 'smooth_stone' if x in (4398, 4412) else 'polished_andesite' if x % 3 and z % 3 else 'polished_diorite'

def bus_stop(V, by):
    """道路ぞいの、長い屋根のバス停。データの屋根はZ=724で切れるので、写真と地図に合わせてZ=745まで延ばす"""
    for x, z in by['71eb20b5']['cells']:
        for y in range(1, by['71eb20b5']['h']+1): V[x, y, z] = 'air'
    for z in range(712, 746):
        for x in range(4398, 4403): V[x, 0, z] = 'smooth_stone' if x == 4398 else 'polished_andesite' if (x+z) % 2 else 'stone_bricks'
    for z in range(725, 746):
        for x in range(4400, 4403 if z > 739 else 4404):
            V[x, 4, z] = 'sea_lantern' if x == 4401 and z % 7 == 0 else 'white_concrete' if x == 4400 or z == 745 or (x+z) % 5 else 'glass'
        if z % 8 == 1:
            for y in (1, 2, 3): V[4400, y, z] = 'white_concrete'
    for z in (716, 722, 729, 735, 742):       # 時刻表の板とベンチ
        for y in (1, 2): V[4400, y, z] = 'light_blue_concrete'
        for a in (1, 2): V[4402, 1, z+a] = 'smooth_quartz_slab[type=bottom]'

def plazas(V, by, g, built, tree):
    """博多口の広場、タクシー乗り場のロータリー、筑紫口の駅前"""
    rnd = random.Random(11); sub = {(b[0], b[2]) for b in json.load(open(f'{D}/subway_expect.json'))['blocks'] if b[1] >= -1}
    taken = {(x+a, z+b) for x, z in sub for a in (-1, 0, 1) for b in (-1, 0, 1)}
    kind = lambda x, z: g[z*W+x]; far = lambda x, z, n: all((x+a, z+b) not in built and (x+a, z+b) not in taken for a in range(-n, n+1) for b in range(-n, n+1))
    covered(V, by, g, taken)
    # 博多口: 駅へ向かう濃淡のしま模様
    for z in range(712, 843):
        for x in range(4398, 4466):
            if kind(x, z) == C.LOT and ((x, z) not in built or (x, z) in by['b0d92def']['cells']) and (x, z) not in sub:
                V[x, 0, z] = 'polished_diorite' if z % 11 in (0, 1, 5) else 'andesite' if z % 11 in (3, 8) else 'polished_andesite'
    for n, (x, z) in enumerate(TREES+YOUNG):
        if not far(x, z, 1): print('木を置けない', (x, z)); continue
        tree(x, z, 'broad' if n < len(TREES) else 'small', rnd)
        if n % 4 == 0 and all(kind(x+a, z+b) == C.LOT and far(x+a, z+b, 0) for a in (-1, 0, 1) for b in (-1, 0, 1)):      # 木かげのベンチ
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if a or b: V[x+a, 1, z+b] = 'smooth_quartz_slab[type=bottom]'
    for x in range(4406, 4456, 10):           # 街灯
        for z in (725, 739, 760, 799):
            if far(x, z, 1) and not (z > 764 and z < 798) and all(math.dist((x, z), t) > 4.5 for t in TREES+YOUNG):
                for y in range(1, 5): V[x, y, z] = 'andesite_wall'
                V[x, 5, z] = 'sea_lantern'
    for x in (4418, 4420, 4422):              # 広場の案内板(文字なし)
        for y in (1, 2, 3): V[x, y, 800] = 'white_concrete' if y != 2 else 'light_blue_concrete'
    taxi_pool(V, kind, far, tree, rnd); bus_stop(V, by)
    # 筑紫口: 車道、植え込み、車
    lot = {(x, z) for x in range(4641, 4677) for z in range(698, 736) if kind(x, z) == C.LOT and far(x, z, 1)}
    for x, z in lot: V[x, 0, z] = 'white_concrete' if x in (4650, 4666) and z % 5 < 2 else 'gray_concrete'
    hut = {c for c in lot if math.dist(c, (4661, 728)) <= 5}       # 八角の屋根の休憩所と、そのまわりの緑。位置は空中写真から
    green(V, {c for c in lot if 5 < math.dist(c, (4661, 728)) <= 8 or 4655 <= c[0] <= 4668 and c[1] <= 701 or c[0] >= 4673 and 704 <= c[1] <= 722}, tree, rnd, 6, taken)
    for x, z in hut:
        r = math.dist((x, z), (4661, 728)); V[x, 0, z] = 'polished_andesite'; V[x, 4+(r < 3.4)+(r < 1.5), z] = 'white_concrete' if x == 4661 or z == 728 or abs(x-4661) == abs(z-728) else 'light_gray_stained_glass'
        if (abs(x-4661), abs(z-728)) in ((4, 2), (2, 4)):
            for y in (1, 2, 3): V[x, y, z] = 'andesite_wall'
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
