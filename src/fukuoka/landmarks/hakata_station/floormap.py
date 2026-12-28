"""博多駅の間取り。landmarks/hakata_station/build.py から使う。公開されている構内図の、通路、改札、階段、区画の並びに合わせる。
構内図は縮尺どおりではないので、長さと位置は推定。中2階の通路は、線路までの高さが足りないため1階の高さに作る。店名は入れない。"""
import random
from fukuoka.landmarks.hakata_station.interior import HZ0, HZ1, put, floor, pillar
E = 4614                                      # 1階の広い通路の東の端
C0 = {True: HZ0, False: 772}                  # 通路の北の端: X4588より東は駅舎の中だけ
NP, SP = (753, 761), (804, 812)               # 北通路と中央通路のZ
F2 = (772, 892)                               # 新幹線コンコースのZ
SZ = (789, 818, 842, 866)                     # 新幹線ホームへ上る階段の始まりのZ
NEAR = ((745, 769), (775, 785), (796, 820))   # 在来線ホームで階段がある所。柱を立てない
def clear1(z): return not any(a <= z <= b for a, b in NEAR)
def clear2(z): return not any(s-2 <= z <= s+9 for s in SZ)
HOLES = ((750, 765, 780, 800, 816), tuple(s+3 for s in SZ))
# 1階の部屋: x0, x1, z0, z1, 種類
R1 = [(4498, 4587, HZ0, HZ1, '通路'), (4588, E, 772, HZ1, '通路'), (4500, 4579, *NP, '改札内'), (4500, 4576, *SP, '改札内'),
      (4534, 4550, 762, 768, '改札内'), (4500, 4504, 762, 769, '改札内'), (4510, 4526, 797, 803, '改札内'), (4499, 4503, 796, 803, '改札内'), (4588, 4604, 797, 799, '改札内'),
      (4512, 4527, 764, 768, '店'), (4557, 4565, 764, 768, '店'), (4573, 4576, 764, 768, '店'), (4554, 4563, 797, 802, '店'), (4571, 4573, 797, 802, '店'), (4607, 4619, 797, 803, '店'),
      (4533, 4547, 797, 802, '窓口'), (4536, 4544, 747, 751, 'トイレ'), (4532, 4540, 814, 818, 'トイレ'), (4542, 4546, 814, 818, '授乳室')]

def rooms(V):
    """1階。先に全部の壁、次に全部の空間を作るので、重なる部屋はつながる"""
    for x0, x1, z0, z1, k in R1:
        for z in range(z0-1, z1+2):
            for x in range(x0-1, x1+2):
                if x < 4498 or x0 <= x <= x1 and z0 <= z <= z1: continue
                put(V, x, 1, z, x, 4, z, 'white_concrete' if (x+z) % 6 == 0 else 'smooth_quartz')
    for x0, x1, z0, z1, k in R1:
        for z in range(z0, z1+1):
            for x in range(x0, x1+1):
                V[x, 0, z] = floor(x, z) if k in ('通路', '改札内') else 'stripped_oak_wood' if k in ('店', '窓口') else 'white_concrete'
                put(V, x, 1, z, x, 4, z, 'air'); top = V.get((x, 6, z), 'air')      # 天井。線路の真下だけは、上から見えるので石にする
                V[x, 5, z] = 'sea_lantern' if x % 5 < 3 and z % 4 == 2 else 'smooth_stone' if top == 'air' or top.startswith('rail') else 'white_concrete'
    for z in range(772, HZ1+1): put(V, 4497, 1, z, 4497, 4, z, 'air'); V[4497, 0, z] = floor(4497, z)
    for z in range(776, 790): put(V, E+1, 1, z, E+1, 4, z, 'air'); V[E+1, 0, z] = floor(E+1, z)

def flight(V, along, c, s, d, y0, n, top, half=1):
    """階段。sから向きdへn段上る。cは中心、halfは片側の幅。上の床に開けた穴は、上り口を除いてガラスで囲む"""
    at = (lambda w, p: (w, p)) if along == 'z' else (lambda w, p: (p, w))
    f = {('z', 1): 'south', ('z', -1): 'north', ('x', 1): 'east', ('x', -1): 'west'}[along, d]; hi = y0+n
    for i in range(1, n+1):
        for w in range(c-half-1, c+half+2):
            x, z = at(w, s+d*(i-1))
            if abs(w-c) <= half:
                put(V, x, y0, z, x, y0+i-1, z, 'smooth_stone'); put(V, x, y0+i, z, x, top, z, 'air'); V[x, y0+i, z] = f'smooth_quartz_stairs[facing={f}]'
            else: put(V, x, y0+1, z, x, hi, z, 'smooth_quartz'); V[x, hi+1, z] = 'glass' if i < n else 'air'
    for w in range(c-half-1, c+half+2):
        x, z = at(w, s-d); V[x, hi, z] = V.get((x, hi, z), 'air') if V.get((x, hi, z), 'air') != 'air' else 'smooth_quartz'; V[x, hi+1, z] = 'glass'
        x, z = at(w, s+d*n)
        if V.get((x, hi, z), 'air') == 'air': V[x, hi, z] = 'smooth_quartz'

