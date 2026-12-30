"""赤煉瓦文化館の周りの街並み(2026年の姿)。輪郭と高さはPLATEAU、天神ブリッククロスは公表の階数と高さ、空中写真の敷地から。
写真で外観を確かめたのは、南隣の白いビル、西鉄イン福岡、毎日福岡会館、天神ブリッククロス、参道の西の駐車場と白いビル、
交差点の北西の黒いビルとその北の川ぞい、福岡中央郵便局、橋の北東の高い集合住宅。
ほかのビルは、用途と高さから選んだ色と窓の型で、実物の色ではない(推定)。店の名前、ロゴ、看板は作らない。"""
import json, math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, edge
from fukuoka.paths import D
from fukuoka.source.analyze import W, conv
from fukuoka.streets.common import area
CENTER, REACH = (2818, 384), 260              # 文化館と、整える範囲
SKIP = ('bldg_f375a460', 'bldg_63fd62e1')     # 文化館と便所
GLASS, LAMP, ROOF = 'gray_stained_glass', 'ochre_froglight', 'smooth_stone'
# 型: 壁, 帯や枠, 窓, 並べ方, 柱の間隔。grid=窓が格子 ribbon=横長の窓の帯 balcony=手すりの並ぶ集合住宅 blank=窓のない壁 deck=立体駐車場 frame=枠とガラス
STYLE = dict(
    hotel=('smooth_quartz', 'light_gray_concrete', GLASS, 'saw', 12), dark=('gray_concrete', 'polished_deepslate', 'light_blue_stained_glass', 'tile', 5), river=('light_gray_concrete', 'gray_concrete', 'light_gray_stained_glass', 'frame', 4), post=('smooth_quartz', 'white_concrete', GLASS, 'grid', 4), sand=('smooth_sandstone', 'white_concrete', GLASS, 'balcony', 7), kaikan=('smooth_quartz', 'light_gray_concrete', GLASS, 'ribbon', 9), white=('white_concrete', 'smooth_quartz', GLASS, 'blank', 5), parking=('smooth_quartz', 'light_gray_concrete', 'gray_concrete', 'deck', 8),
    small=('white_concrete', 'light_gray_concrete', GLASS, 'grid', 5), brick=('brown_terracotta', 'gray_concrete', 'light_blue_stained_glass', 'frame', 6))
OFFICE = (('light_gray_concrete', 'smooth_stone', GLASS, 'ribbon', 8), ('white_concrete', 'light_gray_concrete', GLASS, 'grid', 4), ('smooth_quartz', 'white_terracotta', GLASS, 'ribbon', 6), ('polished_andesite', 'andesite', GLASS, 'grid', 4), ('white_terracotta', 'smooth_quartz', GLASS, 'grid', 3), ('gray_concrete', 'light_gray_concrete', 'light_gray_stained_glass', 'frame', 5))
HOME = (('white_terracotta', 'white_concrete', GLASS, 'balcony', 6), ('smooth_quartz', 'light_gray_concrete', GLASS, 'balcony', 5), ('light_gray_terracotta', 'white_concrete', GLASS, 'balcony', 6), ('terracotta', 'smooth_quartz', GLASS, 'balcony', 7), ('white_concrete', 'light_gray_concrete', GLASS, 'balcony', 5))
KNOWN = {'bldg_3c770d1b': 'hotel', 'bldg_8ac09921': 'kaikan', 'bldg_0b02eb6e': 'white', 'bldg_11bbb01c': 'parking', 'bldg_19e33f4d': 'small', 'bldg_d0d42fe4': 'dark', 'bldg_a1de6094': 'river', 'bldg_ea4de5c0': 'post', 'bldg_1b353c75': 'sand'}
# 天神ブリッククロス。北棟18階86m、南棟13階67m。敷地の形は道路の縁と空中写真から
BC_NORTH, BC_SOUTH = ((2703, 440), (2748, 415), (2755, 446), (2710, 459)), ((2747, 474), (2765, 468), (2776, 509), (2753, 515))
NORTH, SOUTH = area(BC_NORTH), area(BC_SOUTH)

# 作り込みの地図の記録。KNOWN に足した建物は「写真に合わせた」、ほかに整えた建物は「写真が足りない」になる
STATUS = [dict(name='天神ブリッククロス', level='photo', shape=BC_NORTH, move=(-108, -40)), dict(name='天神ブリッククロス南棟', level='photo', shape=BC_SOUTH, label=False),
          dict(name='赤煉瓦の周りの写真を見たビル', level='photo', ids=tuple(i[5:] for i in KNOWN), label=False), dict(name='赤煉瓦の周りのそのほかのビル', level='guess', ids=lambda B: [b['id'][5:13] for b, kind in targets(B) if not kind], key=(CENTER, REACH, SKIP), label=False)]

