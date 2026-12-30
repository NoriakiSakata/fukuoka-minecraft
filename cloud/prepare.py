"""何もない環境(クラウドなど)で、街を作るのに要るものを公式の配布元からそろえる。使い方: python3 cloud/prepare.py
data/ に元データ(PLATEAU)、data/server/ にマイクラのサーバーとJava(Mojang)を置く。すでにあるものは取り直さない。
サーバーを動かすので、MinecraftのEULA(https://www.minecraft.net/eula)への同意が必要。"""
import hashlib, json, os, platform, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{ROOT}/src')
from fukuoka.paths import D, SERVER
from fukuoka.source.extract import WANT
VERSION = '26.4.1'
CMS = 'https://assets.cms.plateau.reearth.io/assets'
CITY = f'{CMS}/c5/263250-3d72-486d-8b76-f8c62aaaca03/40130_fukuoka-shi_city_2024_citygml_2_op/udx'
RAIL = f'{CMS}/f2/a129cd-809b-4198-b8c4-137fbaf5348f/40130_fukuoka-shi_city_2022_railway.geojson'
GAMES = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
JAVAS = 'https://piston-meta.mojang.com/v1/products/java-runtime/2ec0cc96c44e5a76b9c8b7c39df7210883d12871/all.json'

def get(url): return urllib.request.urlopen(url, timeout=120).read()
def save(url, out, sha1=None):
    if os.path.exists(out): return
    for n in range(3):
        try: b = get(url); break
        except OSError as e:
            if n == 2: raise SystemExit(f'取れません: {url}\n{e}\nクラウドなら、環境のネットワーク設定でこのドメインを許可してください。')
    if sha1 and hashlib.sha1(b).hexdigest() != sha1: raise SystemExit(f'中身が壊れています: {url}')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out+'.part', 'wb') as f: f.write(b)
    os.replace(out+'.part', out)
def every(jobs):
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: save(*j), jobs))

def plateau():
    every([(f'{CITY}/{w}', f'{D}/extracted/citygml/udx/{w}') for w in WANT]+[(RAIL, f'{D}/extracted/related/{os.path.basename(RAIL)}')])
def java(name):
    """そのマイクラの版に合うJavaを、Mojangの配布から取る"""
    arm = platform.machine() in ('arm64', 'aarch64')
    kind = {'Darwin': 'mac-os-arm64' if arm else 'mac-os', 'Linux': 'linux'}[platform.system()]
    if kind == 'linux' and arm: raise SystemExit('Linuxのarm64用のJavaは配布されていません')
    home = f'{SERVER}/java'; jobs = []; run = []
    for p, f in json.loads(get(json.loads(get(JAVAS))[kind][name][0]['manifest']['url']))['files'].items():
        if f['type'] == 'file':
            r = f['downloads']['raw']; jobs.append((r['url'], f'{home}/{p}', r['sha1']))
            if f['executable']: run.append(f'{home}/{p}')
    every(jobs)
    for p in run: os.chmod(p, 0o755)
    return next(p for p in run if p.endswith('/bin/java'))
def minecraft():
    v = json.loads(get(next(v['url'] for v in json.loads(get(GAMES))['versions'] if v['id'] == VERSION)))
    jar = v['downloads']['server']; save(jar['url'], f'{SERVER}/server.jar', jar['sha1']); j = java(v['javaVersion']['component'])
    # サーバーのjarは、初めて動かしたときに中の部品を取り出す。一緒に、検査で使うコマンドとブロックの一覧も作る
    subprocess.run([j, '-DbundlerMainClass=net.minecraft.data.Main', '-jar', 'server.jar', '--reports'], cwd=SERVER, check=True, stdout=subprocess.DEVNULL)
    jars = sorted(f'{d}/{f}' for top in ('versions', 'libraries') for d, _, fs in os.walk(f'{SERVER}/{top}') for f in fs if f.endswith('.jar'))
    for f in ('commands', 'blocks'): os.replace(f'{SERVER}/generated/reports/{f}.json', f'{SERVER}/{f}.json')
    open(f'{SERVER}/java.txt', 'w').write(j+'\n'); open(f'{SERVER}/classpath.txt', 'w').write(':'.join(jars)+'\n')

if __name__ == '__main__':
    print('地図データを取っています', flush=True); plateau()
    if all(os.path.exists(f'{SERVER}/{f}') for f in ('java.txt', 'classpath.txt', 'commands.json', 'blocks.json')): print('マイクラの準備はできています')
    else: print('マイクラのサーバーとJavaを取っています', flush=True); minecraft()
    print('準備ができました')