def gate(V, along, p, a, b, y0, carpet, d=1):
    """改札口。機械1m、通り道1mをくり返す。pに直角に通りぬける。奥行きは2m"""
    for t in range(a, b+1):
        for i in (0, 1):
            x, z = (t, p+d*i) if along == 'x' else (p+d*i, t); put(V, x, y0+1, z, x, y0+3, z, 'air')
            if (t-a) % 2 == 0 or t == b: V[x, y0+1, z] = 'polished_andesite' if i else 'light_gray_concrete'; V[x, y0+2, z] = carpet
            if i == 0: V[x, y0+4, z] = 'black_concrete'

def ground(V, sh, plats, wall):
    """1階と、在来線ホームへの階段"""
    rnd = random.Random(21)
    for x in range(4498, 4621): V[x, 0, 778] = 'yellow_terracotta'
    for x in range(4506, E-1, 11):            # 青緑色の柱
        for z in (775, 790):
            if not (x > 4603 and z == 775): pillar(V, x, z, 1, 4, rnd, 'prismarine_bricks', 'dark_prismarine', .18)
    for i, (_, _, _, s, m) in enumerate(plats):  # 南北の通路から、それぞれのホームの両側へ
        for a, d in ((752, -1), (762, 1), (803, -1), (813, 1)):
            if a == 813 and s < 813: continue                                    # 1・2番のホームは、ここまで届かない
            c = m+sh(a); flight(V, 'z', c, a, d, 0, 6, 11)
            wall(c+2, 3, a-d, {-1: 'south', 1: 'north'}[d], f'{i*2+1}・{i*2+2}番のりば', '在来線', '↑')
    red, blue = 'red_carpet', 'blue_carpet'
    gate(V, 'x', 796, 4510, 4526, 0, red); gate(V, 'x', 769, 4534, 4550, 0, red, -1); gate(V, 'x', 796, 4588, 4604, 0, blue)
    gate(V, 'x', 798, 4499, 4503, 0, red); gate(V, 'x', 767, 4500, 4504, 0, red, -1)
    for x, z, f, t in ((4518, 795, 'north', '中央改札口'), (4542, 770, 'south', '北改札口'), (4596, 795, 'north', '新幹線中央改札口')):
        for i in (-6, 0, 6): wall(x+i, 4, z, f, '', t, '在来線' if x < 4580 else '新幹線')
    wall(4501, 4, 797, 'north', '', '西側の改札口', '(中央通路)'); wall(4502, 4, 768, 'south', '', '西側の改札口', '(北通路)')
    for x0, x1, z0, z1, k in R1:              # 通路に面した店と窓口。前はガラス、中に台
        if k in ('店', '窓口'):
            z, q, f = (z1+1, z0+1, 'south') if z1 < 780 else (z0-1, z1-1, 'north'); m = (x0+x1)//2
            for x in range(x0, x1+1): put(V, x, 1, z, x, 3, z, 'air' if abs(x-m) < 2 else 'glass'); V[x, 4, z] = 'lime_terracotta' if k == '窓口' else 'light_gray_concrete'
            for x in range(x0+1, x1): V[x, 1, q] = 'smooth_quartz' if k == '窓口' else 'spruce_planks'
            if x1-x0 > 5: wall(m, 4, z+(1 if f == 'south' else -1), f, '', 'きっぷうりば' if k == '窓口' else '店舗')
        elif k in ('トイレ', '授乳室'):
            z, f = (z1+1, 'south') if z1 < 780 else (z0-1, 'north'); m = (x0+x1)//2; put(V, m, 1, z, m, 2, z, 'air'); V[m, 0, z] = 'white_concrete'
            if k == 'トイレ': put(V, m, 1, z0 if f == 'south' else z0+2, m, 4, z1-2 if f == 'south' else z1, 'light_gray_concrete')
            wall(m+1, 3, z+(1 if f == 'south' else -1), f, '', k)
    # 真ん中の島: 案内所と、地下鉄へ下りる階段の囲い
    put(V, 4536, 1, 781, 4544, 1, 785, 'smooth_quartz'); put(V, 4537, 1, 782, 4543, 1, 784, 'air'); put(V, 4544, 1, 783, 4544, 1, 783, 'air')
    for x in (4536, 4544):
        for z in (781, 785): put(V, x, 2, z, x, 4, z, 'smooth_quartz')
    wall(4540, 1, 780, 'north', '', '総合案内所'); wall(4540, 1, 786, 'south', '', '総合案内所')
    for x in (4516, 4554, 4578):
        put(V, x, 1, 782, x+6, 1, 784, 'stone_bricks'); put(V, x+1, 1, 783, x+5, 1, 783, 'black_concrete'); wall(x+3, 1, 781, 'north', '地下鉄の階段', '(通れません)', '地下鉄へは', '駅前の入口から'); wall(x+3, 1, 785, 'south', '地下鉄の階段', '(通れません)', '地下鉄へは', '駅前の入口から')
    for x in (4500, 4568): wall(x, 3, 795, 'north', '← 筑紫口', '博多口 →') if x != 4500 else wall(4505, 3, 795, 'north', '← 筑紫口', '博多口 →')

