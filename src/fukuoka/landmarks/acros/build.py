"""アクロス福岡の外側と、公園から明治通りへ抜ける1階の通り。南は階段状の庭(garden.py)、北と東西はガラスの壁。
段の高さと輪郭はPLATEAUのLOD2(shape.py)、壁の割り付け、入口、ガラスの筒は写真から決めた。
筒の高さはLOD2(約51m)、北の壁のくぼみの位置と大きさは写真から計算した。1階の通りの幅、回廊の奥行、明かりは推定。店、名前、看板は作らない"""
import math, random
from fukuoka.city import build as C
from fukuoka.landmarks.acros import garden
from fukuoka.landmarks.acros.shape import ID, STEPS, WING, at, load, uv
from fukuoka.landmarks.common import NB4, SIDE, V, col, edge, fence
from fukuoka.source.analyze import W
STATUS = [dict(name='アクロス福岡', level='photo', ids=(ID, WING))]      # 作り込みの地図(render/progress.py)の記録
GLASS, DARK, BAND, SLAB = 'light_blue_stained_glass', 'gray_stained_glass', 'gray_concrete', 'light_gray_concrete'
WHITE, STONE, GREY = 'white_concrete', 'smooth_stone', 'andesite'
LAMP = 'ochre_froglight'
BASE, CROWN, ROOF, TUBE = 11, 55, 61, 52      # 白い低層部の上、北の灰色の帯の下、屋上、ガラスの筒の上
SHOULDER = 18                                 # 低層部の白い壁が、東西へ回り込む長さ
HOLE = (44, 55, 28, 43)                       # 北の壁のくぼみ(uの範囲、yの範囲)
PORCH, HALL = (43, 59, 9), (47, 56, 6)        # 北の入口のくぼみと、1階の通り(uの範囲、天井の高さ)

def skin(c, side, y, t, h):
    """外壁の1マス。sideは面、tは面に沿った距離、hはそこの壁の高さ"""
    n = round(t); k = (y-BASE) % 4
    if h >= ROOF and y >= CROWN: return GREY
    if side == 'N' or t < SHOULDER:                                   # 白い石の低層部
        if y <= BASE:
            if n % 4 == 0 or y in (BASE, BASE-1) or side != 'N' and y in (4, 7): return WHITE
            return DARK if y < 4 else 'light_gray_stained_glass' if side != 'N' else GLASS
    elif y <= BASE:
        if y in (BASE, 5): return SLAB
        if y in (BASE-1, 1): return STONE if y == 1 else BAND
        return DARK if y < 5 else GLASS
    return SLAB if k == 0 else (DARK if side == 'N' else BAND) if k == 3 else GLASS

def shell(H, S, ground):
    """北と東西の壁と、窓の奥の床と壁"""
    ring, inner, seen = [], S, {}
    for _ in range(5): e = edge(inner); ring.append(e); inner = inner-e
    south = max(uv(c)[1] for c in S)
    for d, e in enumerate(ring):
        for c in e:
            u, v = uv(c); h = H[c] if c in H else 0
            gap = {'N': v, 'W': u}; side = min(gap, key=gap.get) if min(gap.values()) < d+2 else 'E'
            if side == 'E' and south-v < d+1.6 or not h: continue             # 南は庭の壁
            t = u if side == 'N' else v
            for y in range(1, h if h in STEPS else h+1):
                floor = y > 1 and ((y-BASE) % 4 == 0 and y >= BASE or y == 5)
                if d == 0: V[c[0], y, c[1]] = skin(c, side, y, t, h)
                elif d == 4 or h >= ROOF and y >= CROWN and d == 1: V[c[0], y, c[1]] = SLAB
                elif floor: V[c[0], y, c[1]] = LAMP if d == 2 and round(t) % 6 == 3 else STONE
            if d == 0: seen[c] = side, h
    for (x, z), (side, h) in seen.items():                             # 階ごとに張り出す日よけと、段の端のコンクリートの板
        if side == 'N': continue
        for a in (-1, 1):
            if (x+a, z) in S or not ground((x+a, z)): continue
            for y in (5, *range(BASE, CROWN, 4)):
                if y <= h and not (uv((x, z))[1] < SHOULDER and y < BASE): V[x+a, y, z] = 'smooth_stone_slab[type=top]'
        low = min((H.get((x+i, z+1), h) for i in (-1, 0, 1)), default=h)
        if low < h <= 51: col((x, z), low+1, h+1, WHITE)

