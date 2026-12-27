"""ダウンロードしたZIPから、必要なファイルだけを data/extracted に取り出す。使い方: python3 scripts/extract.py
data/ に次の2つを置いておく: 40130_fukuoka-shi_city_2024_citygml_2_op.zip / 40130_fukuoka-shi_2022_related.zip"""
import os, zipfile
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
CITY, REL = '40130_fukuoka-shi_city_2024_citygml_2_op.zip', '40130_fukuoka-shi_2022_related.zip'
MESH = '50302299 50302390 50302391 50302392 50302393 50303209 50303219 50303300 50303301 50303302 50303303 50303310 50303311 50303312 50303313'.split()
WANT = [f'{k}/{m}_{k}_6697_op.gml' for k in ('bldg', 'tran') for m in MESH]+[f'luse/{m}_luse_6697_op.gml' for m in ('503022', '503023', '503032', '503033')]

def take(z, name, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with z.open(name) as a, open(out, 'wb') as b:
        while c := a.read(1 << 22): b.write(c)
if __name__ == '__main__':
    with zipfile.ZipFile(f'{D}/{CITY}') as z:
        names = {n.split('udx/', 1)[1]: n for n in z.namelist() if 'udx/' in n}
        for w in WANT: take(z, names[w], f'{D}/extracted/citygml/udx/{w}')
    with zipfile.ZipFile(f'{D}/{REL}') as z:
        for n in z.namelist():
            if n.endswith('.geojson'): take(z, n, f'{D}/extracted/related/{os.path.basename(n)}')
    print('取り出したファイル', len(WANT), '個と関連データ')
