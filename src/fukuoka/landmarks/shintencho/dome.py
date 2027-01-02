"""広場の大屋根(サンドーム)と、からくり時計の塔。大屋根は長さ約60m、幅約12m、高さ約20m(百科事典。PLATEAUの輪郭と合う)。
時計塔は高さ17m(公式サイト)。形と色は2023年と2024年の写真から。人形、文字、マークは作らず、形だけにする"""
from fukuoka.landmarks.common import NBT, V, col
from fukuoka.landmarks.parco.shops import doll
from fukuoka.landmarks.shintencho.shape import CENTER, PLAZA, at, cells, uv
TOP = 21
def height(u):
    """大屋根の、東西の位置での高さ"""
    w = (u-(PLAZA[0]+PLAZA[1])/2)/((PLAZA[1]-PLAZA[0])/2); return round(TOP-3.4*w*w)
def plaza(opened, L):
    """石だたみ。茶色の中に、黄土色の帯と点字ブロック"""
    for c in opened:
        if L.info[L.R[c]][1] != 'plaza' and not PLAZA[0] <= uv(c)[0] < PLAZA[1]: continue
        u, v = uv(c); V[c[0], 0, c[1]] = 'yellow_terracotta' if abs(u-81) < .5 else 'smooth_sandstone' if round(v) % 9 == 0 or abs(u-77.2) < .5 else 'polished_granite'
        for y in range(1, 15): V[c[0], y, c[1]] = 'air'