def roof(H, free):
    """屋上。62の高さは、白い塔屋と見晴らし台"""
    for c, h in H.items():
        if h < CROWN: continue
        u, v = uv(c); x, z = c; low = min(H.get((x+a, z+b), h) for a, b in NB4)
        V[x, h, z] = 'polished_andesite' if h == 62 else STONE
        if low < h and low >= 51:                                      # 塔屋の白い壁と、南の細い窓
            n = round(u) % 24
            for y in range(low, h+1): V[x, y, z] = DARK if h == 62 and n in (10, 13) and 54 < y < 60 else WHITE
        if h == ROOF and v < 1.6: V[x, h+1, z] = GREY
        if h == ROOF and 4 < v < 12 and 10 < u < 88:                   # 屋上の機械を隠す、浅いくぼみ
            V[x, h, z] = 'polished_deepslate' if round(u) % 8 else SLAB
            if round(u) % 8 in (3, 4) and round(v) in (7, 8): V[x, h+1, z] = SLAB
    deck = {c for c, h in H.items() if h == 62}
    rail = {c for c in deck if any((c[0]+a, c[1]+b) not in deck for a in (-1, 0, 1) for b in (-1, 0, 1))}      # 斜めの所でも柵が切れないように、角も数える
    for c in rail: V[c[0], 63, c[1]] = fence('iron_bars', {d for d, (a, b) in SIDE.items() if (c[0]+a, c[1]+b) in rail})
    mid = {c for c in deck if 34 < uv(c)[0] < 62 and uv(c)[1] < 12}
    for c in mid-rail:
        if uv(c)[1] > 5 and round(uv(c)[1]) == 8 and round(uv(c)[0]) % 8 < 5: V[c[0], 63, c[1]] = 'spruce_slab[type=bottom]'      # ベンチ
    # 最上段から見晴らし台へ上がる、広い階段
    top = 546
    for x in range(2849, 2855):
        for i in range(-3, 11):
            y, z = 62-max(i, 0), top+i
            if (x, z) not in H: continue
            for q in range(min(H[x, z], y)+1 if H[x, z] < 55 else 52, 66): V[x, q, z] = 'air'
            col((x, z), 51, y-1, STONE); V[x, y, z] = 'polished_andesite_stairs[facing=north]' if i >= 0 else 'polished_andesite'; free[x, z] = y
    for x in (2848, 2855):
        for i in range(0, 11):
            y, z = 62-i, top+i
            if (x, z) in H: col((x, z), 51, y+1, WHITE); free[x, z] = y+1

