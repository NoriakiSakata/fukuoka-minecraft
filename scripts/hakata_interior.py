"""博多駅の内装。build_landmark.py から使う。1階のコンコースと改札口、ホームの設備、3階の広間を作る。
床、柱、天井、改札機の見た目は写真を見て決めた(写真の一覧は docs/design.md)。広さ、位置、数は推定。店と広告は作らない。"""
import random
HZ0, HZ1 = 776, 789                           # 改札の外の通路のZ
N0, S1 = 768, 797                             # 改札の中は、通路の北と南に8mずつ
NX, SX = (4504, 4576), (4567, 4614)           # 改札の中のX: 北=在来線、南=新幹線
HALL = (4465, 4496, 716, 766); HY = 13        # 3階の広間の範囲と床の高さ
STAIR = (4482, 4494)                          # 吹き抜けから広間へ上る階段のX
def put(V, x0, y0, z0, x1, y1, z1, b):
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            for y in range(y0, y1+1): V[x, y, z] = b
def floor(x, z): return 'polished_diorite' if x % 6 else 'gray_concrete'      # 白い石に、濃い灰色のしま
def pillar(V, x, z, y0, y1, rnd, a, b, rate=.3):
    """2m角の柱。木の枝と葉の模様は、2種類のブロックを混ぜて表す"""
    put(V, x, y0, z, x+1, y0, z+1, 'smooth_stone')
    for y in range(y0+1, y1+1):
        for i in (0, 1):
            for j in (0, 1): V[x+i, y, z+j] = b if rnd.random() < rate else a

def concourse(V):
    """階段より先に呼ぶ。改札の中の部屋を掘り、床、天井、壁を張る"""
    for (x0, x1), z0, z1, wall in ((NX, N0, HZ0-1, N0-1), (SX, HZ1+1, S1, S1+1)):
        for z in range(z0, z1+1):
            for x in range(x0, x1+1):
                V[x, 0, z] = floor(x, z); put(V, x, 1, z, x, 4, z, 'air')
        for z in range(min(z0, wall), max(z1, wall)+1):
            for x in ((x0-1, x1+1) if z != wall else range(x0-1, x1+2)): put(V, x, 1, z, x, 4, z, 'white_concrete' if (x+z) % 6 == 0 else 'smooth_quartz')
    cells = [(x, z) for z in range(HZ0, HZ1+1) for x in range(4498, 4616)]+[(x, z) for (x0, x1), z0, z1 in ((NX, N0, HZ0-1), (SX, HZ1+1, S1)) for z in range(z0, z1+1) for x in range(x0, x1+1)]
    for x, z in cells:                        # 天井は白。線路の真下だけは、上から見えるので石にする
        top = V.get((x, 6, z), 'air'); V[x, 5, z] = 'sea_lantern' if x % 5 < 3 and z % 4 == 2 else 'smooth_stone' if top == 'air' or top.startswith('rail') else 'white_concrete'

