"""福岡パルコの中。階の数、階ごとの店の種類、つながる階は公開資料、柱の間隔(5.9m)と細長い吹き抜け(11m×1.5m、下から2階分、3階分、4階分)は受賞の選考評から。
通路と店の割り付け、店の数、エスカレーターと吹き抜けの位置は推定。店の名前は出さず、種類の札だけを付ける"""
import math
from fukuoka.landmarks.common import V, col, edge, sign
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import HOLES, LIGHTS, Level, around, box, lights, side, use
from fukuoka.landmarks.parco import shops
from fukuoka.landmarks.parco.exterior import skin
from fukuoka.landmarks.parco.shape import ANNEX, BRIDGE, FLOORS, NEW_E, NEW_FLOORS, SPLIT, at, uv
G, C, B, M, R, S = ('雑貨', 'goods'), ('洋服', 'clothes'), ('コスメ', 'beauty'), ('キャラクター/グッズ', 'character'), ('レコード', 'music'), ('スポーツ', 'sports')
CAFE, CAKE, TOUR, OUT, HOME, INST = ('カフェ', 'cafe'), ('お菓子', 'sweets'), ('旅行', 'travel'), ('アウトドア', 'outdoor'), ('インテリア', 'crafts'), ('楽器', 'instrument')
SHOE, WEAR = ('くつとかばん', 'clothes'), ('下着', 'clothes')
RAMEN, SUSHI, MEAL, FOOD, BREAD, BOOK = ('ラーメン', 'ramen'), ('すし', 'sushi'), ('定食', 'set_meal'), ('食品', 'sweets'), ('パン', 'bakery'), ('本', 'books')
#        北の2店  角   東の3店            島の4店             西の2店   南の2店      増築部の4店
SHOPS = {-5: (MEAL, RAMEN, CAFE, SUSHI, RAMEN, MEAL, FOOD, CAKE, CAFE, BREAD, FOOD, G, SUSHI, CAFE, FOOD, G, B, CAKE), 0: (G, C, None, C, G, SHOE, G, C, SHOE, G, C, G, C, G, G, C, SHOE, G),
         4: (C, C, C, C, SHOE, C, C, G, C, C, C, SHOE, C, C, C, C, SHOE, C), 8: (C, C, C, SHOE, C, C, C, C, SHOE, C, C, C, C, G, C, C, C, SHOE), 12: (C, B, C, C, WEAR, B, B, C, WEAR, C, C, B, C, C, C, B, C, WEAR),
         16: (HOME, G, CAFE, HOME, B, G, G, B, HOME, G, HOME, G, B, CAFE, HOME, G, G, B), 20: (S, C, C, S, G, C, CAKE, G, C, S, C, G, C, CAKE, R, R, R, R),
         24: (TOUR, C, S, M, C, S, M, M, C, TOUR, S, M, M, C, M, S, C, M), 28: (INST, M, M, OUT, M, INST, M, M, OUT, INST, OUT, M, M, OUT)}
def plan(y):
    """本館と増築部の1つの階"""
    s, k = SHOPS[y], 'parco' if y >= 0 else 'parco_b1'; link = y in (16, 24); T = []
    halls = [box(11, 10, 31, 57), box(17, 56, 25, 96), box(-1, 26, 12, 38)]
    N = [box(11, 0, 21, 10), box(21, 0, 31, 10)]; W = [box(0, 0, 11, 13), box(0, 13, 11, 26)]
    if y == 0: N = [box(11, 0, 18, 10), box(24, 0, 31, 10)]; halls += [box(18, 0, 24, 12), box(30, 0, 44, 14.5), box(26, 32, 44, 37), box(-1, 32, 15, 37), box(-1, 57.5, 44, SPLIT)]
    if link: W = [box(0, 0, 11, 11.8), box(0, 18, 11, 26)]; halls.append(box(-1, 11.8, 12, 18))
    if y == -5: halls.append(box(-1, 32, 15, 37))
    E = [box(31, 14.5, 43, 27), box(31, 27, 43, 42), box(31, 42, 43, 57)]
    if y == 0: E = [box(31, 14.5, 43, 32), None, box(31, 37, 43, 57)]
    isle = [box(15, 14, 21, 26), box(21, 14, 27, 26), box(15, 44, 21, 53), box(21, 44, 27, 53)]; south = [box(0, 57, 17, 67.7), box(25, 57, 43, 67.7)] if y else [box(0, SPLIT, 17, 77), box(25, SPLIT, 43, 77)]
    if y == 4: south = [None, None]                                        # 1階の広場の上
    ann = [box(0, 67.7, 17, 81), box(0, 81, 17, 95), box(25, 67.7, 43, 81), box(25, 81, 43, 95)] if y else [box(0, 77, 17, 86), box(0, 86, 17, 95), box(25, 77, 43, 86), box(25, 86, 43, 95)]
    A = [('', h, k, None) for h in halls]+[('トイレ', box(0, 38, 11, 45), 'wc', None), (G[0], box(0, 45, 11, 57), G[1] if y > -5 else 'sweets', None)]
    rooms = N+[box(31, 0, 44, 14.5) if y else None]+E+isle+W+south+ann
    return A+[(n[0], b, n[1], None) for n, b in zip(s, rooms) if n and b]
