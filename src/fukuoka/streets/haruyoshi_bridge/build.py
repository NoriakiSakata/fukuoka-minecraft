"""春吉橋と橋上広場。中洲の屋台街を川ごしに見る場所。
2つの橋の幅と長さは福岡国道事務所の資料(令和4年3月)、位置はPLATEAUと国土地理院の空中写真、高欄や歩道の色は福岡大学の設計紹介を見て決めた。
南の橋上広場は、架け替え工事のあいだ車を通した迂回路橋を残したもの。ベンチと照明の数と位置、歩道と車道の細かい割り付けは推定。橋の名前の文字は入れていない。"""
import math
from fukuoka.city import build as C
from fukuoka.landmarks.common import NB4, V, col
from fukuoka.source.analyze import W
from fukuoka.streets.nakasu_yatai.build import BOX as YATAI
A = (.894, .447)                               # 橋の向き(天神から中洲へ、東北東)と、橋を横切る向き(川上へ)
NORTH, ROAD, SOUTH, PLAZA, END = 2065.5, 2070.4, 2087.4, 2091.4, 2115.2      # 横切る向きの区切り。歩道、車道、歩道、広場
WEST, EAST = ((3282, 668), (3326, 706)), ((3331, 636), (3380, 679))          # 両岸の線
RAIL = {(0, -1): 'north', (0, 1): 'south', (-1, 0): 'west', (1, 0): 'east'}

along = lambda c: (c[0]+.5)*A[0]-(c[1]+.5)*A[1]
across = lambda c: (c[0]+.5)*A[1]+(c[1]+.5)*A[0]
def right(c, l):
    """線lの右(東)側にあるか"""
    (a, b), (p, q) = l; return (p-a)*(c[1]-b)-(q-b)*(c[0]-a) <= 0
def lamp(c, d):
    """細いこげ灰色の柱の照明"""
    col(c, 1, 7, 'polished_blackstone_wall'); V[c[0], 8, c[1]] = 'polished_blackstone'
    p = c[0]+d[0], c[1]+d[1]; V[p[0], 8, p[1]] = 'polished_blackstone_slab[type=top]'; V[p[0], 7, p[1]] = 'ochre_froglight'

def bridge(B, g):
    at = lambda c: g[c[1]*W+c[0]]; built = {c for b in B for c in b['cells']}; mine = lambda c: c[0] >= YATAI[0] and c[1] >= 679
    area = {(x, z) for x in range(3276, 3392) for z in range(630, 716)}-built
    deck = {c for c in area if NORTH <= across(c) < END and not mine(c) and (at(c) == C.WATER or at(c) != C.ROAD and right(c, WEST) and not right(c, EAST))}      # 水面は岸まで残さずおおう
    water = {c for c in area if at(c) == C.WATER}-deck
    around = lambda c, s: any((c[0]+a, c[1]+b) in s for a in (-1, 0, 1) for b in (-1, 0, 1))
    mid = (min(map(along, deck))+max(map(along, deck)))/2
    for c in deck:                              # 路面、桁、真ん中の橋脚
        u, v = along(c), across(c)
        if v < ROAD or SOUTH <= v < PLAZA: b = 'smooth_sandstone' if abs(v-(ROAD-2.2 if v < ROAD else SOUTH+2)) < .5 else 'polished_andesite'      # うすい黄色は点字ブロック
        elif v < SOUTH:
            m = (ROAD+SOUTH)/2; b = 'gray_concrete'
            if abs(v-m) < .5 or min(v-ROAD, SOUTH-v) < .9 and min(v-ROAD, SOUTH-v) >= 0: b = 'white_concrete'
            elif min(abs(v-m-4.2), abs(v-m+4.2)) < .5 and u % 10 < 5: b = 'white_concrete'
        else: b = 'smooth_stone' if (u+v*.6) % 14 < 2 else 'andesite'
        V[c[0], 0, c[1]] = b
        for y in (-3, -2, -1): V[c[0], y, c[1]] = 'smooth_stone' if abs(u-mid+(v-2090)*.3) < 1.2 else 'light_gray_concrete' if y == -1 and around(c, water) else 'water'
    # --- 両はしの、道路までの敷地。広場のつづきとして同じ舗装を敷く
    ends = {c for c in area if at(c) == C.LOT and SOUTH <= across(c) < END+1 and c[0] >= 3306 and not mine(c)}-deck
    for c in ends: V[c[0], 0, c[1]] = 'smooth_stone' if (along(c)+across(c)*.6) % 14 < 2 else 'andesite'
    # --- 川に面したふちの高欄。4マスごとに太い柱、内側に光の帯
    rim = {c for c in deck | ends if around(c, water)}; post = {c for c in rim if round(along(c)) % 5 == 0}
    for c in post: V[c[0], 1, c[1]] = 'polished_deepslate'
    for c in rim-post:
        s = ','.join(f'{n}=true' for d, n in RAIL.items() if (c[0]+d[0], c[1]+d[1]) in rim); V[c[0], 1, c[1]] = f'iron_bars[{s}]' if s else 'iron_bars'
    inner = {c for c in deck-rim if around(c, rim)}
    for c in inner:
        if round(along(c)) % 3 == 0: V[c[0], 1, c[1]] = 'light[level=12]'
    # --- 車道の両側の照明と、広場の川側の長いベンチ
    near = lambda u, v: min(sorted(deck-rim), key=lambda c: (along(c)-u)**2+(across(c)-v)**2); u0, u1 = min(map(along, rim)), max(map(along, rim)); n = 0
    for i in range(4):
        u = mid-24+i*16
        lamp(near(u, ROAD-.8), (0, 1)); lamp(near(u, SOUTH+.8), (0, -1)); n += 2
        if i < 3: lamp(near(u+8, END-7.5), (0, 1)); n += 1
    for k in range(3):
        for c in deck-rim:
            u, v = along(c)-(mid-20+k*20), across(c)
            if abs(u) < 5.5 and END-6 < v <= END-4.3: V[c[0], 1, c[1]] = 'smooth_quartz_slab[type=bottom]'
    print('春吉橋', len(deck), '高欄', len(rim), '照明', n)
    return dict(haruyoshi=(3352, 1, 687, -56, -5), yatai_canal=(3415, 1, 710, -52, -4))
