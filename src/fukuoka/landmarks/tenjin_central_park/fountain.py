"""噴水広場。旧福岡県庁の石の柱を立てた舞台と、水の階段、噴水。柱の位置と水盤の形は図面、高さと色は写真から決めた。噴水の数と高さは推定"""
from fukuoka.landmarks.common import NB4, V, col, edge
from fukuoka.landmarks.tenjin_central_park.plan import APRON, COLUMNS, F_, FRONT, LONE, POOL, STAGE, STEP, poly, spots, uv
POST, CAP = 'andesite_wall[up=true,north=none,east=none,south=none,west=none,waterlogged=false]', 'smooth_stone_slab[type=bottom]'

def column(c, y0, h):
    """石の柱。台石、細い柱、上の飾り"""
    x, z = c; V[x, y0, z] = 'polished_andesite'; col(c, y0+1, y0+h, POST); V[x, y0+h+1, z] = CAP
def jet(c, h, pool):
    """噴水。細い管の上に水源を置くと、まわりへ落ちる"""
    x, z = c; near = [(x+a, z+b) for a, b in NB4]; assert all(n in pool and (n[0], 1, n[1]) not in V for n in near), c
    col(c, 1, h-1, POST); V[x, h, z] = 'water[level=0]'; V[x, 0, z] = 'smooth_stone'
    for p, q in near:
        V[p, h, q] = 'water[level=1]'
        for y in range(1, h): V[p, y, q] = 'water[level=8]'
def fountain(ground):
    """水のあるマスを返す"""
    apron, pool, stage, step = poly(APRON, F_) & ground, poly(POOL, F_), poly(STAGE, F_), poly(STEP, F_); water = pool-stage-step; assert pool <= apron
    for c in apron:
        u, v = uv(c); back = u > 1112 or v < 380; V[c[0], 0, c[1]] = ('polished_deepslate' if round(u/5.24) % 4 == 0 or round(v/5.24) % 4 == 0 else 'polished_andesite') if back else 'andesite'
    for c in water: V[c[0], 0, c[1]] = 'water'; V[c[0], -1, c[1]] = 'smooth_stone'
    rim = {c for c in edge(water) if not any((c[0]+a, c[1]+b) in stage | step for a, b in NB4)}
    for c in rim:
        u, v = uv(c)
        if u < 1076 or v < 407 and u < 1113: V[c[0], 0, c[1]] = 'polished_andesite'; V[c[0], 1, c[1]] = 'polished_diorite_slab[type=bottom]'; water -= {c}      # 腰かけられる石の縁
    for c in stage | step: V[c[0], 0, c[1]] = 'smooth_stone'
    for c in stage: V[c[0], 1, c[1]] = 'polished_andesite' if c in edge(stage) else 'smooth_stone'
    # 水の階段。舞台のきわから流れて、水盤へ落ちる。両わきは石でせき止める
    vs = [uv(c)[1] for c in step]; side = {c for c in step if min(uv(c)[1]-min(vs), max(vs)-uv(c)[1]) < 6 or any((c[0]+a, c[1]+b) in water and abs(uv((c[0]+a, c[1]+b))[0]-uv(c)[0]) < 2.6 for a, b in NB4)}; lane = step-side
    for c in side: V[c[0], 1, c[1]] = 'polished_andesite'
    level = {c: 0 for c in lane if any((c[0]+a, c[1]+b) in stage for a, b in NB4)}
    while new := {c for c in lane-level.keys() if sum((c[0]+a, c[1]+b) in level for a, b in NB4) > 1}: level |= dict.fromkeys(new, 0)      # 水源が2つ隣にあると、そこも水源になる
    todo = list(level)
    for c in todo:
        for a, b in NB4:
            n = (c[0]+a, c[1]+b)
            if n in level or n not in lane and not (b < 0 and n in water): continue                # 水盤へは北へだけ落ちる
            level[n] = level[c]+1
            if n in lane: todo.append(n)
    while dry := {c for c, n in level.items() if n and (c[0], c[1]+1) not in level}:      # 南から水が来ないマスは、石のわきにする
        for c in dry: del level[c]; lane.discard(c); V[c[0], 1, c[1]] = 'polished_andesite' if c in step else 'air'
    assert lane <= level.keys() and max(level.values()) < 8
    for c, n in level.items(): V[c[0], 1, c[1]] = f'water[level={n}]'
    for c in spots(COLUMNS, F_): assert c in stage, c; column(c, 2, 4)
    for c in spots(FRONT, F_):                                              # 前の2本は、水盤から立つ高い台の上
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (c[0]+a, c[1]+b)
                if (a and b) or n in lane: continue
                for y in (0, 1): V[n[0], y, n[1]] = 'smooth_stone'
                water.discard(n)
                if n in level: del level[n]
        V[c[0], 2, c[1]] = 'polished_andesite'; column(c, 3, 3)
    for c in spots(LONE, F_): column(c, 1, 3)
    pool = {c for c in water if c not in level}
    for p, h in (((325, 292), 3), ((325, 540), 3), ((395, 290), 2), ((400, 548), 2)): jet(min((c for c in pool if all((c[0]+a, c[1]+b) in pool and (c[0]+a, 1, c[1]+b) not in V for a, b in NB4)), key=lambda c: abs(complex(*uv(c))-complex(F_[0]+p[0]*.3, F_[1]+p[1]*.3))), h, pool)
    for c in spots(((560, 225), (640, 225), (660, 390), (665, 500), (620, 590), (500, 650), (380, 680)), F_): V.setdefault((c[0], 1, c[1]), 'polished_diorite')      # 石の腰かけ
    return pool | level.keys()
