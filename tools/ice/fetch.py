#!/usr/bin/env python3
"""Daily sea-ice edge and marginal ice zone from the U.S. National Ice Center (public, US government work).
Downloads the current daily MIZ shapefiles (Arctic pId=5, Antarctic pId=19), converts the lines to lon/lat
and writes ice/miz.json for the app:  {source, updated, regions:{arctic:{date, polys:[{c, r:[[lon,lat,lon,lat,...], ...]}]}, antarctic:{...}}}
  c = 'm' marginal ice zone (1-8/10, USNIC code CT18) or 'p' pack ice (8-10/10, CT81); rings simplified to ~1.5 km, even-odd rule.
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

def dp(pts, tol):
    """Douglas-Peucker in degrees (lon scaled by cos lat), iterative"""
    if len(pts) < 3: return pts
    import math
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a]; bx, by = pts[b]; c = math.cos(math.radians((ay + by) / 2))
        dx, dy = (bx - ax) * c, by - ay; L = math.hypot(dx, dy); best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = (pts[i][0] - ax) * c, pts[i][1] - ay
            d = abs(px * dy - py * dx) / L if L > 0 else math.hypot(px, py)
            if d > best: best, bi = d, i
        if best > tol: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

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

CODE = {'CT18': 'm', 'CT81': 'p'}   # m = marginal ice zone 1-8/10, p = pack ice 8-10/10

def convert(pid, tol=0.015):
    data, cd = get(pid)
    names, b, prj, r = shp_from_zip(data)
    tr = to_lonlat(prj)
    polys, raw, kept = [], 0, 0
    for sr in r.iterShapeRecords():
        pts, parts = sr.shape.points, list(sr.shape.parts) + [len(sr.shape.points)]
        code = str(sr.record[0]).strip(); c = CODE.get(code, code)
        rings = []
        for a, z in zip(parts[:-1], parts[1:]):
            seg = pts[a:z]; raw += len(seg)
            if len(seg) < 4: continue
            if tr:
                xs, ys = tr.transform([p[0] for p in seg], [p[1] for p in seg]); seg = list(zip(xs, ys))
            seg = dp([(x, y) for x, y in seg], tol)
            if len(seg) < 4: continue          # ring smaller than the tolerance
            ring = [v for x, y in seg for v in (round(x, 2), round(y, 2))]   # flat lon,lat,lon,lat...
            rings.append(ring); kept += len(seg)
        if rings: polys.append({'c': c, 'r': rings})
    import re
    m = re.search(r'(20\d{2})(\d{3})', ' '.join(names) + ' ' + cd)   # nic_miz2026337nc: year + day of year
    d = (datetime.date(int(m.group(1)), 1, 1) + datetime.timedelta(int(m.group(2)) - 1)).isoformat() if m else None
    print(f'   {b}: {raw} points -> {kept}')
    return {'date': d, 'file': b, 'polys': polys}

WKEEP = ['CT', 'CA', 'SA', 'CB', 'SB', 'CC', 'SC']

def convert_weekly(pid, tol=0.02):
    """USNIC weekly SIGRID-3 analysis (polar stereographic) -> ice polygons with total / partial concentrations and stages of development"""
    data, cd = get(pid)
    names, b, prj, r = shp_from_zip(data)
    tr = to_lonlat(prj)
    fl = [f[0] for f in r.fields[1:]]
    polys, raw, kept = [], 0, 0
    for sr in r.iterShapeRecords():
        a = dict(zip(fl, [str(v).strip() for v in sr.record]))
        if a.get('POLY_TYPE', 'I') != 'I': continue          # water / land / no data
        ct = a.get('CT', '-9')
        if ct in ('00', '01', '02', '-9', ''): continue      # ice free, open water, bergy water
        pts, parts = sr.shape.points, list(sr.shape.parts) + [len(sr.shape.points)]
        rings = []
        for i0, i1 in zip(parts[:-1], parts[1:]):
            seg = pts[i0:i1]; raw += len(seg)
            if len(seg) < 4: continue
            if tr:
                xs, ys = tr.transform([p[0] for p in seg], [p[1] for p in seg]); seg = list(zip(xs, ys))
            seg = [(((x + 540) % 360) - 180, y) for x, y in seg]
            # a ring that crosses the antimeridian: unwrap so it stays continuous
            for j in range(1, len(seg)):
                x, y = seg[j]; px = seg[j - 1][0]
                while x - px > 180: x -= 360
                while px - x > 180: x += 360
                seg[j] = (x, y)
            # a ring round the pole ends 360 degrees from where it started: close it over the pole
            if abs(seg[-1][0] - seg[0][0]) > 180:
                pole = 90.0 if sum(y for _, y in seg) > 0 else -90.0
                seg = seg + [(seg[-1][0], pole), (seg[0][0], pole), seg[0]]
            seg = dp(seg, tol)
            if len(seg) < 4: continue
            rings.append([v for x, y in seg for v in (round(x, 2), round(y, 2))]); kept += len(seg)
        if rings: polys.append({'a': [a.get(k, '-9') for k in WKEEP], 'r': rings})
    import re
    m = re.search(r'(\d{2})(\d{2})(\d{2})\.zip', cd) or re.search(r'(\d{2})(\d{2})(\d{2})', b)
    d = f'20{m.group(1)}-{m.group(2)}-{m.group(3)}' if m else None
    print(f'   weekly {b}: {raw} points -> {kept}, {len(polys)} ice polygons')
    return {'date': d, 'file': b, 'keys': WKEEP, 'polys': polys}

def main():
    if PROBE:
        for n, p in list(DAILY.items()) + [('weekly-' + k, v) for k, v in WEEKLY.items()]:
            try: probe(n, p)
            except Exception as e: print('!!', n, p, e)
    regions, errs = {}, []
    for n, p in DAILY.items():
        try: regions[n] = convert(p); print(n, regions[n]['date'], len(regions[n]['polys']), 'polygons')
        except Exception as e: errs.append(f'{n}: {e}'); print('!!', n, e)
    old = None
    if os.path.exists(OUT):
        try: old = json.load(open(OUT))
        except Exception: old = None
    if old:   # keep the previous region when today's download failed
        for n in DAILY:
            if n not in regions and n in old.get('regions', {}): regions[n] = old['regions'][n]
    weekly(errs)
    if not regions: print('nothing'); sys.exit(1)
    body = {'source': 'U.S. National Ice Center (USNIC) daily MIZ analysis — public domain', 'regions': regions}
    h = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()
    changed = not old or old.get('hash') != h or WCHANGED
    body['hash'] = h
    body['updated'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ') if changed else old.get('updated')
    os.makedirs('ice', exist_ok=True)
    if changed: json.dump(body, open(OUT, 'w'), separators=(',', ':'))
    os.makedirs('tools/ice/out', exist_ok=True)
    json.dump({'changed': changed, 'errors': errs, 'size': os.path.getsize(OUT)}, open('tools/ice/out/summary.json', 'w'))
    print('changed', changed, 'size', os.path.getsize(OUT), 'errors', errs)

WOUT = 'ice/sigrid.json'
def weekly(errs):
    regions = {}
    for n, p in WEEKLY.items():
        try: regions[n] = convert_weekly(p)
        except Exception as e: errs.append(f'weekly {n}: {e}'); print('!! weekly', n, e)
    old = None
    if os.path.exists(WOUT):
        try: old = json.load(open(WOUT))
        except Exception: old = None
    if old:
        for n in WEEKLY:
            if n not in regions and n in old.get('regions', {}): regions[n] = old['regions'][n]
    if not regions: return
    body = {'source': 'U.S. National Ice Center (USNIC) weekly ice analysis, SIGRID-3 — public domain', 'regions': regions}
    h = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if old and old.get('hash') == h: return
    body['hash'] = h; body['updated'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ')
    os.makedirs('ice', exist_ok=True); json.dump(body, open(WOUT, 'w'), separators=(',', ':'))
    print('weekly written', os.path.getsize(WOUT))
    global WCHANGED; WCHANGED = True

WCHANGED = False
if __name__ == '__main__':
    main()
