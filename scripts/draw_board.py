"""博多駅前の案内板のうち、歓迎看板と、地図に重ねる駅名などを描く。先に parse_citygml.py, analyze.py, build_city.py, subway_plan.py を実行しておく。
出力: images/board_labels.png(色番号0のところに、update_map.py がワールドから描いた地図が入る)。macOSの書体を使う"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import W, H, D
from build_board import COLS, SIGN, ROWS, OX, OZ, X, Z0
ROOT = os.path.dirname(D); PW = COLS*128; K = PW/W
JA, EN = '/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc', '/System/Library/Fonts/Avenir Next.ttc'
BASE = '''000000 7fb238 f7e9a3 c7c7c7 ff0000 a0a0ff a7a7a7 007c00 ffffff a4a8b8 976d4d 707070 4040ff 8f7748 fffcf5 d87f33
    b24cd8 6699d8 e5e533 7fcc19 f27fa5 4c4c4c 999999 4c7f99 7f3fb2 334cb2 664c33 667f33 993333 191919 faee4d 5cdbd5
    4a80ff 00d93a 815631 700200 d1b1a1 9f5224 95576c 706c8a ba8524 677535 a04d4e 392923 876b62 575c5c 7a4958 4c3e5c
    4c3223 4c522a 8e3c2e 251610 bd3031 943f61 5c191d 167e86 3a8e8c 562c3e 14b485 646464 d8af93 7fa796'''.split()
def palette():
    """地図の色。番号 = 色の番号×4+明るさ。0〜3は透明なので使わない"""
    out = [(0, 0, 0)]*4
    for c in BASE[1:]:
        r = [int(c[i:i+2], 16) for i in (0, 2, 4)]; out += [tuple(v*m//255 for v in r) for m in (180, 220, 255, 135)]
    return out
def quantize(im):
    """絵の色を、いちばん近い地図の色の番号に替える"""
    P = palette(); memo = {}
    def near(c):
        if c not in memo: memo[c] = min(range(4, len(P)), key=lambda i: 3*(P[i][0]-c[0])**2+6*(P[i][1]-c[1])**2+(P[i][2]-c[2])**2)
        return memo[c]
    b = im.convert('RGB').tobytes(); return bytes(map(near, zip(b[::3], b[1::3], b[2::3])))
def font(p, s, i=0): return ImageFont.truetype(p, s, index=i)
def text(d, xy, s, f, fill, edge=None, w=0, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=w, stroke_fill=edge)

def sign(bl):
    h = SIGN*128; im = Image.new('RGB', (PW, h), (51, 76, 178)); d = ImageDraw.Draw(im)
    for y in range(h):                       # 夜明けの空のような3色の帯
        d.line([(0, y), (PW, y)], fill=(25, 40, 110) if y < 150 else (37, 58, 140) if y < 300 else (51, 76, 178))
    sky = [0]*PW                             # 南から見たビルの高さを、東西の位置に合わせた影絵
    for b in bl:
        xs = [p[0] for p in b['p'][0]]
        for x in range(max(0, int(min(xs)*K)), min(PW, int(max(xs)*K)+1)): sky[x] = max(sky[x], b['h'])
    for x, v in enumerate(sky): d.line([(x, h-40-int(v*1.5)), (x, h)], fill=(102, 153, 216))
    d.rectangle([0, h-40, PW, h], fill=(64, 154, 200)); d.rectangle([0, h-14, PW, h], fill=(255, 255, 255))
    text(d, (PW/2, 78), 'WELCOME  TO', font(EN, 104, 0), (250, 238, 77))
    text(d, (PW/2, 232), 'FUKUOKA  CITY', font(EN, 268, 8), (255, 255, 255), (25, 25, 25), 8)
    text(d, (PW/2, 412), 'ようこそ、福岡へ', font(JA, 96), (255, 255, 255), (25, 40, 110), 10)
    return im

PAPER = (213, 201, 140)                       # 街の外は、まだ描かれていない地図の紙の色
def px(x, z): return (x-OX)/2, (z-OZ)/2+SIGN*128
if __name__ == '__main__':
    im = Image.new('RGB', (PW, ROWS*128), PAPER); im.paste(sign(json.load(open(f'{D}/map_data.json'))['b']), (0, 0)); a = Image.new('L', im.size, 255)
    (x0, z0), (x1, z1) = px(0, 0), px(W, H); E = (25, 25, 25); Wt = (255, 255, 255); R = (255, 0, 0)
    ImageDraw.Draw(im).rectangle([x0-5, z0-5, x1+4, z1+4], fill=(102, 76, 51)); a.paste(0, (int(x0), int(z0), int(x1), int(z1)))   # 0のところに街の地図が見える
    lay = Image.new('RGB', im.size); mask = Image.new('L', im.size); d, m = ImageDraw.Draw(lay), ImageDraw.Draw(mask)
    def both(f, *v, fill, **k): getattr(d, f)(*v, fill=fill, **k); getattr(m, f)(*v, fill=255, **({**k, 'outline': 255} if 'outline' in k else k))
    def tag(x, y, s, n, fill):                # 角ばった名札
        r = m.textlength(s, font=font(JA, n))/2+n*.35; both('rectangle', [x-r, y-n*.72, x+r, y+n*.72], fill=fill, outline=Wt, width=4); d.text((x, y-2), s, font=font(JA, n), fill=Wt, anchor='mm')
    for q in json.load(open(f'{D}/subway_plan.json'))['stops']:
        x, z = px(q['x'], q['z']); both('rectangle', [x-11, z-11, x+11, z+11], fill=Wt, outline=E, width=5); tag(x, z-58, q['name']+'駅', 50, E)
    x, z = px(X, Z0+COLS/2); both('polygon', [(x, z+6), (x-34, z+72), (x+34, z+72)], fill=R); tag(x, z+104, '現在地', 50, R)
    im.paste(lay, (0, 0), mask); a.paste(255, (0, 0), mask); d = ImageDraw.Draw(im)
    text(d, (x1, z1+52), '出典:国土交通省 PLATEAU 福岡市(2024年度)を加工して作成', font(JA, 26), (76, 50, 35), anchor='rm')
    b, k = bytearray(quantize(im)), a.tobytes()
    for i, v in enumerate(k):
        if v < 128: b[i] = 0
    q = Image.frombytes('P', im.size, bytes(b)); q.putpalette([v for c in palette() for v in c]); q.save(f'{ROOT}/images/board_labels.png')
