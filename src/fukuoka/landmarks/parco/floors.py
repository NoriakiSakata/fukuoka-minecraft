"""福岡パルコの中。通路、店の区画、エスカレーター、エレベーター、トイレの場所は、公式のフロアマップ(2026年12月)から測った(maps.py)。柱の間隔(5.9m)と細長い吹き抜け(11m×1.5m、下から2階分、3階分、4階分)は受賞の選考評から。
店の中の棚や家具、服の色は、店の種類から想像したもの。店の名前は出さず、種類の札だけを付ける"""
import math
from fukuoka.landmarks.common import ENT, NBT, V, col, edge, sign
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import HOLES, LIGHTS, Level, around, box, lights, side, use
from fukuoka.landmarks.parco import maps, shops
from fukuoka.landmarks.parco.exterior import new_side, skin
from fukuoka.landmarks.parco.shape import ANNEX, BRIDGE, FLOORS, NEW_E, NEW_FLOORS, SPLIT, at, uv
# 増築部の1階と3階は、フロアマップにない(推定)
ANNEX_LOW = [(maps.G, box(0, 72, 17, 81)), (maps.SHOE, box(0, 81, 17, 87)), (maps.G, box(25, 67.7, 43, 81)), (maps.SEL, box(25, 81, 43, 95))]
ALL = box(-99, -99, 99, 199)
HINT = {(True, 16, maps.CAFE): [(-19.3, 10)], (True, 20, maps.CAFE): [(-20.5, 9)], (True, 11, maps.BAG): [(-23.5, 30)], (False, -5, maps.M): [(26, 20)]}      # 口の場所の指定
def near(bs): return lambda u, v: any(u0 <= u < u1 and v0 <= v < v1 for u0, v0, u1, v1 in bs)
def plan(y, new=False):
    """1つの階の割り付け。(部屋の並び, 壁で埋める範囲, 島の売り場の種類)"""
    base = 'parco' if y >= 0 else 'parco_b1'; A = [('', ALL, base, None)]; solid = []; names = {}
    for k, bs in maps.rooms(y, new):
        if k is None: solid.append(near(bs)); continue
        island = k[1].endswith('_k'); d = [(-33.5, 12), (-38.5, 27)] if new and y == 0 and k == maps.ELE else None      # 西の出入口の側にも口をあける
        d = HINT.get((new, y, k), d) if k != maps.CAFE or bs[0][2] > -12 else d
        if island: names[len(A)] = k[0]
        A.append(('' if island else k[0], near(bs), k[1], d))
    if new: A += [('', box(-22.8, -9, -14.5, 7.5), base, None), ('', box(-24.5, -9, -19.5, 12), base, None)] if y > -10 else []      # エレベーターの前
    else:
        if y in (0, 8): A += [(k[0], r, k[1], None) for k, r in ANNEX_LOW]      # 2階はフロアマップになく、1階の高い通路で本館と分かれるので、店を置かない。入れない部屋
        A.append(('', box(5.5, 41, 10.5, 52.5), base, None))
        if y not in (0, 4, 28):                                            # 本館と増築部のあいだの壁
            lo, hi = (42.2-(q-803)/8.48 for q in maps.GAPS[y][::-1]); solid.append(lambda u, v: 66.9 <= v < 68.7 and not lo <= u < hi)
    return A, solid, names
