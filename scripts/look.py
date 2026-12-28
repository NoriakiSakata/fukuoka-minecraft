"""作り込んだ場所を、人の目の高さや上空から見た予想図にする。先に build_landmark.py を実行しておく。
使い方: python3 scripts/look.py <出力フォルダ> [名前…]"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import build_city as BC
from draw_landmark import COL, GR
X0, Z0, X1, Z1, YM = 4330, 590, 4730, 910, 70; WX, WZ = X1-X0, Z1-Z0; SKY = (150, 190, 235)
CLEAR = {'glass', 'iron_bars', 'light_gray_stained_glass', 'light_blue_stained_glass', 'white_stained_glass', 'yellow_stained_glass', 'gray_stained_glass'}; GLOW = {'sea_lantern', 'ochre_froglight'}
VIEW = {'hall': (4470.5, 2.7, 785.5, 88, 14), 'concourse': (4500.5, 2.7, 781.5, 92, 0), 'gate': (4526.5, 2.7, 785.5, 35, 0), 'gate_s': (4584.5, 2.7, 779.5, 140, 0), 'hall3': (4480.5, 15.7, 764.5, 352, 8), 'platform': (4529.5, 8.7, 745.5, 165, 2), 'shinkansen': (4591.5, 15.7, 840.5, 8, 0),
        'plaza': (4402.5, 2.7, 782.5, 90, 10), 'clock': (4432.5, 2.7, 782.5, 90, 38), 'north': (4436.5, 34, 618.5, 172, -14), 'taxi': (4440.5, 2.7, 698.5, 20, 6), 'rotary': (4392.5, 30, 636.5, 125, -18),
        'east': (4690.5, 2.7, 716.5, 270, 14), 'east_high': (4692.5, 30, 736.5, 290, -14), 'south': (4392.5, 36, 832.5, 52, -16)}      # x, y, z, 方位(0=北 90=東), 仰角
A = None
def world():
    names = ['air']; ids = {'air': 0}; v = bytearray(WX*WZ*YM)
    def n(b):
        b = b.split('[')[0]
        if b not in ids: ids[b] = len(names); names.append(b)
        return ids[b]
    g, _ = BC.ground_raster()
    for z in range(WZ):
        for x in range(WX): v[z*WX+x] = n(GR[g[(z+Z0)*4880+x+X0]])
    for b in BC.load_buildings(g):
        w, r, f = ((n('light_gray_concrete'), n('smooth_stone'), n('gray_stained_glass')), (n('white_terracotta'), n('smooth_stone'), n('gray_stained_glass')), (n('stone_bricks'), n('smooth_stone'), n('gray_stained_glass')))[int(b['id'][5:9], 16) % 3]
        for x, z in b['cells']:
            if X0 <= x < X1 and Z0 <= z < Z1:
                for y in range(1, min(b['h'], YM-1)+1): v[(y*WZ+z-Z0)*WX+x-X0] = r if y == b['h'] else f if y % 4 in (2, 3) and (x+z) % 5 else w
    for x, y, z, b in json.load(open(f'{BC.D}/landmark_expect.json'))['blocks']:
        if X0 <= x < X1 and Z0 <= z < Z1 and 0 <= y < YM: v[(y*WZ+z-Z0)*WX+x-X0] = n(b)
    return bytes(v), names
def init(v, names):
    global A; A = v, [COL.get(n, (255, 0, 255)) for n in names], [n in CLEAR for n in names], [n in GLOW for n in names]
def ray(o, d):
    v, col, clear, glow = A; p = [int(math.floor(a)) for a in (o[0]-X0, o[1], o[2]-Z0)]; f = (o[0]-X0, o[1], o[2]-Z0); s = [1 if a > 0 else -1 for a in d]; T = [abs(1/a) if a else 1e9 for a in d]
    t = [((c+1-q) if a > 0 else (q-c))*k for c, q, a, k in zip(p, f, d, T)]; ax = 0; acc = [0, 0, 0]; k = 1.0; last = 0; dist = 0; R = (WX, YM, WZ)
    for _ in range(620):
        ax = t.index(min(t)); dist = t[ax]; t[ax] += T[ax]; p[ax] += s[ax]
        if not 0 <= p[ax] < R[ax]:
            if ax == 1 and s[1] > 0 or ax != 1: break
            break
        b = v[(p[1]*WZ+p[2])*WX+p[0]]
        if not b: last = 0; continue
        if clear[b] and b == last: continue
        m = 1.1 if glow[b] else (.78, 1, .64)[ax]; m *= .97 if sum(p) % 2 else 1.0; fog = min(.5, dist/700); q = [min(255, a*m)*(1-fog)+w*fog for a, w in zip(col[b], SKY)]
        if clear[b]: acc = [a+c*k*.55 for a, c in zip(acc, q)]; k *= .45; last = b; continue
        return bytes(int(a+c*k) for a, c in zip(acc, q))
    return bytes(int(a+c*k) for a, c in zip(acc, SKY))
def row(a):
    j, w, h, (x, y, z, yaw, pit) = a; yw, p = math.radians(yaw), math.radians(pit); k = math.tan(math.radians(37)); o = []
    for i in range(w):
        u = (i+.5-w/2)/(h/2)*k; v = -(j+.5-h/2)/(h/2)*k; f = math.cos(p)-v*math.sin(p); up = math.sin(p)+v*math.cos(p)
        o.append(ray((x, y, z), (f*math.sin(yw)+u*math.cos(yw), up, -f*math.cos(yw)+u*math.sin(yw))))
    return b''.join(o)
if __name__ == '__main__':
    out = sys.argv[1]; names = sys.argv[2:] or list(VIEW); w, h = 960, 600; v, nm = world()
    print('色のないブロック', [n for n in nm if n not in COL and n != 'air'])
    with ProcessPoolExecutor(4, initializer=init, initargs=(v, nm)) as ex:
        for n in names: Image.frombytes('RGB', (w, h), b''.join(ex.map(row, [(j, w, h, VIEW[n]) for j in range(h)], chunksize=20))).save(f'{out}/look_{n}.png')
