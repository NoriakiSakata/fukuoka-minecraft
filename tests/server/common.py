"""配布ZIPを試験用の場所に展開し、画面なしサーバーで開く部品"""
import os, re, shutil, zipfile
from fukuoka.paths import DIST, SERVER
from fukuoka.world.server import Server

def start(name, port):
    d = f'{SERVER}/run/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    with zipfile.ZipFile(f'{DIST}/fukuoka-1block-1m.zip') as z: z.extractall(d)
    os.rename(f'{d}/fukuoka-1block-1m', f'{d}/world')
    return Server(d, open(f'{SERVER}/java.txt').read().strip(), open(f'{SERVER}/classpath.txt').read().strip(), port)
def finish(s, name, ok):
    """止めて片付け、合否を返す"""
    bad = [l for l in s.log if re.search('ERROR|Exception', l)]; s.stop(); shutil.rmtree(f'{SERVER}/run/{name}'); print('エラー', bad[:3]); return 0 if ok and not bad else 1
def tests(s, cs):
    """execute if の結果を順に返す"""
    n = len(s.log)
    for c in cs: s.cmd('execute if '+c)
    s.cmd('list', 'players online'); return ['passed' in l for l in s.log[n:] if 'Test ' in l]
def data(s, target, path):
    n = len(s.log); s.cmd(f'data get {target} {path}', 'data: |No entity|ound no'); return [l.split('data: ')[-1] for l in s.log[n:] if 'data: ' in l]
