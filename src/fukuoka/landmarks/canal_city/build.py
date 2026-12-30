"""キャナルシティ博多の外側。川と屋台街から見える面を作り込む。
敷地の輪郭とホテルの高さはPLATEAU。そのほかは1つの箱(高さ47m)なので、棟の分かれ方は国土地理院の空中写真、
高さと壁の色は、対岸から撮られた写真(2019年、2026年11月)と夜の屋台街の写真から読み取った推定。
名前、ロゴ、店の看板の文字は作らず、大きな看板は色と灯りだけにする。中は作っていない。"""
import math
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col, edge
STATUS = [dict(name='キャナルシティ', level='photo', ids=('facadebf', '6ea15d36',))]      # 作り込みの地図(render/progress.py)の記録
MALL, HOTEL = 'bldg_facadebf', 'bldg_6ea15d36'
DRUM = (3612.5, 858.5)                         # 円筒の中心
BOXH = 47                                      # PLATEAUの箱の高さ
HEIGHT = {'theater': 36, 'inn': 47, 'cinema': 47, 'east': 30, 'corner': 38, 'park': 33, 'tower': 49, 'tail': 22}
BASE = 22                                      # 駐車場の階の下の、茶色い壁の高さ
CREAM, BROWN, RED, DARK = 'white_terracotta', 'light_gray_terracotta', 'terracotta', 'black_stained_glass'
LIT = 'ochre_froglight'

far = lambda c: math.hypot(c[0]+.5-DRUM[0], c[1]+.5-DRUM[1])
def west_of(c): return c[0] < 3639-(c[1]-863)*.125       # 奥の高い棟の、川側の壁の線
def zone(c):
    """どの棟か"""
    x, z = c
    if z < 694 and x < 3664: return 'theater'
    if x >= 3703 and z < 835: return 'east'
    if z < 786 and x >= 3634: return 'inn'
    if x < 3626 and z < 868 or far(c) < 12: return 'drum'
    if z < 862 and x >= 3647: return 'cinema'
    if z >= 942: return 'tail'
    if z >= 863 and not west_of(c): return 'tower'
    return 'corner' if z < 888 else 'park'
def facing(c, cells):
    """壁の外向きの向きと、壁にそった位置"""
    n = [sum(d[i] for d in ((a, b) for a in range(-3, 4) for b in range(-3, 4)) if (c[0]+d[0], c[1]+d[1]) not in cells) for i in (0, 1)]
    return ('W' if n[0] < 0 else 'E', c[1]) if abs(n[0]) >= abs(n[1]) else ('N' if n[1] < 0 else 'S', c[0])
lit = lambda t, y, k: (t*7919+y*104729+t*y*31) % 100 < k      # 灯りのついた窓。いつも同じ並びになる

