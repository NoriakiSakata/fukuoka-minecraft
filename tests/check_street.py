"""通りのデータパックをマイクラなしで検査する。使い方: python3 main.py check
文法と上限、ブロックの状態、地下鉄や建物との重なり、横断歩道を渡って駅やワンビルから歩けるかを確かめる。"""
import json, sys
from pack import simulate
from fukuoka.city import build as C
from fukuoka.paths import D
from fukuoka.source.analyze import W
from fukuoka.world import board
E, V, err, busy = simulate('street', sys.argv[2])
SB = {tuple(b[:3]) for b in json.load(open(f'{D}/subway_expect.json'))['blocks']}; LM = {tuple(b[:3]): b[3] for b in json.load(open(f'{D}/landmark_expect.json'))['blocks']}
g, _ = C.ground_raster(); city = {c: b['h'] for b in C.load_buildings(g) for c in b['cells']}
if SB & V.keys(): err.append(('地下鉄と重なる', sorted(SB & V.keys())[:3]))
bad = [p for p in V if 0 <= p[1] <= city.get((p[0], p[2]), -1)]
if bad: err.append(('建物と重なる', len(bad), bad[:3]))
off = [p for p in V if p[1] == 0 and g[p[2]*W+p[0]] != C.ROAD]
if off: err.append(('道路の外', len(off), off[:3]))
hit = [p for p in V if p[1] > 0 and LM.get(p, V[p]) != V[p]]; print('ランドマークが勝つ所', len(hit), hit[:4])
wall = {(board.X+a, y, z) for a in (-1, 0, 1) for y in range(1, 17) for z in range(board.Z0-1, board.Z0+board.COLS+1)}
if wall & V.keys(): err.append(('案内板と重なる', sorted(wall & V.keys())[:3]))
SOFT = {'air', 'light', 'poppy', 'dandelion', 'allium', 'oxeye_daisy', 'azure_bluet', 'oak_wall_sign'}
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
                     ('天神の交差点の北の横断歩道', (2549, 557), (2515, 567), (2512, 550, 2553, 573)), ('福博であい通りの横断歩道', (2598, 691), (2600, 703), (2594, 688, 2608, 708)), ('ワンビルの周りを1周する北西から南東', (2570, 600), (2672, 676), (2560, 560, 2690, 705)), ('ワンビルの東の歩道', (2652, 572), (2676, 664), (2640, 560, 2690, 690)),
                     ('大博通りの前の横断歩道', (4399, 673), (4367, 673), (4365, 670, 4402, 677)), ('駅から西日本シティビル', (4428, 782), (4356, 802), (4340, 740, 4460, 830)), ('駅からはかた駅前通り', (4428, 782), (4230, 767), (4210, 740, 4460, 830)), ('駅から大博通り', (4428, 782), (4335, 635), (4280, 560, 4460, 830))):
    ok = b in reach(a, box); print(n, '歩ける' if ok else '行けない')
    if not ok: err.append((n, '行けない'))
for x0, z0, x1, z1 in ((4370, 670, 4398, 677), (4366, 769, 4394, 776), (4365, 803, 4390, 811)):      # しまがそろっている
    if any(((x, z) in white) != (x % 2 == 0) for x in range(x0, x1) for z in range(z0, z1)): err.append(((x0, z0), '横断歩道のしま'))
print('1ティックの最大コマンド', busy, 'エラー', len(err), err[:6]); sys.exit(bool(err))
