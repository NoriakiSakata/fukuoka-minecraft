"""日本の信号機。車用は横に3つ、歩行者用は縦に2つの灯り。サバイバルでも材料をそろえれば作れる物だけを使う。
灯りは、ふつうの光る額縁に入れたブロック。見えない額縁や block_display は、コマンドでしか作れないので使わない。
額縁はブロックではないので FRAMES に集めて、データパックの中で summon する。{(箱の前のマス): (向き, 入れる物)}"""
from fukuoka.landmarks.common import V
FRAMES = {}
FACE = {(0, -1): 2, (0, 1): 3, (-1, 0): 4, (1, 0): 5}; NAME = {(0, -1): 'north', (0, 1): 'south', (-1, 0): 'west', (1, 0): 'east'}
LIGHT = dict(blue='diamond_block', yellow='gold_block', red='redstone_block'); OFF = 'black_concrete'      # 日本の「青」は青緑に光る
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
def summons():
    """{場所: コマンドの並び}。やり直しても二重にならないように、前のものを消してから置く"""
    return {(x, y, z): [f'kill @e[type=glow_item_frame,tag=fukuoka_signal,x={x},y={y},z={z},dx=0,dy=0,dz=0]',
            f'summon glow_item_frame {x} {y} {z} {{Pos:[{x+.5},{y+.5},{z+.5}],block_pos:[I;{x},{y},{z}],Facing:{f}b,Tags:["fukuoka_signal"],Item:{{id:"minecraft:{b}",count:1}}}}'] for (x, y, z), (f, b) in FRAMES.items()}
