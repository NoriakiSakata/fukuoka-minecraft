"""KITTE博多。外側と、ガラスごしに見える手前の部屋だけを作る。
輪郭と屋根の高さはPLATEAU、壁の割り付けは昼と夜の写真を見て決めた。窓と柱の細かい間隔、階の高さ(5m)、見える部屋の中は推定。店の名前、ロゴ、広告は作らない。
s=北西の角からの長さ、d=ガラス面からの深さ で考える。北の面は駅前の広場、西の面は通りに向く。"""
import json
from fukuoka.landmarks.common import NB4, V, edge, sign
from fukuoka.paths import D
STATUS = [dict(name='KITTE博多', level='photo', ids=('96db5ba4',))]      # 作り込みの地図(render/progress.py)の記録
ID, STATION = 'bldg_96db5ba4', 'bldg_46d02246'
LOW, TOP, CROWN = 13, 53, 57                   # 上の軒の高さ、屋根、角のガラスの上端
PITCH, ROOM, BACK = 5, 7, 3                    # 階の高さ、見える部屋の奥行き、低い階が引っ込む深さ
LAMP = 'ochre_froglight'

def zone(f, s, y):
    """中の見える透明なガラスか、白い縦の線の入った面か"""
    if f == 'n' and s < 16 or f == 'w' and s < 10 or y < LOW+PITCH: return 'clear'             # 角の塔と、軒のすぐ上の階
    if f == 'n' and (y >= TOP-3*PITCH or 62 <= s < 75 and y < TOP-4*PITCH): return 'clear'     # 上の3つの階と、縦に並ぶ窓
    return 'fin'
