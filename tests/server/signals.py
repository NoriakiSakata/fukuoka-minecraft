"""信号機の灯り(額縁)が、決めた場所、向き、色で残っているかを見る。使い方: signals.py <ポート>"""
import json, sys, time
from common import finish, start, tests
from fukuoka.paths import D
F = json.load(open(f'{D}/street_expect.json'))['frames']; s = start('signals', int(sys.argv[1])); ok = False
try:
    for a in sorted({(x//16*16, z//16*16) for x, _, z, *_ in F}): s.cmd('forceload add %d %d' % a)
    time.sleep(6); s.cmd('tick rate 200'); time.sleep(8); s.cmd('tick rate 20')
    r = tests(s, [f'entity @e[type=glow_item_frame,tag=fukuoka_signal,x={x+.5},y={y+.5},z={z+.5},distance=..0.6,nbt={{Facing:{f}b,Item:{{id:"minecraft:{b}"}}}}]' for x, y, z, f, b in F])
    n = s.cmd('execute if entity @e[tag=fukuoka_signal]', 'Test '); print('灯り', len(F), '一致', sum(r), n, [p for p, k in zip(F, r) if not k][:4]); ok = len(r) == len(F) and all(r) and f'Count: {len(F)}' in n
finally: code = finish(s, 'signals', ok)
sys.exit(code)
