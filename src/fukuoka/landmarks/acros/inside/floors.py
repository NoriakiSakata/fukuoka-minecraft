"""アクロス福岡の中。部屋の並びは公式の館内図(地下2階から7階)、階の高さは断面図、色と家具は写真から。
店の種類と並び、部屋の細かい寸法、机と椅子の数、階段の場所(エスカレーターを階段で表した)は推定。オフィスの階(8階から上)、駐車場(地下3階と4階)、楽屋は作らない。
地下鉄と市役所への地下の通路は、シャッターで閉じてある"""
import math
from fukuoka.landmarks.acros.inside import hall
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import Level, around, box, flight, lights, side, use
from fukuoka.landmarks.acros.shape import at, uv
from fukuoka.landmarks.common import NB4, SIDE, V, col, edge
ARENA = (31, 74, 8)                                                        # 円形ホールの中心と半径
disc = lambda u0, v0, r: lambda u, v: math.dist((u, v), (u0, v0)) < r
B2 = [('', box(6, 20, 66, 28), 'mall', None), ('', box(33, 27, 66, 66), 'mall', None), ('', box(36, 65, 40, 91), 'mall', None), ('', box(30, 86, 52, 91), 'mall', None), ('', box(66, 17, 96, 33), 'plain', None),
      ('', box(26, 27, 33, 33), 'lift', None), ('トイレ', box(15, 28, 25, 34), 'wc', [(20, 28)]),
      ('パン', box(6, 6, 18, 20), 'bakery', None), ('甘味', box(18, 6, 30, 20), 'sweets', None), ('洋服', box(30, 6, 42, 20), 'clothes', None), ('本', box(42, 6, 54, 20), 'books', None), ('雑貨', box(54, 6, 66, 20), 'goods', None),
      ('ラーメン', box(21, 35, 33, 45), 'ramen', [(33, 40)]), ('すし', box(21, 45, 33, 55), 'sushi', [(33, 50)]), ('定食', box(21, 55, 33, 65), 'set_meal', [(33, 60)]), ('喫茶', box(21, 65, 36, 78), 'cafe', [(36, 72)]), ('トイレ', box(24, 79, 36, 85), 'wc', [(36, 82)]),
      ('洋食', box(40, 68, 51, 85), 'set_meal', [(40, 76)]), ('イベントホール/ロビー', box(52, 66, 66, 92), 'foyer', [(58, 66)]),
      ('練習室1', box(67, 5, 83, 17), 'practice', [(75, 17)]), ('練習室2', box(84, 5, 95, 11), 'practice', [(90, 17)]), ('練習室3', box(84, 11, 95, 17), 'practice', [(90, 17)]), ('練習室4', box(72, 27, 80, 33), 'practice', [(76, 27)]), ('練習室5', box(82, 27, 90, 33), 'practice', [(86, 27)])]
B1 = [('', box(26, 17, 66, 28), 'mall', None), ('', box(35, 27, 66, 66), 'mall', None), ('', box(36, 64, 40, 84), 'mall', None), ('', box(50, 64, 61, 82), 'mall', None), ('', box(26, 27, 33, 33), 'lift', None),
      ('時計と宝石', box(28, 6, 41, 17), 'goods', None), ('洋服', box(41, 6, 54, 17), 'clothes', None), ('化粧品', box(54, 6, 66, 17), 'beauty', None), ('靴とかばん', box(22, 34, 35, 48), 'clothes', [(35, 41)]), ('旅の道具', box(22, 48, 35, 62), 'goods', [(35, 55)]), ('手芸', box(22, 63, 36, 80), 'goods', [(36, 72)]), ('文具', box(40, 67, 50, 81), 'books', [(40, 74)])]
