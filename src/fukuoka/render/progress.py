"""どこまで作り込んだかの地図を assets/progress.png に描く。使い方: python3 main.py progress
建物ごとの区分は assets/progress.json。赤煉瓦文化館の周りは、landmarks/akarenga_town/build.py の KNOWN(写真を見た建物)から決まる。
建物を足したり、写真を見て作り直したりしたら、記録を直してから描き直す。記録もれは tests/check_landmark.py で見つかる。"""
import collections, glob, json, unicodedata
from PIL import Image, ImageDraw, ImageFont
from fukuoka.city import build as C
from fukuoka.landmarks.akarenga_town.build import targets
from fukuoka.paths import ASSETS
from fukuoka.source.analyze import H, W
from fukuoka.streets.common import area
COLOR = dict(inside=(16, 124, 65), partial=(126, 200, 96), photo=(250, 204, 21), guess=(240, 112, 32), auto=(196, 198, 203))
LAND, ROAD, WATER, PARK, INK = (244, 244, 241), (255, 255, 255), (168, 207, 232), (208, 228, 190), (34, 38, 46)
PANEL = (('大濠公園', (150, 700, 830, 1600)), ('天神と赤煉瓦文化館の周り', (2560, 170, 3080, 700)), ('中洲、キャナルシティ', (3390, 600, 3790, 970)), ('博多駅', (4230, 520, 4800, 1010)))

FONTS = {unicodedata.normalize('NFC', p): p for p in glob.glob('/System/Library/Fonts/*.ttc')}      # macOSの書体を使う
def font(w, s): return ImageFont.truetype(next(v for k, v in FONTS.items() if f'角ゴシック W{w}' in k), s)
def levels(B):
    """({建物の番号: 区分}, [(名前, 名前をずらす量, マス)], データにない建物のマス)"""
    J = json.load(open(f'{ASSETS}/progress.json')); by = {b['id'][5:13]: i for i, b in enumerate(B)}; L = {}; names = []; new = {}
    for b, kind in targets(B): L[by[b['id'][5:13]]] = 'photo' if kind else 'guess'
    for t in J['items']:
        S = area([tuple(p) for p in t['shape']]) if 'shape' in t else set()
        for i in t.get('ids', []):
            assert i in by, f'{t["name"]}: 建物 {i} がデータにない'
            L[by[i]] = t['level']
            if 'shape' not in t: S |= B[by[i]]['cells']
            else: L[by[i]] = None              # 建て替え前の建物。新しい形で塗る
        if 'shape' in t: new[t['name']] = (t['level'], S)
        if t.get('label', True): names.append((t['name'], t.get('move', (0, 0)), S))      # move=名前をずらす量(点)
    return L, names, new, J['levels']
def main():
    g, _ = C.ground_raster(); B = C.load_buildings(g); L, names, new, text = levels(B)
    im = Image.new('RGB', (W, H)); px = im.load(); T = {C.ROAD: ROAD, C.WATER: WATER, C.PARK: PARK, C.BRIDGE: ROAD}
    for z in range(H):
        for x in range(W): px[x, z] = T.get(g[z*W+x], LAND)
    n = collections.Counter(v for v in L.values() if v)
    for i, b in sorted(enumerate(B), key=lambda t: L.get(t[0]) is not None):
        v = L.get(i, 'auto'); n['auto'] += v == 'auto'
        for x, z in b['cells']:
            if v and 0 <= x < W and 0 <= z < H: px[x, z] = COLOR[v]
    for v, S in new.values():
        n[v] += 1
        for c in S: px[c] = COLOR[v]
    out = Image.new('RGB', (2400, 2210), 'white'); d = ImageDraw.Draw(out); f = lambda w, s: font(w, s)
    d.text((60, 44), 'どこまで作り込んだか', font=f(7, 58), fill=INK)
    x, y = 60, 140
    for k in ('inside', 'partial', 'photo', 'guess', 'auto'):
        t = text.get(k, 'データから自動で作ったまま'); t += f'  {n[k]:,}棟'; d.rounded_rectangle((x, y, x+40, y+40), 6, fill=COLOR[k]); d.text((x+54, y+20), t, font=f(6, 31), fill=INK, anchor='lm'); x += 770
        if x > 1700: x, y = 60, y+70
    s = 2280/W; big = im.resize((2280, round(H*s)), Image.LANCZOS); oy = 330; out.paste(big, (60, oy)); d.rectangle((60, oy, 2340, oy+big.height), outline=(150, 154, 162), width=2)
    for k, (name, (a, b, c, e)) in enumerate(PANEL):
        q = (60+a*s, oy+b*s, 60+c*s, oy+e*s); d.rectangle(q, outline=INK, width=4); d.text(((q[0]+q[2])/2, q[1]-8), name.split("と")[0], font=f(7, 34), fill=INK, anchor='mb', stroke_width=6, stroke_fill='white')
    top = oy+big.height+90; hgt = 2210-top-50; k = [(c-a)/(e-b) for _, (a, b, c, e) in PANEL]; u = (2280-3*36)/sum(k); hgt = min(hgt, round(u)); x = 60
    for (name, (a, b, c, e)), r in zip(PANEL, k):
        w = round(hgt*r); m = hgt/(e-b); out.paste(im.crop((a, b, c, e)).resize((w, hgt), Image.LANCZOS), (x, top)); d.rectangle((x, top, x+w, top+hgt), outline=INK, width=4); d.text((x, top-14), name, font=f(7, 40), fill=INK, anchor='lb'); used = []
        for t, mv, S in sorted(names, key=lambda t: -len(t[2])):
            cx, cz = sum(p[0] for p in S)/len(S), sum(p[1] for p in S)/len(S)
            if not (a <= cx < c and b <= cz < e): continue
            tw = d.textlength(t, font=f(6, 27)); X = min(max(x+(cx-a)*m+mv[0], x+tw/2+10), x+w-tw/2-10); Y = top+(cz-b)*m+mv[1]
            while any(abs(Y-q) < 34 and abs(X-p) < (tw+o)/2+8 for p, q, o in used): Y += 36
            used.append((X, Y, tw)); d.text((X, Y), t, font=f(6, 27), fill=INK, anchor='mm', stroke_width=5, stroke_fill='white')
        x += w+36
    out = out.crop((0, 0, 2400, top+hgt+50)); out.quantize(64, dither=0).save(f'{ASSETS}/progress.png', optimize=True); print({k: n[k] for k in ('inside', 'partial', 'photo', 'guess', 'auto')}, out.size)
if __name__ == '__main__': main()
