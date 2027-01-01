"""福岡パルコの周りのビル。明治通りぞいと、南隣の西鉄の駅の側。輪郭と高さはPLATEAU。
ソラリアステージの横すじの壁だけは写真から決めた。ほかは用途と高さから選んだ色と窓の型で、実物の色ではない(推定)。店の名前、ロゴ、看板は作らない。
新天町の商店街は、別に作るので手を付けない"""
import json, random
from fukuoka.landmarks.akarenga_town import build as town
from fukuoka.landmarks.akarenga_town.build import GLASS, HOME, OFFICE, axis, rooftop, skin
from fukuoka.landmarks.common import V, edge
from fukuoka.landmarks.parco.shape import MAIN, NEW, at, uv
from fukuoka.paths import D
from fukuoka.source.analyze import conv
BOX = (2360, 500, 2585, 800)
STAGE, PARK = '563b61f0', '53b5f9c3'                                       # ソラリアステージと、新館の南隣の、屋上が駐車場のビル
SKIP = (MAIN, NEW, '432c4f98', '14863a0c', '46c05066', 'd7cb48b9', '17e6092a', '9efeddc3', 'f74937ec', 'd0925b64')      # パルコ、新天町、ワンビル
KNOWN = {STAGE: ('light_gray_terracotta', 'polished_andesite', 'gray_stained_glass', 'ribbon', 9), PARK: ('smooth_quartz', 'white_concrete', GLASS, 'grid', 6)}
STATUS = [dict(name='ソラリアステージ', level='photo', ids=(STAGE,), label=False), dict(name='パルコの周りのビル', level='guess', ids=lambda B: [b['id'][5:13] for b, st in targets(B) if b['id'][5:13] != STAGE], key=(BOX, SKIP), label=False)]

def targets(B):
    done = {b['id'] for b, _ in town.targets(B)} | set(town.SKIP); x0, z0, x1, z1 = BOX
    for b in B:
        S = b['cells']; i = b['id'][5:13]; x, z = sum(c[0] for c in S)/len(S), sum(c[1] for c in S)/len(S)
        if b['id'] in done or b['id'][:13] in town.SKIP or i in SKIP or not (x0 <= x < x1 and z0 <= z < z1) or len(S) < 40 or b['h'] < 7: continue
        yield b, KNOWN.get(i)
def shelters(B):
    """歩道に立つ小さな建物(地下街の入口やバス停の屋根)。箱のままだと壁に見えるので、ガラス張りの屋根つきにする。中の様子は推定"""
    n = 0
    for b in B:
        S = b['cells']; x, z = sum(c[0] for c in S)/len(S), sum(c[1] for c in S)/len(S)
        if not (2500 <= x < 2625 and 555 <= z < 785) or b['h'] > 5 or len(S) > 90: continue
        e = edge(S); n += 1; posts = {k(e, key=f) for k in (min, max) for f in (lambda c: (c[0]+c[1], c), lambda c: (c[0]-c[1], c))}      # 4すみの柱
        for c in S:
            for y in range(1, b['h']+2): V[c[0], y, c[1]] = 'air'
            if c in e:
                for y in (1, 2, 3): V[c[0], y, c[1]] = 'polished_blackstone' if c in posts else 'glass'
            elif (c[0]+c[1]) % 3 == 0: V[c[0], 1, c[1]] = 'birch_slab[type=bottom]'
            V[c[0], 4, c[1]] = 'sea_lantern' if c not in e and (c[0]+c[1]) % 4 == 0 else 'polished_deepslate'
    return n
def parco_town(B, g):
    foot = {b['id']: conv(b['foot'][0])[0] for b in json.load(open(f'{D}/bldg.json')) if b['foot']}; n = 0; by = {b['id'][5:13]: b for b in B}
    for b, st in targets(B):
        r = random.Random(b['id']); st = st or r.choice(HOME if str(b['u']) in ('411', '412', '413', '414', '415') else OFFICE); fl = b['fl'] if 3 <= b['h']/b['fl'] <= 5.5 else max(1, round(b['h']/3.6)); fl = min(fl, max(1, b['h']//3))
        skin(b['cells'], b['h'], fl, st, axis([tuple(p) for p in foot[b['id']]]), r); rooftop(b['cells'], b['h'], r, st); n += 1
    solid = {c for b in B if b['h'] > 6 for c in b['cells']}               # 福岡駅通りの南の、2本の空中通路。空中写真に屋根が写る。高さは推定
    for v0, v1 in ((55.5, 64.5), (85, 91)):
        A = {at(u/2, v/2) for u in range(-40, 20) for v in range(round(v0*2), round(v1*2))}-solid
        for c in A:
            v = uv(c)[1]; rim = v < v0+1 or v > v1-1.2
            for y in range(8, 13): V[c[0], y, c[1]] = 'light_gray_concrete' if y in (8, 12) else ('white_stained_glass' if y < 11 else 'smooth_quartz') if rim else 'air'
    print('パルコの周りのビル', n, '歩道の小さな屋根', shelters(B))
    return {}
