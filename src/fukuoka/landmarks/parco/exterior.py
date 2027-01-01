"""福岡パルコの外側。白い板の壁、天神の交差点に向いた丸いガラスの塔、下2階のガラス、空中通路。割り付けは写真から数えた。
写真のない新館の西と南の壁、屋上は推定。名前とロゴ、広告の絵は作らない"""
import math
from fukuoka.landmarks.common import NB4, V, col, edge
from fukuoka.landmarks.parco.shape import ANNEX, BRIDGE, LEN, MAIN, NEW, NEW_E, NEW_S, NEW_W, ROOF, SPLIT, TOP, WID, tops, uv
from fukuoka.streets.fukuokaeki_dori.build import paving
WHITE, JOINT, MINT, PANE, DARK, GREY = 'white_concrete', 'smooth_quartz', 'snow_block', 'glass', 'gray_stained_glass', 'light_gray_concrete'
WING, LOW = 56, 21                            # 東の壁の南の端で低くなる所と、その高さ
panel = lambda t, y: WHITE if y % 4 == 0 or round(t) % 6 == 0 else JOINT

def side(c):
    """本館のどの面か。Cは交差点の丸い塔"""
    u, v = uv(c)
    if u > 30.6 and v < 14.3: return 'C', math.degrees(math.atan2(14.3-v, u-30.6))
    d = {'W': u, 'E': WID-u, 'N': v, 'S': LEN-v}; s = min(d, key=d.get); return s, v if s in 'WE' else u
def shop_front(t, y, top):
    """下2階のガラス。1階と2階のあいだと柱の所が、薄緑のすりガラス(雪ブロックで表す)"""
    n = round(t) % 6
    return MINT if y in (3, 4, top) or n == 0 else 'light_gray_stained_glass' if n == 3 and y < 3 else PANE
def main_wall(c, y):
    s, t = side(c); u, v = uv(c)
    if s == 'C': return (MINT if y % 4 in (3, 0) else PANE) if y <= ROOF else 'air'
    if v > SPLIT+2.2:                                                      # 増築部(西鉄福岡駅ビル)
        if y > ANNEX: return 'iron_bars' if y == ANNEX+1 else 'air'
        if s == 'S': return panel(t, y)
        if y < 8: return GREY if y in (4, 7) or round(t) % 6 == 0 else PANE
        return DARK if y in (9, 10) and round(t) % 6 in (2, 3) else panel(t, y)
    if v > SPLIT and s in 'WE': return (MINT if y % 4 in (3, 0) else 'white_stained_glass') if y <= ROOF-1 else 'air'      # 本館と増築部のあいだの、細いガラスの帯
    if s == 'E' and v > WING:                                              # 南の端。低い白い壁の上に、ガラスの箱
        if y > LOW: return 'air' if y >= ROOF else MINT if y % 4 == 0 else 'light_blue_stained_glass'
        return panel(t, y) if y > 3 else PANE
    if y > ROOF+1: return 'air'
    if s == 'W':
        if y < 4: return GREY if round(t) % 6 == 0 or y == 3 else PANE
        return DARK if y in (5, 6, 9, 10, 13, 14) and round(t) % 6 in (2, 3, 4) else panel(t, y)
    return shop_front(t, y, 7) if y < 8 else panel(t, y)
def new_side(c):
    u, v = uv(c); d = {'E': NEW_E-u, 'W': u-NEW_W, 'N': v+1.6+(u-NEW_E)*-.03, 'S': NEW_S-v}; s = min(d, key=d.get); return s, v if s in 'WE' else u
def new_wall(c, y):
    s, t = new_side(c); u, v = uv(c)
    if u > NEW_E-4.6 and v < 5: return 'air' if y > TOP else MINT if y in (4, 5, 9, 10, 15, 16, 19, 20, 23, 24, 28, 29) else PANE      # 北東の角の、ガラスの柱
    if y > TOP+1: return 'air'
    if s in 'NE' and y <= 10: return MINT if y in (4, 5, 10) or round(t) % 6 == 0 else PANE
    if s == 'N' and u < NEW_W+7: return panel(t, y) if y < LOW else 'air' if y > TOP else MINT if y in (24, 28, 29) else 'light_blue_stained_glass'
    return panel(t, y)