def tube(T, H):
    """吹き抜けのガラスの筒。西は丸く、東はまっすぐ。段より下は、階ごとの回廊になる"""
    rim = edge(T); cu = sum(uv(c)[0] for c in T)/len(T); cv = sum(uv(c)[1] for c in T)/len(T)
    flat = lambda c: (c[0]-2867)*(581-552)-(c[1]-552)*(2883-2867)                                   # まっすぐな面からのずれ
    for c in rim:
        u, v = uv(c); near = [H[n] for a in (-1, 0, 1) for b in (-1, 0, 1) if (n := (c[0]+a, c[1]+b)) in H]; low = max(near, default=1)
        t = v if abs(flat(c)) < 60 else math.atan2(v-cv, u-cu)*15
        for y in range(1, TUBE+1):
            k = (y-BASE) % 4
            if y > low: V[c[0], y, c[1]] = 'polished_diorite' if y == TUBE else WHITE if k == 0 or round(t) % 4 == 0 else GLASS      # 白い鉄の枠
            else: V[c[0], y, c[1]] = WHITE if k in (0, 3) else LAMP if k == 2 and round(t) % 12 == 0 else 'light_gray_stained_glass' if y > 5 else STONE if round(t) % 6 == 0 else DARK
    for c in T-rim:
        u, v = uv(c); V[c[0], 0, c[1]] = 'polished_granite' if round(v) % 4 < 2 else 'smooth_quartz'
        V[c[0], TUBE, c[1]] = 'polished_diorite' if round(u) % 5 == 0 or round(v) % 5 == 0 else 'light_gray_stained_glass'
    back = {(x+a, z+b) for x, z in rim for a in (-1, 0, 1) for b in (-1, 0, 1)}-T                    # 筒の外が暗く透けないための壁
    for c in back & H.keys(): col(c, 1, min(H[c]-1, 50), SLAB)

def gate(G, S):
    """公園側の入口。石張りの大きな塊に、三角の口が開く"""
    vs = [uv(c)[1] for c in G]; v0, v1 = min(vs), max(vs); front = lambda c: v1-uv(c)[1]
    mid = sum(uv(c)[0] for c in G if front(c) < 3)/sum(front(c) < 3 for c in G); rim = edge(G)
    for c in G:
        u, v = uv(c); d = front(c); top = round(16+5*(v-v0)/(v1-v0))
        for y in range(1, top+1):
            half = 7.2*(1-(y-1)/14.5); hole = abs(u-mid) < half and d < 9
            if hole: b = 'air' if d < 7 or abs(u-mid) < 2 and y < 4 else DARK if d < 8 else 'air'
            elif abs(u-mid) < 4.5 and y <= HALL[2]: b = 'air'
            elif c in rim or d < 9 or y >= top-1: b = STONE
            else: b = SLAB
            V[c[0], y, c[1]] = b
        if d > 3 and c not in rim and round(v) % 3 == 0: V[c[0], top, c[1]] = DARK      # 上の面の、細い明かり取り
        V[c[0], 0, c[1]] = 'polished_andesite'
    return mid

def passage(T, G, S, mid):
    """北の入口のくぼみと、筒を通って公園へ抜ける通り"""
    a, b, h = PORCH; va = min(uv(c)[1] for c in T)+3; vb = max(uv(c)[1] for c in T)-4; vg = min(uv(c)[1] for c in G)
    for c in S-G:
        u, v = uv(c)
        if a <= u < b and v < 8:
            for y in range(1, h+1): V[c[0], y, c[1]] = 'air' if v < 7 or abs(u-51) < 3 and y < 4 else SLAB if y in (4, h) or round(u) % 4 == 0 else GLASS
            V[c[0], h+1, c[1]] = LAMP if round(u) % 5 == 1 and round(v) == 3 and v < 7 else WHITE; V[c[0], 0, c[1]] = 'polished_andesite'
        elif v < 8 and (abs(u-a) < 1 or abs(u-b) < 1): col(c, 1, h+1, WHITE)
        for p, q, lo, hi in ((7, va, *HALL[:2]), (vb, vg+1, min(HALL[0], mid-4.5), mid+4.5)):
            if not p < v < q or not lo-1 <= u < hi+1: continue
            inside = lo <= u < hi; top = HALL[2]
            if c in T and c not in edge(T): continue
            for y in range(1, top+1): V[c[0], y, c[1]] = 'air' if inside else WHITE
            V[c[0], top+1, c[1]] = LAMP if inside and round(v) % 5 == 0 and abs(u-(lo+hi)/2) < 1 else WHITE
            if inside: V[c[0], 0, c[1]] = 'polished_granite' if round(v) % 4 < 2 else 'smooth_quartz'
