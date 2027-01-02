"""駅の中、周り、通り、大濠公園で、置いたブロックが計画どおりか5,000か所ずつ調べる。使い方: blocks.py <inner|around|street|ohori|canal|akarenga|town|acros|cityhall|parco|shintencho|one> <ポート>"""
import json, random, sys, time
from common import finish, start, tests
from fukuoka.paths import D
from fukuoka.world import board
kind, port = sys.argv[1], int(sys.argv[2])
read = lambda n: {tuple(b[:3]): b[3] for b in json.load(open(f'{D}/{n}_expect.json'))['blocks']}
R = read('street'); E = [(*p, b) for p, b in (R | read('landmark')).items()]      # 重なる所は、あとから作るランドマークが勝つ
if kind == 'inner': A = [b for b in E if 4460 <= b[0] <= 4626 and 630 <= b[2] <= 895 and (b[1] >= 50 or 700 <= b[2] and 0 <= b[1] <= 25)]; areas = ['4448 624 4639 911']
elif kind == 'ohori': A = [b for b in E if 150 <= b[0] <= 800 and 690 <= b[2] <= 1600]; areas = [f'{x} {z} {min(x+127, 815)} {z+127}' for x in range(144, 816, 128) for z in range(688, 1600, 128)]
elif kind == 'canal': A = [b for b in E if 3570 <= b[0] <= 3770 and 600 <= b[2] <= 970 and b[:3] not in R]; areas = [f'3568 {z} 3775 {z+127}' for z in range(592, 976, 128)]
elif kind == 'akarenga': A = [b for b in E if 2788 <= b[0] <= 2845 and 370 <= b[2] <= 415]; areas = ['2784 368 2847 415']
elif kind == 'town': A = [b for b in E if 2550 <= b[0] <= 3090 and 110 <= b[2] <= 660 and -4 <= b[1] <= 90]; areas = [f'{x} {z} {min(x+127, 3103)} {min(z+127, 671)}' for x in range(2544, 3104, 128) for z in range(96, 672, 128)]
elif kind == 'acros': A = [b for b in E if 2800 <= b[0] <= 3005 and 505 <= b[2] <= 795 and -12 <= b[1] <= 66]; areas = ['2800 496 2911 655', '2912 496 3023 655', '2800 656 2911 799', '2912 656 3023 799']      # 目の前の天神中央公園も
elif kind == 'cityhall': A = [b for b in E if 2640 <= b[0] <= 3095 and 440 <= b[2] <= 885 and -5 <= b[1] <= 92 and not (2790 <= b[0] <= 3005 and 505 <= b[2] <= 770 and b[:3] not in R)]; areas = [f'{x} {z} {min(x+127, 3103)} {min(z+111, 895)}' for x in range(2640, 3104, 128) for z in range(432, 896, 112)]      # アクロス福岡と公園を囲む道路とビル
elif kind == 'shintencho': A = [b for b in E if 2366 <= b[0] <= 2500 and 660 <= b[2] <= 755 and 0 <= b[1] <= 30]; areas = ['2352 640 2479 767', '2480 640 2511 767']
elif kind == 'one': A = [b for b in E if 2572 <= b[0] <= 2680 and 575 <= b[2] <= 695 and -12 <= b[1] <= 99]; areas = ['2560 560 2687 703']      # ワンビル。地下2階から屋上まで
elif kind == 'parco': A = [b for b in E if 2362 <= b[0] <= 2590 and 500 <= b[2] <= 800 and -12 <= b[1] <= 66]; areas = ['2352 496 2479 655', '2480 496 2607 655', '2352 656 2479 815', '2480 656 2607 815']
elif kind == 'street':
    wall = lambda x, z: abs(x-board.X) <= 1 and board.Z0-1 <= z <= board.Z0+board.COLS      # 案内板の足元は、あとから変わる
    A = [b for b in E if b[:3] in R and not wall(b[0], b[2])]; areas = [f'{x} 528 {x+111} 927' for x in (4192, 4304)]+['3264 624 3535 815', '2496 528 2703 719', '2368 560 2495 735', '2592 272 2735 495', '2736 272 2895 495']+[f'{x} {z} {min(x+127, 3087)} {min(z+111, 863)}' for x in range(2656, 3088, 128) for z in range(432, 864, 112)]      # 博多駅前と、春吉橋と中洲の屋台街と、天神と、昭和通りと、市役所通りのまわり
else:
    A = [b for b in E if 4205 <= b[0] <= 4790 and 520 <= b[2] <= 1000 and 0 <= b[1] <= 65 and not (4440 <= b[0] <= 4630 and 600 <= b[2] <= 890)]
    areas = [f'{x} 512 {min(x+127, 4799)} 1007' for x in range(4192, 4800, 128)]
frag = [b for b in A if any(k in b[3] for k in ('sign', 'carpet', 'slab', 'potted', 'stairs', 'bars', 'rail', 'lantern', 'pane', 'candle', 'flower_pot', 'fence', 'wheat', 'carrots', 'potatoes', 'beetroots', 'farmland', 'statue', 'trapdoor', 'pressure', 'fern', 'short_grass'))]; random.seed(3)      # 壊れやすい物を多めに見る
full = [b for b in A if b[3] != 'air']; q = random.sample(frag, min(2500, len(frag))); q += random.sample(full, min(5000-len(q), len(full)))      # 小さい建物は、5,000か所に足りなければ全部見る
s = start(kind, port); ok = False
try:
    for a in areas: s.cmd('forceload add '+a)
    time.sleep(6); s.cmd('tick rate 200'); time.sleep(8); s.cmd('tick rate 20')
    full_ = [b for b in A if '_shelf[' in b[3]][:400]                      # 棚に、品物が3つとも並んでいるか
    if full_: d = tests(s, [f'data block {x} {y} {z} Items[2].id' for x, y, z, b in full_]); print('棚', len(full_), '品物あり', sum(d)); shelves = len(d) == len(full_) and all(d)
    else: shelves = True
    M = json.load(open(f'{D}/landmark_expect.json'))['entities'] if kind in ('parco', 'shintencho', 'one') else []; M = [e for e in M if kind != 'one' or 2572 <= e[0] <= 2680 and 575 <= e[2] <= 695]      # 服を着せた防具立てと、壁の絵
    for t, tag, name, what in (('armor_stand', 'fukuoka_mannequin', 'マネキン', 'equipment.chest.id'), ('painting', 'fukuoka_poster', '絵', 'variant')):
        m = [e[:3] for e in M if e[3] == t]
        if m: d = tests(s, [f'data entity @e[type={t},tag={tag},x={x},y={y},z={z},dx=0,dy=1,dz=0,limit=1] {what}' for x, y, z in m]); print(name, len(m), 'あり', sum(d)); shelves = shelves and len(d) == len(m) and all(d)
    r = tests(s, [f'block {x} {y} {z} minecraft:{b}' for x, y, z, b in q]); drop = s.cmd('execute if entity @e[type=item]', 'Test ')
    print('調べた所', len(r), '予定', len(q), '一致', sum(r), [p for p, k in zip(q, r) if not k][:6], '落ちた物', drop); ok = shelves and len(r) == len(q) and all(r) and 'failed' in drop
finally: code = finish(s, kind, ok)
sys.exit(code)
