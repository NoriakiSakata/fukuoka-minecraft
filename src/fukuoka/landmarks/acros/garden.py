"""アクロス福岡の階段状の庭(ステップガーデン)。段をつなぐジグザグの階段、流れ落ちる水、植え込みと木。
階段が左右に1本ずつあることと、東に水、西にもみじ、南に池があることは現地の案内板。階段を置く場所、水の幅、木の並びは推定"""
import collections, math
from fukuoka.landmarks.common import NB4, V, col, fence, sign, slim
from fukuoka.landmarks.acros.shape import STEPS, at, uv
STONE, RAIL = 'smooth_stone', 'iron_bars'
BUSH = ('oak_leaves', 'azalea_leaves', 'birch_leaves', 'dark_oak_leaves', 'azalea_leaves', 'spruce_leaves')
leaf = lambda n: n+'[persistent=true]'
WEST, EAST = (22, 33), (73, 84)               # 階段が折り返す範囲(u)
FALL = (89, 91)                               # 水が落ちる所(u)

def flight(H, free, a, b, u, s):
    """段aから段bへ上がる階段。uのあたりから、s(+1は東、-1は西)へ上がる。(階段の下の立ち位置, 上がった先の立ち位置)を返し、通る所をfreeに足す"""
    r = b-a; v = min(v for c, h in H.items() if h < b and abs((q := uv(c))[0]-u) < 1.5 for v in (q[1],)) if a else max(uv(c)[1] for c in H if abs(uv(c)[0]-u) < 1.5)
    x0 = at(u, v)[0]; cols = [x0+s*i for i in range(-1, r+2)]
    wall = {x: max(z for (p, z), h in H.items() if p == x and h >= b) for x in cols}      # 上の段の、いちばん南のマス
    row = max(wall.values())+1; face = 'east' if s > 0 else 'west'; run = dict(east=(1, 0), west=(-1, 0))
    for i in range(r):
        x = x0+s*i; y = a+1+i; col((x, row), a, y-1, STONE) if i else None
        V[x, y, row] = f'polished_andesite_stairs[facing={face}]'; col((x, row+1), a, y, STONE); V[x, y+1, row+1] = fence(RAIL, run)
        free[x, row] = free[x, row+1] = y
    for x in (x0+s*r, x0+s*(r+1)):
        for z in range(wall[x]+1, row+2): V[x, b, z] = STONE; free[x, z] = b
        col((x, row+1), a, b, STONE); V[x, b+1, row+1] = fence(RAIL, run)
    if not a:                                  # 登り口。垂れる緑でふさがないように、前をあけて、札を付ける
        for i in range(1, 5):
            x = x0-s*i; z = max(z for (p, z) in H if p == x)
            for q in range(z+1, row+3): free[x, q] = 0
            if i == 3: sign(x, 2, z+1, 'oak_wall_sign[facing=south]', ['', 'アクロス山', '登り口', '頂上まで 約60m'])
    return (x0-s, row), (x0+s*r, wall[x0+s*r])
def walk(H, level, p, q, block):
    """同じ段の中を、pからqまで歩く道のマス"""
    ok = lambda c: H.get(c, 0) == level and c not in block; back = {p: None}; Q = collections.deque([p])
    while Q:
        c = Q.popleft()
        if c == q: break
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n not in back and (ok(n) or n == q): back[n] = c; Q.append(n)
    assert q in back, (level, p, q)
    out = []
    while q: out.append(q); q = back[q]
    return out
def stairs(H, free):
    """左右の階段と、段の上の道。最上段の道の端を返す"""
    ends = []
    for lo, hi in (WEST, EAST):
        came = None
        for i, (a, b) in enumerate(zip(STEPS, STEPS[1:])):
            up = i % 2 == 0; foot, head = flight(H, free, a, b, lo if up else hi, 1 if up else -1)
            if came: trail(H, free, a, walk(H, a, came, foot, free))
            came = head
        ends.append(came)
    return ends
def trail(H, free, level, cells):
    wide = {(x+a, z+b) for x, z in cells for a in (0, 1) for b in (0, 1)}
    for c in wide:
        if H.get(c) == level and c not in free: V[c[0], level, c[1]] = 'gravel' if (c[0]*7+c[1]*3) % 5 else 'andesite'; free[c] = level