def second(V, sk, deck, sh, spl, wall):
    """2階の新幹線コンコース。1階の改札と、南北の通路の東の端から上る。ホームへは4か所ずつ階段がある"""
    y = 6; row = {}
    for z in range(F2[0], F2[1]+2):
        xs = [x for x, q in sk if q == z]; row[z] = (max(min(xs), max([x for x, q in deck if q == z and x < 4585] or [0]))+1, max(xs)-1)
    box = lambda x0, x1, z0, z1: [(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)]
    cells = [(x, z) for z, (a, b) in row.items() for x in range(a, b+1) if z <= F2[1]]+box(4590, 4596, 753, 771)+box(4586, 4589, 754, 760); inside = set(cells)
    for x, z in {(x+a, z+c) for x, z in cells for a in (-1, 0, 1) for c in (-1, 0, 1)}-inside:            # 壁
        if (x, z) not in deck and not (4577 <= x <= 4585 and 753 <= z <= 761): put(V, x, y, z, x, y+5, z, 'white_concrete' if (x+z) % 7 == 0 else 'smooth_quartz')
    for x, z in cells:
        V[x, y, z] = floor(x, z); put(V, x, y+1, z, x, y+4, z, 'air'); V[x, y+5, z] = 'sea_lantern' if x % 6 == 0 and z % 5 == 0 else 'white_concrete'
    line = lambda x0, x1, z0, z1, b='smooth_quartz': put(V, x0, y+1, z0, x1, y+4, z1, b)
    # 北の乗換口: 北通路の東の端 → 坂 → 改札
    for x in range(4578, 4590):
        for z in (753, 761): put(V, x, 1, z, x, 11, z, 'smooth_quartz')
        put(V, x, 11, 754, x, 11, 760, 'white_concrete')
    put(V, 4580, 5, 754, 4580, 11, 760, 'white_concrete'); put(V, 4585, 1, 754, 4585, 5, 760, 'smooth_stone')
    flight(V, 'x', 757, 4581, 1, 0, 6, 10, 2); put(V, 4581, 1, 754, 4586, 10, 754, 'smooth_quartz'); put(V, 4581, 1, 760, 4586, 10, 760, 'smooth_quartz')
    for z in (754, 760): put(V, 4577, 1, z, 4580, 4, z, 'air')
    put(V, 4580, 1, 755, 4580, 4, 759, 'air'); put(V, 4587, 7, 754, 4589, 10, 760, 'air')
    gate(V, 'x', 767, 4590, 4596, y, 'blue_carpet'); wall(4593, 10, 766, 'north', '', '新幹線', '北乗換口')
    # 中央の乗換口: 中央通路の東の端 → 階段 → 改札
    a = row[808][0]; put(V, a, y+1, 803, 4585, y+4, 803, 'smooth_quartz'); put(V, a, y+1, 813, 4585, y+4, 813, 'smooth_quartz')
    for z in range(804, 813): put(V, 4574, 1, z, a, 4, z, 'air'); put(V, 4574, 0, z, a, 0, z, 'polished_diorite')
    for z in (803, 813): put(V, 4574, 1, z, 4584, 5, z, 'smooth_quartz')
    flight(V, 'x', 808, a+1, 1, 0, 6, 10, 3); line(4585, 4585, 804, 812); gate(V, 'z', 4585, 804, 812, y, 'blue_carpet')
    wall(4584, 10, 808, 'west', '', '新幹線', '中央乗換口')
    # 1階の新幹線中央改札口から
    flight(V, 'z', 4595, 800, 1, 0, 6, 10, 5); put(V, 4595, 1, 800, 4595, 6, 805, 'smooth_quartz')
    for i in range(6): V[4595, 7, 800+i] = 'glass' if i < 5 else 'air'
    # ひかり広場の改札口: 1階の通路の北東から
    line(4599, 4599, 772, 784); line(4599, row[785][1], 785, 785, 'glass'); put(V, 4605, 1, 775, 4611, 4, 775, 'smooth_quartz')
    flight(V, 'x', 773, 4611, -1, 0, 6, 10)
    gate(V, 'x', 785, 4601, 4611, y, 'blue_carpet'); wall(4606, 10, 784, 'north', '', '新幹線', 'ひかり広場口'); wall(4611, 3, 776, 'south', '2階', 'ひかり広場', '← 階段')
    # 南の端: 待合室とトイレ。東側: 駅長室
    a, b = row[879]; m = 4600; line(a, b, 879, 879, 'glass'); line(m, m, 880, F2[1]); line(4585, 4587, 879, 879, 'air'); line(4604, 4605, 879, 879, 'air')
    for z in (882, 885, 888): put(V, 4580, y+1, z, 4594, y+1, z, 'spruce_slab[type=bottom]')
    put(V, 4608, y+1, 882, 4608, y+4, F2[1], 'light_gray_concrete')
    wall(4588, y+3, 878, 'north', '', '待合室'); wall(4606, y+3, 878, 'north', '', 'トイレ')
    e = row[832][1]; line(4611, 4611, 826, 838); line(4611, e, 826, 826); line(4611, e, 838, 838); put(V, 4611, y+1, 832, 4611, y+2, 832, 'air'); wall(4610, y+3, 833, 'west', '', '駅長室')
    for z in range(832, 878, 13):             # 柱
        for u in (4591, 4606): put(V, u+sh(z), y+1, z, u+sh(z), y+4, z, 'light_gray_concrete')
    for i, (a, b) in enumerate(spl):          # ホームへ
        for s in SZ:
            c = (a+b)//2+(a == 4580)+sh(s); flight(V, 'z', c, s, 1, y, 7, 16)
            wall(c+2, y+3, s-1, 'north', f'{11+i*2}・{12+i*2}番のりば', '新幹線', '↑')