def fittings(V, sign, west):
    """階段のあとに呼ぶ"""
    rnd = random.Random(21); wall = lambda x, y, z, f, *t: sign(x, y, z, f'oak_wall_sign[facing={f}]', list(t))
    for z in range(HZ0, HZ1+1):
        for x in range(west[z], 4626):
            if V.get((x, 0, z)) in ('polished_andesite', 'polished_diorite'): V[x, 0, z] = 'yellow_terracotta' if z == 783 else floor(x, z)
    for z in range(768, 798):                 # 吹き抜けの床
        for x in range(west[z]+1, 4497):
            if V.get((x, 0, z)) in ('polished_andesite', 'polished_diorite'): V[x, 0, z] = floor(x, z)
    for x in range(4506, 4616, 11):           # 青緑色の柱
        for z in (778, 786): pillar(V, x, z, 1, 4, rnd, 'prismarine_bricks', 'dark_prismarine', .18)
    for x in (4480, 4490): pillar(V, x, 792, 1, 19, rnd, 'white_concrete', 'light_blue_glazed_terracotta')
    # 改札口。機械1m、通り道1m
    for z, d, x0, x1, c, f, t in ((HZ0-1, -1, 4513, 4550, 'red_carpet', 'south', ('在来線', '中央改札口')), (HZ1+1, 1, 4578, 4602, 'blue_carpet', 'north', ('新幹線', '中央改札口'))):
        a, b = NX if d < 0 else SX
        for x in range(a, b+1):
            gate = x0 <= x <= x1
            if gate and x % 2:
                for i in (0, 1): V[x, 1, z+d*i] = 'polished_andesite' if i else 'light_gray_concrete'; V[x, 2, z+d*i] = c
            elif not gate:
                for y in (1, 2, 3): V[x, y, z] = 'smooth_quartz' if x % 6 == 0 else 'glass'
            V[x, 4, z] = 'black_concrete' if gate else 'white_concrete'
        for x in range(x0+4, x1-2, 12): wall(x, 4, z-d, f, '', *t); wall(x+2, 4, z-d, f, '', '発車案内', 'のりばは中で')
        # 係員の窓口
        q = x1+3; put(V, q, 1, z, q+4, 1, z, 'smooth_quartz'); put(V, q, 2, z, q+4, 3, z, 'glass'); V[q+2, 2, z] = 'air'; wall(q+2, 4, z-d, f, '', '改札窓口')
    for x in range(4540, 4560, 2):            # きっぷ売り場
        V[x, 1, HZ1+1] = 'gray_concrete'; V[x, 2, HZ1+1] = 'light_blue_concrete'; V[x, 3, HZ1+1] = 'white_concrete'
    wall(4549, 4, HZ1, 'north', '', 'きっぷうりば')
    for x in (4500, 4562): wall(x, 3, HZ1, 'north', '博多口 →', '← 筑紫口')
    put(V, 4484, 1, 793, 4487, 1, 793, 'smooth_quartz'); put(V, 4484, 1, 794, 4484, 1, 795, 'smooth_quartz'); put(V, 4487, 1, 794, 4487, 1, 795, 'smooth_quartz'); wall(4485, 1, 792, 'north', '', '案内所')
    hall(V, wall, rnd)

def hall(V, wall, rnd):
    """3階の広間。白い柱、明るい天井、窓際のベンチ。吹き抜けの階段から上る"""
    x0, x1, z0, z1 = HALL; top = HY+11
    for z in range(z0, z1+1):
        for x in range(x0, x1+1):
            V[x, HY, z] = 'polished_andesite' if z % 8 == 0 else 'smooth_stone'; put(V, x, HY+1, z, x, top-1, z, 'air')
            V[x, top, z] = 'sea_lantern' if x % 4 == 0 and z % 4 == 0 else 'white_concrete'; V[x, HY-1, z] = 'light_gray_concrete'
    for z in range(z0-1, z1+2):               # 東は黒っぽい壁と、斜めの大きなガラスの代わりの高窓
        for y in range(HY, top+1): V[x1+1, y, z] = 'gray_concrete' if z % 6 == 0 or y in (HY+4, HY+5, top) else 'white_stained_glass' if y < HY+4 else 'light_gray_stained_glass'
    for x in range(x0, x1+1):
        for y in range(HY, top+1): V[x, y, z0-1] = 'gray_concrete' if y in (HY, top) or x % 5 == 0 else 'light_gray_stained_glass'
        for y in range(HY, 21): V[x, y, z1+1] = 'smooth_quartz'
        for y in range(21, top+1): V[x, y, z1+1] = 'white_concrete'
    for z in range(z0+5, z1-4, 11): pillar(V, 4474, z, HY+1, top-1, rnd, 'white_concrete', 'light_blue_glazed_terracotta')
    for z in range(z0+4, z1-8, 11):           # 木のベンチと鉢植え
        for i in range(4): V[4468, HY+1, z+i] = 'spruce_slab[type=bottom]'; V[4490, HY+1, z+i] = 'spruce_slab[type=bottom]'
        V[4468, HY+1, z+4] = 'potted_azalea_bush'
    # 階段: 吹き抜けの北の壁ぞいを、東から西へ上る
    a, b = STAIR; put(V, a-5, 1, 768, b, 19, 770, 'air')
    for i, x in enumerate(range(b, a-1, -1)):
        y = i+1
        for z in (768, 769, 770):
            V[x, y, z] = 'smooth_quartz_stairs[facing=west]'
            if y > 1: V[x, y-1, z] = 'smooth_stone'
        V[x, y, 771] = V[x, y+1, 771] = 'glass'
    for x in range(a-4, a):
        for z in (768, 769, 770): V[x, HY, z] = 'smooth_stone'
        V[x, HY+1, 771] = 'glass'; V[x, HY, 771] = 'smooth_quartz'
    put(V, a-4, HY+1, z1+1, a-2, HY+3, z1+1, 'air')
    for y in (HY, HY+1): put(V, a-5, y, 768, a-5, y, 770, 'smooth_quartz' if y == HY else 'glass')
    wall(b+1, 2, 768, 'south', '', '3階 広間', '←')

