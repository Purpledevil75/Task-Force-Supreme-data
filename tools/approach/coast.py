#!/usr/bin/env python3
"""Detailed coastline near ports: OpenStreetMap land polygons (osmdata.openstreetmap.de, land-polygons-split-4326, built
from the OSM coastline; (c) OpenStreetMap contributors, ODbL 1.0) clipped to each port's box widened by PAD degrees and
simplified to ~4 m. The map's own coastline is a generalised one; at harbour scale it closed channels and moved shores
by a few hundred metres, so a correct approach looked as if it crossed the land. Adds 'land': [[lon, lat, ...] rings]
to harbour/<LOCODE>.json (outer rings and holes; drawn with the even-odd rule).
  coast.py land-polygons-split-4326.zip harbour_ports.json harbour_dir"""
import sys, os, json, zipfile, tempfile, shapefile
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union

PAD, TOL = 0.08, 0.00004

def main(zp, ports_path, hdir):
    P = json.load(open(ports_path))['ports']
    boxes = {p['c']: (p['b'][0] - PAD, p['b'][1] - PAD, p['b'][2] + PAD, p['b'][3] + PAD) for p in P}
    grid = {}
    for c, b in boxes.items():
        for x in range(int(b[0] // 1) - 1, int(b[2] // 1) + 1):
            for y in range(int(b[1] // 1) - 1, int(b[3] // 1) + 1): grid.setdefault((x, y), []).append(c)
    tmp = tempfile.mkdtemp(); z = zipfile.ZipFile(zp); base = None
    for n in z.namelist():
        if n.endswith(('.shp', '.shx', '.dbf', '.prj')): z.extract(n, tmp)
        if n.endswith('.shp'): base = os.path.join(tmp, n[:-4])
    r = shapefile.Reader(base); parts = {c: [] for c in boxes}; n = 0
    for i, s in enumerate(r.iterShapes()):
        bb = s.bbox; hit = set()
        for x in range(int(bb[0] // 1) - 1, int(bb[2] // 1) + 1):
            for y in range(int(bb[1] // 1) - 1, int(bb[3] // 1) + 1): hit.update(grid.get((x, y), ()))
        cand = [c for c in hit if bb[0] <= boxes[c][2] and bb[2] >= boxes[c][0] and bb[1] <= boxes[c][3] and bb[3] >= boxes[c][1]]
        if not cand: continue
        g = shape(s.__geo_interface__)
        for c in cand:
            cl = g.intersection(box(*boxes[c]))
            if not cl.is_empty: parts[c].append(cl); n += 1
    print('land pieces', n)
    done = 0
    for c, L in parts.items():
        fn = os.path.join(hdir, c + '.json')
        if not L and not os.path.exists(fn): continue
        b0 = next(p['b'] for p in P if p['c'] == c)
        d = json.load(open(fn)) if os.path.exists(fn) else {'c': c, 'b': b0, 'w': [], 'l': []}; rings = []
        if L:
            u = unary_union(L).simplify(TOL, preserve_topology=True)
            polys = [u] if isinstance(u, Polygon) else list(getattr(u, 'geoms', []))
            for pg in polys:
                if not isinstance(pg, Polygon) or pg.area < 1e-9: continue
                for ring in [pg.exterior, *pg.interiors]:
                    cs = list(ring.coords)
                    if len(cs) >= 4: rings.append([round(v, 5) for xy in cs[:-1] for v in xy])
        d['land'] = rings; d['landPad'] = PAD
        json.dump(d, open(fn, 'w'), separators=(',', ':')); done += 1
    print('ports with land', done)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
