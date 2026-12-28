"""案内板の地図を、ワールドの今のブロックから描き直す。使い方:
  python3 scripts/update_map.py <ワールドのフォルダ>
先にワールドを保存して閉じておく。書き換えるのは案内板の地図の絵だけで、街のブロックは読むだけ。
色と明るさの決め方は、ゲームの地図(縮尺1、1ドット=2×2ブロック)と同じ。元の地図は <ワールド>/board_backup に残す。"""
import gzip, json, os, re, struct, sys, time, zipfile, zlib
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from build_board import COLS, OX, OZ, ROOT, ROWS, SIGN, write_maps
from pack_world import R
W, H = 4880, 1760; PX, PZ = W//2, H//2; WATER = 12; AIR = (0, False)
WET = {'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column'}
COLOR = {n: int(c) for c, v in json.load(open(f'{ROOT}/scripts/map_colors.json')).items() for n in v.split()}

def look(p):
    """ブロック1種類の (地図の色, 水や溶岩か)"""
    if isinstance(p, dict):
        n = next(p[k][1] for k in ('id', 'Name', '') if k in p and p[k][0] == 8).decode(); q = next((p[k][1] for k in ('properties', 'Properties') if k in p), {})
        q = {k: v[1].decode() for k, v in q.items()}
        if '[' in n: n, t = n[:-1].split('['); q.update(x.split('=') for x in t.split(','))
    else:
        n, _, t = p.decode().partition('['); q = dict(x.split('=') for x in t[:-1].split(',')) if t else {}
    n = n.split(':')[-1]
    if n in WET: return WATER, True
    if q.get('waterlogged') == 'true' and not (q.get('type') in ('top', 'double') or q.get('half') == 'top' and n.endswith('_stairs')): return WATER, True
    c = next((COLOR[f'{n}[{k}={v}]'] for k, v in q.items() if f'{n}[{k}={v}]' in COLOR), COLOR.get(n))
    if c is None: raise SystemExit(f'色の分からないブロックがあります: {n}(26.4.1より新しいバージョンのワールドかもしれません)')
    return c, n == 'lava'

