"""全域のデータパックを、マイクラなしで検査する。
使い方: python3 scripts/check_city.py <commands.json> <blocks.json> <抜き取り用JSONの出力先>
文法、上限、forceloadの範囲を全行で確かめ、data/figures/ に上から見た図と立体図を作る。"""
import collections, glob, json, os, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iso import render, C
from analyze import D, W, H
from build_pack import ROOT
F = f'{D}/build/fukuoka_city/data/fukuoka/function/city'; M, YLO, YHI = 420, -4, 110      # M: 範囲の外へはみ出す建物の余白
IDS = {n: i for i, n in enumerate(['air', 'stone', 'dirt'] + sorted(k for k in C if k not in ('stone', 'dirt')))}; NM = {v: k for k, v in IDS.items()}
VIEWS = {'nakasu': (3060, 420, 3460, 860), 'hakata': (4340, 560, 4740, 1040)}
os.makedirs(f'{ROOT}/data/figures', exist_ok=True)
tiles = lambda: sorted(d for d in os.listdir(F) if re.match(r't\d+$', d))
parts = lambda t: sorted(glob.glob(f'{F}/{t}/p*.mcfunction'))

def expand(f):
    """マクロにまとめた /fill を元の形に戻しながら読む"""
    for l in open(f):
        l = l.rstrip(); m = re.match(r'function fukuoka:city/m(\d+) \{(.*)\}$', l)
        if not m: yield l; continue
        v = re.findall(r'a(\d+):"([^"]*)"', m[2])
        if [int(a) for a, _ in v] != list(range(int(m[1]))): raise ValueError('引数の数が違う: '+l[:80])
        yield l.split(' {')[0]
        for _, x in v: yield 'fill '+x
