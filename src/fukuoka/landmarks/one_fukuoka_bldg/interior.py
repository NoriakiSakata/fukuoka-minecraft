"""ワンビルの中。地下2階から7階。店の区画と種類、吹き抜け、エレベーターの場所は、公式のフロアマップ(2026年12月)から測った(maps.py)。
床の高さは外側の帯に合わせた推定。通路の木の天井、灰色の石の床、黒い鉄の柱、6階の白い石の壁と光の輪、5階の食堂の白黒の床と木の丸い飾りは、公式サイトの写真から。
店の中の棚や家具は、店の種類から想像したもの。店の名前、マーク、アート作品は作らない"""
import math
from fukuoka.landmarks.common import NB4, V, col, edge, sign
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import HOLES, LIGHTS, Level, around, box, lights, use
from fukuoka.landmarks.one_fukuoka_bldg import maps, rooms
from fukuoka.landmarks.parco import shops
from fukuoka.landmarks.parco.floors import elevator
FLOORS = (-10, -5, 0, 8, 13, 18, 24, 33, 38)                                # 地下2階から7階の床
NAME = {y: f'地下{-y//5}階' if y < 0 else f'{i-1}階' for i, y in enumerate(FLOORS)}
ROOF, STEEL, PALE, MARBLE = 'stripped_spruce_wood', 'gray_concrete', 'light_gray_concrete', 'smooth_quartz'
O, DIR = (2580.4, 593.4), (7, 24); _n = math.hypot(*DIR); DX, DZ = DIR[0]/_n, DIR[1]/_n      # build.py と同じ、北西の角と向き
LEN, WID, CUT = 96, 65, 16                                                # CUTは、北西の角の吹き放ちの大きさ
def uv(c): a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DX+b*DZ, a*DZ-b*DX
def at(u, v): return round(O[0]+u*DX+v*DZ-.5), round(O[1]+u*DZ-v*DX-.5)
VIEW = (*at(44, 20)[:1], 1, at(44, 20)[1], 160, -20)
tile = lambda u, v: 'smooth_stone' if math.floor(u) % 6 == 0 or math.floor(v) % 6 == 0 else 'polished_diorite'      # ゲーム画面では床が暗く沈むので、写真より1段明るい石にする
board = lambda u, v: 'stripped_spruce_wood' if math.floor(v*1.5) % 4 == 0 else 'stripped_oak_wood'      # 色のちがう板をならべた木の天井(4階の写真)
STYLES = {k: s | dict(hang=False, roof=s.get('roof', 'white_concrete')) for k, s in F.STYLES.items()}
STYLES |= {k: STYLES.get(k, {}) | q for k, q in rooms.LOOKS.items()}
STYLES |= {k+'_k': s | dict(walled=False, shop=False, roof=ROOF) for k, s in STYLES.items()}
STYLES['one'] = dict(floor=tile, wall=lambda u, v, t: STEEL if round(u+v) % 6 == 0 else MARBLE, walled=False, rail='glass', roof=ROOF, hang=False)
# エスカレーターの組。(床の並び, のぼり始めの位置, 進む向き, 横の始め)。場所はフロアマップから。北東の組は、斜めに建つ街のマスで幅がいるので、裏方の側へ約2.5m寄せた
BANKS = (((-10, -5), 20, 'u', 46.5), ((-5, 0), 20, 'u', 46.5), ((0, 8), 19, 'u', 46.5), ((8, 13), 20, 'u', 46.5), ((13, 18), 20, 'u', 46.5), ((0, 8), 18, 'v', 51.2), ((8, 13), 19, 'v', 51.2), ((13, 18), 19, 'v', 51.2), ((18, 24), 45, 'u', 7), ((24, 33), 45, 'u', 7))
LANE = ((0, .9, 'rail'), (.9, 2.2, 'up'), (2.2, 3.1, 'rail'), (3.1, 4.4, 'down'), (4.4, 5.3, 'rail')); WIDE = 5.3
def along(c, b):
    """エスカレーターの、のぼり始めからの距離と、横の位置"""
    (y, y2), s, d, t = b; u, v = uv(c); return (u-s, v-t) if d == 'u' else (v-s, u-t)
