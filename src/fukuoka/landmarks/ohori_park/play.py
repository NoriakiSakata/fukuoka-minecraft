"""東のくじら公園と、西のどんぐり公園。位置と遊具の種類は写真から。並びと大きさは推定"""
import math
from fukuoka.landmarks.common import V, col, edge, put
from fukuoka.landmarks.ohori_park.parts import disk, floor

def swing(x, z):
    for a in (0, 8):
        for b in (-1, 1): col((x+a, z+b), 1, 2, 'blue_concrete')
        col((x+a, z), 3, 4, 'blue_concrete')
    put(x, 4, z, x+8, 4, z, 'blue_concrete')
    for a in (2, 4, 6): col((x+a, z), 2, 3, 'iron_chain'); V[x+a, 1, z] = 'spruce_slab[type=top]'
def tower(x, z, post, roof, left, right):
    """すべり台つきの櫓。西へまっすぐ、東へ曲がって下りる"""
    for a in (-1, 1):
        for b in (-1, 1): col((x+a, z+b), 1, 6, post)
    put(x-1, 3, z-1, x+1, 3, z+1, 'smooth_stone'); put(x-2, 7, z-2, x+2, 7, z+2, roof); put(x-1, 8, z-1, x+1, 8, z+1, roof)
    for a in (-1, 1): V[x+a, 4, z+1] = 'iron_bars'
    for i in range(3):                        # はしご代わりの段と、すべり台
        V[x, 3-i, z-2-i] = 'spruce_planks'
        for b in (-1, 0, 1): V[x-2-i, 3-i, z+b] = left if b == 0 else 'white_concrete' if i == 0 else left
    for i, (a, b) in enumerate(((2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (3, 2), (2, 2))): put(x+a, 1, z+b, x+a, max(1, 3-i//2), z+b, right)
def whale(x, z, s):
    """半分うまったくじら"""
    for a in range(-4, 5):
        for b in range(-2, 3):
            for y in range(1, 4):
                if (a/4.5)**2+(b/2.6)**2+((y-.5)/2.7)**2 <= 1: V[x+a, y, z+b] = 'white_concrete' if y == 1 and abs(b) == 2 else 'light_blue_concrete'
    for b in (-2, 2): V[x+2*s, 2, z+b] = 'black_concrete' if (x+2*s, 2, z+b) in V else 'light_blue_concrete'
    put(x-5*s, 1, z, x-5*s, 2, z, 'light_blue_concrete'); put(x-6*s, 3, z-1, x-6*s, 3, z+1, 'light_blue_concrete'); V[x-6*s, 2, z] = 'light_blue_concrete'
def kujira(ok):
    """くじら公園。okは使ってよい芝生のマス"""
    G = {c for c in ok if ((c[0]-592)/30)**2+((c[1]-890)/46)**2 <= 1}; floor(G, 0, 'smooth_sandstone'); cx, cz, R = 588, 903, 13
    for x, z in disk(cx, cz, R*1.35) & G:     # 北が高い、青いすり鉢のすべり台。底は砂場、外側は石積み
        r = math.hypot(x-cx, z-cz)/R; H = 4.4*(1-(z-cz)/max(1, math.hypot(x-cx, z-cz)))/2
        if r < .6: V[x, 0, z] = 'sand'; V[x, -1, z] = 'stone'; continue
        y = round(H*(r-.6)/.4 if r <= 1 else H*(1-(r-1)/.35))
        if y > 0: col((x, z), 1, y, 'cobblestone' if r > 1 else 'blue_concrete' if z < cz-3 else 'light_blue_concrete')
        elif r <= 1: V[x, 0, z] = 'light_blue_concrete'
        if .95 < r <= 1.04 and y >= 2: V[x, y+1, z] = 'bamboo_fence'
    T = [(606, 884, 1), (572, 918, -1), (600, 925, 1)]; [whale(*t) for t in T if disk(t[0], t[1], 5) <= G]
    tower(584, 874, 'blue_concrete', 'white_concrete', 'yellow_concrete', 'blue_concrete'); swing(594, 868)
    D = disk(582, 858, 6) & G; floor(D, 0, 'blue_concrete')
    for x, z in edge(disk(582, 858, 2.5)): V[x, 1, z] = 'red_concrete'
    V[580, 1, 858] = 'air'; V[582, 1, 858] = 'red_concrete'
    return G
def donguri(ok):
    """どんぐり公園。木かげの砂地に、どんぐり屋根の赤いすべり台"""
    G = {c for c in ok if ((c[0]-250)/19)**2+((c[1]-1122)/17)**2 <= 1}; floor(G, 0, 'smooth_sandstone'); tower(256, 1118, 'white_concrete', 'brown_terracotta', 'yellow_concrete', 'red_concrete')
    V[256, 9, 1118] = 'brown_terracotta'; swing(243, 1130)
    for x, y in ((238, 1), (239, 2), (240, 2), (241, 1)): put(x, 1, 1116, x, y, 1117, 'green_concrete')      # くぐって遊ぶ、緑の山
    return G
