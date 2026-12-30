"""信号機の灯り(1つにつき板 N 枚の block_display)が、決めた場所と色で残っているかを見る。使い方: signals.py <ポート>"""
import json, sys, time
from common import finish, start
from fukuoka.paths import D
from fukuoka.streets.signals import N
F = json.load(open(f'{D}/street_expect.json'))['frames']; s = start('signals', int(sys.argv[1])); ok = False
try:
    for a in sorted({(x//16*16, z//16*16) for x, _, z, *_ in F}): s.cmd('forceload add %d %d' % a)
    time.sleep(6); s.cmd('tick rate 200'); time.sleep(8); s.cmd('tick rate 20')
    OUT = {2: (0, -1), 3: (0, 1), 4: (-1, 0), 5: (1, 0)}; got = []
    for x, y, z, f, b in F:
        n = s.cmd(f'execute if entity @e[type=block_display,tag=fukuoka_signal,x={x+.5-OUT[f][0]*.5},y={y+.5},z={z+.5-OUT[f][1]*.5},distance=..0.1,nbt={{block_state:"minecraft:{b}"}}]', 'Test '); got.append(f'Count: {N}' in (n or ''))
    n = s.cmd('execute if entity @e[tag=fukuoka_signal]', 'Test '); print('灯り', len(F), '一致', sum(got), n, [p for p, k in zip(F, got) if not k][:4]); ok = all(got) and f'Count: {len(F)*N}' in n
finally: code = finish(s, 'signals', ok)
sys.exit(code)
