"""ワンビルだけの部屋。食堂、フードホール、スカイロビー、花屋。色と形は公式サイトの写真から、席の数と並びは想像"""
import math
from fukuoka.landmarks.common import NBT, SIDE, V, col
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import BACK, around, side, uv
from fukuoka.landmarks.parco import shops
COOL = {'wc', 'beauty', 'sports', 'seminar', 'meeting', 'congress', 'travel', 'cowork'}      # 白い灯りの部屋
flat = F.flat; WOOD_ = 'stripped_oak_wood'
def weave(u, v):
    """食堂の床。黒と白の石を、たてよこに編んだ模様(写真)"""
    a, b = math.floor(u) % 6, math.floor(v) % 6; return 'polished_blackstone' if (a < 3) == (b < 3) and (a if a < 3 else b) % 3 != 1 else 'calcite'
LOOKS = dict(foodhall=dict(floor=lambda u, v: 'oak_planks' if math.floor(u) % 8 < 4 else 'smooth_sandstone', wall=lambda u, v, t: 'bricks' if t < 3 else 'stripped_oak_wood', walled=False, roof='gray_concrete', hang=False),
    fuku=dict(floor=weave, wall=lambda u, v, t: WOOD_ if round(u+v) % 5 else 'light_gray_terracotta', walled=False, roof=WOOD_, hang=False), lounge=dict(floor=lambda u, v: 'oak_planks' if math.floor(u) % 4 else 'stripped_oak_wood', wall='smooth_quartz', walled=False, roof='stripped_spruce_wood', hang=False),
    flower=dict(floor=flat('mossy_cobblestone'), wall='green_terracotta', walled=True, shop=True, hang=False, roof='white_concrete', head='stripped_oak_wood'), cowork=dict(floor=flat('gray_wool'), wall='smooth_quartz', walled=True, shop=True, hang=False, roof='stripped_spruce_wood', head='polished_deepslate'),
    congress=dict(floor=flat('gray_wool'), wall=lambda u, v, t: 'light_gray_concrete' if round(u+v) % 5 else 'gray_concrete', walled=True, wide=True, hang=False, roof='black_concrete'), event=dict(floor=flat('brown_wool'), wall=lambda u, v, t: 'stripped_dark_oak_wood' if t < 3 else 'smooth_sandstone', walled=True, wide=True, hang=False, roof='smooth_sandstone'))
LOOKS |= {k: dict(roof=r) for k, r in dict(ramen='stripped_oak_wood', sushi='stripped_birch_wood', set_meal='stripped_oak_wood', cafe='dark_oak_planks', outdoor='spruce_planks', books='stripped_spruce_wood', kimono='bamboo_planks', rock='gray_concrete', mode='gray_concrete', street='gray_concrete', sports='light_gray_concrete', crafts='stripped_oak_wood', select='oak_planks').items()}
STOOL = lambda w, d: f'{w}_stairs[facing={d},half=bottom,shape=straight,waterlogged=false]'
def set_(L, c, top, seat, n=2):
    """机1つと、向かい合う椅子"""
    x, z = c; y = L.y+1; cells = [(x+a, z) for a in range(-1, n)]
    if not all(L.clear(q, 1) for q in cells): return False
    for a in range(n-1): V[x+a, y, z] = top
    V[x-1, y, z] = STOOL(seat, 'west'); V[x+n-1, y, z] = STOOL(seat, 'east'); return True
