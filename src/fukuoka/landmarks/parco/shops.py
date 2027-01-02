"""福岡パルコの店の中。館内の写真を見て、売っている物の種類がわかる形にした。
棚に並べる品物も、置く物も、ふつうのサバイバルで手に入る物だけ。実在の店の名前、マーク、キャラクターは作らない"""
import math
from fukuoka.landmarks.common import ENT, NBT, SIDE, V, col, fence, sign
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import BACK, around, side, uv
DYE = (0xF2F2EC, 0x1F2A44, 0x7A2E2E, 0x2B2B2B, 0xC9A66B, 0x4F6B4A, 0xD98CA5, 0x6E93B8)
wear = lambda kind: tuple((f'leather_{kind}', c) for c in DYE)
ITEMS = dict(clothes=tuple(x for p in zip(wear('chestplate'), wear('leggings')) for x in p), shoes=wear('boots'), goods=('clock', 'candle', 'painting', 'spyglass', 'flower_pot', 'pink_bundle', 'blue_bundle', 'compass'), books=('book', 'writable_book', 'book', 'paper', 'book', 'map'),
    beauty=('honey_bottle', 'glass_bottle', 'pink_dye', 'glass_bottle', 'red_dye', 'amethyst_shard'), character=('axolotl_bucket', 'yellow_bundle', 'pufferfish', 'turtle_egg', 'pink_bundle', 'slime_ball', 'cookie', 'light_blue_bundle'),
    music=tuple(f'music_disc_{n}' for n in ('cat', 'blocks', 'chirp', 'far', 'mall', 'mellohi', 'stal', 'strad', 'ward', 'wait', '13', '11')), instrument=('goat_horn', 'note_block', 'bell', 'goat_horn', 'stick', 'jukebox'), sports=('bow', 'snowball', 'fishing_rod', 'saddle', 'shield', 'slime_ball'),
    outdoor=('campfire', 'lantern', 'fishing_rod', 'compass', 'iron_axe', 'cooked_beef'), travel=('map', 'compass', 'paper', 'spyglass', 'map', 'clock'), crafts=('painting', 'item_frame', 'lantern', 'flower_pot', 'white_candle', 'clock'),
    sweets=('cookie', 'cake', 'pumpkin_pie', 'sweet_berries', 'honey_bottle', 'apple', 'melon_slice', 'dried_kelp'), bakery=('bread', 'cookie', 'bread', 'pumpkin_pie', 'cake', 'bread'))
WOOD = dict(clothes='birch', shoes='birch', goods='birch', books='oak', beauty='pale_oak', character='birch', music='pale_oak', instrument='oak', sports='birch', outdoor='spruce', travel='birch', crafts='oak', sweets='cherry', bakery='oak')
TIERS = dict(music=(1, 2, 3), books=(1, 2, 3), character=(2, 3), sweets=(2, 3), goods=(2, 3))      # 棚を付ける高さ。ほかは2だけ
WOOL = ('white', 'blue', 'gray', 'red', 'black', 'yellow', 'light_gray', 'green')

def shelf(x, y, z, facing, kind, n, wood=None):
    """壁の棚。品物を3つ並べる"""
    I = ITEMS[kind]; items = []
    for s in range(3):
        i = I[(n*3+s) % len(I)]; i, c = i if isinstance(i, tuple) else (i, None)
        items.append(f'{{Slot:{s}b,id:"minecraft:{i}",count:1' + (f',components:{{"minecraft:dyed_color":{c}}}' if c is not None else '')+'}')
    V[x, y, z] = f'{wood or WOOD[kind]}_shelf[facing={facing},powered=false,side_chain=unconnected,waterlogged=false]'; NBT[x, y, z] = '{Items:['+','.join(items)+']}'
