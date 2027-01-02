"""店ごとの種類、色、品物。公式サイトの98店のページ(説明と写真)を1つずつ見て決めた(2027年1月)。店の名前、ロゴ、文字、人の顔は作らず、種類だけを札に書く。
写真に店の正面しか写っていない店の、奥の様子は推定。写真がロゴや商品だけの店(DISHの印)は、内装も推定"""
from fukuoka.landmarks.common import SIDE, V
from fukuoka.landmarks.inside import furnish as F
from fukuoka.landmarks.inside.engine import BACK, side
from fukuoka.landmarks.parco import shops
wood, white, grey, tile, dark = 'oak_planks', 'polished_diorite', 'smooth_stone', 'light_gray_concrete', 'dark_oak_planks'
boots = lambda *c: tuple(('leather_boots', k) for k in c); hats = lambda *c: tuple(('leather_helmet', k) for k in c)
# 品物の型: (棚に並べる品物, 台の上に置く物, 棚の木)
WARES = dict(
    shoes=(boots(0x141416, 0x5A3B26, 0xF4F4F2, 0x8C4A2A, 0x1F2A44, 0x6B6E73), ('gray_carpet', 'brown_carpet', 'white_carpet'), 'birch'),
    bag=(('brown_bundle', 'red_bundle', 'black_bundle', 'orange_bundle', 'blue_bundle', 'pink_bundle', 'green_bundle', 'white_bundle'), ('brown_wool', 'black_wool', 'red_wool', 'orange_wool'), 'oak'),
    satchel=(('red_bundle', 'black_bundle', 'pink_bundle', 'blue_bundle', 'brown_bundle', 'light_blue_bundle'), ('red_wool', 'black_wool', 'pink_wool', 'blue_wool'), 'birch'),                 # ランドセル
    hat=(hats(0x5A3B26, 0x1F2A44, 0x8C4A2A, 0xC9A66B, 0x141416, 0x4A6A8F), ('brown_carpet', 'blue_carpet', 'gray_carpet'), 'spruce'), wig=(hats(0x3A2418, 0x141416, 0x7A4A28, 0x5A3B26), ('brown_carpet', 'pink_candle'), 'pale_oak'),
    umbrella=(('red_mushroom', 'warped_fungus', 'brown_mushroom', 'crimson_fungus', 'blue_orchid', 'pink_tulip'), ('potted_red_mushroom', 'potted_warped_fungus', 'potted_brown_mushroom', 'potted_crimson_fungus'), 'birch'),      # かさの形の、きのこ
    knife=(('iron_sword', 'shears', 'iron_axe', 'stone_sword', 'iron_hoe', 'shears'), ('grindstone[face=floor,facing=north]', 'smithing_table', 'red_carpet'), 'dark_oak'),
    jewel=(('diamond', 'emerald', 'amethyst_shard', 'gold_ingot', 'diamond', 'prismarine_crystals'), ('white_candle', 'small_amethyst_bud[facing=up,waterlogged=false]', 'glass'), 'pale_oak'),
    gold=(('gold_ingot', 'golden_helmet', 'raw_gold', 'bell', 'gold_nugget', 'golden_apple'), ('bell[attachment=floor,facing=north,powered=false]', 'gold_block', 'yellow_carpet'), 'dark_oak'),
    watch=(('clock', 'diamond', 'clock', 'compass', 'gold_ingot', 'clock'), ('glass', 'candle', 'white_carpet'), 'oak'), glasses=(('spyglass', 'glass_bottle', 'spyglass', 'glass_pane', 'spyglass'), ('glass', 'white_carpet', 'light_gray_carpet'), 'birch'),
    phone=(('recovery_compass', 'comparator', 'name_tag', 'repeater', 'redstone', 'echo_shard'), ('black_carpet', 'light_weighted_pressure_plate[power=0]', 'white_carpet'), 'pale_oak'),
    book=(('book', 'enchanted_book', 'book', 'writable_book', 'paper', 'book'), ('red_carpet', 'light_blue_carpet', 'yellow_carpet', 'lime_carpet'), 'oak'), pen=(('feather', 'paper', 'ink_sac', 'writable_book', 'brush', 'red_dye'), ('white_carpet', 'light_blue_carpet', 'pink_carpet'), 'birch'),
    map=(('map', 'globe_banner_pattern', 'paper', 'compass', 'spyglass', 'map'), ('cartography_table', 'light_blue_carpet', 'green_carpet'), 'oak'), art=(('painting', 'item_frame', 'brush', 'painting', 'blue_dye', 'glow_item_frame'), ('potted_fern', 'white_carpet'), 'spruce'),
    cloth=(('white_wool', 'string', 'red_wool', 'shears', 'blue_wool', 'yellow_wool'), ('loom[facing=north]', 'red_wool', 'light_blue_wool', 'white_wool', 'purple_wool'), 'oak'),
    drug=(('honey_bottle', 'glass_bottle', 'white_dye', 'potion', 'glistering_melon_slice', 'pink_dye'), ('white_carpet', 'light_blue_carpet', 'potted_azalea_bush'), 'pale_oak'),
    contact=(('glass_bottle', 'light_blue_dye', 'glass_pane', 'water_bucket', 'ender_eye'), ('light_blue_carpet', 'white_carpet', 'glass'), 'pale_oak'),
    fruit=(('apple', 'melon_slice', 'sweet_berries', 'glow_berries', 'golden_apple', 'carrot'), ('melon', 'pumpkin', 'hay_block[axis=y]', 'melon'), 'oak'),
    tea=(('dried_kelp', 'green_dye', 'glass_bottle', 'bamboo', 'honey_bottle', 'flower_pot'), ('green_carpet', 'flower_pot', 'potted_bamboo', 'lime_carpet'), 'spruce'),
    snack=(('cookie', 'pumpkin_pie', 'bread', 'honey_bottle', 'cookie', 'cake'), ('cake[bites=0]', 'white_carpet', 'red_carpet'), 'cherry'), fish=(('bread', 'cookie', 'cooked_cod', 'bread'), ('smoker[facing=south,lit=false]', 'brown_carpet'), 'dark_oak'),      # 鯛焼き
    local=(('apple', 'cooked_salmon', 'potion', 'wheat', 'dried_kelp', 'baked_potato', 'honey_bottle'), ('barrel[facing=up]', 'hay_block[axis=y]', 'red_carpet', 'lantern[hanging=false]'), 'spruce'), egg=(('egg', 'cooked_chicken', 'chicken', 'egg', 'feather'), ('hay_block[axis=y]', 'white_carpet'), 'oak'),
    yogurt=(('milk_bucket', 'sweet_berries', 'honey_bottle', 'cookie', 'snowball'), ('cake[bites=0]', 'light_blue_carpet', 'white_carpet'), 'pale_oak'), fancy=(('slime_ball', 'yellow_bundle', 'pink_bundle', 'cookie', 'name_tag', 'turtle_egg'), ('yellow_wool', 'pink_wool', 'light_blue_wool', 'yellow_carpet'), 'birch'),
    under=((('leather_chestplate', 0xF2B6C6), ('leather_leggings', 0xFFFFFF), ('leather_chestplate', 0xE8D6F0), ('leather_chestplate', 0xBFE0E8)), ('pink_carpet', 'white_carpet', 'light_blue_carpet'), 'cherry'), conv=(('bread', 'cookie', 'potion', 'paper', 'milk_bucket', 'honey_bottle', 'baked_potato'), ('white_carpet', 'green_carpet', 'light_blue_carpet'), 'pale_oak'))