def skin(k, f, t, y, h):
    """棟ごとの壁の1マス"""
    if k in ('theater', 'inn', 'cinema', 'east'):
        if y < 6: return 'stone_bricks' if t % 7 else 'polished_blackstone'
        if k == 'inn' and y < h-2 and y % 4 in (2, 3) and t % 4 in (1, 2): return LIT if lit(t//4, y//4, 14) else DARK
        return CREAM if y % 5 == 0 or y == h else RED if y % 5 == 1 and k != 'theater' else BROWN
    if k == 'tower':
        return 'light_gray_concrete' if y % 6 else 'smooth_stone'
    if y < 5: return (LIT if lit(t//3, 1, 45) else DARK) if t % 6 in (2, 3) and 1 < y < 4 else 'stone_bricks'
    if y == h and k != 'park': return CREAM
    if y in (9, 15, 21, 27, 33): return CREAM
    if y in (12, 18) and t % 11 in (4, 5): return DARK
    if k == 'corner' and y > 22 and y % 6 == 1 and t % 9 < 6: return DARK      # 横に細い窓
    return BROWN

def mall(S):
    Z = {c: zone(c) for c in S}; top = lambda c: HEIGHT.get(Z.get(c), 0)
    for c, k in Z.items():
        if k == 'drum': col(c, 1, BOXH, 'air'); continue
        h = HEIGHT[k]
        if h < BOXH: col(c, h+1, BOXH, 'air')
        V[c[0], h, c[1]] = 'light_gray_concrete' if k == 'tower' else 'smooth_stone'
        near = [(c[0]+a, c[1]+b) for a, b in NB4]; low = min(0 if n not in S else BASE if Z[n] == 'park' and k != 'park' else top(n) for n in near)
        if low >= h: continue
        f, t = facing(c, S)
        for y in range(max(1, low), h+1):
            if k == 'park' and y > BASE:            # 青い手すりの駐車場。奥まで開いている
                V[c[0], y, c[1]] = 'blue_concrete' if (y-BASE) % 5 in (1, 2) else 'light_gray_concrete' if t % 10 == 0 else 'air'
            else: V[c[0], y, c[1]] = skin(k, f, t, y, h)
    for c in edge(S):                            # 川側の茶色い壁を、下から照らす
        f, t = facing(c, S)
        if f == 'W' and Z[c] in ('corner', 'park') and t % 7 == 0 and (c[0]-1, c[1]) not in S:
            for y in (7, 16): V[c[0]-1, y, c[1]] = 'light[level=12]'
    P = {c for c, k in Z.items() if k == 'park'}; rim = edge(P)
    for c in P:                                  # 駐車場の床と灯り、屋上の駐車ます
        for y in (BASE, BASE+5): V[c[0], y, c[1]] = 'smooth_stone'
        if c not in rim:
            for y in (BASE+4, BASE+9):
                if c[0] % 6 == 0 and c[1] % 7 == 0: V[c[0], y, c[1]] = 'sea_lantern'
            if c[1] % 3 == 0 and c[0] % 14 < 5: V[c[0], HEIGHT['park'], c[1]] = 'white_concrete'
    return Z

def signs(Z):
    """奥の高い棟の、川側の壁につく大看板。文字と印は入れない"""
    front = {}
    for c, k in Z.items():
        if k == 'tower' and c[0] < front.get(c[1], 9999): front[c[1]] = c[0]
    for z, x in front.items():
        if 880 <= z <= 914:                      # 赤い看板と、光る画面
            for y in range(37, 49):
                screen = 884 <= z <= 892 and 40 <= y <= 45; b = 'pearlescent_froglight' if screen else 'red_concrete'
                for i in (1, 2): V[x-i, y, z] = b if i == 2 or not screen else 'red_concrete'
            if z % 3 == 0:
                for y in (38, 43, 48): V[x-3, y, z] = 'light[level=15]'
        if 922 <= z <= 938:                      # 白く光る箱。色の帯だけを入れる
            for y in range(35, 50):
                rim = y in (35, 49) or z in (922, 938); a = y-35; strip = a in (3, 4) and z % 8 < 6 or a in (10, 11) and z < 931
                for i in range(1, 5): V[x-i, y, z] = 'smooth_quartz' if rim else ('light_blue_concrete' if a > 6 else 'red_concrete') if strip else 'pearlescent_froglight' if i == 4 else 'white_concrete'

def drum(S):
    """赤い横じまの円筒と、そのまわりの青い船形の飾り"""
    disc = lambda r: [(x, z) for x in range(3585, 3641) for z in range(830, 887) if far((x, z)) <= r]
    solid = S-{c for c in S if zone(c) == 'drum'}
    def free(p, b):
        if (p[0], p[2]) not in solid and V.get(p, 'air') == 'air': V[p] = b
    def r_b(y):
        if y <= 2: return 10.5, 'cyan_terracotta'
        if y <= 10: return 10.5, 'orange_terracotta' if y != 7 else 'cyan_terracotta'
        if y <= 13: return 11.5, 'lapis_block'
        if y <= 25: return 10.5, 'terracotta' if y % 4 else 'orange_terracotta'
        if y <= 37: return ((12.6, 'orange_concrete'), (10.5, 'shroomlight'), (10.5, 'red_terracotta'))[(y-26) % 3]
        if y == 38: return 11.5, 'orange_concrete'
        return 10.5, 'white_concrete' if y % 2 else 'light_gray_concrete'
    for y in range(1, 46):
        r, b = r_b(y)
        for c in disc(r):
            if c in solid and top_of(c) >= y: continue
            shell = far(c) > r-1.6 or y in (13, 25, 45) or r > 11 and far(c) > 8.5
            if shell: V[c[0], y, c[1]] = 'white_concrete' if y == 45 else b
    for c in disc(13.6):                         # 白い頭の部分を下から照らす
        if 12.6 < far(c) and c not in solid and (c[0]+c[1]) % 3 == 0:
            for y in (40, 44): V[c[0], y, c[1]] = 'light[level=14]'
    for c in disc(20.5):                         # 船形の帯。北西の交差点を向き、両はしへ細くなる
        q = far(c); a = math.degrees(math.atan2(c[1]+.5-DRUM[1], c[0]+.5-DRUM[0])); d = abs((a+150+180) % 360-180)
        if d > 105 or c in solid: continue
        deep = 2+round(5*math.cos(math.radians(min(90, d*.86))))
        for y in range(25-deep, 27):
            if 20.5-1.7-(25-y)*.35 < q <= 20.5-(max(0, 25-y))*.35: V[c[0], y, c[1]] = 'lapis_block' if y in (26, 25-deep) else 'light_blue_terracotta' if y % 3 else 'cyan_terracotta'
    for i in range(-11, 12):                     # 帯の外側と、骨組みの内側を照らす
        for q, y in ((21.8, 23), (13.2, 9), (13.2, 17)):
            a = math.radians(-150+i*(9 if q > 20 else 11)); c = (math.floor(DRUM[0]+q*math.cos(a)), math.floor(DRUM[1]+q*math.sin(a)))
            free((c[0], y, c[1]), 'light[level=13]')
    for i in range(-4, 5):                       # 帯を支える斜めの骨組み。となりの骨と交わる
        for s in (-1, 1):
            for j in range(41):
                t = j/40; a = math.radians(-150+i*24+s*12*t); q = 11.2+8*t; y = round(13+10*t)
                c = (math.floor(DRUM[0]+q*math.cos(a)), math.floor(DRUM[1]+q*math.sin(a)))
                free((c[0], y, c[1]), 'cyan_terracotta')
def top_of(c): return HEIGHT.get(zone(c), 0)

def hyatt(b):
    """川にそって長いホテル。北は赤茶、南は帯のある茶色で、間に羽根板の塔が立つ"""
    S, H = b['cells'], b['h']
    for c in edge(S):
        f, t = facing(c, S); z = c[1]; vent = f == 'W' and 794 <= z <= 805; red = z < 780
        for y in range(1, H+1):
            if y < 10:
                b_ = 'polished_blackstone' if t % 8 < 2 or y == 9 else LIT if y < 5 and lit(t, 0, 25) else DARK
            elif vent: b_ = ('light_gray_concrete' if y % 2 else 'smooth_stone') if y > 38 else CREAM if y % 6 == 0 else BROWN
            elif y >= H-1: b_ = LIT if y == H-1 else 'smooth_sandstone'      # 夜に金色に光る屋上のふち
            elif y % 4 in (2, 3) and t % 3 == 1 and y < H-3: b_ = LIT if lit(t//3, y//4, 13) else DARK
            elif red: b_ = 'red_terracotta' if y % 4 == 0 else RED
            else: b_ = CREAM if y % 4 == 0 else RED if y % 4 == 1 else BROWN
            V[c[0], y, c[1]] = b_

def canal(B, g):
    pick = lambda i: next(b for b in B if b['id'].startswith(i)); S = pick(MALL)['cells']; hot = pick(HOTEL)
    Z = mall(S); signs(Z); drum(S); hyatt(hot)
    others = {c for b in B if b['id'] not in (pick(MALL)['id'], hot['id']) for c in b['cells']}
    for p in [p for p in V if (p[0], p[2]) in others]: del V[p]
    return {'canal': (3520, 1, 792, -62, -18)}