F1 = [('', box(38, 8, 56, 28), 'mall', None), ('', box(6, 22, 39, 25), 'mall', None), ('', box(22, 27, 66, 66), 'mall', None), ('', box(14, 32, 36, 58), 'mall', None), ('', box(46, 60, 66, 81), 'mall', None), ('', box(24, 58, 47, 84), 'comm', None),
      ('', box(26, 25, 33, 31), 'lift', None), ('トイレ', box(15, 25, 25, 32), 'wc', [(20, 32)]), ('銀行', box(6, 8, 23, 22), 'office', [(15, 22)]), ('洋菓子', box(23, 8, 38, 22), 'sweets', [(38, 16)]), ('洋服', box(56, 9, 74, 23), 'clothes', [(56, 17)]),
      ('円形ホール', disc(*ARENA), 'gallery', [(36, 67)]), ('匠ギャラリー', box(26, 84, 46, 94), 'crafts', [(36, 84)])]
F2 = [('', box(20, 17, 42, 28), 'mall', None), ('', box(22, 27, 66, 66), 'mall', None), ('', box(8, 30, 24, 35), 'mall', None), ('', box(36, 60, 46, 84), 'mall', None), ('', box(23, 58, 37, 85), 'hallway', None),
      ('', box(26, 24, 33, 31), 'lift', None), ('トイレ', box(14, 24, 25, 30), 'wc', [(20, 30)]), ('洋服', box(20, 6, 41, 17), 'clothes', None), ('匠ギャラリー2', box(7, 36, 22, 49), 'gallery', [(22, 42)]), ('文化観光/情報ひろば', box(7, 49, 22, 57), 'info', [(22, 53)]), ('チケット/センター', box(7, 57, 23, 63), 'office', [(23, 60)]),
      ('交流ギャラリー', box(7, 63, 23, 84), 'gallery', [(23, 72)]), ('セミナー室2', box(7, 85, 29, 94), 'seminar', [(26, 85)]), ('セミナー室1', box(29, 85, 46, 94), 'seminar', [(33, 85)])]
F3 = [('', box(22, 24, 66, 60), 'mall', None), ('', box(8, 29, 46, 36), 'mall', None), ('', box(22, 48, 26, 78), 'mall', None), ('', box(26, 24, 33, 28), 'lift', None), ('雑貨と本', box(8, 36, 22, 49), 'books', [(22, 42)]),
      ('創業支援/センター', box(7, 50, 22, 77), 'office', [(22, 62)]), ('パスポート/センター', box(26, 60, 45, 77), 'office', [(26, 68)])]
STRIP = [('', box(8, 29, 46, 36), 'carpet', None), ('', box(26, 25, 33, 29), 'lift', None), ('トイレ', box(12, 23, 24, 29), 'wc', [(18, 29)])]
F4 = [('', box(26, 28, 66, 68), 'carpet', None), *STRIP, ('', box(8, 35, 27, 43), 'carpet', None), ('国際会議場', box(5, 43, 26, 65), 'congress', [(26, 50), (26, 58)])]
F5 = [('', box(26, 28, 66, 67), 'carpet', None), *STRIP, ('', box(8, 35, 27, 37), 'carpet', None), ('503', box(7, 37, 14, 42), 'meeting', [(10, 37)]), ('502', box(14, 37, 20, 42), 'meeting', [(17, 37)]), ('501', box(20, 37, 27, 42), 'meeting', [(24, 37)])]
F6 = [('', box(15, 34, 22, 63), 'carpet', None), ('', box(30, 28, 66, 36), 'carpet', None), *STRIP, *[(f'{606+i}', box(5, 36+i*8, 15, 44+i*8), 'meeting', [(15, 40+i*8)]) for i in range(3)], *[(f'{601+i}', box(22, 36+i*5.2, 34, 41.2+i*5.2), 'meeting', [(22, 38.6+i*5.2)]) for i in range(5)]]
F7 = [('', box(20, 34, 25, 57), 'carpet', None), ('', box(30, 28, 66, 36), 'carpet', None), *STRIP, ('大会議室', box(5, 36, 20, 54), 'meeting', [(20, 40), (20, 50)]), ('701', box(25, 37, 34, 46), 'meeting', [(25, 42)]), ('702', box(25, 46, 34, 55), 'meeting', [(25, 50)])]