def kitte(B, g):
    b = next(b for b in B if b['id'].startswith(ID)); full = b['cells']; S = {c for c in full if c[1] >= 843}
    other = {c for q in B if q is not b for c in q['cells']}; n0, w0 = {}, {}
    for x, z in S: n0[x] = min(z, n0.get(x, 9999)); w0[z] = min(x, w0.get(z, 9999))
    x0, x1, z1 = min(n0), max(n0), max(w0); rim = edge(S)
    for x in range(x0, x0+6): n0[x] = min(n0[q] for q in range(x, x0+7))      # 壁がわずかに斜めなので、角の段を1つの面にそろえる
    for z in range(z1-6, z1+1): w0[z] = min(w0[q] for q in range(z1-12, z+1))
    def place(c):
        """(面, 角からの長さ, 深さ)"""
        n, w = c[1]-n0[c[0]], c[0]-w0[c[1]]; return ('n', c[0]-x0, n) if n <= w else ('w', c[1]-843, w)
    # --- 街の箱を片付けて、屋根を実際の高さにする
    for x, z in full:
        for y in range(TOP+1, b['h']+1): V[x, y, z] = 'air'
        if (x, z) not in S:
            for y in range(1, TOP+1): V[x, y, z] = 'air'
        else: V[x, TOP, z] = 'light_gray_concrete' if x % 12 == 0 or z % 12 == 0 else 'smooth_stone'
    for x, z in S:
        f, s, d = place((x, z)); core = x > 4486 and f == 'n'
        # --- 北と西のガラス面と、その奥の部屋
        if d <= ROOM and x < x1-1 and z < z1-1 and not (f == 'n' and x > 4486):
            for y in range(LOW, TOP):
                k = (y-LOW) % PITCH; q = zone(f, s, y); by_fin = any(zone(f, s+a, y) != q for a in (-1, 1))
                if s in ((16,) if f == 'n' else (10,)) and d <= 1: v = 'white_concrete'                        # 塔と面を分ける白い柱
                elif d == 0: v = ('smooth_quartz' if q == 'clear' else 'white_stained_glass') if k == 0 else 'white_stained_glass' if q == 'fin' and s % 2 == 0 else 'light_blue_stained_glass' if q == 'fin' or s % 4 else 'light_gray_stained_glass'
                elif q == 'fin': v = 'light_gray_concrete' if k == 0 or s % 2 else 'white_concrete' if d == 1 or by_fin else 'air'
                elif d == ROOM: v = 'white_terracotta' if (s//6+y//PITCH) % 3 else 'birch_planks'
                elif k == 0: v = LAMP if s % 3 == 1 and d % 2 == 0 else 'smooth_quartz'
                elif by_fin and d > 1: v = 'white_concrete'
                else: v = 'air'
                V[x, y, z] = v
            # --- 軒の下。1階と2階は3m引っ込み、柱が並ぶ
            for y in range(1, LOW):
                if d < BACK: v = 'light_gray_concrete' if d == 1 and s % 9 == 4 else 'air'
                elif d == BACK: v = 'gray_concrete' if y in (5, 6, 7) else 'polished_deepslate' if s % 6 == 0 else 'light_gray_stained_glass'
                elif d == ROOM: v = 'birch_planks' if (s//8) % 3 == 0 else 'white_terracotta'
                elif y == 7: v = 'smooth_quartz'
                elif y == 6: v = LAMP if s % 4 == 2 and d in (4, 6) else 'white_concrete'
                elif y == LOW-1: v = LAMP if s % 4 == 0 and d in (4, 6) else 'white_concrete'
                else: v = 'air'
                V[x, y, z] = v
        # --- 東の面は灰色の市松、北の東の端は白い壁、南の面は白い縦の線
        elif (x, z) in rim:
            for y in range(1, TOP+1):
                if core: v = 'white_concrete' if y > 5 else 'light_gray_concrete'
                elif (x+1, z) not in S: v = 'light_gray_concrete' if y % 6 == 0 else 'smooth_stone' if (z//3+y//6) % 2 else 'andesite'
                else: v = 'light_gray_concrete' if y <= 5 and x % 8 == 0 or (y-LOW) % PITCH == 0 else 'gray_concrete' if y <= 5 else 'white_concrete' if x % 2 else 'light_blue_stained_glass'
                V[x, y, z] = v
        if d == 0 or (x, z) in rim: V[x, TOP, z] = V[x, TOP+1, z] = 'white_concrete'
        if d == 0 and s % 5 == 2:                # 夜に面がほんのり光るように、外側に見えない明かりを置く
            for y in range(LOW+PITCH+2, TOP, PITCH):
                if zone(f, s, y) == 'fin' and (f == 'n' and x < 4486 or f == 'w' and z < z1-2): V.setdefault((x, y, z-1) if f == 'n' else (x-1, y, z), 'light[level=13]')
    # --- 屋根の上。角のガラスの立ち上がり、東の白い塔屋、機械の箱
    for x, z in S:
        f, s, d = place((x, z))
        if d == 0 and (f == 'n' and x <= 4429 or f == 'w' and z <= 864):
            for y in range(TOP+1, CROWN+1): V[x, y, z] = 'white_concrete' if s % 8 == 0 or y == CROWN else 'light_blue_stained_glass'
    for a, c, e, h, q in ((4468, 849, 4489, 859, 'white_concrete'), (4407, 881, 4418, 892, 'light_gray_concrete')):
        for x in range(a, e+1):
            for z in range(c, h+1):
                if (x, z) in S:
                    for y in range(TOP+1, CROWN+1): V[x, y, z] = q if y == CROWN or x in (a, e) or z in (c, h) else 'air'
    # --- 2枚の軒。下は細い板と緑と手すり、上は白いふち。どちらも下に灯りが並ぶ
    out = {(x-a, z-c) for x, z in S for a in range(3) for c in range(3) if z-n0[x] <= 1 or x-w0[z] <= 1}-other
    for c in out | {c for c in S if place(c)[2] < BACK}:
        x, z = c
        if x > 4478 or z > 889: continue
        far = c not in S and any((x+a, z+e) not in S and (x+a, z+e) not in out for a, e in NB4 if a < 0 or e < 0)
        for y, v in ((6, LAMP if far and (x+z) % 3 == 0 else 'light_gray_concrete' if (x+z) % 2 else 'gray_concrete'), (7, 'moss_block' if far else 'light_gray_concrete'),
                     (LOW-1, LAMP if not far and x % 6 == 0 and z % 3 == 0 else 'light_gray_concrete')):
            if V.get((x, y, z), 'air') == 'air': V[x, y, z] = v
        if c not in S: V[x, LOW, z] = 'white_concrete' if far else 'light_gray_concrete'
        if far: V[x, 8, z] = 'glass'
    # --- 駅の2階デッキからの入口と、小さな部屋
    jr = next(q for q in B if q['id'].startswith(STATION))['cells']; c0 = min(x for x, z in jr if z == 836)-4; z0 = n0[c0]
    for a in range(-5, 6):
        for k in range(10):
            x, z = c0+a, z0+k; door = k == 0 and abs(a) <= 1; solid = abs(a) == 5 or k == 9
            V[x, 8, z] = V[x, 9, z] = 'smooth_quartz'; V[x, LOW, z] = 'sea_lantern' if a % 3 == 0 and k % 3 == 1 else 'white_concrete'
            for y in range(10, LOW): V[x, y, z] = 'smooth_quartz' if solid else 'light_gray_stained_glass' if k == 0 and not door else 'air'
    sign(c0, 12, z0+8, 'oak_wall_sign[facing=north]', ['', 'ここから先は', 'ありません', ''])
    for p in json.load(open(f'{D}/subway_expect.json'))['blocks']: V.pop(tuple(p[:3]), None)       # 地下鉄の入口にゆずる
    for p in [p for p in V if (p[0], p[2]) in other]: del V[p]
    print('KITTE博多', len(S), '軒', len(out))
    return dict(kitte=(c0, 10, z0+4, 180, 0), kitte_corner=(4372, 1, 826, -52, -28))