def near(bs): return lambda u, v: any(u0 <= u < u1 and v0 <= v < v1 for u0, v0, u1, v1 in bs)
def plan(y):
    """1つの階の割り付け。(部屋の並び, 裏方, 吹き抜け, 島の売り場の名前)"""
    A, solid, hole, names = [('', box(-9, -9, 199, 199), 'one', None)], [], [], {}
    for k, bs in maps.rooms(y):
        if k is None: solid.append(near(bs)); continue
        if k == 'void': hole.append(near(bs)); continue
        n, s = k; w = min(bs[0][2]-bs[0][0], bs[0][3]-bs[0][1]) if len(bs) == 1 else 9
        if w < 4.6 and s not in ('wc', 'foodhall', 'lounge'): names[len(A)] = n; n, s = '', s+'_k'
        A.append((n, near(bs), s, None))
    for b in BANKS:                                                        # エスカレーターの乗り場と降り場は、通路にする
        for q, lo, hi in ((b[0][0], -3.2, 2*(b[0][1]-b[0][0])+.2), (b[0][1], 0, 2*(b[0][1]-b[0][0])+3.4)):
            if q == y:
                s, t = b[1], b[3]; r = (s+lo, t-.6, s+hi, t+WIDE+.6) if b[2] == 'u' else (t-.6, s+lo, t+WIDE+.6, s+hi); A.append(('', box(*r), 'one', None)); solid = [lambda u, v, f=f, r=r: f(u, v) and not (r[0] <= u < r[2] and r[1] <= v < r[3]) for f in solid]
    return A, solid, hole, names
def seventh():
    """7階。西側は6階からの吹き抜けで、手すりごしに見下ろす。奥は小さな会社のための仕事場。フロアマップがないので、部屋の分け方は推定"""
    return [('', box(-9, -9, 199, 199), 'one', None), ('仕事場', box(4, 31, 32, 61), 'cowork', None), ('仕事場', box(34, 31, 62, 61), 'cowork', None), ('会議室', box(64, 31, 92, 61), 'meeting', None)], [], [box(-9, -9, 199, 20)], {}