#           北の3店            東の2店   西の3店          南の2店
NEW_SHOPS = {-10: (None, None, None, MEAL, CAFE, None, RAMEN, SUSHI, ('コンビニ', 'sweets'), CAFE), -5: (B, G, B, CAFE, G, B, G, B, G, CAFE), 0: (C, C, C, BREAD, C, C, SHOE, C, C, G), 5: (C, SHOE, C, C, C, C, C, G, C, SHOE), 11: (C, C, CAFE, C, SHOE, C, C, C, G, C),
             16: (G, C, CAFE, G, C, C, G, SHOE, C, G), 20: (('シェア/オフィス', 'cowork'), ('会議室', 'cowork'), ('シェア/オフィス', 'cowork'), ('会議室', 'cowork'), ('会議室', 'cowork'), ('シェア/オフィス', 'cowork'), ('シェア/オフィス', 'cowork'), ('会議室', 'cowork'), CAFE, ('シェア/オフィス', 'cowork')),
             24: (CAFE, G, CAFE, MEAL, G, ('ヨガ', 'yoga'), G, MEAL, SUSHI, CAFE)}
def new_plan(y):
    s, k = NEW_SHOPS[y], 'parco' if y >= 0 else 'parco_b1'; e = NEW_E
    halls = [box(-33, 9, -21, 37), box(-21, 22, e+1, 27)]
    if y in (16, 24): halls.append(box(-21, 11.4, e+1, 22))
    if y == 0: halls.append(box(-30, -4, -24, 10))
    E = [box(-21, 9, e+1, 22) if y not in (16, 24) else box(-21, 4, e+1, 11.4), box(-21, 27, e+1, 37)]; w = -45
    N = [box(w, -5, -33, 9), box(-33, -5, -21, 9), box(-21, -5, e+1, 9 if y not in (16, 24) else 4)] if y else [box(w, -5, -30, 9), None, box(-24, -5, e+1, 9)]
    A = [('', h, k, None) for h in halls] if y > -10 else [('', h, k, None) for h in (box(-33, 20, -21, 37), box(-21, 22, e+1, 27))]
    A.append(('トイレ', box(w, 21, -39, 28), 'wc', None)); A.append(('', box(-39, 21, -33, 28), k, None))
    rooms = N+E+[box(w, 9, -33, 21), box(w, 28, -33, 37), None, box(w, 37, -27, 48), box(-27, 37, e+1, 48)]
    return A+[(n[0], b, n[1], None) for n, b in zip(s, rooms) if n and b]