def cells(L, r): return sorted(c for c in L.cells(r) if L.clear(c, 1))
def foodhall(L, r):
    """地下1階のフードホール。壁ぎわに厨房の屋台、まん中に机と長い台"""
    y = L.y; n = 0
    for c in cells(L, r):
        x, z = c; w = [d for d in SIDE if side(c, d) in L.wall or side(c, d) not in L.R]
        if w: V[x, y+1, z] = ('smoker[facing=south,lit=true]', 'barrel[facing=up]', 'smooth_quartz', 'furnace[facing=south,lit=true]', 'water_cauldron[level=3]')[(x+z*2) % 5]; continue
        near = [d for d in SIDE if side(c, d, 3) in L.wall]
        if near and L.clear(c, 1): V[x, y+1, z] = 'bricks' if (x+z) % 5 else 'air'; V[x, y+2, z] = ('air', 'lantern', 'air', 'potted_fern', 'cake')[(x+z) % 5] if (x+z) % 5 else 'air'
    for c in cells(L, r):
        if c[0] % 5 == 2 and c[1] % 3 == 1 and not any(side(c, d, k) in L.wall for d in SIDE for k in (1, 2, 3, 4)) and V[c[0], y+1, c[1]] == 'air': n += set_(L, c, 'oak_slab[type=top,waterlogged=false]', ('spruce', 'dark_oak', 'mangrove')[c[1] % 3], 2+(c[0] % 2))
    return n
def fuku(L, r):
    """5階の食堂。窓ぎわに長いソファ、まん中に石の机、奥の緑の壁に木の丸い板"""
    y = L.y; S = cells(L, r); us = [uv(c)[0] for c in S]; far = max(us); m = 0
    for c in L.wall:
        if L.R.get(c) != r: continue
        u, v = uv(c)
        if u > far-3 or v > 22:                                            # 緑の壁と、丸い板
            for t in range(1, L.h+1): V[c[0], y+t, c[1]] = 'moss_block' if (c[0]+c[1]*2+t*3) % 5 > 1 else ('stripped_birch_wood', 'stripped_oak_wood', 'smooth_sandstone')[(c[0]+t) % 3]
    for c in S:
        u, v = uv(c); x, z = c
        if any(side(c, d, 1) not in L.R for d in SIDE) and V[x, y+1, z] == 'air': V[x, y+1, z] = 'light_gray_wool'      # 窓ぎわのソファ
    for c in S:
        u, v = uv(c)
        if u > far-7 and V[c[0], y+1, c[1]] == 'air' and abs(u-(far-5)) < .6: V[c[0], y+1, c[1]] = 'stripped_oak_wood'; V[c[0], y+2, c[1]] = ('cake', 'air', 'flower_pot', 'air')[c[1] % 4]      # 料理を受け取るカウンター
        elif u > far-3 and V[c[0], y+1, c[1]] == 'air': V[c[0], y+1, c[1]] = ('smoker[facing=north,lit=true]', 'barrel[facing=up]', 'furnace[facing=north,lit=true]', 'water_cauldron[level=3]')[(c[0]+c[1]) % 4]
    for c in S:
        if c[0] % 5 == 1 and c[1] % 3 == 0 and uv(c)[0] < far-9 and V[c[0], y+1, c[1]] == 'air': m += set_(L, c, 'smooth_quartz_slab[type=top,waterlogged=false]', 'andesite', 3)
    return m
def lounge(L, r):
    """6階のスカイロビー。木の床に、机とソファと大きな鉢植え"""
    y = L.y; n = 0
    for c in cells(L, r):
        x, z = c
        if x % 9 == 4 and z % 7 == 3 and all(L.clear(q, 1) for q in around(c)): V[x, y+1, z] = 'polished_blackstone'; V[x, y+2, z] = V[x, y+3, z] = 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
        elif x % 5 == 1 and z % 3 == 1: n += set_(L, c, 'stripped_oak_wood' if z % 2 else 'oak_slab[type=top,waterlogged=false]', ('spruce', 'andesite')[z % 2], 2+(z % 2))
    return n
