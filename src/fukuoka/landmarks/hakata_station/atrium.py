"""博多口の吹き抜け。landmarks/hakata_station/build.py から使う。JR博多シティの公式フロアガイドの並びに合わせる。
西へ上るほど開く2組のエスカレーター、その間の中央エレベーター(扉は西向き)、半円の吹き抜けを囲む2階の回廊、外の2階デッキへの出口。
エレベーターの数(4基)、寸法、2階の高さは推定。画面の絵は自作の風景で、広告や店名は作らない。"""
from fukuoka.landmarks.hakata_station.interior import put
LIGHT = 'light[level=15,waterlogged=false]'
F2 = 9                                        # 2階の床。外のデッキと同じ高さ
CZ = 783; X0, X1 = 4468, 4472                 # エレベーターの箱
CARS = ((778, 779, True), (781, 782, False), (784, 785, True), (787, 788, False))      # Z、上りか
def lane(i, s): return CZ+s*(4+round(5*i/17))    # エスカレーターの中心のZ。iは下から何段目
def atrium(V, west, wall):
    zs = range(768, 798); rect = {(x, z) for z in zs for x in range(west[z]+1, 4497)}
    void = {(x, z) for x, z in rect if x >= X1+1 and ((x-4473)/16)**2+((z-CZ+.5)/11)**2 < 1}
    floor2 = {(x, z) for x, z in rect if x < X0 or z <= 772 or z >= 794 or x > X1 and (x, z) not in void}
    top = {(X0, z) for s in (-1, 1) for z in range(lane(17, s)-1, lane(17, s)+2)}
    top |= {(X0, z) for z in range(777, 790)}                                  # エレベーターの扉の前に手すりを置かない
    # 2階の床と、ガラスの手すり
    for x, z in floor2:
        V[x, F2, z] = 'sea_lantern' if x % 6 == 0 and z % 6 == 0 else 'smooth_stone' if x % 5 else 'light_gray_concrete'
        for y in range(F2+1, 13): V[x, y, z] = 'air'
        if any((x+a, z+b) in rect and (x+a, z+b) not in floor2 | top for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): V[x, F2+1, z] = 'glass'
    # エスカレーター。半ブロックずつ上る。両側はガラス
    for s in (-1, 1):
        for i in range(18):
            x, c, h = 4485-i, lane(i, s), 1.5+i/2; n = int(h); half = h % 1 == .5
            for z in range(c-2, c+3):
                side = abs(z-c) == 2; V[x, n-1, z] = 'light_gray_concrete' if side else 'polished_deepslate'
                put(V, x, n, z, x, n+3, z, 'air')
                if side: put(V, x, n, z, x, n+half, z, 'glass')
                elif half: V[x, n, z] = 'polished_deepslate_slab[type=bottom]' if z != c else 'smooth_stone_slab[type=bottom]'
        c = lane(0, s)
        for z in range(c-1, c+2): V[4486, 0, z] = 'yellow_terracotta'
        wall(4467, 11, lane(17, s)+(3 if s < 0 else -3), 'west', '', '1階へ', '↓ エスカレーター')
    # 箱の東の面の、曲がった大きな画面。空、山、草原
    for z in range(778, 789):
        for y in range(1, 7):
            hill = 3+(1 if z in (780, 781, 782, 785, 786) else 0); b = 'lime_terracotta' if y == 1 and z % 3 else 'green_concrete' if y < 3 else 'blue_concrete' if y <= hill else 'light_blue_concrete' if (y*3+z) % 7 else 'white_concrete'
            V[X1+(2 if y == 6 else 1), y, z] = b
    # 2階の外のデッキへの出口と、東の回廊のカフェの席
    for z in range(780, 787): put(V, west[z], F2+1, z, west[z], F2+3, z, 'air'); V[west[z], F2, z] = 'smooth_stone'
    wall(west[779]+1, 12, 779, 'east', '', '2階デッキ')
    for z in range(774, 793):
        for y in range(F2+1, 13): V[4497, y, z] = 'orange_terracotta'
        if z % 4 == 0: V[4495, F2+1, z] = 'spruce_planks'; V[4495, F2+1, z+1] = 'spruce_slab[type=bottom]'
    # 2階から3階の広間へ。北の壁ぞい
    for i in range(4):
        for z in (768, 769): put(V, 4485-i, F2+1, z, 4485-i, F2+1+i, z, 'smooth_stone'); V[4485-i, F2+1+i, z] = 'smooth_quartz_stairs[facing=west]'; put(V, 4485-i, F2+2+i, z, 4485-i, 17, z, 'air')
    for x in range(4477, 4482):
        for z in (768, 769): V[x, 13, z] = 'smooth_stone'; put(V, x, 14, z, x, 17, z, 'air')
        V[x, 13, 770] = 'smooth_quartz'; V[x, 14, 770] = 'glass'
    put(V, 4476, 13, 768, 4476, 14, 769, 'glass')
    wall(4486, 11, 768, 'south', '', '3階 広間', '←')

