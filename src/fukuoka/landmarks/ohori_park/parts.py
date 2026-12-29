"""大濠公園の施設で使う小さな部品"""
import math
from fukuoka.landmarks.common import NB4, V, col, edge, sign

def find(B, key): return next(b for b in B if b['id'][5:13] == key)
def clear(b):
    """街の建物を消して、足元の範囲を返す"""
    for c in b['cells']: col(c, 1, b['h'], 'air')
    return set(b['cells'])
def grow(cells, n=1):
    for _ in range(n): cells = cells | {(x+a, z+b) for x, z in cells for a, b in NB4}
    return cells
def floor(cells, y, b):
    for x, z in cells: V[x, y, z] = b
def disk(x, z, r): return {(a, b) for a in range(math.floor(x-r), math.ceil(x+r)+1) for b in range(math.floor(z-r), math.ceil(z+r)+1) if math.hypot(a-x, b-z) <= r}
def octagon(x, z, r): return {(x+a, z+b) for a in range(-r, r+1) for b in range(-r, r+1) if abs(a)+abs(b) <= round(r*1.45)}
def walls(cells, f):
    """外周の壁。f(x, z, 外向き) が下からのブロックの並びを返す"""
    for x, z in edge(cells):
        out = [n for n in NB4 if (x+n[0], z+n[1]) not in cells]
        for y, b in enumerate(f(x, z, out), 1): V[x, y, z] = b
def lamps(cells, y, n=5):
    for x, z in cells:
        if x % n == 0 and z % n == 0: V[x, y, z] = 'sea_lantern'
def door(cells, near, out, wide=1, h=3):
    """nearにいちばん近い、out向きの壁に出入り口をあける"""
    e = [c for c in edge(cells) if (c[0]+out[0], c[1]+out[1]) not in cells]; x, z = min(e, key=lambda c: math.dist(c, near))
    for i in range(-wide, wide+1):
        for k in range(-2, 3):               # 斜めの壁は、厚みの分だけ前後も空ける
            c = (x+(i if out[1] else k*out[0]), z+(i if out[0] else k*out[1]))
            if c in edge(cells): col(c, 1, h, 'air')
    return x, z
def table(x, z, y=1, chair='spruce_stairs'):
    V[x, y, z] = 'spruce_slab[type=top]'; V[x-1, y, z] = f'{chair}[facing=west]'; V[x+1, y, z] = f'{chair}[facing=east]'
def note(x, y, z, face, lines):
    """壁の案内。企業のロゴや店名は書かず、何の場所かだけを書く"""
    sign(x, y, z, f'oak_wall_sign[facing={face}]', lines)
def connect():
    """柵と塀を隣とつなぐ。/fill strict は隣を見ないので、つながりは自分で決める"""
    D = dict(east=(1, 0), west=(-1, 0), south=(0, 1), north=(0, -1)); name = lambda p: V.get(p, 'air').split('[')[0]
    fence = lambda b: b.endswith('_fence') or b == 'iron_bars'; wall = lambda b: b.endswith('_wall'); thin = ('air', 'light', 'slab', 'stairs', 'sign', 'leaves', 'carpet', 'fern', 'lantern', 'water', 'allium', 'orchid', 'cornflower', 'rod')
    for (x, y, z), b in list(V.items()):
        n = name((x, y, z))
        if not (fence(n) or wall(n)): continue
        s = {}
        for d, (a, c) in D.items():
            m = name((x+a, y, z+c)); on = (fence(m) or wall(m)) if fence(m) or wall(m) else not m.endswith(thin) or m == 'sea_lantern'
            s[d] = ('low' if on else 'none') if wall(n) else ('true' if on else 'false')
        if wall(n): s['up'] = 'true'
        V[x, y, z] = n+'['+','.join(f'{k}={v}' for k, v in sorted(s.items()))+']'