def walls(L, r, kind, y):
    """壁ぎわ。下は木の箱、上は品物の棚"""
    n = 0
    for c in sorted(L.cells(r)):
        d = next((d for d in SIDE if side(c, d) in L.wall and V.get((side(c, d)[0], y+2, side(c, d)[1]), 'glass') not in ('glass', 'air', 'light_gray_stained_glass', 'sea_lantern')), None)
        if not d or not L.clear(c, 2): continue
        x, z = c; low = 1 in TIERS.get(kind, ())
        if kind == 'anime' and (x+z) % 5 == 0: continue
        if not low: V[x, y+1, z] = 'barrel[facing=up]' if kind in ('sweets', 'outdoor', 'bakery') else 'white_concrete' if kind in ('character', 'anime') else 'birch_planks' if kind in ('goods', 'sports', 'travel') else BOX_.get(kind, f'{WOOD[kind]}_planks')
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
LOOK = dict(anime=dict(dye=(0xFF5FA2, 0x3FA9F5, 0xFFD23F, 0x8E5BD6, 0x3DD68C, 0xF4F4F2, 0xE8453C), wool=('pink', 'light_blue', 'yellow', 'purple', 'lime', 'white'), fence='birch', base='smooth_quartz'),
    clothes=dict(dye=DYE, wool=WOOL, fence='spruce', base='smooth_quartz'),      # 服の色、ラックの色、ラックの木、台
    select=dict(dye=(0x1F2A44, 0xF2F2EC, 0x5B6142, 0xC9A66B, 0x6B6E73, 0x5A3B26, 0x4A6A8F), wool=('blue', 'white', 'green', 'brown', 'gray', 'light_gray'), fence='dark_oak', base='dark_oak'),      # 木の内装に、紺、白、カーキ、ベージュ
    mode=dict(dye=(0x141416, 0x1B1B1D, 0xF4F4F2, 0x141416, 0x2E2E31, 0x141416, 0x8A8A8C), wool=('black', 'black', 'gray', 'black', 'white', 'black'), fence='dark_oak', base='polished_blackstone'),      # 黒を多め
    natural=dict(dye=(0xF3EBDD, 0xD9A6B0, 0xA3B18A, 0xA9C4D6, 0xE3CFA8, 0xFFFFFF), wool=('white', 'pink', 'light_gray', 'light_blue', 'white', 'yellow'), fence='birch', base='birch'),
    street=dict(dye=(0xB02A2A, 0x1B1B1D, 0xE0B020, 0x2F6B3A, 0xD96A1E, 0x2A4FA0, 0xF2F2EC), wool=('red', 'black', 'yellow', 'green', 'orange', 'blue'), fence='spruce', base='brick'),
    girly=dict(dye=(0xE8C8C0, 0xF6EFE6, 0x1B1B1D, 0xC9B8A8, 0xA9C4D6, 0xD9A6B0), wool=('pink', 'white', 'magenta', 'black', 'white', 'pink'), fence='cherry', base='cherry'),
    dress=dict(dye=(0x1F2A44, 0xF2F2EC, 0x6B6E73, 0x5A3B26, 0xC9A66B, 0x2E2E31), wool=('blue', 'white', 'gray', 'brown', 'light_gray'), fence='dark_oak', base='dark_oak'),
    pink=dict(dye=(0xF2B6C6, 0xFFFFFF, 0xD98CA5, 0xE8D6F0, 0xBFE0E8), wool=('pink', 'white', 'magenta', 'light_blue', 'pink'), fence='cherry', base='cherry'),
    ruby=dict(dye=(0xA02838, 0x2B2B40, 0xC9A66B, 0x5B6142, 0xE8D8C0, 0x6A3A6A), wool=('red', 'purple', 'orange', 'green', 'white', 'brown'), fence='spruce', base='spruce'),
    elegant=dict(dye=(0xE3D5C0, 0xB8A48C, 0x1B1B1D, 0xF4F1EA, 0x8C7B6B, 0x2B3350), wool=('white', 'light_gray', 'brown', 'black', 'white', 'gray'), fence='pale_oak', base='smooth_quartz'),
    gal=dict(dye=(0x141416, 0xF4F4F2, 0xC08A4A, 0xA02030, 0x141416, 0x6A6A70), wool=('black', 'white', 'brown', 'red', 'black', 'gray'), fence='dark_oak', base='polished_blackstone'),
    rock=dict(dye=(0x8A1A22, 0x141416, 0xE8E0C8, 0x141416, 0x3A4A30, 0x8A1A22), wool=('red', 'black', 'red', 'green', 'black', 'yellow'), fence='dark_oak', base='polished_blackstone'),
    vintage=dict(dye=(0x3F5E8C, 0x8C4A2A, 0x7A6A40, 0xA83A2A, 0x5A3B26, 0xD8CDB0, 0x2F4A36), wool=('blue', 'brown', 'orange', 'green', 'red', 'light_gray'), fence='spruce', base='spruce'),      # デニムとチェックの古着
    tailor=dict(dye=(0x1C2336, 0x2E2E31, 0x55565C, 0x1C2336, 0x4A3A2C), wool=('blue', 'gray', 'black', 'gray', 'brown'), fence='dark_oak', base='dark_oak'),
    linen=dict(dye=(0xF1EADC, 0xCDBF9F, 0x3B4F73, 0x8A8F6A, 0xF1EADC, 0xA8A093), wool=('white', 'light_gray', 'blue', 'white', 'green', 'brown'), fence='oak', base='oak'),
    kimono=dict(dye=(0xB3202C, 0xE8B23A, 0x4A2F7A, 0xF0A8BC, 0x1F5F5A, 0xFFFFFF), wool=('red', 'yellow', 'purple', 'pink', 'cyan', 'white'), fence='bamboo', base='bamboo'),
    sports=dict(dye=(0x2A6FD0, 0xF2F2EC, 0xD03030, 0x1B1B1D, 0x38B050), wool=('light_blue', 'white', 'red', 'black', 'lime'), fence='spruce', base='smooth_quartz'))
