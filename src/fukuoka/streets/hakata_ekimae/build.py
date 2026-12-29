"""博多駅の博多口の前の道路。駅前の通り(住吉通り)、大博通りの駅側の1区画、はかた駅前通りの駅側の1区画。
車線、停止線、横断歩道、ゼブラ、歩道の幅は、国土地理院の空中写真から位置を読んだ。写真の画像そのものは入れていない。
街路樹の間隔、照明と信号機の位置、車の並びは推定。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import V, car, edge, slim
from fukuoka.source.analyze import W
from fukuoka.streets.common import area, bus, curve, lamp, signal, stroke, table
WHITE, CURB, GUIDE = 'white_concrete', 'smooth_stone', 'yellow_terracotta'
# --- 駅前の通り(南北)。Zごとの、西の建物の線、西の縁石、中央線、東の縁石のX
LOT_W = table({690: 4364, 720: 4364, 745: 4362, 766: 4359, 797: 4354, 803: 4359, 819: 4358, 870: 4356, 886: 4352, 905: 4353, 912: 4353})
KERB_W = table({668: 4370, 690: 4369, 740: 4367, 768: 4365, 800: 4363.5, 812: 4363, 884: 4361.5, 912: 4360})
MID = table({668: 4386, 679: 4385.5, 767: 4380, 812: 4378.5, 884: 4377, 912: 4374})
KERB_E = table({600: 4409, 612: 4408, 622: 4409, 632: 4404, 640: 4401, 668: 4400, 680: 4398, 712: 4397, 746: 4397, 760: 4395, 800: 4394, 806: 4391.5, 850: 4390, 884: 4389, 912: 4388})
# --- 大博通り(北西へ)。s=中央線にそった長さ(駅へ向かってプラス)、v=中央線からの距離(南西がプラス)
O, A, N = (4327, 601), (.767, .641), (-.641, .767); HALF, S0 = 14.5, -52
at = lambda s, v: (O[0]+s*A[0]+v*N[0], O[1]+s*A[1]+v*N[1])
sv = lambda x, z: ((x+.5-O[0])*A[0]+(z+.5-O[1])*A[1], (x+.5-O[0])*N[0]+(z+.5-O[1])*N[1])
quad = lambda s0, s1, v0, v1: area([at(s0, v0), at(s1, v0), at(s1, v1), at(s0, v1)])
# --- はかた駅前通り(西へ)。Xごとの、北と南の建物の線、中央線のZ
X0 = 4213
ZN, ZS, ZM = (lambda x: 762.5+(x-X0)*.049), (lambda x: 789+(x-X0)*.054), (lambda x: 776.3+(x-X0)*.032)
WN, WS = 5, 7                                  # 北と南の歩道の幅
BLOCK = {(x, z) for x0, x1, z0, z1 in ((4294, 4303, 755, 805), (4340, 4372, 709, 719), (4340, 4364, 888, 900), (4386, 4402, 896, 902)) for x in range(x0, x1) for z in range(z0, z1)}      # 横道の口

def carriageway():
    """車の通る所"""
    zs = range(690, 913); corner = lambda s, v: (4369, at(s, v)[1]+(4369-at(s, v)[0])*A[1]/A[0])
    front = [(KERB_W(z), z) for z in reversed(zs)]+curve((4369, 690), corner(28, HALF), at(28, HALF))
    tip = [(4366, 616), (4371, 618.5), (4377, 618.5), (4382, 616), (4386, 611), (4396, 600)]      # 北東のビルの角
    main = area(front+[at(S0, HALF), at(S0, -HALF), at(36, -HALF)]+tip+[(KERB_E(z), z) for z in range(600, 913)])
    west = area([(X0, ZN(X0)+WN), (4355, ZN(4355)+WN)]+curve((4355, ZN(4355)+WN), (4365, ZN(4365)+WN), (4365, 764))+[(4372, 764), (4372, 802)]
                +curve((4363.5, 801), (4363.5, ZS(4363)-WS), (4352, ZS(4352)-WS))+[(X0, ZS(X0)-WS)])
    return main | west | BLOCK | quad(-12, -2, 13, 32) | quad(-33, -25, -32, -13)
def scope(x, z):
    """この部品が受け持つ所"""
    s, v = sv(x, z)
    if S0 <= s <= 45 and abs(v) <= 26.5 and x < 4400 and z < 668: return True
    if 600 <= z < 690 and 4340 <= x < 4405 and (z >= 645 or x >= 4372): return True
    if 690 <= z <= 911 and LOT_W(z) <= x <= 4403: return True
    return X0 <= x < 4366 and ZN(x)-1 <= z <= ZS(x)+1

def ekimae(B, g):
    built = {c: b['h'] for b in B for c in b['cells']}; road = lambda x, z: g[z*W+x] == C.ROAD and (x, z) not in built
    cells = {(x, z) for z in range(540, 912) for x in range(X0, 4413) if road(x, z) and scope(x, z)}
    lane = carriageway() & cells; pool = {(x, z) for x, z in cells if x >= 4405 and z >= 624}; walk = cells-lane-pool
    def paint(cs, b, on=lane):
        for x, z in cs & on: V[x, 0, z] = b
    # --- 歩道と縁石
    for x, z in lane: V[x, 0, z] = 'gray_concrete'
    for x, z in walk: V[x, 0, z] = 'andesite' if x % 4 == 0 or z % 4 == 0 else 'polished_andesite'
    rim = {c for c in walk if any((c[0]+a, c[1]+b) in lane for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    paint(rim, CURB, walk)
    # --- 横断歩道。しまは車の進む向き
    ns = lambda z0, z1, x0=4355, x1=4402: {(x, z) for x in range(x0, x1) for z in range(z0, z1)}
    cross = [(ns(670, 677), 'x'), (ns(769, 776), 'x'), (ns(803, 811), 'x'), (ns(885, 891), 'x'), (ns(903, 909), 'x'), ({(x, z) for x in range(4352, 4358) for z in range(770, 794)}, 'z'),
             ({(x, z) for x in range(4365, 4369) for z in range(709, 719)}, 'z'), ({(x, z) for x in range(4355, 4360) for z in range(888, 900)}, 'z'),
             ({(x, z) for x in range(4213, 4217) for z in range(766, 786)}, 'z'), (ns(766, 770, 4294, 4303), 'x'), (ns(788, 792, 4294, 4303), 'x'),
             (quad(-12, -2, 17, 22), 's'), (quad(-33, -25, -22, -17), 's')]
    zebra = set()
    for cs, k in cross:
        cs = cs & lane; zebra |= cs
        paint({c for c in cs if (c[0] % 2 == 0 if k == 'x' else c[1] % 2 == 0 if k == 'z' else sv(*c)[0] % 3 < 1.5)}, WHITE)
    paint({c for c in rim if any((c[0]+a, c[1]+b) in zebra for a in (-1, 0, 1) for b in (-1, 0, 1))}, GUIDE, walk)      # 点字ブロック
    for x0, x1, z0, z1 in ((4405, 4412, 642, 648), (4405, 4412, 655, 663)): paint({(x, z) for x in range(x0, x1) for z in range(z0, z1) if z % 2 == 0}, WHITE, pool)      # タクシー乗り場の出入口
    plain = lane-zebra
    # --- 駅前の通りの線。北行きは4車線、南行きは北側が4車線、南側が3車線
    def lanes(z0, z1, stop_n=None, stop_s=None):
        for z in range(z0, z1):
            w, m, e = KERB_W(z), MID(z), KERB_E(z); n = 4 if z < 770 else 3
            paint({(math.floor(m), z)}, WHITE, plain)
            for k in range(1, 4):
                if z % 10 < 5 or stop_n and z < stop_n+25: paint({(math.floor(w+(m-w)*k/4), z)}, WHITE, plain)
            for k in range(1, n):
                if z % 10 < 5 or stop_s and z > stop_s-25: paint({(math.floor(m+(e-m)*k/n), z)}, WHITE, plain)
        if stop_n: paint({(x, stop_n) for x in range(math.ceil(KERB_W(stop_n)), math.floor(MID(stop_n)))}, WHITE, plain)
        if stop_s: paint({(x, stop_s) for x in range(math.floor(MID(stop_s))+1, math.ceil(KERB_E(stop_s)))}, WHITE, plain)
    lanes(679, 768, 679, 767); lanes(812, 884, 812, 883); lanes(910, 912, 910)
    # --- 大博通りの線。片側4車線
    for k in range(1, 4):
        for q in (1, -1):
            v = q*(1+3.4*k); paint(stroke([at(S0, v), at(28 if q > 0 else 12, v)], (6, 8)), WHITE, plain)
        paint(stroke([at(12, -1-3.4*k), at(36, -1-3.4*k)]), WHITE, plain)
        x = lambda z: MID(668)+(KERB_E(z)-MID(668))*k/4; paint(stroke([(x(640), 640), (x(668), 669)], (5, 5)), WHITE, plain)
    paint(quad(36, 37.4, -HALF, -1), WHITE, plain)
    # --- 車の流れを分けるゼブラ
    for p in ([(4353, 625), (4357, 625), (4363, 632), (4359, 632)], [(4367, 625), (4381, 624), (4382, 630), (4376, 632), (4373, 631)], [(4359, 637), (4367, 637), (4371, 641), (4362, 641)],
              [(4367, 646), (4376, 646), (4380, 649), (4380, 656), (4377, 656)], [(4375.5, 657), (4380, 657), (4380, 669), (4378.5, 669)]):
        a = area(p); paint(a, 'gray_concrete', plain); paint({c for c in a if c in edge(a) and len(a) > 40 or (c[0]+c[1]) % 4 < 2}, WHITE, plain)
    # --- はかた駅前通りの線。片側2車線
    for x in range(X0, 4352):
        n, m, s = ZN(x)+WN, ZM(x), ZS(x)-WS
        if x in range(4294, 4303): continue
        paint({(x, math.floor(m))}, WHITE, plain)
        for a, b, solid in ((n, m, x > 4325), (m, s, x < 4242)):
            if solid or x % 10 < 5: paint({(x, math.floor((a+b)/2))}, WHITE, plain)
    paint({(4350, z) for z in range(765, math.floor(ZM(4350)))}, WHITE, plain); paint({(4218, z) for z in range(math.floor(ZM(4218))+1, 790)}, WHITE, plain)
    # --- 中央分離帯と花壇
    rnd = random.Random(21); hedge = lambda x, z: V.__setitem__((x, 1, z), rnd.choice(('azalea_leaves[persistent=true]',)*3+('flowering_azalea_leaves[persistent=true]',)))
    def island(cs, plant):
        cs = cs & plain; rimmed = edge(cs)
        for x, z in cs:
            V[x, 0, z] = CURB if (x, z) in rimmed and len(cs) > 3 else 'dirt'
            if (x, z) not in rimmed: plant(x, z)
    def flowers(x, z): V[x, 0, z] = 'grass_block'; V[x, 1, z] = rnd.choice(('poppy', 'dandelion', 'allium', 'oxeye_daisy', 'azure_bluet'))
    island({(x, z) for x in range(4338, 4349) for z in range(778, 783)}, flowers)
    island({(x, z) for x in range(4262, 4292) for z in range(math.floor(ZM(x))-1, math.floor(ZM(x))+3)}, hedge)
    island({(math.floor(MID(z))+a, z) for z in range(814, 882) for a in (-1, 0, 1)}, hedge)
    for s in range(S0*2, 71):
        x, z = map(math.floor, at(s/2, 0))
        if (x, z) in plain:
            V[x, 0, z] = CURB
            if s % 6 == 0: V[x, 1, z] = 'andesite_wall'
    # --- 街路樹、照明、信号機、角の車止め
    clear = lambda x, z, r: all((x+a, z+b) not in built for a in range(-r, r+1) for b in range(-r, r+1)); planted = 0
    spots = [(KERB_W(z)-2, z) for z in range(822, 882, 12)]+[(KERB_W(z)-2, z) for z in range(728, 762, 12)]
    spots += [at(s, q*17.5) for q in (1, -1) for s in range(S0+4, 34, 12) if not (-15 < s < 1 if q > 0 else -36 < s < -22)]
    spots += [p for x in range(4228, 4338, 13) if not 4289 < x < 4308 for p in ((x, ZN(x)+WN-2), (x, ZS(x)-WS+2))]
    for p in spots:
        x, z = map(math.floor, p)
        if (x, z) in walk and (x, z) not in rim and clear(x, z, 2): slim(x, z, 'broad', rnd); planted += 1
    for x, z, dx, dz in ((4363, 767, 1, 0), (4396, 806, -1, 0), (4361, 812, 1, 0), (4367, 700, 1, 0), (4366, 745, 1, 0), (4391, 840, -1, 0), (4391, 872, -1, 0), (4359, 848, 1, 0), (4399, 664, -1, 0), (4318, 775, 0, 1), (4276, 772, 0, 1), (4240, 770, 0, 1), (4330, 789, 0, -1), (4254, 785, 0, -1)):
        if (x, z) in walk and (x, 1, z) not in V: lamp(x, z, dx, dz)
    for x, z, dx, dz in ((4364, 777, 0, 1), (4395, 802, -1, 0), (4363, 799, 1, 0), (4395, 777, -1, 0), (4401, 668, -1, 0), (4368, 678, 1, 0), (4391, 893, -1, 0), (4359, 901, 1, 0)):
        c = min(walk, key=lambda c: (math.dist(c, (x, z)), c))
        if (c[0], 1, c[1]) not in V: signal(*c, dx, dz)
    for x, z in rim:
        if V[x, 0, z] == CURB and (x+z) % 3 == 0 and (x, 1, z) not in V and (4353 <= x <= 4368 and (760 <= z <= 779 or 787 <= z <= 804)): V[x, 1, z] = 'andesite_wall'
    # --- 停止線で待つ車と、駅前のバス
    colors = ('white_concrete', 'black_concrete', 'light_gray_concrete', 'yellow_concrete', 'red_concrete', 'blue_concrete'); pick = lambda: rnd.choices(colors, (45, 20, 18, 8, 5, 4))[0]
    free = lambda cs: all(c in plain and (c[0], 1, c[1]) not in V for c in cs)
    def wait(x, z, ew=False):
        if rnd.random() < .7 and free([(x+(i if ew else a), z+(a if ew else i)) for i in range(4) for a in (0, 1)]): car(V, x, z, pick(), ew)
    mid = lambda a, b, k, n: round(a+(b-a)*(k+.5)/n-.5)
    for k in range(4):
        for j in range(4): z = 814+7*j; wait(mid(KERB_W(z), MID(z), k, 4), z)
        for j in range(3): z = 681+7*j; wait(mid(KERB_W(z), MID(z), k, 4), z)
        for j in range(3 if k < 3 else 1): z = 762-7*j; wait(mid(MID(z), KERB_E(z), k, 4), z)
    for k in range(3):
        for j in range(2): z = 878-7*j; wait(mid(MID(z), KERB_E(z), k, 3), z)
    for k in (0, 1):
        for j in range(4): x = 4345-7*j; wait(x, mid(ZN(x)+WN, ZM(x)-1, k, 2), True)
    for z, c in ((706, 'red_concrete'), (720, 'light_blue_concrete'), (733, 'red_concrete')):
        x = math.floor(KERB_E(z))-3
        if free([(x+a, z+i) for a in range(3) for i in range(10)]): bus(x, z, c)
    for (x, y, z) in [k for k in V if 0 < k[1] <= built.get((k[0], k[2]), 0)]: del V[x, y, z]       # 枝がビルに入らないようにする
    print('車道', len(lane), '歩道', len(walk), '街路樹', planted)
    return dict(ekimae=(4412, 1, 790, 100, 0), taihaku=(4362, 1, 700, 150, 0))
