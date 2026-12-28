"""待機場の馬5頭が、鞍つきで囲いの中にいるか、チェストと看板があるかを見る。使い方: horses.py <ポート>"""
import sys, time
from common import data, finish, start, tests
from fukuoka.world.horses import N, X0, Z0
s = start('horses', int(sys.argv[1])); ok = False
try:
    s.cmd('forceload add 4400 688 4456 785'); time.sleep(4); s.cmd('tick rate 200'); time.sleep(20); s.cmd('tick rate 20')
    n = len(s.log); s.cmd('execute as @e[tag=fukuoka_horse] run attribute @s movement_speed get'); time.sleep(1); speed = [l.split(' is ')[-1] for l in s.log[n:] if ' is ' in l]
    n = len(s.log); s.cmd('execute as @e[tag=fukuoka_horse] run data get entity @s equipment.saddle.id'); time.sleep(1); saddle = sum('minecraft:saddle' in l for l in s.log[n:])
    pen = tests(s, [f'entity @e[tag=fukuoka_horse,x={X0+1+4*i},y=1,z={Z0+1},dx=2,dy=1,dz=2]' for i in range(N)]); things = [data(s, 'block 4421 1 698', 'Items[0]'), data(s, 'block 4421 1 698', 'Items[26]'), data(s, 'block 4424 1 778', 'front_text.messages'), data(s, 'block 4422 1 698', 'front_text.messages')]
    print('速さ', speed, '鞍', saddle, '囲いの中', pen); print(things); ok = len(speed) == saddle == N and all(pen) and all(things)
finally: code = finish(s, 'horses', ok)
sys.exit(code)