KEEP = {}                                                                 # {床の高さ: エスカレーターや出入口で、物を置かないマス}
def build(T, corner):
    use(uv, at); KEEP.clear(); KEEP.update({y: set() for y in FLOORS}); S = T-edge(T); S = S-edge(S); cut = corner | {c for c in T if any((c[0]+a, c[1]+b) in corner for a, b in NB4)}; gate = {c for c in T if 47.6 < uv(c)[0] < 56.4 and uv(c)[1] < 7}      # 外側の枠とガラスは、いちばん外の2列
    L, names, rim = {}, {}, edge(S)
    for i, y in enumerate(FLOORS):
        use_ = S-cut-gate if -1 < y < 24 else S; top = (FLOORS+(43,))[i+1]; h = top-y-2; A, solid, hole, nm = plan(y) if y < 38 else seventh()
        void = {c for c in use_ if any(f(*uv(c)) for f in hole)}; fill = {c for c in use_ if any(f(*uv(c)) for f in solid)}-void
        l = L[y] = Level(y, h, A, STYLES, use_-fill, void, hall=True); names[y] = nm
        for c in void:                                                     # 吹き抜け。いちばん上の天井は、4階の床の下の木の板
            col(c, y-1, top-1, 'air')
            if top == 18: V[c[0], 17, c[1]] = 'ochre_froglight' if c[0] % 3 == 0 and c[1] % 3 == 0 else board(*uv(c))
        lit(l)
        for c in fill:                                                     # 裏方は、外から見える1列だけ壁を置く
            if any(n not in fill for n in around(c)):
                k = round(sum(uv(c))); col(c, y+1, y+h+1, STEEL if k % 6 == 0 else MARBLE)
        for c in sorted(l.wall):                                           # 裏方にはもう壁があるので、通路の側の壁をはずして、通路を広くする
            if not l.walled[l.R[c]] and l.info[l.R[c]][1] not in ('foodhall', 'fuku') and all((c[0]+a, c[1]+b) in l.R or (c[0]+a, c[1]+b) in fill for a, b in NB4): l.wall.discard(c); col(c, y+1, y+h, 'air')
        if y > 0:                                                          # 窓の内側の壁をはずして、外のガラスから光と景色を入れる
            for c in l.wall & rim:
                if all(l.R.get((c[0]+a, c[1]+b), l.R[c]) == l.R[c] for a, b in NB4) and l.info[l.R[c]][1] not in ('wc', 'event'):
                    for q in range(y+1, y+h+1): V[c[0], q, c[1]] = 'air'
    for c in corner:                                                       # 5階の食堂の床のうち、角の軒裏の上は、下から見える木のまま
        u, v = uv(c); V[c[0], 24, c[1]] = 'ochre_froglight' if round(u) % 4 == 2 and round(v) % 4 == 2 else 'stripped_acacia_wood'
    for b in BANKS: escalator(b, L)
    for c in S:                                                            # 6階の西側。7階の床がなく、天井まで高い
        if uv(c)[1] < 20: V[c[0], 42, c[1]] = 'ochre_froglight' if c[0] % 3 == 0 and c[1] % 3 == 0 else board(*uv(c))
    doors(T, L[0]); x, z = at(41.6, 22.5); elevator(x, z, 'east', FLOORS[:7], (1, 0, 1), True); steps(L)
    lift = set(HOLES)
    for y, l in L.items():
        HOLES.clear(); HOLES.update(KEEP[y] | (lift if y <= 24 else set())); shops.furnish(l, names[y]); rooms.furnish(l); rooms.robots(l); rooms.railcafe(l); rooms.more(l, names[y]); rooms.personal(l, names[y]); pillars(y, l)
    rooms.rings(at); lights()
    return L
def lit(l):
    """木の板の天井と、埋めた灯り。通路は2mおき、店は3mおき。ゲーム画面で見て、本物の写真の明るさに近づけた。吹き抜けのふちの床も光らせる"""
    LIGHTS[:] = [q for q in LIGHTS if q[1] != l.y+l.h]
    for c, r in l.R.items():
        if c in l.wall: continue
        n = 2 if not l.walled[r] else 3
        if l.styles[l.info[r][1]]['roof'] == ROOF: V[c[0], l.y+l.h+1, c[1]] = board(*uv(c))
        if c in l.rail: V[c[0], l.y, c[1]] = 'ochre_froglight'
        if c[0] % n == 0 and c[1] % n == 0: V[c[0], l.y+l.h+1, c[1]] = 'ochre_froglight' if l.info[r][1] not in rooms.COOL else 'sea_lantern'
