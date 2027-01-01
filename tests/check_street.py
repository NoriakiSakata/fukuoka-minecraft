"""通りのデータパックをマイクラなしで検査する。使い方: python3 main.py check
文法と上限、ブロックの状態、地下鉄や建物との重なり、横断歩道を渡って駅やワンビルから歩けるか、橋から屋台へ歩けるかを確かめる。"""
import json, sys
from pack import simulate
from fukuoka.city import build as C
from fukuoka.paths import D
from fukuoka.landmarks.common import edge
from fukuoka.source.analyze import W
from fukuoka.streets.haruyoshi_bridge import build as haruyoshi
from fukuoka.streets.shiyakusho_dori import build as shiyakusho
from fukuoka.streets.nakasu_yatai import hotels
from fukuoka.streets.signals import BOX
from fukuoka.world import board
E, V, err, busy = simulate('street', sys.argv[2])
SB = {tuple(b[:3]) for b in json.load(open(f'{D}/subway_expect.json'))['blocks']}; LM = {tuple(b[:3]): b[3] for b in json.load(open(f'{D}/landmark_expect.json'))['blocks']}
g, _ = C.ground_raster(); city = {c: b['h'] for b in C.load_buildings(g) for c in b['cells']}
if SB & V.keys(): err.append(('地下鉄と重なる', sorted(SB & V.keys())[:3]))
skin = {c for b in C.load_buildings(g) if b['id'].startswith((hotels.BLUE, hotels.GOLD)) for c in edge(b['cells'])}      # 外壁を作り直したホテル
bad = [p for p in V if 0 <= p[1] <= city.get((p[0], p[2]), -1) and not ((p[0], p[2]) in skin and p[1] > 0)]
if bad: err.append(('建物と重なる', len(bad), bad[:3]))
bridge = lambda p: haruyoshi.NORTH <= haruyoshi.across((p[0], p[2])) < haruyoshi.END+1 and p[0] < 3392      # 春吉橋と橋上広場
yatai = lambda p: 3070 < p[0] < 4000                 # 中洲の屋台街。ほかは博多駅前の道路
naka = lambda p: 2795 <= p[0] <= 2895 and p[2] < 365 and g[p[2]*W+p[0]] == C.BRIDGE      # 赤煉瓦文化館の前の西中島橋
off = [p for p in V if p[1] == 0 and not bridge(p) and not naka(p) and not (shiyakusho.MEIJI_BRIDGE(p[0], p[2]) and g[p[2]*W+p[0]] == C.BRIDGE) and (g[p[2]*W+p[0]] == C.ROAD) == yatai(p)]
BACK = {2: (0, 1), 3: (0, -1), 4: (1, 0), 5: (-1, 0)}      # 灯りの向きと、箱のある側
for x, y, z, f, b in E['frames']:
    if (x, y, z) in V or (x, y, z) in LM or V.get((x+BACK[f][0], y, z+BACK[f][1])) != BOX: err.append(((x, y, z), '信号機の灯りの場所'))
print('信号機の灯り', len(E['frames']))
if off: err.append(('道路の外か、屋台街が道路の上', len(off), off[:3]))
hit = [p for p in V if p[1] > 0 and LM.get(p, V[p]) != V[p]]; print('ランドマークが勝つ所', len(hit), hit[:4])
wall = {(board.X+a, y, z) for a in (-1, 0, 1) for y in range(1, 17) for z in range(board.Z0-1, board.Z0+board.COLS+1)}
if wall & V.keys(): err.append(('案内板と重なる', sorted(wall & V.keys())[:3]))
SOFT = {'air', 'light', 'poppy', 'dandelion', 'allium', 'oxeye_daisy', 'azure_bluet', 'oak_wall_sign'} | {f'{c}_wall_banner' for c in ('red', 'blue', 'orange', 'black', 'green', 'brown', 'white')}
def free(p):
    b = LM.get(p, V.get(p)); return p not in wall and (b.split('[')[0] in SOFT if b else p[1] > city.get((p[0], p[2]), 0))
def reach(a, box):
    seen = {a}; q = [a]
    while q:
        x, z = q.pop()
        for n in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if n not in seen and box[0] <= n[0] < box[2] and box[1] <= n[1] < box[3] and all(free((n[0], y, n[1])) for y in (1, 2)): seen.add(n); q.append(n)
    return seen
