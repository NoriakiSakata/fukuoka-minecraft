"""ランドマークで使う共通の部品。置くブロックは V に、看板の文字などは NBT に集める"""
import collections, json, math
from fukuoka.city import build as C
from fukuoka.source.analyze import W
V, NBT = {}, {}
ENT = {}                                      # ブロックではない物(服を着せた防具立て)。{場所: コマンドの並び}
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def put(x0, y0, z0, x1, y1, z1, b):
    for x in range(min(x0, x1), max(x0, x1)+1):
        for z in range(min(z0, z1), max(z0, z1)+1):
            for y in range(y0, y1+1): V[x, y, z] = b
def col(c, y0, y1, b):
    for y in range(y0, y1+1): V[c[0], y, c[1]] = b
def edge(cells): return {c for c in cells if any((c[0]+a, c[1]+b) not in cells for a, b in NB4)}
def lot(g, s):
    """道路に囲まれた敷地"""
    q, S = [s], {s}
    while q:
        x, z = q.pop()
        for a, b in NB4:
            n = (x+a, z+b)
            if n not in S and g[n[1]*W+n[0]] not in (C.ROAD, C.BRIDGE): S.add(n); q.append(n)
        assert len(S) < 7000
    return S
def shrink(cells, n):
    for _ in range(n): cells = cells-edge(cells)
    return cells
def rounded(cells, r):
    """角を丸める"""
    core = shrink(cells, r); D = [(a, b) for a in range(-r, r+1) for b in range(-r, r+1) if a*a+b*b <= r*r+1]
    return {(x+a, z+b) for x, z in edge(core) for a, b in D} & cells | core
def sign(x, y, z, block, lines):
    V[x, y, z] = block; NBT[x, y, z] = '{front_text:{messages:'+json.dumps((lines+['']*4)[:4], ensure_ascii=False)+',color:"black",has_glowing_text:1b}}'

def dist(cells, src):
    """srcからの道のり(斜めは1.4)。cellsの中だけを通る"""
    import heapq
    d = {c: 0 for c in src}; q = [(0, c) for c in src]; heapq.heapify(q)
    while q:
        v, c = heapq.heappop(q)
        if v > d[c]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (c[0]+a, c[1]+b); w = v+(1.414 if a and b else 1)
                if (a or b) and n in cells and w < d.get(n, 1e9): d[n] = w; heapq.heappush(q, (w, n))
    return d
def tree(x, z, kind, rnd, y0=0):
    lf = {'broad': 'oak_leaves', 'small': 'birch_leaves', 'pine': 'spruce_leaves', 'willow': 'azalea_leaves', 'cherry': 'cherry_leaves'}[kind]+'[persistent=true]'
    lg = {'broad': 'oak_log', 'small': 'birch_log', 'pine': 'spruce_log', 'willow': 'oak_log', 'cherry': 'cherry_log'}[kind]
    h = {'broad': 6, 'small': 4, 'pine': 7, 'willow': 6, 'cherry': 5}[kind]+rnd.randrange(3 if kind != 'small' else 2); L = {}
    if kind == 'pine':
        for y, r in ((h-4, 2.3), (h-2, 2.9), (h-1, 1.5), (h, 2.0), (h+1, 1.0)): L |= {(a, y, b): 1 for a in range(-3, 4) for b in range(-3, 4) if math.hypot(a, b) <= r}
    else:
        R = {'small': 2.1, 'cherry': 2.9}.get(kind, 3.1)
        L = {(a, y, b): 1 for a in range(-4, 5) for b in range(-4, 5) for y in range(h-2, h+4) if math.sqrt(a*a+b*b+((y-h)*1.3)**2) <= R}
        if kind == 'willow': L |= {(a, y, b): 1 for a in range(-3, 4) for b in range(-3, 4) if 2.7 <= math.hypot(a, b) <= 3.2 and (a+b) % 2 == 0 for y in range(2+rnd.randrange(2), h)}
    for a, y, b in L: V.setdefault((x+a, y0+y, z+b), lf)
    V[x, y0, z] = 'dirt'
    for y in range(1, h+1): V[x, y0+y, z] = lg
SIDE = dict(east=(1, 0), north=(0, -1), south=(0, 1), west=(-1, 0))
def fence(name, on): return name+'['+','.join(f"{d}={'true' if d in on else 'false'}" for d in SIDE)+']'      # /fill strictは隣を見ないので、つながりは自分で決める
def slim(x, z, kind, rnd, y0=0, small=False):
    """原木は1m角で太すぎるので、幹と枝を柵で細く作る木。引数はtreeと同じ。葉は、もう何かある所には置かない"""
    leaf, wood, h, r = {'broad': ('oak_leaves', 'dark_oak_fence', 8, 3), 'small': ('birch_leaves', 'spruce_fence', 6, 2), 'pine': ('spruce_leaves', 'spruce_fence', 8, 2), 'willow': ('azalea_leaves', 'dark_oak_fence', 7, 3),
                        'cherry': ('cherry_leaves', 'dark_oak_fence', 6, 3), 'maple': ('flowering_azalea_leaves', 'dark_oak_fence', 6, 2)}[kind]
    if small: h, r = h-1-(h > 6), 2
    h += rnd.randrange(2); fork = max(3, round(h*.4)); T = {(x, y0+y, z): set() for y in range(1, h)}
    for i, (d, (a, b)) in enumerate(rnd.sample(list(SIDE.items()), 4 if r > 2 else 2)):
        y = y0+min(h-2, fork+i % 2); T[x, y, z].add(d); T.setdefault((x+a, y, z+b), set()).add({'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[d])
        for t in range(y+1, min(y+3, y0+h)): T.setdefault((x+a, t, z+b), set())
    low = fork+1; mid = low+(h-low)*.5
    for p, on in T.items():
        if p[0] == x and p[2] == z or V.get(p, 'air') == 'air': V[p] = fence(wood, on)
    for a in range(-r, r+1):
        for b in range(-r, r+1):
            for y in range(low, h+2):
                w = 1.15-(y-low)/(h+1.5-low) if kind == 'pine' else 1
                if math.hypot(math.hypot(a, b)/(r*w+.3), (y-mid)/((h+1-low)*.55+.4) if kind != 'pine' else 0) <= 1-.16*rnd.random(): V.setdefault((x+a, y0+y, z+b), leaf+'[persistent=true]')
    V[x, y0, z] = 'dirt'
def plant(cells, gap, kind, rnd, y0, bad):
    """cellsの中から、互いにgapマス以上離して木を植える。badの上には枝もかけない"""
    cs = sorted(cells); rnd.shuffle(cs); grid = collections.defaultdict(list); n = 0
    for x, z in cs:
        k = (x//gap, z//gap)
        if any(math.hypot(x-a, z-b) < gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid[k[0]+i, k[1]+j]): continue
        if any((x+a, z+b) in bad for a in range(-3, 4) for b in range(-3, 4)) or (x, y0+1, z) in V: continue
        grid[k].append((x, z)); tree(x, z, kind((x, z)), rnd, y0); n += 1
    return n
def car(V, x, z, c, ew=False):
    """車。長さ4、幅2。ふつうは南北向き"""
    if ew:
        for i in range(4):
            for a in (0, 1):
                V[x+i, 1, z+a] = c
                if i in (1, 2): V[x+i, 2, z+a] = c if i == 2 else 'black_stained_glass'
        return
    for i in range(4):
        for a in (0, 1): V[x+a, 1, z+i] = c
    for i in (1, 2):
        for a in (0, 1): V[x+a, 2, z+i] = 'black_stained_glass'