def axis(p):
    """いちばん長い辺の向き"""
    a, b = max(zip(p, p[1:]+p[:1]), key=lambda e: math.dist(*e)); return math.atan2(b[1]-a[1], b[0]-a[0])
def faces(cells, t):
    """{外周のマス: (面, 面にそった位置)}。斜めの建物でも、窓が面にそって並ぶようにする"""
    c, s = math.cos(t), math.sin(t); R = {p: (p[0]*c+p[1]*s, p[1]*c-p[0]*s) for p in cells}; o = {}
    for p in edge(cells):
        n = [sum(d[i] for d in NB4 if (p[0]+d[0], p[1]+d[1]) not in cells) for i in (0, 1)]; a, b = n[0]*c+n[1]*s, n[1]*c-n[0]*s
        o[p] = ('a', round(R[p][1])) if abs(a) > abs(b) else ('b', round(R[p][0]))
    return o
def pattern(st, k, j, top, t, y):
    """k=階 j=その階の下からの高さ top=階の高さ t=面にそった位置。置くブロック"""
    wall, band, glass, how, pitch = st; m = t % pitch
    if how == 'grid': return glass if j >= 1 and j <= max(1, top-2) and m < max(1, pitch-1-(pitch > 3)) else wall
    if how == 'saw': return wall if m == 0 or k in (1, 2) and j != 1 else band if j == 0 else glass if j == 2 and t % 2 or k in (1, 2) else wall      # ホテル。横すじと、ひと部屋ずつの窓。2階と3階は窓の帯
    if how == 'tile': return wall if m == 0 or j == 0 else glass if t % 20 < 11 and m != 0 else GLASS if j == 2 else band      # 黒いタイル。真ん中は青いガラス
    if how == 'ribbon': return wall if j < 1+(top > 3) else band if m == 0 else glass
    if how == 'balcony': return band if j == 0 else wall if m == 0 else 'light_gray_stained_glass' if j == 1 else glass if m % 3 else wall
    if how == 'blank': return band if y % 5 == 0 or m == 0 else wall
    if how == 'deck': return wall if j < 2 else band if m == 0 else glass
    return wall if j == 0 or m == 0 else band if m == pitch//2 else glass            # frame