ROD = 'end_rod[facing=down]'
STYLES = {k: s if k in ('ramen', 'sushi', 'set_meal', 'cafe') else s | {'lamp': ROD} for k, s in F.STYLES.items()}      # 館内は白い灯り。食べ物の店だけランタン
def interior(MA, N, ground):
    use(uv, at); e = edge(MA); en = edge(N); cut = {}
    slot = lambda v0, v1: {c for c in MA if 24 <= uv(c)[0] < 26 and v0 <= uv(c)[1] < v1}; hole = slot(28.5, 39.5)      # 細長い吹き抜け
    L, K = {}, {}
    for y in FLOORS:
        use_ = MA if y >= 8 else MA-e; use_ = {c for c in use_ if uv(c)[1] < SPLIT} if y >= 28 else use_
        if y == 4: use_ = use_-court(use_)                                 # 1階の広場は、2階の高さまで空ける
        L[y] = Level(y, 3, plan(y), STYLES, use_, hole if y in (0, 8, 12, 20, 24, 28) else set())
    for c in hole:                                                         # 下から2階分、3階分、4階分に分ける
        for y0, y1 in ((-4, 3), (5, 15), (17, 31)): col(c, y0, y1, 'air')
    for i, y in enumerate(NEW_FLOORS):
        h = (NEW_FLOORS+(29,))[i+1]-y-1; use_ = N if y >= 11 else N-en
        if y == -10: use_ = {c for c in use_ if c[1] > 632 and uv(c)[1] > 20}      # 北側は地下鉄の駅の上なので、作らない
        K[y] = Level(y, h, new_plan(y), STYLES, use_, {c for c in N if -29.5 <= uv(c)[0] < -24.5 and 16.5 <= uv(c)[1] < 20.5} if y == 20 else set())      # 新館の4階と5階のあいだは吹き抜け
    skin(MA, N)
    for S, l, ring in ((MA, L[0], edge(MA-e)), (N, K[0], edge(N-en))):       # 1階の入口。通りに面した通路の端をあける
        for c in ring:
            r = l.R.get(c)
            if r is not None and l.info[r][1] == 'parco' and not (S is MA and uv(c)[1] > 90):
                if S is MA and uv(c)[0] > 30 and uv(c)[1] < 14.6 and not 6 < uv(c)[1] < 11: continue
                col(c, 1, 3, 'air'); l.wall.discard(c); l.door.add(c)
                for n in around(c, 1):
                    if n in e or n in en: col(n, 1, 3, 'air')
    for c in MA:                                                           # 1階の通路の南の端。ソラリアステージへ続く(parco_town の through)
        if uv(c)[1] > 92 and 17.5 <= uv(c)[0] < 24.5: col(c, 1, 3, 'air'); V[c[0], 0, c[1]] = 'polished_diorite'; L[0].wall.discard(c); L[0].door.add(c)
    tunnel(MA, N, L, K, ground)
    for F_, u, v, m in ((FLOORS, 16.8, 31, 8), (NEW_FLOORS, -27.8, 23, 10)):      # エスカレーター
        x0, z0 = at(u, v); name = [f'{i-F_.index(0)+1}階' if y >= 0 else f'地下{F_.index(0)-i}階' for i, y in enumerate(F_)]
        for i, y in enumerate(F_[:-1]):
            for west in (True, False): escalator(x0, z0 if west else z0+m-1, F_[i+1]-y, y, west, west == (i % 2 == 0), name[i:i+2], i == 0, i == len(F_)-2, 'moss_block' if F_ is NEW_FLOORS and y < 0 else None)      # 新館の地下は、横が緑の壁
    pillars(L, K); elevator(*at(8, 26.9), 'east', FLOORS); elevator(*at(-30.6, 12.7), 'south', NEW_FLOORS[1:]); concourse(MA); chandelier(hole, L)
    for c in N:                                                            # 新館の5階の吹き抜け
        if -29.5 <= uv(c)[0] < -24.5 and 16.5 <= uv(c)[1] < 20.5: V[c[0], 20, c[1]] = 'air'
    for l in (*L.values(), *K.values()): shops.furnish(l)
    braces(MA-e); lights()
    return L, K
