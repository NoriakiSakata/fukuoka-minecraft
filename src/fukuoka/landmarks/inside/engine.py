"""建物の中を作る道具。部屋の割り付け(uv)から、壁、口、床、天井、階段を置く。
uvは建物の角から測った距離で、建物ごとに違う。使う前に use() で決める"""
import math
from fukuoka.landmarks.common import NB4, SIDE, V, col, fence, sign
LAMP, BACK = 'ochre_froglight', dict(east='west', west='east', north='south', south='north')
box = lambda u0, v0, u1, v1: lambda u, v: u0 <= u < u1 and v0 <= v < v1
side = lambda c, d, n=1: (c[0]+SIDE[d][0]*n, c[1]+SIDE[d][1]*n)
around = lambda c, r=1: [(c[0]+a, c[1]+b) for a in range(-r, r+1) for b in range(-r, r+1)]
HOLES, LIGHTS = set(), []                                                  # 階段であけた床と、あとで付ける灯り
FRAME = {}
def use(uv, at):
    """これから作る建物の、uvの測り方を決める"""
    FRAME.update(uv=uv, at=at); HOLES.clear(); LIGHTS.clear()
def uv(c): return FRAME['uv'](c)
def at(u, v): return FRAME['at'](u, v)

class Level:
    """1つの階。roomsは(名前, 範囲, 型, 口の場所か None)の並びで、あとのものが勝つ。型は styles の名前"""
    def __init__(s, y, h, rooms, styles, usable, void=frozenset(), cap=True, hall=False):
        s.y, s.h, s.styles, s.void, s.R, s.info = y, h, styles, void, {}, {}
        for i, (n, a, k, d) in enumerate(rooms):
            s.info[i] = (n, k, d)
            for c in usable:
                if c not in void and a(*uv(c)): s.R[c] = i
        s.walled = {i: styles[k]['walled'] for i, (_, k, _) in s.info.items()}; s.wall, s.rail = set(), set()
        for c, r in s.R.items():
            q = [(c[0]+a, c[1]+b) for a, b in NB4]
            if any(n not in s.R and n not in void for n in q) or any(n in s.R and s.R[n] != r and s.walled[r] and (not s.walled[s.R[n]] or s.R[n] > r) for n in q): s.wall.add(c)
            elif any(n in void for n in q): s.rail.add(c)
        s.door, s.ways, s.hall = set(), {}, hall                            # hallのとき、店の口はとなりの店でなく通路に向ける
        for c, r in s.R.items():
            x, z = c; k = styles[s.info[r][1]]; u, v = uv(c); V[x, y, z] = k['floor'](u, v)
            wall = c in s.wall; paint = k['wall'] if s.walled[r] or not callable(k['wall']) else k['wall']
            for t in range(y+1, y+h+1): V[x, t, z] = (paint(u, v, t-y) if callable(paint) else paint) if wall else 'air'
            if cap: V[x, y+h+1, z] = k.get('roof', 'smooth_quartz')
            if c in s.rail: V[x, y+1, z] = k.get('rail', 'smooth_quartz')
            elif not wall and round(u) % 5 == 2 and round(v) % 5 == 2: LIGHTS.append((x, y+h, z, k.get('lamp') or k.get('hang', h == 3)))
        for r, (n, k, d) in s.info.items():
            if s.walled[r]: s.gate(r, n, k, d)
    def gate(s, r, name, kind, hint):
        """部屋の口。廊下に面した壁から選ぶ。店は、口のほかの前面をガラスにする"""
        cand = []
        for c in s.wall:
            for d in SIDE:
                a, b = side(c, d), side(c, BACK[d])
                if s.R.get(c) == r and s.R.get(b) == r and b not in s.wall and a in s.R and a not in s.wall and s.R[a] != r and a not in s.rail: cand.append((c, d))
        if s.hall: cand = [(c, d) for c, d in cand if not s.walled[s.R[side(c, d)]]] or cand
        if not cand: print('口のない部屋', s.y, name); return
        front = {c for c, _ in cand}; m = [uv(c) for c in front]; mu, mv = sorted(p[0] for p in m)[len(m)//2], sorted(p[1] for p in m)[len(m)//2]
        if s.styles[kind].get('shop'):
            for x, z in front:
                for t in range(1, s.h+1): V[x, s.y+t, z] = 'glass' if t < s.h else s.styles[kind].get('head', 'smooth_quartz')
        for hu, hv in (hint or [(mu, mv)]):
            c, d = min(cand, key=lambda q: (math.dist(uv(q[0]), (hu, hv)), q)); w = 1.5 if s.styles[kind].get('shop') or s.styles[kind].get('wide') else 1.1
            for n in around(c, 2):
                if n in s.wall and math.dist(n, c) <= w and (n in front or any(side(n, e) in s.R and side(n, e) not in s.wall for e in SIDE)):
                    s.door.add(n)
                    for t in (1, 2): V[n[0], s.y+t, n[1]] = 'air'
            s.ways.setdefault(r, []).append((side(c, d), d))
            if name:                                                       # 口のわきに、部屋の名前の札
                for w_, e in sorted(cand, key=lambda q: math.dist(q[0], c)):
                    o = side(w_, e)
                    if w_ not in s.door and 1.5 < math.dist(w_, c) < 5 and V.get((o[0], s.y+2, o[1])) == 'air' and V.get((w_[0], s.y+2, w_[1]), 'air') not in ('air',): sign(o[0], s.y+2, o[1], f'oak_wall_sign[facing={e}]', name.split('/')); break
        s.wall -= s.door
    def cells(s, r=None, name=None):
        """部屋の中の、壁でないマス"""
        return {c for c, i in s.R.items() if (i == r if r is not None else s.info[i][0] == name) and c not in s.wall and c not in s.rail}
    def clear(s, c, r=1):
        """口と吹き抜けから離れていて、物を置けるマスか"""
        return c in s.R and c not in s.wall and c not in s.rail and not any(n in s.door or n in HOLES for n in around(c, r)) and V.get((c[0], s.y+1, c[1])) == 'air'

def flight(u, v, d, n, y, w=2, tread='polished_andesite', wall='smooth_quartz'):
    """階の床yの(u, v)から、dの向きへn段のぼる階段。上の階の床に穴をあけ、まわりに手すりを付ける"""
    s = at(u, v); a, b = SIDE[d]; wide = [(s[0]+b*k, s[1]+a*k) for k in range(w)]; hole = set()
    for c in wide:
        for i in range(n):
            x, z = side(c, d, i); t = y+1+i
            col((x, z), y+1, t-1, wall); V[x, t, z] = f'{tread}_stairs[facing={d}]'; hole.add((x, z))
            for q in range(t+1, max(t+4, y+n+3)): V[x, q, z] = 'air'
        x, z = side(c, d, n); V[x, y+n, z] = tread
        for q in range(y+n+1, y+n+4): V[x, q, z] = 'air'
    HOLES.update(hole); HOLES.update(side(c, d, k) for c in wide for k in (-2, -1, n, n+1)); top = {side(c, d, n) for c in wide}
    rim = {side(c, e) for c in hole for e in SIDE}-hole-top
    for c in rim:
        if V.get((c[0], y+n+1, c[1])) == 'air' and V.get((c[0], y+n, c[1]), 'air') != 'air': V[c[0], y+n+1, c[1]] = fence('iron_bars', {e for e in SIDE if side(c, e) in rim})
    return [side(c, d, -1) for c in wide], [side(c, d, n+1) for c in wide]
def lights():
    """天井がある所だけに灯りを付ける。低い階はつり下げ、高い階は天井に埋める"""
    for x, y, z, hang in LIGHTS:
        roof = V.get((x, y+1, z), 'air')
        if roof == 'air' or '[' in roof or V.get((x, y, z)) != 'air': continue
        if isinstance(hang, str): V[x, y, z] = hang
        elif hang: V[x, y, z] = 'lantern[hanging=true]'
        else: V[x, y+1, z] = LAMP
