#!/usr/bin/env python3
"""Lakes as water for the app and the route audit: Natural Earth 1:10m lakes (public domain), the global layer plus
the North America and Europe supplements -> water/lakes.json {"src", "lakes": [{"n": name, "bb": [w,s,e,n], "r": [flat
lon,lat rings]}]}. The OSM coastline (land polygons) has no inland water, so without this the Great Lakes, Ladoga or
the Vänern draw as land and a route there reads as over land. Standard library only."""
import json, os, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BASE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
FILES = ['ne_10m_lakes.geojson', 'ne_10m_lakes_north_america.geojson', 'ne_10m_lakes_europe.geojson']
out = []
for f in FILES:
    d = json.load(urllib.request.urlopen(BASE + f, timeout=120))
    for ft in d['features']:
        g = ft.get('geometry') or {}; p = ft.get('properties') or {}
        polys = [g['coordinates']] if g.get('type') == 'Polygon' else g.get('coordinates', []) if g.get('type') == 'MultiPolygon' else []
        for poly in polys:
            rings = [[round(v, 5) for pt in ring for v in pt[:2]] for ring in poly if len(ring) >= 4]
            if not rings: continue
            xs = rings[0][0::2]; ys = rings[0][1::2]
            out.append({'n': p.get('name') or p.get('NAME') or '', 'bb': [min(xs), min(ys), max(xs), max(ys)], 'r': rings})
    print(f, len(d['features']))
os.makedirs(os.path.join(ROOT, 'water'), exist_ok=True)
json.dump({'src': 'Natural Earth 1:10m lakes (+ North America, Europe supplements), public domain, naturalearthdata.com', 'lakes': out},
          open(os.path.join(ROOT, 'water', 'lakes.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('polygons', len(out))