for k_ in LOOK:
    if k_ not in ('clothes', 'sports', 'anime'): ITEMS[k_] = tuple((f'leather_{g}', c) for c in LOOK[k_]['dye'] for g in ('chestplate', 'leggings', 'chestplate')); TIERS[k_] = (2, 3)
ITEMS['anime'] = ('book', 'pink_bundle', 'music_disc_cat', 'painting', 'yellow_bundle', 'enchanted_book', 'name_tag', 'light_blue_bundle', 'music_disc_mall', 'amethyst_shard', 'purple_bundle', 'clock'); TIERS['anime'] = (1, 2, 3)
WOOD |= dict(anime='pale_oak', dress='dark_oak', pink='cherry', ruby='spruce', girly='birch', elegant='pale_oak', gal='pale_oak', rock='dark_oak', vintage='spruce', tailor='dark_oak', linen='oak', kimono='bamboo', select='dark_oak', mode='pale_oak', natural='birch', street='spruce'); BOX_ = dict(mode='gray_concrete', gal='black_concrete', rock='gray_concrete', pink='white_concrete', elegant='smooth_quartz', street='white_concrete')
ITEMS['small'] = ('clock', ('leather_boots', 0x5A3B26), 'spyglass', 'brown_bundle', ('leather_helmet', 0x1F2A44), 'compass', ('leather_boots', 0x141416), 'black_bundle', 'amethyst_shard')
def case(L, x, z, y, kind, wood):
    """ガラスのショーケース。木の箱の上に、ガラスごしに小物が見える。前に落とし戸を立てて、引き出しのように見せる"""
    if not all(L.clear((x+a, z+b), 0) for a in range(-1, 2) for b in range(-1, 4)): return False
    for a in (-1, 0, 1):
        V[x+a, y+1, z] = V[x+a, y+1, z+1] = f'{wood}_planks'; shelf(x+a, y+2, z, 'south', kind, a+1, wood); V[x+a, y+2, z+1] = 'glass'
        V[x+a, y+3, z] = 'ochre_froglight' if a == 0 else f'{wood}_planks'; V[x+a, y+3, z+1] = f'{wood}_slab[type=bottom]'; V[x+a, y+1, z+2] = f'{wood}_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]'
    return True
YAW = dict(south=0, west=90, north=180, east=-90)
def doll(x, y, z, yaw, kind, n):
    """防具立てに、染めた革の服を着せたマネキン。低い台に立てる。うでは、ふつうに作ると付かないので付けない"""
    D = LOOK[kind]['dye']; wear_ = lambda g, c: f'{{id:"minecraft:leather_{g}",count:1,components:{{"minecraft:dyed_color":{c}}}}}'; V[x, y+1, z] = f"{LOOK[kind]['base']}_slab[type=bottom]"
    eq = f"chest:{wear_('chestplate', D[n % len(D)])},legs:{wear_('leggings', D[(n*2+3) % len(D)])},feet:{wear_('boots', D[(n+1) % len(D)])}"+f",head:{wear_('helmet', D[(n+2) % len(D)] if n % 4 == 1 else 0xF4F4F2)}"
    ENT[x, y+1, z] = [f'kill @e[type=armor_stand,tag=fukuoka_mannequin,x={x},y={y+1},z={z},dx=0,dy=1,dz=0]', f'summon armor_stand {x+.5} {y+1.5} {z+.5} {{Rotation:[{yaw}f,0f],Tags:["fukuoka_mannequin"],equipment:{{{eq}}}}}']
def greens(L, r, y, kind):
    """すみに置く鉢植え"""
    n = 0
    for c in sorted(L.cells(r)):
        if n < 3 and L.clear(c, 1) and sum(t in L.wall for t in around(c, 2)) >= 7 and (c[0]*3+c[1]) % 5 == 0: V[c[0], y+1, c[1]] = 'decorated_pot[cracked=false,facing=north,waterlogged=false]' if kind in ('dress', 'elegant', 'tailor') else 'smooth_quartz'; V[c[0], y+2, c[1]] = 'potted_azalea_bush' if kind not in ('dress', 'elegant', 'tailor') else 'air'; n += 1
