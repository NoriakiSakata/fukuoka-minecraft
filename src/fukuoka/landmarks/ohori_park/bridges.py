"""中の島をつなぐ4つの橋と、園路の舞鶴橋。形は写真を見て決めた。高さは推定"""
import math
from fukuoka.landmarks.common import NB4, V, col
from fukuoka.landmarks.ohori_park.parts import grow
# 北から: 名前, そり上がりの高さ, 橋の面, 半分の段, 側面, 手すり
KIND = [('kangetsu', 2, 'smooth_stone', 'smooth_stone_slab', 'polished_diorite', 'diorite_wall'), ('shogetsu', 1.5, 'andesite', 'andesite_slab', 'polished_diorite', 'diorite_wall'),
        ('chason', 1.5, 'andesite', 'andesite_slab', 'polished_diorite', 'diorite_wall'), ('satsuki', 0, 'polished_andesite', 'andesite_slab', 'stone_bricks', 'polished_blackstone_wall')]

def build(bridges, pond):
    """橋を架けて、使った範囲を返す"""
    used = set(); info = []
    for b, (name, rise, deck, slab, side, rail) in zip(sorted(bridges, key=lambda b: min(c[1] for c in b)), KIND):
        wide = {c for c in {(x+i, z+j) for x, z in b for i in (-1, 0, 1) for j in (-1, 0, 1)} if c in pond or c in b}
        p, q = max(((p, q) for p in b for q in b if p[1] == min(c[1] for c in b) and q[1] == max(c[1] for c in b)), key=lambda t: math.dist(*t))
        L = math.dist(p, q); u = ((q[0]-p[0])/L, (q[1]-p[1])/L); S = {c: (c[0]-p[0])*u[0]+(c[1]-p[1])*u[1] for c in wide}; O = {c: -(c[0]-p[0])*u[1]+(c[1]-p[1])*u[0] for c in wide}
        rim = {c for c in wide if any((c[0]+i, c[1]+j) in pond and (c[0]+i, c[1]+j) not in wide for i, j in NB4)}
        for c in wide:
            t = min(max(S[c], 0), L); h = round(2*min(rise, min(t, L-t)/5) if name == 'kangetsu' else 2*rise*math.sin(math.pi*t/L)); y = h//2      # hは半ブロック単位
            col(c, -3, -1, 'water'); col(c, 0, 3, 'air')
            V[c[0], y, c[1]] = side if c in rim else deck; top = y
            if name in ('shogetsu', 'chason') and y and min(t, L-t) < L*.35: col(c, 0, y-1, side)        # アーチの足元
            if h % 2: top = y+1; V[c[0], top, c[1]] = side if c in rim else slab
            if c in rim: V[c[0], top+1, c[1]] = rail
        if name == 'kangetsu':                # 水の中に並ぶ橋脚
            for k in range(6, int(L)-3, 8):
                for c in rim:
                    if abs(S[c]-k) < .75: [V.__setitem__((c[0], y, c[1]), side) for y in range(-3, 3) if V.get((c[0], y, c[1]), 'air') in ('air', 'water')]
        for end in (0, L):                    # 橋のたもと
            for sgn in (-1, 1):
                near = [c for c in rim if abs(S[c]-end) < 4 and O[c]*sgn > 0]
                if not near: continue
                x, z = min(near, key=lambda c: abs(S[c]-end))
                if name == 'shogetsu': col((x, z), 0, 3, 'stone_bricks'); V[x, 4, z] = 'stone_brick_slab'
                elif name == 'chason':        # 丸い石の輪。対角の2つには灯籠が載る
                    col((x, z), 0, 1, 'polished_andesite'); V[x, 2, z] = 'air'; V[x, 3, z] = 'polished_andesite'
                    for d in (-1, 1): col((x+d*(abs(u[0]) > abs(u[1])), z+d*(abs(u[0]) <= abs(u[1]))), 1, 3, 'polished_andesite')
                    if (end == 0) == (sgn > 0): V[x, 4, z] = 'sea_lantern'; V[x, 5, z] = 'andesite_slab'
                elif name == 'satsuki': col((x, z), 1, 3, 'polished_blackstone_wall'); V[x, 4, z] = 'sea_lantern'
                else: col((x, z), 1, 2, 'polished_diorite')
        used |= wide; info.append((name, round(L)))
    return used, info
def maizuru(cells, water):
    """舞鶴橋: 園路が水路をまたぐ所。両側に石の欄干と灯り"""
    rim = {c for c in cells if any((c[0]+a, c[1]+b) in water for a, b in NB4)}
    for i, (x, z) in enumerate(sorted(rim)):
        V[x, 0, z] = 'stone_bricks'; V[x, 1, z] = 'stone_brick_wall'
        if i % 9 == 4: col((x, z), 1, 2, 'stone_bricks'); V[x, 3, z] = 'sea_lantern'
    return rim
