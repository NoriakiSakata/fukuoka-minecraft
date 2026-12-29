"""駅ビルの屋上「つばめの杜ひろば」と、まわりの機械の並び。landmarks/hakata_station/build.py から使う。
場所の並びはJR博多シティの公式フロアガイド(RF)、位置は国土地理院の空中写真、鳥居や木の段の形は公式の写真に合わせた。
壁の高さ、木の本数、機械の形、展望テラスの高さ(庭から5m)は推定。鉄道神社の彫刻は、銅のゴーレムの像を7体並べて表す。店の名前や看板は作らない。"""
import math, random
from fukuoka.landmarks.common import NB4, SIDE, V, edge, fence, slim
F, T = 56, 61                                 # 庭の床と、展望テラスの床
AX = 4497                                     # 参道の中心のX
AZ, PAVE, WOOD = 'azalea_leaves[persistent=true]', 'smooth_sandstone', 'spruce_planks'
NAME = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}

def rails(points):
    """角を順に結ぶ、輪になった線路。斜めの辺は階段状に進む"""
    loop = []
    for (x, z), (a, b) in zip(points, points[1:]+points[:1]):
        n = abs(a-x)+abs(b-z); i = j = 0; sx, sz = (a > x)-(a < x), (b > z)-(b < z)
        for _ in range(n):
            loop.append((x+sx*i, z+sz*j))
            if i*abs(b-z) <= j*abs(a-x) and i < abs(a-x): i += 1
            elif j < abs(b-z): j += 1
            else: i += 1
    for i, (x, z) in enumerate(loop):
        s = {NAME[p[0]-x, p[1]-z] for p in (loop[i-1], loop[(i+1) % len(loop)])}
        V[x, F, z] = 'gravel'; V[x, F+1, z] = 'rail[shape='+('east_west' if s == {'east', 'west'} else 'north_south' if s == {'north', 'south'} else '_'.join(sorted(s, key=('north', 'south', 'east', 'west').index)))+']'
    return set(loop)

