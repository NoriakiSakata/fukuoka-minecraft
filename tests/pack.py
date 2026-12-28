"""あとから重ねるデータパックを、マイクラなしで読んで置いてみる。文法と上限、ブロックの状態、計画と同じかを調べる"""
import glob, json, os, re
from fukuoka.paths import D

def simulate(name, blocks):
    """(計画, 置くブロック, 見つかった誤り, 1ティックの最大コマンド)"""
    F = f'{D}/build/fukuoka_{name}/data/fukuoka/function/{name}'; BLK = json.load(open(blocks))
    E = json.load(open(f'{D}/{name}_expect.json')); V = {tuple(b[:3]): b[3] for b in E['blocks']}; err = []; got = {}; loaded = set(); busy = 0
    for f in [f'{F}/go.mcfunction']+sorted(glob.glob(f'{F}/t*/p.mcfunction')):
        n = 0
        for raw in open(f):
            raw = raw.rstrip(); m = re.match(rf'function fukuoka:{name}/m(\d+) \{{(.*)\}}$', raw)
            for l in (['fill '+v for v in re.findall(r'a\d+:"([^"]*)"', m[2])] if m else [raw]):
                a = l.split(); n += 1
                for q in re.findall(rf'(?:function|schedule clear) fukuoka:{name}/([\w/]+)', l):
                    if not os.path.exists(f'{F}/{q}.mcfunction'): err.append((l[:80], '呼び先'))
                if a[0] == 'forceload':
                    x0, z0, x1, z1 = map(int, a[2:6]); s = {(i, j) for i in range(x0//16, x1//16+1) for j in range(z0//16, z1//16+1)}
                    if len(s) > 256: err.append((l, 'forceload'))
                    (loaded.update if a[1] == 'add' else loaded.difference_update)(s)
                elif a[0] == 'fill':
                    x, y, z, x2, y2, z2 = map(int, a[1:7])
                    if (x2-x+1)*(y2-y+1)*(z2-z+1) > 32768 or a[8:] != ['strict']: err.append((l, '上限か形'))
                    for i in range(x, x2+1):
                        for j in range(z, z2+1):
                            if (i//16, j//16) not in loaded: err.append((l, '未読込'))
                            for q in range(y, y2+1): got[i, q, j] = a[7]
                elif a[0] == 'setblock': got[int(a[1]), int(a[2]), int(a[3])] = a[4].split('{')[0]
        busy = max(busy, n)
    if loaded: err.append(('forceloadが残る', len(loaded)))
    if got != V: err.append(('計画と違う', len(set(got.items()) ^ set(V.items()))))
    for b in set(V.values()):
        n, _, st = b.partition('['); p = BLK.get('minecraft:'+n)
        if p is None: err.append((b, 'ブロック名')); continue
        for kv in filter(None, st.rstrip(']').split(',')):
            k, v = kv.split('=')
            if v not in p.get('properties', {}).get(k, []): err.append((b, '状態'))
    return E, V, err, busy