def cascade(H, free):
    """東の低い段を、水が3回落ちて南の池へ入る。水はどれも、石の縁で囲んで流れ出ないようにする"""
    lane = {c for c in H if FALL[0] <= uv(c)[0] < FALL[1] and H[c] in (5, 11, 15)}
    for c in lane:
        h = H[c]; x, z = c; south = H.get((x, z+1), 0)
        V[x, h, z] = 'water'; V[x, h-1, z] = STONE; free[c] = h
        for a, b in ((1, 0), (-1, 0), (0, -1)):
            n = (x+a, z+b)
            if n in H and n not in lane and H[n] == h: V[n[0], h, n[1]] = STONE; V[n[0], h+1, n[1]] = 'smooth_stone_slab[type=bottom]'; free[n] = h
        if south < h:                          # 段の縁。1つ外へ出て、下の水まで落ちる
            V[x, h, z+1] = 'water[level=1]'
            for y in range(south+1, h): V[x, y, z+1] = 'water[level=8]'
            free[x, z+1] = south
            if not south: V[x, 0, z+1] = 'water'
def pond(H, free, ground):
    """南の壁に沿った、浅い池"""
    front = {(x, z+1) for x, z in H if (x, z+1) not in H and uv((x, z))[1] > 80 and 87 <= uv((x, z))[0] < 108}
    P = {(x, z+i) for x, z in front for i in range(4) if (x, z+i) not in H}
    assert all(ground(c) for c in P), 'pond'
    for x, z in P:
        rim = any((x+a, z+b) not in P and (x+a, z+b) not in H for a, b in NB4); free.setdefault((x, z), 0)
        V[x, 0, z] = 'water'; V[x, -1, z] = STONE
        if rim: V[x, 0, z] = STONE; V[x, 1, z] = 'smooth_stone_slab[type=bottom]'
        elif (x*5+z*11) % 23 == 0: V[x, 0, z] = STONE; V[x, 1, z] = leaf('azalea_leaves')

def plants(H, free, rnd, keep, ground):
    """段の縁から垂れる緑、植え込み、木。keepは葉を入れない所"""
    beds = {c: h for c, h in H.items() if h in STEPS and c not in free}; old = set(V)
    patch = lambda c: BUSH[int((math.sin(c[0]*.21+c[1]*.13)+math.sin(c[1]*.37-c[0]*.09)+2)*1.49+rnd.random()*1.2) % len(BUSH)]      # 同じ木がかたまって生えるように見せる
    lip = set()
    for (x, z), h in beds.items():
        V[x, h, z] = 'grass_block'
        for a, b in NB4:
            n = (x+a, z+b); low = H.get(n, 0 if ground(n) else None)
            if n in keep: lip.add((x, z))
            if low is not None and low < h and n not in keep and (n in H or b == 1):
                lip.add((x, z))
                if n in free: continue
                d = rnd.choice((0, 1, 1, 2, 2, 3))
                for y in range(max(low+1, h-d+1), h+1): V[n[0], y, n[1]] = leaf(patch((x, z)))
    for x, z in lip: V[x, beds[x, z], z] = STONE                       # 段の縁はコンクリート
    spots = sorted(beds); rnd.shuffle(spots); put = []
    for c in spots:
        h = beds[c]; u, _ = uv(c); near = [q for q in put if math.dist(q, c) < 3.6]
        if near or c in lip or any((c[0]+a, c[1]+b) in free or (c[0]+a, c[1]+b) not in H for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
        kind = rnd.choices(('broad', 'small', 'maple', 'pine'), (6, 3, 5 if u < 45 else 1, 1))[0]
        slim(*c, kind, rnd, h, small=True); V[c[0], h, c[1]] = 'grass_block'; put.append(c)      # 根元を土にすると、まわりの草が広がって変わる
    for c, h in beds.items():
        t = rnd.random()
        if t < (.95 if c in lip else .72): V.setdefault((c[0], h+1, c[1]), leaf(patch(c)))
        if t < (.35 if c in lip else .22): V.setdefault((c[0], h+2, c[1]), leaf(patch(c)))
    for p in set(V)-old:                       # 壁の中、階段と道の上、ガラスの筒には、葉を出さない
        c = p[0], p[2]; b = V[p]
        if ('leaves' in b or 'fence' in b) and (c in keep or p[1] <= H.get(c, -1) or c in free and p[1] <= free[c]+3 or c not in H and not ground(c)): del V[p]
    return len(put)
