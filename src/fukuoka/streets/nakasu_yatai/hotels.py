"""屋台街の裏に立つ2棟のホテルの外壁。夜の写真で、青と金色に照らされて見える建物。
位置、輪郭、高さはPLATEAUのまま、外側の1マスだけを置きかえる。窓の割り付けは推定で、名前とロゴは作らない。"""
import math
from fukuoka.city import build as C
from fukuoka.landmarks.common import V, edge
from fukuoka.source.analyze import W
STATUS = [dict(name='中洲の川ぞいのホテル', level='photo', ids=('26174dc9', '45afc2f4',), label=False)]      # 作り込みの地図(render/progress.py)の記録
BLUE, GOLD = 'bldg_26174dc9', 'bldg_45afc2f4'
ALONG, RIVER = (.73, .68), (-.68, .73)         # 川にそう向きと、川を向く向き

def faces(cells):
    """外側のマスを (壁の向き, 左からの位置) に分ける"""
    dot = lambda a, b: a[0]*b[0]+a[1]*b[1]; out = {}
    for c in edge(cells):
        n = [sum(d[i] for d in ((a, b) for a in range(-4, 5) for b in range(-4, 5)) if (c[0]+d[0], c[1]+d[1]) not in cells) for i in (0, 1)]
        l = math.hypot(*n) or 1; r, a = dot(n, RIVER)/l, dot(n, ALONG)/l
        f = 'river' if r > .7 else 'bridge' if a < -.7 else 'other'; out[c] = f, dot(c, ALONG if f != 'bridge' else RIVER)
    low = {f: min(u for g, u in out.values() if g == f) for f in {f for f, _ in out.values()}}
    return {c: (f, int(u-low[f])) for c, (f, u) in out.items()}
def glow(c, cells, y, level, free):
    """壁の外側に、目に見えない明かりを置く"""
    for a, b in ((-1, 0), (0, 1), (0, -1), (1, 0)):
        p = (c[0]+a, c[1]+b)
        if p not in cells and p in free: V.setdefault((p[0], y, p[1]), f'light[level={level}]'); return
def hotels(B, g):
    pick = lambda i: next(b for b in B if b['id'].startswith(i)); built = {c for b in B for c in b['cells']}
    blue, gold = pick(BLUE), pick(GOLD); done = []
    around = lambda s: {(x+a, z+b) for x, z in edge(s) for a in range(-3, 4) for b in range(-3, 4)}-built
    # --- 青く照らされた棟。橋の側は白いタイルに、室外機の並ぶ奥まったベランダ
    S, H = blue['cells'], blue['h']; F = faces(S); free = around(S); wide = max(u for f, u in F.values() if f == 'bridge')
    for c, (f, u) in F.items():
        for y in range(1, H+1):
            if f == 'river':
                b = 'blue_ice' if u % 4 == 0 else 'blue_wool'
                if u % 4 == 2 and y > 4 and y % 3 == 0 and y < H-1: b = 'black_stained_glass'
                if y == H: b = 'blue_ice'
                if y < 4: b = 'polished_blackstone' if y == 3 or u % 4 == 0 else 'gray_stained_glass'
            elif f == 'bridge' and wide*.4 < u < wide*.85 and 3 < y < H-1:
                b = ('smooth_stone', 'light_gray_concrete', 'gray_concrete', 'gray_concrete')[y % 4]
                if y % 4 == 2 and u % 2: b = 'smooth_quartz'            # 室外機
            else: b = 'black_stained_glass' if f == 'other' and u % 4 == 2 and y % 4 in (2, 3) and y < H-1 else 'white_concrete' if y % 4 else 'light_gray_concrete'
            V[c[0], y, c[1]] = b
        if f == 'river' and u % 2 == 0:
            for y in (4, 8, 12, 16, 20): glow(c, S, y, 15, free)
    done.append(len(F))
    # --- 金色に照らされた棟。屋根のふちが光り、橋の側の角に丸いベランダが重なる
    S, H = gold['cells'], gold['h']; F = faces(S); free = around(S)
    for c, (f, u) in F.items():
        for y in range(1, H+1):
            if f == 'other': b = 'brown_stained_glass' if u % 4 == 2 and y % 3 != 0 and 3 < y < H-1 else 'yellow_terracotta'
            else:
                b = 'honeycomb_block' if u % 5 == 0 else 'raw_gold_block'
                if u % 5 in (2, 3) and y > 4 and y % 3 != 0 and y < H-2: b = 'brown_stained_glass' if u % 5 == 2 else b
                if y < 4: b = 'polished_blackstone' if y == 3 or u % 5 == 0 else 'yellow_stained_glass'
                if y == H: b = 'ochre_froglight'
            V[c[0], y, c[1]] = b
        if f != 'other' and u % 5 == 0:
            for y in (4, 11, 18, 25): glow(c, S, y, 15, free)
    corner = min(S, key=lambda c: c[0]*(ALONG[0]-RIVER[0])+c[1]*(ALONG[1]-RIVER[1]))
    for y in range(5, H-2, 3):
        for a in range(-3, 4):
            for b in range(-3, 4):
                p = (corner[0]+a, corner[1]+b); r = math.hypot(a, b)
                if p in built or r > 3.2: continue
                V[p[0], y, p[1]] = 'smooth_sandstone'
                if r > 2.2: V[p[0], y+1, p[1]] = 'smooth_sandstone_slab[type=bottom]'
    done.append(len(F)); return 'ホテルの外壁 '+'と'.join(map(str, done))+'マス'
