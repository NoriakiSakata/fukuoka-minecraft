"""博多駅の広場を囲むビルの外壁。build_landmark.py から使う。
輪郭と高さはPLATEAUのデータのまま。壁の色と窓割りは写真を見て決めた(写真の一覧は docs/design.md)。
写真で確かめられたビルだけを塗り替える。窓や柱の間隔は推定。看板、広告、企業名は作らない。"""
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
LG, GG, LB, WG = 'light_gray_stained_glass', 'gray_stained_glass', 'light_blue_stained_glass', 'white_stained_glass'

# 1マスの見た目を返す関数。y=高さ t=壁にそった位置 h=建物の高さ d=壁の向き(n s e w)
def bronze(y, t, h, d):                       # 銅色の壁と、横一列の窓。上から3割の所に暗い帯
    if y <= 4: return 'polished_deepslate' if t % 6 == 0 else LG
    if h-15 <= y <= h-14: return 'black_concrete'
    if y >= h-2: return 'packed_mud'
    return LG if (y-5) % 4 in (1, 2) else 'packed_mud'
def brick(y, t, h, d):                        # 赤れんが色の壁、小さな窓、緑の屋根まわり
    if y >= h-4: return 'waxed_oxidized_cut_copper'
    if y <= 5: return 'light_gray_concrete' if t % 5 == 0 else GG
    return GG if (y-6) % 4 in (1, 2) and t % 4 in (1, 2) else 'bricks'
def brown(y, t, h, d):                        # 茶色の壁に四角い窓
    if y <= 4: return 'polished_deepslate' if t % 6 == 0 else GG
    return GG if (y-5) % 4 in (1, 2) and t % 4 in (1, 2) and y < h-2 else 'light_gray_terracotta'
def bus(y, t, h, s, p):                       # 先の丸い白い建物。上に縦長の細い窓が並ぶ。通り側は銀色の細かい格子の壁
    x, z = p; Q = 'smooth_quartz'; nose = x <= 4434 and z >= 588
    if y <= 5: return Q if t % 7 == 0 else GG if y < 5 else 'gray_concrete'
    if y <= 11: return 'light_gray_concrete' if y in (6, 11) else Q                       # 1階の上をめぐる帯
    if nose and 596 <= z <= 605 and 12 <= y <= 14: return 'black_concrete'           # バスの通る坂の口
    if s == 'w' and not nose:
        if z < 534: return 'prismarine' if z == 533 else 'gray_concrete' if y % 4 == 0 or z % 3 == 0 else GG              # 外の階段
        if z <= 586 and y < h-5: return 'gray_concrete' if y == 12 else 'light_gray_concrete' if t % 2 or y % 9 == 0 else 'smooth_stone'
        return Q
    if s == 's' and x >= 4487 and y < h-8: return 'light_gray_concrete' if t % 4 == 0 or y % 4 == 0 else GG               # 東の端のガラス
    if s == 's' and 4438 <= x <= 4446 and y <= 34: return 'blue_concrete' if x == 4438 or y == 34 else GG if t % 2 else 'light_gray_concrete'
    if s == 's' and 4450 <= x <= 4480 and 13 <= y <= 15: return 'gray_concrete' if t % 2 else 'light_gray_concrete'
    if h-19 <= y <= h-4 and t % 4 == 0: return 'red_terracotta' if y == h-4 else Q if (h-4-y) % 5 == 0 else GG
    if s == 'e' and t % 6 == 2 and y % 5 == 2 and y < h-20: return GG
    return Q
