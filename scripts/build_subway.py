"""地下鉄空港線(4駅、複線)のデータパックを作る。使い方: python3 scripts/build_subway.py
先に subway_plan.py を実行しておく。出来上がりは datapacks/fukuoka_subway.zip。全域(city)が完成したワールドで使う。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_city as C
from detail_pack import write
from analyze import D
RAIL, HUMP, WALK, HALL = -20, -17, -19, -11      # 線路 / 駅の手前の高い線路 / ホームで立つ高さ / 改札階で立つ高さ
COLOR = dict(ohori='light_blue_concrete', tenjin='red_concrete', nakasu='purple_concrete', hakata='orange_concrete')   # 路線図とは関係のない、見分けるための色
EN = dict(ohori='Ohorikoen', tenjin='Tenjin', nakasu='Nakasu-Kawabata', hakata='Hakata')
V, NBT = {}, {}

def put(x0, y0, z0, x1, y1, z1, b):
    for x in range(min(x0, x1), max(x0, x1)+1):
        for z in range(min(z0, z1), max(z0, z1)+1):
            for y in range(y0, y1+1): V[x, y, z] = b
def cells_of(poly):
    out = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        dx, dz = (b[0] > a[0])-(b[0] < a[0]), (b[1] > a[1])-(b[1] < a[1]); x, z = a
        while (x, z) != tuple(b): out.append((x, z)); x += dx; z += dz
    return out
def loop(axis, off=4):
    """軸の左側(東行き)と右側(西行き)に線路を置き、両端をつないで一周にする"""
    def side(pts):
        r = []
        for i, p in enumerate(pts):
            x, z = p
            for a, b in ((pts[i-1], p) if i else (p, pts[1]), (p, pts[i+1]) if i+1 < len(pts) else (pts[i-1], p)):
                if a[1] == b[1]: z = p[1]-off if b[0] > a[0] else p[1]+off
                else: x = p[0]+off if b[1] > a[1] else p[0]-off
            r.append((x, z))
        return r
    return cells_of(side(axis)+side(axis[::-1]))
NAME = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
def sign(x, y, z, block, lines, color='black'):
    V[x, y, z] = block; NBT[x, y, z] = '{front_text:{messages:'+json.dumps((lines+['']*4)[:4], ensure_ascii=False)+f',color:"{color}",has_glowing_text:1b}}}}'

def main():
    plan = json.load(open(f'{D}/subway_plan.json')); path = loop(plan['axis']); n = len(path); assert len(set(path)) == n
    idx = {p: i for i, p in enumerate(path)}
    # 1. トンネル:外側を固めてから中をくり抜く
    for x, z in path: put(x-2, -21, z-2, x+2, -16, z+2, 'light_gray_concrete')
    for x, z in path: put(x-1, -20, z-1, x+1, -17, z+1, 'air'); put(x-1, -21, z-1, x+1, -21, z+1, 'andesite')
    for x, z in path[::10]: V[x, -16, z] = 'sea_lantern'
    # 2. 駅の箱、改札階、通路、出口階段の外側
    ex = []
    for s in plan['stops']:
        c, zc = s['x'], s['z']
        put(c-32, -21, zc-6, c+32, -12, zc+6, 'white_concrete'); put(c-15, -12, zc-7, c+19, -7, zc+7, 'white_concrete')
        for e in s['exits']:
            (fx, fz), d, px = e['foot'], tuple(e['d']), e['px']; lat = (0, 1) if d[0] else (1, 0); ex.append((s, e, fx, fz, d, px, lat))
            ln = e.get('lane', fz); put(px-2, -12, min(zc, ln)-2, px+2, -7, max(zc, ln)+2, 'white_concrete'); put(min(px, fx)-2, -12, ln-2, max(px, fx)+2, -7, ln+2, 'white_concrete')
            if ln != fz: put(fx-3, -12, min(ln, fz)-2, fx+1, -7, max(ln, fz)+2, 'white_concrete')           # 階段の裏で折り返す通路
            for i in range(1, 13):
                x, z = fx+d[0]*i, fz+d[1]*i; put(x-2*lat[0], -13+i, z-2*lat[1], x+2*lat[0], min(-7+i, -1), z+2*lat[1], 'white_concrete')
    # 3. 中をくり抜く
    for s, e, fx, fz, d, px, lat in ex:
        zc = s['z']; ln = e.get('lane', fz); legs = [(px-1, min(zc, ln)-1, px+1, max(zc, ln)+1), (min(px, fx)-1, ln-1, max(px, fx)+1, ln+1)]
        if ln != fz: legs.append((fx-2, min(ln, fz)-1, fx, max(ln, fz)+1))
        for a, b, p, q in legs: put(a, -11, b, p, -8, q, 'air'); put(a, -12, b, p, -12, q, 'polished_andesite')
        for z in range(min(zc, ln)+4, max(zc, ln)-3, 6): V[px, -7, z] = 'sea_lantern'
        for x in range(min(px, fx), max(px, fx)+1, 6): V[x, -7, ln] = 'sea_lantern'
        if ln != fz: V[fx-1, -7, fz] = 'sea_lantern'
    for s in plan['stops']:
        c, zc, k = s['x'], s['z'], s['key']
        put(c-14, -11, zc-6, c+18, -8, zc+6, 'air'); put(c-14, -12, zc-6, c+18, -12, zc+6, 'polished_andesite')
        for x in range(c-12, c+18, 5):
            for z in (zc-4, zc, zc+4): V[x, -7, z] = 'sea_lantern'
        put(c-31, -20, zc-4, c+31, -13, zc+4, 'air')
        for t in (-1, 1): put(c-32, -20, zc+4*t-1, c-32, -17, zc+4*t+1, 'air'); put(c+32, -20, zc+4*t-1, c+32, -17, zc+4*t+1, 'air')
        put(c-31, -21, zc-4, c+31, -21, zc+4, 'andesite'); put(c-30, -20, zc-3, c+30, -20, zc+3, 'smooth_quartz')
        for t in (-1, 1):
            put(c-30, -20, zc+2*t, c+30, -20, zc+2*t, 'yellow_concrete'); put(c-31, -16, zc+5*t, c+31, -15, zc+5*t, COLOR[k]); put(c-14, -9, zc+7*t, c+18, -9, zc+7*t, COLOR[k])
        for x in range(c-28, c+30, 6):
            for z in (zc-3, zc+3): V[x, -12, z] = 'sea_lantern'
        # 通路の入口を、改札階の壁に開け直す
        for e in s['exits']: t = 1 if e['foot'][1] > zc else -1; put(e['px']-1, -11, zc+7*t, e['px']+1, -8, zc+7*t, 'air')
        # ホームと改札階をつなぐ階段(東へ上る)
        for i in range(1, 9):
            x = c+4+i-1; put(x, -20+i+1, zc-1, x, -8, zc+1, 'air'); put(x, -20, zc-1, x, -20+i-1, zc+1, 'smooth_quartz'); put(x, -20+i, zc-1, x, -20+i, zc+1, 'smooth_quartz_stairs[facing=east]')
        for z in (zc-2, zc+2): put(c+3, -11, z, c+11, -11, z, 'glass')
        put(c+3, -11, zc-2, c+3, -11, zc+2, 'glass')
    # 4. 出口の階段と、地上の屋根
    for s, e, fx, fz, d, px, lat in ex:
        for i in range(1, 13):
            x, z = fx+d[0]*i, fz+d[1]*i; put(x-lat[0], -11+i, z-lat[1], x+lat[0], min(-8+i, 3), z+lat[1], 'air')
            put(x-lat[0], -12+i, z-lat[1], x+lat[0], -12+i, z+lat[1], f'smooth_quartz_stairs[facing={NAME[d]}]')
            if i % 4 == 2: V[x+2*lat[0], -9+i, z+2*lat[1]] = V[x-2*lat[0], -9+i, z-2*lat[1]] = 'sea_lantern'
        for i in range(6, 14):
            x, z = fx+d[0]*i, fz+d[1]*i
            if e.get('glass'):                 # 博多口: 低くて平らなガラスの屋根と、白い枠
                r = 5; put(x-2*lat[0], 1, z-2*lat[1], x+2*lat[0], r-1, z+2*lat[1], 'light_blue_stained_glass' if i == 6 else 'air') if i > 7 or i == 6 else None
                if i == 7: put(x-lat[0], 1, z-lat[1], x+lat[0], r-1, z+lat[1], 'air')
                for t in (-2, 2): put(x+t*lat[0], 0, z+t*lat[1], x+t*lat[0], 0, z+t*lat[1], 'smooth_stone'); put(x+t*lat[0], 1, z+t*lat[1], x+t*lat[0], r-1, z+t*lat[1], 'light_blue_stained_glass' if i < 13 else 'white_concrete')
                put(x-2*lat[0], r, z-2*lat[1], x+2*lat[0], r, z+2*lat[1], 'white_concrete' if i in (6, 10, 13) else 'light_blue_stained_glass')
                if i == 13: put(x-lat[0], 4, z-lat[1], x+lat[0], 4, z+lat[1], 'white_concrete')
                continue
            put(x-2*lat[0], 4, z-2*lat[1], x+2*lat[0], 4, z+2*lat[1], COLOR[s['key']] if i == 13 else 'smooth_quartz')
            if i <= 12:
                for t in (-2, 2): put(x+t*lat[0], 0, z+t*lat[1], x+t*lat[0], 0, z+t*lat[1], 'smooth_stone'); put(x+t*lat[0], 1, z+t*lat[1], x+t*lat[0], 3, z+t*lat[1], 'glass')
            if i == 6: put(x-2*lat[0], 1, z-2*lat[1], x+2*lat[0], 3, z+2*lat[1], 'glass')
        V[fx+d[0]*10, 5 if e.get('glass') else 4, fz+d[1]*10] = 'sea_lantern'
        x, z = fx+d[0]*13, fz+d[1]*13
        for t in (-2, 2): put(x+t*lat[0], 1, z+t*lat[1], x+t*lat[0], 3, z+t*lat[1], 'white_concrete' if e.get('glass') else 'smooth_quartz')
        x, z = fx+d[0]*14, fz+d[1]*14
        for t in (-1, 0, 1):
            if t == 0: sign(x, 4, z, f'oak_wall_sign[facing={NAME[d]}]', ['地下鉄', s['name']+'駅', EN[s['key']]])
    # 5. 線路。駅では3段の下り坂を「止める坂」にする。
    #    乗客ありは勢いがあって1段では止まらず、平らな所にブレーキを足すと空のトロッコが手前で止まってしまうため
    y = {p: RAIL for p in path}; stop, zone, slope, thrust, brake = {}, set(), {}, set(), set()
    for s in plan['stops']:
        c, zc = s['x'], s['z']
        for t in (-1, 1):                     # -1=東行き(北側) +1=西行き(南側)
            i = idx[(c, zc+4*t)]; g = -t; at = lambda k: path[(i+k) % n]
            assert at(1) == (c+g, zc+4*t)
            up, down = ('ascending_east', 'ascending_west') if g > 0 else ('ascending_west', 'ascending_east')
            for k, h in {-7: -20, -6: -19, -5: -18, -4: HUMP, -3: HUMP, -2: HUMP, -1: HUMP, 0: -18, 1: -19, 2: -20}.items():
                q = at(k); y[q] = h; put(q[0], -21, q[1], q[0], h-1, q[1], 'andesite')
                if k in (-7, -6, -5, -3): thrust.add(q)
                if k < -4: slope[q] = up
                elif k >= 0: slope[q] = down; brake.add(q)
            stop[at(2)] = (s, t); zone |= {at(k) for k in range(-8, 4)}
    last = -99; boost = 0
    for i, p in enumerate(path):
        a, b = path[i-1], path[(i+1) % n]; x, z = p; dirs = {NAME[a[0]-x, a[1]-z], NAME[b[0]-x, b[1]-z]}
        straight = dirs in ({'east', 'west'}, {'north', 'south'}); sh = 'east_west' if dirs == {'east', 'west'} else 'north_south'
        if p in brake: V[x, y[p], z] = f'powered_rail[powered=false,shape={slope[p]}]'
        elif p in thrust: V[x, y[p], z] = f'powered_rail[powered=true,shape={slope.get(p, sh)}]'; V[x, y[p]-1, z] = 'redstone_block'; boost += 1
        elif not straight:
            v = [q for q in dirs if q in ('north', 'south')][0]; h = [q for q in dirs if q in ('east', 'west')][0]; V[x, RAIL, z] = f'rail[shape={v}_{h}]'
        else:
            near = any(path[(i+k) % n] in stop for k in range(-5, -1))        # 発車してすぐの加速
            if p not in zone and (near or i-last >= 5):          # 空のトロッコは減速が速いので、5マスごとに加速する
                V[x, RAIL, z] = f'powered_rail[powered=true,shape={sh}]'; V[x, RAIL-1, z] = 'redstone_block'; last = i; boost += 1
            else: V[x, y[p], z] = f'rail[shape={sh}]'
    # 6. 停車位置のボタン、トロッコを出す装置、案内
    items = '['+','.join(f'{{Slot:{i}b,id:"minecraft:minecart",count:1}}' for i in range(9))+']'
    for (x, z), (s, t) in stop.items():
        zc = s['z']; f = 'south' if t < 0 else 'north'; p = zc+3*t
        V[x, -20, p] = 'gold_block'; V[x, -19, p] = 'polished_blackstone_button[face=floor,facing=east,powered=false]'
        V[x, -20, zc+5*t] = f'dispenser[facing={f},triggered=false]'; NBT[x, -20, zc+5*t] = f'{{Items:{items}}}'
        V[x, -19, zc+5*t] = 'emerald_block'; V[x, -18, zc+5*t] = 'stone_button[face=floor,facing=east,powered=false]'
        go = {-1: '東行き 博多方面', 1: '西行き 大濠公園方面'}[t]
        if (s['key'], t) in (('hakata', -1), ('ohori', 1)): go = '終点 折り返します'
        r = 0 if t < 0 else 8                  # 線路に背を向け、ホームの中央から読める向き
        sign(x+2, -19, zc+3*t, f'oak_sign[rotation={r}]', [go, '①向かいの壁のボタン', 'でトロッコを呼ぶ', '②乗る'])
        sign(x-2, -19, zc+3*t, f'oak_sign[rotation={r}]', [s['name'], '③金の上のボタン', 'で出発', 'しゃがむと降りる'])
        for q in (x-20, x-8, x+16): sign(q, -17, zc+4*t, f'oak_wall_sign[facing={f}]', ['', s['name'], EN[s['key']], ''])
    X = {}
    X['clear_carts'] = ['kill @e[type=minecart]', C.say('トロッコを片付けました')]
    for s in plan['stops']: X[f'view/{s["key"]}'] = [f'tp @s {s["x"]-8} -19 {s["z"]} -90 5']
    info = write(V, NBT, 'subway', 'subway', '地下鉄', '福岡市 地下鉄空港線 4駅 (非公式 / PLATEAU関連データを加工)', X, '地下鉄が完成しました。/function fukuoka:subway/view/tenjin で天神駅へ行けます')
    json.dump(dict(blocks=[[*k, v] for k, v in V.items()], path=path, stop=[[x, z, s['key'], t] for (x, z), (s, t) in stop.items()]), open(f'{D}/subway_expect.json', 'w'))
    print(info | dict(loop=n, boosters=boost))
if __name__ == '__main__': main()
