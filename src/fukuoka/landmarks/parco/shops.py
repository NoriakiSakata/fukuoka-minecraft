"""福岡パルコの店の中。館内の写真を見て、売っている物の種類がわかる形にした。
棚に並べる品物も、置く物も、ふつうのサバイバルで手に入る物だけ。実在の店の名前、マーク、キャラクターは作らない"""
import math
from fukuoka.landmarks.common import NBT, SIDE, V, col, fence
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import BACK, around, side, uv
DYE = (0xF2F2EC, 0x1F2A44, 0x7A2E2E, 0x2B2B2B, 0xC9A66B, 0x4F6B4A, 0xD98CA5, 0x6E93B8)
wear = lambda kind: tuple((f'leather_{kind}', c) for c in DYE)
ITEMS = dict(clothes=tuple(x for p in zip(wear('chestplate'), wear('leggings')) for x in p), shoes=wear('boots'), goods=('clock', 'candle', 'painting', 'spyglass', 'flower_pot', 'pink_bundle', 'blue_bundle', 'compass'), books=('book', 'writable_book', 'book', 'paper', 'book', 'map'),
    beauty=('honey_bottle', 'glass_bottle', 'pink_dye', 'glass_bottle', 'red_dye', 'amethyst_shard'), character=('axolotl_bucket', 'yellow_bundle', 'pufferfish', 'turtle_egg', 'pink_bundle', 'slime_ball', 'cookie', 'light_blue_bundle'),
    music=tuple(f'music_disc_{n}' for n in ('cat', 'blocks', 'chirp', 'far', 'mall', 'mellohi', 'stal', 'strad', 'ward', 'wait', '13', '11')), instrument=('goat_horn', 'note_block', 'bell', 'goat_horn', 'stick', 'jukebox'), sports=('bow', 'snowball', 'fishing_rod', 'saddle', 'shield', 'slime_ball'),
    outdoor=('campfire', 'lantern', 'fishing_rod', 'compass', 'iron_axe', 'cooked_beef'), travel=('map', 'compass', 'paper', 'spyglass', 'map', 'clock'), crafts=('painting', 'item_frame', 'lantern', 'flower_pot', 'white_candle', 'clock'),
    sweets=('cookie', 'cake', 'pumpkin_pie', 'sweet_berries', 'honey_bottle', 'apple', 'melon_slice', 'dried_kelp'), bakery=('bread', 'cookie', 'bread', 'pumpkin_pie', 'cake', 'bread'))
WOOD = dict(clothes='spruce', shoes='spruce', goods='birch', books='oak', beauty='pale_oak', character='birch', music='dark_oak', instrument='oak', sports='birch', outdoor='spruce', travel='birch', crafts='oak', sweets='cherry', bakery='oak')
TIERS = dict(music=(1, 2, 3), books=(1, 2, 3), character=(2, 3), sweets=(2, 3), goods=(2, 3))      # 棚を付ける高さ。ほかは2だけ
WOOL = ('white', 'blue', 'gray', 'red', 'black', 'yellow', 'light_gray', 'green')

def shelf(x, y, z, facing, kind, n):
    """壁の棚。品物を3つ並べる"""
    I = ITEMS[kind]; items = []
    for s in range(3):
        i = I[(n*3+s) % len(I)]; i, c = i if isinstance(i, tuple) else (i, None)
        items.append(f'{{Slot:{s}b,id:"minecraft:{i}",count:1' + (f',components:{{"minecraft:dyed_color":{c}}}' if c is not None else '')+'}')
    V[x, y, z] = f'{WOOD[kind]}_shelf[facing={facing},powered=false,side_chain=unconnected,waterlogged=false]'; NBT[x, y, z] = '{Items:['+','.join(items)+']}'
