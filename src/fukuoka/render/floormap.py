"""博多駅の間取りの平面図を、置くブロックの計画から描く。使い方: python3 main.py render
構内図と見比べやすいように、上を西(博多口)、右を北にする。改札をふさいだとき、中へ入れる抜け道がないかも調べる。"""
import os, json, sys
from PIL import Image, ImageDraw, ImageFont
from fukuoka.paths import D
V = {tuple(b[:3]): b[3].split('[')[0] for b in json.load(open(f'{D}/landmark_expect.json'))['blocks']}
SOFT = {'air', 'oak_wall_sign', 'rail'}; K = 4
soft = lambda p: V.get(p, 'stone') in SOFT
stand = lambda x, y, z: soft((x, y, z)) and soft((x, y+1, z)) and not soft((x, y-1, z)) and 'bars' not in V.get((x, y-1, z), '')
def reach(start, shut=()):
    seen = {start}; st = [start]
    while st:
        x, y, z = st.pop()
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for d in (0, 1, -1):
                n = (x+a, y+d, z+c)
                if n in seen or (n[0], n[2]) in shut and n[1] == shut[n[0], n[2]] or not (4462 < n[0] < 4626 and 540 < n[2] < 985) or not stand(*n): continue
                if d == 1 and not soft((x, y+2, z)) or d == -1 and not soft((n[0], n[1]+2, n[2])): continue
                seen.add(n); st.append(n)
    return seen
gates = {}
for (x, y, z), b in V.items():                # 改札機の列の、機械と機械の間
    if b in ('red_carpet', 'blue_carpet') and 4497 < x < 4620 and 745 < z < 830:
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if V.get((x+2*a, y, z+2*c)) == b and V.get((x+a, y, z+c)) == 'air': gates[x+a, z+c] = y-1
r0 = reach((4500, 1, 783)); r1 = reach((4500, 1, 783), gates)
paid = {'中央通路': (4530, 1, 808), '北通路': (4540, 1, 757), '新幹線コンコース': (4588, 7, 830), '3階改札の中': (4530, 14, 790), '在来線ホーム': (4531, 7, 700), '新幹線ホーム': (4587, 14, 905)}
near = lambda s, p: any((p[0]+a, p[1], p[2]+c) in s for a in (-1, 0, 1) for c in (-1, 0, 1))
bad = [k for k, p in paid.items() if not near(r0, p) or near(r1, p)]
print('改札を通れば行けて、ふさぐと行けない', len(paid)-len(bad), '/', len(paid), bad)
FONT = '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
F = lambda n: ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)      # macOS以外では図の日本語が四角になるが、検査はできる
def panel(y, x0, x1, z0, z1, title, labels):
    w, h = (z1-z0+1)*K, (x1-x0+1)*K; im = Image.new('RGB', (w, h+34), 'white'); d = ImageDraw.Draw(im); d.text((6, 6), title, 'black', F(18))
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            b = V.get((x, y, z), ''); b2 = V.get((x, y+1, z), ''); f = V.get((x, y-1, z), '')
            if 'stairs' in b or 'stairs' in f or any('stairs' in V.get((x, q, z), '') for q in range(y+1, y+6)): c = (60, 160, 70)
            elif b2.endswith('_carpet'): c = (225, 120, 20)
            elif (x, y, z) in r0: c = (178, 178, 182) if (x, y, z) in r1 else (170, 215, 245)
            elif b and b not in SOFT: c = (70, 74, 84) if b != 'glass' else (130, 160, 180)
            elif y > 1 and f.startswith('andesite') or b == 'rail': c = (232, 228, 222)
            else: c = (250, 250, 250)
            d.rectangle([(z1-z)*K, 34+(x-x0)*K, (z1-z)*K+K-1, 34+(x-x0)*K+K-1], c)
    for x, z, t in labels:
        p = ((z1-z)*K, 34+(x-x0)*K); q = d.textbbox(p, t, F(13), anchor='mm'); d.rectangle((q[0]-3, q[1]-2, q[2]+3, q[3]+2), 'white'); d.text(p, t, 'black', F(13), anchor='mm')
    return im
P = [panel(1, 4462, 4626, 744, 822, '1階(中2階の通路を含む)', [(4478, 784, '博多口'), (4518, 797, '中央改札口'), (4542, 768, '北改札口'), (4596, 798, '新幹線中央改札口'), (4560, 808, '中央通路'), (4562, 757, '北通路'), (4540, 783, '案内所'), (4540, 800, 'きっぷうりば'), (4620, 783, '筑紫口')]),
     panel(7, 4496, 4626, 744, 895, '2階: 在来線ホームと新幹線コンコース', [(4585, 815, '中央乗換口'), (4594, 763, '北乗換口'), (4606, 779, 'ひかり広場口'), (4588, 886, '待合室'), (4616, 832, '駅長室'), (4595, 852, '新幹線コンコース'), (4507, 772, '1・2番'), (4531, 772, '3・4番'), (4553, 772, '5・6番'), (4569, 772, '7・8番')]),
     panel(14, 4462, 4626, 744, 895, '3階: 広間、3階改札口、新幹線ホーム', [(4480, 752, '広間'), (4501, 772, '3階改札口'), (4540, 790, '1〜6番ホームへ'), (4579, 830, '11・12番'), (4593, 830, '13・14番'), (4608, 830, '15・16番')])]
W = max(P[0].width+20+P[1].width, P[2].width); im = Image.new('RGB', (P[0].width+20+P[1].width, max(P[0].height, P[1].height+P[2].height+10)+34), 'white')
im.paste(P[0], (0, 0)); im.paste(P[1], (P[0].width+20, 0)); im.paste(P[2], (P[0].width+20, P[1].height+10))
d = ImageDraw.Draw(im); x = 6; y = im.height-24
for c, t in (((178, 178, 182), '改札の外'), ((170, 215, 245), '改札の中'), ((225, 120, 20), '改札機'), ((60, 160, 70), '階段')): d.rectangle((x, y, x+16, y+16), c); d.text((x+22, y), t, 'black', F(14)); x += 110
d.text((x, y), '上が西、右が北', 'black', F(14)); im.save(sys.argv[1]); sys.exit(bool(bad))
