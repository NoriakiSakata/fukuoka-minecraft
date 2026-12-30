"""福岡市美術館と大濠公園能楽堂。輪郭と高さはPLATEAU、壁と窓は写真を見て決めた。中の配置は創作で、作品は再現しない"""
import math
from fukuoka.landmarks.common import NB4, V, col, dist, edge, put, shrink
from fukuoka.landmarks.ohori_park.parts import clear, door, find, floor, grow, lamps, note, table, walls
STATUS = [dict(name='福岡市美術館', level='partial', ids=('7d1619d9', '5bc244f3',), move=(-20, -58)),
          dict(name='能楽堂', level='partial', ids=('84735da3',), move=(0, 42))]      # 作り込みの地図(render/progress.py)の記録
TILE = lambda x, z: 'black_terracotta' if (x*7+z*3) % 11 == 0 else 'red_terracotta'

def museum(B, lot):
    b = find(B, '7d1619d9'); M = clear(b); H = b['h']; e = edge(M)
    south = lambda x, z, o: (0, 1) in o and 1424 <= z <= 1436 and 717 <= x <= 756        # 南の入口のくぼみの奥
    court = lambda x, z, o: 715 <= x <= 740 and 1340 <= z <= 1412 and (-1, 0) in o        # エスプラナードに向く壁
    def f(x, z, o):
        if not (south(x, z, o) or court(x, z, o)): return ['red_terracotta']*(H-1)+['brown_terracotta']
        t = (x if south(x, z, o) else z) % 6
        low = ['light_gray_concrete' if t == 0 else 'gray_stained_glass']*3+['light_gray_terracotta']*2
        arch = ['light_gray_terracotta']*4 if t == 0 else ['gray_stained_glass']*2+['gray_stained_glass' if t in (2, 3, 4) else 'light_gray_terracotta', 'light_gray_terracotta']      # 2階の丸いアーチの窓
        return (low+arch+['red_terracotta']*9)[:H]
    walls(M, f); I = M-e
    floor(M, 0, 'red_terracotta'); floor(I, 4, 'stripped_oak_wood'); floor(I, H-1, 'light_gray_concrete'); lamps(shrink(M, 2), 4, 6); lamps(shrink(M, 2), H-1, 6)
    # 2階の展示室のしきり。通り抜けられるように、一定の間隔で切る
    for x, z in shrink(M, 2):
        if z % 18 == 9 and x % 12 not in (4, 5, 6) and z < 1425: col((x, z), 5, 8, 'white_concrete')
        elif z % 18 == 0 and x % 14 == 2 and (x+1, z) in I and z < 1425: V[x, 5, z] = V[x+1, 5, z] = 'spruce_slab'
    # 1階: 南の入口、案内所、カフェ(東)、売店(西)、2階への階段
    d = door(M, (736, 1431), (0, 1), 2); x0, z0 = d; note(x0+4, 2, z0+1, 'south', ['', '美術館', '1階 カフェ', '売店'])
    put(x0-2, 1, z0-14, x0+2, 1, z0-14, 'spruce_planks')
    for x in range(x0+8, x0+18, 5): table(x, z0-4); table(x, z0-8)
    for x in range(x0-17, x0-8, 3): put(x, 1, z0-8, x, 1, z0-4, 'barrel'); put(x, 2, z0-7, x, 2, z0-5, 'bookshelf')
    for i in range(4):
        for k in (0, 1, 2):
            c = (x0+6+k, z0-12-i); assert c in I; V[c[0], 1+i, c[1]] = 'smooth_quartz_stairs[facing=north]'; put(c[0], 1, c[1], c[0], i, c[1], 'smooth_quartz') if i else None
            if i < 3: V[c[0], 4, c[1]] = 'air'
    # エスプラナード: 赤と黒のタイルの広場。北の階段で2階の入口へ上がる
    P = {(x, z) for x in range(700, 733) for z in range(1346, 1364) if (x, z) in lot and (x, z) not in M}; S = {(x, z) for x in range(706, 730) for z in range(1338, 1346) if (x, z) in lot and (x, z) not in M}
    for c in P: col(c, 0, 3, 'red_terracotta'); V[c[0], 4, c[1]] = TILE(*c); col(c, 5, 8, 'air')
    for x, z in edge(P):
        if (x, z-1) not in S and not any((x+a, z+b) in M for a, b in NB4): V[x, 5, z] = 'stone_bricks'
    for x, z in S:
        h = z-1337; col((x, z), 0, h//2, 'red_terracotta')
        if h % 2: V[x, h//2+1, z] = 'brick_slab'
        if x in (706, 729): V[x, h//2+1+h % 2, z] = 'stone_brick_wall'
    for x, z in {(x, z) for x in range(704, 732) for z in range(1332, 1338)} & lot-M: V[x, 0, z] = TILE(x, z)
    ex = max(x for x, z in P if z == 1355); [col((ex+i, z), 5, 7, 'air') for i in range(1, 3) for z in (1354, 1355, 1356)]
    for x, z in {(x, z) for x in range(716, 756) for z in range(1431, 1458)} & lot-M: V[x, 0, z] = TILE(x, z)
    # となりの低い棟も同じタイルの壁にそろえる
    N = find(B, '5bc244f3'); walls(set(N['cells'])-M, lambda x, z, o: ['red_terracotta']*(N['h']-1)+['brown_terracotta'])
    return M | P | S | set(N['cells'])
def noh(B, land):
    """能楽堂: 石の壁と、ゆるい大屋根。中に能舞台"""
    b = find(B, '84735da3'); M = clear(b); H = b['h']; far = dist(M, edge(M))
    door_ = lambda x, z, o: (1, 0) in o and x > 280 and 776 <= z <= 792
    walls(M, lambda x, z, o: ['black_stained_glass' if z % 4 else 'polished_deepslate']*4 if door_(x, z, o) else ['smooth_sandstone' if (x+z) % 5 else 'light_gray_terracotta']*4)
    floor(M, 0, 'polished_andesite'); floor(grow(M, 2)-M, 5, 'deepslate_tiles')
    for (x, z), d in far.items(): V[x, 5+min(H-5, int(d)//3), z] = 'deepslate_tiles'
    for x, z in M:                            # 屋根の下の灯り
        if x % 6 == 0 and z % 6 == 0 and far[x, z] > 2: V[x, 4+min(H-5, int(far[x, z])//3), z] = 'sea_lantern'
    x, z = door(M, (290, 784), (1, 0), 1); note(x+1, 2, z-3, 'east', ['', '能楽堂'])
    for c in {(a, b) for a in range(x+1, x+20) for b in range(z-8, z+9)} & land: V[c[0], 0, c[1]] = 'andesite'
    # 舞台: 三間四方の板の間、4本の柱、松を描いた鏡板、橋がかり、白い砂利、客席
    sx, sz = 238, 768; put(sx-2, 0, sz-2, sx+9, 0, sz+8, 'white_concrete'); put(sx, 1, sz, sx+6, 1, sz+6, 'birch_planks'); put(sx-5, 1, sz+1, sx-1, 1, sz+2, 'birch_planks')
    for a in (0, 6):
        for c in (0, 6): col((sx+a, sz+c), 2, 4, 'stripped_oak_wood')
    put(sx-1, 1, sz, sx-1, 4, sz+6, 'birch_planks'); [V.__setitem__((sx-1, y, sz+k), 'green_concrete') for y, k in ((4, 2), (4, 3), (3, 3), (3, 4), (3, 5), (2, 3))]
    put(sx-1, 2, sz+1, sx-1, 3, sz+1, 'air')
    put(sx, 5, sz, sx+6, 5, sz+6, 'spruce_planks')
    for i, a in enumerate(range(sx+11, 262, 3)): [V.__setitem__((a, 1, c), 'red_nether_brick_stairs[facing=east]') for c in range(sz-3, sz+11) if c not in (sz+3, sz+4) and (a, c) in M]
    return M | {(a, b) for a in range(x, x+20) for b in range(z-3, z+4)}
def teahouse(B):
    """日本庭園の茶会館。白い壁と、ゆるい瓦屋根"""
    M = clear(find(B, '683d1b4a')); far = dist(M, edge(M)); walls(M, lambda x, z, o: ['spruce_planks', 'white_concrete' if (x+z) % 4 else 'gray_stained_glass', 'white_concrete'])
    floor(M, 0, 'spruce_planks'); floor(grow(M, 1)-M, 4, 'deepslate_tiles')
    for (x, z), d in far.items():
        y = 4+min(3, int(d)//2); V[x, y, z] = 'deepslate_tiles'
        if x % 5 == 0 and z % 5 == 0 and d > 1: V[x, y-1, z] = 'sea_lantern'
    door(M, (657, 1480), (0, -1), 1, 2)
    return M
