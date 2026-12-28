"""完成済みの街のワールドを、画面なしサーバーで作る。使い方:
  python3 scripts/build_world.py <作業フォルダ> <javaの場所> <クラスパスを書いたファイル>
作業フォルダには新しいワールドだけを作る。サーバーの起動にはMinecraftのEULAへの同意が必要。"""
import json, os, queue, re, shutil, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_board, build_horses, update_map
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = ('city', 'subway', 'landmark')
SPAWN = (4428, 1, 782)                        # 博多駅の正面。道路の案内板を向いて始まる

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

def main(d, java, cpfile):
    if os.path.exists(d): raise SystemExit(f'{d} はすでにあります。新しい場所を指定してください')
    os.makedirs(f'{d}/world/datapacks'); T = time.time()
    for p in PACKS: shutil.copy(f'{ROOT}/datapacks/fukuoka_{p}.zip', f'{d}/world/datapacks/')
    s = Server(d, java, open(cpfile).read().strip())
    try:
        print(next((l.split(': ', 1)[-1] for l in s.log if 'server version' in l), ''), flush=True)
        for p in PACKS:
            s.cmd(f'function fukuoka:{p}/start'); time.sleep(2); e = time.time()+900
            while s.score('#busy') != 0:
                if time.time() > e: raise SystemExit(f'{p} が終わりません')
                time.sleep(1)
            print(p, '完成 %.0f秒' % (time.time()-T), s.cmd('forceload query', 'orce loaded'), flush=True)
        # 遊び始めの状態を整える。敵も動物も自然には湧かない
        for c in ('gamerule spawn_monsters false', 'gamerule spawn_mobs false', 'gamerule spawn_patrols false', 'gamerule spawn_phantoms false', 'gamerule spawn_wandering_traders false', 'gamerule respawn_radius 0',
                  'time set 1000', 'weather clear', f'setworldspawn {SPAWN[0]} {SPAWN[1]} {SPAWN[2]} 90 -10', 'kill @e[type=!player]', 'scoreboard objectives remove fukuoka', *(f'datapack disable "file/fukuoka_{p}.zip"' for p in PACKS)):
            print(c, '→', s.cmd(c, r'INFO\]', 15), flush=True)
        s.cmd('forceload add '+build_board.AREA); time.sleep(3)
        for c in build_board.commands(): s.cmd(c)
        for v in build_horses.AREA: s.cmd('forceload add %d %d %d %d' % v)
        time.sleep(3)
        for c in build_horses.commands(): s.cmd(c)
        print('馬', s.cmd('execute if entity @e[tag=fukuoka_horse]', 'Test '), flush=True)
        print('案内板の額縁', s.cmd('execute if entity @e[tag=fukuoka_board]', 'Test '), flush=True); s.cmd('forceload remove all')
        s.cmd('save-all flush', 'Saved the game', 120); bad = [l for l in s.log if re.search('ERROR|Exception|Incorrect|Unknown|<--', l)]; print('エラーの記録', len(bad), bad[:3])
    finally: s.stop()
    im, _ = update_map.draw(f'{d}/world'); im.save(f'{ROOT}/images/board.png'); build_board.write_maps(f'{d}/world', im)      # できた街を読んで地図を描く
    print('%.0f秒' % (time.time()-T), subprocess.run(['du', '-sm', f'{d}/world'], capture_output=True, text=True).stdout.split()[0], 'MB')
if __name__ == '__main__': main(*sys.argv[1:4])
