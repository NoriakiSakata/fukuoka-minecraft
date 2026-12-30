"""赤煉瓦文化館の材料と、小さな部品。1m角では太すぎる物は、階段、ハーフ、塀、板ガラス、トラップドアで細く作る"""
from fukuoka.landmarks.common import NB4, V, fence
RED, STONE, BASE = 'bricks', 'polished_diorite', 'polished_andesite'
SLATE, CU, CUT, DARK = 'deepslate_tiles', 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper', 'dark_prismarine'
LAMP, BOARD, PLASTER = 'ochre_froglight', 'pale_oak_planks', 'smooth_quartz'
NAME = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
neg = lambda d: (-d[0], -d[1])
slab = lambda b, t='bottom': f'{b}_slab[type={t}]'
def stairs(b, d, top=False): return f'{b}_stairs[facing={NAME[d]},half={"top" if top else "bottom"},shape=straight]'      # dの側が高い
def flap(b, d): return f'{b}_trapdoor[facing={NAME[d]},half=bottom,open=true]'                                            # dと反対側の壁に貼りつく薄い板
def post(b, up=True, **on): return f'{b}_wall['+','.join(f'{k}={on.get(k, "none")}' for k in ('east', 'north', 'south'))+f',up={"true" if up else "false"},west={on.get("west", "none")}]'
def bars(b, d): return fence(b, {NAME[(d[1], d[0])], NAME[(-d[1], -d[0])]})      # dに直角の向きにのびる板
def linked(b, c, on): return fence(b, [NAME[d] for d in NB4 if (c[0]+d[0], c[1]+d[1]) in on])
def col(c, y0, y1, b):
    for y in range(y0, y1+1): V[c[0], y, c[1]] = b
def step(c, d, n=1): return c[0]+d[0]*n, c[1]+d[1]*n
