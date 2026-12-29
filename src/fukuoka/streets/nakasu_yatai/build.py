"""中洲の屋台街。春吉橋の南から清流公園まで、那珂川の中洲側の岸に屋台を並べる。
敷地と岸の線はPLATEAU、護岸の張り出しと広場の舗装は国土地理院の空中写真、軒数と並び方は福岡市の屋台MAP(2026年7月)、見た目は夜の写真を見て決めた。写真そのものは入れていない。
屋台は道路に背を向け、川との間を人が通る。屋台の本体は市の規則(間口3m、奥行2.5m以内)に合わせて3×3マス。
1軒ごとの品書きと色、囲いのある屋台、木と街灯の位置は推定。実在の店の名前は使わない。"""
import json, math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, NBT, V
from fukuoka.source.analyze import W
from fukuoka.streets.nakasu_yatai import hotels
BOX = (3376, 672, 3520, 812)                   # この部品が受け持つ範囲
FIRST, LAST = 3394, 3467                       # 橋の側と公園の側の屋台の、西の角のX
SLOT = [*range(12), *(i+.8 for i in range(12, 18))]      # 18軒。12軒目と13軒目の間だけ広い
MENU = ('ラーメン', 'ぎょうざ', 'おでん', '焼きとり', '天ぷら', 'ホルモン', '焼きラーメン', '明太玉子焼き', '牛すじ')
BOARD = (('pearlescent_froglight', 'red'), ('red_concrete', 'white'), ('ochre_froglight', 'black'), ('pearlescent_froglight', 'black'), ('red_concrete', 'yellow'))      # 屋根の看板の色と文字の色
ROOF = ('black', 'gray', 'black', 'blue')      # 屋根にかけたシート
SIDE = {(0, -1): 'north', (0, 1): 'south', (-1, 0): 'west', (1, 0): 'east'}

def joined(c, cells, b):
    """となりとつながった柵や板ガラス"""
    s = ','.join(f'{n}=true' for d, n in SIDE.items() if (c[0]+d[0], c[1]+d[1]) in cells); return f'{b}[{s}]' if s else b
def board(x, y, z, face, text, color):
    """光る文字の看板"""
    V[x, y, z] = f'oak_wall_sign[facing={face}]'
    NBT[x, y, z] = '{front_text:{messages:'+json.dumps(['', text, '', ''], ensure_ascii=False)+f',color:"{color}",has_glowing_text:1b}}}}'