def interior(S, H, T, G):
    """Sは建物、Hは庭と屋上の高さ、Tは吹き抜けの筒、Gは公園側の入口の塊。ホールの客席の数を返す"""
    use(uv, at); rim = edge(T); core = T-rim; whole = set(S)
    roofed = lambda y: {c for c in whole-T-G if H.get(c, 0) >= y+2}        # 天井を置いても、庭の土に届かない所
    hallcells = {c for c in S if 65 <= uv(c)[0] < 96 and 26 <= uv(c)[1]}; west = whole-hallcells
    # 吹き抜けの穴。1階は西の半分、地下1階はその内側
    pit = lambda r: {c for c in core if math.dist(uv(c), (55, 48)) < r and uv(c)[0] < 55}
    p1, p0 = pit(11), pit(9)
    south = {c for c in west-G-T if 47 <= uv(c)[0] < 66 and 58 <= uv(c)[1] < 81}; north = {c for c in west if 40 <= uv(c)[0] < 55 and 9 <= uv(c)[1] < 33}-T; tall = south | north      # 3階ぶんの高さがある、南北の通り
    L = {}
    L[-10] = Level(-10, 3, B2, F.STYLES, whole-{c for c in whole if uv(c)[1] > 93})
    L[-5] = Level(-5, 3, B1, F.STYLES, west-{c for c in west if uv(c)[1] > 93}, p0, cap=True)
    L[0] = Level(0, 3, F1, F.STYLES, {c for c in west-G if c in T or H.get(c, 0) > 6}, p1)
    for y, h, R in ((5, 3, F2), (11, 3, F3), (15, 3, F4), (19, 3, F5), (23, 3, F6), (27, 3, F7)):
        L[y] = Level(y, h, R, F.STYLES, ({c for c in roofed(y+h+1) & west if uv(c)[0] < 47 and not (uv(c)[0] > 40 and uv(c)[1] < 30)})-(tall if y < 15 else set()), T | (tall if y < 15 else set()))
        near = {c for c in rim if any(n in L[y].R for n in around(c))}
        for x, z in near:                                                  # 回廊に面した筒の壁をあけ、白い帯だけを残す
            V[x, y, z] = 'smooth_quartz'; col((x, z), y+h+1, 11 if y == 5 else y+h+1, 'smooth_quartz')
            for t in range(y+1, y+h+1): V[x, t, z] = 'air'
    for c in core:                                                         # 筒の中は、地下2階の床から屋根まで空ける
        x, z = c
        if c in p0: col(c, -9, 0, 'air')
        elif c in p1: col(c, -4, 0, 'air')
        for y in range(1, 52): V[x, y, z] = 'air'
    for c in rim:
        if c in L[0].R: col(c, 1, 3, 'air' if uv(c)[0] < 60 or uv(c)[1] < 40 or uv(c)[1] > 58 else V.get((c[0], 2, c[1]), 'air')); V[c[0], 4, c[1]] = 'smooth_quartz'
    e = edge(tall)
    for c in tall:                                                         # 南北の高い通りの壁と天井
        x, z = c; top = min(13, H.get(c, 15)-2)
        for y in range(4, top+1):
            q = [side(c, d) for d in SIDE]; open_ = any(n in L[f].R for n in q for f in (5, 11) if f <= y <= f+3) or all(n in tall or n in T for n in q)
            V[x, y, z] = 'air' if open_ else 'ochre_froglight' if y in (5, 10) and round(uv(c)[1]) % 4 == 0 else 'white_concrete' if y % 5 else 'smooth_quartz'
        V[x, top+1, z] = 'ochre_froglight' if round(uv(c)[0]) % 5 == 0 and round(uv(c)[1]) % 5 == 0 else 'smooth_quartz'
    A, seats = hall.auditorium(S); hall.lobby(S, H, A); hall.entrance(S)
    for c in whole:                                                        # 明治通りと公園の入口。内がわの壁をあける
        u, v = uv(c)
        if 48 <= u < 55 and 6.5 < v < 10.5 or c not in G and 50 < u < 60 and 77 < v and any(V.get((n[0], 1, n[1])) == 'air' for n in around(c, 2) if n in G):
            for y in (1, 2, 3): V[c[0], y, c[1]] = 'air'
            L[0].wall.discard(c); L[0].door.add(c)
    big_rooms(L, whole)
    flights(L)
    for l in L.values(): F.furnish(l)
    special(L); lights()
    return seats, L

