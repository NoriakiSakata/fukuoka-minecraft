"""ブロックの配置(V)から、街に後から追加するデータパックを作る共通部品。地下鉄とランドマークで使う"""
import collections, json, os, re, shutil, zipfile
from fukuoka.paths import D, PACKS
from fukuoka.city import build as C
from fukuoka.city.blocks import fill, merge, to_rows

def write(V, NBT, name, flag, title, describe, extra, done, tall=False, entities={}):
    """name=関数の置き場所 flag=進み具合を覚える名前 extra=追加の関数 tall=同じ形が縦に続くとき、1つの箱にまとめる entities=ブロックのあとに置く額縁など。{場所: コマンドの並び}"""
    C.P = P = f'fukuoka:{name}'; OUT = f'{D}/build/fukuoka_{name}'
    # ---- 160m区画ごとの関数にする
    T = C.T; by = collections.defaultdict(lambda: collections.defaultdict(list)); direct = collections.defaultdict(list)
    for (x, yy, z), b in V.items():
        k = (x//T, z//T)
        if (x, yy, z) in NBT: direct[k].append(f'setblock {x} {yy} {z} {b}{NBT[x, yy, z]} strict')
        else: by[k][yy, b].append((x, z))
    things = collections.defaultdict(set)
    for (x, _, z), cs in entities.items(): direct[x//T, z//T] += cs; things[x//T, z//T].add((x//16, z//16)); by[x//T, z//T]
    order = sorted(by, key=lambda k: (k[0], k[1])); secs = []
    for k in order:
        L = []; R = collections.defaultdict(list)
        for (yy, b), cs in sorted(by[k].items()):
            for r in merge(to_rows(cs)):
                if tall: R[r, b].append(yy)
                else: L += fill(r[0], yy, r[1], r[2], yy, r[3], b)
        for (r, b), ys in R.items():
            y0 = p = ys[0]
            for q in ys[1:]+[None]:
                if q != p+1: L += fill(r[0], y0, r[1], r[2], p, r[3], b); y0 = q
                p = q
        secs.append((L, direct[k], {(x//16, z//16) for g in by[k].values() for x, z in g} | things[k]))
    F = {}; say = C.say; N = len(secs); total = sum(len(a)+len(b) for a, b, _ in secs)
    names = [f't{k:03}/{q}' for k in range(N) for q in ('w', 'p')]
    F['start'] = ['scoreboard objectives add fukuoka dummy', 'execute unless score #city fukuoka matches 1 run return run '+say('先に /function fukuoka:city/start で街を作ってください', 'red'),
        'execute if score #busy fukuoka matches 1 run return run '+say(f'いま作業中です。止まっている場合は /function fukuoka:{name}/resume'),
        'execute unless score #tile fukuoka matches -1 run return run '+say('街がまだ完成していません', 'red'), f'function {P}/go']
    F['resume'] = [f'execute unless score #{flag} fukuoka matches 1 run return run '+say('再開する作業はありません'), f'function {P}/go']
    F['go'] = [f'schedule clear {P}/{q}' for q in names]+['scoreboard players set #busy fukuoka 1', f'scoreboard players set #{flag} fukuoka 1', say(f'{title}を作り始めます(全{N}区画)'), *C.fl('add', secs[0][2]), f'schedule function {P}/t000/w 20t']
    for k, (L, S, need) in enumerate(secs):
        pos = [f'{i*16+8} 0 {j*16+8}' for i, j in sorted(need)]
        F[f't{k:03}/w'] = [q for c in C.batch('l', pos) for q in (f'execute store result score #ok fukuoka run {c}', f'execute unless score #ok fukuoka matches 1 run return run schedule function {P}/t{k:03}/w 5t')]+[f'function {P}/t{k:03}/p']
        nx = secs[k+1][2] if k+1 < N else set()
        F[f't{k:03}/p'] = C.batch('m', [l[5:] for l in L])+S+C.fl('add', nx-need)+C.fl('remove', need-nx)+([f'schedule function {P}/t{k+1:03}/w 2t', 'title @a actionbar '+json.dumps({'text': f'{title}を建設中 {100*(k+1)//N}%'}, ensure_ascii=False)] if k+1 < N else
            ['scoreboard players set #busy fukuoka 0', f'scoreboard players set #{flag} fukuoka 2', say(done, 'green')])
    F |= extra
    F |= C.macros({(m[1], int(m[2])) for v in F.values() for l in v for m in re.finditer(rf'function fukuoka:{name}/([ml])(\d+) \{{', l)}); [F.pop(k) for k in ('chk_g', 'chk_h')]
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    for k, v in F.items():
        f = f'{OUT}/data/fukuoka/function/{name}/{k}.mcfunction'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write('\n'.join(v)+'\n')
    json.dump({'pack': {'description': describe, 'min_format': 129, 'max_format': 129}}, open(f'{OUT}/pack.mcmeta', 'w'), ensure_ascii=False, indent=1)
    zf = f'{PACKS}/fukuoka_{name}.zip'
    with zipfile.ZipFile(zf, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in sorted(os.walk(OUT)):
            for f in sorted(fs): z.write(f'{r}/{f}', os.path.relpath(f'{r}/{f}', OUT))
    return dict(sections=N, commands=total, blocks=len(V), max_chunks=max(len(c) for *_, c in secs), zipKB=os.path.getsize(zf)//1024)
