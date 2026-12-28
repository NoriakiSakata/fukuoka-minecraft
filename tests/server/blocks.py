"""駅の中か周りで、置いたブロックが計画どおりか5,000か所ずつ調べる。使い方: blocks.py <inner|around> <ポート>"""
import json, random, sys, time
from common import finish, start, tests
from fukuoka.paths import D
kind, port = sys.argv[1], int(sys.argv[2])
E = json.load(open(f'{D}/landmark_expect.json'))['blocks']
if kind == 'inner': A = [b for b in E if 4460 <= b[0] <= 4626 and 700 <= b[2] <= 895 and 0 <= b[1] <= 25]; areas = ['4448 688 4639 911']
else:
    A = [b for b in E if 4205 <= b[0] <= 4790 and 520 <= b[2] <= 1000 and 0 <= b[1] <= 65 and not (4440 <= b[0] <= 4630 and 600 <= b[2] <= 890)]
    areas = [f'{x} 512 {min(x+127, 4799)} 1007' for x in range(4192, 4800, 128)]
frag = [b for b in A if any(k in b[3] for k in ('sign', 'carpet', 'slab', 'potted', 'stairs', 'bars', 'rail'))]; random.seed(3)      # 壊れやすい物を多めに見る
q = random.sample(frag, min(2500, len(frag)))+random.sample([b for b in A if b[3] != 'air'], 2500); s = start(kind, port); ok = False
try:
    for a in areas: s.cmd('forceload add '+a)
    time.sleep(6); s.cmd('tick rate 200'); time.sleep(8); s.cmd('tick rate 20')
    r = tests(s, [f'block {x} {y} {z} minecraft:{b}' for x, y, z, b in q]); drop = s.cmd('execute if entity @e[type=item]', 'Test ')
    print('調べた所', len(r), '一致', sum(r), [p for p, k in zip(q, r) if not k][:6], '落ちた物', drop); ok = len(r) == len(q) and all(r) and 'failed' in drop
finally: code = finish(s, kind, ok)
sys.exit(code)