def walls(L, r, kind, y):
    """壁ぎわ。下は木の箱、上は品物の棚"""
    n = 0
    for c in sorted(L.cells(r)):
        d = next((d for d in SIDE if side(c, d) in L.wall and V.get((side(c, d)[0], y+2, side(c, d)[1]), 'glass') not in ('glass', 'air', 'light_gray_stained_glass', 'sea_lantern')), None)
        if not d or not L.clear(c, 2): continue
        x, z = c; low = 1 in TIERS.get(kind, ())
        if not low: V[x, y+1, z] = 'barrel[facing=up]' if kind in ('sweets', 'outdoor', 'bakery') else 'birch_planks' if kind in ('character', 'goods', 'sports', 'travel') else f'{WOOD[kind]}_planks'
        for t in TIERS.get(kind, (2,)): shelf(x, y+t, z, BACK[d], kind, n+t*2)
        n += 1
def spots(L, r, du, dv, gap=1):
    """部屋の中ほどの、物を置ける場所。duマスとdvマスおき"""
    S, u0, v0, u1, v1 = F.grid(L, r)
    for c in sorted(S):
        i, j = math.floor(uv(c)[0]-u0), math.floor(uv(c)[1]-v0)
        if i % du == du//2 and j % dv == dv//2 and i > 1 and j > 1 and all(L.clear(n, 1) and n not in L.wall for n in around(c, gap)): yield c, i//du, j//dv
def till(L, r, y):
    """奥のレジ"""
    S = L.cells(r); far = max(sorted(S), key=lambda c: min((math.dist(c, o) for o, _ in L.ways.get(r, ())), default=0)); q = [c for c in around(far, 2) if L.clear(c, 1) and math.dist(c, far) < 2.3]
    q = sorted(q)[:1] and [c for c in ((sorted(q)[0][0]+k, sorted(q)[0][1]) for k in range(3)) if c in S and L.clear(c, 1)]
    for i, c in enumerate(q): V[c[0], y+1, c[1]] = 'smooth_quartz'; V[c[0], y+2, c[1]] = 'heavy_core' if i == 1 else 'air'
def clothes(L, r, y):
    """ラックにかけた服、たたんだ服の台、服を着せた人の形"""
    for (x, z), i, j in spots(L, r, 4, 4):
        k = (i*3+j*5) % 8
        if (i+j) % 3 == 0:                                                 # ラック
            for a in (-1, 0, 1): V[x+a, y+1, z] = fence('spruce_fence', {'east', 'west'} if a == 0 else {'east'} if a < 0 else {'west'}); V[x+a, y+2, z] = f'{WOOL[(k+a) % 8]}_wool'
        elif (i+j) % 3 == 1:                                               # たたんだ服の台
            for a in (0, 1):
                for b in (0, 1): V[x+a, y+1, z+b] = 'spruce_slab[type=top]'; V[x+a, y+2, z+b] = f'{WOOL[(k+a+b*2) % 8]}_carpet'
        else: V[x, y+1, z] = fence('birch_fence', set()); V[x, y+2, z] = f'{WOOL[k]}_wool'
def tables(L, r, y, wood, tops):
    for (x, z), i, j in spots(L, r, 4, 4):
        for a in (0, 1): V[x+a, y+1, z] = f'{wood}_slab[type=top]'; V[x+a, y+2, z] = tops[(i*2+j+a) % len(tops)]
def music(L, r, y):
    """レコードを立てて入れる箱の列と、試しに聞く台"""
    for (x, z), i, j in spots(L, r, 4, 3, 1):
        for a in (-1, 0, 1): V[x+a, y+1, z] = 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]' if (i+j) % 4 else 'jukebox'; V[x+a, y+2, z] = ('black', 'red', 'yellow', 'white')[(i+j+a) % 4]+'_carpet'
