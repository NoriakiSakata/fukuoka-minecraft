"""部屋の型ごとの色と、家具や売り場。店の名前とマークは出さない。種類(服、本、雑貨、食べ物)がわかる物を置く"""
import math
from fukuoka.landmarks.inside.engine import BACK, side, uv
from fukuoka.landmarks.common import SIDE, V, col
stripe = lambda u, v: 'polished_granite' if math.floor(v) % 4 < 2 else 'smooth_quartz'      # 吹き抜けの写真の、灰色がかった桃色と白の帯
flat = lambda b: lambda u, v: b
wood = lambda a, b: lambda u, v: a if (math.floor(u)//2+math.floor(v)//2) % 2 else b
panel = lambda low, high: lambda u, v, t: low if t == 1 else high
WHITE, CREAM = 'white_concrete', 'smooth_quartz'
STYLES = dict(mall=dict(floor=stripe, wall=WHITE, walled=False), plain=dict(floor=flat('polished_andesite'), wall=WHITE, walled=False), carpet=dict(floor=flat('light_gray_concrete'), wall=WHITE, walled=False),
    comm=dict(floor=flat('smooth_sandstone'), wall='orange_terracotta', walled=False, roof='white_terracotta'), gallery=dict(floor=wood('dark_oak_planks', 'spruce_planks'), wall=CREAM, walled=True, roof='black_concrete'), hallway=dict(floor=flat('smooth_sandstone'), wall=CREAM, walled=False),
    meeting=dict(floor=flat('light_gray_concrete'), wall=panel('birch_planks', WHITE), walled=True), seminar=dict(floor=flat('light_gray_concrete'), wall=panel('dark_oak_planks', WHITE), walled=True), congress=dict(floor=flat('light_gray_terracotta'), wall=lambda u, v, t: 'stripped_oak_wood' if t < 5 else WHITE, walled=True, wide=True),
    practice=dict(floor=wood('birch_planks', 'oak_planks'), wall=WHITE, walled=True), info=dict(floor=flat('cyan_terracotta'), wall=panel('spruce_planks', CREAM), walled=True, wide=True), office=dict(floor=flat('light_gray_concrete'), wall=WHITE, walled=True, wide=True),
    lift=dict(floor=flat('smooth_stone'), wall='light_gray_concrete', walled=True), wc=dict(floor=flat('polished_diorite'), wall='calcite', walled=True), crafts=dict(floor=flat('dark_oak_planks'), wall=CREAM, walled=True, shop=True), event=dict(floor=wood('oak_planks', 'birch_planks'), wall=lambda u, v, t: 'stripped_oak_wood' if t < 4 else WHITE, walled=True, wide=True, roof='black_concrete'),
    foyer=dict(floor=flat('polished_granite'), wall=CREAM, walled=True, wide=True))
for n, f, w in (('clothes', 'birch_planks', WHITE), ('goods', 'smooth_quartz', CREAM), ('books', 'spruce_planks', CREAM), ('sweets', 'smooth_quartz', 'white_terracotta'), ('ramen', 'dark_oak_planks', 'red_terracotta'), ('sushi', 'spruce_planks', 'stripped_oak_wood'), ('set_meal', 'oak_planks', 'white_terracotta'), ('cafe', 'dark_oak_planks', 'brown_terracotta'), ('bakery', 'oak_planks', 'smooth_sandstone'), ('beauty', 'polished_diorite', WHITE), ('character', 'birch_planks', 'yellow_terracotta'), ('music', 'gray_concrete', 'yellow_terracotta'), ('sports', 'light_gray_concrete', WHITE), ('outdoor', 'spruce_planks', 'green_terracotta'), ('travel', 'light_gray_concrete', WHITE), ('instrument', 'oak_planks', 'brown_terracotta')):
    STYLES[n] = dict(floor=flat(f), wall=w, walled=True, shop=True)
# 服の店の型。(床, 壁, 正面の上の帯)。実際の店の写真を見て決めた(福岡パルコのビームス、タワーレコード、Ruby's、スナイデルなど。ほかは同じブランドの別の店)
for n, f, w, h in (('select', lambda u, v: ('oak_planks', 'oak_planks', 'birch_planks')[math.floor(u) % 3], 'oak_planks', 'white_concrete'), ('dress', lambda u, v: 'light_gray_concrete' if math.floor(u) % 3 == 0 or math.floor(v) % 3 == 0 else 'calcite', WHITE, 'white_concrete'), ('mode', flat('smooth_stone'), 'gray_concrete', 'black_concrete'),
    ('natural', flat('birch_planks'), WHITE, WHITE), ('street', flat('light_gray_concrete'), WHITE, 'red_concrete'), ('girly', flat('birch_planks'), 'white_terracotta', 'white_terracotta'), ('pink', lambda u, v: ('pink_concrete', 'white_concrete')[(math.floor(u)+math.floor(v)) % 2], 'pink_terracotta', 'pink_concrete'),
    ('elegant', flat('calcite'), 'smooth_quartz', 'smooth_sandstone'), ('gal', flat('gray_concrete'), 'black_concrete', 'black_concrete'), ('rock', flat('oak_planks'), 'light_gray_concrete', 'gray_concrete'), ('vintage', flat('spruce_planks'), 'stripped_spruce_wood', 'dark_oak_planks'), ('ruby', flat('polished_diorite'), 'red_terracotta', 'red_terracotta'),
    ('tailor', flat('dark_oak_planks'), 'gray_terracotta', 'dark_oak_planks'), ('linen', flat('smooth_sandstone'), 'white_terracotta', 'stripped_oak_wood'), ('kimono', flat('bamboo_planks'), 'red_terracotta', 'gold_block')):
    STYLES[n] = dict(floor=f, wall=w, walled=True, shop=True, head=h)
STYLES['anime'] = dict(floor=flat('light_gray_concrete'), wall=WHITE, walled=True, shop=True, head='blue_concrete')
tile = lambda u, v: 'polished_diorite' if math.floor(u) % 6 == 0 or math.floor(v) % 6 == 0 else 'smooth_quartz'
STYLES['character']['floor'] = lambda u, v: ('light_blue_concrete', 'white_concrete', 'orange_concrete', 'white_concrete')[(math.floor(u)+math.floor(v)*3) % 4]      # 市松模様
STYLES |= dict(parco=dict(floor=tile, wall=WHITE, walled=False, rail='glass'), parco_b1=dict(floor=lambda u, v: 'polished_granite' if math.floor(u) % 4 == 0 else 'terracotta', wall='smooth_sandstone', walled=False, rail='glass'),
    cowork=dict(floor=flat('oak_planks'), wall=WHITE, walled=True, shop=True), yoga=dict(floor=flat('birch_planks'), wall=panel('birch_planks', WHITE), walled=True))
chair = lambda w, d: f'{w}_stairs[facing={d}]'      # 背もたれのある側がd
FOOD = dict(ramen=('dark_oak', 'red_concrete'), sushi=('birch', 'stripped_oak_wood'), set_meal=('oak', 'spruce_planks'), cafe=('dark_oak', 'bricks'))
RACK = dict(clothes=('white_wool', 'blue_wool', 'red_wool', 'gray_wool', 'yellow_wool'), goods=('potted_fern', 'flower_pot', 'candle', 'lantern'), books=('bookshelf',), sweets=('honeycomb_block', 'pink_wool', 'white_wool'), bakery=('honeycomb_block', 'smooth_sandstone'), beauty=('potted_azalea_bush', 'pink_wool', 'candle'), crafts=('flower_pot', 'potted_fern', 'candle', 'blue_wool'),
    character=('pink_wool', 'yellow_wool', 'light_blue_wool', 'lime_wool', 'white_wool'), music=('jukebox', 'note_block', 'black_wool', 'jukebox'), sports=('orange_wool', 'white_wool', 'black_wool', 'lime_wool'), outdoor=('green_wool', 'lantern', 'orange_wool', 'composter'), travel=('blue_wool', 'potted_fern', 'white_wool'), instrument=('note_block', 'black_wool', 'jukebox', 'note_block'))

def grid(L, r):
    S = L.cells(r); us, vs = [uv(c)[0] for c in S], [uv(c)[1] for c in S]
    return S, min(us, default=0), min(vs, default=0), max(us, default=0), max(vs, default=0)
def shop(L, r, kind):
    """壁ぎわの棚と、真ん中の平台、奥のレジ"""
    S, u0, v0, u1, v1 = grid(L, r); y = L.y; goods = RACK[kind]; far = max(S, key=lambda c: min((math.dist(c, o) for o, _ in L.ways.get(r, ())), default=0))
    for c in sorted(S):
        if not L.clear(c, 2): continue
        u, v = uv(c); x, z = c; i = round(u)+round(v)*3; edge_ = any(side(c, d) in L.wall and V.get((side(c, d)[0], y+1, side(c, d)[1])) != 'glass' for d in SIDE)
        if math.dist(c, far) < 3: continue
        if edge_: V[x, y+1, z] = 'barrel' if kind != 'books' else 'bookshelf'; V[x, y+2, z] = goods[i % len(goods)] if i % 4 else 'air'
        elif math.floor(u-u0) % 5 in (2, 3) and math.floor(v-v0) % 4 == 2: V[x, y+1, z] = 'birch_planks' if kind != 'crafts' else 'dark_oak_planks'; V[x, y+2, z] = goods[(i*7) % len(goods)]
    for d in ('east', 'west'):
        c = side(far, d)
        if L.clear(c): V[c[0], y+1, c[1]] = 'smooth_quartz'
    if L.clear(far): V[far[0], y+1, far[1]] = 'smooth_quartz'; V[far[0], y+2, far[1]] = 'heavy_core'
def eat(L, r, kind):
    """手前に2人がけの席、奥に厨房とカウンター"""
    S, u0, v0, u1, v1 = grid(L, r); y = L.y; w, counter = FOOD[kind]; deep = sorted(S, key=lambda c: -min(math.dist(c, o) for o, _ in L.ways.get(r, (((0, 0), 0),)))); cook = set(deep[:max(8, len(S)//7)])
    for c in cook:
        x, z = c; rim = any(side(c, d) in S and side(c, d) not in cook for d in SIDE); wall = any(side(c, d) in L.wall for d in SIDE)
        if rim: V[x, y+1, z] = counter
        elif wall: V[x, y+1, z] = ('smoker[facing=south,lit=false]', 'barrel', 'smooth_quartz', 'water_cauldron[level=3]')[(x*3+z) % 4]
    for c in sorted(S-cook):
        u, v = math.floor(uv(c)[0]-u0), math.floor(uv(c)[1]-v0); x, z = c
        if z % 3 == 1 and x % 5 == 0 and all(L.clear(n, 1) and n not in cook for n in (c, side(c, 'east'), side(c, 'west'))) and not any((n[0], y+1, n[1]) in V and V[n[0], y+1, n[1]] != 'air' for n in (side(c, 'north'), side(c, 'south'))):
            V[x, y+1, z] = f'{w}_slab[type=top]'; V[x-1, y+1, z] = chair(w, 'west'); V[x+1, y+1, z] = chair(w, 'east')
def classroom(L, r, front='north', desk='smooth_quartz_slab[type=top]', seat='polished_blackstone', skip=()):
    """前を向いて並ぶ長机と椅子。frontは前のある側"""
    S, u0, v0, u1, v1 = grid(L, r); y = L.y; a, b = SIDE[front]; m = (u0+u1)/2 if a == 0 else (v0+v1)/2; n = 0
    for x, z in sorted(S-set(skip)):
        u, v = uv((x, z)); k = (z if b else x) % 3; across = abs((u if b else v)-m); d = (v-v0 if b < 0 else v1-v if b else u-u0 if a < 0 else u1-u)
        if d < 3.5 or across < .8 or not L.clear((x, z), 1): continue
        if k == (1 if b+a < 0 else 1): V[x, y+1, z] = desk
        elif k == (2 if b+a < 0 else 0) and V.get((x+a, y+1, z+b)) != 'air': V[x, y+1, z] = chair(seat, BACK[front]); n += 1
    boards = [c for c in L.wall if any(side(c, d) in S for d in SIDE) and (uv(c)[1] < v0+.6 if b < 0 else uv(c)[1] > v1-.6 if b > 0 else uv(c)[0] < u0+.6 if a < 0 else uv(c)[0] > u1-.6) and abs((uv(c)[0] if b else uv(c)[1])-m) < 2.6]
    for x, z in boards:
        for t in (2, 3): V[x, y+t, z] = 'white_wool'
    return n
def round_table(L, r):
    """ロの字に並べた会議の机"""
    S, u0, v0, u1, v1 = grid(L, r); mu, mv = (u0+u1)/2, (v0+v1)/2; y = L.y
    for c in S:
        u, v = uv(c); q = max(abs(u-mu)/max(1, (u1-u0)/2-2), abs(v-mv)/max(1, (v1-v0)/2-2))
        if .55 < q <= .9 and L.clear(c): V[c[0], y+1, c[1]] = 'smooth_quartz_slab[type=top]'
def exhibit(L, r, frame=('blue_glazed', )):
    """展示。白い仕切りの壁に、色の面で表した絵"""
    S, u0, v0, u1, v1 = grid(L, r); y = L.y; art = ('light_blue_terracotta', 'yellow_terracotta', 'red_terracotta', 'lime_terracotta', 'cyan_terracotta', 'orange_terracotta')
    for c in S:
        u, v = uv(c); i = math.floor(u-u0), math.floor(v-v0)
        if i[1] % 7 == 3 and i[0] % 8 in (2, 3, 4, 5) and L.clear(c, 2): col(c, y+1, y+3, WHITE); V[c[0], y+2, c[1]] = art[(i[0]//2+i[1]) % 6]
    for c in L.wall:
        if any(side(c, d) in S for d in SIDE) and round(uv(c)[0]+uv(c)[1]) % 4 < 2 and V.get((c[0], y+2, c[1])) == CREAM: V[c[0], y+2, c[1]] = art[(round(uv(c)[0]+uv(c)[1])//4) % 6]
def library(L, r):
    """チラシやパンフレットの棚と、机、案内のカウンター"""
    S, u0, v0, u1, v1 = grid(L, r); y = L.y
    for c in S:
        u, v = uv(c)
        if not L.clear(c, 2): continue
        if any(side(c, d) in L.wall for d in SIDE): col(c, y+1, y+2, 'bookshelf')
        elif math.floor(u-u0) % 6 == 3 and math.floor(v-v0) % 4 == 2: V[c[0], y+1, c[1]] = 'oak_slab[type=top]'
def piano(L, r):
    """グランドピアノと、壁の鏡"""
    S, *_ = grid(L, r); y = L.y; c = min((c for c in S if all(L.clear(n) for n in (c, side(c, 'east'), side(c, 'south'), (c[0]+1, c[1]+1), side(c, 'west')))), key=lambda c: sum(math.dist(c, q) for q in S), default=None)
    if c:
        for n in (c, side(c, 'east'), (c[0]+1, c[1]+1)): V[n[0], y+1, n[1]] = 'polished_blackstone_slab[type=top]'
        s = side(c, 'south'); V[s[0], y+1, s[1]] = 'polished_blackstone_slab[type=top]'; w = side(c, 'west'); V[w[0], y+1, w[1]] = 'dark_oak_stairs[facing=west]'
def restroom(L, r):
    S, *_ = grid(L, r)
    for c in sorted(S):
        if L.clear(c, 1) and any(side(c, d) in L.wall for d in SIDE) and (c[0]+c[1]) % 2: V[c[0], L.y+1, c[1]] = 'water_cauldron[level=3]' if c[0] % 3 == 0 else 'smooth_quartz_stairs[facing=south]'
def desks(L, r):
    """窓口のカウンターと、待つ人の椅子"""
    S, u0, v0, u1, v1 = grid(L, r)
    for c in S:
        u, v = uv(c); i = math.floor(v-v0)
        if not L.clear(c, 2) or u0+1.5 > u: continue
        if i == 4: V[c[0], L.y+1, c[1]] = 'birch_planks' if u < u1-2 else 'air'
        elif i > 6 and i % 3 == 0 and math.floor(u-u0) % 6 < 4: V[c[0], L.y+1, c[1]] = 'warped_slab[type=bottom]'
def yoga(L, r):
    """床に並べたマット"""
    for c in sorted(L.cells(r)):
        if L.clear(c, 1) and c[0] % 3 == 0 and c[1] % 4 < 2: V[c[0], L.y+1, c[1]] = ('lime_carpet', 'light_blue_carpet', 'pink_carpet')[c[0]//3 % 3]
DO = dict(yoga=yoga, cowork=lambda L, r: classroom(L, r, desk='oak_slab[type=top]'), gallery=exhibit, practice=piano, wc=restroom, info=library, office=desks, seminar=classroom, meeting=classroom) | {k: (lambda L, r, k=k: shop(L, r, k)) for k in RACK} | {k: (lambda L, r, k=k: eat(L, r, k)) for k in FOOD}
def furnish(L):
    for r, (n, k, d) in L.info.items():
        if k in DO and L.cells(r): DO[k](L, r)
