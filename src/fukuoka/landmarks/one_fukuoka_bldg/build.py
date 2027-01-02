"""ワンビル(ONE FUKUOKA BLDG.、2025年4月開業)の外側。PLATEAU(2024年度)では建設中で、完成後の形がない。
高さ約97m、幅約100m、奥行約70m、階の用途は公表値。壁の割り付けは写真から決めた。
完成後の空中写真はまだないので、向きと位置は推定。国土地理院の空中写真の工事の囲いから敷地の4辺を読み、公表の大きさが四方に同じ余裕(約5m)で収まる所に置いた。
高さの区切り、東と南の低層部、屋上は推定。地下2階から7階の中は interior.py、8階より上の中は作らない。店の名前、ロゴは作らない。木は trees.py。"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col, edge
from fukuoka.landmarks.one_fukuoka_bldg import interior
from fukuoka.landmarks.one_fukuoka_bldg.trees import ART, pixel_tree, street_tree
from fukuoka.source.analyze import W
STATUS = [dict(name='ワンビル', level='partial', ids=('d0925b64',), shape=((2580.4, 593.4), (2642.8, 575.2), (2669.7, 667.4), (2607.3, 685.6)))]      # 作り込みの地図(render/progress.py)の記録
SEED = (2620, 655)                            # 敷地の中の1点
O, DIR = (2580.4, 593.4), (7, 24)             # 北西の角と、西の壁が延びる向き(南へ)
LEN, WID, BAY, OUT = 96, 65, 8, 3             # 塔の南北と東西、柱の間隔、低層部の張り出し
TOP, CROWN, TOWER, SOFFIT = 97, 86, 43, 24    # 屋上、18階の床、8階の床、北西の入口の軒裏
FLOORS = (43, 52, 60, 69, 77, 86)             # 8〜17階。写真では2階ぶんで1つの枠
FR, MU, GL, DG = 'gray_concrete', 'polished_deepslate', 'light_blue_stained_glass', 'gray_stained_glass'
WOOD, EDGE = 'stripped_acacia_wood', 'light_gray_concrete'
GATE = BAY*6, BAY*7                             # 西の正面入口。公式のフロアマップの位置(北の端から約45〜58m)に、柱の間を合わせた
NOOK, WHITE = 9, 'white_concrete'               # 南西の角で張り出しをやめる幅(ピクセル・ツリーの場所)
LAMP, LEAF = 'ochre_froglight', 'azalea_leaves[persistent=true]'
_n = math.hypot(*DIR); DX, DZ = DIR[0]/_n, DIR[1]/_n

def uv(c):
    """北西の角から測った、南へu、東へv"""
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DX+b*DZ, a*DZ-b*DX
def side(c, m=0):
    """いちばん近い面と、その面の左端からの距離。mは面を外へずらす量"""
    u, v = uv(c); d = {'W': v+m, 'N': u+m, 'E': WID+m-v, 'S': LEN+m-u}; s = min(d, key=d.get)
    return s, u if s in 'WE' else v
def plot(g):
    q, S = [SEED], {SEED}
    while q:
        x, z = q.pop()
        for a, b in NB4:
            n = (x+a, z+b)
            if n not in S and g[n[1]*W+n[0]] not in (C.ROAD, C.BRIDGE): S.add(n); q.append(n)
        assert len(S) < 10000
    return S
def ring(cells, n):
    """外から数えてn列ぶんを、1列ずつ"""
    out = []
    for _ in range(n): e = edge(cells); out.append(e); cells = cells-e
    return out, cells
post = lambda t: round(t) % BAY == 0
pane = lambda t: MU if round(t) % BAY in (3, 5) else GL

def tower(T, corner):
    """8〜19階と、その下の北西の角"""
    (e0, e1, e2, e3, e4, e5), core = ring(T, 6); low = lambda c: SOFFIT if c in corner else 1
    for c in e0 | e1:
        s, t = side(c); n = round(t); k = n//BAY; last = n >= (LEN if s in 'WE' else WID)-4; first = low(c)
        for y in range(first, CROWN+1):
            beam = y in FLOORS or y in (8, 16, 24, 33); half = any(y == (a+b)//2 for a, b in zip(FLOORS, FLOORS[1:]))
            if s == 'E' and y > TOWER:                              # 東は木目の縦の板
                b = (WOOD if n % 4 == 0 else 'air') if c in e0 else MU if y in FLOORS or half else DG if n % 4 == 0 else GL
            elif s == 'N' and last and y > TOWER: b = WOOD if n >= WID-2 else MU       # 北東の角は無地の壁と木目の帯
            elif c in e0: b = FR if post(t) or beam else 'air'      # 枠を1m外に出して、溝を深く見せる
            elif beam or half: b = MU
            elif y > TOWER and k in ((3, 8) if s != 'N' else (4,)): b = MU if y % 2 else 'black_concrete'   # 換気の羽根板
            else: b = pane(t)
            V[c[0], y, c[1]] = b
    corners = [min(T, key=lambda c: math.dist(uv(c), p)) for p in ((0, 0), (0, WID), (LEN, 0), (LEN, WID))]
    for c in corners:
        for x, z in {(c[0]+a, c[1]+b) for a in (-1, 0, 1) for b in (-1, 0, 1)} & (e0 | e1): col((x, z), 1, TOP, FR)
    # 18・19階のホテル: 木目に囲まれた深い窓
    for c in e0:
        s, t = side(c); col(c, CROWN+1, TOP-2, FR if post(t) else 'air'); col(c, TOP-1, TOP, EDGE)
        if not post(t): V[c[0], CROWN+1, c[1]] = 'light_gray_stained_glass'
    for c in e1 | e2 | e3:
        s, t = side(c); V[c[0], CROWN, c[1]] = WOOD; V[c[0], TOP-2, c[1]] = LAMP if c in e2 and round(t) % BAY == 4 else WOOD; col(c, TOP-1, TOP, EDGE)
        for y in range(CROWN+1, TOP-2): V[c[0], y, c[1]] = WOOD if post(t) else 'air'
    for c in e4:
        s, t = side(c)
        for y in range(CROWN, TOP+1): V[c[0], y, c[1]] = EDGE if y > TOP-2 else WOOD if round(t) % BAY in (0, 1, 7) or y in (CROWN, CROWN+5, TOP-2) else GL
    # 8階より上の中は作らない。窓の奥に床と壁だけを置いて、向こう側が透けないようにする
    for y in (43, 47, 52, 56, 60, 64, 69, 73, 77, 81, 86):
        for c in e2 | e3 | e4:
            if y < CROWN: V[c[0], y, c[1]] = LAMP if c in e3 and (c[0]+c[1]) % 5 == 0 else 'smooth_stone'
    for c in e5: col(c, TOWER, CROWN, 'light_gray_concrete')
    for c in e5 | core: V[c[0], TOP-4, c[1]] = 'smooth_stone'
    for c in e5: col(c, CROWN, TOP, EDGE)
    for c in core:                                                  # 屋上の機械。縁より低くする
        u, v = uv(c)
        if 20 < u < 76 and 18 < v < 47: col(c, TOP-3, TOP-2, 'light_gray_concrete' if round(u) % 9 else 'polished_andesite')

def podium(P, T):
    """1〜7階の、塔から3m張り出した枠"""
    Z = P-T
    for c in Z:
        s, t = side(c, OUT); u, v = uv(c); n = round(t); rim = any((c[0]+a, c[1]+b) not in P for a, b in NB4)
        if u < BAY+1 and v < BAY+1: continue                        # 北西の角は張り出さない
        box = s == 'W' and BAY < u < BAY*6+1; end = s == 'W' and abs(u-BAY-1) < 1 or s == 'N' and abs(v-BAY-1) < 1
        top = TOWER+1 if s in 'WS' else 36; gate = s == 'W' and GATE[0]+1 <= u < GATE[1]
        if rim or end:
            for y in range(1, top+1):
                p = post(t) or end or abs(u-BAY*6) < .5 and s == 'W'; beam = y in (8, 24, 33, top) or y == 16 and not gate
                if p: b = FR
                elif y < 8 or gate and y < SOFFIT: b = 'air'
                elif beam: b = FR
                elif box: b = pane(t) if y > SOFFIT else 'air'      # 西の、角の隣に張り出すガラスの箱
                elif y > SOFFIT: b = 'air'              # 緑のテラス
                elif s == 'E': b = MU if n % 4 else DG
                else: b = pane(t) if y != 12 and y != 20 else MU
                V[c[0], y, c[1]] = b
        else:
            for y in range(1, top+1): V[c[0], y, c[1]] = 'air'
        slabs = (SOFFIT, 33, top) if box else (8, 24, 33) if s in 'WS' else (8, 24)
        if gate: slabs = (SOFFIT, 33)
        if not (rim or end):
            for y in slabs: V[c[0], y, c[1]] = LAMP if y in (8, SOFFIT) and n % BAY == 4 else WOOD if y in (8, SOFFIT) and (y == slabs[0]) else FR
        if not box:                                                 # テラスのガラスの手すりと植え込み
            for y in ((25, 34) if s in 'WS' else (25,)):
                if rim and not post(t): V[c[0], y, c[1]] = 'light_gray_stained_glass'
                elif not rim and n % BAY in (2, 3, 5, 6):
                    V[c[0], y-1, c[1]] = 'moss_block'; V[c[0], y, c[1]] = LEAF
                    if n % BAY == 3 and (c[0]+c[1]) % 2: V[c[0], y+1, c[1]] = LEAF

def entrance(T, P, corner):
    """北西の角の吹き放ち。24mの高さに木目の軒裏、奥に緑の壁"""
    for c in corner:
        u, v = uv(c); col(c, 1, SOFFIT-1, 'air'); V[c[0], SOFFIT, c[1]] = LAMP if round(u) % 4 == 2 and round(v) % 4 == 2 else WOOD
    near = {c for c in T-corner if any((c[0]+a, c[1]+b) in corner for a, b in NB4)}
    for c in near:
        u, v = uv(c); green = u > v
        for y in range(1, SOFFIT+1): V[c[0], y, c[1]] = 'moss_block' if green and 2 < y < 23 else MU if y in (8, 16, 24) or not green and round(u) % 4 == 0 else GL if not green else FR
    for p in ((.8, .8), (.8, BAY*2), (BAY*2, .8)):                   # 角を支える柱
        c = min(T, key=lambda c: math.dist(uv(c), p))
        for a in (0, 1):
            for b in (0, 1):
                if (c[0]+a, c[1]+b) in P: col((c[0]+a, c[1]+b), 1, SOFFIT, FR)
    for c in T:                                                     # 看板の高さの細い梁(文字は作らない)
        u, v = uv(c)
        if (u < 1 or v < 1) and c in corner: V[c[0], 10, c[1]] = FR
    for c in T:                                                     # 西の真ん中の入口。木目の壁に囲まれた高いくぼみ
        u, v = uv(c)
        if GATE[0] < u < GATE[1] and v < 6:
            for y in range(1, SOFFIT): V[c[0], y, c[1]] = WOOD if u < GATE[0]+1 or u > GATE[1]-1 else (GL if y % 8 else MU) if v >= 5 else 'air'
            V[c[0], SOFFIT, c[1]] = LAMP if 2 < v < 3 else WOOD

def southwest(P):
    """南西の角。写真では、白い2階建てほどの低層部の上にガラスの壁がある。店の名前は入れない"""
    for c in edge(P):
        u, v = uv(c); s, t = side(c, OUT)
        if u > BAY*10 and v < NOOK and (s == 'W' or u > LEN-2):
            n = round(u if s == 'W' else v)
            for y in range(1, 11): V[c[0], y, c[1]] = WHITE if y > 6 or n % BAY == 0 or u > LEN-2 and v < -1 else GL

def one_fukuoka(B, g):
    S = plot(g); box = [(x, z) for x in range(2560, 2690) for z in range(580, 700)]
    inside = lambda c, m: -m <= uv(c)[0] < LEN+m and -m <= uv(c)[1] < WID+m
    T = {c for c in box if inside(c, 0)}; P = {c for c in box if inside(c, OUT) and not (uv(c)[0] >= LEN and uv(c)[1] < NOOK)}; assert P <= S, len(P-S)
    corner = {c for c in T if uv(c)[0] < BAY*2 and uv(c)[1] < BAY*2}; rnd = random.Random(97)
    for b in B:                                                     # 建て替え前の建物が残っているので、先に消す
        if b['cells'] <= S and len(b['cells']) > 1000:
            for c in b['cells']: col(c, 1, b['h'], 'air')
    for c in S: V[c[0], 0, c[1]] = 'smooth_stone' if round(uv(c)[0]) % 6 == 0 or round(uv(c)[1]) % 6 == 0 else 'polished_andesite'
    tower(T, corner); podium(P, T); entrance(T, P, corner)
    southwest(P); interior.build(T, corner); yard = S-P; planted = [ART]                       # 広場の木
    fits = lambda c: all((c[0]+a, c[1]+b) in yard for a in (-1, 0, 1) for b in (-1, 0, 1))
    spot = lambda u, v: min(filter(fits, sorted(yard)), key=lambda c: math.dist(uv(c), (u, v)))
    big, holt = spot(LEN+OUT, WID+OUT+2), spot(4, WID+OUT+2)          # 南東のケヤキと、北東のホルトノキ
    for c in {(big[0]+a, big[1]+b) for a in (-1, 0, 1) for b in (-1, 0, 1)}-{big}: V[c[0], 1, c[1]] = 'polished_blackstone'      # 黒い石の植え込み
    street_tree(*big, 14, 4, 'oak_leaves', rnd, P); street_tree(*holt, 8, 2, 'dark_oak_leaves', rnd, P); planted += [big, holt]
    for c in sorted(yard, key=lambda c: (-uv(c)[0], uv(c)[1])):
        if fits(c) and all(math.dist(c, q) >= 14 for q in planted) and uv(c)[0] > LEN+OUT:      # 西と北は、歩道の街路樹(streets/tenjin)がある
            planted.append(c); street_tree(*c, 7+rnd.randrange(2), 2, 'oak_leaves', rnd, P)
    for x, z in planted[1:]:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): V[x+a, 0, z+b] = 'dirt' if (x, z) == big else 'grass_block'      # 石の下の草は土に変わる
    pixel_tree(rnd)
    view = {'one': (2545, 1, 560, -35, -25), 'one_lobby': interior.VIEW, 'pixel': (2601, 1, 700, -153, -8)}
    return view