def lift(V, wall):
    """屋上の床を張ったあとに呼ぶ"""
    # 中央エレベーター: ガラスの箱。水の柱で上下する。1階、2階、屋上で乗り降りできる
    for x in range(X0, X1+1):
        for z in range(777, 790):
            shaft = X0 < x < X1 and z not in (777, 780, 783, 786, 789); up = any(z in q[:2] and q[2] for q in CARS)
            for y in range(1, 60):
                if shaft: V[x, y, z] = 'air' if y > 57 else f'bubble_column[drag={"false" if up else "true"}]'
                else: V[x, y, z] = 'smooth_quartz' if x == X0 and (y < 6 or 9 <= y < 14) else 'gray_concrete' if z in (777, 789) and x in (X0, X1) or y % 5 == 0 else 'gray_stained_glass' if y < 21 else 'glass'
            V[x, 0, z] = ('soul_sand' if up else 'magma_block') if shaft else 'smooth_stone'; V[x, 60, z] = 'sea_lantern' if shaft else 'gray_concrete'
    for k, (a, b, up) in enumerate(CARS):
        for y in (1, F2+1, 57):
            t = '上り' if up else '下り'; go = {1: '2階・屋上へ', F2+1: '屋上へ' if up else '1階へ', 57: '2階・1階へ'}[y]
            for q in (y, y+1): wall(X0, q, a, 'south', '', f'{t}エレベーター', go) if q > y else wall(X0, q, a, 'south', ''); wall(X0, q, b, 'north', '')
            # 水流に乗った体は床より高い所にいるので、2階と屋上の扉は3マスの高さにする。2マスだと頭が枠に当たって出られない
            if y == 57: V[X0, 59, a] = V[X0, 59, b] = 'air'
            elif y > 1: wall(X0, y+2, a, 'south', ''); wall(X0, y+2, b, 'north', '')
            if k == 3 and y < 57:                                          # 優先エレベーターは桃色の枠
                for z in (786, 789): put(V, X0, y, z, X0, y+3, z, 'pink_concrete')
                if y == 1: put(V, X0, y+2, 787, X0, y+3, 788, 'pink_concrete')
    for z in range(777, 790):                                                  # 扉の上の明かり。1階と2階
        for y in (5, 13): V[X0, y, z] = 'sea_lantern'
    for x in range(X0+1, X1):
        for z in (777, 789): V[x, 5, z] = V[x, 13, z] = 'sea_lantern'

def glow(V, west, jr, sub):
    """博多口の1階と、2階デッキの下を明るくする。天井が高くて床まで届かないため、見えない明かり(light)を頭の上に置く"""
    ok = lambda x, z: V.get((x, 4, z), 'air') == 'air' and V.get((x, 3, z), 'air') == 'air' and (x, z) not in sub
    for z in range(768, 798, 3):
        for x in range(west[z]+1, 4497):
            if x % 4 == 0 and ok(x, z): V[x, 4, z] = LIGHT
    for z in range(636, 836, 3):
        w = min((x for x in range(4440, 4500) if (x, z) in jr), default=None)
        for x in (w-2, w-6) if w else ():
            if ok(x, z): V[x, 4, z] = LIGHT
