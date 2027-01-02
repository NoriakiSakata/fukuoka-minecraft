"""ランドマークのデータパックをマイクラなしで検査する。使い方: python3 main.py check
文法と上限、ブロックの状態、線路、地下鉄との重なり、歩いて行けるかを確かめる。"""
import json, sys
from pack import simulate
from fukuoka.paths import D
from fukuoka.source.analyze import W
E, V, err, busy = simulate('landmark', sys.argv[2])
SB = {tuple(b[:3]): b[3].split('[')[0] for b in json.load(open(f'{D}/subway_expect.json'))['blocks']}; sub = set(SB)
if sub & V.keys(): err.append(('地下鉄と重なる', len(sub & V.keys()), sorted(sub & V.keys())[:3]))
from fukuoka.city import build as C
g = open(f'{D}/ground_city.bin', 'rb').read(); city = {}
for b in C.load_buildings(bytearray(g)):
    for c in b['cells']: city[c] = b['h']
SOFT = {'air', 'light', 'oak_wall_sign', 'rail', 'fern', 'poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'allium', 'blue_orchid', 'cornflower', 'short_grass', 'wheat', 'carrots', 'potatoes', 'beetroots'}
def b(p):
    if p in V: return V[p].split('[')[0]
    if p in SB: return SB[p]
    x, y, z = p
    if y == 0: return {C.WATER: 'water', C.PARK: 'grass_block'}.get(g[z*W+x], 'stone')
    return 'stone' if y < 0 or y <= city.get((x, z), 0) else 'air'
soft = lambda p: b(p) in SOFT or b(p).endswith('_carpet'); FENCE = {'mangrove_fence', 'spruce_fence', 'dark_oak_fence', 'bamboo_fence', 'stone_brick_wall', 'andesite_wall', 'polished_blackstone_wall', 'iron_bars'}; TALL = {'glass', 'mangrove_fence', 'stone_brick_wall', 'andesite_wall'}
def stand(x, y, z): d = b((x, y-1, z)); return soft((x, y, z)) and soft((x, y+1, z)) and d not in SOFT and not d.endswith('_carpet') and d != 'water' and d not in FENCE
for p, v in V.items():
    if v.startswith('rail') and soft((p[0], p[1]-1, p[2])): err.append((p, '線路が浮いている'))
    if v.split('[')[0] in SOFT-{'air', 'light', 'rail', 'oak_wall_sign'} and b((p[0], p[1]-1, p[2])) not in (('farmland',) if v.split('[')[0] in ('wheat', 'carrots', 'potatoes', 'beetroots') else ('grass_block', 'dirt')): err.append((p, v, '草花の足元'))
AWAY = dict(east=(1, 0), west=(-1, 0), north=(0, -1), south=(0, 1))
def shut(p, q):
    """pから隣のqへ行くとき、閉じた扉の板が間にあるか。板は、facingの反対側の端にある"""
    way = lambda c: AWAY[V[c].split('facing=')[1].split(',')[0]] if '_door[' in V.get(c, '') and 'open=false' in V[c] else None
    d = q[0]-p[0], q[2]-p[2]; return way(p) == (-d[0], -d[1]) or way((p[0]+d[0], q[1], p[2]+d[1])) == d
def reach(start, box, lock=False):
    seen = {start}; st = [start]
    if not stand(*start): err.append((start, '出発点に立てない'))
    while st:
        x, y, z = st.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                n = (x+dx, y+dy, z+dz)
                if n in seen or not (box[0] <= n[0] < box[2] and box[1] <= n[2] < box[3]) or not stand(*n): continue
                if lock and shut((x, y, z), n): continue
                if dy == 1 and not soft((x, y+2, z)) or dy == -1 and not soft((n[0], n[1]+2, n[2])): continue
                seen.add(n); st.append(n)
    return seen
sh = lambda z: round(-0.06*(z-700)); r = reach((4448, 1, 783), (4400, 520, 4660, 1015))
T = {f'在来線ホーム{i+1} Z{z}': (u+sh(z), 7, z) for i, (u, zs) in enumerate(((4511, (650, 790)), (4533, (620, 860)), (4555, (600, 860)), (4572, (560, 860)))) for z in zs}
T |= {f'新幹線ホーム{i+1} Z{z}': (u+sh(z), 14, z) for i, (u, zs) in enumerate(((4582, (660, 980)), (4597, (600, 980)), (4612, (780, 980)))) for z in zs} | {'東口の外': (4627, 1, 784), '3階の広間': (4480, 14, 722), '博多口の2階': (4464, 10, 777), '外の2階デッキ': (4458, 10, 783), 'バスターミナルの2階': (4469, 10, 611), 'KITTE博多の2階': (4458, 10, 846), '地下鉄の改札階': (4560, -11, 739), '地下鉄のホーム': (4567, -19, 739), '2階のカフェ側': (4492, 10, 783), '2階の南の回廊': (4478, 10, 796), 'エレベーターの前': (4466, 1, 783), '中央通路の西の端': (4501, 1, 808), '中央通路の東の端': (4574, 1, 808), '北通路の東の端': (4577, 1, 757), '1階の新幹線改札の中': (4590, 1, 798), '北乗換口': (4593, 7, 762), '中央乗換口の内': (4588, 7, 808), 'ひかり広場': (4602, 7, 780), '2階の待合室': (4590, 7, 884), '駅長室': (4614, 7, 832), '3階改札の中': (4530, 14, 790), '案内所': (4540, 1, 783), '北のトイレ': (4540, 1, 751), '授乳室': (4544, 1, 815)}
q = reach((353, 1, 815), (150, 740, 800, 1600))
u = {'浮見堂の中': (374, 1, 969), '南岸の園路': (296, 1, 1424), 'ボートハウスのカフェ': (450, 1, 815), 'ボートハウスの売店': (415, 1, 812), 'ボートハウスのテラス': (440, 1, 824), 'ボートハウスの2階のレストラン': (435, 5, 815), '桟橋': (396, 1, 830), '東のカフェ': (614, 1, 1066), '南の茶店': (495, 1, 1525), '宝亭': (664, 1, 1251), '東のパーゴラ': (628, 1, 1095), '南のあずまや': (546, 1, 1487),
     '美術館の1階': (736, 1, 1425), '美術館の2階': (742, 5, 1410), '美術館の北の広場': (716, 5, 1355), '能楽堂の客席': (258, 1, 771), '日本庭園の池の南': (660, 1, 1560), '日本庭園の西': (602, 1, 1512), 'くじら公園の砂場': (588, 1, 903), 'どんぐり公園': (246, 1, 1122)}
m = reach((4270, 1, 888), (4240, 845, 4292, 952)); w = {'明治公園の空中の園路': (4266, 6, 936), '明治公園の大階段の上': (4251, 9, 893), '明治公園の踊り場': (4263, 5, 894), '明治公園の大階段の下': (4270, 2, 893), '明治公園の低い園路': (4258, 6, 914), '明治公園の南西の階段': (4252, 4, 941), '明治公園の店舗棟の屋上': (4280, 17, 876)}
f = reach((4467, 57, 783), (4455, 700, 4530, 815)); top = {'屋上の鉄道神社': (4497, 57, 716), '屋上の表参道': (4497, 57, 760), '屋上の天空の広場': (4498, 57, 793), '屋上の休憩所': (4486, 57, 795), '屋上の列車展望スペース': (4520, 57, 779), '屋上の展望テラス': (4477, 62, 800), '展望テラスの木の段の上': (4474, 64, 784)}
o = reach((2585, 1, 585), (2560, 575, 2690, 710)); one = {'ワンビルの北西の入口': (2589, 1, 598), 'ワンビルの西の入口': (2594, 1, 644), 'ワンビルの北の歩道': (2616, 1, 577), 'ワンビルの南の歩道': (2633, 1, 683), 'ピクセル・ツリーの前': (2604, 1, 692), 'ピクセル・ツリーの裏': (2608, 1, 685)}
a = reach((2836, 1, 371), (2792, 366, 2850, 412)); aka = {'赤煉瓦文化館の玄関の前': (2825, 3, 387), '赤煉瓦文化館の西の参道': (2809, 1, 398), '石の鳥居の下': (2803, 1, 379)}
n = reach((2895, 1, 645), (2690, 500, 3010, 850)); acros = {'市役所の東の車寄せ': (2818, 1, 712), '市役所の1階の通路': (2816, 1, 716), '市役所の西のふれあい広場': (2745, 1, 738), '病院の前の通路': (2905, 1, 779), '天神中央公園の芝生': (2908, 1, 690), '天神中央公園の噴水の前': (2948, 1, 727), '天神中央公園の北西の角': (2834, 1, 645), '天神中央公園の西の入口': (2852, 1, 706), '天神中央公園の南西の角': (2864, 1, 768), '天神中央公園の川ぞいの園路': (2977, 1, 706), '天神中央公園のトイレ': (2966, 1, 663), '地下駐車場の出口の底': (2907, -3, 743), '地下駐車場の入口の底': (2896, -2, 751), 'アクロス福岡の吹き抜けの地下2階': (2868, -9, 580), 'アクロス福岡の地下2階のラーメン店': (2844, -9, 568), 'アクロス福岡の地下2階のイベントホール': (2893, -9, 579), 'アクロス福岡の練習室1': (2880, -9, 530), 'アクロス福岡の地下1階の回廊': (2858, -4, 572), 'アクロス福岡の円形ホール': (2854, 1, 600), 'アクロス福岡の匠ギャラリー': (2863, 1, 614), 'アクロス福岡のホールの1階の客席': (2897, 3, 581), 'アクロス福岡のホールの舞台': (2889, 1, 552), 'アクロス福岡のホールの2階席': (2897, 8, 589), 'アクロス福岡のホールの3階席': (2897, 13, 589), 'アクロス福岡のホールのロビー': (2902, 3, 597), 'アクロス福岡の2階の文化観光情報ひろば': (2835, 6, 584), 'アクロス福岡の2階の交流ギャラリー': (2839, 6, 605), 'アクロス福岡のセミナー室2': (2848, 6, 618), 'アクロス福岡の3階のパスポートセンター': (2857, 12, 595), 'アクロス福岡の国際会議場': (2833, 16, 584), 'アクロス福岡の会議室501': (2838, 20, 569), 'アクロス福岡の会議室606': (2825, 24, 573), 'アクロス福岡の7階の大会議室': (2829, 28, 578), 'アクロス福岡の公園側の入口': (2885, 1, 614), 'アクロス福岡の吹き抜け': (2877, 1, 573), 'アクロス福岡の北の入口': (2855, 1, 528), 'アクロス福岡の見晴らし台': (2853, 63, 538)}
for k, box in (('西', (2790, 540, 2868, 660)), ('東', (2876, 540, 2960, 660))):      # 左右の階段は、それぞれ片方だけで最上段まで上がれる
    top_ = {p[1] for p in reach((2850, 1, 645) if k == '西' else (2900, 1, 618), box)}; print('アクロス福岡の庭', k, max(top_))
    if max(top_) < 52: err.append((k, 'アクロス福岡の庭を上がれない'))
_soft = soft; soft = lambda p: _soft(p) or V.get(p, '').endswith('_carpet') or 'open=true' in V.get(p, '') or '_door[' in V.get(p, '')      # 赤煉瓦文化館の中は、扉と、壁に貼った薄い板と、じゅうたんを通れる
i = reach((2836, 1, 371), (2792, 366, 2850, 412)); shy = reach((2836, 1, 371), (2792, 366, 2850, 412), True); soft = _soft      # shyは、扉を1つも開けずに行ける所
rooms = {'赤煉瓦文化館の玄関': (2822, 3, 387), '赤煉瓦文化館の階段室': (2817, 3, 389), '赤煉瓦文化館の事務室': (2824, 3, 394), '赤煉瓦文化館のカフェ': (2812, 3, 384), '赤煉瓦文化館の談話室': (2818, 3, 385), '赤煉瓦文化館の裏玄関': (2816, 3, 394), '赤煉瓦文化館の支店長室': (2818, 3, 398),
         '赤煉瓦文化館の2階の階段室': (2817, 9, 388), '赤煉瓦文化館の医員室': (2811, 9, 384), '赤煉瓦文化館の診査室': (2818, 9, 385), '赤煉瓦文化館の会議室': (2823, 9, 393), '赤煉瓦文化館の屋根裏': (2814, 14, 388), '赤煉瓦文化館の塔屋': (2818, 15, 385),
         '赤煉瓦文化館の地下の事務室の下': (2824, -1, 395), '赤煉瓦文化館の地下の応接室の下': (2812, -1, 384)}
from fukuoka.landmarks.parco.shape import at as pa, uv as pu
p_ = reach((*pa(50, 34)[:1], 1, pa(50, 34)[1]), (2380, 560, 2580, 790)); spot = lambda u, v, y: (pa(u, v)[0], y+1, pa(u, v)[1])
parco = {f'福岡パルコ本館の{n}': spot(9, 47, y) for n, y in (('地下1階', -5), ('1階', 0), ('2階', 4), ('3階', 8), ('4階', 12), ('5階', 16), ('6階', 20), ('7階', 24), ('8階', 28))} | {f'福岡パルコ増築部の{n}': spot(*((21, 88) if y <= 8 and y >= 0 else (15, 90)), y) for n, y in (('地下1階', -5), ('1階', 0), ('3階', 8), ('4階', 12), ('5階', 16), ('6階', 20), ('7階', 24))} \
    | {f'福岡パルコ新館の{n}': spot(*((-24, 26) if y == -10 else (-21.3, 3.5)), y) for n, y in (('地下2階', -10), ('地下1階', -5), ('1階', 0), ('2階', 5), ('3階', 11), ('4階', 16), ('5階', 20), ('6階', 24))} \
    | {f'福岡パルコの1階の白い柱の通路の{n}': spot(u, 62.6, 0) for n, u in (('東の端', 40.5), ('まん中', 21), ('西の端', 1.5))} \
    | {'パルコの南の通路': spot(21, 94.5, 0), 'ソラリアステージの通路の西の出口': spot(1.5, 101, 0), 'ソラリアステージの通路の東の出口': spot(41.5, 101, 0), '福岡パルコ新館の西の出入口': spot(-43, 27, 0), '福岡パルコ本館の東の出入口': spot(41.5, 20.2, 0), '福岡パルコの5階の空中通路': spot(-5, 15, 16), '福岡パルコの7階の空中通路': spot(-5, 15, 24), '福岡パルコの前の地下通路': spot(-5, 45, -5), '福岡パルコの交差点の入口': spot(36, 9, 0), '福岡駅通り': spot(-5, 30, 0), '福岡パルコのレコード店': spot(35, 88, 20), '福岡パルコの8階の楽器店': spot(31, 56, 28), '福岡パルコ新館のヨガ': spot(-17, 26, 24)}
for t, s in ((T, r), (parco, p_), (u, q), (w, m), (one, o), (aka, a), (rooms, i), (top, f), (acros, n)):
    for k, p in t.items():
        hit = any((p[0]+a, p[1], p[2]+c) in s for a in (-1, 0, 1) for c in (-1, 0, 1)); print(k, '歩ける' if hit else '行けない')
        if not hit: err.append((k, p, '行けない'))
def parco_inside():
    from fukuoka.landmarks.parco.floors import ESCALATORS
    n_ = 0
    for F_, u, v, m_ in ESCALATORS:                                            # エスカレーターは、ほかの道を使わずに、1台ずつ下から上まで歩けるか
        x0, z0 = pa(u, v)
        for y, y2 in zip(F_, F_[1:]):
            for x, z, d in ((x0+1, z0-1, 1), (x0+3, z0+m_, -1)):
                e = z+d*((y2-y)*2+1); s_ = reach((x, y+1, z), (x, min(z, e), x+1, max(z, e)+1)); n_ += 1
                if (x, y2+1, e) not in s_: err.append(((x, y, z), 'エスカレーターを上がれない', y2, max(p[1] for p in s_)))
    print('福岡パルコのエスカレーター', n_)
    from fukuoka.landmarks.parco import floors as pf
    F_, u, v, m_ = pf.ANNEX_ESC; x0, z0 = pa(u, v)
    for y, y2 in zip(F_, F_[1:]):
        for x, z, d in ((x0-1, z0+1, 1), (x0+m_, z0+3, -1)):
            e = x+d*((y2-y)*2+1); s_ = reach((x, y+1, z), (min(x, e), z, max(x, e)+1, z+1)); n_ += 1
            if (e, y2+1, z) not in s_: err.append(((x, y, z), '増築部のエスカレーターを上がれない', y2))
    far, n_ = [], 0                                                            # フロアマップのすべての店に、歩いて入れるか
    inside = {(p[0], p[1], p[2], pu(( p[0], p[2]))) for p in p_}
    for new, fl in ((False, pf.FLOORS), (True, pf.NEW_FLOORS)):
        for y in fl:
            q = [p[3] for p in inside if p[1] == y+1 and (p[3][0] < -10) == new]
            for k, bs in pf.maps.rooms(y, new):
                if k is None or new and y == -10 and all(b[3] < 21.5 for b in bs): continue
                n_ += 1
                i_ = 0 if k[1].endswith('_k') else 1.2
                if sum(any(b[0]+i_ <= a < b[2]-i_ and b[1]+i_ <= c < b[3]-i_ for b in bs) for a, c in q) < (1 if k[1].endswith('_k') else 3): far.append((y, '新館' if new else '本館', k[0], [round(t) for t in bs[0]]))
    print('福岡パルコの店と部屋', n_, '入れない', far)
    if far: err.append(('入れない店', len(far)))
parco_inside()
def shintencho_inside():
    from fukuoka.landmarks.shintencho import canteen as sc, stores as sm
    from fukuoka.landmarks.shintencho.shape import at as sa, uv as su
    s_ = reach((*sa(77, -10)[:1], 1, sa(77, -10)[1]), (2355, 640, 2515, 770)); q = [(su((p[0], p[2])), p[1]) for p in s_]; n_, far = 0, []      # 大屋根の下から歩いて、すべての店に入れるか
    for (u0, u1), (v0, v1), K in sm.ROWS:
        w = (u1-u0)/len(K)
        for i, k in enumerate(K):
            n_ += 1; n = k['label']
            if sum(u1-w*(i+1)+.8 <= a < u1-w*i-.8 and v0+1 <= c < v1-1 for (a, c), y in q if y == 1) < 3: far.append((n, round(u1-w*(i+.5)), round(v0)))
    for k, (u, v, y) in {'北通りの西の口': (.5, -3.7, 1), '北通りの東の口': (120, -3.7, 1), '南通りの西の口': (.8, 25, 1), '南通りの東の口': (120, 25, 1), '抜け道の南の口': (20.7, 38, 1), '社員食堂の入口': (9.3, 37.4, sc.Y+1), '社員食堂の奥': (27, 35, sc.Y+1)}.items():
        ok = any(h == y and abs(a-u) < 1.6 and abs(c-v) < 1.6 for (a, c), h in q); print('新天町の'+k, '歩ける' if ok else '行けない')
        if not ok: err.append(('新天町の'+k, '行けない'))
    print('新天町の店', n_, '入れない', far)
    if far: err.append(('新天町の入れない店', far))
shintencho_inside()
def one_inside():
    from fukuoka.landmarks.one_fukuoka_bldg import interior as oi, maps as om
    s_ = reach((*oi.at(30, 18)[:1], 1, oi.at(30, 18)[1]), (2560, 575, 2690, 710)); q = {}; n_, far = 0, []      # 1階の広間から歩いて、すべての階の、すべての店に入れるか
    for x, y, z in s_: q.setdefault(y, []).append(oi.uv((x, z)))
    for y in oi.FLOORS: print('ワンビルの', oi.NAME[y], '歩けるマス', len(q.get(y+1, ())))
    for y in om.MAP:
        for k, bs in om.rooms(y):
            if k is None or k == 'void': continue
            n_ += 1; w = min(bs[0][2]-bs[0][0], bs[0][3]-bs[0][1]) if len(bs) == 1 else 9; i_ = 0 if w < 4.6 else 1.2
            if sum(any(b_[0]+i_ <= a < b_[2]-i_ and b_[1]+i_ <= c < b_[3]-i_ for b_ in bs) for a, c in q.get(y+1, ())) < (1 if w < 4.6 else 3): far.append((oi.NAME[y], k[0], [round(t) for t in bs[0]]))
    print('ワンビルの店と部屋', n_, '入れない', far)
    if far: err.append(('ワンビルの入れない店', far))
    for (y, y2), s, d, t in oi.BANKS:                                         # エスカレーターは、ほかの道を使わずに、1台ずつ下から上まで歩けるか
        for lane in (1.55, 3.75):
            n = 2*(y2-y); A = {c for c in {(p[0], p[2]) for p in V if p[1] == y+1} if s-3 <= (oi.uv(c)[0 if d == 'u' else 1]) < s+n+2.5 and t+lane-.9 <= (oi.uv(c)[1 if d == 'u' else 0]) < t+lane+.9}
            a = oi.at(*((s-1.5, t+lane) if d == 'u' else (t+lane, s-1.5))); e = oi.at(*((s+n+1.5, t+lane) if d == 'u' else (t+lane, s+n+1.5))); xs, zs = [c[0] for c in (a, e)], [c[1] for c in (a, e)]
            s_ = reach((a[0], y+1, a[1]), (min(xs)-2, min(zs)-2, max(xs)+3, max(zs)+3))
            if not any(h == y2+1 and abs(x-e[0]) < 2 and abs(z-e[1]) < 2 for x, h, z in s_): err.append(('ワンビルのエスカレーター', oi.NAME[y], s, d, lane, max((p[1] for p in s_), default=None)))
one_inside()
leak = [k for k, p in rooms.items() if any((p[0]+a, p[1], p[2]+c) in shy for a in (-1, 0, 1) for c in (-1, 0, 1))]; print('赤煉瓦文化館で、扉を使わずに入れる部屋', leak)
if leak: err.append(('扉を使わずに入れる', leak))
# エレベーターの2階と屋上の扉は、床から3マス空いていて、外に立てる
for z in (778, 779, 781, 782, 784, 785, 787, 788):
    for y in (10, 57):
        if not all(soft((4468, y+k, z)) for k in range(3)) or not stand(4467, y, z): err.append(((4468, y, z), 'エレベーターから出られない'))
# 島づたいに歩いているか(園路を通らずに南岸へ着けるか)
if not any(p[2] == 1120 and 380 < p[0] < 490 for p in q): err.append('島を歩けない')
# 手を入れた建物が、作り込みの地図の記録(各ファイルの STATUS)に入っているか
from fukuoka.render.progress import fresh, levels
G = bytearray(g); BS = C.load_buildings(G); at = {c: i for i, x in enumerate(BS) for c in x['cells']}; known = levels(BS)[0]; put = {}
for (x, y, z), v in V.items():
    if y > 0 and v != 'air' and (x, z) in at: put[at[x, z]] = put.get(at[x, z], 0)+1
lost = [BS[i]['id'][:13] for i, n in put.items() if n >= 500 and BS[i]['h'] >= 5 and i not in known]; print('作り込みの地図の記録', len(known), 'もれ', lost)
if lost: err.append(('STATUS に記録がない', lost))
if not fresh(): err.append('assets/progress.png が古い。python3 main.py progress で描き直す')
print('1ティックの最大コマンド', busy, 'エラー', len(err), err[:6]); sys.exit(bool(err))