def flower(L, r):
    """花屋。段に並べた鉢と切り花"""
    y = L.y; P = ('potted_red_tulip', 'potted_pink_tulip', 'potted_white_tulip', 'potted_cornflower', 'potted_allium', 'potted_oxeye_daisy', 'potted_azalea_bush', 'potted_fern', 'potted_blue_orchid', 'potted_lily_of_the_valley')
    for i, c in enumerate(cells(L, r)):
        x, z = c
        if any(side(c, d) in L.wall for d in SIDE) or (x+z) % 4 == 0 and x % 3: V[x, y+1, z] = ('stripped_oak_wood', 'composter[level=7]', 'spruce_planks')[i % 3]; V[x, y+2, z] = P[(i*3) % len(P)]
def event(L, r):
    """宴会場。丸く囲む机"""
    for c in cells(L, r):
        x, z = c; y = L.y+1
        if x % 5 == 2 and z % 5 == 2 and all(L.clear(q, 1) for q in around(c, 2)):
            V[x, y, z] = 'white_wool'; V[x, y+1, z] = 'potted_white_tulip'
            for d, f in (('east', 'east'), ('west', 'west'), ('south', 'south'), ('north', 'north')): q = side(c, d); V[q[0], y, q[1]] = STOOL('birch', f)
def congress(L, r):
    """大ホール。白、灰色、黄緑の椅子が、前を向いて並ぶ(写真)"""
    S = cells(L, r); z0 = min(c[1] for c in S)
    for x, z in S:
        if z > z0+6 and z % 3 == 0 and x % 7: V[x, L.y+1, z] = STOOL(('smooth_quartz', 'andesite', 'bamboo', 'polished_blackstone')[(x*3+z) % 4], 'south')
        elif z0+2 < z < z0+4: V[x, L.y+1, z] = 'polished_blackstone_slab[type=bottom,waterlogged=false]'
DO = dict(foodhall=foodhall, fuku=fuku, lounge=lounge, flower=flower, event=event, congress=congress)
def furnish(L):
    for r, (n, k, d) in L.info.items():
        if k in DO and L.cells(r): DO[k](L, r)
def rings(at):
    """6階のロビーの天井から下がる、大きな光の輪(写真)"""
    for u, v in ((14, 10), (26, 10), (70, 11)):
        x, z = at(u, v)
        for a in range(-3, 4):
            for b in range(-3, 4):
                if 2.3 <= math.hypot(a, b) < 3.3 and V.get((x+a, 39, z+b), 'air') == 'air': V[x+a, 39, z+b] = 'ochre_froglight'
        for a, b in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
            for y in (40, 41):
                if V.get((x+a, y, z+b), 'air') == 'air': V[x+a, y, z+b] = 'iron_chain[axis=y,waterlogged=false]'
