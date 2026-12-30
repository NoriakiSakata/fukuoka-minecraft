"""西日本シティビル(2026年3月竣工)。landmarks/hakata_station/build.py から使う。PLATEAU(2024年度)のあとに完成したので、データにはない。
敷地の面積、階数、高さ59.7mは公表値。輪郭は敷地から、壁の割り付けは写真からの推定。
名前、ロゴ、置かれた美術作品は作らない。"""
import math
from fukuoka.landmarks.common import NB4, col, edge, lot, rounded, shrink
STATUS = [dict(name='西日本シティビル', level='photo', shape=((4298, 871), (4299, 851), (4303, 800), (4310, 795), (4323, 795), (4349, 797), (4357, 805), (4356, 836), (4353, 876), (4345, 884), (4312, 883), (4303, 881)), move=(0, -6))]      # 作り込みの地図(render/progress.py)の記録
GG = 'gray_stained_glass'
LB = 'light_blue_stained_glass'
LG = 'light_gray_stained_glass'
TILE = 'stripped_oak_wood'
SOFFIT = 'stripped_spruce_wood'
BANK = (4325, 840)                            # 敷地の中の1点

def bank(V, g, keep):
    A = lot(g, BANK); S = A-keep; T = rounded(shrink(A, 1), 9); e = edge(T); TOP = 57
    ne = (max(x for x, z in T), min(z for x, z in T)); far = lambda c: math.hypot(c[0]-ne[0], c[1]-ne[1])
    low = lambda c: 5+max(0, round(4*(1-far(c)/40)))                 # 北東の角へ向かって、軒下が高くなる
    G = {c for c in shrink(T, 3) if far(c) > 27}-keep                 # 1階。北東は広場にする
    for c in S: V[c[0], 0, c[1]] = 'polished_diorite' if c[0] % 6 and c[1] % 6 else 'smooth_stone'
    for c in edge(G):
        t = c[0]+c[1]; col(c, 1, low(c), LG if t % 6 else 'polished_deepslate')
    for c in T:
        V[c[0], low(c)+1, c[1]] = 'ochre_froglight' if c not in G and c[0] % 5 == 0 and c[1] % 5 == 0 else SOFFIT
        V[c[0], TOP, c[1]] = 'smooth_stone'
    for x, z in ((ne[0]-9, ne[1]+22), (ne[0]-22, ne[1]+9), (ne[0]-11, ne[1]+11)):
        for a in (0, 1):
            for b in (0, 1): col((x+a, z+b), 1, low((x+a, z+b)), TILE)
    R = [T, shrink(T, 1), shrink(T, 2)]; e1, e2 = edge(R[1]), edge(R[2])
    for x, z in e:
        out = [(a, b) for a, b in NB4 if (x+a, z+b) not in T]; t = z if out[0][0] else x; inn = (x-out[0][0], z-out[0][1]); b0 = low((x, z))+1
        for y in range(b0, 61):
            if 35 <= y <= 38: V[x, y, z] = 'air'; continue          # 9階の切れ込み
            if y in (b0, 34, 39, 60): V[x, y, z] = TILE; continue
            tile = t % 5 == 0 if y < 34 and (y < 20 or t % 10) else t % 5 in (0, 1)
            if tile or len(out) > 1 or inn not in e1: V[x, y, z] = TILE if tile else GG
            elif t % 5 == 4: V[x, y, z] = 'air'; V[inn[0], y, inn[1]] = GG          # のこぎり状のへこみ
            else: V[x, y, z] = 'gray_concrete' if (y-b0) % 4 == 0 else LB if t % 5 == 2 else GG
    for c in T-shrink(T, 4): V[c[0], 34, c[1]] = V[c[0], 39, c[1]] = 'smooth_stone' if c not in e else TILE
    for c in e2: col(c, 35, 38, LG if (c[0]+c[1]) % 6 else 'black_concrete')
    for c in shrink(T, 12): V[c[0], 60, c[1]] = 'light_gray_concrete'
    for c in edge(shrink(T, 12)): col(c, 58, 60, 'light_gray_concrete')
    ring = S-shrink(A, 1)                                              # 歩道ぞいの植え込み。入口は空ける
    for c in ring:
        if c not in T and (c[0]+c[1]) % 14 < 8 and far(c) > 20: V[c[0], 0, c[1]] = 'grass_block'; V[c[0], 1, c[1]] = 'azalea_leaves[persistent=true]' if (c[0]*7+c[1]) % 4 else 'flowering_azalea_leaves[persistent=true]'
    return S, T