def garden(jr):
    rnd = random.Random(5); e = edge(jr); west, north = {}, {}
    for x, z in jr: west[z] = min(x, west.get(z, 9999)); north[x] = min(z, north.get(x, 9999)) if z >= 770 else north.get(x, 9999)
    def lay(x0, z0, x1, z1, v, y=F):
        for x in range(x0, x1+1):
            for z in range(z0, z1+1):
                if (x, z) in jr and (x, z) not in e: V[x, y, z] = v(x, z) if callable(v) else v
    def box(x0, z0, x1, z1, h, side='light_gray_concrete', top='smooth_stone'):
        for y in range(F+1, F+h+1): lay(x0, z0, x1, z1, lambda x, z: top if y == F+h else side, y)
    def unit(x0, z0, x1, z1):                 # 空調の機械。白い箱と羽根
        for y in (F+1, F+2): lay(x0, z0, x1, z1, lambda x, z: 'white_concrete' if y == F+1 or (x+z) % 2 else 'gray_concrete', y)
    def ell(x, z, cx, cz, a, b): return math.hypot((x-cx)/a, (z-cz)/b)
    # --- 床、外の手すり、正面の軒の上に並ぶ板と細い桟
    for c in jr:
        k = c[0]-west[c[1]]; front = c[1] <= 843 and west[c[1]] < 4470
        V[c[0], 55, c[1]] = 'smooth_stone'
        V[c[0], F, c[1]] = 'white_concrete' if c in e else ('smooth_stone' if c[1] % 3 == 0 else 'light_gray_concrete') if front and k <= 6 else ('white_concrete' if c[1] % 2 else 'gray_concrete') if front and k <= 9 else 'andesite' if c[0] % 6 == 0 or c[1] % 6 == 0 else 'smooth_stone'
        if c in e:
            for y in (57, 58): V[c[0], y, c[1]] = 'white_concrete' if (c[0]+c[1]) % 8 == 0 else 'glass'
    # --- 北の機械の広場
    box(4497, 638, 4505, 666, 3, top='andesite'); box(4478, 647, 4487, 653, 2); box(4489, 646, 4491, 653, 2, 'white_concrete', 'white_concrete')
    for a, c, f, h in ((4486, 656, 4492, 673), (4484, 691, 4491, 699)): lay(a, c, f, h, lambda x, z: 'white_concrete' if (z-c) % 3 == 0 or x in (a, f) else 'lime_stained_glass' if x % 2 else 'light_gray_stained_glass', F+1)
    for z in (664, 668, 672, 676, 692, 696): unit(4478, z, 4481, z+1)
    for z in range(645, 676, 5): unit(4508, z, 4510, z+2)
    lay(4511, 640, 4513, 770, lambda x, z: 'white_concrete' if z % 6 == 0 else 'light_blue_stained_glass')
    for z in range(708, 770, 6): unit(4506, z, 4508, z+3)
    # --- 庭の囲い。外は白い壁、内は竹
    for z in range(707, 779):
        for y in (57, 58, 59): V[4504, y, z] = 'white_concrete'
        for y in (57, 58): V[4503, y, z] = 'stripped_bamboo_block[axis=y]'
    for x in range(4489, 4505):
        for y in (57, 58, 59): V[x, y, 707] = 'white_concrete'
        for y in (57, 58): V[x, y, 708] = 'stripped_bamboo_block[axis=y]'
    # --- 西側の建物、ガラスの屋根、吹き抜け
    box(4479, 713, 4486, 730, 4, 'white_concrete', 'andesite'); box(4487, 713, 4488, 730, 4, 'light_blue_stained_glass', 'light_blue_stained_glass'); box(4482, 708, 4488, 712, 2, 'light_gray_stained_glass', 'light_gray_stained_glass')
    box(4481, 731, 4488, 735, 3, 'white_concrete', 'light_gray_stained_glass'); box(4472, 746, 4474, 751, 3, 'white_concrete', 'white_concrete')
    lay(4481, 736, 4488, 749, lambda x, z: 'gray_concrete' if x in (4481, 4488) or z in (736, 749) else 'blue_stained_glass' if z > 744 else 'gray_stained_glass')
    for x in range(4481, 4489):
        for z in (736, 749): V[x, F+1, z] = 'glass'
    for z in range(736, 750):
        for x in (4481, 4488): V[x, F+1, z] = 'glass'
    for x in range(4481, 4488):               # 細長い温室のような屋根
        for z in range(752, 770):
            rib = (z-752) % 3 == 0; out = x in (4481, 4487) or z in (752, 769)
            for y in (57, 58): V[x, y, z] = 'air' if not out else 'white_concrete' if rib and x in (4481, 4487) else 'light_gray_stained_glass'
            V[x, 59+(x == 4484), z] = 'white_concrete' if rib else 'lime_stained_glass' if x % 2 else 'light_gray_stained_glass'
    # --- くろちゃんひろば。芝と、止まっている小さな列車
    lay(4471, 756, 4478, 772, lambda x, z: 'grass_block' if x < 4476 else PAVE)
    for i, z in enumerate(range(759, 768)):
        V[4477, F, z] = 'gravel'
        if i % 5 != 4: V[4477, F+1, z] = ('red_concrete', 'black_concrete')[i > 4]; V[4477, F+2, z] = 'gray_stained_glass' if i % 5 in (0, 3) else 'light_gray_stained_glass'
    # --- 表参道と、鉄道神社の杜
    lay(4489, 709, 4502, 744, 'grass_block'); lay(4489, 745, 4502, 772, lambda x, z: 'smooth_stone' if x % 4 == 1 or z % 3 == 0 else 'polished_andesite'); lay(4488, 750, 4489, 770, 'grass_block')
    path = {(x, z) for x in range(AX-1, AX+2) for z in range(712, 746)} | {(x, z) for x in range(4491, 4503) for z in (733, 734)} | {(x, z) for x in range(4495, 4500) for z in range(712, 719)}
    yard = {(x, z) for x in range(4489, 4503) for z in range(717, 737) if ell(x, z, AX, 726, 5.2, 7) <= 1}; pebble = {c for c in yard if math.dist(c, (AX, 726)) <= 2.3}
    for x, z in yard: V[x, F, z] = 'gravel'
    for x, z in path: V[x, F, z] = 'smooth_stone' if z % 3 else 'polished_andesite'
    for x, z in yard:
        r = math.dist((x, z), (AX, 726))
        if r <= 3.4: V[x, F, z] = 'calcite' if r <= 2.3 else 'polished_andesite'
    for x, z in ((4497, 726), (4497, 725), (4496, 726), (4498, 726), (4497, 727), (4496, 727)): V[x, F, z] = 'waxed_weathered_copper'
    for x, z, f in ((4497, 724, 'west'), (4495, 725, 'south'), (4495, 727, 'south'), (4496, 728, 'east'), (4498, 728, 'east'), (4499, 726, 'north'), (4498, 725, 'north')): V[x, F+1, z] = f'waxed_exposed_copper_golem_statue[copper_golem_pose=running,facing={f},waterlogged=false]'
    def torii(z, h, c=AX):
        """細い柱の鳥居。貫は薄い板、笠木は半分の厚さの板"""
        for x in range(c-h-1, c+h+2):
            if abs(x-c) == h:
                for y in range(F+1, F+5): V[x, y, z] = fence('spruce_fence', ())
            else: V[x, F+4, z] = 'spruce_trapdoor[facing=north,half=bottom,open=false]'
            V[x, F+5, z] = 'spruce_slab[type=bottom]'
    posts = set()
    for z, h in ((719, 2), (736, 2), (751, 3), (770, 3)): torii(z, h); posts |= {(AX-h, z), (AX+h, z)}
    for a in (28, 52, 128, 152, 208, 232, 308, 332):            # 杜の円を囲む、丸太の門
        p = [(round(AX+q*math.sin(math.radians(a))), round(726+s*math.cos(math.radians(a)))) for q, s in ((4.4, 6.2), (5.6, 8.2))]; p[1] = (min(4502, p[1][0]), p[1][1])
        for x, z in p:
            if (x, z) in path or (x, F+1, z) in V: continue
            posts.add((x, z))
            for y in range(F+1, F+4): V[x, y, z] = fence('spruce_fence', ())
            V[x, F+4, z] = 'spruce_slab[type=bottom]'
    # 社。石の台、小さな本殿、賽銭箱
    for x in range(4496, 4499):
        for z in (712, 713): V[x, F+1, z] = 'stone_bricks'
        V[x, F+3, 712] = 'dark_oak_stairs[facing=south,half=bottom,shape=straight]'; V[x, F+3, 713] = 'dark_oak_stairs[facing=north,half=bottom,shape=straight]'
        V[x, F+2, 712] = WOOD; V[x, F+2, 713] = 'barrel[facing=south]' if x == AX else fence('spruce_fence', ())
    V[AX, F+1, 714] = 'barrel[facing=up]'
    # 水辺(ビオトープ)と、畑、田んぼ
    for x in range(4499, 4503):
        for z in range(737, 745):
            r = ell(x, z, 4501, 740.5, 2.2, 3.6)
            if r <= 1: V[x, F, z] = 'water[level=0]'
            elif r < 1.5: V[x, F, z] = 'mossy_cobblestone'
    for x in range(4490, 4495):
        for z in range(738, 749):
            if x == 4492 or z == 743: V[x, F, z] = 'water[level=0]' if x == 4492 and z != 743 else 'coarse_dirt'
            else: V[x, F, z] = 'farmland[moisture=7]'; V[x, F+1, z] = 'wheat[age=7]' if z > 743 else ('carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]')[z % 3]
    def low(cells):                           # 低い竹の柵
        for x, z in cells: V[x, F+1, z] = fence('bamboo_fence', [s for s, (a, b) in SIDE.items() if (x+a, z+b) in cells])
    low({(4495, z) for z in range(738, 749)} | {(x, z) for x in range(4490, 4495) for z in (737, 749)}); low({(4499, z) for z in range(737, 745)})
    # --- 木の床と、二代目博多駅の3本の柱
    lay(4470, 773, 4508, 776, WOOD); lay(4462, 773, 4469, 776, 'smooth_quartz'); lay(4462, 777, 4467, 790, 'smooth_quartz')
    lay(4481, 777, 4508, 811, 'grass_block'); lay(4481, 777, 4508, 778, PAVE)
    for x in (4496, 4498, 4500):
        V[x, F+1, 777] = 'polished_blackstone'; V[x, F+7, 777] = 'polished_blackstone_slab[type=bottom]'
        for y in range(F+2, F+7): V[x, y, 777] = 'polished_blackstone_wall'
        posts.add((x, 777))
    # --- 天空の広場。半円の広場、石畳、休憩所、線路
    for x in range(4482, 4509):
        for z in range(779, 812):
            r = ell(x, z, 4491, 793, 10, 11.6)
            if x >= 4491 and r <= 1: V[x, F, z] = PAVE
            elif x >= 4491 and r <= 1.17: V[x, F, z] = rnd.choice(('andesite', 'granite', 'stone'))
            if x >= 4506 or z >= 807: V[x, F, z] = PAVE if z < 807 else WOOD
            if x >= 4491 and abs((z-786)+(x-4499)*.55) <= 2 and r > .9 or 4495 <= x <= 4500 and z < 784: V[x, F, z] = PAVE           # 列車展望スペースへの道と、柱の間からの入口
    for x in range(4483, 4491):
        for z in range(781, 805):
            V[x, F, z] = 'oak_planks'; V[x, F+4, z] = 'birch_slab[type=bottom]' if x not in (4483, 4490) else 'spruce_slab[type=bottom]'
            if x in (4483, 4490) and (z-781) % 4 == 0 or x in (4483, 4490) and z == 804:
                for y in range(F+1, F+4): V[x, y, z] = fence('spruce_fence', ())
            elif x == 4490 and (z-781) % 4 == 2 or x in (4485, 4488) and z % 5 == 1: V[x, F+1, z] = 'spruce_slab[type=bottom]' if x == 4490 else fence('spruce_fence', ())
            if x in (4485, 4488) and z % 5 == 1: V[x, F+2, z] = 'spruce_pressure_plate[powered=false]'
            elif x in (4485, 4488) and z % 5 in (0, 2): V[x, F+1, z] = f'spruce_stairs[facing={"north" if z % 5 == 0 else "south"},half=bottom,shape=straight]'
            if x in (4485, 4488) and z % 6 == 2: V[x, F+3, z] = 'lantern[hanging=true]'
    track = rails([(4485, 779), (4499, 779), (4505, 785), (4505, 800), (4499, 806), (4485, 806), (4482, 803), (4482, 782)])
    # --- 庭の東と南の壁、列車展望スペース
    for z in range(788, 813):
        for y in (57, 58, 59): V[4509, y, z] = 'white_concrete'
    for x in range(4481, 4510):
        for y in (57, 58, 59): V[x, y, 812] = 'white_concrete'
    lay(4504, 779, 4523, 786, lambda x, z: PAVE if x < 4516 else WOOD)
    for x in range(4509, 4525):
        for y in (57, 58, 59): V[x, y, 787] = 'white_concrete'
    tile = lambda: rnd.choices(('white_concrete', 'light_blue_concrete', 'blue_concrete'), (88, 8, 4))[0]
    for x in range(4517, 4524):
        z0 = north[x]
        lay(x, z0+1, x, 786, WOOD)
        for y in range(57, 61): V[x, y, z0] = 'white_concrete' if y == 60 else 'light_gray_concrete' if x == 4520 and y == 59 else 'glass'
    for x in (4516, 4524):
        for z in range(north[x], 787 if x == 4524 else 780):
            for y in range(57, 61): V[x, y, z] = tile()
    for x in range(4505, 4516):
        for y in (57, 58, 59):
            if (x, 778) in jr and (x, 778) not in e: V[x, y, 778] = 'white_concrete'
    # --- 展望テラス。木の段、花壇、ガラスの手すり、庭へ下りる階段
    for x in range(4468, 4481):
        for z in range(777, 812):
            rim = x in (4468, 4480) or z in (777, 811); lift = x <= 4472 and z <= 789
            if not lift:
                for y in range(F+1, T): V[x, y, z] = ('light_gray_concrete' if (x+z) % 5 == 0 or y == T-1 else 'gray_stained_glass') if rim else 'air'
            V[x, T, z] = WOOD if x % 4 == 0 else 'oak_planks'
            if rim and not (x == 4480 and 807 <= z <= 810): V[x, T+1, z] = 'glass'
            k = min(x-4469, 4479-x, z-779, 789-z)
            if k >= 0:                        # ピラミッドの形の木の段。半分ずつ上がる
                k = min(k, 3)
                for y in range(T+1, T+1+(k+1)//2): V[x, y, z] = WOOD
                if k % 2 == 0: V[x, T+1+k//2, z] = 'spruce_slab[type=bottom]'
            if 4469 <= x <= 4475 and 793 <= z <= 803:
                V[x, T, z] = 'grass_block'
                if x in (4469, 4475) or z in (793, 803): V[x, T+1, z] = AZ
                elif rnd.random() < .7: V[x, T+1, z] = rnd.choice(('poppy', 'dandelion', 'oxeye_daisy', 'allium', 'azure_bluet'))
    for x in range(4473, 4476):
        for z in range(783, 786): V[x, T+2, z] = 'smooth_quartz'
    for i in range(5):
        for z in range(807, 811):
            x = 4485-i; V[x, F+1+i, z] = 'spruce_stairs[facing=west,half=bottom,shape=straight]'
            for y in range(F+1, F+1+i): V[x, y, z] = WOOD
    # --- 植え込みと木
    busy = path | yard | posts | track | {(x, z) for x, z in jr if (x, F+1, z) in V}
    beds = sorted(c for c in jr if V[c[0], F, c[1]] == 'grass_block' and c not in busy and V.get((c[0], F+1, c[1])) is None)
    spots = [(4493, 716, 'cherry'), (4501, 716, 'cherry'), (4490, 712, 'small'), (4502, 711, 'small')]; near = {(x+a, z+b) for x, z in busy for a, b in NB4 if (x, z) in track | posts | path}
    order = beds[:]; rnd.shuffle(order)
    for c in order:
        if c not in near and 4481 <= c[0] and all(math.dist(c, s[:2]) >= (4 if c[1] < 750 else 5) for s in spots): spots.append((*c, rnd.choice(('small', 'small', 'broad', 'maple'))))
    for x, z, kind in spots:
        if V[x, F, z] == 'grass_block': slim(x, z, kind, rnd, F, small=True)
    for x, z in beds:
        if (x, F+1, z) in V: continue
        r = rnd.random()
        if x < 4476 or (x, z) in near and r < .5: v = 'short_grass' if r < .3 else None
        else: v = AZ if r < .5 else 'flowering_azalea_leaves[persistent=true]' if r < .57 else 'fern' if r < .75 else rnd.choice(('poppy', 'dandelion', 'oxeye_daisy', 'allium')) if r < .85 else 'short_grass'
        if v: V[x, F+1, z] = v
    for z in range(714, 772, 5):              # 参道の夜の明かり。見えない明かりを、足元と頭の上に互いちがいに置く
        for x, y in ((4495, F+2), (4499, F+3)): V.setdefault((x, y, z), 'light[level=14,waterlogged=false]')
    for x, z in ((4495, 715), (4499, 722), (4494, 730), (4499, 734), (4497, 741), (4494, 786), (4498, 793), (4494, 800), (4503, 790), (4510, 783), (4520, 780), (4489, 809), (4500, 809), (4474, 775), (4465, 780), (4465, 786), (4488, 775)): V.setdefault((x, F+4, z), 'light[level=13,waterlogged=false]')
    for x, z in ((4477, 791), (4477, 805), (4471, 806)): V.setdefault((x, T+4, z), 'light[level=13,waterlogged=false]')
    # --- 南と東の屋根。機械の並び、一段高い屋根、緊急用の発着の印
    for a, c in ((4470, 819), (4474, 821), (4482, 820), (4486, 822), (4494, 819), (4498, 821)): unit(a, c, a+2, c+2)
    box(4468, 829, 4505, 846, 3, top='andesite'); box(4498, 835, 4501, 839, 5)
    for x in range(4469, 4480):
        for z in range(832, 843):
            if x in (4469, 4479) or z in (832, 842) or x in (4472, 4476) and 835 <= z <= 839 or z == 837 and 4472 <= x <= 4476: V[x, F+3, z] = 'orange_terracotta'
    lay(4532, 781, 4549, 850, 'clay'); box(4513, 831, 4531, 858, 2, top='andesite'); box(4549, 811, 4557, 848, 3, top='andesite')
    lay(4558, 811, 4563, 850, lambda x, z: 'white_concrete' if z % 2 and x % 3 else 'gray_concrete', F+1)
    for z in range(852, 870, 4): lay(4549, z, 4563, z+2, lambda x, zz: 'white_concrete' if x % 2 else 'light_gray_concrete', F+1)
    for a, f, z in ((4513, 4527, 861), (4513, 4541, 867)): lay(a, z, f, z+2, lambda x, zz: 'gray_concrete' if zz == z+1 and x % 2 else 'white_concrete', F+1)
    for x in range(4527, 4558, 4): unit(x, north[x]+2, x+2, north[x]+3)
    for i, (a, c) in enumerate((a, c) for a in (4553, 4558, 4563) for c in (783, 789, 795, 801)): unit(a, c, a+2+i % 2, c+2+i % 3)
    print('屋上: 木', len(spots), '線路', len(track))
    return dict(roof=(AX, 57, 767, 180, 0), roof_shrine=(AX, 57, 732, 180, -4), roof_plaza=(4502, 57, 793, 90, -4), roof_terrace=(4477, 62, 804, 160, 8), roof_trains=(4520, 57, 781, 180, 12))