def chunk(b):
    """1チャンクの8×8ドット分の (色, 高さの平均×4, 水の深さ) を返す"""
    r = R(b); r.u('b'); r.s(); d = r.v(10); low = d['yPos'][1]*16; sec = {}
    for s in d['sections'][1][1]:
        bs = s.get('block_states')
        if bs: pal = [look(p) for p in bs[1]['palette'][1][1]]; n = max(4, (len(pal)-1).bit_length()); sec[s['Y'][1]] = (pal, bs[1].get('data', (0, None))[1], 64//n, n, (1 << n)-1)
    def at(x, y, z):
        s = sec.get(y >> 4)
        if not s: return AIR
        pal, data, per, n, m = s
        if not data: return pal[0]
        i = (y & 15) << 8 | z << 4 | x; return pal[data[i//per] >> i % per*n & m]
    hm = d['Heightmaps'][1].get('WORLD_SURFACE')
    if not hm: return None
    hm = hm[1]; bits = 9; out = []
    for pz in range(8):
        for px in range(8):
            tall = deep = 0; seen = {}
            for x in (px*2, px*2+1):
                for z in (pz*2, pz*2+1):
                    i = z*16+x; y = low+(hm[i//7] >> i % 7*bits & 511)
                    if y <= low: c = 11
                    else:
                        while True:
                            y -= 1; c, wet = at(x, y, z)
                            if c or y <= low: break
                        if wet and y > low:
                            k = y-1
                            while True:
                                f = at(x, k, z)[1]; k -= 1; deep += 1
                                if k <= low or not f: break
                    tall += y; seen[c] = seen.get(c, 0)+1
            out.append((max(seen, key=seen.get), tall, deep//4))
    return out

def region(a):
    w, rx, rz = a; p = f'{w}/dimensions/minecraft/overworld/region/r.{rx}.{rz}.mca'; res = []
    if not os.path.exists(p): return res
    b = open(p, 'rb').read()
    for i in range(1024 if b else 0):
        cx, cz = rx*32+i % 32, rz*32+i//32; o = int.from_bytes(b[i*4:i*4+3], 'big')*4096
        if not o or not (0 <= cx < W//16 and -1 <= cz < H//16): continue
        l, t = struct.unpack_from('>IB', b, o)
        if t not in (1, 2, 3): raise SystemExit(f'読めない形式のチャンクです: {cx} {cz} 形式{t}')
        v = b[o+5:o+4+l]; v = chunk(zlib.decompress(v) if t == 2 else gzip.decompress(v) if t == 1 else v)
        if v: res.append((cx, cz, v))
    return res

def draw(world):
    """街を真上から見た地図を描き、看板と駅名を重ねた絵と、読めなかったドットの数を返す"""
    G = [[None]*PX for _ in range(PZ+8)]      # 北に1チャンク余分に読み、いちばん上の列の明るさにも使う
    with ProcessPoolExecutor(min(4, os.cpu_count())) as ex:
        for res in ex.map(region, [(world, x, z) for x in range(10) for z in range(-1, 4)]):
            for cx, cz, v in res:
                for i, c in enumerate(v): G[cz*8+8+i//8][cx*8+i % 8] = c
    im = Image.open(f'{ROOT}/images/board_labels.png'); assert im.mode == 'P' and im.size == (COLS*128, ROWS*128)
    b = bytearray(im.tobytes()); paper = b[(SIGN*128+4)*COLS*128+4]; x0, z0, miss = -OX//2, -OZ//2+SIGN*128, 0
    for z in range(PZ):
        for x in range(PX):
            i = (z0+z)*COLS*128+x0+x
            if b[i]: continue                 # 駅名など
            g = G[z+8][x]
            if not g or not g[0]: b[i] = paper; miss += 1; continue
            c, h, deep = g; odd = x+x0+z+z0 & 1; up = G[z+7][x]
            if c == WATER: v = deep*.1+odd*.2; s = 2 if v < .5 else 0 if v > .9 else 1
            else: v = (h-(up[1] if up else 0))/4*4/6+(odd-.5)*.4; s = 2 if v > .6 else 0 if v < -.6 else 1
            b[i] = c*4+s
    out = Image.frombytes('P', im.size, bytes(b)); out.putpalette(im.getpalette()); return out, miss

def closed(world):
    """ゲームがワールドを開いていないか"""
    try:
        with open(f'{world}/session.lock', 'r+b') as f:
            if os.name == 'nt': import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else: import fcntl; fcntl.lockf(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except FileNotFoundError: return True
    except OSError: return False

def main(world):
    d = f'{world}/data/minecraft/maps'; im = Image.open(f'{ROOT}/images/board_labels.png')
    def colors(n): r = R(gzip.open(f'{d}/{n}.dat').read()); r.u('b'); r.s(); return bytes(v & 255 for v in r.v(10)['data'][1]['colors'][1])
    try: same = all(colors(i) == im.crop((i % COLS*128, i//COLS*128, i % COLS*128+128, i//COLS*128+128)).tobytes() for i in range(0, COLS*SIGN, 7)) and os.path.exists(f'{d}/{COLS*ROWS-1}.dat')
    except FileNotFoundError: same = False
    if not same: raise SystemExit('このワールドには案内板が見つかりません。案内板のある配布マップのフォルダを指定してください')
    if not closed(world): raise SystemExit('ワールドが開いています。「保存してタイトルへ戻る」で閉じてから、もう一度実行してください')
    t = time.time(); new, miss = draw(world); bk = f'{world}/board_backup'; os.makedirs(bk, exist_ok=True); z = f'{bk}/{time.strftime("%Y%m%d-%H%M%S")}.zip'
    if not closed(world): raise SystemExit('途中でワールドが開かれたので、何も書き換えずに止めました')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as f:
        for n in [*range(COLS*ROWS), 'last_id']: f.write(f'{d}/{n}.dat', f'{n}.dat')
    last = open(f'{d}/last_id.dat', 'rb').read(); write_maps(world, new); open(f'{d}/last_id.dat', 'wb').write(last)      # 遊ぶ人が作った地図の番号は変えない
    print(f'案内板の地図を描き直しました({time.time()-t:.0f}秒)。元の地図の控え: {z}'+(f'\n読めなかったところ: {miss}ドット' if miss else ''))
if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    main(sys.argv[1].rstrip('/\\'))