def flights(L):
    flight(57, 60, 'north', 5, -10, 3); flight(59, 47, 'north', 5, -5, 3)                       # 吹き抜けの、地下2階から1階まで
    flight(25, 50, 'north', 5, 0, 2); flight(30, 42, 'south', 6, 5, 2)                            # 西の1階から3階まで
    flight(11, 33, 'east', 4, 11, 2); flight(18, 34, 'east', 4, 15, 2); flight(25, 35, 'east', 4, 19, 2); flight(33, 33, 'east', 4, 23, 2)
def big_rooms(L, S):
    """天井の高い部屋。イベントホールと国際会議場"""
    E = {c for c in S if 66 <= uv(c)[0] < 89 and 56 <= uv(c)[1] < 88}; rim = edge(E)
    for c in E:
        u, v = uv(c); x, z = c; stage = v < 62.5 and 69 < u < 86; V[x, -10, z] = 'oak_planks' if (math.floor(u)//2+math.floor(v)//2) % 2 else 'birch_planks'; V[x, -3, z] = 'ochre_froglight' if round(u) % 4 == 0 and round(v) % 4 == 0 else 'black_concrete'
        for y in range(-9, -3): V[x, y, z] = ('ochre_froglight' if y == -7 and round(u if v < 58 or v > 86 else v) % 4 == 0 else 'stripped_oak_wood' if y < -6 else 'white_concrete') if c in rim else 'air'
        if c in rim: continue
        if stage: V[x, -9, z] = 'acacia_planks'
        elif v > 65 and v < 86 and z % 2 == 0 and abs(abs(u-77.5)-3.6) > .8 and 68 < u < 87: V[x, -9, z] = 'polished_blackstone_stairs[facing=south]'
        if v < 57.6 and abs(u-77.5) < 4: 
            for y in (-7, -6): V[x, y, z] = 'black_concrete'
        if round(u) % 4 == 2 and round(v) % 6 == 0: V[x, -4, z] = 'iron_bars[north=false,east=true,south=false,west=true]'
    for vv in (68, 80):                                                    # ロビーから入る扉
        c = min(rim, key=lambda c: math.dist(uv(c), (66, vv)))
        for n in around(c, 1):
            for k in (-1, 0, 1):
                q = (n[0]+k, n[1])
                if q in S and 64 < uv(q)[0] < 68: 
                    for y in (-9, -8): V[q[0], y, q[1]] = 'air'
    l = L[15]; C = l.cells(name='国際会議場'); W = {c for c in l.wall if any(side(c, d) in C for d in SIDE)} | {c for c in l.wall if box(5, 43, 26, 65)(*uv(c))}
    for c in C | W:                                                        # 5階ぶんまで吹き抜け。奥に傍聴席
        u, v = uv(c); x, z = c
        for y in range(18, 23): V[x, y, z] = 'air' if c in C else 'ochre_froglight' if y == 20 and round(u+v) % 5 == 0 else 'white_concrete' if y > 19 else 'stripped_oak_wood'
        V[x, 23, z] = 'smooth_quartz' if round(u) % 4 == 0 or round(v) % 4 == 0 else 'ochre_froglight' if round(u) % 4 == 2 and round(v) % 4 == 2 else 'white_concrete'
        if c in C and v > 59.5:
            f = 19 if v < 61.5 else 20; col(c, 19, f, 'stripped_oak_wood'); front = v < 60.6
            if front: V[x, 20, z] = 'stripped_oak_wood'
            elif v > 61 and round(u) % 7: V[x, f+1, z] = 'polished_blackstone_stairs[facing=south]'
def special(L):
    """型だけでは表せない所。案内所、円形ホール、国際会議場の机、店の外の椅子、閉じた地下の通路"""
    for i in range(-3, 4):                                                 # 1階の総合案内。青い段の入ったカウンター
        c = at(38+i, 58)
        if L[0].clear(c): V[c[0], 1, c[1]] = 'light_blue_terracotta' if i % 2 else 'smooth_quartz'
    for c in L[0].cells(name='円形ホール'):                                # 丸い舞台を、段の付いた椅子が囲む
        u, v = uv(c); r = math.dist((u, v), ARENA[:2]); x, z = c
        for y in (1, 2, 3):
            if V.get((x, y, z)) in ('white_concrete', 'light_blue_terracotta', 'yellow_terracotta', 'red_terracotta', 'lime_terracotta', 'cyan_terracotta', 'orange_terracotta'): V[x, y, z] = 'air'
        if r > 3.6 and v > ARENA[1]-1 and int(r) % 2 == 0 and L[0].clear(c, 2): V[x, 1, z] = 'birch_stairs[facing=south]'
    inner = L[0].cells(name='円形ホール')
    for c in inner:                                                        # 内がわの壁は、写真のとおり暗い青
        if any(side(c, d) in L[0].wall for d in SIDE) and L[0].clear(c, 2): col(c, 1, 3, 'cyan_terracotta')
    art = ('light_blue_terracotta', 'yellow_terracotta', 'lime_terracotta', 'red_terracotta')
    for y, k in ((0, 'comm'), (5, 'hallway')):                             # 1階のコミュニケーションエリアと、2階のメッセージホワイエ。展示の板と、机と椅子
        l = L[y]; S = {c for c, i in l.R.items() if l.info[i][1] == k}
        for u in range(24, 48, 5):
            for v in range(60, 84, 5):
                c = at(u, v); e, w = side(c, 'east'), side(c, 'west')
                if not all(n in S and l.clear(n, 1) for n in around(c)): continue
                if (u+v) % 10 < 5:
                    for n in (e, c, w): col(n, y+1, y+2, 'smooth_quartz')
                    V[c[0], y+2, c[1]] = art[(u//5+v//5) % 4]
                else: V[c[0], y+1, c[1]] = 'oak_slab[type=top]'; V[e[0], y+1, e[1]] = 'oak_stairs[facing=east]'; V[w[0], y+1, w[1]] = 'oak_stairs[facing=west]'
    for c in L[0].wall:
        if math.dist(uv(c), ARENA[:2]) < ARENA[2]+1.5: col(c, 1, 3, 'orange_terracotta')
    F.classroom(L[15], next(i for i, q in L[15].info.items() if q[0] == '国際会議場'), 'north', 'oak_slab[type=top]')
    for y in (-10, -5, 0, 5):                                              # 通りの白い柱と、植木を囲む腰かけ
        l = L[y]; roads = {i for i, (_, k, _) in l.info.items() if k in ('mall', 'plain')}
        for u in range(9, 96, 9):
            for v in range(12, 92, 10):
                c = at(u, v)
                if l.R.get(c) in roads and l.clear(c, 2) and V.get((c[0], y+4, c[1]), 'air') != 'air': col(c, y+1, y+3, 'polished_diorite' if y < 0 else 'white_concrete')
                c = at(u+4.5, v+5)
                if y != 5 and l.R.get(c) in roads and all(l.clear(n, 1) for n in around(c)):
                    V[c[0], y+1, c[1]] = 'moss_block'; V[c[0], y+2, c[1]] = 'azalea_leaves[persistent=true]'
                    for d in SIDE: n = side(c, d); V[n[0], y+1, n[1]] = 'birch_slab[type=bottom]'
    for name, u, v in (('地下鉄への通路', 6, 24), ('市役所への通路', 38, 91)):
        for c in L[-10].wall:
            if math.dist(uv(c), (u, v)) < 3:
                for y in (-9, -8, -7): V[c[0], y, c[1]] = 'light_gray_concrete' if y % 2 else 'gray_concrete'
