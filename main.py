"""福岡の街を作るプログラムの入口。

  python3 main.py build [名前…]        データパックを作る。名前: source city subway street landmark board
                                       名前なしなら、必要なものを順に全部作る
  python3 main.py check                データパックをマイクラなしで検査する
  python3 main.py pack                 サーバーで街を建てて、配布ZIPを作る
  python3 main.py check server         配布ZIPをサーバーで開いて検査する
  python3 main.py render               立体図、間取り図、地図を描く
  python3 main.py view <フォルダ> [名前…]   人の目の高さなどから見た予想図を描く
  python3 main.py progress             どこまで作り込んだかの地図を assets/progress.png に描く(build landmark のあとは自動)
  python3 main.py map <ワールド>         案内板の地図を、今の街に合わせて描き直す
"""
import os, shutil, subprocess, sys, time
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{ROOT}/src')
from fukuoka.paths import D, DIST, FIGURES, SERVER

BUILD = {'source': ('source.extract', 'source.citygml', 'source.lod2', 'source.analyze'), 'city': ('city.build',),
         'subway': ('subway.plan', 'subway.build'), 'street': ('streets.build',), 'landmark': ('landmarks.build',), 'board': ('render.board_labels',)}
REPORTS = [f'{SERVER}/commands.json', f'{SERVER}/blocks.json']
CHECK = {'街': ['city', *REPORTS, f'{D}/city_points.json'], '地下鉄': ['subway', *REPORTS], '通り': ['street', *REPORTS], 'ランドマーク': ['landmark', *REPORTS]}
SERVER_CHECK = {'駅の中': ['blocks', 'inner', '25753'], '駅の周り': ['blocks', 'around', '25754'], '通り': ['blocks', 'street', '25756'], '大濠公園': ['blocks', 'ohori', '25757'], 'キャナルシティ': ['blocks', 'canal', '25758'], '赤煉瓦文化館': ['blocks', 'akarenga', '25759'], '赤煉瓦の周り': ['blocks', 'town', '25761'], 'アクロス福岡': ['blocks', 'acros', '25762'], '市役所の周り': ['blocks', 'cityhall', '25764'], '福岡パルコ': ['blocks', 'parco', '25765'], 'エレベーター': ['elevator', '25755'], '馬': ['horses', '25752'], '信号機': ['signals', '25760'],
                '地下鉄(前半)': ['subway_ride', '25781', '0', '4'], '地下鉄(後半)': ['subway_ride', '25782', '4', '8']}

def command(a): return [sys.executable, *a]
def module(name): return ['-m', f'fukuoka.{name}']
def env(): return dict(os.environ, PYTHONPATH=f'{ROOT}/src')
def run(*a):
    """1つずつ別のプロセスで動かす。前の処理の状態を次に持ち込まないため"""
    r = subprocess.run(command(a), cwd=ROOT, env=env()).returncode
    if r: raise SystemExit(r)
def together(jobs, width):
    """同時に動かし、終わったものから結果を出す。1つでも失敗したら失敗にする"""
    left = list(jobs.items()); live = {}; bad = []
    while left or live:
        while left and len(live) < width:
            n, a = left.pop(0); live[n] = subprocess.Popen(command(a), cwd=ROOT, env=env(), stdout=open(log(n), 'w'), stderr=subprocess.STDOUT)
        for n, p in list(live.items()):
            if p.poll() is None: continue
            del live[n]; print(f'== {n}: {"合格" if p.returncode == 0 else "失敗"}\n{open(log(n)).read().rstrip()}', flush=True)
            if p.returncode: bad.append(n)
        time.sleep(.2)
    print('失敗: '+'、'.join(bad) if bad else 'すべて合格')
    if bad: raise SystemExit(1)
def log(n): os.makedirs(f'{D}/logs', exist_ok=True); return f'{D}/logs/{n}.txt'
def need(files, why):
    lost = [f for f in files if not os.path.exists(f)]
    if lost: raise SystemExit(why+'\n足りないもの: '+'、'.join(os.path.relpath(f, ROOT) for f in lost))

def build(names):
    wrong = [n for n in names if n not in BUILD]
    if wrong: raise SystemExit(f'名前が違います: {" ".join(wrong)}(使えるのは {" ".join(BUILD)})')
    if not names:
        ready = all(os.path.exists(f'{D}/{n}.json') for n in ('bldg', 'tran', 'luse', 'lod2_landmarks', 'analysis', 'map_data'))
        names = ([] if ready else ['source'])+['city', 'subway', 'street', 'landmark', 'board']
    for n in names:
        for m in BUILD[n]: print('--', m, flush=True); run(*module(m))
    if 'landmark' in names: run(*module('render.progress'), '--if-changed')      # 記録が変わったら、作り込みの地図も描き直す
def check(a):
    if a not in ([], ['server']): raise SystemExit(__doc__)
    if a:
        need([f'{SERVER}/java.txt', f'{SERVER}/classpath.txt', f'{DIST}/fukuoka-1block-1m.zip'], '準備は docs/build.md を見てください。')
        together({n: [f'tests/server/{x[0]}.py', *x[1:]] for n, x in SERVER_CHECK.items()}, 4); run('tests/scan_zip.py')
    else:
        need(REPORTS, '準備は docs/build.md を見てください。'); os.makedirs(FIGURES, exist_ok=True)
        together({n: [f'tests/check_{x[0]}.py', *x[1:]] for n, x in CHECK.items()} | {'改札': [*module('render.floormap'), f'{FIGURES}/floormap.png']}, 4)
def pack():
    need([f'{SERVER}/java.txt', f'{SERVER}/classpath.txt'], '準備は docs/build.md を見てください。')
    d = f'{SERVER}/new'; shutil.rmtree(d, ignore_errors=True)
    run(*module('world.build'), d, open(f'{SERVER}/java.txt').read().strip(), f'{SERVER}/classpath.txt'); run(*module('world.pack'), f'{d}/world')
def render():
    os.makedirs(FIGURES, exist_ok=True)
    together({'立体図': module('render.landmark'), '地下鉄の駅': module('render.subway'), '間取り図': [*module('render.floormap'), f'{FIGURES}/floormap.png'], '地図': module('render.map')}, 4)

def main(a):
    if not a: raise SystemExit(__doc__)
    c, a = a[0], a[1:]
    if c == 'build': build(a)
    elif c == 'check': check(a)
    elif c == 'pack' and not a: pack()
    elif c == 'render' and not a: render()
    elif c == 'progress' and not a: run(*module('render.progress'))
    elif c == 'view' and a: os.makedirs(a[0], exist_ok=True); run(*module('render.look'), os.path.abspath(a[0]), *a[1:])
    elif c == 'map' and len(a) == 1: run(*module('world.update_map'), os.path.abspath(a[0]))
    else: raise SystemExit(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