def platforms(V, sign, plats, spl, sh, deck, sdeck, holes):
    """ホーム: 在来線は赤いれんが、新幹線は灰色の床と柵。ベンチ、駅名の看板、発車案内"""
    def wall(x, y, z, f, *t): sign(x, y, z, f'oak_wall_sign[facing={f}]', list(t))
    for a, b, n, s, m in plats:
        for z in range(n, s+1):
            for u in range(a, b+1):
                c = (u+sh(z), 6, z)
                if V.get(c) == 'smooth_quartz': V[c] = 'stone_bricks' if (u*7+z*3) % 23 == 0 else 'bricks'
                r = (c[0], 13, z)
                if a+2 <= u <= b-2 and V.get(r) in ('white_concrete', 'light_gray_stained_glass', 'light_gray_concrete') and V.get((c[0], 12, z), 'air') == 'air' and V.get(c) and (c[0], z) not in sdeck: V[c[0], 12, z] = 'spruce_planks'
            x = m+sh(z)
            if any(abs(z-h) < 9 for h in holes[0]): continue
            if z % 24 == 6 and V.get((x, 6, z)) in ('bricks', 'stone_bricks'):
                for i in range(4):
                    if V.get((m+sh(z+i), 6, z+i)) in ('bricks', 'stone_bricks') and V.get((m+sh(z+i), 7, z+i), 'air') == 'air': V[m+sh(z+i), 7, z+i] = 'spruce_slab[type=bottom]'
            if z % 24 == 0 and V.get((x, 9, z)) == 'white_concrete' and z > n+3:
                for d, f in ((-1, 'west'), (1, 'east')): wall(x+d, 9, z, f, '', '博多', 'Hakata')
    for a, b in spl:
        for z in range(560, 986):
            for u in range(a, b+1):
                c = (u+sh(z), 13, z)
                if V.get(c) == 'white_concrete' and a < u < b and (c[0], z) in sdeck: V[c] = 'light_gray_concrete' if (u+z) % 2 else 'smooth_stone'
            for u in (a, b):                  # 柵。乗り降りする所は空ける
                c = (u+sh(z), 14, z)
                if z % 10 > 2 and V.get((c[0], 13, z)) == 'white_concrete' and V.get(c, 'air') == 'air' and (c[0], z) in sdeck: V[c] = 'iron_bars[north=true,south=true]'
            x = (a+b)//2+sh(z)
            if any(abs(z-h) < 14 for h in holes[1]): continue
            if z % 24 == 6 and V.get((x, 13, z)) in ('light_gray_concrete', 'smooth_stone'):
                for i in range(3):
                    q = ((a+b)//2+sh(z+i), 14, z+i)
                    if V.get((q[0], 13, q[2])) in ('light_gray_concrete', 'smooth_stone') and V.get(q, 'air') == 'air': V[q] = 'spruce_slab[type=bottom]'
            if z % 24 == 0 and V.get((x, 16, z)) == 'light_gray_concrete':
                for d, f in ((-1, 'west'), (1, 'east')): wall(x+d, 15, z, f, '新幹線', '博多', 'Hakata')
