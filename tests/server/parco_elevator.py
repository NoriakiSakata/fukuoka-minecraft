"""福岡パルコの本館と新館のエレベーターで、物が運ばれ、いちばん上と途中の階で外へ出られるか、水がもれないかを見る。使い方: parco_elevator.py <ポート>"""
import sys, time
from common import data, finish, start, tests
from fukuoka.landmarks.parco.shape import FLOORS, NEW_FLOORS, at
CARS = dict(main=(at(8, 26.9), FLOORS, lambda o, a, b: (o[0]-b, o[1]+a), 0), new=(at(-30.6, 12.7), NEW_FLOORS[1:], lambda o, a, b: (o[0]+a, o[1]-b), 2))      # 位置は parco/floors.py の elevator と同じ
s = start('parco_elevator', int(sys.argv[1])); ok = False
def pos(t): r = data(s, f'entity @e[tag={t},limit=1]', 'Pos'); return [round(float(v.strip(' []d')), 1) for v in r[0].split(',')] if r else None
try:
    s.cmd('forceload add 2430 590 2530 690'); time.sleep(5); s.cmd('gamerule command_block_output false', 'rule'); leak = 0; bad = []
    def put(t, g, k, a, y): o, _, f, _ = CARS[k]; x, z = f(o, a, 1); s.cmd(f'summon armor_stand {x+.5} {y} {z+.5} {{Tags:["{t}","{g}{k}"]}}')
    def push(g, k, n): s.cmd('setblock %d 120 600 repeating_command_block{auto:1b,Command:"execute as @e[tag=%s%s] run data modify entity @s Motion[%d] set value 0.04d"}' % (2500+n, g, k, CARS[k][3]))      # 前へ歩く代わりに、扉のほうへ弱く押し続ける
    for k, (o, F, _, _) in CARS.items(): put('up'+k, 'top', k, 1, F[0]+1); put('dn'+k, 'low', k, 4, F[-1])
    time.sleep(14); R = {t+k: pos(t+k) for k in CARS for t in ('up', 'dn')}; print('運ばれた所', R)
    for n, k in enumerate(CARS): push('top', k, n); push('mid', k, n+4)
    for k, (o, F, _, _) in CARS.items():
        for i, y in enumerate(F[1:-1]): put(f'm{i}{k}', 'mid', k, 1, y-2); put(f'n{i}{k}', 'mid', k, 4, y+4)
    time.sleep(16)
    for k, (o, F, f, ax) in CARS.items():
        front = (o[0], o[1])[0 if ax == 0 else 1]+1; T = pos('up'+k); M = {t: pos(t) for i in range(len(F)-2) for t in (f'm{i}{k}', f'n{i}{k}')}; print(k, 'いちばん上', T, '途中の階', M)
        if not (R['up'+k] and R['up'+k][1] > F[-1] and R['dn'+k] and R['dn'+k][1] < F[0]+3): bad.append((k, '運ばれない'))
        for t, p in {'up'+k: T, **M}.items():
            if not (p and p[ax] >= front and p[1]-1 in F): bad.append((t, p, '外へ出られない'))
        leak += sum(tests(s, [f'block {f(o, a, b)[0]} {y+q} {f(o, a, b)[1]} water' for y in F for q in (1, 2) for a in (1, 2, 4, 5) for b in (0, -1)]))
    print('水もれ', leak, '問題', bad); ok = not bad and leak == 0
finally: code = finish(s, 'parco_elevator', ok)
sys.exit(code)
