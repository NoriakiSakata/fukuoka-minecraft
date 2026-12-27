"""試作範囲のデータパックを作る。使い方: python3 scripts/build_pack.py
先に parse_citygml.py と analyze.py を実行しておく。26.4 / 26.4.1(形式番号129)用。"""
import collections, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import to_mc
from analyze import conv, spans, D, W
ROOT = os.path.dirname(D)
NS, NAME = 'fukuoka', 'pilot'
X0, Z0, X1, Z1 = json.load(open(f'{ROOT}/scripts/areas.json'))['pilot']     # X1, Z1 は含まない
OUT = f'{ROOT}/datapacks/fukuoka_{NAME}'
LIMIT, PER_TICK = 32768, 500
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

def load():
    """範囲にかかる建物を全部、輪郭ごと集める。重なったマスは高い建物のもの"""
    B = []
    for b in json.load(open(f'{D}/bldg.json')):
        la, lo = b['foot'][0][0][0][:2]; x, z = to_mc(la, lo)
        if not (X0-400 < x < X1+400 and Z0-400 < z < Z1+400) or b['id'] in VACANT: continue
        cells = {(i, z) for p in b['foot'] for z, s, e in spans(conv(p)) for i in range(s, e)}
        if not any(X0 <= i < X1 and Z0 <= z < Z1 for i, z in cells): continue
        h = max(3, round(b['z1']-b['z0'])); s = int(b.get('storeysAboveGround') or 0)
        B.append(dict(id=b['id'], u=b.get('usage'), h=h, fl=s if 0 < s < 200 and h/s >= 2.5 else max(1, round(h/3.5)), cells=cells))
    B.sort(key=lambda b: (-b['h'], b['id'])); used = set()
    for b in B: b['cells'] -= used; used |= b['cells']
    return [b for b in B if b['cells']]

def ground():
    g = open(f'{D}/ground.bin', 'rb').read(); c = fill(X0, 0, Z0, X1-1, 0, Z1-1, 'smooth_stone')
    for k, blk in ((1, 'gray_concrete'), (2, 'water'), (3, 'grass_block')):
        cells = [(x, z) for z in range(Z0, Z1) for x in range(X0, X1) if g[z*W+x] == k]
        if cells: c += [l for r in merge(to_rows(cells)) for l in fill(r[0], -2 if k == 2 else 0, r[1], r[2], 0, r[3], blk)]
    return c

def building(b, paved=lambda x, z: X0 <= x < X1 and Z0 <= z < Z1):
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

