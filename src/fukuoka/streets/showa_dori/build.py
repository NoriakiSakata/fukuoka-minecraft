"""昭和通り(X2600より東)と、赤煉瓦文化館の前の交差点、県道554号(南)、西中島橋の西のたもと。
車道の縁、横断歩道、停止線、中央分離帯は、国土地理院の空中写真をブロックの座標に重ねて読んだ。
歩道の色、橋の欄干(白っぽいコンクリートのかたまりと濃い色の柵)、花の鉢は写真から。車線の数の一部、信号機と照明の位置、鉢とベンチの数、車は推定。
赤煉瓦文化館の玄関の前は、1m角では石段が歩道をふさぐので、車道の縁を実際より2mほど東へずらして歩道を通した。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.akarenga.parts import linked
from fukuoka.landmarks.common import NB4, V, car
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.source.analyze import W
from fukuoka.streets.common import area, lamp, stroke, table
from fukuoka.streets.signals import signal
WHITE, CURB, TILE, BAND, DECK, SEAM, GUIDE = 'white_concrete', 'smooth_stone', 'polished_granite', 'smooth_sandstone', 'polished_diorite', 'smooth_quartz', 'yellow_terracotta'
GRIT, BLUE = 'packed_mud', 'light_blue_concrete'      # 橋の歩道の車道側の茶色い舗装と、自転車の通る向きの矢印
# --- 車道の縁。昭和通りはXごとのZ、県道はZごとのX
NORTH, SOUTH = table({2590: 433, 2740: 361.7, 2787: 342}), table({2590: 470, 2660: 436, 2700: 414, 2755: 388, 2797: 369})
MEDIAN = table({2590: 451, 2660: 416, 2740: 381.3, 2793: 357})
DECK_N, DECK_S = table({2815: 322, 2893: 282.5}), table({2835: 347, 2900: 314})
inward = lambda x, z: max(DECK_N(x)-z, z-DECK_S(x))*.89        # 橋の上で、車道の縁から歩道の奥への距離
CENTER = lambda x: (DECK_N(x)+DECK_S(x))/2
WEST, EAST = table({368: 2819, 374: 2822.5, 381: 2827.6, 387: 2831, 395: 2833.3, 403: 2835.8, 412: 2838}), table({367: 2829.5, 374: 2833, 384: 2838, 391: 2841, 401: 2845, 412: 2849})
ROADWAY = [(2590, 433), (2711, 375.5), (2694, 341), (2703, 337), (2721, 370.5), (2740, 361.7), (2787, 342), (2792, 340), (2797.5, 331), (2797.5, 320), (2801, 320), (2810, 328), (2813, 325), (2815, 322), (2893, 282.5), (2900, 314), (2835, 347), (2831, 350), (2828, 354), (2828, 362), (2829.5, 367), (2833, 374), (2838, 384),
           (2841, 391), (2845, 401), (2849, 412), (2838, 412), (2835.8, 403), (2833.3, 395), (2831, 387), (2827.6, 381), (2822.5, 374), (2819, 368), (2815, 362.8), (2807, 364), (2797, 369), (2755, 388), (2700, 414), (2660, 436), (2590, 470)]
CROSS = (([(2787.5, 344), (2793, 340), (2806, 364), (2800.5, 368)], 'z'), ([(2816.5, 324), (2821, 320), (2836, 346), (2830, 350)], 'z'),      # 昭和通りの西と東
         ([(2710, 382), (2716, 379), (2731, 404), (2725, 407)], 'z'), ([(2611, 431), (2617, 428), (2629, 456), (2623, 459)], 'z'),      # 昭和通りの西のほう
         ([(2797, 323), (2806, 325), (2802, 331), (2797, 330)], 'x'), ([(2817, 362), (2829, 359), (2830.5, 368), (2818, 369)], 'x'))              # 県道の北と南
near_bridge = lambda x, z: 2795 <= x <= 2895 and z < 365       # 西中島橋。水の上も受け持つ所

def scope(x, z):
    if z < 326 and x < 2797: return False                      # 川ぞいの細い道
    if 2745 <= x < 2817 and z > 379 and z > SOUTH(x)+14: return False   # 参道
    if x < 2745: return 2600 <= x and NORTH(x)-(34 if 2690 < x < 2725 else 9) <= z <= SOUTH(x)+24
    return (x < 2850 or z < 356) and z < 412 and (x <= 2868 or z > 285)
def showa_dori(B, g):
    built = {c for b in B for c in b['cells'] if 2590 < c[0] < 2910 and 270 < c[1] < 500}; kind = lambda x, z: g[z*W+x]
    cells = {(x, z) for x in range(2600, 2893) for z in range(281, 482) if (kind(x, z) == C.ROAD or kind(x, z) == C.BRIDGE and near_bridge(x, z)) and (x, z) not in built and scope(x, z)}
    lane = area(ROADWAY) & cells; walk = cells-lane; rnd = random.Random(1909)
    def paint(cs, b, on):
        for x, z in cs & on: V[x, 0, z] = b
    for c in lane: V[c[0], 0, c[1]] = 'gray_concrete'
    for x, z in walk:                                          # 歩道。橋の上は明るい砂色に帯、ほかは赤みのある色にクリーム色の線
        s = round(x*.89-z*.45); deck = kind(x, z) == C.BRIDGE or x > 2828 and z < 350; door = x > 2815 and z > 372
        V[x, 0, z] = (SEAM if s % 6 == 0 else GRIT if inward(x, z) < 5 else DECK) if deck else BAND if s % 12 == 0 and not door else TILE
    rim = {c for c in walk if any((c[0]+a, c[1]+b) in lane for a, b in NB4)}; paint(rim, CURB, walk)
    # --- 横断歩道と、手前の点字ブロック
    zebra = set()
    for p, k in CROSS:
        cs = area(p) & lane; zebra |= cs; paint({c for c in cs if c[0 if k == 'x' else 1] % 2 == 0}, WHITE, lane)
    paint({c for c in rim if any((c[0]+a, c[1]+b) in zebra for a in (-1, 0, 1) for b in (-1, 0, 1))}, GUIDE, walk)
    # --- 車線
    plain = lane-zebra-area([(2788, 341), (2822, 318), (2838, 346), (2828, 370), (2817, 370), (2802, 369)])-area([(2694, 341), (2705, 337), (2727, 368), (2736, 402), (2722, 412), (2706, 380)])
    for x in range(2600, 2893):
        for a, m, b in (((NORTH(x), MEDIAN(x), SOUTH(x)),) if x < 2795 else ((DECK_N(x), CENTER(x), DECK_S(x)),) if x > 2820 else ()):
            for p, q in ((a, m), (m, b)):
                for k in (1, 2, 3):
                    if x % 10 < 5: paint({(x, math.floor(p+(q-p)*k/4))}, WHITE, plain)
            if x > 2820: paint({(x, math.floor(m))}, WHITE, plain)
    for z in range(371, 412):
        if z % 10 < 6 or z < 385: paint({(math.floor((WEST(z)+EAST(z))/2), z)}, WHITE, plain)
    for p in ([(2785, 343), (2791.5, 356.5)], [(2831.5, 335), (2837.5, 346)], [(2822.5, 373), (2827.5, 371.5)]): paint(stroke(p), WHITE, lane-zebra)      # 停止線
    # --- 西の中央分離帯。低い植え込みと並木
    green = {c for x in range(2632, 2788) if not 2706 < x < 2736 for c in ((x, math.floor(MEDIAN(x))+k) for k in range(-2, 3))} & plain; edge_ = {c for c in green if any((c[0]+a, c[1]+b) not in green for a, b in NB4)}
    for x, z in green:
        V[x, 0, z] = CURB if (x, z) in edge_ else 'grass_block'
        if (x, z) not in edge_: V[x, 1, z] = rnd.choice(('dandelion', 'orange_tulip')) if x > 2782 else 'azalea_leaves[persistent=true]'      # 交差点の先の端は花
    for x in (*range(2637, 2704, 9), 2740, 2749, 2757, 2765, 2773, 2781): z = math.floor(MEDIAN(x)); V.pop((x, 1, z), None); street_tree(x, z, 7+rnd.randrange(2), 3, 'oak_leaves', rnd, built); V[x, 0, z] = 'grass_block'      # 土のままだと、隣から草が広がって変わる
    # --- 橋の欄干と照明
    side = {c for c in walk if near_bridge(*c) and any(kind(c[0]+a, c[1]+b) not in (C.ROAD, C.BRIDGE) and C.WATER in (kind(c[0]+a*k, c[1]+b*k) for k in (1, 2, 3)) for a, b in NB4)}
    side |= {(x, z+b) for x, z in side for a in (-1, 1) for b in (-1, 1) if (x+a, z+b) in side and (x+a, z) not in side and (x, z+b) in walk and (x, z+b) not in side}      # 角でつながるように埋める
    for x, z in side: V[x, 1, z] = CURB if round(x*.89-z*.45) % 6 < 2 else linked('iron_bars', (x, z), side)
    free = lambda c: c in walk and (c[0], 1, c[1]) not in V and V[c[0], 0, c[1]] != GUIDE
    spot = lambda x, z: min(filter(free, walk), key=lambda c: (math.dist(c, (x, z)), c))
    for x, z, d in ((2840, 308, 1), (2866, 295, 1), (2850, 341, -1), (2874, 329, -1), (2762, 351, 1), (2768, 384, -1), (2690, 384, 1), (2650, 402, 1), (2742, 396, -1), (2690, 421, -1), (2645, 446, -1)): lamp(*spot(x, z), 0, d)
    # 信号機。昭和通りが青、県道が赤のとき。(場所, 腕の向き, 歩行者用を付ける側, 昭和通りか)
    for x, z, arm, near, go in ((2786, 341, (0, 1), (1, 0), True), (2808, 362, (0, -1), (-1, 0), True), (2816, 321, (0, 1), (1, 0), True), (2838, 347, (0, -1), (-1, 0), True), (2817, 371, (1, 0), (0, -1), False), (2831, 366, (-1, 0), (0, -1), False)): signal(*spot(x, z), arm, near, go)
    # --- 橋の歩道の、花の鉢とベンチ。車道には自転車の矢印
    for x in range(2822, 2890, 8):
        for z, k in ((DECK_N(x)-2.2, 1), (DECK_S(x)+2.2, -1)):
            for a in (0, 1):
                c = (x+a, math.floor(z))
                if free(c) and kind(*c) == C.BRIDGE and c not in rim: V[c[0], 1, c[1]] = 'mud'; V[c[0], 2, c[1]] = rnd.choice(('pink_tulip', 'red_tulip', 'pink_tulip', 'white_tulip'))
            q = (DECK_N(x)+1, 1) if k == 1 else (DECK_S(x)-1, -1); u, v = (.89*k, -.45*k), (.45*k, .89*k)
            head = area([(x+.5+u[0]*i+v[0]*j, q[0]+.5+u[1]*i+v[1]*j) for i, j in ((1.4, 0), (3, 1.4), (1.4, 2.8), (-.2, 2.8), (1.4, 1.4), (-.2, 0))])
            if x > 2838 and head <= plain: paint(head, BLUE, lane)
    for x in (2846, 2862, 2878):
        for y in (min(z for a, z in walk if a == x and near_bridge(a, z))+3, max(z for a, z in walk if a == x and near_bridge(a, z))-3):
            for c in ((x+a, y-round(a*.45)) for a in range(3)):
                if free(c) and c not in side: V[c[0], 1, c[1]] = 'smooth_quartz_slab[type=bottom]'
    # --- 赤煉瓦文化館の玄関の前。明るい石と、2枚の黒いマット
    for z in range(385, 390):
        for x in range(2826, 2829):
            if (x, z) in walk-rim: V[x, 0, z] = 'polished_deepslate' if z in (386, 388) else DECK
    colors = ('white_concrete', 'black_concrete', 'light_gray_concrete', 'red_concrete', 'blue_concrete')
    for i, x in enumerate(range(2606, 2744, 10)):                 # 歩道の街路樹
        for z, lo in ((NORTH(x)-3, True), (SOUTH(x)+3, False)):
            c = (x+4*lo, math.floor(z))
            if free(c) and all((c[0]+a, c[1]+b) not in built for a in (-2, 0, 2) for b in (-2, 0, 2)) and not 2690 < x < 2735: street_tree(*c, 6+i % 2, 2, 'oak_leaves', rnd, built)
    for x, z, ew in ((2650, 411, 1), (2672, 399, 1), (2684, 418, 1), (2640, 437, 1), (2740, 370, 1), (2772, 352, 1), (2762, 379, 1), (2848, 330, 1), (2856, 312, 1), (2870, 316, 1), (2832, 377, 0), (2836, 398, 0)):
        cs = [(x+(i if ew else a), z+(a if ew else i)) for i in range(4) for a in (0, 1)]
        if all(c in plain and (c[0], 1, c[1]) not in V for c in cs): car(V, x, z, rnd.choice(colors), bool(ew))
    print('昭和通り 車道', len(lane), '歩道', len(walk), '欄干', len(side))
    return dict(showa_dori=(2838, 34, 398, 150, 42))