# 服の店。LOOKの型を、そのまま使うか、色を変えて使う
SILK = dict(shops.LOOK['elegant'], dye=(0x6B3FA0, 0x2F8F5A, 0xB3202C, 0x2A4FA0, 0xF0A8BC, 0x141416), wool=('purple', 'green', 'red', 'blue', 'pink', 'black'))
CASUAL = dict(shops.LOOK['natural'], dye=(0x9CC9B0, 0xF3EBDD, 0x5B6142, 0xB79AD0, 0x1B1B1D), wool=('lime', 'white', 'green', 'purple', 'light_gray'), fence='spruce', base='spruce')
BEIGE = dict(shops.LOOK['elegant'], dye=(0xC08A4A, 0xF1E6D2, 0xA8703A, 0xE3CFA8, 0x6B6E73), wool=('brown', 'white', 'orange', 'light_gray', 'white'))
NAVY = dict(shops.LOOK['tailor'], dye=(0x2A3B5C, 0x8A8A8C, 0x5A6A40, 0x3F5E8C, 0x6A4A2C), wool=('blue', 'gray', 'green', 'light_gray', 'brown'))
ROBIN = dict(shops.LOOK['clothes'], dye=(0x8A1A32, 0x3A5A80, 0x141416, 0xC9B8A8, 0xD03030), wool=('red', 'blue', 'black', 'light_gray', 'white', 'purple'), fence='spruce', base='smooth_quartz')
LOOKS = dict(mare=shops.LOOK['mode'], dark=shops.LOOK['mode'], silk=SILK, rene=shops.LOOK['dress'], okuman=BEIGE, kimono=shops.LOOK['kimono'], casual=CASUAL, plum=shops.LOOK['street'], reimei=shops.LOOK['dress'], used=shops.LOOK['vintage'], suit=NAVY, morimoto=BEIGE, robin=ROBIN, london=shops.LOOK['vintage'])
EAT = dict(burger=('dark_oak', 'red_terracotta'), miso=('oak', 'birch_planks'), udon=('dark_oak', 'smooth_sandstone'), coffee=('dark_oak', 'bricks'), old=('dark_oak', 'dark_oak_planks'), diner=('birch', 'bricks'), kama=('oak', 'stripped_oak_wood'), bar=('spruce', 'polished_blackstone'), retro=('spruce', 'dark_oak_planks'), sushi=('birch', 'stripped_oak_wood'), don=('dark_oak', 'red_concrete'), gyoza=('dark_oak', 'red_concrete'))
SEAT = dict(burger='cafe', miso='set_meal', udon='set_meal', coffee='cafe', old='set_meal', diner='set_meal', kama='set_meal', bar='cafe', retro='cafe', sushi='sushi', don='ramen', gyoza='ramen')
S = lambda label, kind, floor, wall, band, upper, awning=None, out=None, cloth=None: dict(label=label, kind=kind, floor=floor, wall=wall, band=band, upper=upper, awning=awning, out=out, cloth=cloth)      # awning=通りに出たひさし out=店の前の台 cloth=のれん
ROWS = [      # (東西の範囲, 南北の範囲, 東からの店の並び)
    ((84.5, 117.4), (-21, -7.5), (                                          # 北通り① 北側
        S('鯛焼き', 'fish', dark, 'dark_oak_planks', 'black_concrete', 'black_concrete', out='barrel'), S('金と/宝石', 'gold', tile, 'white_concrete', 'white_concrete', 'smooth_quartz'), S('服', 'mare', white, 'white_concrete', 'black_concrete', 'black_concrete', out='rack'), S('地図の/雑貨', 'map', wood, 'white_concrete', 'light_gray_concrete', 'light_gray_concrete'),
        S('みそ汁', 'miso', wood, 'birch_planks', 'brown_concrete', 'spruce_planks', cloth='white'), S('服', 'dark', grey, 'gray_concrete', 'gray_concrete', 'polished_deepslate'), S('絹の服', 'silk', white, 'smooth_quartz', 'purple_concrete', 'white_terracotta', out='rack'))),
    ((84.5, 121.5), (.1, 10.5), (                                           # 北通り① 南側
        S('薬局', 'drug', white, 'white_concrete', 'cyan_concrete', 'cyan_terracotta', out='box'), S('めがね', 'glasses', tile, 'smooth_sandstone', 'brown_terracotta', 'brown_terracotta', out='box'), S('服と/小物', 'hat', white, 'white_concrete', 'green_concrete', 'green_concrete', out='rack'), S('本', 'book', white, 'white_concrete', 'white_concrete', 'smooth_quartz', out='book'), S('かばん', 'bag', wood, 'bricks', 'purple_terracotta', 'terracotta', out='box'))),
    ((84.5, 121.5), (10.5, 20.8), (                                         # 南通り④ 北側
        S('携帯電話', 'phone', white, 'white_concrete', 'white_concrete', 'glass'), S('紳士服', 'suit', wood, 'white_concrete', 'brown_concrete', 'smooth_quartz'), S('古着', 'used', dark, 'black_concrete', 'black_concrete', 'light_gray_concrete', out='rack'), S('ウィッグ', 'wig', white, 'white_concrete', 'blue_concrete', 'blue_terracotta'), S('文房具/と和紙', 'pen', wood, 'white_concrete', 'smooth_sandstone', 'green_terracotta', out='book'))),
    ((84.5, 121.5), (29.3, 41), (                                           # 南通り④ 南側
        S('ハンバー/ガー', 'burger', grey, 'gray_concrete', 'light_gray_concrete', 'light_gray_concrete'), S('めがね', 'glasses', white, 'white_concrete', 'green_terracotta', 'gray_concrete'), S('くつ', 'shoes', wood, 'white_concrete', 'white_concrete', 'smooth_quartz', out='shoe'), S('携帯電話', 'phone', white, 'lime_concrete', 'lime_concrete', 'lime_concrete'), S('カフェ', 'coffee', dark, 'bricks', 'gray_terracotta', 'gray_terracotta'))),
    ((41, 70.6), (-21, -7.5), (                                             # 北通り② 北側
        S('ハンバー/ガー', 'burger', wood, 'smooth_sandstone', 'red_concrete', 'red_terracotta'), S('下着', 'under', wood, 'white_concrete', 'white_concrete', 'light_gray_concrete', out='rack'), S('かばん', 'bag', 'terracotta', 'orange_terracotta', 'light_gray_concrete', 'light_gray_concrete', out='box'), S('くつ', 'shoes', white, 'smooth_sandstone', 'white_concrete', 'light_blue_concrete', out='shoe'), S('着物', 'kimono', dark, 'dark_oak_planks', 'black_concrete', 'light_gray_terracotta', out='rack'), S('きれいめ/の服', 'okuman', 'polished_granite', 'smooth_sandstone', 'smooth_quartz', 'brown_terracotta'))),
    ((46, 70.6), (.1, 10.5), (                                              # 北通り② 南側
        S('きれいめ/の服', 'rene', white, 'smooth_quartz', 'black_concrete', 'black_concrete'), S('ランドセル', 'satchel', 'birch_planks', 'white_concrete', 'red_concrete', 'white_concrete', out='box'), S('和菓子', 'snack', white, 'smooth_quartz', 'oak_planks', 'white_concrete', out='box'), S('レジの/相談', 'office', grey, 'terracotta', 'white_concrete', 'white_concrete'), S('服', 'casual', wood, 'bricks', 'smooth_quartz', 'bricks', out='rack'))),
    ((19.5, 41), (-22, -7), (                                               # 北通り③ 北側
        S('うどん', 'udon', dark, 'smooth_sandstone', 'smooth_quartz', 'dark_oak_planks', cloth='white'), S('くすり', 'drug', white, 'white_concrete', 'red_concrete', 'red_concrete', out='box'), S('コンタクト', 'contact', tile, 'white_concrete', 'light_blue_concrete', 'white_concrete', out='box'), S('くだもの', 'fruit', wood, 'smooth_sandstone', 'light_gray_terracotta', 'white_terracotta', out='fruit'), S('コーヒー', 'coffee', wood, 'smooth_quartz', 'black_concrete', 'smooth_quartz', awning='yellow'))),
    ((22.2, 46), (.1, 10.5), (                                              # 北通り③ 南側
        S('かさ', 'umbrella', wood, 'white_concrete', 'white_concrete', 'smooth_quartz', out='umbrella'), S('服と/生地', 'cloth', grey, 'light_gray_concrete', 'smooth_quartz', 'light_gray_concrete', out='rack'), S('ギャラ/リー', 'gallery_', 'stripped_dark_oak_wood', 'white_concrete', 'white_concrete', 'white_concrete'), S('額と絵', 'frame', wood, 'white_concrete', 'black_concrete', 'smooth_quartz'), S('くつ', 'shoes', wood, 'white_concrete', 'smooth_quartz', 'smooth_quartz', awning='blue', out='shoe'))),
    ((-.5, 19.5), (-22.5, -7), (                                            # 北通り⑦ 北側
        S('和食', 'old', dark, 'dark_oak_planks', 'dark_oak_planks', 'mud_bricks', cloth='white'), S('服', 'plum', white, 'white_concrete', 'red_concrete', 'red_terracotta', out='rack'), S('輸入品', 'reimei', 'polished_granite', 'smooth_sandstone', 'black_concrete', 'granite', out='rack'), S('食堂', 'diner', wood, 'bricks', 'gray_concrete', 'gray_concrete', cloth='yellow'))),
    ((-.5, 19.2), (.1, 10.5), (                                             # 北通り⑦ 南側
        S('宝石', 'jewel', tile, 'smooth_quartz', 'white_concrete', 'white_concrete'), S('釜めし', 'kama', wood, 'smooth_quartz', 'dark_oak_planks', 'dark_oak_planks', cloth='white'), S('輸入品', 'reimei', 'birch_planks', 'smooth_sandstone', 'black_concrete', 'light_gray_terracotta', awning='black'), S('東北の/食品', 'local', dark, 'birch_planks', 'black_concrete', 'stripped_birch_wood', out='box'))),
    ((46, 70.6), (10.5, 20.8), (                                            # 南通り⑤ 北側
        S('本と/文房具', 'book', wood, 'smooth_sandstone', 'gray_concrete', 'light_gray_concrete', out='book'), S('コーヒー', 'coffee', dark, 'dark_oak_planks', 'black_concrete', 'smooth_quartz'), S('革ぐつ', 'shoes', 'birch_planks', 'stripped_oak_wood', 'smooth_quartz', 'smooth_quartz'), S('ぼうし', 'hat', wood, 'terracotta', 'white_concrete', 'white_concrete', out='rack'), S('交流の/広場', 'hiraku', 'stripped_oak_wood', 'white_concrete', 'white_concrete', 'smooth_quartz'))),
    ((22.2, 46), (10.5, 20.8), (                                            # 南通り⑥ 北側
        S('くつ', 'shoes', grey, 'light_gray_concrete', 'polished_deepslate', 'polished_andesite', out='shoe'), S('時計と/宝石', 'watch', wood, 'stripped_oak_wood', 'bricks', 'bricks'), S('服', 'robin', wood, 'smooth_sandstone', 'smooth_quartz', 'light_gray_concrete', out='rack'), S('歯医者', 'dentist', white, 'white_concrete', 'lime_concrete', 'white_concrete'), S('雑貨', 'fancy', white, 'yellow_concrete', 'yellow_concrete', 'white_concrete', out='box'))),
    ((-.5, 19.2), (10.5, 20.8), (                                           # 南通り⑦ 北側
        S('コーヒー', 'coffee', wood, 'bricks', 'orange_terracotta', 'gray_terracotta'), S('お茶', 'tea', dark, 'spruce_planks', 'dark_oak_planks', 'bricks', out='tea'), S('卵と/とり肉', 'egg', grey, 'white_concrete', 'brown_concrete', 'mud_bricks', out='box'), S('東北の/食品', 'local', dark, 'birch_planks', 'black_concrete', 'black_concrete', out='box'))),
    ((37, 70.6), (29.3, 40), (                                              # 南通り⑤ 南側
        S('喫茶店', 'retro', dark, 'dark_oak_planks', 'dark_oak_planks', 'spruce_planks'), S('刃物', 'knife', wood, 'red_concrete', 'black_concrete', 'light_gray_concrete'), S('古着と/小物', 'london', dark, 'dark_oak_planks', 'red_concrete', 'smooth_sandstone', awning='red', out='rack'), S('回転/ずし', 'sushi', wood, 'birch_planks', 'blue_concrete', 'light_gray_terracotta', cloth='green'), S('服', 'morimoto', 'birch_planks', 'white_concrete', 'white_concrete', 'white_concrete'), S('ランドセル', 'satchel', 'birch_planks', 'white_concrete', 'magenta_concrete', 'white_concrete', out='box'), S('中古の/スマホ', 'phone', white, 'white_concrete', 'red_concrete', 'white_concrete', out='box'))),
    ((22.2, 37), (29.3, 40), (                                              # 南通り⑥ 南側
        S('どんぶり', 'don', dark, 'gray_concrete', 'black_concrete', 'black_concrete'), S('CDと/音楽', 'music_', grey, 'black_concrete', 'red_concrete', 'white_concrete', out='book'), S('ヨーグ/ルト', 'yogurt', white, 'white_concrete', 'blue_concrete', 'white_concrete', awning='stripe'))),
    ((-.5, 5.5), (29.3, 34.6), (S('コンビニ', 'conv', white, 'white_concrete', 'green_concrete', 'light_gray_concrete'),)),      # 南通り⑦ 南側。まん中は社員食堂への入口
    ((8.5, 19.2), (29.3, 34.6), (S('くつ', 'shoes', white, 'white_concrete', 'light_gray_concrete', 'light_gray_concrete', out='shoe'), S('立ち食い/ずし', 'sushi', dark, 'gray_concrete', 'black_concrete', 'black_concrete', cloth='white'))),
    ((10, 19.2), (34.6, 41), (S('ギョーザ', 'gyoza', wood, 'bricks', 'black_concrete', 'smooth_sandstone'),))]      # 天神サザン通りに口がある
