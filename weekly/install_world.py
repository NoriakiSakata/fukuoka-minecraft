"""dist/ の配布ZIPを、確認用のワールドとしてマイクラに入れる(macOS)。使い方: python3 weekly/install_world.py 建物の名前
今あるワールドには触らない。同じ名前があれば、うしろに番号を付けて別に置く。"""
import os, re, shutil, sys, tempfile, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ZIP = f'{ROOT}/dist/fukuoka-1block-1m.zip'
SAVES = os.path.expanduser('~/Library/Application Support/minecraft/saves')
def main(name):
    if not re.fullmatch(r'[a-z0-9_-]+', name): raise SystemExit('名前は英小文字、数字、_ と - だけにしてください')
    if not os.path.isdir(SAVES): raise SystemExit(f'マイクラのsavesフォルダがありません: {SAVES}')
    if shutil.disk_usage(SAVES).free < 5e9: raise SystemExit('空き容量が5GBを切っています。ワールドは入れません')
    n = 1; out = f'{SAVES}/check-{name}'
    while os.path.exists(out): n += 1; out = f'{SAVES}/check-{name}-{n}'
    with tempfile.TemporaryDirectory(dir=f'{ROOT}/dist') as t:
        with zipfile.ZipFile(ZIP) as z: z.extractall(t)
        w = [d for d, _, f in os.walk(t) if 'level.dat' in f]
        if len(w) != 1: raise SystemExit(f'ワールドが見つかりません: {w}')
        shutil.move(w[0], out)
    print(os.path.basename(out))
if __name__ == '__main__': main(sys.argv[1])