def roof(own):
    """丸い屋根。東の半分は、白い板とガラスが細かく並ぶ。上に、太陽の光で電気を作る板(青いカーペットで表す)"""
    S = cells(PLAZA[0], -20, PLAZA[1], 37.4); wall = {c for c in S if uv(c)[0] < PLAZA[0]+1}; h = {c: height(uv(c)[0]) for c in S}
    for c in S:
        u, v = uv(c); x, z = c; y = h[c]; k = round(v)
        for q in range(15, y): V[x, q, z] = 'air'
        V[x, y, z] = 'white_concrete' if 73 < u < 77 or k % 10 == 0 else 'glass' if k % 2 == 0 else 'white_stained_glass'      # 写真では、白い板のあいだから外の光がたっぷり入る
        low = min(h.get((x+a, z+b), y) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for q in range(low+1, y): V[x, q, z] = 'white_concrete'           # 段のすき間をふさぐ
        if 73 < u < 77 and k % 10 not in (0, 1, 9): V[x, y+1, z] = 'blue_carpet'
    for c in S:                                                            # 西の壁の上の、大きな窓。東は建物の壁に付く
        u, v = uv(c); x, z = c
        if (x-1, z) not in S:
            for q in range(13, h[c]): V[x, q, z] = 'light_gray_concrete' if round(v) % 5 == 0 or q == 13 else 'white_stained_glass'
        elif (x+1, z) not in S:
            for q in range(15, h[c]): V[x, q, z] = 'light_gray_concrete' if round(v) % 5 == 0 else 'polished_andesite'
    for i in range(7):                                                     # 銀色の丸い柱
        for u in (PLAZA[0]+1.2, PLAZA[1]-1.2):
            v = -17+9*i
            if abs(v-CENTER) < (12 if u < 75 else 7): continue                     # 時計塔の前には立てない
            x, z = at(u, v); col((x, z), 1, height(u)-1, 'light_gray_concrete')
    for v in (-19.2, 36.6):                                                # 南北の入口の上の梁
        for c in cells(PLAZA[0], v-.6, PLAZA[1], v+.6):
            for q in (11, 12, 13): V[c[0], q, c[1]] = 'white_concrete' if q != 12 else 'light_gray_concrete'
COLORS = (('oxidized_cut_copper', 'white_concrete'), ('terracotta', 'pink_terracotta'), ('yellow_terracotta', 'brown_terracotta'))      # 小さな家の、壁と屋根や窓枠
def face(x, z0, k, y, b): V[x, y, z0+k] = b
def clock(by):
    """時計塔。東を向く。店の入口の上に張り出す"""
    x0, z0 = at(71.2, CENTER); x0 += 1; body = by['432c4f98']['cells']
    plane = lambda k: x0-2 if k < -5 else x0+2 if k > 5 else x0          # 建物が斜めなので、左右は壁にそって前後にずらす
    for k in range(-10, 11):                                               # うしろを壁までうめる
        X = plane(k)
        for y in range(4, 14):
            x = X-1
            while (x, z0+k) not in body and x > X-7: V[x, y, z0+k] = 'white_concrete'; x -= 1
            V[x, y, z0+k] = 'white_concrete'; V[X-1, y, z0+k] = 'white_concrete' if y < 13 else 'bricks'
    for k in [*range(-10, -5), *range(6, 11)]:                            # 両わき: 提灯の列、植えこみ、小さな家
        X = plane(k)
        for y in (4, 5, 6): V[X, y, z0+k] = 'shroomlight' if (k+y) % 2 else 'pearlescent_froglight'
        V[X, 7, z0+k] = 'dark_oak_planks'
        if k % 2 == 0: V[X, 8, z0+k] = 'azalea_leaves[distance=7,persistent=true,waterlogged=false]'
    for i, (k0, (w, t)) in enumerate(((-10, COLORS[0]), (-7, COLORS[1]), (6, COLORS[1]), (9, COLORS[2]))):      # 幅3mの家。段のついた三角屋根
        for d in range(3):
            k = k0+d
            if k > 10: k = 10
            X = plane(k)-1 if abs(k) > 5 else x0-1
            for y in range(8, 12 if d != 1 else 13): V[X, y, z0+k] = w
            V[X, 12 if d != 1 else 13, z0+k] = t
        k = min(k0+1, 10); X = plane(k)-1 if abs(k) > 5 else x0-1; V[X, 10, z0+k] = 'light_blue_stained_glass'; V[X, 9, z0+k] = 'light_blue_stained_glass'
    X = x0
    for k in range(-5, 6):                                                 # 緑の台
        for y in range(4, 7): V[X, y, z0+k] = 'lime_terracotta' if (k*2+y) % 5 else 'lime_concrete'
    for k in (-1, 0, 1): V[X, 4, z0+k] = V[X, 5, z0+k] = 'red_terracotta'
    V[X, 6, z0] = 'brown_terracotta'; V[X, 5, z0-4] = V[X, 5, z0+4] = 'brown_concrete'
    for k in (-5, -4, 4, 5):
        for y in (7, 8): V[X, y, z0+k] = 'lime_terracotta'
    for k in range(-3, 4):                                                 # 赤茶色の石の枠と、白い壁
        for y in range(7, 17): V[X-1, y, z0+k] = 'purple_terracotta' if abs(k) == 3 or y == 16 else 'white_concrete'
        if abs(k) == 3:
            for y in range(7, 16): V[X, y, z0+k] = 'purple_terracotta'
    for k in range(-2, 3): V[X, 7, z0+k] = 'dark_oak_slab[type=top,waterlogged=false]'
    for k, y, n in ((-1, 8, 2), (0, 8, 4), (1, 8, 1)): doll(X, y-1, z0+k, -90, 'vintage', n)      # 鐘つきと子どものかわりの、服を着せた防具立て
    for k in (-1, 0, 1):                                                   # からくりの窓
        for y in (10, 11): V[X-1, y, z0+k] = ('red', 'yellow', 'blue')[(k+y) % 3]+'_stained_glass'; V[X-2, y, z0+k] = 'ochre_froglight'
    for k in (-2, -1, 0, 1, 2): V[X-1, 12, z0+k] = 'dark_oak_planks'
    for k in (-2, 2):                                                      # 12個の鐘
        for y in (8, 9, 10, 11): V[X, y, z0+k] = 'bell[attachment=single_wall,facing=west,powered=false]'
    for k, y in ((-1, 12), (1, 12), (-2, 12), (2, 12)): V[X, y, z0+k] = 'bell[attachment=single_wall,facing=west,powered=false]'
    for k in [*range(-10, -5), *range(6, 11)]:                            # 塔を照らす灯り。植えこみのあいだと、丸い屋根の下
        if k % 2: V[plane(k), 8, z0+k] = 'lantern[hanging=false,waterlogged=false]'
    for k in (-4, 4): V[X, 9, z0+k] = V[X, 12, z0+k] = V[X, 15, z0+k] = 'sea_lantern'
    for a in range(-2, 3):                                                 # 文字盤。幅5m
        for b in range(-2, 3):
            if abs(a)+abs(b) < 4: V[X, 15+b, z0+a] = 'black_concrete' if abs(a) == 2 or abs(b) == 2 else 'polished_granite'
    for a, b in ((0, 0), (0, 1), (-1, 1), (1, -1)): V[X, 15+b, z0+a] = 'raw_gold_block' if (a, b) != (0, 0) else 'gold_block'      # 針
    for k, y in ((-5, 15), (-4, 16), (-3, 17), (-2, 18), (-1, 18), (0, 18), (1, 18), (2, 18), (3, 17), (4, 16), (5, 15)):      # 上の丸い屋根
        V[X, y, z0+k] = V[X+1, y, z0+k] = 'brown_terracotta'
        if abs(k) < 5: V[X-1, y, z0+k] = 'brown_terracotta'
    for k in range(-2, 3): V[X-1, 17, z0+k] = 'purple_terracotta'
