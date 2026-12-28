"""地下鉄空港線の経路と地上出口を決める。data/subway_plan.json に書き出す。
先に build_city.py を実行しておく(地面の塗り分けを使う)。"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import to_mc
from analyze import D, W, H
import build_city as C
STOPS = [('大濠公園', 'ohori', 749, 730), ('天神', 'tenjin', 2515, 596), ('中洲川端', 'nakasu', 3233, 228), ('博多', 'hakata', 4567, 739)]
STEP, FLAT, END = 60, 52, 44     # 実際の線路からこれだけ離れたら曲がる / 駅の前後の直線 / 折り返しまで

def real_line():
    seg = []
    for f in json.load(open(f'{D}/extracted/related/40130_fukuoka-shi_city_2022_railway.geojson'))['features']:
        if '空港線' in f['properties']['路線名']:
            s = [to_mc(a[1], a[0]) for a in f['geometry']['coordinates']]; seg.append(s if s[0][0] < s[-1][0] else s[::-1])
    seg.sort(key=lambda s: s[0][0]); return [p for s in seg for p in s]
def zat(line, x):
    for a, b in zip(line, line[1:]):
        if a[0] <= x <= b[0] and b[0] > a[0]: return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
def axis(line):
    """東向きに進みながら、縦横の直線だけで実際の線路を追う。頂点の一覧を返す"""
    pts = [(STOPS[0][2]-END, STOPS[0][3])]; z = STOPS[0][3]
    for (_, _, xa, za), (_, _, xb, zb) in zip(STOPS, STOPS[1:]):
        x, last = xa+FLAT, xb-FLAT; px = -99
        while x < last:
            r = zat(line, x)
            if abs(r-z) >= STEP/2 and x-px >= 24 and last-x > 40:
                f = zat(line, min(x+STEP//2, last)); n = round(f if abs(f-z) > abs(r-z) else r)
                if abs(n-z) >= 24: pts += [(x, z), (x, n)]; z, px = n, x
            x += 1
        if z != zb:                            # 駅の手前で高さ(Z)を駅に合わせる
            if abs(zb-z) < 20:                 # 近すぎる段は、直前の段の行き先を駅に合わせる
                a, _ = pts.pop(); pts.append((a, zb))
            else: pts += [(last, z), (last, zb)]
            z = zb
    return pts+[(STOPS[-1][2]+END, z)]
def reachable(solid, c, zc, R):
    """駅の周りで、建物と水面を避けて歩ける一番広い場所。囲まれた中庭を出口の候補から外す"""
    x0, x1, z0, z1 = max(0, c-R), min(W, c+R), max(0, zc-R), min(H, zc+R); seen, best = set(), set()
    for z in range(z0, z1, 7):
        for x in range(x0, x1, 7):
            if solid[z*W+x] or (x, z) in seen: continue
            comp, st = {(x, z)}, [(x, z)]
            while st:
                a, b = st.pop()
                for q in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                    if x0 <= q[0] < x1 and z0 <= q[1] < z1 and q not in comp and not solid[q[1]*W+q[0]]: comp.add(q); st.append(q)
            seen |= comp
            if len(comp) > len(best): best = comp
    return best
def exits(bad, solid, c, zc):
    """改札階から通路でつながる出口。5マス幅の階段と前後が、建物・車道・水面に重ならない場所を探す"""
    R = 170; ok = reachable(solid, c, zc, R+20); x0, z0 = c-R-20, zc-R-20; n = 2*R+40
    S = [[0]*(n+1) for _ in range(n+1)]
    for j in range(n):
        s = 0
        for i in range(n):
            x, z = x0+i, z0+j; s += 1 if not (0 <= x < W and 0 <= z < H) or bad[z*W+x] else 0; S[j+1][i+1] = S[j][i+1]+s
    free = lambda a, b, p, q: S[q-z0+1][p-x0+1]-S[b-z0][p-x0+1]-S[q-z0+1][a-x0]+S[b-z0][a-x0] == 0
    out = []
    for side in (-1, 1):
        best = None
        for fz in range(zc+side*14, zc+side*R, side):
            for fx in range(c-R, c+R):
                px = min(max(fx, c-11), c-3); leg = (0, side) if fx == px else (1 if fx > px else -1, 0); cost = abs(fz-zc)+abs(fx-px)
                if best and cost >= best[0]: continue
                for d in ((1, 0), (-1, 0), (0, side)):
                    if leg[0]*d[0]+leg[1]*d[1] < 0: continue
                    a, b = 4, 15; p = (fx+d[0]*a, fz+d[1]*a); q = (fx+d[0]*b, fz+d[1]*b); ox, oz = (0, 3) if d[0] else (3, 0)
                    r = (min(p[0], q[0])-ox, min(p[1], q[1])-oz, max(p[0], q[0])+ox, max(p[1], q[1])+oz)
                    if free(*r) and q in ok: best = (cost, fx, fz, d, px); break
        if best: out.append(dict(foot=best[1:3], d=best[3], px=best[4], length=best[0]))
    return out
if __name__ == '__main__':
    line = real_line(); A = axis(line)
    g, _ = C.ground_raster(); B = C.load_buildings(g); bad = bytearray(1 if v in (C.ROAD, C.WATER, C.BRIDGE) else 0 for v in g)
    for b in B:
        for x, z in b['cells']:
            if 0 <= x < W and 0 <= z < H: bad[z*W+x] = 1
    solid = bytearray(1 if v == C.WATER else 0 for v in g)
    for b in B:
        for x, z in b['cells']:
            if 0 <= x < W and 0 <= z < H: solid[z*W+x] = 1
    # これから作り込む場所には出口を作らない(博多駅ビルと線路、ワンビル予定地)
    for x0, z0, x1, z1 in ((4450, 580, 4645, 1010), (2575, 610, 2685, 697)):
        for z in range(z0, z1): bad[z*W+x0:z*W+x1] = b'\1'*(x1-x0)
    dev = max(min(math.dist((x, z), p) for i, (u, v) in enumerate(zip(line, line[1:])) for t in range(11) for p in [(u[0]+t/10*(v[0]-u[0]), u[1]+t/10*(v[1]-u[1]))]) for a, b in zip(A[1:], A[2:-1]) for k in range(0, 11) for x, z in [(a[0]+k/10*(b[0]-a[0]), a[1]+k/10*(b[1]-a[1]))])
    P = dict(axis=A, stops=[dict(name=n, key=k, x=x, z=z, exits=exits(bad, solid, x, z)) for n, k, x, z in STOPS])
    # 博多駅の南側の出口は、実物に合わせて博多口の大屋根の北の端に置く。改札階から駅ビルの下を通る。
    # 下り口は駅ビルのほう(東)を向き、広場側はガラスでふさぐ。通路は階段とぶつからないよう、隣の列(lane)を通って裏から折り返す
    h = next(s for s in P['stops'] if s['key'] == 'hakata'); h['exits'][1] = dict(foot=(4445, 763), d=(1, 0), px=4556, lane=768, length=145, glass=True)
    json.dump(P, open(f'{D}/subway_plan.json', 'w'), ensure_ascii=False)
    print('頂点', len(A), '全長', sum(abs(a[0]-b[0])+abs(a[1]-b[1]) for a, b in zip(A, A[1:])), '実際の線路から最大%.0fm' % dev, '最短の直線', min(abs(a[0]-b[0])+abs(a[1]-b[1]) for a, b in zip(A, A[1:])))
    print(A)
    for s in P['stops']: print(s)