# 店の種類ごとの品物。棚に並べる物を、種類の名前で入れかえる
D_ = lambda g, *q: tuple((f'leather_{g}', c) for c in q)
GOODS = {'時計': ('clock', 'compass', 'clock', 'gold_ingot'), 'めがね': ('spyglass', 'glass_pane', 'amethyst_shard', 'spyglass'), 'かばん': ('brown_bundle', 'black_bundle', 'red_bundle', 'blue_bundle', 'white_bundle', 'green_bundle', 'yellow_bundle'), 'アクセサリー': ('diamond', 'emerald', 'gold_nugget', 'amethyst_shard', 'lapis_lazuli', 'gold_ingot'),
    '香水': ('glass_bottle', 'honey_bottle', 'experience_bottle', 'pink_petals', 'glass_bottle'), 'コスメ': ('pink_dye', 'glass_bottle', 'red_dye', 'honey_bottle', 'white_dye', 'pink_candle'), 'ヘアとビューティー': ('shears', 'glass_bottle', 'feather', 'honey_bottle'), 'くすり': ('glass_bottle', 'honey_bottle', 'paper', 'glistering_melon_slice', 'sugar'), 'コンタクトレンズ': ('glass_pane', 'glass_bottle', 'spyglass'),
    'くつ': D_('boots', 0x5A3B26, 0xF2F2EC, 0x141416, 0xB02A2A, 0x1F2A44, 0xC9A66B), 'くつした': D_('boots', 0xF2F2EC, 0xD98CA5, 0x6E93B8, 0xE8B23A, 0x4F6B4A), '走る人のくつと服': D_('boots', 0xE8453C, 0x3FA9F5, 0xF4F4F2, 0x3DD68C)+D_('chestplate', 0x1B1B1D, 0xFFD23F),
    '文房具': ('writable_book', 'feather', 'ink_sac', 'paper', 'name_tag', 'blue_dye', 'book'), '本': ('book', 'book', 'writable_book', 'enchanted_book', 'map', 'book'), 'ガラス食器': ('glass_bottle', 'glass', 'bowl', 'glass_bottle', 'glass_pane'), '日本の工芸品': ('bowl', 'bamboo', 'white_candle', 'decorated_pot', 'paper', 'flower_pot'), 'インテリア': ('lantern', 'flower_pot', 'clock', 'painting', 'white_candle', 'bowl'),
    'おみやげの小物': ('cookie', 'white_candle', 'pink_bundle', 'name_tag', 'flower_pot'), 'チョコレート': ('cocoa_beans', 'cookie', 'brown_dye', 'cookie', 'cake'), '和菓子': ('sweet_berries', 'pumpkin_pie', 'bamboo', 'cookie', 'pink_petals'), 'お米と食品': ('wheat', 'bowl', 'bread', 'egg', 'honey_bottle', 'dried_kelp', 'beetroot'), 'おそうざい': ('cooked_chicken', 'baked_potato', 'rabbit_stew', 'cooked_cod', 'bread'),
    'アウトドア': ('campfire', 'lantern', 'compass', 'iron_axe', 'fishing_rod', 'cooked_beef', 'lead'), '家族のロボット': ('light_blue_bundle', 'yellow_bundle', 'pink_bundle', 'slime_ball', 'white_bundle'), '荷物の受付': ('paper', 'chest', 'brown_bundle', 'string'), '服とくつのなおし': ('string', 'shears', 'leather', 'white_dye'), 'コンビニ': ('bread', 'apple', 'milk_bucket', 'cookie', 'paper', 'baked_potato', 'dried_kelp')}
WOODS = ('birch', 'oak', 'spruce', 'dark_oak', 'pale_oak', 'cherry', 'mangrove', 'acacia', 'bamboo')
def items(G, n):
    o = []
    for s in range(3):
        i = G[(n*3+s) % len(G)]; i, c = i if isinstance(i, tuple) else (i, None); o.append(f'{{Slot:{s}b,id:"minecraft:{i}",count:1'+(f',components:{{"minecraft:dyed_color":{c}}}' if c is not None else '')+'}')
    return '{Items:['+','.join(o)+']}'
