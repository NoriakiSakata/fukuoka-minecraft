"""エレベーターに乗せた物が運ばれ、2階と屋上で外へ出られるか、水がもれないかを見る。使い方: elevator.py <ポート>"""
import sys, time
from common import data, finish, start, tests
s = start('elevator', int(sys.argv[1])); ok = False
def pos(t): r = data(s, f'entity @e[tag={t},limit=1]', 'Pos'); return [round(float(v.strip(' []d')), 1) for v in r[0].split(',')] if r else None
def push(t, z): s.cmd('setblock 4490 70 %d repeating_command_block{auto:1b,Command:"execute as @e[tag=%s] run data modify entity @s Motion[0] set value -0.04d"}' % (z, t))      # 前へ歩く代わりに、西へ弱く押し続ける
def put(t, group, x, y, z): s.cmd(f'summon armor_stand {x} {y} {z}.0 {{Tags:["{t}","{group}"]}}')
try:
    s.cmd('forceload add 4440 752 4500 810'); time.sleep(5); s.cmd('gamerule command_block_output false', 'rule')
    for t, y, z in (('r1', 1, 779), ('r2', 1, 785)): put(t, 'roof', 4470.5, y, z)
    for t, y, z in (('g1', 56, 782), ('g2', 56, 788)): put(t, 'ground', 4470.5, y, z)
    time.sleep(12); top, low = [pos('r1'), pos('r2')], [pos('g1'), pos('g2')]; push('roof', 775); time.sleep(6); out = [pos('r1'), pos('r2')]; print('屋上に着いた所', top, '1階に着いた所', low, '屋上で押したあと', out)
    for t, y, z in (('u1', 3, 779), ('u2', 3, 785), ('d1', 50, 782), ('d2', 50, 788)): put(t, 'two', 4469.3, y, z)
    push('two', 777); time.sleep(14); two = [pos(t) for t in ('u1', 'u2', 'd1', 'd2')]; print('2階で押したあと', two)
    leak = sum(tests(s, [f'block 4467 {y} {z} water' for y in (1, 2, 10, 11, 57, 58) for z in (778, 779, 781, 782, 784, 785, 787, 788)])); print('水もれ', leak)
    ok = all(p and p[1] > 57 for p in top) and all(p and p[1] < 3 for p in low) and all(p and p[0] < 4467 and p[1] == 57 for p in out) and all(p and p[0] < 4467 and p[1] == 10 for p in two) and leak == 0
finally: code = finish(s, 'elevator', ok)
sys.exit(code)
