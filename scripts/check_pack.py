"""データパックをマイクラなしで検査する。使い方: python3 scripts/check_pack.py <commands.json> <blocks.json> <出力PNG>
文法、ブロック名、/fillの上限、forceloadの範囲を確かめ、結果を立体図にする。"""
import glob, json, os, re, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD, BLK = json.load(open(sys.argv[1])), set(json.load(open(sys.argv[2])))
fs = sorted(glob.glob(f'{ROOT}/datapacks/fukuoka_pilot/data/fukuoka/function/pilot/*.mcfunction')); names = {'fukuoka:pilot/'+os.path.basename(f)[:-11] for f in fs}
info = json.load(open(f'{ROOT}/data/pilot_info.json')); X0, Z0, X1, Z1 = info['box']; TOP = info['top']+2
err = []; W, H, Y0 = X1-X0+1, Z1-Z0+1, -4
vol = {y: bytearray(W*H) for y in range(Y0, TOP+1)}; ids = {'air': 0}; tot = scan = 0
for y in vol: vol[y][:] = bytes([ids.setdefault('grass_block' if y == 0 else 'dirt' if y > -4 else 'stone', len(ids)) if y <= 0 else 0])*(W*H)
def syntax(t, node=CMD):
    """リテラルの並びだけを調べる簡易検査。座標は3つ組を1つの引数として読む"""
    if not t: return node.get('executable', False)
    ch = node.get('children', {})
    if t[0] in ch and ch[t[0]]['type'] == 'literal' and syntax(t[1:], ch[t[0]]): return True
    for c in ch.values():
        if c['type'] == 'argument':
            k = {'minecraft:block_pos': 3, 'minecraft:column_pos': 2}.get(c['argument']['type'], 1)
            if len(t) >= k and syntax(t[k:], c): return True
    return False
order = [f for f in fs if re.search(r'/p\d+\.', f)]; cnt = collections.Counter()
for f in fs:
    L = open(f).read().splitlines(); cnt[os.path.basename(f)] = len(L)
    if len(L) > 65536: err.append((f, '長すぎる'))
    for l in L:
        for m in re.findall(r'function (fukuoka:\S+)', l):
            if m not in names: err.append((l, '呼び先がない'))
        t = l.split()
        if t[0] in ('fill', 'forceload', 'schedule', 'stopwatch') and not syntax(t): err.append((l, '文法'))
        if t[0] != 'fill': continue
        a = list(map(int, t[1:7])); x, y, z, x2, y2, z2 = a; n = (x2-x+1)*(y2-y+1)*(z2-z+1)
        if n > 32768 or x2 < x or y2 < y or z2 < z: err.append((l, '上限か順序'))
        if x < X0 or x2 > X1 or z < Z0 or z2 > Z1 or y < -3 or y2 > 319: err.append((l, '範囲外'))
        if 'minecraft:'+t[7] not in BLK: err.append((l, 'ブロック名'))
        if f not in order: continue
        b = bytes([ids.setdefault(t[7], len(ids))]); scan += n
        for yy in range(y, y2+1):
            for zz in range(z, z2+1):
                i = (zz-Z0)*W+x-X0; j = i+x2-x+1
                if 'replace' in t:
                    q = bytes([ids[t[9]]]); r = vol[yy][i:j]; tot += r.count(q); vol[yy][i:j] = r.replace(q, b)
                else: vol[yy][i:j] = b*(j-i); tot += j-i
if len(sys.argv) > 4: json.dump(dict(names={v: k for k, v in ids.items()}, box=[X0, Z0, X1, Z1], vol={y: v.hex() for y, v in vol.items()}), open(sys.argv[4], 'w'))
rem = sum(v.count(ids['purple_concrete']) for v in vol.values())
if rem: err.append(('仮の壁が残っている', rem))
nm = {v: k for k, v in ids.items()}; use = collections.Counter()
for y, v in vol.items():
    if y > 0:
        for k in set(v): use[nm[k]] += v.count(k)
print('エラー', len(err), err[:5]); print('置いたブロック', tot, '調べたブロック', scan, '仮の壁の残り', rem); print({k: v for k, v in use.most_common() if k != 'air'})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iso import render
im = render(vol, W, H, TOP, nm)
im.save(sys.argv[3]); print('図', im.size); sys.exit(bool(err))
