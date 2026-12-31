"""済生会福岡総合病院と、同じ輪郭に入っている西の天神121ビル。輪郭と高さはPLATEAU。曲がったガラスの壁、窓の並び、上の白い帯は写真、屋上のヘリポートは航空写真から。
2棟の境目の場所、121ビルの高さ、裏の面の窓は推定。名前とマークは作らない"""
from fukuoka.landmarks.akarenga_town.build import faces, skin
from fukuoka.landmarks.common import V, col, edge
from fukuoka.streets.common import area
ID = '8c7043c3'
PANEL, LINE, GLASS = 'white_concrete', 'light_gray_concrete', 'light_blue_stained_glass'
PAD = ((2921, 780), (2944, 774), (2948, 794), (2925, 799))
WESTWING = lambda c: c[0] < 2884 or c[0] < 2900 and c[1] > 800
TEAL = ('white_concrete', 'cyan_terracotta', GLASS, 'frame', 6)

def hospital(cells, h, t, rnd):
    west = {c for c in cells if WESTWING(c)}; S = cells-west; low = h-7
    skin(west, low, 13, TEAL, t, rnd)
    for c in west: 
        for y in range(low+2, h+1): V[c[0], y, c[1]] = 'air'
    rim, walk = edge(S), []; ring = edge(S-rim); back = edge(S-rim-ring)
    # 曲がった壁にそって測った長さ。端から順に、隣のマスへたどる
    todo = [min(rim, key=lambda c: c[0]-c[1])]; seen = {todo[0]: 0}
    for c in todo:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (c[0]+a, c[1]+b)
                if n in rim and n not in seen: seen[n] = seen[c]+1; todo.append(n)
    pos = {c: seen.get(c, c[0]+c[1]) for c in rim}; near = {c: min((n for a in (-1, 0, 1) for b in (-1, 0, 1) if (n := (c[0]+a, c[1]+b)) in rim), key=lambda n: abs(n[0]-c[0])+abs(n[1]-c[1])) for c in ring}
    for c in rim:
        p = pos[c] % 9
        for y in range(1, h+2):
            k = (y-9) % 4
            V[c[0], y, c[1]] = ('smooth_stone' if p == 0 else 'air') if y < 5 else 'light_gray_concrete' if y < 9 else 'smooth_quartz' if y > h-6 else LINE if p == 0 and k < 2 else GLASS if k in (2, 3) and p not in (0, 8) else PANEL
    for c in ring:
        p = pos[near[c]]; lit = (p//9*7+p//9) % 5 == 0
        for y in range(1, h):
            k = (y-9) % 4; V[c[0], y, c[1]] = ('light_gray_stained_glass' if p % 3 else 'smooth_stone') if y < 5 else 'smooth_stone' if y == 5 or k == 1 else 'ochre_froglight' if k == 3 and p % 9 == 4 and (p//9*3+y//4*5) % 7 < 2 else 'gray_concrete'
        V[c[0], 0, c[1]] = 'polished_andesite'
    for c in back: col(c, 1, 4, 'white_concrete')
    for c in rim: V[c[0], 0, c[1]] = 'polished_andesite'
    for c in S-rim: V[c[0], h, c[1]] = 'smooth_stone'
    pad = area(PAD) & (S-rim); e = edge(pad); frame = edge(pad-e); cx, cz = sum(c[0] for c in pad)/len(pad), sum(c[1] for c in pad)/len(pad)
    for c in pad:                                                          # ヘリポート。緑の台に、白い枠とH
        a, b = (c[0]+.5-cx)*.97-(c[1]+.5-cz)*.25, (c[0]+.5-cx)*.25+(c[1]+.5-cz)*.97; r = (a*a+b*b)**.5
        H = abs(b) < 4 and 1.6 <= abs(a) < 3 or abs(b) < .8 and abs(a) < 2; col(c, h+1, h+2, 'light_gray_concrete')
        V[c[0], h+3, c[1]] = 'white_concrete' if c in frame or H or 5.6 < r < 6.7 else 'lime_terracotta'
    roof = S-rim-ring-{(x+i, z+j) for x, z in pad for i in (-1, 0, 1) for j in (-1, 0, 1)}
    for x, z in roof:
        if (x//4*5+z//4*3) % 4 == 0 and x % 4 and z % 4: V[x, h+1, z] = 'light_gray_concrete' if x//4 % 3 else 'white_concrete'