def base(M, N, X):
    """建物をいったん空にして、敷地の床と屋上を置く"""
    for S, h in ((M, 48), (N, 36), (X, 48)):
        for c in S: col(c, 1, h, 'air')
    for c in M | N: V[c[0], 0, c[1]] = 'polished_andesite'
    for c in X: V[c[0], 0, c[1]] = paving(c)                                # 建物データでは空中通路の下も建物なので、道に戻す
def skin(M, N):
    """外の壁。下2階は、上の白い壁より1m引っこむ。中の床を作ったあとに呼ぶ"""
    for S, wall, low, roof in ((M, main_wall, 8, ROOF+1), (N, new_wall, 11, TOP+1)):
        e0 = edge(S); e1 = edge(S-e0)
        for c in e1:
            for y in range(1, low): V[c[0], y, c[1]] = wall(c, y)
        for c in e0:
            blind = S is M and side(c)[0] == 'S' or S is N and new_side(c)[0] in 'SW' or S is M and side(c)[0] == 'E' and uv(c)[1] > WING and uv(c)[1] < SPLIT
            for y in range(1, roof+1):
                V[c[0], y, c[1]] = wall(c, y) if y >= low or blind else 'air'
            V[c[0], low, c[1]] = wall(c, low)
def roofs(M, N):
    for S, i, f in ((M, MAIN, lambda c: ROOF if uv(c)[1] < SPLIT else ANNEX), (N, NEW, lambda c: TOP)):
        e = edge(S)
        for c in S-e:
            if V.get((c[0], f(c), c[1])) not in ('sea_lantern', 'ochre_froglight', 'pearlescent_froglight'): V[c[0], f(c), c[1]] = 'smooth_stone'      # いちばん上の階の、天井の灯りは残す
        H = tops(S-e-edge(S-e), i, 26.6 if S is M else 29.5); H = {c: h for c, h in H.items() if h > f(c)}
        for c, h in H.items():
            rim = any(H.get((c[0]+a, c[1]+b), 0) < h for a, b in NB4)
            if rim: col(c, f(c)+1, h, GREY)
            V[c[0], h, c[1]] = 'smooth_stone' if not rim else GREY
            if rim and h > f(c)+8:
                for y in range(f(c)+3, h-1, 4): V[c[0], y, c[1]] = DARK if (c[0]+c[1]) % 3 else GREY      # 塔屋の細い窓
    s = edge({c for c in M if uv(c)[1] < SPLIT})                             # 増築部の屋上から見える、本館の南の壁
    for c in s-edge(M):
        for y in range(ANNEX+1, ROOF+2): V[c[0], y, c[1]] = panel(uv(c)[0], y)
def banner(M):
    """東の壁の縦長の幕。色だけ"""
    for c in edge(M):
        s, t = side(c)
        if s == 'E' and 47.3 < t < 49.3: col(c, 15, 31, 'red_concrete' if t < 48.3 else 'light_blue_wool')
def dots(M, N):
    """板の目地に点々と付いた、夜に光る灯り。壁から出した細い棒で表す"""
    out = dict(W=('west', -1, 0), E=('east', 1, 0), N=('north', 0, -1))
    for S, f, top in ((M, side, ROOF), (N, new_side, TOP)):
        for c in edge(S):
            s, t = f(c)
            if s not in ('E', 'N') or round(t) % 6 != 3 or S is M and s == 'E' and uv(c)[1] > WING: continue
            d, a, b = out[s]; o = c[0]+a, c[1]+b
            for y in range(12, top, 4):
                if o not in M and o not in N and V.get((c[0], y, c[1])) in (WHITE, JOINT): V[o[0], y, o[1]] = f'end_rod[facing={"north" if s == "E" else "east"}]'      # 壁にそって寝かせる。写真では、横向きの短い線に光る