def court(S): return {c for c in S if 57.5 <= uv(c)[1] < SPLIT and not 17 <= uv(c)[0] < 25}
def concourse(MA):
    """1階の南の広場。駅へ抜ける通り道で、上に広がる白い柱と、ふちの光る天井がある(写真)"""
    A = court(MA-edge(MA)); rim = edge(A)
    for c in A:
        u, v = uv(c); x, z = c; V[x, 7, z] = 'sea_lantern' if c not in rim and (abs(v-59.5) < .6 or abs(v-65.7) < .6) else 'white_concrete'
        inside_ = c not in rim or uv(c)[0] < 1.8 or uv(c)[0] > 40.4
        for y in range(1 if inside_ else 4, 7): V[x, y, z] = 'air' if inside_ else 'white_concrete' if y > 3 else V[x, y, z]
        V[x, 0, z] = 'polished_diorite' if (math.floor(u)//2+math.floor(v)) % 2 else 'polished_andesite'
    for c in MA:                                                           # 通りに面した口は、5mの高さにする
        u, v = uv(c)
        if 58.5 <= v < SPLIT-1 and (u < 2.6 or u > 39.6):
            for y in range(1, 6): V[c[0], y, c[1]] = 'air'
    for u in (5.5, 12, 30.5, 37):                                          # 上に広がる柱
        x, z = at(u, 62.6)
        for y, r in ((1, 0), (2, 0), (3, 0), (4, 1), (5, 1.5), (6, 2.3)):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if math.hypot(a, b) <= r: V[x+a, y, z+b] = 'white_concrete' if y > 1 else 'smooth_quartz'
def chandelier(hole, L):
    """吹き抜けにつり下がる小さな灯りと、ふちの薄緑の光る板(写真)"""
    for i, c in enumerate(sorted(hole, key=lambda c: uv(c)[1])):
        for top, n in ((4, 6), (16, 9), (32, 13)):
            if i % 3 == 0:
                k = 2+(i*7+top) % n; k = min(k, dict([(4, 6), (16, 9), (32, 13)])[top])
                for y in range(top-k, top): V[c[0], y, c[1]] = 'iron_chain[axis=y]'
                V[c[0], top-k-1, c[1]] = 'lantern[hanging=true]'
    for y in (0, 8, 12, 20, 24, 28):
        for c in L[y].rail: V[c[0], y, c[1]] = 'sea_lantern'
def escalator(x0, z0, n, y, west, up, name, first, last, under):
    """階の床yから上の階への、エスカレーター1台。西の列は南へ、東の列は北へのぼる坂で、2台が横から見て交わる(館内の写真)。
    のぼりとくだりを1階ごとに入れかえるので、のぼりを降りると、となりが次ののぼり。反対側では、くだりを降りると、となりが次のくだり。
    人の乗る幅は1m(本物と同じくらい)で、両わきがガラス。ハーフブロックで2mごとに1m上がるので、かたむきは約27度(本物は30度が多い)。場所は推定"""
    L = 2*n; d = 1 if west else -1; lane, out, mid = x0+(1 if west else 3), x0+(0 if west else 4), x0+2; slab = lambda t: f'smooth_stone_slab[type={t},waterlogged=false]'; pane = 'glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]'
    for i in range(L):
        t, z = y+1+i//2, z0+d*i
        if i == L-1: V[lane, t, z] = 'polished_andesite'                       # 上の階に着く板
        else:
            if i: V[lane, y+n, z] = 'air'                                  # 上の階の床の穴
            V[lane, t, z] = 'smooth_stone' if i % 2 else slab('bottom')
            if i % 2 == 0 and i and (t-1 > y or not first): V[lane, t-1, z] = slab('top')
        for x in (out, mid):
            V[x, t, z] = 'white_concrete'
            if V.get((x, t+1, z)) != 'white_concrete': V[x, t+1, z] = pane
            if i and V.get((x, y+n+1, z)) == 'air': V[x, y+n+1, z] = pane      # 穴のまわりのガラス
        if under:
            for q in range(y+1, t): V[out, q, z] = under
        if last and i == 0: V[lane, y+n+1, z] = 'glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
    for z, q, e, w in ((z0-d, y+1, -d, ['← のぼり', name[1]+'へ'] if up else None), (z0+d*L, y+n+1, d, None if up else ['くだり →', name[0]+'へ'])):      # 乗り口の台と札
        for x in (out, mid): V[x, q, z] = 'white_concrete'
        if w: sign(out, q, z+e, f'oak_wall_sign[facing={"south" if e > 0 else "north"}]', w)
    foot = {(x0+k, z0+d*i) for k in range(5) for i in range(-3, L+3)}; HOLES.update(foot); LIGHTS[:] = [l for l in LIGHTS if (l[0], l[2]) not in foot]
def elevator(X, Z, face, stops):
    """水の流れで動くエレベーター2台。上りはソウルサンド、下りはマグマブロックの泡の柱。どの階でも乗り降りできる。口の札が水を止める。
    (X, Z)は扉の列の端で、そこから東(faceが南のとき)か南(faceが東のとき)へ7マス、奥へ4マス。館内のエレベーターの場所と台数は推定"""
    cell = (lambda a, b: (X-b, Z+a)) if face == 'east' else (lambda a, b: (X+a, Z-b)); one, two = ('south', 'north') if face == 'east' else ('east', 'west'); y0, y1 = stops[0], stops[-1]
    for a in range(7):
        for b in range(4):
            x, z = cell(a, b); shaft = a % 3 and b in (1, 2); up = a < 3
            for y in range(y0+1, y1+4): V[x, y, z] = (f'bubble_column[drag={"false" if up else "true"}]' if y <= y1+1 else 'air') if shaft else 'gray_concrete' if b == 0 and a % 3 == 0 else 'smooth_quartz'
            V[x, y0, z] = ('soul_sand' if up else 'magma_block') if shaft else 'smooth_stone'
            if shaft: V[x, y1+4, z] = 'sea_lantern'
    for y in stops:
        for a, w in ((1, '上り'), (4, '下り')):
            for q in range(1, 3 if y == y0 else 4):                          # 流れに乗った体は床より高い所にいるので、上の階の口は3マスの高さにする
                for k, f in ((a, one), (a+1, two)): x, z = cell(k, 0); sign(x, y+q, z, f'oak_wall_sign[facing={f}]', [w])
            x, z = cell(0 if a == 1 else 6, -1)
            if V.get((x, y+2, z)) == 'air': sign(x, y+2, z, f'oak_wall_sign[facing={face}]', [w, 'エレベーター'])
        for a in range(7): x, z = cell(a, -1); V[x, y, z] = 'smooth_stone'
    foot = {cell(a, b) for a in range(-1, 8) for b in range(-3, 5)}; HOLES.update(foot); LIGHTS[:] = [l for l in LIGHTS if (l[0], l[2]) not in {cell(a, b) for a in range(7) for b in range(4)}]
def tunnel(MA, N, L, K, ground):
    """通りの下の地下通路。白い床と、光る天井の太い梁(写真)。本館と新館の地下1階をつなぐ"""
    T = {c for c in ground if NEW_E-.4 < uv(c)[0] < .4 and 6 <= uv(c)[1] < 58}-MA-N; rim = {c for c in edge(T) if uv(c)[1] < 7.5 or uv(c)[1] > 56.5 or any(n in MA or n in N for n in around(c))}
    for c in T:
        x, z = c; v = round(uv(c)[1]); V[x, -5, z] = 'smooth_quartz' if v % 3 else 'white_concrete'; V[x, -1, z] = 'sea_lantern' if v % 4 == 1 else 'gray_concrete' if v % 4 == 3 else 'light_gray_concrete'
        for y in (-4, -3, -2): V[x, y, z] = 'smooth_quartz' if c in rim else 'gray_concrete' if y == -2 and v % 4 == 3 else 'air'
    for S, l, d in ((MA, L[-5], 1), (N, K[-5], -1)):                       # 両側の入口
        lo, hi = (32.8, 36.2) if d > 0 else (23, 26)
        for c in {c for c in S | T if lo <= uv(c)[1] < hi and (-1.8 < uv(c)[0] < 2.6 if d > 0 else NEW_E-2.8 < uv(c)[0] < NEW_E+1.8)}:
            col(c, -4, -2, 'air'); V[c[0], -5, c[1]] = 'smooth_quartz'; V[c[0], -1, c[1]] = 'ochre_froglight' if c not in T else 'light_gray_concrete'; l.wall.discard(c); l.door.add(c)
def pillars(L, K):
    """5.9mおきの柱。通路では鋼の板を巻いた太い柱が見える"""
    for D, us, vs in ((L, (11.5, 30), range(12, 92, 6)), (K, (-32, -22), range(10, 46, 9))):
        for y, l in D.items():
            for u in us:
                for v in vs:
                    c = at(u, v); r = l.R.get(c)
                    if r is not None and l.info[r][1].startswith('parco') and l.clear(c, 1): col(c, y+1, y+l.h, 'polished_diorite')
def braces(S):
    """1階の窓ぎわに見える、耐震補強の斜めの柱(Aの形)。階段ブロックと、さかさの階段ブロックを重ねて、45度のまっすぐな線にする(写真)"""
    ring = edge(S); stair = lambda f, h: f'smooth_quartz_stairs[facing={f},half={h},shape=straight,waterlogged=false]'
    for v in (23, 51):
        for c in S-ring:                                                   # 前に置いた家具をどけて、見えるようにする
            if uv(c)[0] > 34.5 and abs(uv(c)[1]-v) < 4.6 and V.get((c[0], 0, c[1])) not in (None, 'air'): col(c, 1, 3, 'air')
        z0 = at(40, v)[1]; x = min(max(c[0] for c in S-ring if c[1] == z0+k) for k in range(-3, 4))      # 窓は斜めなので、いちばん内側の列にそろえる
        for k in range(-3, 4):
            a = abs(k); up, out = ('south', 'north') if k < 0 else ('north', 'south')
            V[x, 4-max(a, 1), z0+k] = stair(up, 'bottom') if a else 'smooth_quartz_slab[type=top,waterlogged=false]'
            if a in (1, 2): V[x, 3-a, z0+k] = stair(out, 'top')
