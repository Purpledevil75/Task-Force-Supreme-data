#!/usr/bin/env python3
"""Size estimate of a world detailed coastline in 1x1 degree tiles (OSM land polygons, ODbL), at several simplification
tolerances, with the same delta-varint encoding the harbour pack uses. Prints sizes only."""
import os, subprocess, urllib.request, zipfile, shapefile, math
from shapely.geometry import shape
U = 'https://osmdata.openstreetmap.de/download/land-polygons-split-4326.zip'
if not os.path.exists('lp.zip'): urllib.request.urlretrieve(U, 'lp.zip')
print('zip MB', os.path.getsize('lp.zip') // 2**20)
zipfile.ZipFile('lp.zip').extractall('lp')
shp = [os.path.join(d, f) for d, _, fs in os.walk('lp') for f in fs if f.endswith('.shp')][0]
def uv(n):
    b = 0
    while True:
        b += 1; n >>= 7
        if not n: return b
def zz(v): return uv(v * 2 if v >= 0 else -v * 2 - 1)
TOL = [0.00004, 0.0002, 0.0005]   # ~4 m, ~20 m, ~50 m
size = {t: 0 for t in TOL}; pts = {t: 0 for t in TOL}; tiles = {t: set() for t in TOL}
r = shapefile.Reader(shp)
for i, s in enumerate(r.iterShapes()):
    g = shape(s.__geo_interface__)
    for t in TOL:
        h = g.simplify(t, preserve_topology=False)
        if h.is_empty: continue
        polys = [h] if h.geom_type == 'Polygon' else list(getattr(h, 'geoms', []))
        for p in polys:
            for ring in [p.exterior] + list(p.interiors):
                c = list(ring.coords)
                if len(c) < 4: continue
                tiles[t].add((math.floor(c[0][0]), math.floor(c[0][1])))
                x0 = y0 = None; b = uv(len(c))
                for x, y in c:
                    X, Y = round(x * 1e5), round(y * 1e5)
                    if x0 is None: b += 8
                    else: b += zz(X - x0) + zz(Y - y0)
                    x0, y0 = X, Y
                size[t] += b; pts[t] += len(c)
    if i % 100000 == 0: print('shapes', i, flush=True)
for t in TOL: print('tol %.5f deg (~%d m): %.0f MB, %d points, tiles %d' % (t, t * 111000, size[t] / 2**20, pts[t], len(tiles[t])))