SHAPES = (('##', '##', '##', '#.', '#.'), ('.#.', '.#.', '.#.', '###', '###'), ('##', '##', '##', '##', '##'), ('.#', '#.', '#.', '#.', '.#'), ('.#.', '#.#', '#.#', '#.#', '.#.'))
def emblem(M, N):
    """壁の右上の小さな飾り。本物の看板がある場所に、旗、三角、四角、三日月、輪を浮かせる。白く光り、三角だけ赤い(写真)。ロゴや文字ではない"""
    out = dict(E=(1, 0), N=(0, -1)); row = ['.'.join(s[k] for s in SHAPES) for k in range(5)]; red = (3, 6)      # 三角の列
    tiny = ['#####', '#####']                                              # 増築部の端は、幅5m、高さ2mほどの小さなもの(持ち主の写真)
    for S, f, s0, t0, y0 in ((M, side, 'E', 31, 26), (M, side, 'N', 17, 26), (M, side, 'E', 92.5, 24), (N, new_side, 'N', NEW_E-7, 22)):      # 面、左の端、下の高さ
        a, b = out[s0]; k = 1 if s0 == 'E' else 0; W_ = [c for c in edge(S) if f(c)[0] == s0]; at0 = min(W_, key=lambda c: abs(f(c)[1]-t0))[k]
        R, lo, hi = (tiny, 1, 2) if t0 == 92.5 else (row, *red)
        for c in W_:
            i = at0-c[k]; o = c[0]+a, c[1]+b                               # 左の端から数えた列。斜めの壁でも欠けない
            if not 0 <= i < len(R[0]) or o in S: continue
            for y in range(len(R)):
                if R[-1-y][i] == '#': V[o[0], y0+y, o[1]] = 'redstone_block' if lo <= i < hi else 'sea_lantern'
def glow(M, N):
    """丸い塔とガラスの柱の、窓の天井ぎわの灯り。夜に、窓のまわりが明るく見える"""
    for S, ok, ys in ((M, lambda c: side(c)[0] == 'C', range(3, 32, 4)), (N, lambda c: uv(c)[0] > NEW_E-5 and uv(c)[1] < 6, (15, 19, 23, 28))):
        for c in edge(S-edge(S)):
            if ok(c):
                for y in ys:
                    if y > 10 and V.get((c[0], y, c[1])) == 'air': V[c[0], y, c[1]] = 'sea_lantern'
def bridges(M, N, ground):
    """通りの上の空中通路。本館5階と新館4階、本館7階と新館6階をつなぐ。あいだに斜めの骨組み"""
    A = {c for c in ground if NEW_E-1.2 < uv(c)[0] < .6 and BRIDGE[0] <= uv(c)[1] < BRIDGE[1]}; out = A-M-N
    rail = {c for c in out if uv(c)[1] < BRIDGE[0]+1.1 or uv(c)[1] >= BRIDGE[1]-1.1}
    for c in out:
        u = uv(c)[0]
        for f in (16, 24):
            V[c[0], f-1, c[1]] = WHITE; V[c[0], f, c[1]] = MINT if c in rail else 'polished_diorite'; V[c[0], f+4, c[1]] = WHITE if c in rail or round(u) % 2 else 'ochre_froglight'
            for y in (f+1, f+2, f+3): V[c[0], y, c[1]] = ('air' if c not in rail else MINT if y == f+3 else PANE)
        if c in rail:
            k = round(u+11) % 4; V[c[0], 21, c[1]] = V[c[0], 22, c[1]] = 'air'
            if k == 0: col(c, 21, 22, WHITE)
            elif k in (1, 2): V[c[0], 20+k, c[1]] = WHITE
    for c in (edge(M) | edge(N)) & {c for c in M | N if BRIDGE[0]+1.1 <= uv(c)[1] < BRIDGE[1]-1.1 and NEW_E-1.6 < uv(c)[0] < 1.6}:      # 両側の壁の口
        for f in (16, 24): col(c, f+1, f+3, 'air')