def stall(x, z, n):
    """屋台1軒。(x, z)は道路側の西の角。奥から、調理台、店の人の場所、カウンター、席。正面は南(川側)で、西の横にも席がある"""
    closed = n % 3 == 1; tarp = ROOF[n % len(ROOF)]; box, ink = BOARD[n % len(BOARD)]; menu = MENU[n % len(MENU)]
    # 調理台とカウンター
    for i, b in enumerate(('barrel[facing=up]', 'smoker[facing=south,lit=true]', 'water_cauldron[level=3]')): V[x+i, 1, z] = b
    V[x+2, 1, z+1] = 'barrel[facing=up]'
    for c in ((x, z+1), (x, z+2), (x+1, z+2), (x+2, z+2)): V[c[0], 1, c[1]] = 'stripped_spruce_wood[axis=x]'
    V[x, 2, z+1] = 'flower_pot'; V[x+1, 2, z+2] = f'candle[candles={n % 3+2},lit=true]'
    # 柱、奥の板、東の横のシート
    for y in (2, 3):
        for c in ((x, z), (x+2, z), (x+2, z+2)): V[c[0], y, c[1]] = 'spruce_fence'
        V[x+1, y, z] = 'spruce_planks'
    for y in (1, 2, 3):
        for j in (0, 1): V[x+3, y, z+j] = joined((0, j), {(0, -1), (0, 0), (0, 1), (0, 2)}, 'white_stained_glass_pane')
    # 席。背もたれのあるいす
    seats = [((x+i, z+3), 'south') for i in range(3)]+[((x-1, z+j), 'west') for j in (1, 2)]
    # 屋根。ふちに赤い布、上に暗いシート、真ん中が高い
    deep = 5 if closed else 4
    for i in range(-1, 4):
        for j in range(-1, deep): V[x+i, 4, z+j] = f'{tarp}_wool' if 0 <= i < 3 and 0 <= j < 3 else 'red_wool_slab[type=bottom]'
    for i in range(3):
        for j in range(3): V[x+i, 5, z+j] = f'{tarp}_wool_slab[type=bottom]'
    # 明かりと提灯
    V[x+1, 3, z+1] = 'lantern[hanging=true]'
    V[x-1, 3, z+deep-1] = 'shroomlight'; V[x+3, 3, z+deep-1] = 'shroomlight' if closed else 'lantern[hanging=true]'; V[x+1, 3, z+3] = 'lantern[hanging=true]'
    V[x-1, 3, z] = 'lantern[hanging=true]'
    if closed:                                  # ビニールで囲った屋台。真ん中が入口
        s = {(x-1, z+j) for j in range(4)} | {(x+i, z+4) for i in (0, 2)}
        around = s | {(x-1, z+4), (x+3, z+4), (x+1, z+4)}
        for c in s:
            for y in (1, 2, 3): V[c[0], y, c[1]] = joined(c, around-({(x+1, z+4)} if y < 3 else set()), 'white_stained_glass_pane')
        V[x+1, 3, z+4] = joined((x+1, z+4), around, 'white_stained_glass_pane')
        for y in (1, 2): V[x-1, y, z+4] = V[x+3, y, z+4] = 'spruce_fence'
        seats = seats[:1]+seats[2:3]            # 入口の前は空ける
    for c, f in seats: V.setdefault((c[0], 1, c[1]), f'dark_oak_stairs[facing={f}]')
    # 屋根の上の光る看板
    for i in range(3): V[x+i, 6, z+2] = box
    V[x, 5, z+2] = V[x+2, 5, z+2] = 'spruce_fence'; del V[x+1, 5, z+2]
    board(x+1, 6, z+3, 'south', menu, ink); board(x-1, 6, z+2, 'west', menu, ink)
    return [c for c, _ in seats]
def street_lamp(x, z):
    """緑がかった柱の、丸い2灯の街灯"""
    for y in range(1, 7): V[x, y, z] = 'polished_deepslate_wall'
    for a in (-1, 0, 1): V[x+a, 7, z] = 'dark_prismarine_slab[type=bottom]' if a else 'dark_prismarine'
    for a in (-1, 1): V[x+a, 8, z] = 'sea_lantern'
def river_tree(x, z, rnd):
    """岸の木。幹が川の方へかたむき、枝は人と屋台の屋根より上にだけ広がる"""
    h = 7+rnd.randrange(2); px, pz = x, z; trunk = []
    for y in range(1, h+1):
        if y in (4, 6): px -= 1
        if y in (5, 7): pz += 1
        trunk.append((px, y, pz))
        if y in (4, 5, 6, 7): trunk.append((px, y-1, pz))
    for a in range(-4, 5):
        for b in range(-4, 5):
            for c in range(-2, 4):
                r = math.sqrt(a*a+b*b+(c*1.5)**2)
                if r <= 3.3+rnd.random()*.9: V.setdefault((px+a, h+1+c, pz+b), 'oak_leaves[persistent=true]')
    for p in trunk: V[p] = 'oak_log'