ROD = 'end_rod[facing=down]'
SHOW = dict(ramen=dict(floor=lambda u, v: 'smooth_stone', wall='stripped_birch_wood'), set_meal=dict(floor=lambda u, v: 'smooth_stone', wall='stripped_oak_wood'), character=dict(floor=lambda u, v: ('light_blue_concrete', 'white_concrete', 'yellow_concrete', 'white_concrete', 'orange_concrete', 'lime_concrete')[(math.floor(u)+math.floor(v)*2) % 6], wall=lambda u, v, t: 'light_blue_concrete' if math.floor(u+v) // 5 % 2 else 'yellow_concrete', head='light_blue_concrete'),
    music=dict(floor=lambda u, v: ('oak_planks', 'light_gray_concrete')[(math.floor(u)+math.floor(v)) // 2 % 2], wall='black_concrete', head='yellow_concrete'), crafts=dict(floor=lambda u, v: 'light_gray_concrete', wall='white_concrete', head='gray_concrete'))      # 写真から: レコード店は黄色い帯と黒い壁、家具と雑貨の店は灰色の床
STYLES = {k: s if k in ('ramen', 'sushi', 'set_meal', 'cafe') else s | {'lamp': ROD} for k, s in F.STYLES.items()}; STYLES |= {k: STYLES[k] | q for k, q in SHOW.items()}; STYLES |= {k+'_k': s | {'walled': False, 'shop': False, 'lamp': ROD} for k, s in STYLES.items()}      # 館内は白い灯り。食べ物の店だけランタン
def interior(MA, N, ground):
    use(uv, at); e = edge(MA); en = edge(N); cut = {}
    slot = lambda v0, v1: {c for c in MA if 21.5 <= uv(c)[0] < 23.5 and v0 <= uv(c)[1] < v1}; hole = slot(30, 41)      # 細長い吹き抜け
    L, K, names = {}, {}, {}
    def level(y, h, S, void, new):
        A, solid, nm = plan(y, new); fill = {c for c in S if any(f(*uv(c)) for f in solid)}-void; l = Level(y, h, A, STYLES, S-fill, void, hall=True); names[l] = nm
        for c in fill: V[c[0], y, c[1]] = V[c[0], y+h+1, c[1]] = 'smooth_quartz'; col(c, y+1, y+h, 'white_concrete')
        return l
    for y in FLOORS:
        use_ = MA if y >= 8 else MA-e; use_ = {c for c in use_ if uv(c)[1] < SPLIT} if y >= 28 else use_
        if y == 4: use_ = use_-court(use_)                                 # 1階の広場は、2階の高さまで空ける
        L[y] = level(y, 3, use_, hole if y in (0, 8, 12, 20, 24, 28) else set(), False)
    for c in hole:                                                         # 下から2階分、3階分、4階分に分ける
        for y0, y1 in ((-4, 3), (5, 15), (17, 31)): col(c, y0, y1, 'air')
    for i, y in enumerate(NEW_FLOORS):
        h = (NEW_FLOORS+(29,))[i+1]-y-1; use_ = N if y >= 11 else N-en
        if y == -10: use_ = {c for c in use_ if c[1] > 632 and uv(c)[1] > 20}      # 北側は地下鉄の駅の上なので、作らない
        K[y] = level(y, h, use_, set(), True)
    for y, (a, b) in maps.GAPS.items():                                    # 本館と増築部のあいだの口を、図の幅で通す
        lo, hi = 42.2-(b-803)/8.48, 42.2-(a-803)/8.48
        for c in MA-e:
            if lo <= uv(c)[0] < hi and 65.9 <= uv(c)[1] < 69.9 and L[y].R.get(c) is not None and not L[y].walled[L[y].R[c]]: col(c, y+1, y+3, 'air'); L[y].wall.discard(c); L[y].door.add(c)
    skin(MA, N)
    for S, l, ring in ((MA, L[0], edge(MA-e)), (N, K[0], edge(N-en))):       # 1階の入口。通りに面した通路の端をあける
        for c in ring:
            r = l.R.get(c)
            if r is not None and l.info[r][1] == 'parco' and not (S is MA and uv(c)[1] > 90):
                if S is MA and uv(c)[0] > 30 and uv(c)[1] < 14.6 and not 6 < uv(c)[1] < 11: continue
                if S is N and new_side(c)[0] == 'W' and not 25.5 < uv(c)[1] < 28.5: continue      # 西の出入口は、図の矢印の所だけ
                col(c, 1, 3, 'air'); l.wall.discard(c); l.door.add(c)
                for n in around(c, 1):
                    if n in e or n in en: col(n, 1, 3, 'air')
    for c in MA:                                                           # 1階の通路の南の端。ソラリアステージへ続く(parco_town の through)
        if uv(c)[1] > 92 and 17.5 <= uv(c)[0] < 24.5: col(c, 1, 3, 'air'); V[c[0], 0, c[1]] = 'polished_diorite'; L[0].wall.discard(c); L[0].door.add(c)
    tunnel(MA, N, L, K, ground)
    label = lambda y, new: (f'{(NEW_FLOORS if new else FLOORS).index(y)-(2 if new else 1)+1}階' if y >= 0 else f'地下{2 if y < -5 else 1}階')
    for F_, u, v, m in ESCALATORS:                                         # エスカレーター
        x0, z0 = at(u, v); new = u < -11
        for i, y in enumerate(F_[:-1]):
            for west in (True, False): escalator(x0, z0 if west else z0+m-1, F_[i+1]-y, y, west, west == (i % 2 == 0), [label(q, new) for q in F_[i:i+2]], i == 0, i == len(F_)-2, 'moss_block' if new and y < 0 else None)      # 新館の地下は、横が緑の壁
    F_, u, v, m = ANNEX_ESC; x0, z0 = at(u, v)
    for i, y in enumerate(F_[:-1]):
        for west in (True, False): escalator(z0, x0 if west else x0+m-1, F_[i+1]-y, y, west, west == (i % 2 == 0), [label(q, False) for q in F_[i:i+2]], i == 0, i == len(F_)-2, None, True)
    pillars(L, K); [elevator(*q) for q in LIFTS]; concourse(MA); chandelier(hole, L)
    for l in (*L.values(), *K.values()): shops.furnish(l, names[l])
    braces(MA-e); downlights((*L.values(), *K.values())); ceiling((*L.values(), *K.values())); lights()
    return L, K
def court(S): return {c for c in S if 57.5 <= uv(c)[1] < SPLIT}
POSTS = [(4.2+5.7*i, v) for i in range(7) for v in (59.8, 65.4)]            # 通路の白い柱。東の渡辺通りから西の新天町の側まで、2列で続く
POSTER = ('wanderer', 'graham', 'prairie_ride')
def concourse(MA):
    """1階の南の通路。東の渡辺通りから、西の新天町の側までまっすぐ抜ける。北がパルコの店、南が駅の側。
    上で四方へ広がる白い柱が並び、柱をつなぐ梁が天井を四角く区切って、そのふちが光る(写真)。柱の間隔は約6m(本館の柱と同じ)。本数は写真に全部は写らないので推定"""
    A = court(MA-edge(MA)); rim = edge(A); near_ = lambda a, q: any(abs(a-b) < .7 for b in q); beam = {c for c in A if near_(uv(c)[0], {p[0] for p in POSTS}) or near_(uv(c)[1], {p[1] for p in POSTS})}
    for c in A:
        u, v = uv(c); x, z = c; cove = c not in beam and c not in rim and any((x+a, z+b) in beam for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); V[x, 7, z] = 'sea_lantern' if cove else 'white_concrete'
        inside_ = c not in rim or uv(c)[0] < 1.8 or uv(c)[0] > 40.4
        for y in range(1 if inside_ else 4, 7): V[x, y, z] = 'air' if inside_ else 'white_concrete'
        V[x, 0, z] = 'polished_andesite'
        if c in beam: V[x, 6, z] = 'smooth_quartz'
        elif cove: V[x, 6, z] = 'white_stained_glass'                      # 灯りの下にすりガラス。天井のふちが、やわらかく光って見える
    for c in MA:                                                           # 通りに面した口は、5mの高さにする
        u, v = uv(c)
        if 58.5 <= v < SPLIT-1 and (u < 2.6 or u > 39.6):
            for y in range(1, 6): V[c[0], y, c[1]] = 'air'
    for i, (u, v) in enumerate(POSTS):                                     # 上で四方へ広がる柱。さかさの階段ブロックで、ななめの支えにする
        x, z = at(u, v)
        for y in range(1, 7): V[x, y, z] = 'smooth_quartz'
        for a, b, face in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            for d in (1, 2):
                if (x+a*d, z+b*d) not in A: continue
                V[x+a*d, 3+d, z+b*d] = f'smooth_quartz_stairs[facing={face},half=top,shape=straight,waterlogged=false]'
                for y in range(4+d, 7): V[x+a*d, y, z+b*d] = 'smooth_quartz'
        for a, f in ((1, 'east'), (-1, 'west')): shops.poster(x+a, 2, z, f, POSTER[i % 3])      # 柱の絵
def chandelier(hole, L):
    """吹き抜けに浮かぶ、たくさんの小さな白い灯り。手すりはすりガラス、床のふちは、うすい青緑に光る板(館内の写真)"""
    for i, c in enumerate(sorted(hole, key=lambda c: (uv(c)[1], c))):
        for lo, hi in ((-4, 2), (5, 14), (17, 30)):                        # 1つの吹き抜けごとに、高さをずらして散らす
            for y in range(lo+1, hi+1):
                if (i*5+y*3+i//4) % 7 == 0: V[c[0], y, c[1]] = ROD
    for y in (0, 8, 12, 20, 24, 28):
        for c in L[y].rail: V[c[0], y, c[1]] = 'sea_lantern'; V[c[0], y+1, c[1]] = 'white_stained_glass'
ESCALATORS = ((FLOORS, 26.6, 33, 8), (NEW_FLOORS[1:], -29.6, 14, 10), (NEW_FLOORS[:2], -27.8, 27, 10))          # 階の床、北西の角(u, v)、南の乗り場までのマス。tests/check_landmark.py でも使う
ANNEX_ESC = ((12, 16, 20, 24), 18, 71, 8)                                  # 増築部の4階から7階。東西の向き
def escalator(x0, z0, n, y, west, up, name, first, last, under, turn=False):
    """階の床yから上の階への、エスカレーター1台。西の列は南へ、東の列は北へのぼる坂で、2台が横から見て交わる(館内の写真)。
    のぼりとくだりを1階ごとに入れかえるので、のぼりを降りると、となりが次ののぼり。反対側では、くだりを降りると、となりが次のくだり。
    人の乗る幅は1m(本物と同じくらい)で、両わきがガラス。ハーフブロックで2mごとに1m上がるので、かたむきは約27度(本物は30度が多い)。場所はフロアマップから。
    turn のときは、南北を東西に読みかえる(x0が北の端のz、z0がのぼり始めのx)"""
    W = (lambda x, y, z: (z, y, x)) if turn else (lambda x, y, z: (x, y, z)); face = dict(north='west', south='east') if turn else dict(north='north', south='south')
    L = 2*n; d = 1 if west else -1; lane, out, mid = x0+(1 if west else 3), x0+(0 if west else 4), x0+2; slab = lambda t: f'smooth_stone_slab[type={t},waterlogged=false]'; along, cross = ('glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]', 'glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]')[::-1 if turn else 1]; pane = along
    for i in range(L):
        t, z = y+1+i//2, z0+d*i
        if i == L-1: V[W(lane, t, z)] = 'polished_andesite'                       # 上の階に着く板
        else:
            if i: V.update({W(lane, q, z): 'air' for q in range(y+4, y+n+1)})                          # 上の階の床と、その下の天井の穴
            V[W(lane, t, z)] = 'smooth_stone' if i % 2 else slab('bottom')
            if i % 2 == 0 and i and (t-1 > y or not first): V[W(lane, t-1, z)] = slab('top')
        for x in (out, mid):
            V[W(x, t, z)] = 'white_concrete'
            if V.get(W(x, t+1, z)) != 'white_concrete': V[W(x, t+1, z)] = pane
            if i and V.get(W(x, y+n+1, z)) == 'air': V[W(x, y+n+1, z)] = pane      # 穴のまわりのガラス
        if under:
            for q in range(y+1, t): V[W(out, q, z)] = under
        if last and i == 0: V[W(lane, y+n+1, z)] = cross
    for z, q, e, w in ((z0-d, y+1, -d, ['← のぼり', name[1]+'へ'] if up else None), (z0+d*L, y+n+1, d, None if up else ['くだり →', name[0]+'へ'])):      # 乗り口の台と札
        for x in (out, mid): V[W(x, q, z)] = 'white_concrete'
        if w: sign(*W(out, q, z+e), f'oak_wall_sign[facing={face["south" if e > 0 else "north"]}]', w)
    foot = {W(x0+k, 0, z0+d*i)[::2] for k in range(5) for i in range(-3, L+3)}; HOLES.update(foot); LIGHTS[:] = [l for l in LIGHTS if (l[0], l[2]) not in foot]
LIFTS = ((*at(8, 42.6), 'east', FLOORS, (1, 0, 1)), (*at(13, 87), 'east', (-5, 12, 16, 20, 24), (1, 0)), (*at(-18.6, .6), 'west', NEW_FLOORS[1:], (1, 0)))      # 本館の3台、増築部、新館。場所はフロアマップから
def elevator(X, Z, face, stops, cars, turn=False):
    """水の流れで動くエレベーター。carsが1の箱は上り(ソウルサンド)、0は下り(マグマブロック)の泡の柱。止まる階で乗り降りできる。口の札が水を止める。
    (X, Z)は扉の列の北の端で、そこから南へ、1台につき3マス。奥へ4マス。増築部と新館は本物は1台だが、上りと下りに分けるので2台にする。
    turn のときは、扉を東西にならべる(Xが西の端。faceの東は南、西は北と読みかえる)"""
    k_ = -1 if face == 'east' else 1; cell = (lambda a, b: (X+a, Z+k_*b)) if turn else (lambda a, b: (X+k_*b, Z+a)); ways = ('east', 'west') if turn else ('south', 'north'); face = dict(east='south', west='north')[face] if turn else face; y0, y1 = stops[0], stops[-1]; n = len(cars)*3+1
    for a in range(n):
        for b in range(4):
            x, z = cell(a, b); shaft = a % 3 and b in (1, 2); up = cars[min(a//3, len(cars)-1)]
            for y in range(y0+1, y1+4): V[x, y, z] = (f'bubble_column[drag={"false" if up else "true"}]' if y <= y1+1 else 'air') if shaft else 'gray_concrete' if b == 0 and a % 3 == 0 else 'smooth_quartz'
            for y in range(y0+1, y1+4): NBT.pop((x, y, z), None)
            V[x, y0, z] = ('soul_sand' if up else 'magma_block') if shaft else 'smooth_stone'
            if shaft: V[x, y1+4, z] = 'sea_lantern'
    for y in stops:
        for a in range(-1, n+1):
            for b in (-1, -2):
                x, z = cell(a, b); V[x, y, z] = 'smooth_stone'
                for q in (1, 2, 3): V[x, y+q, z] = 'air'; NBT.pop((x, y+q, z), None)
        for i, up in enumerate(cars):
            w = '上り' if up else '下り'; a = i*3+1
            for q in range(1, 3 if y == y0 else 4):                          # 流れに乗った体は床より高い所にいるので、上の階の口は3マスの高さにする
                for k, f in ((a, ways[0]), (a+1, ways[1])): x, z = cell(k, 0); sign(x, y+q, z, f'oak_wall_sign[facing={f}]', [w])
            x, z = cell(a-1, -1); sign(x, y+2, z, f'oak_wall_sign[facing={face}]', [w, 'エレベーター'])
    foot = {cell(a, b) for a in range(-1, n+1) for b in range(-3, 5)}; HOLES.update(foot); LIGHTS[:] = [l for l in LIGHTS if (l[0], l[2]) not in {cell(a, b) for a in range(n) for b in range(4)}]
def tunnel(MA, N, L, K, ground):
    """通りの下の地下通路。白い床と、光る天井の太い梁(写真)。本館と新館の地下1階をつなぐ"""
    T = {c for c in ground if NEW_E-.4 < uv(c)[0] < .4 and 6 <= uv(c)[1] < 66}-MA-N; rim = {c for c in edge(T) if uv(c)[1] < 7.5 or uv(c)[1] > 64.5 or any(n in MA or n in N for n in around(c))}
    for c in T:
        x, z = c; v = round(uv(c)[1]); V[x, -5, z] = 'smooth_quartz' if v % 3 else 'white_concrete'; V[x, -1, z] = 'sea_lantern' if v % 4 == 1 else 'gray_concrete' if v % 4 == 3 else 'light_gray_concrete'
        for y in (-4, -3, -2): V[x, y, z] = 'smooth_quartz' if c in rim else 'gray_concrete' if y == -2 and v % 4 == 3 else 'air'
    for S, l, d in ((MA, L[-5], 1), (N, K[-5], -1)):                       # 両側の入口
        lo, hi = (61.2, 64.4) if d > 0 else (27.4, 30.4)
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
PALE = ('smooth_quartz', 'white_concrete', 'polished_diorite', 'calcite', 'air', 'sea_lantern', 'ochre_froglight', 'pearlescent_froglight')
RUG = dict(smooth_stone='light_gray', light_gray_concrete='light_gray', polished_andesite='light_gray', gray_concrete='gray', polished_granite='brown', terracotta='brown', oak_planks='brown', spruce_planks='brown', dark_oak_planks='brown', stripped_oak_wood='brown')
WARM = dict.fromkeys(('select', 'vintage', 'tailor', 'linen', 'kimono', 'bakery', 'sweets', 'sushi', 'yoga'), 'ochre_froglight') | dict(pink='pearlescent_froglight')      # 木の内装の店はあたたかい色、ピンクの店は桃色。通路とほかの店は白
def downlights(D):
    """天井にうめこんだ、白い灯り。館内の写真では、平らな白い天井に丸い灯りがうめこまれている。
    天井は上の階の床でもあるので、上に物がある所を選ぶか、床と似た色のカーペットで隠す"""
    for l in D:
        for c, r in l.R.items():
            u, v = uv(c)
            if l.walled[r] and c not in l.wall and l.info[r][1] != 'wc' and (round(u) % 5, round(v) % 5) == (0, 0) and c not in HOLES: LIGHTS.append((c[0], l.y+l.h, c[1], ROD))
    kind = {(c[0], l.y+l.h, c[1]): l.info[r][1].removesuffix('_k') for l in D for c, r in l.R.items()}
    rods = [l for l in LIGHTS if l[3] == ROD]; LIGHTS[:] = [l for l in LIGHTS if l[3] != ROD]; used = set()
    for x, y, z, _ in rods:
        best = None
        for a, b in sorted(((a, b) for a in range(-1, 2) for b in range(-1, 2)), key=lambda t: abs(t[0])+abs(t[1])):
            c = (x+a, z+b)
            if y == 3 and -1 < uv(c)[0] and 57 <= uv(c)[1] < SPLIT+.6: continue      # 1階の高い通路の壁には付けない
            up = V.get((c[0], y+1, c[1]), 'air'); over = V.get((c[0], y+2, c[1]), 'air')
            if c in HOLES or V.get((c[0], y, c[1])) != 'air' or up == 'air' or '[' in up or (c[0], y+1, c[1]) in used: continue
            n = abs(a)+abs(b)+(0 if over != 'air' and '[' not in over else 1.5 if up in PALE else 3)
            if best is None or n < best[0]: best = n, c, up, over
        if best:
            _, c, up, over = best; V[c[0], y+1, c[1]] = WARM.get(kind.get((x, y, z)), 'sea_lantern'); used.add((c[0], y+1, c[1]))
            if over == 'air': V[c[0], y+2, c[1]] = RUG.get(up, 'white')+'_carpet'
def ceiling(D):
    """天井を、白いハーフブロックで平らにする。灯りは半分だけ奥に引っこんで見える。上の階の床の色や目地も隠れる"""
    lamp = ('sea_lantern', 'ochre_froglight', 'pearlescent_froglight', 'air')
    for l in D:
        for c in l.R:
            p = (c[0], l.y+l.h, c[1]); up = V.get((c[0], l.y+l.h+1, c[1]), 'air')
            if c not in l.wall and c not in HOLES and V.get(p) == 'air' and up not in lamp and '[' not in up: V[p] = 'smooth_quartz_slab[type=top,waterlogged=false]'
BRACES = ((31.2, 41.5, 0), (39.5, 49.5, 0), (39.5, 24, 0), (39.5, 47, 4))      # まん中の(u, v)と床の高さ
def braces(S):
    """1階と2階に見える、耐震補強の斜めの柱(Aの形)。階段ブロックと、さかさの階段ブロックを重ねて、45度のまっすぐな線にする。
    場所は写真に写った物から決めた: 1本はエスカレーターの東の通路(うしろの店の並びがフロアマップと合う)、1本は東の窓ぎわ(外に地下鉄の入口、手前に地下への階段が写る)。
    東の窓の北の1本と、2階の南の1本は、2010年の外の写真の窓に写っている。数mのずれはありうる"""
    stair = lambda f, h: f'smooth_quartz_stairs[facing={f},half={h},shape=straight,waterlogged=false]'; ring = edge(S)
    for u, v, f in BRACES:
        x, z0 = at(u, v)
        if u > 35: x = min(x, min(max(c[0] for c in S-ring if c[1] == z0+k) for k in range(-3, 4)))      # 窓は斜めなので、いちばん内側の列にそろえる
        for a in range(-3, 1) if u > 35 else (0,):                          # 前に置いた家具をどけて、見えるようにする
            for k in range(-4, 5):
                if (x+a, z0+k) in S-ring and (abs(k) < 4 or a): 
                    for y in (f+1, f+2, f+3):
                        if V.get((x+a, y, z0+k), 'air') not in ('glass',) or abs(k) < 4: V[x+a, y, z0+k] = 'air'; NBT.pop((x+a, y, z0+k), None); ENT.pop((x+a, y, z0+k), None)
        for k in range(-3, 4):
            a = abs(k); up, out = ('south', 'north') if k < 0 else ('north', 'south')
            V[x, f+4-max(a, 1), z0+k] = stair(up, 'bottom') if a else 'smooth_quartz_slab[type=top,waterlogged=false]'
            if a in (1, 2): V[x, f+3-a, z0+k] = stair(out, 'top')
