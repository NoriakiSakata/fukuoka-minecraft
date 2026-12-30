"""完成済みの街のワールドを、画面なしサーバーで作る。使い方:
  python3 -m fukuoka.world.build <作業フォルダ> <javaの場所> <クラスパスを書いたファイル>
作業フォルダには新しいワールドだけを作る。サーバーの起動にはMinecraftのEULAへの同意が必要。"""
import os, re, shutil, subprocess, sys, time
from fukuoka.paths import ASSETS, PACKS
from fukuoka.world import board, horses, update_map
from fukuoka.world.server import Server
ORDER = ('city', 'subway', 'street', 'landmark')
SPAWN = (4428, 1, 782)                        # 博多駅の正面。道路の案内板を向いて始まる

def main(d, java, cpfile):
    if os.path.exists(d): raise SystemExit(f'{d} はすでにあります。新しい場所を指定してください')
    os.makedirs(f'{d}/world/datapacks'); T = time.time()
    for p in ORDER: shutil.copy(f'{PACKS}/fukuoka_{p}.zip', f'{d}/world/datapacks/')
    s = Server(d, java, open(cpfile).read().strip())
    try:
        print(next((l.split(': ', 1)[-1] for l in s.log if 'server version' in l), ''), flush=True)
        for p in ORDER:
            s.cmd(f'function fukuoka:{p}/start'); time.sleep(2); e = time.time()+900
            while s.score('#busy') != 0:
                if time.time() > e: raise SystemExit(f'{p} が終わりません')
                time.sleep(1)
            print(p, '完成 %.0f秒' % (time.time()-T), s.cmd('forceload query', 'orce loaded'), flush=True)
        # 遊び始めの状態を整える。敵も動物も自然には湧かない
        for c in ('gamerule spawn_monsters false', 'gamerule spawn_mobs false', 'gamerule spawn_patrols false', 'gamerule spawn_phantoms false', 'gamerule spawn_wandering_traders false', 'gamerule respawn_radius 0',
                  'time set 1000', 'weather clear', f'setworldspawn {SPAWN[0]} {SPAWN[1]} {SPAWN[2]} 78 -10', 'kill @e[type=!player,tag=!fukuoka_signal]', 'scoreboard objectives remove fukuoka', *(f'datapack disable "file/fukuoka_{p}.zip"' for p in ORDER)):
            print(c, '→', s.cmd(c, r'INFO\]', 15), flush=True)
        s.cmd('forceload add '+board.AREA); time.sleep(3)
        for c in board.commands(): s.cmd(c)
        for v in horses.AREA: s.cmd('forceload add %d %d %d %d' % v)
        time.sleep(3)
        for c in horses.commands(): s.cmd(c)
        print('馬', s.cmd('execute if entity @e[tag=fukuoka_horse]', 'Test '), flush=True)
        print('案内板の額縁', s.cmd('execute if entity @e[tag=fukuoka_board]', 'Test '), flush=True); s.cmd('forceload remove all')
        s.cmd('save-all flush', 'Saved the game', 120); bad = [l for l in s.log if re.search('ERROR|Exception|Incorrect|Unknown|Serialization|<--', l)]; print('エラーの記録', len(bad), bad[:3])
    finally: s.stop()
    im, _ = update_map.draw(f'{d}/world'); im.save(f'{ASSETS}/board.png'); board.write_maps(f'{d}/world', im)      # できた街を読んで地図を描く
    print('%.0f秒' % (time.time()-T), subprocess.run(['du', '-sm', f'{d}/world'], capture_output=True, text=True).stdout.split()[0], 'MB')
if __name__ == '__main__': main(*sys.argv[1:4])
