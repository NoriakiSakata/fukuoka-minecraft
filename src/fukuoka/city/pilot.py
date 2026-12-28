"""試作範囲のデータパックを作る。使い方: python3 main.py build pilot
先に source/citygml.py と source/analyze.py を実行しておく。26.4 / 26.4.1(形式番号129)用。"""
import json, os, shutil
from fukuoka.paths import ASSETS, D, PACKS
from fukuoka.city.blocks import VACANT, building, fill, merge, to_rows
from fukuoka.source.geo import to_mc
from fukuoka.source.analyze import conv, spans, W
NS, NAME = 'fukuoka', 'pilot'
X0, Z0, X1, Z1 = json.load(open(f'{ASSETS}/areas.json'))['pilot']     # X1, Z1 は含まない
OUT = f'{PACKS}/fukuoka_{NAME}'
PER_TICK = 500
paved = lambda x, z: X0 <= x < X1 and Z0 <= z < Z1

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

def main():
    B = load(); allc = [c for b in B for c in b['cells']]
    cx0, cx1 = min(X0, min(c[0] for c in allc))//16, max(X1-1, max(c[0] for c in allc))//16
    cz0, cz1 = min(Z0, min(c[1] for c in allc))//16, max(Z1-1, max(c[1] for c in allc))//16
    x0, z0, x1, z1 = cx0*16, cz0*16, cx1*16+15, cz1*16+15; top = max(b['h'] for b in B); chunks = (cx1-cx0+1)*(cz1-cz0+1)
    w = 256//(cz1-cz0+1)*16                          # forceloadは1回256チャンクまで。縦の帯に分ける
    areas = [f'{i} {z0} {min(i+w-1, x1)} {z1}' for i in range(x0, x1+1, w)]
    add, rem = [f'forceload add {a}' for a in areas], [f'forceload remove {a}' for a in areas]
    g = ground(); body = g+[l for b in B for l in building(b, paved)]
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
