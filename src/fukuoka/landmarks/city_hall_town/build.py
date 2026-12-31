"""アクロス福岡と天神中央公園を囲むビル。福岡市役所(city_hall.py)と済生会福岡総合病院(hospital.py)は専用に作り、川向かいと南のビルは、市役所の15階から撮った写真などで色と窓の型を決めた。
輪郭と高さはPLATEAU。写真のないビルは、用途と高さから選んだ色と窓の型で、実物の色ではない(推定)。店の名前、ロゴ、看板は作らない。
北の明治通りぞいと天神の側は、赤煉瓦文化館の周りの街並み(akarenga_town)が受け持つ"""
import json, random
from fukuoka.city import build as C
from fukuoka.landmarks.akarenga_town import build as town
from fukuoka.landmarks.akarenga_town.build import GLASS, HOME, OFFICE, axis, rooftop, skin
from fukuoka.landmarks.city_hall_town import city_hall as hall, hospital as clinic
from fukuoka.landmarks.common import V, col
from fukuoka.landmarks.one_fukuoka_bldg.trees import street_tree
from fukuoka.paths import D
from fukuoka.source.analyze import W, conv
BOX = (2640, 530, 3092, 885)                                               # 整える範囲
SKIP = (hall.HALL, hall.PORCH, hall.ANNEX, clinic.ID, 'febd87d6', '832a852f', 'd0925b64')      # 専用に作るものと、旧福岡県公会堂貴賓館、公園の木立、ワンビル
PINK, CREAM = 'white_terracotta', 'smooth_quartz'
# 型は akarenga_town の STYLE と同じ並び: 壁, 帯や枠, 窓, 並べ方, 柱の間隔
KNOWN = {'1714da3e': (CREAM, 'white_concrete', GLASS, 'grid', 6), 'f190a6a1': (CREAM, 'white_concrete', GLASS, 'grid', 5), 'ba68fb34': (CREAM, 'light_gray_concrete', GLASS, 'grid', 5),      # 橋のたもとの白いビル
         '5458ca8e': (PINK, 'smooth_quartz', GLASS, 'saw', 6), '2384af34': (CREAM, 'white_concrete', GLASS, 'balcony', 5), '1770ebd1': ('smooth_sandstone', CREAM, GLASS, 'balcony', 5), '363c12c4': (PINK, 'white_concrete', 'black_stained_glass', 'balcony', 14),
         'ee275f4f': (PINK, 'white_concrete', GLASS, 'balcony', 6), '9bb3ab47': ('gray_concrete', 'polished_deepslate', GLASS, 'grid', 6), 'd4f099a9': (PINK, 'white_concrete', GLASS, 'grid', 4), 'eab5e244': (PINK, 'white_concrete', GLASS, 'grid', 4),
         '3eb58240': ('bricks', 'terracotta', GLASS, 'grid', 4), 'aadc255e': ('brown_terracotta', 'polished_granite', GLASS, 'grid', 3)}
STATUS = [dict(name='福岡市役所', level='photo', ids=(hall.HALL, hall.PORCH, hall.ANNEX)), dict(name='済生会福岡総合病院', level='photo', ids=(clinic.ID,), move=(20, 40)),
          dict(name='公園の周りの写真を見たビル', level='photo', ids=tuple(KNOWN), label=False), dict(name='公園の周りのそのほかのビル', level='guess', ids=lambda B: [b['id'][5:13] for b, st in targets(B) if not st], key=(BOX, SKIP), label=False)]

def targets(B):
    """整える建物と、写真で決めた型(写真がなければNone)"""
    done = {b['id'] for b, _ in town.targets(B)} | set(town.SKIP); x0, z0, x1, z1 = BOX
    for b in B:
        S = b['cells']; i = b['id'][5:13]; x, z = sum(c[0] for c in S)/len(S), sum(c[1] for c in S)/len(S)
        if b['id'] in done or b['id'][:13] in town.SKIP or i in SKIP or not (x0 <= x < x1 and z0 <= z < z1) or len(S) < 40 or b['h'] < 7: continue
        yield b, KNOWN.get(i)
def city_hall_town(B, g):
    by = {b['id'][5:13]: b for b in B}; foot = {b['id']: conv(b['foot'][0])[0] for b in json.load(open(f'{D}/bldg.json')) if b['foot']}; n = [0, 0]; taken = {c for b in B for c in b['cells']}
    turn = lambda b: axis([tuple(p) for p in foot[b['id']]])
    for b, st in targets(B):
        r = random.Random(b['id']); n[not st] += 1; st = st or r.choice(HOME if str(b['u']) in ('411', '412', '413', '414', '415') else OFFICE); fl = b['fl'] if 3 <= b['h']/b['fl'] <= 5.5 else max(1, round(b['h']/3.6)); fl = min(fl, max(1, b['h']//3))
        skin(b['cells'], b['h'], fl, st, turn(b), r); rooftop(b['cells'], b['h'], r, st)
    hall.city_hall(by[hall.HALL]['cells'], by[hall.HALL]['h']); hall.porch(by[hall.PORCH]['cells'])
    ground = lambda c: g[c[1]*W+c[0]] == C.LOT and c not in taken
    turf = hall.plaza(by[hall.ANNEX]['cells'], ground); b = by[clinic.ID]; clinic.hospital(b['cells'], b['h'], turn(b), random.Random(121))
    rnd = random.Random(8); trees = 0                                      # 市役所の敷地の木。北と南の植え込みと、広場のまわり
    for x, z in ((2712, 706), (2724, 703), (2736, 700), (2712, 730), (2716, 745), (2720, 760), (2728, 778), (2738, 776), (2748, 773), (2733, 788), (2744, 785), (2808, 780), (2820, 780), (2814, 787), (2776, 652)):
        if all(ground((x+i, z+j)) and (x+i, 1, z+j) not in V and (x+i, z+j) not in turf for i in (-1, 0, 1) for j in (-1, 0, 1)): street_tree(x, z, 8+rnd.randrange(3), 3, 'oak_leaves', rnd, taken); V[x, 0, z] = 'rooted_dirt'; trees += 1
    print('公園の周りのビル 写真', n[0]+2, '推定', n[1], '市役所の木', trees)
    return dict(city_hall=(2842, 3, 700, 90, -25))
