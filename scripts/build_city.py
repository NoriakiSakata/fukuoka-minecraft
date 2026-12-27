"""全域のデータパックを作る。使い方: python3 scripts/build_city.py
先に parse_citygml.py を実行しておく。中身は data/build/fukuoka_city、配布用は datapacks/fukuoka_city.zip。"""
import collections, json, os, re, shutil, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import conv, near, spans, D, W, H, T
from build_pack import building, fill, merge, to_rows, VACANT, ROOT
NAME, P = 'city', 'fukuoka:city'
OUT = f'{D}/build/fukuoka_city'
MAXC, MAXB = 800, 2_000_000                  # 1ティックで動かすコマンド数と、触るブロック数の目安
FAR = (-500, -500, W+500, H+500)
LOT, ROAD, WATER, PARK, BRIDGE = range(5)
paved = lambda x, z: 0 <= x < W and 0 <= z < H

def ground_raster():
    g = bytearray(W*H); wet = bytearray(W*H)
    def paint(a, p, v):
        for z, s, e in spans(p): a[z*W+s:z*W+e] = bytes([v])*(e-s)
    for x in json.load(open(f'{D}/luse.json')):
        if x['class'] in ('204', '217'):
            for p in filter(near, x['poly']):
                p = conv(p); paint(g, p, WATER if x['class'] == '204' else PARK)
                if x['class'] == '204': paint(wet, p, 1)
    tran = [(x.get('sectionType'), conv(p)) for x in json.load(open(f'{D}/tran.json')) for p in filter(near, x['poly'])]
    for _, p in tran:
        for z, s, e in spans(p):
            for i in range(z*W+s, z*W+e): g[i] = BRIDGE if wet[i] else ROAD
    nb = 0
    for t, p in tran:                        # 橋の区分の道路で、水面に接するものは下にも水を通す
        if t != '3': continue
        sp = list(spans(p))
        if any(any(wet[max(0, zz*W+s-1):zz*W+min(W, e+1)]) for z, s, e in sp for zz in (z-1, z, z+1) if 0 <= zz < H):
            paint(g, p, BRIDGE); nb += 1
    return g, nb

def load_buildings(g):
    B = []
    for b in json.load(open(f'{D}/bldg.json')):
        if b['id'] in VACANT or not any(map(near, b['foot'])): continue
        sp = [s for p in b['foot'] for s in spans(conv(p), FAR)]
        if not any(0 <= z < H and e > 0 and s < W for z, s, e in sp): continue
        h = max(3, round(b['z1']-b['z0'])); s = int(b.get('storeysAboveGround') or 0)
        B.append(dict(id=b['id'], u=b.get('usage'), h=h, fl=s if 0 < s < 200 and h/s >= 2.5 else max(1, round(h/3.5)), cells={(i, z) for z, s, e in sp for i in range(s, e)}))
    B.sort(key=lambda b: (-b['h'], b['id'])); used = set()
    for b in B:
        b['cells'] -= used; used |= b['cells']
        for x, z in b['cells']:              # 建物の下は、水や草でなく土台にする
            if paved(x, z) and g[z*W+x] != ROAD: g[z*W+x] = LOT
    return [b for b in B if b['cells']]

def tile_ground(a):
    tx, tz, rows = a; x0, z0 = tx*T, tz*T; x1, z1 = min(x0+T, W), min(z0+T, H)
    c = fill(x0, 0, z0, x1-1, 0, z1-1, 'smooth_stone')
    sel = lambda ks: [(x0+i, z0+j) for j, r in enumerate(rows) for i, v in enumerate(r) if v in ks]
    def lay(ks, y0, y1, blk):
        cs = sel(ks); return [l for r in merge(to_rows(cs)) for l in fill(r[0], y0, r[1], r[2], y1, r[3], blk)] if cs else []
    return c+lay((ROAD, BRIDGE), 0, 0, 'gray_concrete')+lay((PARK,), 0, 0, 'grass_block')+lay((WATER, BRIDGE), -3, -1, 'water')+lay((WATER,), 0, 0, 'air')