def skin(cells, h, fl, st, t, rnd, shop=True):
    """壁、窓、階ごとの床、ところどころの灯り、屋上"""
    F = faces(cells, t); cut = [round(i*h/fl) for i in range(fl+1)]; inner = cells-set(F); ring = {c for c in inner if any((c[0]+a, c[1]+b) in F for a, b in NB4)}
    lit = {(*r, k) for r in sorted({(f, q//st[4]) for f, q in F.values()}) for k in range(fl) if rnd.random() < .22}      # 夜に灯りのつく部屋
    for (x, z), (f, q) in F.items():
        for k in range(fl):
            for y in range(cut[k]+1, cut[k+1]+1):
                j = y-cut[k]-1; b = pattern(st, k, j, cut[k+1]-cut[k], q, y)
                if k == 0 and shop and st[3] not in ('blank', 'deck'): b = st[0] if q % st[4] == 0 or y == cut[1] else GLASS
                V[x, y, z] = b
        V[x, h, z] = V[x, h+1, z] = st[0]                          # 屋上の立ち上がり
    for x, z in ring:                                               # 窓の奥。空っぽに見えないように、床と奥の壁を置く
        near = next(F[x+a, z+b] for a, b in NB4 if (x+a, z+b) in F)
        for k in range(fl):
            on = (near[0], near[1]//st[4], k) in lit and st[3] != 'deck'
            for y in range(cut[k]+1, cut[k+1]+1): V[x, y, z] = 'smooth_stone' if y == cut[k+1] else LAMP if on and near[1] % 2 else 'white_concrete' if on else 'gray_concrete'
    for x, z in inner: V[x, h, z] = ROOF
def rooftop(cells, h, rnd, st):
    """塔屋と、空調の箱や水槽。端から離して置く"""
    core = cells
    for _ in range(3): core = core-edge(core)
    if len(core) < 12: return
    c = rnd.choice(sorted(core)); w, d = (6, 5) if len(core) > 150 else (4, 3)
    box = {(c[0]+a, c[1]+b) for a in range(w) for b in range(d)} & core
    for x, z in box:
        for y in range(h+1, h+4): V[x, y, z] = st[0] if y < h+3 else ROOF
    free = core-{(x+a, z+b) for x, z in box for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for i in range(min(14, len(core)//25)):
        x, z = rnd.choice(sorted(core)); u = {(x+a, z+b) for a in range(2) for b in range(2+i % 2)}
        if u <= free:
            for p in u: V[p[0], h+1, p[1]] = 'light_gray_concrete' if i % 3 else 'white_concrete'
            free -= {(p[0]+a, p[1]+b) for p in u for a in (-1, 0, 1) for b in (-1, 0, 1)}

def setback(cells, h):
    """南隣のビル。道路側(東)の上の階が、斜めに切れている。屋上に白い塔屋"""
    e = {}
    for x, z in cells: e[z] = max(x, e.get(z, 0))
    for x, z in cells:
        d = e[z]-x
        if d < 8:
            top = h-8+d
            for y in range(top+1, h+2): V[x, y, z] = 'air'
            V[x, top, z] = 'white_concrete' if d % 3 else 'smooth_quartz'
        if d == 0:                                                  # 道路側は、階ごとに横長の窓と手すり
            for y in range(5, h-8):
                if y % 4 in (2, 3): V[x, y, z] = GLASS if (z+y//4) % 5 else 'white_concrete'
    x0 = min(x for x, z in cells); core = {c for c in cells if 1 < c[0]-x0 < 7} & (cells-edge(cells))
    for x, z in core:
        for y in range(h+1, h+7): V[x, y, z] = 'white_concrete'
def brick_cross(g, rnd):
    """足元の2階ぶんは吹き放ちで、れんが調の柱が並ぶ。上はこげ茶の格子とガラス"""
    out = []
    for S, h, fl in ((NORTH, 86, 18), (SOUTH, 67, 13)):
        road = lambda x, z: g[z*W+x] in (C.ROAD, C.BRIDGE)
        S = {(x, z) for x, z in S if not any(road(x+a, z+b) for a in range(-2, 3) for b in range(-2, 3))}      # 道路の縁から2m下げる
        t = math.atan2(-25, 45) if h == 86 else math.atan2(41, 11); st = STYLE['brick']; skin(S, h, fl, st, t, rnd, False); F = faces(S, t); e = S-set(F); back = e
        for _ in range(3): back = back-edge(back)
        for x, z in S:
            for y in range(1, 10): V[x, y, z] = 'air'
            V[x, 10, z] = 'dark_oak_planks' if (x+z) % 5 else LAMP; V[x, 0, z] = 'polished_andesite' if (x+2*z) % 6 else 'granite'
        for (x, z), (f, q) in F.items():
            if q % 6 == 0:
                for y in range(1, 10): V[x, y, z] = 'bricks'
        for x, z in edge(back):
            for y in range(1, 10): V[x, y, z] = 'bricks' if (x+z) % 7 == 0 else 'moss_block' if y in (4, 5, 7, 8) and (x*3+z) % 11 < 5 else 'light_gray_stained_glass'
        rooftop(S, h, rnd, st); out.append(len(S))
    return out

def targets(B):
    """整える建物と、写真を見て決めた型の名前(写真がなければNone)。作り込みの地図(render/progress.py)でも使う"""
    for b in B:
        S = b['cells']; m = sum(x for x, z in S)/len(S), sum(z for x, z in S)/len(S); i = b['id'][:13]
        if math.dist(m, CENTER) > REACH or i in SKIP or len(S) < 40 or b['h'] < 7 or not all(0 <= x < W for x, z in S): continue
        yield b, KNOWN.get(i)
def town(B, g):
    foot = {b['id']: conv(b['foot'][0])[0] for b in json.load(open(f'{D}/bldg.json')) if b['foot']}; n = {}; rnd = random.Random(1984)
    for b, kind in targets(B):
        S = b['cells']; r = random.Random(b['id']); st = STYLE[kind] if kind else r.choice(HOME if str(b['u']) in ('411', '412', '413', '414', '415') else OFFICE); fl = b['fl'] if 3 <= b['h']/b['fl'] <= 5.5 else max(1, round(b['h']/3.6)); fl = min(fl, max(1, b['h']//3))
        skin(S, b['h'], fl, st, axis([tuple(p) for p in foot[b['id']]]), r); n[kind or st[3]] = n.get(kind or st[3], 0)+1
        if kind == 'white': setback(S, b['h'])
        elif kind == 'hotel':                                      # 屋上の、南北に長い白い塔屋
            core = S
            for _ in range(7): core = core-edge(core)
            for x, z in core:
                for y in range(b['h']+1, b['h']+5): V[x, y, z] = 'white_concrete'
        else: rooftop(S, b['h'], r, st)
    print('赤煉瓦の周り', n, 'ブリッククロス', brick_cross(g, rnd), 'ブロック', len(V))
    return dict(town=(2840, 34, 352, 30, 22))
