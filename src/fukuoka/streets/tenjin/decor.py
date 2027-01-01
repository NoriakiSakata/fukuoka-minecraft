"""天神の交差点と渡辺通りの、信号機と歩道の飾り。花壇、角の植え込み、低い照明、バス停の屋根、鉄の柵。
種類と形は写真(Wikimedia Commons と、持ち主の写真)から。花の色、細かい位置と数は推定"""
import math, random
from fukuoka.landmarks.common import NB4, V, fence
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.streets.signals import signal
STONE, FLOWER = 'smooth_stone_slab[type=bottom]', ('poppy', 'dandelion', 'allium', 'oxeye_daisy', 'azure_bluet')
LEAF = ('azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]')
# 信号機: 場所、腕の向き、青か。渡辺通り(南北)が青、明治通り(東西)が赤の瞬間
SIGNALS = ((2549, 557, (-1, 0), True), (2565, 603, (-1, 0), True), (2531, 604, (1, 0), True), (2517, 571, (1, 0), True), (2568, 567, (0, 1), False), (2513, 600, (0, -1), False), (2580, 646, (-1, 0), True), (2583, 660, (-1, 0), True), (2545, 655, (1, 0), True), (2547, 667, (1, 0), True),
           (2640, 568, (0, -1), True), (2660, 564, (0, -1), True), (2675, 676, (1, 0), True), (2700, 687, (-1, 0), True))

def signals(near, free, walk):
    for x, z, arm, go in SIGNALS:
        ok = lambda c: free(*c) and all((c[0]+arm[0]*n, y, c[1]+arm[1]*n) not in V for n in range(1, 5) for y in (6, 7)) and any(side(c, s) for s in sides)
        sides = ((0, 1), (0, -1)) if arm[0] else ((1, 0), (-1, 0)); side = lambda c, s: (c[0]+s[0], c[1]+s[1]) in walk and all((c[0]+s[0], y, c[1]+s[1]) not in V for y in range(1, 6))
        c = min((c for c in walk if ok(c)), key=lambda c: (math.dist(c, (x, z)), c)); signal(*c, arm, next(s for s in sides if side(c, s)), go)
def decorate(lane, walk, guide, zebra, built, kw, ke, rnd):
    depth, todo = {c: 0 for c in lane}, list(lane)
    for c in todo:
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n in walk and n not in depth: depth[n] = depth[c]+1; todo.append(n)
    wide = {(x+a, z+b) for x, z in zebra for a in range(-3, 4) for b in range(-3, 4)}
    empty = lambda c: c in walk and c not in guide and c not in wide and all((c[0], y, c[1]) not in V for y in (1, 2, 3))
    def bed(cs, tall=False):
        """石でふちどった花壇。まわりに花、内がわに低い木"""
        cs = {c for c in cs if empty(c)}
        cs = {c for c in cs if sum((c[0]+a, c[1]+b) in cs for a, b in NB4) > 1}
        for x, z in cs:
            rim = any((x+a, z+b) not in cs for a, b in NB4)
            if rim: V[x, 1, z] = STONE
            else: V[x, 0, z] = 'grass_block'; V[x, 1, z] = rnd.choice(LEAF) if tall and (x+z) % 3 else rnd.choice(FLOWER)
        return len(cs)
    # 交差点の4つの角の、長い植え込み
    n = bed({c for c in walk if 2 <= depth.get(c, 9) <= 5 and 2514 <= c[0] <= 2540 and 592 <= c[1] <= 616}, True)+bed({c for c in walk if 2 <= depth.get(c, 9) <= 5 and 2512 <= c[0] <= 2524 and 564 <= c[1] <= 584}, True)
    # 渡辺通りの両がわの花壇。木と木のあいだ
    for z0 in (627, 636, 676, 692):
        for f, s in ((kw, -1), (ke, 1)):
            n += bed({(math.floor(f(z))+s*k-(s > 0), z) for z in range(z0, z0+6) for k in (2, 3, 4)})
    # 平たい笠の付いた、低い照明。パルコの角に並ぶ
    posts = 0
    for x, z in ((2517, 603), (2525, 604), (2532, 612), (2536, 622), (2540, 634), (2544, 643), (2570, 600), (2574, 614), (2579, 632)):
        c = min((c for c in walk if empty(c) and c not in built and all((c[0]+a, c[1]+b) not in built and (c[0]+a, 4, c[1]+b) not in V for a in (-1, 0, 1) for b in (-1, 0, 1))), key=lambda c: (math.dist(c, (x, z)), c)); posts += 1
        for y in (1, 2): V[c[0], y, c[1]] = fence('dark_oak_fence', set())
        V[c[0], 3, c[1]] = 'ochre_froglight[axis=y]'
        for a in (-1, 0, 1): V[c[0]+a, 4, c[1]] = 'dark_oak_slab[type=bottom]'
    # バス停の屋根、うしろのガラス、ベンチ。西がわの停留所
    for z0 in (688, 700):
        cells = [(math.floor(kw(z))-k, z) for z in range(z0, z0+8) for k in (3, 4)]
        if not all(c in walk and c not in built and all((c[0], y, c[1]) not in V for y in (1, 2, 3, 4)) for c in cells): continue
        for x, z in cells:
            back = (x-1, z) not in cells; end = z in (z0, z0+7); V[x, 4, z] = 'polished_blackstone_slab[type=bottom]'
            if back: 
                for y in (1, 2, 3): V[x, y, z] = 'polished_blackstone_wall[east=none,north=none,south=none,up=true,west=none]' if end else 'glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]'
            elif not end and z % 3: V[x, 1, z] = 'birch_slab[type=bottom]'
            if (x, z) == cells[len(cells)//2]: V[x, 4, z] = 'sea_lantern'
    # 車道ぞいの鉄の柵。横断歩道とバス停の前はあける
    rail = {c for c in walk if depth.get(c) == 1 and empty(c) and 612 < c[1] < 644 and abs(c[0]-kw(c[1])) < 3}
    for x, z in rail: V[x, 1, z] = fence('iron_bars', {d for d, (a, b) in dict(east=(1, 0), north=(0, -1), south=(0, 1), west=(-1, 0)).items() if (x+a, z+b) in rail})
    # 塔の前の若い木
    for x, z in ((2522, 603), (2534, 616)):
        c = min((c for c in walk if empty(c)), key=lambda c: (math.dist(c, (x, z)), c))
        if all((c[0]+a, c[1]+b) not in built for a in (-2, 0, 2) for b in (-2, 0, 2)): street_tree(*c, 6, 1, 'azalea_leaves', rnd, built); V[c[0], 0, c[1]] = 'rooted_dirt'
    print('天神の飾り 花壇', n, '低い照明', posts, '柵', len(rail))