def poster(x, y, z, face, art):
    """縦2ブロックの絵を、壁や柱にかける。faceは絵の向き"""
    ENT[x, y, z] = [f'kill @e[type=painting,tag=fukuoka_poster,x={x},y={y},z={z},dx=0,dy=1,dz=0]', f'summon painting {x} {y} {z} {{Pos:[{x}d,{y}d,{z}d],block_pos:[I;{x},{y},{z}],facing:{dict(south=0, west=1, north=2, east=3)[face]}b,variant:"minecraft:{art}",Tags:["fukuoka_poster"]}}']
def anime(L, r, y):
    """アニメやマンガが好きな人の専門店。棚は品物でぎっしり、ガラスケースに色とりどりの衣装の人形、壁に絵。実在の作品やキャラクターは作らない"""
    n = 0
    for (x, z), i, j in spots(L, r, 4, 4, 2):
        if (i+j) % 3 == 0:                                                 # ガラスケースの人形
            doll(x, y, z, 90*((i+j*2) % 4)-90, 'anime', i*3+j)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if a or b: V[x+a, y+1, z+b] = V[x+a, y+2, z+b] = 'glass' if 0 in (a, b) else 'quartz_pillar[axis=y]'
        else:                                                              # 両面の棚
            for a in (-1, 0, 1):
                for q in (1, 2): shelf(x+a, y+q, z, 'north', 'anime', i+j+a+q+2); shelf(x+a, y+q, z+1, 'south', 'anime', i+j+a+q+5)
    for c in sorted(L.cells(r)):                                           # 壁の絵。棚のあいだの、あいた所
        for d in SIDE:
            w = side(c, d)
            if w in L.wall and all(V.get((w[0], y+t, w[1]), 'air') == 'white_concrete' for t in (1, 2)) and all(V.get((c[0], y+t, c[1])) == 'air' for t in (1, 2)) and (c[0], y+1, c[1]) not in ENT:
                poster(c[0], y+1, c[1], BACK[d], ('wanderer', 'graham', 'prairie_ride')[n % 3]); n += 1; break
def window(L, r, y, kind):
    """通路に面したガラスの内側に、外を向いたマネキンを3体まで"""
    n = 0; last = None
    for c in sorted(L.wall):
        if L.R.get(c) != r or V.get((c[0], y+1, c[1])) != 'glass' or n == 3 or last and math.dist(c, last) < 2.5: continue
        for d in SIDE:
            a, b = side(c, d), side(c, BACK[d])
            if a in L.R and L.R[a] != r and b in L.cells(r) and L.clear(b, 1): doll(*(b[0], y, b[1]), YAW[d], kind, n+c[0]); n += 1; last = c; break
