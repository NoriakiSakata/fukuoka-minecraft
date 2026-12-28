"""建物を /fill の並びにする部品。壁や窓の見た目の型もここにある"""
import collections
LIMIT = 32768                                 # /fill で一度に置ける上限
TMP = 'purple_concrete'                       # 仮の壁。最後には1つも残らない
VACANT = {'bldg_8416ac75-168c-4576-971a-e5e944661be4'}   # ワンビル予定地。試作では空き地

# 見た目の型: 壁, 窓, 屋根, 柱の間隔(0=柱なし), 1階をガラス張りにするか。実在のビルの色ではない
STYLE = {
 'office': [('light_gray_concrete', 'blue_stained_glass', 'smooth_stone', 0, 1), ('white_concrete', 'cyan_stained_glass', 'smooth_stone', 0, 1),
            ('polished_andesite', 'gray_stained_glass', 'light_gray_concrete', 5, 1), ('cyan_terracotta', 'light_blue_stained_glass', 'smooth_stone', 5, 1)],
 'shop':   [('white_concrete', 'light_blue_stained_glass', 'light_gray_concrete', 4, 1), ('smooth_sandstone', 'cyan_stained_glass', 'smooth_stone', 5, 1),
            ('light_gray_terracotta', 'gray_stained_glass', 'smooth_stone', 4, 1), ('polished_diorite', 'blue_stained_glass', 'light_gray_concrete', 6, 1)],
 'home':   [('white_terracotta', 'gray_stained_glass', 'light_gray_concrete', 3, 0), ('bricks', 'light_gray_stained_glass', 'smooth_stone', 3, 0),
            ('terracotta', 'light_blue_stained_glass', 'smooth_stone', 3, 0), ('smooth_sandstone', 'gray_stained_glass', 'light_gray_concrete', 3, 0)],
 'other':  [('stone_bricks', 'gray_stained_glass', 'smooth_stone', 4, 0), ('light_gray_concrete', 'cyan_stained_glass', 'smooth_stone', 4, 0)]}
KIND = {'401': 'office', '421': 'office', '402': 'shop', '403': 'shop', '404': 'shop', '411': 'home', '412': 'home', '413': 'home', '414': 'home', '415': 'home'}

def merge(rows):
    """{z: [(x開始, x終了)]} を縦につないだ長方形 (x0, z0, x1, z1) にする(両端を含む)"""
    out, live = [], {}
    for z in range(min(rows), max(rows)+2):
        cur = set(rows.get(z, ()))
        for k in [k for k in live if k not in cur]: out.append((k[0], live.pop(k), k[1]-1, z-1))
        for k in cur: live.setdefault(k, z)
    return sorted(out, key=lambda r: (r[1], r[0]))
def to_rows(cells):
    rows = collections.defaultdict(list)
    for x, z in sorted(cells, key=lambda c: (c[1], c[0])):
        r = rows[z]
        if r and r[-1][1] == x: r[-1] = (r[-1][0], x+1)
        else: r.append((x, x+1))
    return rows
def runs(cells):
    left, out = set(cells), []
    for dx, dz in ((1, 0), (0, 1)):
        for c in sorted(left, key=lambda c: (c[1], c[0])):
            if c not in left or (c[0]-dx, c[1]-dz) in left: continue
            n = 1
            while (c[0]+dx*n, c[1]+dz*n) in left: n += 1
            if n > 1 or dz:
                seg = [(c[0]+dx*i, c[1]+dz*i) for i in range(n)]; out.append(seg); left -= set(seg)
    return out
def fill(x0, y0, z0, x1, y1, z1, b, tail='strict'):
    """上限を超える箱は高さ方向に切る"""
    a = (x1-x0+1)*(z1-z0+1); step = LIMIT//a
    if step < 1:
        m = (z0+z1)//2; return fill(x0, y0, z0, x1, y1, m, b, tail)+fill(x0, y0, m+1, x1, y1, z1, b, tail)
    return [f'fill {x0} {y} {z0} {x1} {min(y+step-1, y1)} {z1} {b} {tail}' for y in range(y0, y1+1, step)]

def building(b, paved):
    cells, H, fl = b['cells'], b['h'], b['fl']
    st = STYLE[KIND.get(b['u'], 'other')]; wall, glass, roof, pitch, front = st[int(b['id'][5:9], 16) % len(st)]
    per = {c for c in cells if not {(c[0]+1, c[1]), (c[0]-1, c[1]), (c[0], c[1]+1), (c[0], c[1]-1)} <= cells}
    xs, zs = [c[0] for c in cells], [c[1] for c in cells]; bx = (min(xs), min(zs), max(xs), max(zs)); out = []
    ry = H-1 if H >= 6 else H                      # 6m以上は屋根を1段下げ、壁の上端を手すり壁にする
    for r in merge(to_rows(cells)): out += fill(r[0], ry, r[1], r[2], ry, r[3], roof)
    # 舗装した範囲の外では、床下の草が日陰で土に変わるため、先に土台を敷く
    bare = {c for c in cells if not paved(*c)}
    if bare:
        for r in merge(to_rows(bare)): out += fill(r[0], 0, r[1], r[2], 0, r[3], 'smooth_stone')
    for seg in runs(per):
        i = 0
        while i < len(seg):
            if pitch and len(per) > 24: parts = [(i, i, wall), (i+1, min(i+pitch-1, len(seg)-1), TMP)]
            else: parts = [(i, len(seg)-1, TMP)]
            for a, e, m in parts:
                if a <= e: out += fill(*[seg[a][0], 1, seg[a][1], seg[e][0], H, seg[e][1]], m)
                i = e+1 if a <= e else i
    for k in range(fl):
        lo, hi = 1+round(k*H/fl), round((k+1)*H/fl)          # この階の下端と上端
        a, e = (lo, hi-1) if k == 0 and front else (lo+1, max(lo+1, hi-1))
        e = min(e, H-2)
        if a <= e: out += fill(bx[0], a, bx[1], bx[2], e, bx[3], glass, f'replace {TMP} strict')
    return out+fill(bx[0], 1, bx[1], bx[2], H, bx[3], wall, f'replace {TMP} strict')
