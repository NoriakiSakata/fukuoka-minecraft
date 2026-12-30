"""園内のカフェ、売店、休憩所。足元の輪郭はPLATEAU、見た目は写真を見て決めた。中の配置は創作。
企業のロゴと店名は置かない。看板には何の場所かだけを書く。"""
import math, random
from fukuoka.landmarks.common import NB4, V, col, edge, put, shrink
from fukuoka.landmarks.ohori_park.parts import clear, disk, door, find, floor, grow, lamps, note, table, walls
STATUS = [dict(name='ボートハウス', level='partial', ids=('6a215358',), move=(10, 34)),
          dict(name='大濠公園の店', level='partial', ids=('50086646', '60369b1d', '59098c98',), label=False)]      # 作り込みの地図(render/progress.py)の記録

def boathouse(B, pond):
    """ボートハウス: 1階にカフェと売店、2階にレストラン。池へ張り出したテラスがある"""
    M = clear(find(B, '6a215358')); wet = grow(pond & grow(M, 8), 3); up = {c for c in shrink(M, 2) if c[0] >= 420}
    south = lambda x, z: (x, z+2) in wet or (x, z+1) in wet
    walls(M, lambda x, z, o: ['polished_deepslate' if (x+z) % 5 == 0 else 'light_gray_stained_glass']*3 if (0, 1) in o and south(x, z) else ['bricks', 'bricks' if (x+z) % 4 else 'gray_stained_glass', 'bricks'])
    floor(M, 0, 'brown_terracotta'); eave = grow(M, 2); floor(eave-M, 4, 'polished_deepslate'); floor(M, 4, 'spruce_planks'); lamps(shrink(M, 1), 4)
    walls(up, lambda x, z, o: ['air']*0)
    for x, z in edge(up):
        glass = (x, z+1) not in up
        for y in range(5, 8): V[x, y, z] = ('polished_deepslate' if x % 5 == 0 else 'light_gray_stained_glass') if glass else 'smooth_sandstone'
    floor(grow(up, 1), 8, 'polished_deepslate'); lamps(shrink(up, 1), 8)
    floor(M-up, 4, 'polished_deepslate')
    # テラスと、池に張り出した手すり
    deck = {c for c in grow(M, 5)-M if c in pond and any((c[0], c[1]-k) in M for k in range(1, 7))}
    for c in deck: V[c[0], 0, c[1]] = 'spruce_planks'
    for x, z in deck:
        if any((x+a, z+b) in pond and (x+a, z+b) not in deck for a, b in NB4): V[x, 1, z] = 'dark_oak_fence'; V[x, -1, z] = 'spruce_log'
    inner = shrink(M, 1)
    for x, z in sorted(deck):
        if x % 5 == 2 and (x, 1, z) not in V and (x, z-2) in deck and (x, z-3) not in deck and {(x-1, z), (x+1, z)} <= deck and (x+1, 1, z) not in V: table(x, z)
    # 売店(西)とカフェ(東)のしきり
    for x, z in inner:
        if x == 421 and z % 6 != 4 and z % 6 != 3: col((x, z), 1, 3, 'bricks')
    zmid = lambda x: sorted(z for a, z in inner if a == x)
    for x in (412, 414, 416):
        for z in zmid(x)[1:-2:1]:
            if z % 4 in (0, 1): V[x, 1, z] = 'barrel'; V[x, 2, z] = 'bookshelf'
    for x in range(426, 434): z = zmid(x)[1]; V[x, 1, z+1] = 'spruce_planks'; V[x, 3, z] = 'bookshelf'
    for x in range(425, 460, 5):
        q = zmid(x)
        if len(q) > 5: table(x, q[-2])
        if len(q) > 9 and not 436 <= x <= 446: table(x, q[-5])
    # 2階への階段。上がった先はレストラン
    sz = zmid(441)[3]
    for i in range(4):
        V[439+i, 1+i, sz] = 'spruce_stairs[facing=east]'
        for y in range(1, 1+i): V[439+i, y, sz] = 'spruce_planks'
        if i < 3: V[439+i, 4, sz] = 'air'
    for x in range(425, 458, 5):
        q = sorted(z for a, z in shrink(up, 1) if a == x)
        if q and not 437 <= x <= 445: table(x, q[-1], 5)
    dn = door(M, (433, 805), (0, -1), 1); dw = door(M, (411, 808), (0, -1), 1); door(M, (446, 824), (0, 1), 1); door(M, (430, 819), (0, 1), 1)
    note(dn[0]+3, 2, dn[1]-1+(1 if (dn[0]+3, dn[1]) not in M else 0), 'north', ['', 'カフェ', '2階 レストラン'])
    return M | deck, deck
