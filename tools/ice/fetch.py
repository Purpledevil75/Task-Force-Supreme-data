#!/usr/bin/env python3
"""Daily sea-ice edge and marginal ice zone from the U.S. National Ice Center (public, US government work).
Downloads the current daily MIZ shapefiles (Arctic pId=5, Antarctic pId=19), converts the lines to lon/lat
and writes ice/miz.json for the app:  {date, source, regions:{arctic:{date, lines:[{k, p:[[lon,lat],...]}]}, antarctic:{...}}}
  k = attribute values of the line (kept as given; the app tells ice edge from pack-ice boundary by them).
ICE_PROBE=1 also prints the archive contents, projection, fields and a few records of every product (and the weekly ones)."""
import io, json, os, sys, zipfile, urllib.request, datetime, hashlib
import shapefile                      # pyshp
from pyproj import CRS, Transformer

UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/task-force-supreme-data)'
URL = 'https://usicecenter.gov/File/DownloadCurrent?pId={}'
DAILY = {'arctic': 5, 'antarctic': 19}
WEEKLY = {'arctic': 26, 'antarctic': 30}
PROBE = os.environ.get('ICE_PROBE')
OUT = 'ice/miz.json'

def get(pid):
    req = urllib.request.Request(URL.format(pid), headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read(), r.headers.get('Content-Disposition', '')

def shp_from_zip(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()
    # nested zip (some products wrap the shapefile once more)
    if not any(n.lower().endswith('.shp') for n in names):
        for n in names:
            if n.lower().endswith('.zip'):
                return shp_from_zip(z.read(n))
    base = [n[:-4] for n in names if n.lower().endswith('.shp')]
    if not base: raise RuntimeError('no .shp in ' + ', '.join(names))
    b = base[0]
    rd = lambda ext: next((z.read(n) for n in names if n.lower() == (b + ext).lower()), None)
    prj = rd('.prj')
    r = shapefile.Reader(shp=io.BytesIO(rd('.shp')), shx=io.BytesIO(rd('.shx')), dbf=io.BytesIO(rd('.dbf')), encoding='latin1')
    return names, b, (prj.decode('latin1') if prj else ''), r

def to_lonlat(prj):
    if not prj: return None
    crs = CRS.from_wkt(prj)
    if crs.is_geographic: return None
    return Transformer.from_crs(crs, CRS.from_epsg(4326), always_xy=True)

def thin(pts, tol=0.004):
    """drop points closer than tol degrees to the previous kept one (keeps shape, cuts size)"""
    out = [pts[0]]
    for p in pts[1:-1]:
        if abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol: out.append(p)
    if len(pts) > 1: out.append(pts[-1])
    return out

def probe(name, pid):
    data, cd = get(pid)
    names, b, prj, r = shp_from_zip(data)
    print(f'== {name} pId={pid} {len(data)} bytes {cd}')
    print('   files:', names)
    print('   prj:', prj[:300])
    print('   shapeType:', r.shapeTypeName, 'records:', len(r))
    print('   fields:', [f[0] for f in r.fields[1:]])
    for i, rec in enumerate(r.iterShapeRecords()):
        if i >= 6: break
        print('   rec', i, list(rec.record), 'parts', len(rec.shape.parts), 'pts', len(rec.shape.points), rec.shape.points[:2])

def convert(pid):
    data, cd = get(pid)
    names, b, prj, r = shp_from_zip(data)
    tr = to_lonlat(prj)
    lines = []
    for sr in r.iterShapeRecords():
        pts, parts = sr.shape.points, list(sr.shape.parts) + [len(sr.shape.points)]
        k = [str(v).strip() for v in sr.record]
        for a, z in zip(parts[:-1], parts[1:]):
            seg = pts[a:z]
            if len(seg) < 2: continue
            if tr:
                xs, ys = tr.transform([p[0] for p in seg], [p[1] for p in seg])
                seg = list(zip(xs, ys))
            seg = [[round(((x + 540) % 360) - 180, 3), round(y, 3)] for x, y in seg]
            lines.append({'k': k, 'p': thin(seg)})
    # date from the archive name (…YYYYMMDD…) when present
    import re
    m = re.search(r'(20\d{6})', ' '.join(names) + ' ' + cd)
    d = datetime.datetime.strptime(m.group(1), '%Y%m%d').strftime('%Y-%m-%d') if m else None
    return {'date': d, 'fields': [f[0] for f in r.fields[1:]], 'file': b, 'lines': lines}

def main():
    if PROBE:
        for n, p in list(DAILY.items()) + [('weekly-' + k, v) for k, v in WEEKLY.items()]:
            try: probe(n, p)
            except Exception as e: print('!!', n, p, e)
    regions, errs = {}, []
    for n, p in DAILY.items():
        try: regions[n] = convert(p); print(n, regions[n]['date'], len(regions[n]['lines']), 'lines')
        except Exception as e: errs.append(f'{n}: {e}'); print('!!', n, e)
    old = None
    if os.path.exists(OUT):
        try: old = json.load(open(OUT))
        except Exception: old = None
    if old:   # keep the previous region when today's download failed
        for n in DAILY:
            if n not in regions and n in old.get('regions', {}): regions[n] = old['regions'][n]
    if not regions: print('nothing'); sys.exit(1)
    body = {'source': 'U.S. National Ice Center (USNIC) daily MIZ analysis — public domain', 'regions': regions}
    h = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()
    changed = not old or old.get('hash') != h
    body['hash'] = h
    body['updated'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ') if changed else old.get('updated')
    os.makedirs('ice', exist_ok=True)
    if changed: json.dump(body, open(OUT, 'w'), separators=(',', ':'))
    os.makedirs('tools/ice/out', exist_ok=True)
    json.dump({'changed': changed, 'errors': errs, 'size': os.path.getsize(OUT)}, open('tools/ice/out/summary.json', 'w'))
    print('changed', changed, 'size', os.path.getsize(OUT), 'errors', errs)

if __name__ == '__main__':
    main()
