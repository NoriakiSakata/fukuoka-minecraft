"""ワンビルの広場の木。原木は1m角で太すぎるので、幹と枝は柵で細く作る。
木の種類と南東のケヤキの高さ(約14m)は西鉄の植栽計画、ほかの高さ、本数、枝ぶりは推定。
南西の「ピクセル・ツリー」はレアンドロ・エルリッヒの作品。位置は写真に写る敷地の境の線からの距離(西へ約4.4m、南へ約4.1m)で読んだ推定、高さ(約5.7m)は公表値、形と色は写真から決めた"""
import math
from fukuoka.landmarks.common import V
FENCE, ART = 'dark_oak_fence', (2604, 688)
GREENS = (('lime_wool', 30), ('lime_concrete', 30), ('emerald_block', 14), ('green_concrete', 12), ('dark_prismarine', 10))      # 明るい順
CROWN = {2: 1.0, 3: 2.3, 4: 2.3, 5: 1.5, 6: 1.0}  # 高さごとの葉の半径。下寄りがいちばん広い
SIDE = dict(east=(1, 0), north=(0, -1), south=(0, 1), west=(-1, 0))
disk = lambda x, z, r: [(x+a, z+b) for a in range(-3, 4) for b in range(-3, 4) if math.hypot(a, b) <= r]

def street_tree(x, z, h, r, leaf, rnd, keep):
    """柵の幹が途中で4本に分かれて、上へ広がる木。hは高さ、rは葉の半径。keep(建物)の中へは葉を出さない"""
    fork = max(3, round(h*.3)); top = h-2; wood = {(x, y, z): set() for y in range(1, top+1)}
    for i, (d, (a, b)) in enumerate(list(SIDE.items())[::1 if r > 2 else 2]):                # 枝は1本ずつ高さをずらし、外へ1マス出るたびに上へ伸ばす
        y = fork+i % 2; back = {'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[d]
        for k in range(1, max(1, r-2)+1):
            p, q = (x+a*(k-1), y, z+b*(k-1)), (x+a*k, y, z+b*k); wood.setdefault(p, set()).add(d); wood.setdefault(q, set()).add(back)
            for t in range(y+1, min(y+3, top)+1): wood.setdefault((q[0], t, q[2]), set())
            y += 3
    for p, on in wood.items(): V[p] = FENCE+'['+','.join(f"{d}={'true' if d in on else 'false'}" for d in SIDE)+']'      # /fill strictは隣を見ないので、つながりは自分で決める
    low = fork+(1 if r < 3 else 3); mid = low+(h-low)*.55
    for a in range(-r, r+1):
        for b in range(-r, r+1):
            for y in range(low, h+1):
                e = math.hypot(a, b)/(r+.3), (y-mid)/((h-low)*.55+.4)
                if math.hypot(*e) <= 1-.16*rnd.random() and (x+a, z+b) not in keep and V.get((x+a, y, z+b), 'air') == 'air': V[x+a, y, z+b] = f'{leaf}[persistent=true]'
    V[x, 0, z] = 'dirt'

def pixel_tree(rnd):
    """幹はアルミの鋳物、葉は15cmと7.5cmの立方体。ここでは1mの立方体に置き換える"""
    x, z = ART
    for c in disk(x, z, 2.3):
        if math.dist(c, ART) > 1.5: V[c[0], 1, c[1]] = 'smooth_quartz_slab[type=bottom]'       # 腰かけられる丸い縁
        else: V[c[0], 0, c[1]] = 'podzol'
    V[x, 1, z] = 'cobbled_deepslate_wall'
    for y, r in CROWN.items():
        for a, b in disk(x, z, r):                                # 隣と同じ色を避けて、1個ずつの立方体に見せる
            near = {V.get(p) for p in ((a-1, y, b), (a, y, b-1), (a, y-1, b))}
            w = [0 if g in near else n*(1.6 if i < 2 else .7) if y > 4 else n for i, (g, n) in enumerate(GREENS)]
            V[a, y, b] = rnd.choices([g for g, _ in GREENS], w)[0]
