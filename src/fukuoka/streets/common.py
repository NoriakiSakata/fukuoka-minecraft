"""通りで使う共通の部品。線や面を、ブロックのマスの集まりとして返す"""
import math
from fukuoka.landmarks.common import V

def table(t):
    """{z: x} の間を直線でつないだ関数"""
    k = sorted(t)
    def f(z):
        if z <= k[0]: return t[k[0]]
        for a, b in zip(k, k[1:]):
            if z <= b: return t[a]+(t[b]-t[a])*(z-a)/(b-a)
        return t[k[-1]]
    return f
def area(p):
    """多角形の中のマス"""
    o = set(); n = len(p)
    for z in range(math.floor(min(q[1] for q in p)), math.ceil(max(q[1] for q in p))):
        xs = sorted(a[0]+(z+.5-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a, b in ((p[i-1], p[i]) for i in range(n)) if (a[1] > z+.5) != (b[1] > z+.5))
        for s, e in zip(xs[::2], xs[1::2]): o |= {(x, z) for x in range(math.ceil(s-.5), math.ceil(e-.5))}
    return o
def curve(a, corner, b, k=.6, n=60):
    """aからbへ、cornerの角を丸めて曲がる線"""
    p, q = [(a[i]+(corner[i]-a[i])*k, b[i]+(corner[i]-b[i])*k) for i in (0, 1)], n
    f = lambda t, i: (1-t)**3*a[i]+3*(1-t)**2*t*p[i][0]+3*(1-t)*t*t*p[i][1]+t**3*b[i]
    return [(f(j/q, 0), f(j/q, 1)) for j in range(q+1)]
def stroke(p, dash=None):
    """折れ線の通るマス。dash=(引く長さ, 空ける長さ)"""
    o = set(); d = 0
    for a, b in zip(p, p[1:]):
        l = math.dist(a, b); n = max(1, math.ceil(l*4))
        for i in range(n):
            t = i/n
            if not dash or (d+l*t) % sum(dash) < dash[0]: o.add((math.floor(a[0]+(b[0]-a[0])*t), math.floor(a[1]+(b[1]-a[1])*t)))
        d += l
    return o
def lamp(x, z, dx, dz):
    """道路の照明。(dx, dz)は腕を伸ばす向き"""
    for y in range(1, 9): V[x, y, z] = 'andesite_wall'
    for i in range(3): V[x+dx*i, 9, z+dz*i] = 'smooth_stone_slab[type=bottom]' if i < 2 else 'sea_lantern'
def signal(x, z, dx, dz):
    """信号機。3つの灯りを横に並べる"""
    for y in range(1, 6): V[x, y, z] = 'andesite_wall'
    for i, c in enumerate(('polished_deepslate', 'lime_concrete', 'yellow_concrete', 'red_concrete')): V[x+dx*i, 6, z+dz*i] = c
def bus(x, z, c):
    """路線バス。長さ10、幅3で南北向き"""
    for i in range(10):
        for a in range(3):
            for y in (1, 2, 3): V[x+a, y, z+i] = 'black_stained_glass' if y == 2 and (a != 1 or i in (0, 9)) else c if y == 1 else 'white_concrete'