TABLE = [s for _, _, K in ROWS for s in K]
def key(i): return f'shin{i}'
def register(styles):
    """店ごとの型を、家具を置く道具に加える"""
    for i, s in enumerate(TABLE):
        k, n = s['kind'], key(i); food = k in EAT; styles[n] = dict(floor=lambda u, v, b=s['floor']: b, wall=s['wall'], walled=True, shop=True, lamp='lantern[hanging=true]' if food else 'end_rod[facing=down]', roof='smooth_quartz', head=s['band'])
        if k in WARES:
            items, tops, w = WARES[k]; shops.ITEMS[n], shops.WOOD[n], shops.TIERS[n] = items, w, (1, 2, 3) if k in ('book', 'pen', 'drug', 'conv', 'map') else (2, 3); shops.DO[n] = lambda L, r, y, w=w, tops=tops: stands(L, r, y, w, tops)
        elif k in LOOKS:
            shops.LOOK[n] = LOOKS[k]; shops.ITEMS[n] = tuple((f'leather_{g}', c) for c in LOOKS[k]['dye'] for g in ('chestplate', 'leggings', 'chestplate')); shops.TIERS[n] = (2, 3); shops.WOOD[n] = 'dark_oak' if k in ('kimono', 'used', 'london', 'dark') else 'birch'; shops.DO[n] = shops.clothes
        elif food: F.FOOD[n] = EAT[k]; F.DO[n] = lambda L, r, k=n: F.eat(L, r, k)
        elif k == 'music_': shops.ITEMS[n], shops.WOOD[n], shops.TIERS[n] = shops.ITEMS['music'], 'pale_oak', (1, 2, 3); shops.DO[n] = shops.music
        else: F.DO[n] = dict(gallery_=gallery, frame=gallery, dentist=dentist, office=office, hiraku=hiraku)[k]