def hole(S):
    """北の壁の真ん中の、四角いくぼみ"""
    a, b, y0, y1 = HOLE
    for c in S:
        u, v = uv(c)
        if a-1 <= u < b+1 and v < 7:
            for y in range(y0-1, y1+2):
                inside = a <= u < b and y0 <= y <= y1
                if inside: V[c[0], y, c[1]] = 'air' if v < 5.5 else BAND if (y-BASE) % 4 == 0 or round(u) % 4 == 0 else 'black_stained_glass'
                elif v >= 1.4: V[c[0], y, c[1]] = BAND
def frontage(H, G, free, ground, gateu):
    """庭のいちばん下の壁と、公園との境の石の柱、東西の生け垣"""
    for (x, z), h in H.items():
        for a, b in NB4:                                               # 段の壁
            n = (x+a, z+b); low = H.get(n, 0)
            if h in STEPS and low < h and (n in H or b == 1 and uv((x, z))[1] > 90):
                for y in range(low, h):
                    glass = not low and 1 < y < 5 and round(uv((x, z))[0]) % 8 not in (0, 1)
                    V.setdefault((x, y, z), DARK if glass else STONE)
        if h in STEPS and any((x+a, z+b) in G for a, b in NB4):         # 入口の塊のうしろ。塊より庭が高い所の壁
            for y in range(1, h): V.setdefault((x, y, z), STONE)
        if h in STEPS: V.setdefault((x, h-1, z), 'dirt' if h > 5 else STONE); V.setdefault((x, h, z), STONE if 'stairs[' in V.get((x, h+1, z), '') else 'grass_block')      # 階段の下の草は、日が当たらず土に変わる
    south = max(uv(c)[1] for c in H)
    for c in H:                                                        # いちばん下の窓の奥の壁
        if H[c] == 5 and 3 <= south-uv(c)[1] < 4.5:
            for y in range(1, 4): V.setdefault((c[0], y, c[1]), SLAB)
    for i in range(16):
        u = 6+i*6; c = at(u, south+7)
        if abs(u-gateu) < 3 or not ground(c) or any((c[0]+a, c[1]+b) in free for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
        col(c, 1, 4, 'polished_diorite'); V[c[0], 5, c[1]] = 'polished_diorite_slab[type=bottom]'
    for c in {(x+a*k, z) for x, z in H for a in (-1, 1) for k in (3, 4)}-H.keys():
        u, v = uv(c)
        if 24 < v < 96 and ground(c) and round(v) % 24 > 4 and all(ground((c[0]+a, c[1])) for a in (-1, 1)):
            V[c[0], 1, c[1]] = STONE; V[c[0], 2, c[1]] = 'azalea_leaves[persistent=true]'
def wing(b):
    """西の歩道に立つ、上が斜めのコンクリートの箱"""
    zs = [c[1] for c in b['cells']]
    for c in b['cells']: h = round(11-6*(c[1]-min(zs))/(max(zs)-min(zs))); col(c, 1, h, STONE)

def acros(B, g):
    by = {b['id'][5:13]: b for b in B}; S = set(by[ID]['cells']); H, T, G = load(S); rnd = random.Random(1995); free = {}
    taken = {c for b in B for c in b['cells']}; ground = lambda c: g[c[1]*W+c[0]] in (C.LOT, C.PARK) and c not in taken
    shell(H, S, ground); roof(H, free); tube(T, H); mid = gate(G, S); hole(S); passage(T, G, S, mid)
    garden.stairs(H, free); garden.cascade(H, free); garden.pond(H, free, ground); frontage(H, G, free, ground, mid)
    n = garden.plants(H, free, rnd, T | G, ground); wing(by[WING])
    for c in S:
        for y in range(1, 63): V.setdefault((c[0], y, c[1]), 'air')
    print('アクロス福岡の木', n)
    return {'acros': (2895, 1, 690, 167, -14), 'acros_deck': (2851, 63, 540, 0, 20)}
