"""博多駅。駅ビル、ホーム、線路を作り、外装や内装などの部品を順に組み立てる"""
import collections, json, random
from fukuoka.paths import D
from fukuoka.city import build as C
from fukuoka.landmarks.hakata_station import exterior as HX
from fukuoka.landmarks.hakata_station import interior as HI
from fukuoka.landmarks.hakata_station import around as HA
from fukuoka.landmarks.hakata_station import atrium as AT
from fukuoka.landmarks.hakata_station import deck as DK
from fukuoka.landmarks.hakata_station import floormap as FM
from fukuoka.landmarks.meiji_park import build as meiji_park
from fukuoka.landmarks.nishinippon_city_bank import build as nishinippon_city_bank
from fukuoka.landmarks.common import NB4, V, col, dist, edge, plant, put, sign, tree
from fukuoka.source.analyze import W, spans
from fukuoka.subway.build import cells_of

STREET = 3.4                                  # 駅前の地面の標高。ここをY=0とみなす
sh = lambda z: round(-0.06*(z-700))           # 線路とホームは南へ行くほど西へ寄る。u = x-sh(z) で考える
BED, PLAT = 5, 6                              # 在来線(2階): 路盤 / ホームの床(立つ高さは7)
SBED, SPLAT = 12, 13                          # 新幹線(3階): 路盤 / ホームの床(立つ高さは14)
HZ0, HZ1 = 776, 789                           # 中央の通路(1階)
# 在来線4面8線: (u左, u右, 北端, 南端, 階段の中心u)
PLATS = [(4507, 4519, 630, 796, 4513), (4528, 4542, 608, 868, 4535), (4552, 4563, 588, 868, 4557), (4569, 4577, 545, 868, 4573)]
TR = [[(533, 4536), (628, 4509), (800, 4499), (843, 4507), (1003, 4516)], [(533, 4541), (628, 4526), (868, 4512), (1003, 4520)], [(533, 4546), (628, 4529), (868, 4515), (1003, 4524)],
      [(533, 4551), (600, 4551), (868, 4535), (1003, 4531)], [(533, 4556), (600, 4555), (868, 4539), (1003, 4536)], [(533, 4565), (586, 4572), (868, 4555), (1003, 4543)],
      [(533, 4570), (586, 4574), (868, 4557), (1003, 4548)], [(533, 4589), (868, 4569), (1003, 4558)]]
SPL = [(4580, 4587), (4595, 4602), (4610, 4617)]; STR = [4578, 4589, 4593, 4604, 4608, 4619]      # 新幹線3面6線(u)
def at(poly, z):
    for (a, x), (b, y) in zip(poly, poly[1:]):
        if a <= z <= b: return round(x+(y-x)*(z-a)/(b-a))
def rails(xs, y, ok):
    """{z: x} の線路を置く。1マスずれる所は曲がった線路でつなぐ"""
    for z, x in xs.items():
        n = xs.get(z+1, x)
        if not ok(x, z): continue
        if n == x or not ok(n, z): V[x, y, z] = 'rail[shape=north_south]'
        else: V[x, y, z] = f'rail[shape=north_{"west" if n < x else "east"}]'; V[n, y, z] = f'rail[shape=south_{"east" if n < x else "west"}]'
def roofs(b):
    """LOD2の屋根の面から {(x,z): 高さ}"""
    h = {}; off = b['z0']-STREET
    for k, r in b['s']:
        if k != 'RoofSurface': continue
        o = r[0][:-1]; n = [0, 0, 0]
        for p, q in zip(o, o[1:]+o[:1]): n = [n[0]+(p[1]-q[1])*(p[2]+q[2]), n[1]+(p[2]-q[2])*(p[0]+q[0]), n[2]+(p[0]-q[0])*(p[1]+q[1])]
        if abs(n[2]) < 1e-6: continue
        c = [sum(p[i] for p in o)/len(o) for i in range(3)]
        for z, s, e in spans([[p[:2] for p in q[:-1]] for q in r]):
            for x in range(s, e): h[x, z] = max(h.get((x, z), -9), c[2]-(n[0]*(x+.5-c[0])+n[1]*(z+.5-c[1]))/n[2]+off)
    return h