def static(cmdfile, blkfile):
    """文法・上限・呼び先・読み込み範囲"""
    CMD, BLK = json.load(open(cmdfile)), {k[10:] for k in json.load(open(blkfile))}; err = []; ok = set()
    def syntax(t, node):
        if not t: return node.get('executable', False)
        ch = node.get('children', {})
        if t[0] in ch and ch[t[0]]['type'] == 'literal' and syntax(t[1:], ch[t[0]]): return True
        return any(len(t) >= k and syntax(t[k:], c) for c in ch.values() if c['type'] == 'argument' for k in [{'minecraft:block_pos': 3, 'minecraft:column_pos': 2}.get(c['argument']['type'], 1)])
    names = {os.path.relpath(f, F)[:-11] for f in glob.glob(f'{F}/**/*.mcfunction', recursive=True)}; loaded = set(); peak = lines = 0
    def force(l):
        t = l.split(); a = list(map(int, t[2:6])); s = {(i, j) for i in range(a[0]//16, a[2]//16+1) for j in range(a[1]//16, a[3]//16+1)}
        if len(s) > 256: err.append((l, 'forceload上限'))
        (loaded.update if t[1] == 'add' else loaded.difference_update)(s)
    def scan(f, fills=False):
        nonlocal lines, peak
        for l in expand(f):
            lines += 1
            if l.startswith('fill'):
                t = l.split(); a = list(map(int, t[1:7])); n = (a[3]-a[0]+1)*(a[4]-a[1]+1)*(a[5]-a[2]+1); key = tuple(t[7:])
                if key not in ok:
                    if not syntax(t, CMD) or t[7] not in BLK or (len(t) > 9 and t[9] not in BLK): err.append((l, '文法'))
                    ok.add(key)
                if not 0 < n <= 32768 or a[3] < a[0] or a[4] < a[1] or a[5] < a[2] or a[1] < -3 or a[4] > 319: err.append((l, '上限か順序'))
                if not all((i, j) in loaded for i in range(a[0]//16, a[3]//16+1) for j in range(a[2]//16, a[5]//16+1)): err.append((l, '読み込まれていない'))
            else:
                for m in re.findall(r'function fukuoka:city/([\w/]+)', l)+re.findall(r'schedule clear fukuoka:city/([\w/]+)', l):
                    if m not in names: err.append((l, '呼び先がない'))
                if l.startswith(('forceload', 'schedule', 'stopwatch', 'gamerule', 'title', 'tp')) and l not in ok:
                    if not l.startswith('title') and not syntax(l.split(), CMD) and not l.startswith('tp'): err.append((l, '文法'))
                if fills and l.startswith('forceload'): force(l)
        peak = max(peak, len(loaded))
    scan(f'{F}/start.mcfunction', True)
    for t in tiles():
        for n in ('w', 'abort', 'again'): scan(f'{F}/{t}/{n}.mcfunction')
        for f in parts(t): scan(f, True)
    for n in ('resume', 'finish'): scan(f'{F}/{n}.mcfunction')
    for n in names:                              # まとめ役の関数が想定どおりか
        if m := re.match(r'm(\d+)$', n):
            if open(f'{F}/{n}.mcfunction').read().split('\n')[:-1] != [f'$fill $(a{i})' for i in range(int(m[1]))]: err.append((n, 'マクロ'))
    if loaded: err.append((len(loaded), 'forceloadが残る'))
    return err, lines, peak

def strip(a):
    """x方向の帯ごとに、全コマンドを再現する"""
    X0, X1, k = a; w = X1-X0; Z0, h = -M, H+2*M; vol = {y: bytearray(w*h) for y in range(YLO, YHI+1)}; tot = scan = 0
    for y in range(YLO, 1): vol[y][:] = bytes([IDS['grass_block' if y == 0 else 'dirt' if y > -4 else 'stone']])*(w*h)
    for t in tiles():
        for f in parts(t):
            for l in expand(f):
                if not l.startswith('fill'): continue
                q = l.split(); x, y, z, x2, y2, z2 = map(int, q[1:7])
                if x2 < X0 or x >= X1: continue
                x, x2 = max(x, X0)-X0, min(x2, X1-1)-X0+1; b = bytes([IDS[q[7]]]); s = bytes([IDS[q[9]]]) if q[8] == 'replace' else None; run = b*(x2-x)
                for yy in range(y, y2+1):
                    v = vol[yy]
                    for i in range((z-Z0)*w+x, (z2-Z0)*w+x+1, w):
                        j = i+x2-x
                        if s is None: v[i:j] = run; tot += j-i
                        else:
                            r = v[i:j]; n = r.count(s); scan += j-i
                            if n: v[i:j] = r.replace(s, b); tot += n
    rem = sum(v.count(IDS['purple_concrete']) for v in vol.values()); R = random.Random(k); pts = []
    def pick(n, ys, cond):
        while n:
            y = R.choice(ys); i = R.randrange(w*(M-100), w*(h-M+100))
            if cond(vol[y][i]): pts.append((X0+i % w, y, Z0+i//w, NM[vol[y][i]])); n -= 1
    pick(400, [-4, -3, -1, 0], lambda v: 1); pick(150, [-3, -1], lambda v: v == IDS['water']); pick(700, list(range(1, 45)), lambda v: v); pick(150, list(range(1, 60)), lambda v: not v)
    # 上から見た図:一番上のブロックの色に、高さで明暗と影をつける
    top = bytearray(w*H); hh = bytearray(w*H)
    for y in range(-1, YHI+1):
        v = vol[y][M*w:(M+H)*w]
        for i, c in enumerate(v) if any(v) else ():
            if c: top[i] = c; hh[i] = max(y, 0)
    img = bytearray(w*H*3)
    for i in range(w*H):
        x = i % w; e = hh[i]; sd = max((hh[i-n*w-n]-n*2-e for n in (1, 3, 6, 10, 16, 24) if x >= n and i-n*w-n >= 0), default=0)
        m = .62 if sd > 0 else .9+min(e, 60)/400; img[i*3:i*3+3] = bytes(min(255, int(q*m)) for q in C[NM[top[i]]])
    ims = {}
    for n, (a0, b0, a1, b1) in VIEWS.items():
        if X0 <= a0 and a1 <= X1:
            sub = {y: bytearray(b''.join(vol[y][(z-Z0)*w+a0-X0:(z-Z0)*w+a1-X0] for z in range(b0, b1))) for y in vol}
            render(sub, a1-a0, b1-b0, max(y for y in sub if any(sub[y])), {k: v for k, v in NM.items()}, 2, -1).save(f'{ROOT}/data/figures/city_{n}.png'); ims[n] = 1
    return X0, w, bytes(img), tot, scan, rem, pts, list(ims)

if __name__ == '__main__':
    cuts = [-M, 1010, 2060, 3050, 4050, W+M]
    with ProcessPoolExecutor(6) as ex:
        st = ex.submit(static, sys.argv[1], sys.argv[2]); rs = list(ex.map(strip, [(a, b, i) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))])); err, lines, peak = st.result()
    im = Image.new('RGB', (W+2*M, H))
    for X0, w, b, *_ in rs: im.paste(Image.frombytes('RGB', (w, H), b), (X0+M, 0))
    im.crop((M, 0, M+W, H)).resize((W//2, H//2), Image.LANCZOS).save(f'{ROOT}/data/figures/city_top.png')
    rem = sum(r[5] for r in rs); json.dump([p for r in rs for p in r[6]], open(sys.argv[3], 'w'))
    print('エラー', len(err), err[:5], '/ 行数', lines, '/ 同時に読み込む最大チャンク', peak); print('置くブロック', sum(r[3] for r in rs), '調べるブロック', sum(r[4] for r in rs), '仮の壁の残り', rem, '抜き取り点', sum(len(r[6]) for r in rs), [r[7] for r in rs]); sys.exit(bool(err or rem))
