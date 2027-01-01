"""予想図のための、1マスより小さいブロックの形。(x0, y0, z0, x1, y1, z1) の箱の並びで返す。1マスまるごとの物は None"""
SIDES = {'west': (0, 0, .5, 1), 'east': (.5, 0, 1, 1), 'north': (0, 0, 1, .5), 'south': (0, .5, 1, 1)}      # stairsの高い側
def state(b):
    n, _, s = b.partition('['); return n, dict(kv.split('=') for kv in s.rstrip(']').split(',') if kv)
def shape(b):
    n, s = state(b)
    if n.startswith('lens_'): a, c, d, e = {'4': (.75, .25, 1, .75), '5': (0, .25, .25, .75), '2': (.25, .75, .75, 1), '3': (.25, 0, .75, .25)}[s['face']]; return ((a, .25, c, d, .75, e),)      # 信号機の灯り
    if n.endswith('_slab') and s.get('type') != 'double': return ((0, .5, 0, 1, 1, 1),) if s.get('type') == 'top' else ((0, 0, 0, 1, .5, 1),)
    if n.endswith('_stairs') and 'facing' in s:
        a, c, d, e = SIDES[s['facing']]; top = s.get('half') == 'top'
        return ((0, .5 if top else 0, 0, 1, 1 if top else .5, 1), (a, 0 if top else .5, c, d, .5 if top else 1, e))
    if n.endswith('_shelf') and 'facing' in s: return ({'north': (0, 0, .69, 1, 1, 1), 'south': (0, 0, 0, 1, 1, .31), 'east': (0, 0, 0, .31, 1, 1), 'west': (.69, 0, 0, 1, 1, 1)}[s['facing']],)
    if n in ('cake', 'candle_cake'): return ((.06, 0, .06, .94, .5, .94),)
    if n.endswith('_carpet'): return ((0, 0, 0, 1, .07, 1),)
    if n.endswith('_trapdoor'):
        if s.get('open') == 'true': return ({'north': (0, 0, .82, 1, 1, 1), 'south': (0, 0, 0, 1, 1, .18), 'east': (0, 0, 0, .18, 1, 1), 'west': (.82, 0, 0, 1, 1, 1)}[s['facing']],)
        return ((0, .82, 0, 1, 1, 1),) if s.get('half') == 'top' else ((0, 0, 0, 1, .18, 1),)
    if n.endswith('_door'): return ({'north': (0, 0, .82, 1, 1, 1), 'south': (0, 0, 0, 1, 1, .18), 'east': (0, 0, 0, .18, 1, 1), 'west': (.82, 0, 0, 1, 1, 1)}[s['facing']],)
    if n.endswith('lightning_rod') or n.endswith('_chain'): return ((.44, 0, .44, .56, 1, .56),)
    if n.endswith('lantern') and n != 'sea_lantern': return ((.31, .06 if s.get('hanging') == 'true' else 0, .31, .69, .55, .69),)
    if n.startswith('potted') or n == 'flower_pot': return ((.3, 0, .3, .7, .8, .7),)
    for tail, w, h in (('_wall', .25, .32), ('_fence', .375, .44), ('_pane', .44, .44), ('_bars', .44, .44)):
        if n.endswith(tail) and s:
            o = [(w, 0, w, 1-w, 1, 1-w)] if tail in ('_wall', '_fence') and s.get('up') != 'false' else []; t = 1 if tail != '_wall' else None
            for d, (a, c, e, f) in dict(west=(0, h, .5, 1-h), east=(.5, h, 1, 1-h), north=(h, 0, 1-h, .5), south=(h, .5, 1-h, 1)).items():
                v = s.get(d)
                if v in ('true', 'low', 'tall'): o.append((a, 0, c, e, t or (1 if v == 'tall' else .87), f))
            return tuple(o) or ((w, 0, w, 1-w, 1, 1-w),)
    return None
def hit(boxes, o, d):
    """マスの中の座標oから向きdへ進む線が、最初に当たる箱。(距離, 当たった面の軸)か None"""
    best = None
    for b in boxes:
        t0, t1, ax = 0, 9, -1
        for i in range(3):
            if abs(d[i]) < 1e-9:
                if not b[i] <= o[i] <= b[i+3]: break
                continue
            p, q = (b[i]-o[i])/d[i], (b[i+3]-o[i])/d[i]
            if p > q: p, q = q, p
            if p > t0: t0, ax = p, i
            t1 = min(t1, q)
            if t0 > t1: break
        else:
            if best is None or t0 < best[0]: best = t0, ax
    return best
