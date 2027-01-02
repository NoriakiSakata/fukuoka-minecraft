"""新天町商店街。1946年に開いた、屋根のある商店街。2027年2月14日の感謝セレモニーのあと、建てかえのために店が順に移る。
輪郭と高さは shape.py、店の並びと中身は stores.py、通りは arcade.py、大屋根と時計塔は dome.py、社員食堂は canteen.py。地下街は作っていない"""
from fukuoka.landmarks.common import V
from fukuoka.landmarks.shintencho import arcade as A, dome as D, stores
from fukuoka.landmarks.shintencho.canteen import canteen
from fukuoka.landmarks.shintencho.shape import ALL, EAST, at
STATUS = [dict(name='新天町', level='partial', ids=ALL)]      # 作り込みの地図(render/progress.py)の記録
def shintencho(B, g):
    by = {b['id'][5:13]: b for b in B if b['id'][5:13] in ALL}; near = {c for b in B if b['id'][5:13] not in ALL for c in b['cells']}
    A.blocks(by); L, opened = A.ground(by); A.doors(L); A.street(L, opened); A.fronts(L, by); D.plaza(opened, L); D.roof(opened); A.canopy(L); A.wagons(L, opened); A.furnish(L); A.glow(L, opened); A.stall(L); canteen(by); stores.unregister(); D.clock(by); A.parking(by[EAST[0]]['cells'], by[EAST[0]]['h'])
    for k in [k for k in V if (k[0], k[2]) in near]: del V[k]
    p = lambda u, v, y, r, t: (*[(a := at(u, v))[0], y, a[1]], r, t)
    return dict(shintencho=p(80, -24, 1, 20, -14), shintencho_clock=p(82, 10.6, 1, 90, -28), shintencho_kita=p(118, -3.7, 1, 105, 0), shintencho_minami=p(2, 25, 1, -75, 0), shintencho_canteen=p(8, 33, 8, -60, 8))
