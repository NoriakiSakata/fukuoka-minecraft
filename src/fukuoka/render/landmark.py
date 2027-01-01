"""ランドマークの立体図と平面図を描く。先に landmarks/build.py を実行しておく。使い方: python3 main.py render"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from fukuoka.paths import ASSETS, D, FIGURES
from fukuoka.render.iso import render, C as COL
COL.update(dict(bamboo_fence=(205,175,70), barrel=(135,100,58), beetroots=(90,110,50), birch_planks=(192,175,121), birch_slab=(192,175,121), calcite=(223,224,220), carrots=(70,130,40), clay=(160,166,179),
 coarse_dirt=(119,85,59), dark_oak_fence=(67,43,20), dark_oak_stairs=(67,43,20), farmland=(81,44,15), granite=(149,103,86), gravel=(131,127,126), lantern=(255,200,110), lime_stained_glass=(150,190,150),
 mossy_cobblestone=(110,118,94), oak_planks=(162,130,78), polished_blackstone=(53,48,56), polished_blackstone_slab=(53,48,56), polished_blackstone_wall=(53,49,57), potatoes=(80,140,50), short_grass=(110,150,70), spruce_fence=(115,85,50),
 spruce_pressure_plate=(114,84,48), spruce_stairs=(115,85,50), spruce_trapdoor=(103,79,47), stripped_bamboo_block=(193,173,80), waxed_exposed_copper_golem_statue=(161,125,103), waxed_weathered_copper=(108,153,110), wheat=(200,170,80)))      # 博多駅の屋上とKITTE博多
COL.update(dict(lime_concrete=(94,168,24), red_terracotta=(143,61,47), prismarine=(99,156,151), glass=(200,225,235), sea_lantern=(235,245,230), smooth_quartz=(236,230,223), smooth_quartz_stairs=(225,215,205), andesite=(120,120,122), yellow_concrete=(240,175,21), red_concrete=(200,50,30), rail=(110,90,65), soul_sand=(80,60,50), magma_block=(140,60,20), bubble_column=(60,95,200),
 oak_wall_sign=(160,130,80), stone_brick_wall=(110,110,110), packed_mud=(145,110,80), mangrove_fence=(190,45,35), deepslate_tiles=(55,55,60), gold_block=(250,210,60), black_concrete=(10,10,12), andesite_wall=(100,100,102), oak_leaves=(70,120,45), birch_leaves=(110,150,75), spruce_leaves=(50,90,55),
 azalea_leaves=(120,160,60), cherry_leaves=(240,170,200), oak_log=(105,80,50), birch_log=(215,215,210), spruce_log=(60,40,25), cherry_log=(55,30,40), poppy=(220,40,30), dandelion=(250,220,60), azure_bluet=(230,235,220), oxeye_daisy=(235,235,225), allium=(180,120,220), blue_orchid=(45,170,240), cornflower=(70,110,230), fern=(90,140,60),
 yellow_stained_glass=(240,190,70), white_stained_glass=(225,235,240), black_stained_glass=(30,32,38), waxed_cut_copper=(190,108,78), brown_terracotta=(77,51,36), ochre_froglight=(250,225,150), polished_deepslate=(72,72,74), blue_concrete=(45,50,145), light_blue_concrete=(36,137,199),
 andesite_slab=(136,136,137), bamboo_fence=(205,175,70), barrel=(135,100,58), birch_planks=(192,175,121), black_terracotta=(37,23,16), bookshelf=(130,95,55), brick_slab=(151,98,83), cobblestone=(127,127,127), dark_oak_fence=(67,43,20), dark_oak_slab=(67,43,20), dark_oak_stairs=(67,43,20), diorite_wall=(200,200,202),
 iron_chain=(70,75,85), lightning_rod=(195,110,80), mossy_cobblestone=(110,118,94), pearlescent_froglight=(245,240,240), polished_andesite_slab=(132,135,134), polished_blackstone_wall=(53,49,57), red_nether_brick_stairs=(70,7,9), sand=(219,207,163), spruce_fence=(115,85,50), spruce_stairs=(115,85,50), stone_brick_slab=(122,121,122), white_wool=(234,236,236),
 iron_bars=(150,152,150), orange_concrete=(224,97,1), moss_block=(90,110,45), smooth_quartz_slab=(236,230,223), flowering_azalea_leaves=(150,130,90), yellow_terracotta=(186,133,35), lime_terracotta=(103,117,53), polished_diorite_slab=(192,193,194), polished_deepslate_slab=(72,72,73), orange_terracotta=(161,83,37), green_concrete=(73,91,36), pink_concrete=(213,101,142), stripped_oak_wood=(177,144,86), stripped_acacia_wood=(174,92,59), lime_wool=(112,185,25), emerald_block=(42,203,88), cobbled_deepslate_wall=(77,77,80), podzol=(91,63,24), polished_blackstone=(53,48,56), dark_oak_leaves=(60,105,40), stripped_spruce_wood=(115,90,52), smooth_stone_slab=(160,160,160), waxed_oxidized_cut_copper=(80,153,126), prismarine_bricks=(99,171,158), dark_prismarine=(52,92,76), light_blue_glazed_terracotta=(95,150,200), red_carpet=(190,50,50), blue_carpet=(60,70,170), spruce_slab=(115,85,50), spruce_planks=(115,85,50), potted_azalea_bush=(110,140,60)))
COL.update(dict(black_wool=(21,21,26), black_wool_slab=(21,21,26), blue_ice=(116,168,253), blue_wool=(53,57,157), blue_wool_slab=(53,57,157), brown_stained_glass=(102,76,51), candle=(235,200,150), composter=(120,80,40), dark_prismarine_slab=(51,92,75),
 flower_pot=(125,70,55), granite=(149,103,86), gray_wool=(63,68,72), gray_wool_slab=(63,68,72), honeycomb_block=(230,149,30), lantern=(255,200,110), lapis_block=(31,67,140), light_blue_terracotta=(113,109,138), polished_blackstone_slab=(53,48,56),
 polished_deepslate_wall=(72,72,74), polished_granite=(154,107,89), raw_gold_block=(222,170,47), red_wool_slab=(161,39,34), shroomlight=(241,147,71), smoker=(85,80,75), smooth_sandstone_slab=(223,214,170), water_cauldron=(70,72,75), white_stained_glass_pane=(235,240,245)))      # 中洲の屋台街、春吉橋、キャナルシティ
COL.update(dict(acacia_planks=(168,90,50), acacia_stairs=(176,98,56), birch_stairs=(192,175,121), blue_terracotta=(74,60,91), end_rod=(240,235,220), mangrove_planks=(118,54,49), mangrove_slab=(118,54,49), note_block=(89,59,41), oak_slab=(162,131,79), oak_stairs=(162,131,79), pink_wool=(238,141,172), red_wool=(161,39,35), stripped_mangrove_wood=(138,68,56), yellow_wool=(249,198,40), chiseled_sandstone=(216,203,155), chiseled_stone_bricks=(120,119,120), green_terracotta=(76,83,42), rooted_dirt=(144,103,76), dripstone_block=(134, 107, 92), granite_wall=(149, 103, 86), heavy_core=(81, 86, 94), mud=(60, 57, 61), orange_tulip=(225, 130, 40), pink_tulip=(230, 170, 200), red_tulip=(200, 45, 35), white_tulip=(225, 230, 225), waxed_weathered_cut_copper_slab=(109, 145, 107)))
COL.update(dict(waxed_oxidized_copper=(82,163,133), waxed_oxidized_cut_copper_slab=(80,153,126), waxed_oxidized_cut_copper_stairs=(80,153,126), waxed_oxidized_copper_bars=(82,155,128), waxed_oxidized_copper_door=(83,150,125), waxed_oxidized_lightning_rod=(82,163,133),
 deepslate_tile_slab=(55,55,60), dark_prismarine_stairs=(52,92,76), brick_wall=(151,98,83), brick_stairs=(151,98,83), light_gray_stained_glass_pane=(150,160,165), waxed_oxidized_copper_lantern=(120,210,170), pale_oak_planks=(227,217,216), pale_oak_trapdoor=(230,221,220),
 dark_oak_trapdoor=(67,43,20), warped_trapdoor=(47,119,111), warped_slab=(43,104,99), dark_oak_planks=(67,43,20), crimson_planks=(101,48,70), campfire=(90,75,60), mangrove_stairs=(117,54,48), brown_carpet=(114,71,40), white_carpet=(233,236,236), green_carpet=(84,109,27), light_gray_carpet=(142,142,134),
 birch_fence=(192,175,121), potted_fern=(90,140,60), spruce_door=(106,80,48), polished_blackstone_stairs=(53,48,56), stone_brick_slab=(122,121,122), lens_diamond_block=(60,230,200), lens_gold_block=(255,210,50), lens_redstone_block=(235,40,20), lens_black_concrete=(15,16,20), chiseled_quartz_block=(232,227,218), deepslate_tile_stairs=(55,55,60), polished_diorite_stairs=(196,196,198), polished_andesite_stairs=(132,135,134)))      # 赤煉瓦文化館
COL.update(dict(snow_block=(222, 238, 236), redstone_block=(175, 24, 5), jukebox=(94, 64, 47), light_blue_wool=(58, 175, 217), orange_wool=(240, 118, 19), green_wool=(84, 109, 27), lime_carpet=(112, 185, 25), light_blue_carpet=(58, 175, 217), pink_carpet=(237, 141, 172), terracotta=(152, 94, 67), glass_pane=(200, 225, 235), chiseled_bookshelf=(150, 118, 72), cake=(245, 225, 215), candle_cake=(245, 225, 215), white_candle=(235, 235, 230), pink_candle=(225, 140, 175), potted_pink_tulip=(200, 150, 160), brown_wool=(114, 71, 40), light_gray_wool=(142, 142, 134),
  yellow_carpet=(249, 198, 40), black_carpet=(21, 21, 26), gray_carpet=(63, 68, 72), orange_carpet=(240, 118, 19), cherry_slab=(226, 178, 172), pale_oak_slab=(227, 217, 216), pink_concrete=(213, 101, 142), cherry_planks=(226, 178, 172), **{w+'_shelf': c for w, c in dict(oak=(162, 130, 78), birch=(192, 175, 121), spruce=(115, 85, 50), dark_oak=(67, 43, 20), pale_oak=(227, 217, 216), cherry=(226, 178, 172)).items()}))      # 福岡パルコ
GR = {0: 'smooth_stone', 1: 'gray_concrete', 2: 'water', 3: 'grass_block', 4: 'gray_concrete'}
def job(a):
    kind, box, out, S = a; x0, z0, x1, z1, y0, y1 = box; w, h = x1-x0, z1-z0
    names = ['air']+sorted(COL); ids = {n: i for i, n in enumerate(names)}; g = open(f'{D}/ground_city.bin', 'rb').read()
    vol = {y: bytearray(w*h) for y in range(y1-y0+1)}
    if y0 <= 0: vol[-y0][:] = bytes(ids[GR[g[z*4880+x]]] for z in range(z0, z1) for x in range(x0, x1))
    for x, y, z, b in json.load(open(f'{D}/landmark_expect.json'))['blocks']:
        if x0 <= x < x1 and z0 <= z < z1 and (y0 <= y <= y1): vol[y-y0][(z-z0)*w+x-x0] = ids['air' if b.startswith('light[') or b == 'light' else b.split('[')[0]]
    if kind == 'nw':                         # 反対側(北西の上空)から見る
        for y in vol: vol[y] = vol[y][::-1]
        kind = 'iso'
    if kind == 'iso': im = render(vol, w, h, y1-y0, {i: n for n, i in ids.items()}, S, 0)
    else:
        im = Image.new('RGB', (w, h)); px = im.load()
        for i in range(w*h): px[i%w, i//w] = next((COL[names[vol[y][i]]] for y in range(y1-y0, -1, -1) if vol[y][i]), (0, 0, 0))
        im = im.resize((w*S, h*S), 0)
    im.save(out)
if __name__ == '__main__':
    S = sys.argv[1] if len(sys.argv) > 1 else None; J = []
    d = f'{FIGURES}/landmark_'; os.makedirs(f'{FIGURES}', exist_ok=True)      # READMEと配布マップのアイコンに使う正面の絵だけ assets/ に出す
    J = [('iso', (4430, 740, 4640, 890, 0, 62), d+'hakata.png', 3), ('nw', (4405, 660, 4600, 880, 0, 62), f'{ASSETS}/landmark_hakata_front.png', 4), ('iso', (150, 780, 700, 1530, 0, 12), d+'ohori.png', 2)]
    if S: J += [('top', (150, 780, 700, 1530, -3, 0), S+'/p_ohori.png', 2), ('top', (4450, 530, 4640, 1010, 0, 6), S+'/p_f2.png', 3), ('top', (4450, 530, 4640, 1010, 0, 14), S+'/p_f3.png', 3), ('top', (4450, 740, 4640, 850, 0, 3), S+'/p_f1.png', 6), ('top', (4450, 610, 4590, 880, 0, 62), S+'/p_roof.png', 4)]
    with ProcessPoolExecutor(5) as ex: list(ex.map(job, J))
