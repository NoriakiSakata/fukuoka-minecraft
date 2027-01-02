"""社員食堂。南通りの西の、コンビニの入った建物の3階(公式の地図)。灰色と木の床、白い長机、オレンジ色のいす、右手に見本の棚(公式サイトの写真)。
階段の場所と、ちゅうぼうの中は推定。一般の人も使える食堂なので、だれでも入れる"""
from fukuoka.landmarks.common import V, col, edge, sign
from fukuoka.landmarks.inside.engine import Level, around, box, flight, side
from fukuoka.landmarks.parco import shops
from fukuoka.landmarks.shintencho.arcade import STYLES
from fukuoka.landmarks.shintencho.shape import at, uv
Y, EAST_END = 7, 30                                                          # 床の高さと、食堂の東の端(推定)。抜け道の上も使う
shops.ITEMS['canteen'] = ('cooked_chicken', 'rabbit_stew', 'bread', 'baked_potato', 'cooked_salmon', 'mushroom_stew', 'pumpkin_pie', 'beetroot_soup', 'cooked_porkchop'); shops.WOOD['canteen'] = 'birch'
def canteen(by):
    S = {c for c in by['14863a0c']['cells'] if uv(c)[0] < EAST_END}; out = {c: [V.get((c[0], y, c[1])) for y in range(Y, Y+6)] for c in edge(by['14863a0c']['cells']) & S}
    st = STYLES | dict(canteen=dict(floor=lambda u, v: 'oak_planks' if u < 6.5 or v < 31.8 else 'gray_concrete', wall='smooth_quartz', walled=False, roof='smooth_quartz'))
    L = Level(Y, 3, [('', box(-2, 28, EAST_END, 42), 'canteen', None)], st, S, set())
    for c, q in out.items():
        for y, b in zip(range(Y, Y+6), q):
            if b: V[c[0], y, c[1]] = b
    lo, hi = flight(9.5, 34.9, 'east', 7, 0); stair = {(c[0]+1+i, c[1]) for c in lo for i in range(8)}
    for c in {n for s in stair for n in around(s)}-stair:                  # 2階を通りぬける所の壁
        if c in S:
            for y in (4, 5, 6): V[c[0], y, c[1]] = 'smooth_quartz'
    x, z = at(8.6, 30); V[x, 1, z] = V[x, 2, z] = 'smooth_quartz'; sign(x+1, 2, z, 'oak_wall_sign[facing=east]', ['3階', '社員食堂', '一般の方も', 'どうぞ'])
    C = {c for c in S if c not in L.wall}; busy = {n for s in stair | set(hi) for n in around(s)}; n = 0
    for c in sorted(C):                                                    # 西の壁: 料理の見本の棚と、注文の台
        u, v = uv(c); x, z = c
        if side(c, 'west') in L.wall and 30.5 < v < 38.5:
            V[x, Y+1, z] = 'smooth_quartz'; shops.shelf(x, Y+2, z, 'east', 'canteen', n); n += 1
        elif 3.4 <= u < 4.4 and 31.5 < v < 37.5 and V[x, Y+1, z] == 'air': V[x, Y+1, z] = 'smooth_quartz'; V[x, Y+2, z] = ('cake[bites=0]', 'air', 'flower_pot')[n % 3] if (x+z) % 2 else 'air'
    for c in sorted(C):                                                    # 長机といす
        u, v = uv(c); x, z = c
        if u < 6.8 or c in busy or x % 7 == 0 or V[x, Y+1, z] != 'air': continue
        m = z % 4
        if m == 0: V[x, Y+1, z] = 'birch_slab[type=top,waterlogged=false]'
        elif m in (1, 3) and side(c, 'north' if m == 1 else 'south') in C and side(c, 'north' if m == 1 else 'south') not in busy and x % 2: V[x, Y+1, z] = f'acacia_stairs[facing={"south" if m == 1 else "north"},half=bottom,shape=straight,waterlogged=false]'
    for c in C:
        if round(uv(c)[0]) % 4 == 1 and round(uv(c)[1]) % 4 == 2 and V.get((c[0], Y+4, c[1])) == 'smooth_quartz': V[c[0], Y+4, c[1]] = 'sea_lantern'
    return L
