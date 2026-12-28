"""画面なしのサーバーを起動して、コマンドを送る部品。新しいワールドは更地で始まる"""
import json, queue, re, subprocess, threading, time

class Server:
    def __init__(s, d, java, cp, port=25721):
        open(f'{d}/eula.txt', 'w').write('eula=true\n'); s.log = []; s.q = queue.Queue()
        layers = [{'block': 'minecraft:'+b, 'height': h} for b, h in (('bedrock', 1), ('stone', 60), ('dirt', 3), ('grass_block', 1))]
        gen = json.dumps({'layers': layers, 'biome': 'minecraft:plains', 'lakes': False, 'features': False, 'structure_overrides': []})
        open(f'{d}/server.properties', 'w').write(f'server-ip=127.0.0.1\nserver-port={port}\nonline-mode=true\nwhite-list=true\nenforce-whitelist=true\nenable-status=false\nenable-rcon=false\nenable-query=false\nmanagement-server-enabled=false\nlevel-name=world\nlevel-type=minecraft\\:flat\n'
            f'generator-settings={gen}\ngenerate-structures=false\ngamemode=creative\ndifficulty=peaceful\nview-distance=4\nsimulation-distance=4\npause-when-empty-seconds=0\nmax-tick-time=-1\n')
        s.p = subprocess.Popen([java, '-Xmx2G', '-cp', cp, 'net.minecraft.server.Main', '--nogui'], cwd=d, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        threading.Thread(target=s.read, daemon=True).start()
        if not s.wait(r'Done \(', 120): raise SystemExit('起動できません\n'+'\n'.join(s.log[-15:]))
    def read(s):
        for l in s.p.stdout: s.log.append(l.rstrip()); s.q.put(l.rstrip())
    def wait(s, pat, t):
        e = time.time()+t
        while time.time() < e and s.p.poll() is None:
            try: l = s.q.get(timeout=.2)
            except queue.Empty: continue
            if re.search(pat, l): return l
    def cmd(s, c, pat=None, t=60):
        s.p.stdin.write(c+'\n'); s.p.stdin.flush()
        r = s.wait(pat, t) if pat else None; return r.split(': ', 2)[-1] if r else None
    def score(s, n):
        m = re.search(r'has (-?\d+)', s.cmd(f'scoreboard players get {n} fukuoka', re.escape(n)+'|Unknown') or ''); return int(m[1]) if m else None
    def stop(s):
        if s.p.poll() is None: s.cmd('stop'); s.p.wait(120)