def glass(y, t, h, s, p):                     # KITTE博多: 淡い青緑のガラス面に白い縦の線。角は塔のように分かれる。東は灰色の市松
    x, z = p
    if y <= 5: return 'light_gray_concrete' if t % 8 == 0 else LG
    if y <= 13: return 'gray_concrete' if y == 6 else 'moss_block' if y == 7 else 'light_gray_concrete' if y == 13 or t % 8 == 0 else GG
    if y >= h-1: return 'white_concrete'
    if s == 'e': return 'light_gray_concrete' if y % 6 == 0 else 'smooth_stone' if (t//3+y//6) % 2 else 'andesite'
    if s in 'ns' and x == 4412 or s == 'w' and z == 855: return 'white_concrete'
    if s == 'n' and x > 4412 and y >= h-17 and (y-h) % 5 in (0, 1): return 'white_stained_glass' if (y-h) % 5 else 'light_gray_concrete'         # 上の3つの階は横の帯
    return 'light_gray_concrete' if (y-13) % 6 == 0 else WG if t % 3 == 0 else LB
def silver(y, t, h, d):                       # 銀色の細かい格子
    if y <= 5: return 'light_gray_concrete' if t % 6 == 0 else LG
    return 'light_gray_concrete' if t % 2 == 0 or (y-6) % 4 == 0 or y >= h-1 else GG
def pink(y, t, h, d):                         # 薄い桃色の壁に横長の窓。低い階は黒いガラス
    if y <= 13: return 'black_concrete' if y in (5, 13) else 'black_stained_glass' if t % 4 else GG
    return LB if (y-14) % 4 in (1, 2) and t % 10 and y < h-2 else 'white_terracotta'
def cream(y, t, h, d):                        # 明るい壁に四角い窓。低い階は灰色の格子
    if y <= 4: return 'gray_concrete' if t % 6 == 0 else GG
    if y <= 17: return 'light_gray_concrete' if t % 6 == 0 or y in (5, 17) else 'polished_andesite' if (y+t) % 3 else 'gray_concrete'
    return GG if (y-18) % 4 in (1, 2) and t % 4 == 1 and y < h-2 else 'smooth_quartz'
def dark_glass(y, t, h, d):                   # 暗いガラスに、明るい縦長の板が散る。上の階は淡いガラス、段々の緑
    if y >= h-7: return 'white_concrete' if t % 6 == 0 or y == h else LG
    if y > 14 and (y//4*4+t) % 34 < 3 and y % 4 == 0 and d in 'nw': return 'azalea_leaves[persistent=true]'
    if y <= 4: return 'black_concrete' if t % 7 == 0 else GG
    if y % 4 == 0: return 'gray_concrete'
    return ('white_concrete', LB, GG, LB, GG)[(t*7+y//4*3) % 5]
def pale(y, t, h, d):                         # 白っぽい壁に小さな窓。低い階はガラス張り
    if y <= 12: return 'light_gray_concrete' if t % 6 == 0 or y % 4 == 0 else LB
    return GG if (y-13) % 4 in (1, 2) and t % 5 == 2 and y < h-2 else 'white_concrete'
def navy(y, t, h, d): return 'gray_concrete' if y <= 1 else 'light_gray_concrete' if y % 4 == 0 else 'black_stained_glass' if t % 5 else 'gray_concrete'
def charcoal(y, t, h, d): return 'gray_concrete' if y % 4 == 0 or t % 3 == 0 or y >= h-1 else GG
def small(y, t, h, d): return GG if y > 4 and y % 4 in (1, 2) and t % 4 == 1 and y < h-1 else 'white_concrete' if y > 4 or t % 5 == 0 else LG
def sand(y, t, h, d): return GG if y > 4 and y % 4 in (1, 2) and t % 5 in (1, 2) and d in 'ew' and y < h-1 else 'smooth_sandstone' if y > 4 or t % 5 == 0 else LG
def tower(y, t, h, d): return GG if y > 4 and y % 4 == 2 and t % 4 == 1 and d in 'ns' or y <= 4 and t % 5 else 'polished_deepslate'
def green(y, t, h, d):                        # 白い枠と、緑の壁、茶色の窓
    if y <= 13: return 'dark_prismarine' if y % 5 == 0 else 'light_gray_concrete' if t % 5 == 0 else GG
    if y >= h-3: return 'white_concrete'
    return 'white_concrete' if t % 14 < 4 else GG if y % 4 in (1, 2) else 'dark_prismarine' if t % 14 in (4, 13) else 'light_gray_terracotta'
WALLS = {'7515afd3': bronze, '64c28f1e': bronze, 'da401c9a': brick, 'f8ecbf5e': brown, '7b532f7a': bus, '96db5ba4': glass, '7862419d': silver, 'cdea4736': charcoal, '71c554ee': green,
         'a44785b0': pink, 'a52a1494': dark_glass, 'c3622f0a': cream, 'e273e261': cream, '784f7f5e': cream, '2e3947fe': pale,
         '8772fb9a': navy, 'e42c2e9b': charcoal, '015969d6': small, '9ef3282a': sand, 'bf01953b': tower}

def walls(V, by):
    """駅や広場で先に置いたブロックには重ねない"""
    n = 0
    for i, f in WALLS.items():
        b = by[i]; cs, h = b['cells'], b['h']
        for x, z in cs:
            out = [(a, c) for a, c in NB4 if (x+a, z+c) not in cs]
            if not out: continue
            d = {(1, 0): 'e', (-1, 0): 'w', (0, 1): 's', (0, -1): 'n'}[out[0]]; t = z if d in 'ew' else x; p = ()
            if f in (bus, glass):                                              # 斜めの辺は階段状なので、面の向きを場所で決める
                d = ('s' if (0, 1) in out else 'e' if (1, 0) in out else 'w') if f is bus else 'n' if (0, -1) in out and z < 856 else d; t = x if d in 'ns' else z; p = ((x, z),)
            for y in range(1, h+1):
                if (x, y, z) not in V: V[x, y, z] = f(y, t, h, d, *p); n += 1
    # KITTE博多の、2階と3階の下の張り出し。北と西の面だけ
    k = by['96db5ba4']['cells']; other = {c for b in by.values() for c in b['cells']}
    for x, z in {(x-a, z-c) for x, z in k for a in range(4) for c in range(4)}-other:
        if x > 4478 or z > 893: continue
        near = min(max(a, c) for a in range(4) for c in range(4) if (x+a, z+c) in k)
        for y, w in ((6, 3), (7, 3), (13, 2)):
            if near <= w and (x, y, z) not in V: V[x, y, z] = ('moss_block' if near == 3 else 'light_gray_concrete') if y == 7 else 'light_gray_concrete' if (x+z) % 2 or y == 13 else 'gray_concrete'
    # 筑紫口の南のビルの、屋上の丸い部屋。データにはないので、位置と大きさは写真からの推定
    cx, cz, h = 4681, 779, by['a44785b0']['h']
    for a in range(-7, 8):
        for c in range(-7, 8):
            r = (a*a+c*c)**.5
            if r > 7.4: continue
            assert (cx+a, cz+c) in by['a44785b0']['cells']
            for y in range(h, h+6):
                if y == h+5 or y == h: V[cx+a, y, cz+c] = 'light_gray_concrete'
                elif r > 6.4: V[cx+a, y, cz+c] = GG if y > h+1 else 'white_terracotta'
    return n