def main():
    B = load(); allc = [c for b in B for c in b['cells']]
    cx0, cx1 = min(X0, min(c[0] for c in allc))//16, max(X1-1, max(c[0] for c in allc))//16
    cz0, cz1 = min(Z0, min(c[1] for c in allc))//16, max(Z1-1, max(c[1] for c in allc))//16
    x0, z0, x1, z1 = cx0*16, cz0*16, cx1*16+15, cz1*16+15; top = max(b['h'] for b in B); chunks = (cx1-cx0+1)*(cz1-cz0+1)
    w = 256//(cz1-cz0+1)*16                          # forceloadは1回256チャンクまで。縦の帯に分ける
    areas = [f'{i} {z0} {min(i+w-1, x1)} {z1}' for i in range(x0, x1+1, w)]
    add, rem = [f'forceload add {a}' for a in areas], [f'forceload remove {a}' for a in areas]
    g = ground(); body = g+[l for b in B for l in building(b)]
    P = f'{NS}:{NAME}'; F = {}
    say = lambda t, c='yellow': 'tellraw @a '+json.dumps({'text': t, 'color': c}, ensure_ascii=False)
    pts = [(i*16+8, j*16+8) for i in range(cx0, cx1+1) for j in range(cz0, cz1+1)]
    base = [f'execute unless block {x} {y} {z} {b} run return run function {P}/abort' for x, z in pts for y, b in ((-64, 'bedrock'), (-63, 'stone'), (-4, 'stone'), (-1, 'dirt'))]
    wait = lambda w: [f'execute unless loaded {x} 0 {z} run return run function {P}/{w}_retry' for x, z in pts]
    retry = lambda w: ['scoreboard players add #try fukuoka 1', f'execute if score #try fukuoka matches 60.. run return run function {P}/abort', f'schedule function {P}/{w}_wait 20t']
    begin = lambda w, t: ['scoreboard objectives add fukuoka dummy', 'execute if score #busy fukuoka matches 1 run return run '+say('いま作業中です。終わるまで待ってください'),
        'scoreboard players set #busy fukuoka 1', 'scoreboard players set #try fukuoka 0', say(t), *add, f'schedule function {P}/{w}_wait 20t']
    F['start'] = begin('build', f'天神の試作を始めます({chunks}チャンクを読み込み中)')
    F['build_retry'], F['clear_retry'] = retry('build'), retry('clear')
    F['build_wait'] = wait('build')+base+[f'execute unless block {x} {y} {z} {b} run return run function {P}/abort' for x, z in pts for y, b in ((0, 'grass_block'), (1, 'air'))]+[
        f'stopwatch remove {P}', f'stopwatch create {P}', 'scoreboard players set #built fukuoka 1', f'schedule function {P}/p000 1t']
    n = 0
    for i in range(0, len(body), PER_TICK):
        last = i+PER_TICK >= len(body); F[f'p{n:03}'] = body[i:i+PER_TICK]+[f'schedule function {P}/'+('finish' if last else f'p{n+1:03}')+' 1t']; n += 1
    F['finish'] = [f'execute store result score #ms fukuoka run stopwatch query {P} 1000', *rem, 'scoreboard players set #busy fukuoka 0',
        'tellraw @a '+json.dumps([{'text': f'完成しました。{len(body)}コマンド、', 'color': 'green'}, {'score': {'name': '#ms', 'objective': 'fukuoka'}}, {'text': 'ミリ秒'}], ensure_ascii=False)]
    F['abort'] = [*rem, 'scoreboard players set #busy fukuoka 0', say('中止しました。専用のスーパーフラットではないか、すでに建物があります。何も変更していません', 'red')]
    F['clear'] = ['scoreboard objectives add fukuoka dummy', 'execute unless score #built fukuoka matches 1 run return run '+say('このワールドにはまだ試作がありません')]+begin('clear', '試作を消しています')[1:]
    F['clear_wait'] = wait('clear')+base+[l for i in range(x0, x1+1, 32) for l in fill(i, 1, z0, min(i+31, x1), top, z1, 'air')]+fill(x0, -3, z0, x1, -1, z1, 'dirt')+fill(x0, 0, z0, x1, 0, z1, 'grass_block')+[
        *rem, 'scoreboard players set #built fukuoka 0', 'scoreboard players set #busy fukuoka 0', say('更地に戻しました', 'green')]
    F['tp'] = [f'tp @s {(X0+X1)//2} {top+25} {Z1+40} 180 35']
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    d = f'{OUT}/data/{NS}/function/{NAME}'; os.makedirs(d)
    json.dump({'pack': {'description': '福岡市 天神 試作 (非公式 / PLATEAU 福岡市2024年度を加工)', 'min_format': 129, 'max_format': 129}}, open(f'{OUT}/pack.mcmeta', 'w'), ensure_ascii=False, indent=1)
    for k, v in F.items(): open(f'{d}/{k}.mcfunction', 'w').write('\n'.join(v)+'\n')
    info = dict(buildings=len(B), commands=len(body), ground=len(g), parts=n, chunks=chunks, box=[x0, z0, x1, z1], top=top, tallest=[b['id'] for b in B[:3]])
    json.dump(info, open(f'{D}/pilot_info.json', 'w')); print(info)
if __name__ == '__main__': main()