def escalator(b, L):
    """斜めに建つ建物に合わせた、のぼりとくだり。ハーフブロックで2mごとに1m上がる(約27度。本物は30度が多い)。人の乗る幅は約1.3m"""
    (y, y2), s, d, t = b; n = y2-y; A = {c: along(c, b) for c in {at(*((s+i/2, t+j/2) if d == 'u' else (t+j/2, s+i/2))) for i in range(-8, n*4+10) for j in range(-3, 14)}}
    for c, (p, q) in A.items():
        x, z = c; i = math.floor(p); kind = next((k for a, e, k in LANE if a <= q < e), None)
        if kind is None or not -3 <= i < 2*n+3: continue
        KEEP[y].add(c); KEEP[y2].add(c)
        if i < 0 or i >= 2*n: continue
        h = y+1+i//2; foot = h if i % 2 else h-.5                          # 立つ面の高さ
        for k in range(h+1, h+4 if h+3 < y2-1 else max(y2, h+3)+1): V[x, k, z] = 'air'      # 頭の上をあける。上の階の床と天井もぬく
        if kind == 'rail':
            V[x, h, z] = PALE; V[x, h+1, z] = 'glass' if 0 < i < 2*n-1 else STEEL
            if h+1 < y2+1 and i >= 2*(n-4): V[x, y2+1, z] = 'glass'
        else:
            V[x, h, z] = 'smooth_stone' if i % 2 else 'smooth_stone_slab[type=bottom,waterlogged=false]'
            if i >= 2: V[x, h-1, z] = PALE if i % 2 else 'smooth_stone_slab[type=top,waterlogged=false]'
    for (p, h, to, up) in ((-1, y+2, y2, True), (2*n, y2+2, y, False)):    # 乗り場の札
        for q, w in ((1.5, 'のぼり' if up else '出口'), (3.7, '出口' if up else 'くだり')):
            if w == '出口': continue
            c = at(*((s+p, t+(0 if up else 4.9)) if d == 'u' else (t+(0 if up else 4.9), s+p))); V[c[0], h-1, c[1]] = STEEL; sign(c[0], h, c[1], f'oak_sign[rotation={(0 if up else 8) if d == "u" else (12 if up else 4)},waterlogged=false]', [w, NAME[to]+'へ'])
def doors(T, l):
    """1階の出入口。フロアマップの矢印の所に、ガラスの自動ドアのかわりに口をあける"""
    for u0, v0, u1, v1, y1 in ((49.2, 4, 54.8, 9, 4), (14.5, 5.5, 18.5, 12.5, 4), (8, 14.5, 13, 18.5, 4), (-1, 42.4, 4, 45.2, 3), (46, 61, 51.5, 66, 3), (12.5, 61, 17, 66, 3), (92, 19.4, 97, 21.6, 3)):
        for c in T:
            u, v = uv(c)
            if u0 <= u < u1 and v0 <= v < v1:
                if y1 == 4 and u0 > 40 and v > 6.5:                         # 正面の入口の上は、3階の高さまでガラス
                    for y in range(5, 17): V[c[0], y, c[1]] = ('glass' if y % 4 else STEEL) if V.get((c[0], y, c[1]), 'air') != 'air' else 'air'
                col(c, 1, y1, 'air'); V[c[0], 0, c[1]] = tile(u, v); l.wall.discard(c); KEEP[0].add(c)
def steps(L):
    """6階のロビーから7階へ上がる、幅の広い階段(公式サイトの写真)。場所は推定"""
    l = L[33]
    for c in l.R:
        u, v = uv(c); i = math.floor(u-34)
        if 15.6 <= v < 19.4 and 0 <= i < 5:
            for y in range(34, 34+i+1): V[c[0], y, c[1]] = 'polished_andesite'
            V[c[0], 34+i, c[1]] = 'polished_andesite_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'; KEEP[33].add(c)
        elif 15.6 <= v < 21.5 and 5 <= i < 8: V[c[0], 38, c[1]] = 'polished_andesite'; KEEP[38].add(c); KEEP[33].add(c); [V.__setitem__((c[0], y, c[1]), 'air') for y in (39, 40, 41)]
        elif 31 <= u < 34 and 15.6 <= v < 19.4: KEEP[33].add(c)
def pillars(y, l):
    """通路と広間の、黒い鉄の柱。8mおき(外側の柱と同じ)"""
    for u in range(8, 92, 8):
        for v in (13.5, 30, 46, 57):
            c = at(u, v); r = l.R.get(c)
            if r is None or l.walled[r] or c in l.void or not all(l.clear(n, 0) for n in around(c)): continue
            if any(n in l.wall or n not in l.R for n in around(c, 2)): continue        # 壁ぎわは、通り道をせまくするので立てない
            col(c, y+1, y+l.h, STEEL)
