"""日本の信号機。車用は横に3つ、歩行者用は縦に2つの灯り。灯りは、ブロックを薄く縮めて表示する block_display で、直径0.76m。
細い板を6枚、30度ずつ回して重ねると、正十二角形になって丸く見える。
ブロックではないので FRAMES に集めて、データパックの中で summon する。{(箱の前のマス): (向き, 灯りのブロック)}"""
import math
from fukuoka.landmarks.common import V
FRAMES = {}
SIZE, THICK, N = .76, .1, 6                    # 灯りの直径、厚み、重ねる板の数
FACE = {(0, -1): 2, (0, 1): 3, (-1, 0): 4, (1, 0): 5}; NAME = {(0, -1): 'north', (0, 1): 'south', (-1, 0): 'west', (1, 0): 'east'}
LIGHT = dict(blue='cyan_concrete_powder', yellow='yellow_concrete', red='red_concrete'); OFF = 'black_concrete'      # 日本の「青」は青緑に光る
BOX, HOOD = 'light_gray_concrete', 'smooth_stone_slab[type=bottom]'
def pole(*on): return 'andesite_wall['+','.join(f'{k}={"low" if k in on else "none"}' for k in ('east', 'north', 'south'))+f',up=true,west={"low" if "west" in on else "none"}]'
def lens(c, y, d, k, lit): FRAMES[c[0]+d[0], y, c[1]+d[1]] = FACE[d], LIGHT[k] if k == lit else OFF
def signal(x, z, arm, side, go):
    """arm=車道へ腕を伸ばす向き。side=歩行者用を付ける側。goのとき車用が青、歩行者用が赤。
    左側通行なので、柱は運転する人の左にある。灯りは、運転する人から見て左から青、黄、赤"""
    face = (-arm[1], arm[0]); at = lambda n: (x+arm[0]*n, z+arm[1]*n)
    for y in range(1, 6): V[x, y, z] = pole()
    V[x, 6, z] = pole(NAME[arm]); c = at(1); V[c[0], 6, c[1]] = pole(*(('east', 'west') if arm[0] else ('north', 'south')))
    for n, k in ((2, 'blue'), (3, 'yellow'), (4, 'red')):
        c = at(n); V[c[0], 6, c[1]] = BOX; lens(c, 6, face, k, 'blue' if go else 'red')
        for a in (0, 1): V[c[0]+face[0]*a, 7, c[1]+face[1]*a] = HOOD
    p = x+side[0], z+side[1]                      # 歩行者用。横断歩道の向こう側へ向ける。上が赤、下が青
    for y, k in ((4, 'red'), (3, 'blue')): V[p[0], y, p[1]] = BOX; lens(p, y, arm, k, 'red' if go else 'blue'); V[x, y, z] = pole(NAME[side])
    V[p[0], 5, p[1]] = HOOD
def lamps():
    """灯り1つにつき、重ねる板の (場所, 中心の座標, ブロック, NBT)"""
    out = {v: k for k, v in FACE.items()}
    for (x, y, z), (f, b) in FRAMES.items():
        dx, dz = out[f]
        for n in range(N):
            t = THICK-.004*n; e = SIZE*math.tan(math.pi/2/N); w = (t, SIZE, e) if dx else (SIZE, e, t); h = math.pi/2/N*n; q = (math.sin(h), 0, 0, math.cos(h)) if dx else (0, 0, math.sin(h), math.cos(h))
            c, s = math.cos(2*h), math.sin(2*h); a = [-v/2 for v in w]                # 真ん中が中心に来るように、回したあとでずらす
            m = (a[0], a[1]*c-a[2]*s, a[1]*s+a[2]*c) if dx else (a[0]*c-a[1]*s, a[0]*s+a[1]*c, a[2]); g = lambda v: '['+','.join(f'{i:.4f}f' for i in v)+']'
            p = round(x+.5-dx*.5, 3), y+.5, round(z+.5-dz*.5, 3); light = '' if b == OFF else ',brightness:{sky:15,block:15}'
            yield (x, y, z), p, b, f'{{Tags:["fukuoka_signal"],block_state:"minecraft:{b}",view_range:3f{light},transformation:{{left_rotation:{g(q)},right_rotation:[0f,0f,0f,1f],translation:{g(m)},scale:{g(w)}}}}}'
def summons():
    """{場所: コマンドの並び}。やり直しても二重にならないように、前のものを消してから置く"""
    S = {}
    for k, (x, y, z), b, nbt in lamps(): S.setdefault(k, [f'kill @e[type=block_display,tag=fukuoka_signal,x={x},y={y},z={z},distance=..0.2]']).append(f'summon block_display {x} {y} {z} {nbt}')
    return S
