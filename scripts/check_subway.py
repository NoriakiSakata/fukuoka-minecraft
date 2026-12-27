"""地下鉄のデータパックをマイクラなしで検査する。使い方: python3 scripts/check_subway.py <commands.json> <blocks.json>
文法と上限、線路のつながり、地上からホームまで歩けるかを確かめる。"""
import glob, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_city as K
from analyze import D, W
F = f'{D}/build/fukuoka_subway/data/fukuoka/function/subway'
CMD, BLK = json.load(open(sys.argv[1])), {k[10:] for k in json.load(open(sys.argv[2]))}
E = json.load(open(f'{D}/subway_expect.json')); V = {tuple(b[:3]): b[3] for b in E['blocks']}; err = []; got = {}; loaded = set()
def rd(f):
    for l in open(f):
        l = l.rstrip(); m = re.match(r'function fukuoka:subway/m(\d+) \{(.*)\}$', l)
        if m: yield from ('fill '+v for v in re.findall(r'a\d+:"([^"]*)"', m[2]))
        else: yield l
names = {os.path.relpath(f, F)[:-11] for f in glob.glob(f'{F}/**/*.mcfunction', recursive=True)}
for f in [f'{F}/go.mcfunction']+sorted(glob.glob(f'{F}/t*/p.mcfunction')):
    for l in rd(f):
        t = l.split(' ', 8); a = l.split()
        for m in re.findall(r'(?:function|schedule clear) fukuoka:subway/([\w/]+)', l):
            if m not in names: err.append((l[:90], '呼び先'))
        if a[0] == 'forceload':
            x0, z0, x1, z1 = map(int, a[2:6]); s = {(i, j) for i in range(x0//16, x1//16+1) for j in range(z0//16, z1//16+1)}
            if len(s) > 256: err.append((l, 'forceload'))
            (loaded.update if a[1] == 'add' else loaded.difference_update)(s)
        if a[0] == 'fill':
            x, y, z, x2, y2, z2 = map(int, a[1:7])
            if (x2-x+1)*(y2-y+1)*(z2-z+1) > 32768 or a[8:] != ['strict']: err.append((l, '上限か形'))
            for i in range(x, x2+1):
                for j in range(z, z2+1):
                    if (i//16, j//16) not in loaded: err.append((l, '未読込'))
                    for q in range(y, y2+1): got[i, q, j] = a[7]
        if a[0] == 'setblock': got[int(a[1]), int(a[2]), int(a[3])] = a[4].split('{')[0]
if loaded: err.append(('forceloadが残る', len(loaded)))
if got != V: err.append(('計画と違う', len(set(got.items()) ^ set(V.items()))))
for b in {v.split('[')[0] for v in V.values()}:
    if b not in BLK: err.append((b, 'ブロック名'))
# 線路が切れていないか
P = E['path']; R = {(x, z): (y, b) for (x, y, z), b in V.items() if 'rail' in b}
if len(R) != len(P): err.append(('線路の数', len(R), len(P)))
for a, b in zip(P, P[1:]+P[:1]):
    if abs(R[tuple(a)][0]-R[tuple(b)][0]) > 1 or abs(a[0]-b[0])+abs(a[1]-b[1]) != 1: err.append((a, b, '線路の段差'))
for x, z in R:
    y = R[x, z][0]
    if any(V.get((x, y+k, z), 'stone').split('[')[0] not in ('air', 'oak_wall_sign') for k in (1, 2)): err.append((x, y, z, '線路の上がふさがっている'))
# 地上からホームまで歩けるか(1段ずつ上り下り)
g = open(f'{D}/ground_city.bin', 'rb').read(); SOFT = ('air', 'oak_sign', 'oak_wall_sign', 'stone_button', 'polished_blackstone_button', 'rail', 'powered_rail')
def b(p): return V[p].split('[')[0] if p in V else 'air' if p[1] > 0 else 'stone'
soft = lambda p: b(p) in SOFT
stand = lambda x, y, z: soft((x, y, z)) and soft((x, y+1, z)) and not soft((x, y-1, z))
for s in json.load(open(f'{D}/subway_plan.json'))['stops']:
    for e in s['exits']:
        q = tuple(e['foot'][i]+e['d'][i]*16 for i in (0, 1)); st = [(q[0], 1, q[1])]; seen = set(st); hit = False
        while st and not hit:
            x, y, z = st.pop()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (0, 1, -1):
                    n = (x+dx, y+dy, z+dz)
                    if n in seen or not stand(*n) or abs(n[0]-q[0]) > 200 or (n[1] > 0 and abs(n[0]-q[0])+abs(n[2]-q[1]) > 24): continue
                    if dy == 1 and not soft((x, y+2, z)) or dy == -1 and not soft((n[0], n[1]+2, n[2])): continue
                    seen.add(n); st.append(n)
                    if n == (s['x']-6, -19, s['z']): hit = True
        print(s['name'], '出口', q, 'ホームまで歩ける' if hit else '行けない', '地上の色', g[q[1]*W+q[0]])
        if not hit: err.append((s['name'], q, '行けない'))
print('エラー', len(err), err[:6]); sys.exit(bool(err))
