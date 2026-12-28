"""ランドマークのデータパックをマイクラなしで検査する。使い方: python3 scripts/check_landmark.py <commands.json> <blocks.json>
文法と上限、ブロックの状態、線路、地下鉄との重なり、歩いて行けるかを確かめる。"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import D, W
F = f'{D}/build/fukuoka_landmark/data/fukuoka/function/landmark'; BLK = json.load(open(sys.argv[2]))
E = json.load(open(f'{D}/landmark_expect.json')); V = {tuple(b[:3]): b[3] for b in E['blocks']}; err = []; got = {}; loaded = set(); busy = 0
for f in [f'{F}/go.mcfunction']+sorted(glob.glob(f'{F}/t*/p.mcfunction')):
    n = 0
    for raw in open(f):
        raw = raw.rstrip(); m = re.match(r'function fukuoka:landmark/m(\d+) \{(.*)\}$', raw)
        for l in (['fill '+v for v in re.findall(r'a\d+:"([^"]*)"', m[2])] if m else [raw]):
            a = l.split(); n += 1
            for q in re.findall(r'(?:function|schedule clear) fukuoka:landmark/([\w/]+)', l):
                if not os.path.exists(f'{F}/{q}.mcfunction'): err.append((l[:80], '呼び先'))
            if a[0] == 'forceload':
                x0, z0, x1, z1 = map(int, a[2:6]); s = {(i, j) for i in range(x0//16, x1//16+1) for j in range(z0//16, z1//16+1)}
                if len(s) > 256: err.append((l, 'forceload'))
                (loaded.update if a[1] == 'add' else loaded.difference_update)(s)
            elif a[0] == 'fill':
                x, y, z, x2, y2, z2 = map(int, a[1:7])
                if (x2-x+1)*(y2-y+1)*(z2-z+1) > 32768 or a[8:] != ['strict']: err.append((l, '上限か形'))
                for i in range(x, x2+1):
                    for j in range(z, z2+1):
                        if (i//16, j//16) not in loaded: err.append((l, '未読込'))
                        for q in range(y, y2+1): got[i, q, j] = a[7]
            elif a[0] == 'setblock': got[int(a[1]), int(a[2]), int(a[3])] = a[4].split('{')[0]
    busy = max(busy, n)
if loaded: err.append(('forceloadが残る', len(loaded)))
if got != V: err.append(('計画と違う', len(set(got.items()) ^ set(V.items()))))
for b in set(V.values()):
    n, _, st = b.partition('['); p = BLK.get('minecraft:'+n)
    if p is None: err.append((b, 'ブロック名')); continue
    for kv in filter(None, st.rstrip(']').split(',')):
        k, v = kv.split('=')
        if v not in p.get('properties', {}).get(k, []): err.append((b, '状態'))
SB = {tuple(b[:3]): b[3].split('[')[0] for b in json.load(open(f'{D}/subway_expect.json'))['blocks']}; sub = set(SB)
if sub & V.keys(): err.append(('地下鉄と重なる', len(sub & V.keys()), sorted(sub & V.keys())[:3]))
import build_city as C
g = open(f'{D}/ground_city.bin', 'rb').read(); city = {}
for b in C.load_buildings(bytearray(g)):
    for c in b['cells']: city[c] = b['h']
SOFT = {'air', 'light', 'oak_wall_sign', 'rail', 'fern', 'poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'allium', 'blue_orchid', 'cornflower'}
def b(p):
    if p in V: return V[p].split('[')[0]
    if p in SB: return SB[p]
    x, y, z = p
    if y == 0: return {C.WATER: 'water', C.PARK: 'grass_block'}.get(g[z*W+x], 'stone')
    return 'stone' if y < 0 or y <= city.get((x, z), 0) else 'air'
soft = lambda p: b(p) in SOFT; TALL = {'glass', 'mangrove_fence', 'stone_brick_wall', 'andesite_wall'}
def stand(x, y, z): d = b((x, y-1, z)); return soft((x, y, z)) and soft((x, y+1, z)) and d not in SOFT and d != 'water' and d not in {'mangrove_fence', 'stone_brick_wall', 'andesite_wall', 'iron_bars'}
for p, v in V.items():
    if v.startswith('rail') and soft((p[0], p[1]-1, p[2])): err.append((p, '線路が浮いている'))
    if v.split('[')[0] in SOFT-{'air', 'light', 'rail', 'oak_wall_sign'} and b((p[0], p[1]-1, p[2])) not in ('grass_block', 'dirt'): err.append((p, v, '草花の足元'))
def reach(start, box):
    seen = {start}; st = [start]
    if not stand(*start): err.append((start, '出発点に立てない'))
    while st:
        x, y, z = st.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                n = (x+dx, y+dy, z+dz)
                if n in seen or not (box[0] <= n[0] < box[2] and box[1] <= n[2] < box[3]) or not stand(*n): continue
                if dy == 1 and not soft((x, y+2, z)) or dy == -1 and not soft((n[0], n[1]+2, n[2])): continue
                seen.add(n); st.append(n)
    return seen
sh = lambda z: round(-0.06*(z-700)); r = reach((4448, 1, 783), (4400, 520, 4660, 1015))
T = {f'在来線ホーム{i+1} Z{z}': (u+sh(z), 7, z) for i, (u, zs) in enumerate(((4511, (650, 790)), (4533, (620, 860)), (4555, (600, 860)), (4572, (560, 860)))) for z in zs}
T |= {f'新幹線ホーム{i+1} Z{z}': (u+sh(z), 14, z) for i, (u, zs) in enumerate(((4582, (660, 980)), (4597, (600, 980)), (4612, (780, 980)))) for z in zs} | {'東口の外': (4627, 1, 784), '3階の広間': (4480, 14, 722), '博多口の2階': (4464, 10, 777), '外の2階デッキ': (4458, 10, 783), 'バスターミナルの2階': (4469, 10, 611), 'KITTE博多の2階': (4458, 10, 846), '地下鉄の改札階': (4560, -11, 739), '地下鉄のホーム': (4567, -19, 739), '2階のカフェ側': (4492, 10, 783), '2階の南の回廊': (4478, 10, 796), 'エレベーターの前': (4466, 1, 783), '中央通路の西の端': (4501, 1, 808), '中央通路の東の端': (4574, 1, 808), '北通路の東の端': (4577, 1, 757), '1階の新幹線改札の中': (4590, 1, 798), '北乗換口': (4593, 7, 762), '中央乗換口の内': (4588, 7, 808), 'ひかり広場': (4602, 7, 780), '2階の待合室': (4590, 7, 884), '駅長室': (4614, 7, 832), '3階改札の中': (4530, 14, 790), '案内所': (4540, 1, 783), '北のトイレ': (4540, 1, 751), '授乳室': (4544, 1, 815)}
q = reach((353, 1, 815), (150, 780, 720, 1520)); u = {'浮見堂の中': (371, 1, 969), '南岸の園路': (296, 1, 1424)}
m = reach((4270, 1, 888), (4240, 845, 4292, 952)); w = {'明治公園の空中の園路': (4266, 6, 936), '明治公園の大階段の上': (4251, 9, 893), '明治公園の踊り場': (4263, 5, 894), '明治公園の大階段の下': (4270, 2, 893), '明治公園の低い園路': (4258, 6, 914), '明治公園の南西の階段': (4252, 4, 941), '明治公園の店舗棟の屋上': (4280, 17, 876)}
for t, s in ((T, r), (u, q), (w, m)):
    for k, p in t.items():
        hit = any((p[0]+a, p[1], p[2]+c) in s for a in (-1, 0, 1) for c in (-1, 0, 1)); print(k, '歩ける' if hit else '行けない')
        if not hit: err.append((k, p, '行けない'))
# エレベーターの2階と屋上の扉は、床から3マス空いていて、外に立てる
for z in (778, 779, 781, 782, 784, 785, 787, 788):
    for y in (10, 57):
        if not all(soft((4468, y+k, z)) for k in range(3)) or not stand(4467, y, z): err.append(((4468, y, z), 'エレベーターから出られない'))
# 島づたいに歩いているか(園路を通らずに南岸へ着けるか)
if not any(p[2] == 1120 and 380 < p[0] < 490 for p in q): err.append('島を歩けない')
print('1ティックの最大コマンド', busy, 'エラー', len(err), err[:6]); sys.exit(bool(err))
