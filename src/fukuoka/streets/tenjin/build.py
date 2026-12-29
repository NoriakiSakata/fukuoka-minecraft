"""ワンビル(ONE FUKUOKA BLDG.)に接する道路と歩道。西の渡辺通り、北の明治通り、東の因幡町通り、南の福博であい通り。
車道の縁、車線、停止線、横断歩道、中央分離帯は、国土地理院の空中写真(ワンビルの工事中のもの)から位置を読んだ。
歩道の色と点字ブロック、南の植え込みは、開業後の写真(Wikimedia Commons)を見て決めた。写真の画像そのものは入れていない。
東と南の細い通りの車道の幅、街路樹の間隔、照明と信号機の位置、車は推定。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, car, edge
from fukuoka.landmarks.one_fukuoka_bldg.build import plot, uv
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.source.analyze import W
from fukuoka.streets.common import area, curve, lamp, signal, stroke, table
WHITE, CURB, GUIDE, TILE, BAND = 'white_concrete', 'smooth_stone', 'yellow_terracotta', 'white_terracotta', 'andesite'
# --- 渡辺通り(南北)。Zごとの、西の縁石と東の縁石のX。中央分離帯はその真ん中
KERB_W = table({540: 2512, 564: 2519.5, 607: 2533, 647: 2546, 655: 2549.5, 666: 2553, 690: 2559.5, 715: 2567})
KERB_E = table({540: 2541, 554: 2546, 603: 2560.5, 652: 2577, 670: 2582, 700: 2590, 715: 2594})
MID = lambda z: (KERB_W(z)+KERB_E(z))/2+.5
# --- 明治通り(東西)。Xごとの、北と南の縁石のZ
KERB_N = table({2500: 586.5, 2515: 583, 2572: 570.5, 2650: 548.3, 2670: 542.5})
KERB_S = table({2500: 600, 2516: 596, 2576: 580.5, 2600: 574.5, 2640: 564.5, 2670: 557})
MEIJI = lambda x: (KERB_N(x)+KERB_S(x))/2
band = lambda x0, z0, x1, z1, x2, z2, x3, z3: area([(x0, z0), (x1, z1), (x2, z2), (x3, z3)])
# --- 横断歩道。最後の文字は、しまを数える向き
CROSS = ((band(2516, 563.5, 2548, 553, 2550, 560, 2518, 570.5), 'x'), (band(2530, 608.5, 2562, 599.5, 2564, 606.5, 2532, 615), 'x'), (band(2547, 656, 2578, 647, 2581, 657, 2550, 666.5), 'x'),      # 渡辺通り
         (band(2564, 569, 2572.5, 567, 2576.5, 584, 2567, 586), 'z'), (band(2504.5, 583, 2513.5, 581, 2516.5, 598, 2507, 600), 'z'),      # 天神の交差点の東と西
         (band(2632, 551, 2636, 550, 2639, 566, 2635, 567), 'z'), (band(2653, 545, 2657, 544, 2660, 560.5, 2656, 561.5), 'z'),      # 天神1丁目
         (band(2637, 551.5, 2640, 549.5, 2656, 560.5, 2653.5, 563), 'z'), (band(2651.5, 548, 2655, 549.5, 2641, 565, 2637.5, 563), 'z'),      # 斜めに渡る所
         (band(2676.5, 672, 2680, 671, 2682, 686, 2678.5, 687), 'z'), (band(2683, 684.5, 2701, 680, 2702, 684, 2684, 689), 'x'), (band(2674, 668, 2692, 663, 2693, 667, 2675, 672), 'x'),
         (band(2597, 694, 2602, 693, 2603.5, 702, 2598.5, 703), 'z'))      # 福岡市役所西

def one_way(lot, road):
    """東の因幡町通り(幅6m)と、南の福博であい通り(幅5m)の車道。通りの両側の線から割り出す"""
    ina, deai = set(), set()
    for z in range(556, 692):                                     # 敷地の右から、向かいの敷地まで
        r = [x for x in range(2645, 2692) if road(x, z)]; a = max((x for x in range(2560, 2690) if (x, z) in lot), default=None)
        if a is None or z > 670: continue
        n = next((x for x in range(a+1, a+25) if not road(x, z)), None)
        if n: m = (a+1+n)/2; ina |= {(x, z) for x in r if m-3 <= x+.5 < m+3}
    lo, hi = min((c for c in ina), key=lambda c: c[1]), max((c for c in ina), key=lambda c: c[1])
    ina |= area([(lo[0]-6, 548), (lo[0]+7, 548), (lo[0]+6, lo[1]+1), (lo[0], lo[1]+1)]) | area([(hi[0]-6, hi[1]), (hi[0]+1, hi[1]), (hi[0]+10, 700), (hi[0]+1, 700)])
    for x in range(2586, 2690):
        a = max((z for z in range(640, 700) if (x, z) in lot), default=None) if 2606 <= x <= 2670 else None
        if a is None: a = 690.5-(x-2605)*.258 if x < 2606 else 671+(2678-x)*.258
        deai |= {(x, z) for z in range(664, 712) if a+4 <= z+.5 < a+9 and road(x, z)}
    return ina, deai

def scope(x, z):
    """この部品が受け持つ所"""
    s = z+.29*(x-2530); u, v = uv((x, z))
    if 552 <= s <= 718 and KERB_W(z)-14 <= x <= KERB_E(z)+22 and z < 712: return True
    if 2500 <= x < 2662 and KERB_N(x)-10 <= z <= KERB_S(x)+14: return True
    return -20 <= u <= 116 and 60 <= v <= 92 or 96 <= u <= 114 and -16 <= v <= 84 or 2674 <= x <= 2702 and 664 <= z <= 690

def tenjin(B, g):
    built = {c: b['h'] for b in B for c in b['cells']}; road = lambda x, z: g[z*W+x] == C.ROAD and (x, z) not in built; lot = plot(g)
    cells = {(x, z) for z in range(530, 714) for x in range(2495, 2705) if road(x, z) and scope(x, z)}
    zs = range(535, 714); corner = lambda a, b, c: area([*curve(a, b, c), b])      # 角を丸く切る
    wata = area([(KERB_W(z), z) for z in zs]+[(KERB_E(z), z) for z in reversed(zs)]); xs = range(2495, 2672)
    meiji = area([(x, KERB_N(x)) for x in xs]+[(x, KERB_S(x)) for x in reversed(xs)])
    ina, deai = one_way(lot, road)
    round_ = corner((2547, 559), (2550.5, 575.5), (2566, 572)) | corner((2567, 583), (2554, 586), (2560.5, 598)) | corner((2515, 596), (2529, 592), (2532, 606)) | corner((2519.5, 565), (2523.5, 581), (2513, 583.5))
    lane = (wata | meiji | ina | deai | round_ | area([(2680, 672), (2702, 666), (2702, 681), (2684, 686)])) & cells; walk = cells-lane
    big = {c for c in walk if uv(c)[1] < 62 and uv(c)[0] < 104}   # 渡辺通りと明治通りの側。淡い赤茶の舗装
    def paint(cs, b, on=lane):
        for x, z in cs & on: V[x, 0, z] = b
    # --- 歩道と縁石。写真では、淡い赤茶のタイルに暗い帯が格子に入る
    for c in lane: V[c[0], 0, c[1]] = 'gray_concrete'
    for c in walk:
        u, v = map(round, uv(c)); line = u % 6 == 0 or v % 6 == 0
        V[c[0], 0, c[1]] = (BAND if line else TILE) if c in big else 'andesite' if line else 'polished_andesite'
    rim = {c for c in walk if any((c[0]+a, c[1]+b) in lane for a, b in NB4)}; paint(rim, CURB, walk)
    guide = stroke([(KERB_E(z)+6, z) for z in range(606, 706)]) | stroke([(KERB_W(z)-4, z) for z in range(612, 711)]) | stroke([(x, KERB_S(x)+3) for x in range(2580, 2646)]) | stroke([(x, KERB_N(x)-3.5) for x in range(2574, 2632)])
    paint(guide, GUIDE, big-rim)                                  # 点字ブロックの列
    # --- 横断歩道
    zebra = set()
    for cs, k in CROSS:
        cs = cs & lane; zebra |= cs; paint(cs, 'gray_concrete'); paint({c for c in cs if (c[0] if k == 'x' else c[1]) % 2 == 0}, WHITE)
    paint({c for c in rim if any((c[0]+a, c[1]+b) in zebra for a in (-1, 0, 1) for b in (-1, 0, 1))}, GUIDE, walk)
    for x0, z0, x1, z1 in ((2578, 653, 2588, 650), (2539, 663, 2549, 660)): paint(stroke([(x0, z0), (x1, z1)]), GUIDE, big)      # ワンビルとパルコの前の、横断歩道への列
    box = area([(2519, 569), (2550, 560), (2565, 571), (2568, 584), (2562, 600), (2531, 609), (2515, 597), (2513, 582)]); plain = lane-zebra-box      # 交差点の中には線を引かない
    # --- 渡辺通りの線。片側4車線
    for z in range(540, 712):
        w, m, e = KERB_W(z), MID(z), KERB_E(z)
        if 559 < z < 612: continue
        for a, b in ((w, m), (m, e)):
            for k in (1, 2, 3):
                if z % 10 < 5 or 612 < z < 632 and b == m or 632 < z < 648 and b == e or 666 < z < 686 and b == m: paint({(math.floor(a+(b-a)*k/4), z)}, WHITE, plain)
    stop = lambda x0, z0, x1, z1: paint(stroke([(x0, z0), (x1, z1)]), WHITE, plain)
    for z, half in ((618, 'w'), (670, 'w'), (644, 'e'), (550, 'e')):      # 左側通行なので、北行きが西側
        x0, x1 = (KERB_W(z), MID(z)-1) if half == 'w' else (MID(z)+1, KERB_E(z)); stop(x0, z, x1, z-(x1-x0)*.28)
    # --- 明治通りの線。片側2車線
    for x in range(2500, 2668):
        n, m, s = KERB_N(x), MEIJI(x), KERB_S(x)
        if 2516 < x < 2577 or 2631 <= x <= 2660: continue
        paint({(x, math.floor(m))}, WHITE, plain)
        for a, b, near in ((n, m, x > 2608), (m, s, x < 2600)):
            if near or x % 10 < 5: paint({(x, math.floor((a+b)/2))}, WHITE, plain)
    stop(2578, MEIJI(2578)+.5, 2579.5, KERB_S(2579)); stop(2629.5, KERB_N(2630), 2630.5, MEIJI(2630))
    # --- 交差点の手前のゼブラ
    for p in ([(2541, 589), (2544, 589.5), (2547.5, 600), (2541.5, 600)], [(2532, 571), (2536, 571), (2539, 579), (2537, 579)]):
        paint({c for c in area(p) if (c[0]+c[1]) % 3 == 0 or c in edge(area(p))}, WHITE, lane-zebra)
    # --- 中央分離帯。低い生け垣と木
    rnd = random.Random(424); planted = []; keep = set(built) | lot
    def hedge(cs, curb=True):
        cs = {c for c in cs if c in cells}; e = edge(cs) if curb else set()
        for x, z in cs:
            V[x, 0, z] = CURB if (x, z) in e else 'grass_block'
            if (x, z) not in e: V[x, 1, z] = rnd.choice(('azalea_leaves[persistent=true]',)*3+('flowering_azalea_leaves[persistent=true]',))
    for z0, z1 in ((619, 646), (669, 711)): hedge({(math.floor(MID(z))+a, z) for z in range(z0, z1) for a in (-1, 0, 1)} & plain)
    def plant(x, z, h, r):
        x, z = math.floor(x), math.floor(z)
        if all((x+a, z+b) not in built for a in (-1, 0, 1) for b in (-1, 0, 1)) and all(math.dist((x, z), q) > 6 for q in planted):
            V.pop((x, 1, z), None); street_tree(x, z, h, r, 'oak_leaves', rnd, keep); planted.append((x, z))
    for z in (623, 633, 642, 674, 685, 697): plant(MID(z), z, 8, 3)
    # --- 角の植え込みと、南の通りの植え込み
    for p in ([(2550, 562), (2555, 561.5), (2564, 568), (2562, 571.5), (2556, 570), (2551, 566)], [(2563, 588), (2567.5, 586.5), (2566, 597), (2562, 597)]): hedge(area(p) & (walk-rim-guide))
    hedge({(x, z) for x in range(2613, 2673) if x % 16 not in (0, 1, 2, 3, 4) for z in range(664, 700) if (x, z) in walk and (x, z) not in rim and any((x+a, z+b) in rim for a, b in NB4) and uv((x, z))[0] < 103}, False)
    # --- 街路樹
    for z in (610, 619, 641, 666, 677, 696): plant(KERB_E(z)+3, z, 8, 3)
    for z in (622, 646, 684, 700): plant(KERB_W(z)-2, z, 7, 2)
    for x in (2577, 2593, 2606, 2616): plant(x, KERB_N(x)-2.5, 7, 2)
    for x in (2588, 2602, 2616, 2630): plant(x, KERB_S(x)+2, 7, 2)
    # --- 照明、信号機、車止め
    free = lambda x, z: (x, z) in walk and (x, 1, z) not in V and (x, z) not in guide
    near = lambda x, z: min((c for c in walk if free(*c)), key=lambda c: (math.dist(c, (x, z)), c))
    for x, z, dx in ((KERB_W(630)-1, 630, 1), (KERB_W(676)-1, 676, 1), (KERB_E(628)+1, 628, -1), (KERB_E(684)+1, 684, -1)): lamp(*near(x, z), dx, 0)
    for x, dz in ((2598, 1), (2623, 1), (2610, -1)): lamp(*near(x, KERB_N(x)-1 if dz > 0 else KERB_S(x)+1), 0, dz)
    for x, z, dx, dz in ((2549, 557, -1, 0), (2565, 603, -1, 0), (2531, 604, 1, 0), (2517, 571, 1, 0), (2566, 585, 0, -1), (2580, 646, -1, 0), (2545, 655, 1, 0), (2583, 660, -1, 0), (2547, 667, 1, 0), (2640, 568, 0, -1), (2660, 564, 0, -1), (2675, 676, 1, 0), (2700, 687, -1, 0)): signal(*near(x, z), dx, dz)
    for x, z in sorted(rim):                                      # 写真の、茶色の柱が並ぶ柵。渡る所とバス停の前は空ける
        if V[x, 0, z] == CURB and (x, z) in big and z % 3 == 0 and (abs(x-KERB_E(z)) < 3 and z > 608 and not 622 < z < 642) and free(x, z): V[x, 1, z] = 'dark_oak_fence'
    # --- バス停のバスと、停止線で待つ車
    colors = ('white_concrete', 'black_concrete', 'light_gray_concrete', 'yellow_concrete', 'red_concrete', 'blue_concrete'); pick = lambda: rnd.choices(colors, (45, 20, 18, 8, 5, 4))[0]
    ok = lambda cs: all(c in plain and (c[0], 1, c[1]) not in V for c in cs)
    def wait(x, z, ew=False):
        x, z = math.floor(x), math.floor(z)
        if rnd.random() < .6 and ok([(x+(i if ew else a), z+(a if ew else i)) for i in range(4) for a in (0, 1)]): car(V, x, z, pick(), ew)
    def bus(x, z, c):
        """路線バス。長さ10、幅3。斜めの道にそって、3マスごとに1マスずらす"""
        at = [(x+a+round(i*.3), z+i, a, i) for i in range(10) for a in range(3)]
        if ok([p[:2] for p in at]):
            for p, q, a, i in at:
                for y in (1, 2, 3): V[p, y, q] = 'black_stained_glass' if y == 2 and (a != 1 or i in (0, 9)) else c if y == 1 else 'white_concrete'
    for z, x, c in ((624, KERB_E(624)-3.2, 'orange_concrete'), (688, KERB_W(688)+1, 'red_concrete'), (700, KERB_W(700)+1, 'light_blue_concrete')):
        bus(math.floor(x), z, c)
    for z in (620, 627, 634, 673, 680, 687, 694, 701):
        for k in range(1, 4): wait(KERB_W(z+2)+(MID(z+2)-KERB_W(z+2))*(k+.5)/4-1, z)
    for z in (636, 629, 622, 680, 691, 702):
        for k in range(3): wait(MID(z+2)+(KERB_E(z+2)-MID(z+2))*(k+.5)/4-.5, z)
    for x in (2581, 2588, 2595, 2612, 2620):
        for k in (0, 1): wait(x, MEIJI(x+2)+(KERB_S(x+2)-MEIJI(x+2))*(k+.5)/2-1, True)
    for x in (2624, 2616): wait(x, KERB_N(x+2)+1.2, True)
    for k in [k for k in V if 2490 < k[0] < 2710 and 0 < k[1] <= built.get((k[0], k[2]), 0)]: del V[k]
    print('天神 車道', len(lane), '歩道', len(walk), '街路樹', len(planted))
    return dict(tenjin=(2545, 45, 640, -100, 40), tenjin_cross=(2583, 1, 653, 107, 0))