def yatai(B, g):
    x0, z0, x1, z1 = BOX; at = lambda c: g[c[1]*W+c[0]]; box = lambda c: x0 <= c[0] < x1 and z0 <= c[1] < z1
    built = {c for b in B for c in b['cells'] if box(c)}
    river = set(); q = [(3400, 740)]
    while q:                                    # 那珂川の水面
        c = q.pop()
        if c in river or not box(c) or at(c) != C.WATER: continue
        river.add(c); q += [(c[0]+a, c[1]+b) for a, b in NB4]
    land = {(x, z) for x in range(x0, x1) for z in range(z0, z1)}-river-built
    road = {c for c in land if at(c) in (C.ROAD, C.BRIDGE)}
    near = lambda c, s, r: any((c[0]+a, c[1]+b) in s for a in range(-r, r+1) for b in range(-r, r+1))
    strip = set(); q = [(3420, 706)]
    while q:                                    # 川と道路にはさまれた細い敷地
        c = q.pop()
        if c in strip or not box(c) or c not in land or at(c) != C.LOT: continue
        strip.add(c); q += [(c[0]+a, c[1]+b) for a, b in NB4]
    strip = {c for c in strip if c[1] >= 679 and c[0] >= 3377}
    bankside = {c for c in river if near(c, land, 1)}
    plaza = {c for c in land if at(c) == C.PARK and near(c, bankside, 22)}
    walk = strip | {c for c in plaza if near(c, river, 4)}; plaza -= walk
    # --- れんがの歩道、広場の舗装、道路側の縁石、川へ張り出した護岸と柵
    for x, z in walk: V[x, 0, z] = 'bricks'
    for x, z in plaza: V[x, 0, z] = 'polished_granite' if x % 9 == 0 or z % 9 == 0 else 'granite'
    for c in strip:
        if any((c[0]+a, c[1]+b) in road for a, b in NB4): V[c[0], 0, c[1]] = 'smooth_stone'
    bank = {c for c in river if near(c, walk, 1)}
    for x, z in bank:
        for y in range(-3, 1): V[x, y, z] = 'stone_bricks'
    for c in bank: V[c[0], 1, c[1]] = joined(c, bank, 'dark_oak_fence')
    # --- 岸の木と街灯を交互に立てる
    rnd = random.Random(7); along = lambda c: c[0]*.76+c[1]*.65; last = None; k = planted = lit = 0
    for c in sorted(bank, key=lambda c: (along(c), c)):
        if last is not None and along(c)-last < 9: continue
        last = along(c); k += 1
        if k % 2: street_lamp(*c); lit += 1
        else: river_tree(*c, rnd); planted += 1
    for x, z in sorted(plaza):                  # 広場の街灯。舗装の目地の交わる所
        if x % 18 == 0 and z % 18 == 0 and all((x+a, z+b) in plaza for a in range(-2, 3) for b in range(-2, 3)): street_lamp(x, z); lit += 1
    # --- 屋台
    top = lambda x: min(z for a, z in strip if a == x); at_ = []
    for n, s in enumerate(SLOT):
        x = round(FIRST+(LAST-FIRST)*s/SLOT[-1]); z = max(top(a) for a in range(x-1, x+4))+1; at_.append((x, z))
        for p in [p for p in V if x-1 <= p[0] <= x+3 and z-1 <= p[2] <= z+4 and 1 <= p[1] <= 7 and V[p].startswith('oak_leaves')]: del V[p]
    for n, (x, z) in enumerate(at_): stall(x, z, n)
    # --- 屋台の裏の荷物と、すき間の電柱
    for n, (x, z) in enumerate(at_):
        if n % 2: V.setdefault((x+1, 1, z-1), 'barrel[facing=up]')
        if n % 4 == 0: V.setdefault((x, 1, z-1), 'composter')
    x, z = at_[11][0]+5, at_[11][1]+5
    for y in range(1, 11): V[x, y, z] = 'andesite_wall'
    for a in (-1, 1): V[x+a, 10, z] = V[x+a, 8, z] = 'dark_oak_fence[east=true,west=true]'
    for p in [p for p in V if box((p[0], p[2])) and p[1] > 0 and (p[0], p[2]) in built]: del V[p]
    print('屋台', len(at_), '歩道', len(walk), '広場', len(plaza), '護岸', len(bank), '木', planted, '街灯', lit, hotels.hotels(B, g))
    return dict(yatai=(3350, 1, 684, -66, 0), yatai_path=(3392, 1, 694, -50, -4), yatai_plaza=(3496, 1, 770, 130, 0))
