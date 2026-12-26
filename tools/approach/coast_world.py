#!/usr/bin/env python3
"""World detailed coastline in 1x1 degree tiles: OpenStreetMap land polygons (osmdata.openstreetmap.de,
land-polygons-split-4326, built from the OSM coastline; (c) OpenStreetMap contributors, ODbL 1.0).

Each tile holds the land clipped to the tile, simplified to TOL degrees, as rings for the even-odd rule. Ring edges that
lie on the tile border are cuts, not coast (the reader skips them for distances to the coast).

Pack (little endian), one file per 90 degrees of longitude (coast_0.bin: -180..-90 ... coast_3.bin: 90..180):
  'TFSC' u32 | version u32 = 1 | n u32 | n bytes JSON {updated, tol, src, license, tiles: {"x,y": [offset, length]}}
  then per tile: uvarint rings, per ring uvarint points, then zigzag deltas in 1e-5 deg from the tile's corner (x, y).
usage: coast_world.py land-polygons-split-4326.zip out_dir"""
import json, math, os, struct, sys, time, zipfile
import shapefile
from shapely.geometry import shape, box
from shapely.validation import make_valid
from shapely.ops import unary_union

TOL = 0.00004   # ~4 m

def uv(n, out):
    while True:
        b = n & 127; n >>= 7
        if n: out.append(b | 128)
        else: out.append(b); return

def zz(v, out): uv(v * 2 if v >= 0 else -v * 2 - 1, out)

def polys_of(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    if g.geom_type in ('MultiPolygon', 'GeometryCollection'): return [p for q in g.geoms for p in polys_of(q)]
    return []

def main(zp, out):
    os.makedirs(out, exist_ok=True)
    d = '/tmp/lpw'; zipfile.ZipFile(zp).extractall(d)
    shp = [os.path.join(a, f) for a, _, fs in os.walk(d) for f in fs if f.endswith('.shp')][0]
    tiles = {}
    r = shapefile.Reader(shp); t0 = time.time()
    for i, s in enumerate(r.iterShapes()):
        g = shape(s.__geo_interface__)
        if not g.is_valid: g = make_valid(g)
        w, so, e, n = g.bounds
        xs = range(math.floor(w), math.floor(e - 1e-12) + 1); ys = range(math.floor(so), math.floor(n - 1e-12) + 1)
        for x in xs:
            for y in ys:
                if x < -180 or x > 179 or y < -90 or y > 89: continue
                part = g if (len(xs) == 1 and len(ys) == 1) else g.intersection(box(x, y, x + 1, y + 1))
                for p in polys_of(part):
                    p = p.simplify(TOL, preserve_topology=True)
                    if not p.is_empty: tiles.setdefault((x, y), []).append(p)
        if i % 100000 == 0: print('shapes', i, 'tiles', len(tiles), '%.0f s' % (time.time() - t0), flush=True)
    # the split land polygons overlap a little along their cuts: union per tile, so the even-odd rule holds
    enc = {}
    for (x, y), parts in tiles.items():
        u = unary_union(parts) if len(parts) > 1 else parts[0]
        if not u.is_valid: u = make_valid(u)
        nr = 0; b = bytearray()
        for q in polys_of(u):
            for ring in [q.exterior] + list(q.interiors):
                c = list(ring.coords)
                if len(c) < 4: continue
                nr += 1; uv(len(c), b); px, py = x * 100000, y * 100000
                for cx, cy in c:
                    X, Y = round(cx * 1e5), round(cy * 1e5); zz(X - px, b); zz(Y - py, b); px, py = X, Y
        if nr: enc[(x, y)] = [nr, b]
    tiles = enc
    print('unioned', len(tiles), 'tiles %.0f s' % (time.time() - t0), flush=True)
    upd = time.strftime('%Y-%m-%d')
    for band in range(4):
        lo = -180 + band * 90; idx = {}; blob = bytearray()
        for (x, y), (nr, rb) in sorted(tiles.items()):
            if not (lo <= x < lo + 90): continue
            b = bytearray(); uv(nr, b); b += rb
            idx['%d,%d' % (x, y)] = [len(blob), len(b)]; blob += b
        I = json.dumps({'updated': upd, 'tol': TOL, 'lon': [lo, lo + 90],
                        'src': 'OpenStreetMap land polygons (osmdata.openstreetmap.de, land-polygons-split-4326)',
                        'license': '(c) OpenStreetMap contributors, ODbL 1.0', 'tiles': idx}, separators=(',', ':')).encode()
        with open(os.path.join(out, 'coast_%d.bin' % band), 'wb') as f:
            f.write(b'TFSC'); f.write(struct.pack('<II', 1, len(I))); f.write(I); f.write(blob)
        print('band', band, 'tiles', len(idx), 'MB %.1f' % ((len(blob) + len(I)) / 2**20))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