def unregister():
    for i in range(len(TABLE)):
        for d in (shops.ITEMS, shops.WOOD, shops.TIERS, shops.DO, shops.LOOK, F.FOOD, F.DO): d.pop(key(i), None)
def stands(L, r, y, w, tops):
    """品物の台。長さ2mの台を、間をあけて並べる"""
    for (x, z), i, j in shops.spots(L, r, 3, 3):
        for a in (0, 1):
            t = tops[(i*2+j+a) % len(tops)]; full = t.split('[')[0] in ('melon', 'pumpkin', 'hay_block', 'barrel', 'smoker', 'smithing_table', 'cartography_table', 'loom')
            if full and a == 0: V[x+a, y+1, z] = t
            else: V[x+a, y+1, z] = f'{w}_slab[type=top,waterlogged=false]' if not full else f'{w}_planks'; V[x+a, y+2, z] = t if not full else 'air'
def pictures(L, r, step, arts=('wanderer', 'graham', 'prairie_ride')):
    """壁に、マイクラの絵を間をあけてかける"""
    n = 0
    for c in sorted(L.cells(r)):
        for d in SIDE:
            w = side(c, d)
            if w in L.wall and all(V.get((w[0], L.y+t, w[1])) == 'white_concrete' for t in (1, 2, 3)) and all(V.get((c[0], L.y+t, c[1])) == 'air' for t in (1, 2, 3)) and (c[0]+c[1]) % step == 0: shops.poster(c[0], L.y+2, c[1], BACK[d], arts[n % 3]); n += 1; break
