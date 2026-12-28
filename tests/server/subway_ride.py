"""トロッコに豚を乗せて走らせ、各駅で止まるか見る。使い方: subway_ride.py <ポート> <始まりの番号> <終わりの番号>"""
import json, re, sys, time
from common import finish, start, tests
from fukuoka.paths import D
name = 'ride'+sys.argv[2]; T = time.time(); good = False; E = json.load(open(f'{D}/subway_expect.json'))
say = lambda *a: print('%4.0f秒' % (time.time()-T), *a, flush=True)
s = start(name, int(sys.argv[1]))
try:
    A,B=map(int, sys.argv[2:4]);st=E['stop'];pi={tuple(p):i for i,p in enumerate(map(tuple,E['path']))};st.sort(key=lambda a:pi[a[0],a[1]])
    need=[(x,0,z) for x,z in E['path']]+[b for b in E['blocks']];ch={(p[0]//16,p[2]//16) for p in need}
    for i,j in ch: s.cmd(f'forceload add {i*16} {j*16}')
    time.sleep(5);say('読み込み',all(tests(s, [f'loaded {i*16} 0 {j*16}' for i,j in ch])),len(ch),'チャンク')
    def pos():
        m=re.search(r'\[(.*)\]',s.cmd('data get entity @e[type=minecart,limit=1] Pos','has the following|No entity') or '');return [float(v.strip(' d')) for v in m[1].split(',')] if m else None
    def press(x,y,z): s.cmd(f'setblock {x} {y} {z} oak_button[face=floor,facing=east,powered=false]');s.cmd(f'summon arrow {x+.5} {y+.1} {z+.5} {{NoGravity:1b,Motion:[0.0,0.0,0.0]}}');time.sleep(.25);s.cmd('kill @e[type=arrow]')
    x,z,k,t=st[A];press(x,-18,z+t);time.sleep(1);say('呼ぶ',k,pos());s.cmd(f'summon pig {x} -18 {z} {{Silent:1b}}');say(s.cmd('ride @e[type=pig,limit=1] mount @e[type=minecart,limit=1]','rid|mount|Could'));s.cmd('tick rate 200')
    for m in range(A+1,B+1):
        x,z,k,t=st[(m-1)%8];nx,nz,nk,nt=st[m%8];press(x,-19,z-t);time.sleep(.8);old=None;same=0;ok=False;e=time.time()+70
        while time.time()<e:
            p=pos()
            if not p: break
            if old and abs(p[0]-old[0])+abs(p[2]-old[2])<.02:
                same+=1
                if same==2: ok=abs(p[0]-nx-.5)<=2.6 and int(p[2]//1)==nz;break
            else: same=0
            old=p;time.sleep(.3)
        say(k,'→',nk,'停車',ok,p)
        if not ok: break
    good = ok; say('乗ったまま',s.cmd('execute as @e[type=pig] on vehicle if entity @s[type=minecart]','Test'))
finally: code = finish(s, name, good)
sys.exit(code)