def pier(pond, busy):
    """貸しボートの桟橋"""
    P = {(x, z) for x in (396, 397) for z in range(806, 838)} | {(x, z) for x in range(380, 404) for z in (830, 831)}; P &= pond; P -= busy
    for x, z in P: V[x, 0, z] = 'spruce_planks'
    for x, z in P:
        if x % 6 == 0 and z in (830, 831) or x == 396 and z % 6 == 0: col((x, z), -3, -1, 'spruce_log')
    return P
def swan(x, z, s=1):
    """足こぎの白鳥ボート。sは首の向き。真ん中の2マスに座席がある"""
    put(x-2, 0, z, x+2, 0, z+2, 'white_concrete'); put(x-1, 1, z, x+1, 1, z, 'white_concrete'); put(x-1, 1, z+2, x+1, 1, z+2, 'white_concrete')
    put(x-1, 1, z+1, x+1, 1, z+1, 'spruce_slab'); V[x-2*s, 1, z+1] = V[x-3*s, 1, z+1] = 'white_concrete'
    col((x+2*s, z+1), 1, 4, 'white_concrete'); V[x+3*s, 4, z+1] = 'orange_concrete'
def boats(pond, busy, P, rnd):
    rim = grow(edge(pond) | busy, 7); free = sorted(pond-rim); put_at = []; near = [c for c in free if 300 < c[0] < 520 and c[1] < 960]
    for i in range(60):
        c = rnd.choice(near if i % 3 else free)
        if len(put_at) < 14 and all(math.dist(c, p) > 18 for p in put_at): put_at.append(c)
    for i, (x, z) in enumerate(put_at):
        if i % 3 < 2: swan(x, z, 1 if i % 2 else -1)
        else: put(x-1, 0, z, x+1, 0, z, 'spruce_slab')
    for i, x in enumerate(range(383, 395, 8)):        # 桟橋につないだボート
        if {(x+a, 833+b) for a in range(-3, 4) for b in range(3)} <= pond: swan(x, 833, 1)
    return len(put_at)
def cafe(B):
    """東の園路ぞいのカフェ。暗い色の深い軒、木の格子、打ち放しの壁、大きなガラス"""
    M = clear(find(B, '50086646')); zs = [z for _, z in M]; z0, z1 = min(zs), max(zs)
    def f(x, z, o):
        if z <= z0+3: return ['light_gray_concrete', 'light_gray_concrete', 'light_gray_stained_glass']
        return ['polished_deepslate' if z % 5 == 0 else 'light_gray_stained_glass']*2+['stripped_spruce_wood'] if (-1, 0) in o or z >= z1-3 else ['light_gray_concrete']*2+['stripped_spruce_wood']
    walls(M, f); floor(M, 0, 'polished_andesite'); floor(grow(M, 1), 4, 'polished_deepslate'); floor(shrink(M, 1), 4, 'spruce_planks'); lamps(shrink(M, 1), 4, 4)
    I = shrink(M, 1); row = lambda z: sorted(x for x, b in I if b == z)
    for z in range(1067, 1076): x = row(z)[-3]; V[x, 1, z] = 'spruce_planks'; V[row(z)[-1], 1, z] = 'barrel'; V[row(z)[-1], 2, z] = 'bookshelf'
    for z in range(z0+4, z1-4, 3):
        r = row(z)
        if len(r) > 7 and abs(z-1070) > 2: table(r[1]+1, z)
    d = door(M, (608, 1070), (-1, 0), 1)
    note(*min(((x-1, 2, z) for x, z in edge(M) if (x-1, z) not in M and z == d[1]+3), default=(d[0]-1, 2, d[1]+3)), 'west', ['', 'カフェ'])
    x = sum(a for a, b in M if b == z0+2)//max(1, sum(b == z0+2 for a, b in M)); [table(x+i, z0-3) for i in (-3, 3)]
    return M | {(a, b) for a in range(x-6, x+7) for b in range(z0-4, z0)}
def terrace(B):
    """南の園路ぞいの茶店。木の柱と低い軒、明かり取りの窓、のれん"""
    M = clear(find(B, '60369b1d'))
    walls(M, lambda x, z, o: ['stripped_oak_wood' if x % 4 == 0 else 'light_gray_stained_glass']*3 if (0, -1) in o else ['birch_planks']*3)
    floor(M, 0, 'polished_andesite'); floor(grow(M, 1), 4, 'light_gray_concrete'); floor(shrink(M, 1), 4, 'spruce_planks'); lamps(shrink(M, 1), 4, 4)
    top = {c for c in M if 1522 <= c[1] <= 1526 and 490 <= c[0] <= 511}
    for x, z in edge(top): V[x, 5, z] = 'light_gray_stained_glass' if x % 4 else 'stripped_oak_wood'
    floor(grow(top, 1), 6, 'light_gray_concrete')
    for x in range(498, 509): V[x, 1, 1523] = 'spruce_slab[type=top]'; V[x, 1, 1522] = 'dark_oak_stairs[facing=north]' if x % 2 else 'air'; V[x, 1, 1524] = 'dark_oak_stairs[facing=south]' if x % 2 else 'air'
    for z in range(1522, 1527): V[490, 1, z] = 'spruce_planks' if z != 1524 else 'air'
    for z in range(1522, 1527, 2): V[487, 1, z] = 'barrel'; V[487, 2, z] = 'bookshelf'
    d = door(M, (494, 1521), (0, -1), 1, 2); put(d[0]-1, 3, d[1], d[0]+1, 3, d[1], 'white_wool'); note(d[0]+3, 2, d[1]-1, 'north', ['', '茶店'])
    return M