def more(L, names):
    """窓や通路に囲まれて壁のない店は、棚が付かないので、ガラスの内側に低い棚、まん中に台を足す"""
    y = L.y
    for r, (n, k, d) in L.info.items():
        k = k.removesuffix('_k'); S = L.cells(r)
        if k in ('one', 'wc', 'foodhall', 'fuku', 'lounge', 'event', 'congress', 'seminar', 'meeting', 'cowork', 'flower') or not S: continue
        full = sum(V.get((c[0], y+t, c[1]), 'air') != 'air' for c in S for t in (1, 2, 3))/len(S); eat = k in F.FOOD
        if full >= (.3 if eat else .42): continue
        kind = k if k in shops.ITEMS and k in shops.WOOD else 'goods'; wood = WOODS[(r*5+y) % 9]; free = lambda c, q=0: L.clear(c, q) and V.get((c[0], y+1, c[1])) == 'air'
        if eat:
            for c in sorted(S):
                if c[0] % 4 == 1 and c[1] % 3 == 0: set_(L, c, FOODTOP.get(k, 'oak_slab[type=top,waterlogged=false]'), ('spruce', 'dark_oak', 'birch')[r % 3], 2)
            continue
        gate = L.door | {o for o, _ in L.ways.get(r, ())}; off = lambda c: all(math.dist(c, g) > 1.6 for g in gate)
        for i, c in enumerate(sorted(S)):
            w = next((d for d in SIDE if side(c, d) in L.wall or side(c, d) not in L.R), None); x, z = c
            if w and off(c) and free(c) and not any(V.get((n_[0], y+1, n_[1]), 'air').endswith(']') and n_ in S and n_ != c and '_stairs' in V.get((n_[0], y+1, n_[1]), '') for n_ in around(c)) and (i % 7 or len(S) < 30): shops.shelf(x, y+1, z, BACK[w], kind, i, wood)
        for c in sorted(S):
            x, z = c
            if off(c) and x % 3 == 0 and z % 3 == 1 and all(free(q) for q in around(c)) and not any(n_ in L.wall for n_ in around(c)):
                V[x, y+1, z] = f'{wood}_planks'; shops.shelf(x, y+2, z, ('south', 'north', 'east', 'west')[(x+z) % 4], kind, x+z, wood)
FOODTOP = dict(ramen='polished_blackstone_slab[type=top,waterlogged=false]', sushi='stripped_birch_wood', set_meal='spruce_slab[type=top,waterlogged=false]', cafe='smooth_quartz_slab[type=top,waterlogged=false]')
def personal(L, names):
    """店の種類の名前に合わせて、棚の品物を入れかえる"""
    for r, (n, k, d) in L.info.items():
        G = GOODS.get((n or names.get(r, '')).replace('/', ''))
        if not G: continue
        for x, z in L.cells(r):
            for t in (1, 2, 3):
                p = (x, L.y+t, z)
                if '_shelf[' in V.get(p, ''): NBT[p] = items(G, x+z*2+t)
RAILS = ('rail', 'powered_rail', 'iron_chain', 'stone_button', 'detector_rail', 'minecart', 'lever')
def railcafe(L):
    """地下2階の、電車の部品を使ったカフェ。壁の棚に線路と部品、天井から鎖とつり革。数と並びは想像"""
    for r, (n, k, d) in L.info.items():
        if not n.startswith('電車'): continue
        y = L.y; i = 0
        for c in sorted(L.cells(r)):
            x, z = c; w = next((d_ for d_ in SIDE if side(c, d_) in L.wall and V.get((side(c, d_)[0], y+2, side(c, d_)[1]), 'glass') not in ('glass', 'air')), None)
            if w and L.clear(c, 1) and V[x, y+1, z] == 'air': V[x, y+1, z] = 'gray_concrete'; shops.shelf(x, y+2, z, BACK[w], 'goods', i, 'dark_oak'); NBT[x, y+2, z] = items(RAILS, i); i += 1
            elif not w and x % 2 == 0 and z % 4 == 1 and V.get((x, y+3, z), 'air') == 'air' and V.get((x, y+4, z), 'air') not in ('air', 'ochre_froglight'): V[x, y+3, z] = 'iron_chain[axis=y,waterlogged=false]'      # つり革の列
def robots(L):
    """家族のロボットの店。目のある、丸い小さなロボットのような置き物を、台にならべる(実在の製品の形ではない)"""
    for r, (n, k, d) in L.info.items():
        if not n.startswith('家族'): continue
        for i, c in enumerate(sorted(c for c in L.cells(r) if L.clear(c, 1))):
            if c[0] % 2 == 0 and c[1] % 3 == 0 and V[c[0], L.y+1, c[1]] == 'air': V[c[0], L.y+1, c[1]] = ('white', 'yellow', 'pink', 'light_blue', 'orange')[i % 5]+'_wool'; V[c[0], L.y+2, c[1]] = ('white', 'brown', 'white', 'gray', 'white')[i % 5]+'_carpet'