white = {(x, z) for (x, y, z), b in V.items() if y == 0 and b == 'white_concrete'}
for n, a, b, box in (('北の横断歩道', (4398, 772), (4362, 772), (4360, 769, 4402, 776)), ('南の横断歩道', (4396, 806), (4360, 806), (4358, 803, 4400, 811)), ('西の横断歩道', (4355, 771), (4355, 793), (4352, 769, 4358, 796)),
                     ('ワンビルからパルコへの横断歩道', (2584, 652), (2543, 662), (2540, 640, 2592, 672)), ('天神の交差点の南の横断歩道', (2565, 603), (2529, 614), (2526, 596, 2570, 618)), ('天神の交差点の東の横断歩道', (2569, 586), (2567, 568), (2560, 564, 2580, 590)),
                     ('天神の交差点の北の横断歩道', (2549, 557), (2515, 567), (2512, 550, 2553, 573)), ('昭和通りの西の横断歩道', (2787, 340), (2804, 367), (2782, 336, 2809, 371)), ('昭和通りの東の横断歩道', (2817, 321), (2834, 349), (2812, 316, 2841, 353)), ('昭和通りのブリッククロスの前の横断歩道', (2712, 376), (2729, 408), (2704, 370, 2736, 412)), ('赤煉瓦文化館の前の横断歩道', (2816, 366), (2831, 364), (2812, 358, 2834, 372)), ('福博であい通りの横断歩道', (2598, 691), (2600, 703), (2594, 688, 2608, 708)), ('ワンビルの周りを1周する北西から南東', (2570, 600), (2672, 676), (2560, 560, 2690, 705)), ('ワンビルの東の歩道', (2652, 572), (2676, 664), (2640, 560, 2690, 690)),
                     ('福岡駅通りの北の入口', (2466, 614), (2480, 611), (2455, 604, 2490, 622)), ('明治通りのパルコ新館の西の横断歩道', (2403, 606), (2407, 626), (2394, 600, 2416, 632)), ('福岡駅通りの南', (2484, 665), (2502, 690), (2478, 650, 2512, 704)),
                     ('市役所の前から公園へ', (2806, 645), (2829, 640), (2795, 622, 2835, 662)), ('公園の南西の角から警察署へ', (2862, 770), (2846, 800), (2836, 764, 2872, 806)), ('明治通りの市役所通りの横断歩道', (2763, 515), (2764, 538), (2756, 510, 2772, 542)), ('明治通りの川ぞいの横断歩道', (2943, 470), (2946, 491), (2936, 464, 2954, 496)), ('大博通りの前の横断歩道', (4399, 673), (4367, 673), (4365, 670, 4402, 677)), ('駅から西日本シティビル', (4428, 782), (4356, 802), (4340, 740, 4460, 830)), ('駅からはかた駅前通り', (4428, 782), (4230, 767), (4210, 740, 4460, 830)), ('駅から大博通り', (4428, 782), (4335, 635), (4280, 560, 4460, 830))):
    ok = b in reach(a, box); print(n, '歩ける' if ok else '行けない')
    if not ok: err.append((n, '行けない'))
for x0, z0, x1, z1 in ((4370, 670, 4398, 677), (4366, 769, 4394, 776), (4365, 803, 4390, 811)):      # しまがそろっている
    if any(((x, z) in white) != (x % 2 == 0) for x in range(x0, x1) for z in range(z0, z1)): err.append(((x0, z0), '横断歩道のしま'))
stalls = sorted(p for p, b in V.items() if b.startswith('smoker')); go = reach((3352, 684), (3340, 670, 3520, 812)); lost = [p for p in stalls if (p[0], p[2]+5) not in go]
print('屋台', len(stalls), '橋から歩いて行けない屋台', len(lost), '清流公園の先まで', '歩ける' if (3506, 806) in go else '行けない')
if len(stalls) != 18 or lost or (3506, 806) not in go: err.append(('屋台', len(stalls), lost))
gap = min(sum(V.get((x, 0, z), '') == 'bricks' and all(free((x, y, z)) for y in (1, 2)) for z in range(s[2]+5, s[2]+20)) for s in stalls for x in (s[0]-1, s[0], s[0]+1)); print('屋台の前の通路', gap, 'マス以上')
if gap < 2: err.append(('屋台の前がせまい', gap))
deck = {(p[0], p[2]) for p in V if p[1] == 0 and bridge(p)}; across = reach((3352, 687), (3270, 620, 3400, 720))      # 橋の上を、天神の側から中洲の側まで
for n, a in (('天神の側の広場のはし', (3318, 696)), ('北の歩道', (3310, 657)), ('中洲の側', (3372, 672))):
    ok = any((a[0]+i, a[1]+j) in across for i in (-1, 0, 1) for j in (-1, 0, 1)); print('春吉橋', n, '歩ける' if ok else '行けない')
    if not ok: err.append(('春吉橋', n, '行けない'))
fall = [(x, z) for x, z in across & deck for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x+a, z+b) not in deck and g[(z+b)*W+x+a] == C.WATER and (x+a, 1, z+b) not in V]
if fall: err.append(('高欄が切れて川へ落ちる', len(fall), fall[:4]))
hole = [c for c in deck if g[c[1]*W+c[0]] == C.WATER and V.get((*c[:1], -2, c[1])) not in ('water', 'smooth_stone')]
if hole: err.append(('橋の下に水がない', hole[:3]))
print('1ティックの最大コマンド', busy, 'エラー', len(err), err[:6]); sys.exit(bool(err))