def one(b): return building(b, paved)
def box(l): return list(map(int, l.split()[1:7]))
def chunks_of(L):
    s = set()
    for l in L:
        a = box(l); s |= {(i, j) for i in range(a[0]//16, a[3]//16+1) for j in range(a[2]//16, a[5]//16+1)}
    return s
def fl(verb, cs):
    """チャンクの集まりを、1回256チャンク以内のforceloadにする"""
    out = []
    for x0, z0, x1, z1 in (merge(to_rows(cs)) if cs else []):
        n = max(1, 256//(z1-z0+1))
        out += [f'forceload {verb} {i*16} {z0*16} {min(i+n-1, x1)*16+15} {z1*16+15}' for i in range(x0, x1+1, n)]
    return out
say = lambda t, c='yellow': 'tellraw @a '+json.dumps({'text': t, 'color': c}, ensure_ascii=False)

BATCH = 50
def batch(kind, args):
    """同じ形のコマンドを50個ずつ、1つのマクロ呼び出しにまとめる。
    普通に書くと1コマンドが約2KBのメモリを使い続ける。引数の文字列なら10分の1ほどで済む"""
    out = []
    for i in range(0, len(args), BATCH):
        c = args[i:i+BATCH]; out.append(f'function {P}/{kind}{len(c)} {{'+','.join(f'a{n}:"{v}"' for n, v in enumerate(c))+'}')
    return out
def macros(sizes):
    """まとめ役の関数。m=ブロックを置く l=チャンクが読み込まれたか g=専用の地層か(手つかず) h=地層だけ"""
    F = {}
    for kind, n in sizes:
        F[f'{kind}{n}'] = {'m': [f'$fill $(a{i})' for i in range(n)], 'l': [f'$execute unless loaded $(a{i}) run return 0' for i in range(n)]+['return 1']}.get(kind) or \
            [f'$execute positioned $(a{i}) unless function {P}/chk_{kind} run return 0' for i in range(n)]+['return 1']
    deep = [f'execute unless block ~ {y} ~ {b} run return 0' for y, b in ((-64, 'bedrock'), (-63, 'stone'), (-4, 'stone'))]
    F['chk_h'] = deep+['return 1']
    F['chk_g'] = deep+['execute if score #resume fukuoka matches 1 run return 1']+[f'execute unless block ~ {y} ~ {b} run return 0' for y, b in ((-1, 'dirt'), (0, 'grass_block'), (1, 'air'))]+['return 1']
    return F

def main():
    g, nb = ground_raster(); B = load_buildings(g); open(f'{D}/ground_city.bin', 'wb').write(g)
    order = [(tx, tz) for tx in range(-(-W//T)) for tz in (range(H//T) if tx % 2 == 0 else reversed(range(H//T)))]
    tiles = {t: [] for t in order}
    with ProcessPoolExecutor(6) as ex:
        gr = dict(zip(order, ex.map(tile_ground, [(tx, tz, [bytes(g[z*W+tx*T:z*W+min(W, tx*T+T)]) for z in range(tz*T, tz*T+T)]) for tx, tz in order], chunksize=8)))
        for b, L in zip(B, ex.map(one, B, chunksize=60)):
            n = len(b['cells']); cx, cz = sum(c[0] for c in b['cells'])/n, sum(c[1] for c in b['cells'])/n
            tiles[min(max(int(cx//T), 0), order[-1][0]), min(max(int(cz//T), 0), H//T-1)].append(L)
    body = [gr[t]+[l for L in tiles[t] for l in L] for t in order]; need = [chunks_of(L) for L in body]; N = len(order)
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    base = f'{OUT}/data/fukuoka/function/{NAME}'; F = {}; touched = set(); loaded = need[0] | need[1]; peak = 0; total = sum(map(len, body))
    F['start'] = ['scoreboard objectives add fukuoka dummy', 'execute if score #busy fukuoka matches 1 run return run '+say('いま作業中です。止まっている場合は /function fukuoka:city/resume'),
        'execute if score #built fukuoka matches 1 run return run '+say('先に /function fukuoka:pilot/clear で試作を消してください', 'red'),
        'execute if score #city fukuoka matches 1 run return run '+say('このワールドには、もう街があります', 'red'),
        'scoreboard players set #busy fukuoka 1', 'scoreboard players set #resume fukuoka 0', 'scoreboard players set #tile fukuoka 0', say(f'福岡の街を作り始めます(全{N}区画)'),
        f'stopwatch remove {P}', f'stopwatch create {P}', *fl('add', loaded), f'schedule function {P}/t000/w 20t']
    F['resume'] = ['execute unless score #busy fukuoka matches 1 run return run '+say('再開する作業はありません')]
    done = 0
    for k, L in enumerate(body):
        t = f't{k:03}'; w = []; pos = lambda cs: [f'{i*16+8} 0 {j*16+8}' for i, j in sorted(cs)]
        ask = lambda kind, cs, then: [q for c in batch(kind, pos(cs)) for q in (f'execute store result score #ok fukuoka run {c}', f'execute unless score #ok fukuoka matches 1 run return run {then}')]
        w = ask('l', need[k], f'schedule function {P}/{t}/w 5t')+ask('g', need[k]-touched, f'function {P}/{t}/abort')+ask('h', need[k] & touched, f'function {P}/{t}/abort')
        touched |= need[k]
        F[f'{t}/w'] = w+[f'scoreboard players set #tile fukuoka {k}', f'function {P}/{t}/p00']
        parts, cur, blk = [], [], 0
        for l in L:
            a = box(l); v = (a[3]-a[0]+1)*(a[4]-a[1]+1)*(a[5]-a[2]+1)
            if cur and (len(cur) >= MAXC or blk+v > MAXB): parts.append(cur); cur, blk = [], 0
            cur.append(l); blk += v
        parts.append(cur); done += len(L)
        for n, c in enumerate(parts):
            c = batch('m', [l[5:] for l in c])
            if n+1 < len(parts): c = c+[f'schedule function {P}/{t}/p{n+1:02} 1t']
            elif k+1 < N:
                keep = need[k+1] | (need[k+2] if k+2 < N else set())
                c = c+fl('add', keep-loaded)+fl('remove', loaded-keep)+['scoreboard players set #resume fukuoka 0', f'schedule function {P}/t{k+1:03}/w 1t',
                    'title @a actionbar '+json.dumps({'text': f'福岡を建設中 {100*done//total}% ({k+1}/{N}区画)'}, ensure_ascii=False)]
                peak = max(peak, len(keep | loaded)); after = keep
            else: c = c+fl('remove', loaded)+[f'schedule function {P}/finish 1t']; after = set()
            F[f'{t}/p{n:02}'] = c
        two = need[k] | (need[k+1] if k+1 < N else set())
        if k == 0: F[f'{t}/p00'] = ['gamerule spawn_monsters false', 'scoreboard players set #city fukuoka 1']+F[f'{t}/p00']
        F[f'{t}/abort'] = fl('remove', two)+['scoreboard players set #busy fukuoka 0', say('中止しました。専用のスーパーフラットではありません。何も変更していません' if k == 0 else f'区画{k}で中止しました。地面が想定と違います。新しいワールドでやり直してください', 'red')]
        stale = [f'{t}/w']+[f'{t}/p{n:02}' for n in range(1, len(parts))]+([f't{k+1:03}/w'] if k+1 < N else ['finish'])
        # 動いている途中で再開を押しても二重に走らないよう、予約を消してから始める
        F[f'{t}/again'] = [f'schedule clear {P}/{q}' for q in stale]+['scoreboard players set #resume fukuoka 1', *fl('add', two), f'schedule function {P}/{t}/w 20t', say(f'区画{k}から再開します')]
        F['resume'].append(f'execute if score #tile fukuoka matches {k} run return run function {P}/{t}/again'); loaded = after
    F['finish'] = [f'execute store result score #sec fukuoka run stopwatch query {P} 1', 'scoreboard players set #busy fukuoka 0', 'scoreboard players set #tile fukuoka -1',
        'tellraw @a '+json.dumps([{'text': f'街が完成しました。{total}コマンド、', 'color': 'green'}, {'score': {'name': '#sec', 'objective': 'fukuoka'}}, {'text': '秒'}], ensure_ascii=False)]
    for n, (x, y, z, r, p) in dict(tenjin=(2584, 112, 850, 180, 35), hakata=(4340, 100, 760, -90, 30), nakasu=(3420, 110, 900, 180, 40), ohori=(440, 110, 1640, 180, 35), all=(2440, 300, 1900, 180, 35)).items(): F[f'view/{n}'] = [f'tp @s {x} {y} {z} {r} {p}']
    used = {(m[1], int(m[2])) for v in F.values() for l in v for m in re.finditer(r'function fukuoka:city/([mlgh])(\d+) \{', l)}
    F |= macros(used)
    for k, v in F.items():
        f = f'{base}/{k}.mcfunction'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write('\n'.join(v)+'\n')
    json.dump({'pack': {'description': '福岡市 博多〜大濠公園 (非公式 / PLATEAU 福岡市2024年度を加工)', 'min_format': 129, 'max_format': 129}}, open(f'{OUT}/pack.mcmeta', 'w'), ensure_ascii=False, indent=1)
    os.makedirs(f'{ROOT}/datapacks', exist_ok=True); zf = f'{ROOT}/datapacks/fukuoka_city.zip'
    with zipfile.ZipFile(zf, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in sorted(os.walk(OUT)):
            for f in sorted(fs): z.write(f'{r}/{f}', os.path.relpath(f'{r}/{f}', OUT))
    c = collections.Counter(g)
    info = dict(buildings=len(B), commands=total, ground=sum(map(len, gr.values())), ticks=sum('/p' in k for k in F), files=len(F), lines=sum(map(len, F.values())), peak_chunks=peak, max_need=max(map(len, need)), bridges=nb, top=B[0]['h'],
        m2={n: c[i] for i, n in enumerate(('敷地', '道路', '水面', '公園', '橋'))}, zipMB=round(os.path.getsize(zf)/1e6, 1), rawMB=round(sum(os.path.getsize(f'{r}/{f}') for r, _, fs in os.walk(OUT) for f in fs)/1e6, 1))
    json.dump(info, open(f'{D}/city_info.json', 'w'), ensure_ascii=False); print(json.dumps(info, ensure_ascii=False))
if __name__ == '__main__': main()