def clothes(L, r, y):
    """ラックにかけた服、たたんだ服の台、マネキン、まん中の両面の棚。店の型(LOOK)ごとに色と木を変える"""
    kind = L.info[r][1]; p = LOOK[kind]; W, fe = p['wool'], p['fence']+'_fence'; show = kind != 'clothes'; door = L.ways.get(r, [((0, 0), 'south')])[0][0]
    if show: window(L, r, y, kind)
    if kind in ('select', 'tailor'):                                                   # 木の天井。灯りの所だけあける
        for x, z in L.cells(r):
            u, v = uv((x, z))
            if V.get((x, y+L.h, z)) == 'air' and (round(u) % 5, round(v) % 5) not in ((2, 2), (0, 0)): V[x, y+L.h, z] = 'spruce_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]'
    greens(L, r, y, kind)
    shown = not show
    for (x, z), i, j in spots(L, r, 3, 3):
        if not shown and i+j and case(L, x, z, y, 'small', 'dark_oak' if kind != 'natural' else 'birch'): shown = True; continue
        k = (i*3+j*5) % len(W); t = (i+j*2) % 4 if show else (i+j) % 3
        if t == 0:                                                         # ラック
            for a in (-1, 0, 1): V[x+a, y+1, z] = fence(fe, {'east', 'west'} if a == 0 else {'east'} if a < 0 else {'west'}); V[x+a, y+2, z] = f'{W[(k+a) % len(W)]}_wool'
        elif t == 1:                                                       # たたんだ服の台
            for a in (0, 1):
                for b in (0, 1): V[x+a, y+1, z+b] = f"{p['fence']}_slab[type=top]"; V[x+a, y+2, z+b] = f'{W[(k+a+b*2) % len(W)]}_carpet'
        elif not show: V[x, y+1, z] = fence('birch_fence', set()); V[x, y+2, z] = f'{W[k]}_wool'
        elif t == 2:                                                       # マネキン。口のほうを向く
            dx, dz = door[0]-x, door[1]-z; yaw = YAW[('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north']
            doll(x, y, z, yaw, kind, i*3+j)
            if kind == 'mode' and L.clear((x+1, z), 0): doll(x+1, y, z, yaw, kind, i*3+j+1)
            elif kind in ('select', 'linen'): V[x, y+1, z+1] = 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
        else:                                                              # 両面の棚
            for a in (0, 1):
                for q in (1, 2): shelf(x+a, y+q, z, 'north', kind, i+j+a+q); shelf(x+a, y+q, z+1, 'south', kind, i+j+a+q+3)
def tables(L, r, y, wood, tops):
    shown = L.info[r][1] not in ('goods', 'beauty', 'sweets', 'bakery', 'crafts')      # 1店に1つ、ショーケースを置く
    for (x, z), i, j in spots(L, r, 3, 3):
        if not shown and case(L, x, z, y, L.info[r][1], wood): shown = True; continue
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
        if L.R.get((x, z)) == r and V.get((x, y+1, z)) == 'glass' and V.get((x, y+2, z)) == 'glass' and any(L.info.get(L.R.get(side((x, z), d)), ('', ''))[1].startswith(('parco', 'one')) for d in SIDE):
            V[x, y+1, z] = dict(ramen='birch_planks', set_meal='oak_planks', sushi='bamboo_planks').get(k, 'dark_oak_planks'); V[x, y+3, z] = f'{a if (x+z) % 2 else b}_wool'
DO = dict(anime=anime, clothes=clothes, music=music, character=character, instrument=instrument, outdoor=outdoor, beauty=lambda L, r, y: tables(L, r, y, 'pale_oak', ('white_candle', 'potted_pink_tulip', 'pink_candle')), goods=lambda L, r, y: tables(L, r, y, 'birch', ('potted_fern', 'candle', 'flower_pot')), crafts=lambda L, r, y: tables(L, r, y, 'oak', ('potted_azalea_bush', 'lantern', 'potted_fern')),
    sports=clothes, **{k: clothes for k in LOOK if k not in ('clothes', 'sports', 'anime')}, travel=lambda L, r, y: tables(L, r, y, 'birch', ('potted_fern', 'blue_carpet')), books=lambda L, r, y: tables(L, r, y, 'oak', ('red_carpet', 'blue_carpet', 'white_carpet')), sweets=lambda L, r, y: tables(L, r, y, 'cherry', ('cake', 'candle_cake', 'potted_pink_tulip')), bakery=lambda L, r, y: tables(L, r, y, 'oak', ('cake', 'potted_fern')))
def island(L, r, y, kind, name):
    """壁のない島の売り場。まん中に両面の棚を1列。端に種類の札"""
    S = {c for c in L.cells(r) if L.clear(c, 0)}; kind = kind if kind in ITEMS and kind in WOOD else 'sweets'
    if not S: return
    X, Z = [c[0] for c in S], [c[1] for c in S]; flip = max(X)-min(X) > max(Z)-min(Z); ends = []
    for t in sorted({c[0] if flip else c[1] for c in S})[1:-1]:
        q = sorted(c for c in S if (c[0] if flip else c[1]) == t)
        if len(q) < 3: continue
        a, b = q[len(q)//2-1], q[len(q)//2]; f = ('north', 'south') if flip else ('west', 'east'); ends.append((a, b))
        for h in (1, 2): shelf(a[0], y+h, a[1], f[0], kind, t+h); shelf(b[0], y+h, b[1], f[1], kind, t+h+3)
    if ends:
        a, _ = ends[0]
        for h in (1, 2): V[a[0], y+h, a[1]] = f'{WOOD[kind]}_planks'; NBT.pop((a[0], y+h, a[1]), None)
        d = 'north' if flip else 'west'; o = side(a, d)
        if V.get((o[0], y+2, o[1])) == 'air': sign(o[0], y+2, o[1], f'oak_wall_sign[facing={d}]', name.split('/'))
def furnish(L, names={}):
    for r, (n, k, d) in L.info.items():
        if not L.cells(r): continue
        if k.endswith('_k'): island(L, r, L.y, k[:-2], names.get(r, '')); continue
        if k in DO: till(L, r, L.y); walls(L, r, 'shoes' if n.startswith('くつ') else k, L.y); DO[k](L, r, L.y)
        elif k in F.DO:
            F.DO[k](L, r)
            if k in F.FOOD: noren(L, r)