def station(B, g):
    L2 = {b['id'][5:13]: b for b in json.load(open(f'{D}/lod2_landmarks.json'))}; by = {b['id'][5:13]: b for b in B}
    jr, sk = by['46d02246']['cells'], by['8f439747']['cells']
    # 建て替えるもの: ホームの上屋、新幹線の駅舎、駅前の大屋根と、高架の上に載っている小さな建物
    gone = ['acf2ba9c', '661edde1', 'fff0b66d', 'd6bc56eb', '8f439747', 'b0d92def', '7c0c9b99', '51da3a07', '7ab1e217', 'd18867bf', '74d28a5a', '65d2a2d0', 'bb30ac84', 'af964f52']
    for i in gone:
        for c in by[i]['cells'] if i in by else (): col(c, 1, by[i]['h']+1, 'air')
    keep = {c for b in B if b['id'][5:13] not in gone+['46d02246'] for c in b['cells']}
    canopy = {}
    for i in ('661edde1', 'fff0b66d', 'd6bc56eb', 'acf2ba9c'): canopy |= roofs(L2[i])
    high = {c for c, h in canopy.items() if h > 16 and c[1] >= 533}; hall = roofs(L2['8f439747'])
    lot = lambda x, z: g[z*W+x] == C.LOT and (x, z) not in keep
    # 高架の範囲
    deck = {(x, z) for z in range(533, 1004) for x in range(at(TR[0], z)-3, at(TR[7], z)+3) if lot(x, z)}
    sdeck = {c for c in sk | high} | {(u+sh(z), z) for z in range(735, 776) for u in range(4575, 4592)} | {(u+sh(z), z) for z in range(533, 595) for u in range(4583, 4608) if lot(u+sh(z), z)}
    sdeck -= jr | keep
    # --- 駅ビル(外側だけ)。正面は西。壁の見た目は exterior.py
    HX.facade(V, jr); HX.chikushi(V, by, sk)
    # --- 新幹線の駅舎。屋根の高さはLOD2のまま
    for c in sk:
        h = round(hall.get(c, 18.2)); V[c[0], h, c[1]] = 'light_gray_concrete'
        up = min([round(hall[c[0]+a, c[1]+b]) for a, b in NB4 if (c[0]+a, c[1]+b) in hall]+[h])
        if up < h: col(c, up, h, 'light_gray_concrete')
    for c in edge(sk):
        h = round(hall.get(c, 18.2)); t = c[0]+c[1]
        for y in range(1, h+1): V[c[0], y, c[1]] = 'white_concrete' if y in (1, 11, 12) or y >= h-1 or t % 7 == 0 else 'light_gray_stained_glass'
    # --- 在来線の高架。建物の中を通る所は壁を抜く
    inside = jr | sk
    for c in deck:
        roof_y = SBED-1 if c in sdeck or c in sk else 12
        V[c[0], BED, c[1]] = 'andesite'; col(c, PLAT, roof_y, 'air')
        if c in jr: V[c[0], 13, c[1]] = 'sea_lantern' if c[0] % 7 == 0 and c[1] % 9 == 0 else 'light_gray_concrete'
    for c in edge(deck):
        out = [(c[0]+a, c[1]+b) for a, b in NB4 if (c[0]+a, c[1]+b) not in deck]
        if c in inside and all(o in inside for o in out): col(c, 1, SBED-1 if c in sk else 13, 'light_gray_concrete')
        else: col(c, 1, BED, 'light_gray_concrete'); col(c, PLAT, PLAT+1, 'white_concrete')
    for c in canopy:
        if c in deck and c not in high and c not in sdeck and c not in jr: V[c[0], 13, c[1]] = 'white_concrete' if c[1] % 6 == 0 else 'light_gray_stained_glass'
    for i, (a, b, n, s, m) in enumerate(PLATS):
        for z in range(n, s+1):
            for u in range(a, b+1):
                c = (u+sh(z), z)
                if c in deck: V[c[0], PLAT, z] = 'yellow_concrete' if u in (a+1, b-1) else 'smooth_quartz'; col(c, PLAT+1, 10, 'air')
            if z % 12 == 0 and FM.clear1(z) and ((m+sh(z), z) in canopy or (m+sh(z), z) in jr or (m+sh(z), z) in sdeck):
                col((m+sh(z), z), PLAT+1, SBED-1 if (m+sh(z), z) in sdeck else 12, 'white_concrete'); V[m+sh(z), 10, z+1] = V[m+sh(z), 10, z-1] = 'sea_lantern'
    for t in TR: rails({z: at(t, z) for z in range(534, 1003)}, PLAT, lambda x, z: (x, z) in deck)
    # --- 新幹線の高架
    ed = edge(sdeck)
    for c in sdeck:
        V[c[0], SBED, c[1]] = 'andesite'
        if c not in ed or c in high: col(c, SPLAT, 16, 'air')
        if c in high and c not in sk: V[c[0], 17, c[1]] = 'white_concrete' if c[1] % 6 == 0 else 'light_gray_stained_glass'
    for c in ed:
        out = [(c[0]+a, c[1]+b) for a, b in NB4 if (c[0]+a, c[1]+b) not in sdeck]
        if c not in sk: col(c, SPLAT, SPLAT+1, 'white_concrete')
        if c not in sk and c not in deck and c not in jr: col(c, 1, SBED-1, 'light_gray_concrete')
        if c in sk and any(o[1] > 985 for o in out): col(c, SPLAT, 16, 'air')      # 南の端は線路の出口
    for c in edge(sk):                         # 駅舎の内と外で高架がつながる所は壁を抜く
        if any((c[0]+a, c[1]+b) in sdeck and (c[0]+a, c[1]+b) not in sk for a, b in NB4): col(c, SPLAT, 16, 'air')
    ok = lambda x, z: (x, z) in sdeck and ((x, z) not in ed or z < 536 or z > 985 or (x, z) in edge(sk) and V.get((x, SPLAT, z)) == 'air')
    for a, b in SPL:
        for z in range(560, 986):
            if a == 4610 and z < 774 or a == 4595 and z < 590: continue
            for u in range(a, b+1):
                c = (u+sh(z), z)
                if c in sdeck and c not in ed: V[c[0], SPLAT, z] = 'yellow_concrete' if u in (a+1, b-1) else 'white_concrete'
            m = ((a+b)//2+sh(z), z)
            if z % 12 == 0 and FM.clear2(z) and m in sdeck and m not in ed and (m in sk or m in high): col(m, SPLAT+1, 16, 'light_gray_concrete'); V[m[0], 16, z+1] = V[m[0], 16, z-1] = 'sea_lantern'
    for u in STR: rails({z: u+sh(z) for z in range(533, 1000) if not (u >= 4604 and z < 774 or u == 4578 and z < 740)}, SPLAT, ok)
    # --- 1階の通路。西の吹き抜けから東口まで、まっすぐ歩ける
    wx = lambda z: min(x for x, q in jr if q == z); west = {z: wx(z) for z in range(765, 800)}; ex = {z: max(x for x, q in sk if q == z) for z in range(HZ0-1, HZ1+2)}
    for z in range(768, 798):
        for x in range(west[z]+1, 4497): col((x, z), 1, 19, 'air'); V[x, 0, z] = 'polished_andesite' if (x+z) % 8 == 0 else 'polished_diorite'; V[x, 20, z] = 'sea_lantern' if x % 6 == 0 and z % 6 == 0 else 'white_concrete'
    for z in (767, 798):
        for x in range(west[z]+1, 4498): col((x, z), 1, 20, 'smooth_quartz'); col((x, z), 5, 16, 'white_concrete' if x % 5 == 0 else 'light_blue_stained_glass')
    for z in range(767, 799): col((4497, z), 1, 20, 'smooth_quartz')
    for z in range(HZ0-1, HZ1+2):
        for x in range(4497 if z in (HZ0-1, HZ1+1) else west[z], ex[z]+1):
            if z in (HZ0-1, HZ1+1): col((x, z), 1, 4, 'white_concrete' if x % 6 == 0 else 'smooth_quartz'); continue
            V[x, 0, z] = 'polished_andesite' if z in (HZ0+3, HZ1-3) else 'polished_diorite'; col((x, z), 1, 4, 'air')
            if x >= 4497: V[x, BED, z] = 'sea_lantern' if x % 6 == 0 and z in (HZ0+3, HZ1-3) else V.get((x, BED, z)) if (x, z) in deck else 'white_concrete'
    # --- 間取り: 改札、通路、階段
    def label(x, y, z, f, t): sign(x, y, z, f'oak_wall_sign[facing={f}]', t)
    wall = lambda x, y, z, f, *t: label(x, y, z, f, list(t)+['']*(4-len(t)))
    HI.fittings(V, sign, west); AT.atrium(V, west, wall); FM.rooms(V); FM.second(V, sk, deck, sh, SPL, wall); FM.ground(V, sh, PLATS, wall); FM.third(V, sh, PLATS, wall)
    HI.platforms(V, sign, PLATS, SPL, sh, deck, sdeck, FM.HOLES)
    # --- 正面: 軒、大時計、大屋根(LOD2の曲面)と、駅前の広場
    HX.front(V, jr, roofs(L2['b0d92def']))
    HX.plazas(V, by, g, {c for b in B for c in b['cells']}, tree)
    label(west[773]-1, 3, 773, 'west', ['', '博多駅', 'Hakata', ''])
    for z in (716, 729, 742): wall(4401, 2, z, 'east', '', 'バスのりば', '博多駅前')
    # --- 屋上の庭
    e = edge(jr); d = dist(jr, e)
    for c in jr:
        V[c[0], 55, c[1]] = 'smooth_stone'; V[c[0], 56, c[1]] = 'white_concrete' if c in e else 'smooth_stone' if d[c] <= 4 or d[c] % 14 == 0 else 'grass_block'
        if c in e: col(c, 57, 58, 'white_concrete' if (c[0]+c[1]) % 8 == 0 else 'glass')
    loop = cells_of([(4478, 806), (4496, 806), (4496, 830), (4478, 830)]); n = len(loop)
    put(4476, 56, 804, 4498, 56, 832, 'smooth_stone'); put(4480, 56, 808, 4494, 56, 828, 'grass_block')
    nm = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
    for i, (x, z) in enumerate(loop):
        s = {nm[p[0]-x, p[1]-z] for p in (loop[i-1], loop[(i+1) % n])}
        V[x, 57, z] = 'rail[shape='+('east_west' if s == {'east', 'west'} else 'north_south' if s == {'north', 'south'} else '_'.join(sorted(s, key=('north', 'south', 'east', 'west').index)))+']'
    AT.lift(V, wall)
    kp = {c for b in B for c in b['cells'] if b['id'][5:13] not in ('37c2717e',)}
    print('新しいビル', [len(s) for s in nishinippon_city_bank.bank(V, g, kp)]); print('公園の園路の長さ', round(meiji_park.park(V, g, kp-{c for c in kp if 4244 <= c[0] <= 4290 and 846 <= c[1] <= 950}, tree)[1]))
    SB = [b[:3] for b in json.load(open(f'{D}/subway_expect.json'))['blocks']]
    HA.walls(V, by); DK.deck(V, jr, by, {(x, z) for x, y, z in SB if y >= -1}, wall); AT.glow(V, west, jr, {(x, z) for x, y, z in SB if y >= -1})
    cut = [V.pop(tuple(p)) for p in SB if tuple(p) in V]; print('地下鉄の入口にゆずった所', collections.Counter(cut))        # 大屋根の下の入口
                               # 広場を囲むビル
    for (x, y, z), b in list(V.items()):       # 台の下に隠れる芝生は、光が届かず土に変わるので、はじめから土にする
        if b == 'grass_block' and V.get((x, y+1, z), 'air').split('[')[0] in ('white_concrete', 'smooth_stone_slab', 'smooth_stone', 'polished_diorite', 'polished_diorite_slab'): V[x, y, z] = 'dirt'
    rnd = random.Random(5); taken = {(x, z) for x in range(4466, 4500) for z in range(766, 834)}
    plant([c for c in jr if V[c[0], 56, c[1]] == 'grass_block' and d[c] > 7 and c not in taken], 11, lambda c: 'small', rnd, 56, set())
    for c in jr:
        if V[c[0], 56, c[1]] == 'grass_block' and (c[0], 57, c[1]) not in V and rnd.random() < .06: V[c[0], 57, c[1]] = rnd.choice(('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy'))
    return dict(front=(4405, 24, 782, -90, -2), platform=(4535+sh(705), 7, 705, 180, 5), shinkansen=(4598+sh(850), 14, 850, 180, 5), roof=(4500, 57, 800, 90, 10), hall=(4494, 1, 783, 90, -8), floor2=(4464, 10, 783, 90, 0), deck2=(4459, 10, 700, 180, 0), hall3=(4480, 14, 762, 180, 0), gate=(4542, 1, 776, 180, 0), gate_c=(4518, 1, 788, 0, 0), passage=(4502, 1, 808, -90, 0), shinkansen2=(4595, 7, 808, 0, 0), around=(4425, 45, 700, 150, 15), chikushi=(4652, 1, 735, -60, -12), meiji=(4268, 6, 935, 180, 0), hakata=(4330, 95, 1010, -135, 25))