def third(V, sh, plats, wall):
    """3階の広間の東から、改札を通って在来線の1〜6番ホームへ下りる"""
    y = 13; cells = [(x, z) for x in range(4498, 4504) for z in range(757, 784)]+[(x, z) for x in range(4498, 4557) for z in range(784, 795)]; inside = set(cells)
    for x, z in {(x+a, z+c) for x, z in cells for a in (-1, 0, 1) for c in (-1, 0, 1)}-inside:
        if x > 4497: put(V, x, y, z, x, y+4, z, 'white_concrete' if (x+z) % 7 == 0 else 'smooth_quartz')
    for x, z in cells: V[x, y, z] = 'polished_andesite' if z % 8 == 0 else 'smooth_stone'; put(V, x, y+1, z, x, y+3, z, 'air'); V[x, y+4, z] = 'sea_lantern' if x % 4 == 0 and z % 4 == 0 else 'white_concrete'
    put(V, 4497, y+1, 759, 4497, y+3, 762, 'air'); put(V, 4497, y, 759, 4497, y, 762, 'smooth_stone')
    gate(V, 'x', 780, 4498, 4503, y, 'red_carpet'); wall(4500, y+4, 779, 'north', '', '3階改札口', '1〜6番のりば')
    for i, (_, _, _, _, m) in enumerate(plats[:3]):      # 上から下りる。南へ上る階段として作る
        c = m+sh(780); flight(V, 'z', c, 777, 1, 6, 7, 16)
        for z in range(776, 784):
            for w in range(c-2, c+3): V[w, 17, z] = 'white_concrete'
            for w in (c-2, c+2): put(V, w, y+1, z, w, y+3, z, 'glass')
        for w in range(c-2, c+3): put(V, w, y, 776, w, y+3, 776, 'smooth_quartz')
        for w in range(c-1, c+2): put(V, w, y+1, 784, w, y+3, 784, 'air')
        wall(c+2, y+3, 785, 'south', f'{i*2+1}・{i*2+2}番のりば', '在来線', '↓'); V[c+2, y+3, 784] = 'smooth_quartz'