def character(L, r, y):
    """大きなぬいぐるみと、明るい色の台"""
    big = None
    for (x, z), i, j in spots(L, r, 5, 5):
        if big is None:                                                    # 耳のある、大きなうさぎ(実在のキャラクターではない)
            big = x, z; V[x, y+1, z] = V[x+1, y+1, z] = 'pink_wool'; V[x, y+2, z] = V[x+1, y+2, z] = 'white_wool'; V[x, y+3, z] = V[x+1, y+3, z] = fence('birch_fence', set()); continue
        for a in (0, 1): V[x+a, y+1, z] = ('pink', 'light_blue', 'yellow')[(i+j) % 3]+'_concrete'; V[x+a, y+2, z] = ('yellow', 'lime', 'orange', 'white')[(i+j+a) % 4]+'_wool' if a == 0 else 'potted_azalea_bush'
def instrument(L, r, y):
    """グランドピアノと、ドラムの組"""
    for (x, z), i, j in spots(L, r, 5, 5):
        if (i+j) % 2: V[x, y+1, z] = V[x+1, y+1, z] = V[x+1, y+1, z+1] = 'polished_blackstone_slab[type=top]'; V[x-1, y+1, z] = 'dark_oak_stairs[facing=west]'
        else: V[x, y+1, z] = 'note_block'; V[x+1, y+1, z] = 'red_concrete'; V[x+1, y+2, z] = 'smooth_quartz_slab[type=bottom]'; V[x, y+1, z+1] = 'water_cauldron[level=3]'
def outdoor(L, r, y):
    """三角のテントと、火のついていないたき火"""
    for (x, z), i, j in spots(L, r, 7, 6, 2):
        for b in (0, 1, 2):
            V[x-1, y+1, z+b] = 'green_wool'; V[x+1, y+1, z+b] = 'green_wool'; V[x, y+2, z+b] = 'green_wool'
        V[x, y+1, z+2] = 'orange_carpet'; V[x, y+1, z-2] = 'campfire[lit=false]'
def noren(L, r):
    """食べ物の店の前。腰の高さの板と、入口の上に下がる布"""
    y = L.y; k = L.info[r][1]; a, b = dict(ramen=('orange', 'blue'), sushi=('white', 'red'), set_meal=('green', 'white'), cafe=('brown', 'brown'))[k]
    for x, z in sorted(L.wall):
        if L.R.get((x, z)) == r and V.get((x, y+1, z)) == 'glass' and V.get((x, y+2, z)) == 'glass' and any(L.info.get(L.R.get(side((x, z), d)), ('', ''))[1].startswith('parco') for d in SIDE):
            V[x, y+1, z] = 'spruce_planks' if k != 'cafe' else 'dark_oak_planks'; V[x, y+3, z] = f'{a if (x+z) % 2 else b}_wool'
DO = dict(clothes=clothes, music=music, character=character, instrument=instrument, outdoor=outdoor, beauty=lambda L, r, y: tables(L, r, y, 'pale_oak', ('white_candle', 'potted_pink_tulip', 'pink_candle')), goods=lambda L, r, y: tables(L, r, y, 'birch', ('potted_fern', 'candle', 'flower_pot')), crafts=lambda L, r, y: tables(L, r, y, 'oak', ('potted_azalea_bush', 'lantern', 'potted_fern')),
    sports=clothes, travel=lambda L, r, y: tables(L, r, y, 'birch', ('potted_fern', 'blue_carpet')), books=lambda L, r, y: tables(L, r, y, 'oak', ('red_carpet', 'blue_carpet', 'white_carpet')), sweets=lambda L, r, y: tables(L, r, y, 'cherry', ('cake', 'candle_cake', 'potted_pink_tulip')), bakery=lambda L, r, y: tables(L, r, y, 'oak', ('cake', 'potted_fern')))
def furnish(L):
    for r, (n, k, d) in L.info.items():
        if not L.cells(r): continue
        if k in DO: till(L, r, L.y); walls(L, r, 'shoes' if n.startswith('くつ') else k, L.y); DO[k](L, r, L.y)
        elif k in F.DO:
            F.DO[k](L, r)
            if k in F.FOOD: noren(L, r)
