"""data/figures/map.html を作る。先に source/citygml.py と source/analyze.py を実行しておく。"""
import base64, io, json, os
from fukuoka.source.geo import to_mc
from fukuoka.source.analyze import W, H
from PIL import Image
from fukuoka.paths import ASSETS, D, FIGURES
m = json.load(open(f'{D}/map_data.json'))
im = Image.frombytes('P', (W, H), open(f'{D}/ground.bin', 'rb').read())
im.putpalette([0, 0, 0, 80, 0, 0, 160, 0, 0, 240, 0, 0]); f = io.BytesIO(); im.save(f, 'PNG', optimize=True)
U = {'401': '業務施設', '402': '商業施設', '403': '宿泊施設', '404': '商業系複合施設', '411': '住宅', '412': '共同住宅', '413': '店舗等併用住宅', '414': '店舗等併用共同住宅', '415': '作業所併用住宅', '421': '官公庁施設', '422': '文教厚生施設', '431': '運輸倉庫施設', '441': '工場', '451': '農林漁業用施設', '452': '供給処理施設', '453': '防衛施設', '454': 'その他', '461': '不明'}
B = [[b['h'], b['mh'], b['fl'] if 0 < b['fl'] < 200 else 0, U.get(b['u'], '不明'), [[round(v) for p in r for v in p] for r in b['p']]] for b in m['b']]
rail = []
for x in json.load(open(f'{D}/extracted/related/40130_fukuoka-shi_city_2022_railway.geojson'))['features']:
    n = x['properties']['路線名']; k = 0 if '空港線' in n else 1 if '号線' in n else 2
    g = x['geometry']; ls = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    for l in ls:
        q = [to_mc(a[1], a[0]) for a in l]
        if any(-50 < a < W+50 and -50 < b < H+50 for a, b in q): rail.append([k, n, [round(v, 1) for p in q for v in p]])
AREAS = json.load(open(f'{ASSETS}/areas.json'))
out = open(f'{ASSETS}/map_template.html').read()
for k, v in dict(BLD=B, RAIL=rail, AREAS=AREAS, HIST=json.load(open(f'{D}/analysis.json'))['hist']).items():
    out = out.replace(f'/*{k}*/null', json.dumps(v, ensure_ascii=False, separators=(',', ':')))
out = out.replace('@@PNG@@', base64.b64encode(f.getvalue()).decode())
os.makedirs(f'{FIGURES}', exist_ok=True)
open(f'{FIGURES}/map.html', 'w').write(out); print('map.html', round(len(out)/1e6, 2), 'MB / 建物', len(B), '/ 線路', len(rail))
