"""CityGML(EPSG:6697 緯度,経度,標高)から建物・道路・土地利用を取り出し、軽いJSONにする。標準ライブラリのみ。"""
import glob, json, os, sys, collections
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = '{http://www.opengis.net/gml}'
loc = lambda e: e.tag.rsplit('}', 1)[-1]

def rings(e):
    """要素内の全ポリゴンを [[外周, 穴...], ...] で返す。座標は (緯度,経度,標高)"""
    out = []
    for p in e.iter(G + 'Polygon'):
        rs = []
        for tag in ('exterior', 'interior'):
            for x in p.findall(G + tag):
                for q in x.iter(G + 'posList'):
                    v = list(map(float, q.text.split()))
                    rs.append([v[i:i + 3] for i in range(0, len(v), 3)])
        if rs: out.append(rs)
    return out

def parse(path):
    kind = path.split('/')[-2]; mesh = os.path.basename(path)[:8]; out = []; srs = collections.Counter()
    tops = {'bldg': ('Building',), 'tran': ('Road', 'Railway', 'Track', 'Square'), 'luse': ('LandUse',)}[kind]
    for ev, e in ET.iterparse(path, events=('end',)):
        if 'srsName' in e.attrib: srs[e.attrib['srsName']] += 1
        n = loc(e)
        if n not in tops: continue
        d = {'id': e.get(G + 'id'), 'mesh': mesh, 'type': n}
        if kind == 'bldg':
            for c in e:
                m = loc(c)
                if m in ('measuredHeight', 'usage', 'class', 'storeysAboveGround', 'storeysBelowGround', 'name'): d[m] = (c.text or '').strip()
                elif m == 'lod0RoofEdge' or m == 'lod0FootPrint': d['foot'] = rings(c); d['foot_src'] = m
                elif m == 'lod1Solid':
                    r = rings(c); z = [p[2] for poly in r for p in poly[0]]
                    d['z0'], d['z1'] = min(z), max(z)
                    d['base'] = [poly for poly in r if all(abs(p[2] - d['z0']) < .001 for p in poly[0])]
                elif m == 'lod2Solid': d['lod2'] = True
            if not d.get('lod2'): d['lod2'] = any(loc(x) == 'lod2MultiSurface' for x in e.iter())
            for x in e.iter():
                if loc(x) in ('buildingStructureType', 'lod1HeightType', 'buildingID'): d[loc(x)] = x.text
        else:
            d['tags'] = sorted({loc(x) for x in e.iter()})
            for x in e.iter():
                if loc(x) in ('class', 'function', 'usage', 'orgLandUse', 'width', 'widthType', 'name', 'sectionType') and x.text: d.setdefault(loc(x), x.text.strip())
            d['poly'] = rings(e)
        out.append(d); e.clear()
    return kind, path, out, dict(srs)

if __name__ == '__main__':
    fs = [f for k in ('bldg', 'tran', 'luse') for f in glob.glob(f'{ROOT}/data/extracted/citygml/udx/{k}/*.gml')]
    fs.sort(key=os.path.getsize, reverse=True)
    res = collections.defaultdict(list); srs = collections.Counter()
    with ProcessPoolExecutor(6) as ex:
        for k, p, o, s in ex.map(parse, fs):
            res[k] += o; srs.update(s)
    for k, v in res.items():
        json.dump(v, open(f'{ROOT}/data/{k}.json', 'w'), ensure_ascii=False); print(k, len(v))
    print(dict(srs))
