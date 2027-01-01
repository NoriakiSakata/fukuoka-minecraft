"""福岡パルコの本館、増築部(西鉄福岡駅ビル)、新館。1936年に開いた旧岩田屋の本館を2010年に改装した建物で、2027年2月28日で営業を終える予定。
輪郭と高さは shape.py、外側は exterior.py、中は floors.py"""
from fukuoka.landmarks.parco import exterior as X
from fukuoka.landmarks.parco.floors import interior
from fukuoka.landmarks.parco.shape import MAIN, NEW, split
STATUS = [dict(name='福岡パルコ', level='partial', ids=(MAIN, NEW))]      # 作り込みの地図(render/progress.py)の記録

def parco(B, g):
    M, N, over = split(B); box = {(x, z) for x in range(2430, 2560) for z in range(595, 712)}
    taken = {c for b in B if b['id'][5:13] not in (MAIN, NEW) for c in b['cells']}; ground = box-taken
    X.base(M, N, over); L, K = interior(M, N, ground); X.roofs(M, N); X.dots(M, N); X.banner(M); X.emblem(M, N); X.glow(M, N); X.bridges(M, N, ground)
    return dict(parco=(2553, 1, 590, 62, -18), parco_in=(2506, 1, 611, 0, 0), parco_new=(2476, 1, 606, 110, -20), parco_bridge=(2482, 1, 652, 160, -20))