def gallery(L, r):
    """絵をかざる部屋。額の店(frame)は、絵を多めにかけ、額の台を置く"""
    i = int(L.info[r][1][4:]); frame = TABLE[i]['kind'] == 'frame'; pictures(L, r, 2 if frame else 3)
    for (x, z), a, b in shops.spots(L, r, 4, 4): V[x, L.y+1, z] = 'crafting_table' if frame else 'dark_oak_slab[type=bottom,waterlogged=false]'
def dentist(L, r):
    for (x, z), a, b in shops.spots(L, r, 4, 4): V[x, L.y+1, z] = 'smooth_quartz_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'; V[x+1, L.y+1, z] = 'water_cauldron[level=3]'
def office(L, r):
    """レジの会社の相談所。灰色の受付の台と、大きな植物"""
    for (x, z), a, b in shops.spots(L, r, 5, 4):
        for q in (0, 1): V[x+q, L.y+1, z] = 'smooth_stone'; V[x+q, L.y+2, z] = 'black_carpet' if q else 'air'
    for c in sorted(L.cells(r))[::17]:
        if L.clear(c, 1): V[c[0], L.y+1, c[1]] = 'potted_azalea_bush'
def hiraku(L, r):
    """九州の食や文化をしょうかいする場所。木のわくの入口と、何も置かない広い部屋(写真)"""
    for (x, z), a, b in shops.spots(L, r, 5, 5): V[x, L.y+1, z] = 'oak_slab[type=bottom,waterlogged=false]'
