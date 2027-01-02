"""新天町商店街の形。建物の輪郭と高さはPLATEAU。
uは西の端から東へ、vは北のブロックと真ん中のブロックのあいだの北通りの南の壁から、南へ測った距離(m)"""
import math
DU, DV, O = (.9673, -.2537), (.2537, .9673), (2374.6, 710.8)
NORTH, MID, SOUTH, DOME, EAST = ('9efeddc3', '17e6092a', '46c05066', 'd7cb48b9'), ('432c4f98',), ('14863a0c',), ('f74937ec',), ('53b5f9c3',)
ALL = NORTH+MID+SOUTH+DOME+EAST
KITA, MINAMI = (-7.5, .1), (20.8, 29.3)          # 北通りと南通りの、南北の範囲
WEST, PLAZA = 0, (70.6, 83.8)                    # 通りの西の端と、大屋根の下の広場の東西の範囲
CROSS = (19.2, 22.2)                             # 2本の通りを南北につなぐ抜け道
CENTER = 10.6                                    # 時計塔の真ん中のv
AXIS = math.atan2(DU[1], DU[0])
def uv(c):
    a, b = c[0]+.5-O[0], c[1]+.5-O[1]; return a*DU[0]+b*DU[1], a*DV[0]+b*DV[1]
def at(u, v): return math.floor(O[0]+u*DU[0]+v*DV[0]), math.floor(O[1]+u*DU[1]+v*DV[1])
def cells(u0, v0, u1, v1):
    """範囲の中のマス"""
    P = [at(u, v) for u in (u0, u1) for v in (v0, v1)]; return {(x, z) for x in range(min(p[0] for p in P)-1, max(p[0] for p in P)+2) for z in range(min(p[1] for p in P)-1, max(p[1] for p in P)+2) if u0 <= uv((x, z))[0] < u1 and v0 <= uv((x, z))[1] < v1}
