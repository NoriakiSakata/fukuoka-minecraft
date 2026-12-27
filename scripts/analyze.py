"""範囲の集計と見積もり。data/*.json → data/analysis.json, data/map_data.json"""
import json, math, os, sys, collections, statistics as st, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import to_mc
W, H, T = 4880, 1760, 160          # 305×110チャンク。1区画160m=100チャンク
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
L = lambda n: json.load(open(f'{D}/{n}.json'))

def area(r): return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(r, r[1:]+r[:1])))/2
def cent(r):
    s = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(r, r[1:]+r[:1]))
    if abs(s) < 1e-9: return r[0]
    return tuple(sum((a[k]+b[k])*(a[0]*b[1]-b[0]*a[1]) for a, b in zip(r, r[1:]+r[:1]))/(3*s) for k in (0, 1))
def spans(rs, lim=(0, 0, W, H)):
    """マス目の中心が内側に入るかで塗る。(z, x開始, x終了) を返す"""
    zs = [p[1] for p in rs[0]]
    for z in range(max(lim[1], math.floor(min(zs)-.5)), min(lim[3]-1, math.floor(max(zs)+.5))+1):
        c = z+.5; xs = []
        for r in rs:
            for a, b in zip(r, r[1:]+r[:1]):
                if (a[1] <= c) != (b[1] <= c): xs.append(a[0]+(c-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            i, j = max(lim[0], math.ceil(a-.5)), min(lim[2], math.ceil(b-.5))
            if j > i: yield z, i, j
def near(poly):
    """緯度経度のまま、範囲の近くにあるかを先に調べる(変換を減らして速くする)"""
    o = poly[0]
    return max(p[0] for p in o) > 33.5795 and min(p[0] for p in o) < 33.5975 and max(p[1] for p in o) > 130.3705 and min(p[1] for p in o) < 130.4250
def conv(poly): return [[to_mc(p[0], p[1]) for p in r[:-1]] for r in poly]
def rects(rows):
    """行ごとの区間を、区画の境目で切って縦に結合。長方形の数を返す"""
    n = 0; prev = {}; pz = None
    for z in sorted(rows):
        cur = set()
        for a, b in rows[z]:
            while a < b:
                e = min(b, (a//T+1)*T); cur.add((a, e)); a = e
        n += len(cur if pz != z-1 or z % T == 0 else cur-prev); prev = cur; pz = z
    return n
def runs(cells):
    """周囲のマスを直線の区間に分ける。横向き→残りを縦向き"""
    left = set(cells); out = []
    for dx, dz in ((1, 0), (0, 1)):
        for c in sorted(left):
            if c not in left or (c[0]-dx, c[1]-dz) in left: continue
            n = 1
            while (c[0]+dx*n, c[1]+dz*n) in left: n += 1
            if n > 1 or dz: 
                out.append(n); left -= {(c[0]+dx*i, c[1]+dz*i) for i in range(n)}
    return out

if __name__ == '__main__':
    R = {}
    ground = bytearray(W*H); luse = L('luse'); la = collections.Counter(); water = []; parks = []
    code = {c: i+1 for i, c in enumerate(sorted({x['class'] for x in luse}))}
    for x in luse:
        for p in map(conv, filter(near, x['poly'])):
            for z, a, b in spans(p): ground[z*W+a:z*W+b] = bytes([code[x['class']]])*(b-a)
            q = cent(p[0])
            if x['class'] in ('204', '217') and any(0 <= a < W and 0 <= b < H for a, b in p[0]):
                (water if x['class'] == '204' else parks).append([[[round(v, 1) for v in s] for s in r] for r in p])
    for k, v in code.items(): la[k] = ground.count(v)
    R['luse_m2'] = dict(la); R['luse_none_m2'] = ground.count(0)
    tr = L('tran'); road = bytearray(W*H); tn = 0
    for x in tr:
        hit = 0
        for p in map(conv, filter(near, x['poly'])):
            for z, a, b in spans(p): road[z*W+a:z*W+b] = b'\1'*(b-a); hit = 1
        tn += hit
    R['road_n'], R['road_m2'] = tn, road.count(1)
    # 地面:道路 > 水面 > 公園 > その他
    g2 = bytearray(W*H); wc, pc = code['204'], code['217']
    for i in range(W*H): g2[i] = 1 if road[i] else 2 if ground[i] == wc else 3 if ground[i] == pc else 0
    cnt = collections.Counter()
    for k in (1, 2, 3):
        rows = {}
        for z in range(H):
            row = g2[z*W:(z+1)*W]; rr = []; i = row.find(k)
            while i >= 0:
                j = i
                while j < W and row[j] == k: j += 1
                rr.append((i, j)); i = row.find(k, j)
            rows[z] = rr
        cnt[k] = rects(rows)
    R['ground_cmds'] = {'道路': cnt[1], '水面': cnt[2], '公園': cnt[3]}
    B = []; E0 = collections.Counter(); EP = collections.Counter()
    for b in L('bldg'):
        if not any(map(near, b['foot'])): continue
        ps = [conv(p) for p in b['foot']]; big = max(ps, key=lambda p: area(p[0])); c = cent(big[0])
        if not (0 <= c[0] < W and 0 <= c[1] < H): continue
        mh = float(b['measuredHeight']); h = round(b['z1']-b['z0'], 2)   # LOD1の高さ(点群の中央値)を採用。計測高さは隣の高層棟を拾うことがある
        rows = collections.defaultdict(list); cells = set()
        for p in ps:
            for z, i, j in spans(p): rows[z].append((i, j)); cells.update((x, z) for x in range(i, j))
        s = int(b.get('storeysAboveGround') or 0)
        hb = max(3, round(h)); fl = s if 0 < s < 200 and hb/s >= 2.5 else max(1, round(h/3.5))
        per = [(x, z) for x, z in cells if not {(x+1, z), (x-1, z), (x, z+1), (x, z-1)} <= cells]
        rn = runs(per); rc = rects(rows)
        PX = 2480 <= c[0] < 2688 and 592 <= c[1] < 800
        for E in (E0, EP) if PX else (E0,):
          E['n'] += 1; E['footprint'] += len(cells); E['volume'] += len(cells)*hb; E['roof_cmd'] += rc; E['wall_cmd'] += len(rn)
          E['win_cmd'] += sum(1 for n in rn if n >= 3)*fl; E['floor_cmd'] += rc*max(0, fl-1); E['floor_blk'] += len(cells)*max(0, fl-1)
          E['wall_blk'] += len(per)*hb; E['roof_blk'] += len(cells); E['zero'] += not cells
        B.append(dict(id=b['id'], h=h, mh=mh, z0=b['z0'], fl=s, u=b.get('usage'), st=b.get('buildingStructureType'), lod2=b['lod2'], foot_src=b['foot_src'],
                      c=[round(c[0], 1), round(c[1], 1)], a=round(sum(area(p[0]) for p in ps), 1), p=[[[round(v, 1) for v in q] for q in r] for r in big]))
    hs = sorted(x['h'] for x in B); R['n'] = len(B); R['est'] = dict(E0); R['est_pilot'] = dict(EP)
    R['height'] = dict(min=hs[0], median=st.median(hs), mean=round(st.mean(hs), 2), p90=hs[int(.9*len(hs))], p99=hs[int(.99*len(hs))], max=hs[-1])
    R['hist'] = {k: sum(a <= h < b for h in hs) for k, a, b in (('0-5', 0, 5), ('5-10', 5, 10), ('10-20', 10, 20), ('20-31', 20, 31), ('31-45', 31, 45), ('45-60', 45, 60), ('60-100', 60, 100), ('100+', 100, 1e9))}
    R['lod2'] = sum(x['lod2'] for x in B); R['bad_storeys'] = sum(not 0 < x['fl'] < 200 for x in B)
    R['h_diff'] = dict(over1=sum(abs(x['mh']-x['h']) > 1 for x in B), over3=sum(abs(x['mh']-x['h']) > 3 for x in B), over10=sum(abs(x['mh']-x['h']) > 10 for x in B))
    R['small'] = {'<10m2': sum(x['a'] < 10 for x in B), '<20m2': sum(x['a'] < 20 for x in B)}
    R['usage'] = collections.Counter(x['u'] for x in B).most_common()
    json.dump(R, open(f'{D}/analysis.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(dict(b=B, water=water, parks=parks), open(f'{D}/map_data.json', 'w'), ensure_ascii=False)
    open(f'{D}/ground.bin', 'wb').write(g2)
    print(json.dumps(R, ensure_ascii=False, indent=0))
    print('高い順'); 
    for x in sorted(B, key=lambda x: -x['h'])[:15]: print(x['h'], x['mh'], x['fl'], x['c'], x['a'], x['u'], x['lod2'], x['id'])
    for n, X, Z, r in (('博多駅', 4570, 765, 160), ('天神', 2570, 690, 170), ('ワンビル推定地', 2640, 650, 90)):
        print('##', n)
        for x in sorted((x for x in B if abs(x['c'][0]-X) < r and abs(x['c'][1]-Z) < r and x['a'] > 700), key=lambda x: -x['a']): print(x['h'], x['mh'], x['fl'], x['c'], x['a'], x['u'], x['lod2'], x['id'])
    print('大きな水面'); 
    for p in sorted(water, key=lambda p: -area(p[0]))[:10]:
        q = p[0]; print(round(area(q)), 'x %d..%d z %d..%d' % (min(a[0] for a in q), max(a[0] for a in q), min(a[1] for a in q), max(a[1] for a in q)), 'holes', len(p)-1)
    print('大きな公園')
    for p in sorted(parks, key=lambda p: -area(p[0]))[:8]:
        q = p[0]; print(round(area(q)), 'x %d..%d z %d..%d' % (min(a[0] for a in q), max(a[0] for a in q), min(a[1] for a in q), max(a[1] for a in q)), 'holes', len(p)-1)