def takaratei(B):
    """東の休憩所。打ち放しの屋根と柱、石の机、すみに売店"""
    M = clear(find(B, '59098c98')); floor(M, 0, 'stone_bricks'); I = shrink(M, 1); floor(grow(M, 1), 5, 'light_gray_concrete'); floor(edge(grow(M, 1)), 4, 'light_gray_concrete'); lamps(I, 5, 4)
    for x in (660, 665, 670):
        for z in (1247, 1252, 1257): col((x, z), 1, 4, 'light_gray_concrete')
    K = {(x, z) for x, z in M if x >= 666 and z >= 1253}
    for x, z in edge(K): col((x, z), 1, 4, 'stripped_spruce_wood')
    for x in (667, 668): V[x, 2, 1253] = V[x, 3, 1253] = 'air'; V[x, 1, 1253] = 'barrel'
    note(669, 2, 1252, 'north', ['', '売店'])
    for i, b in enumerate(('red_concrete', 'white_concrete', 'light_blue_concrete')): col((663, 1254+i), 1, 2, b)
    for x, z in ((662, 1249), (667, 1249), (662, 1252)):
        put(x, 1, z, x+1, 1, z, 'polished_andesite_slab[type=top]'); put(x, 1, z-1, x+1, 1, z-1, 'polished_andesite_slab')
    return M
def kiosk(B):
    """観月橋のたもとの売店"""
    M = clear(find(B, 'f2492a84')) | clear(find(B, 'cf4ab482')); M = {(x, z) for x in range(328, 336) for z in range(828, 834)} | M; floor(M, 0, 'smooth_stone')
    R = {(x, z) for x in range(328, 335) for z in range(828, 834)}
    for x, z in edge(R):
        open_ = x == 334 and 829 <= z <= 832; V[x, 1, z] = 'spruce_planks'; V[x, 2, z] = 'air' if open_ else 'spruce_planks'; V[x, 3, z] = 'air' if open_ else 'white_terracotta'
    for c in M-R: col(c, 1, 5, 'air')
    for i in range(3): floor(grow(R, 1) if i == 0 else shrink(R, i-1), 4+i, 'deepslate_tiles')
    V[331, 4, 830] = 'sea_lantern'; col((331, 828), 1, 2, 'air'); V[330, 1, 830] = 'barrel'; note(335, 3, 828, 'east', ['', '売店']); V[334, 3, 828] = 'white_terracotta'
    return M | grow(R, 1)
def shelters(B, ok):
    """東の円いパーゴラ、南のあずまや、傘の形の日よけ"""
    M = clear(find(B, '301838e3')); cx, cz = 630.5, 1095.5; G = disk(cx, cz, 4.6); floor(G, 0, 'stone_bricks')
    for i in range(6): col((round(cx+2.8*math.cos(i*math.pi/3)), round(cz+2.8*math.sin(i*math.pi/3))), 1, 3, 'stone_bricks')
    for x, z in disk(cx, cz, 3.7): 
        if math.hypot(x-cx, z-cz) > 2.1: V[x, 4, z] = 'light_gray_concrete'
    for x, z in ((630, 1095), (631, 1096)): V[x, 1, z] = 'smooth_stone'
    A = {(548+a, 1486+b) for a in range(-3, 4) for b in range(-3, 4)}
    assert A <= ok, 'あずまやの場所'
    floor(A, 0, 'stone_bricks'); [col((548+a, 1486+b), 1, 3, 'spruce_log') for a in (-2, 2) for b in (-2, 2)]
    for i, r in enumerate((3, 2, 1)): put(548-r, 4+i, 1486-r, 548+r, 4+i, 1486+r, 'deepslate_tiles')
    table(548, 1486); V[548, 1, 1487] = 'spruce_slab[type=top]'
    col((480, 1518), 1, 3, 'dark_oak_fence'); floor(disk(480, 1518, 2.3), 4, 'polished_deepslate'); [V.__setitem__((480+a, 1, 1518+b), 'spruce_slab') for a, b in NB4]
    return M | G | A | disk(480, 1518, 3)
