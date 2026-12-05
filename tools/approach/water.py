#!/usr/bin/env python3
"""Inner-harbour water near ports from OpenStreetMap: docks, basins, harbours, rivers and canals drawn as areas, and locks.
  water.py boxes harbour_ports.json boxes.geojson      -> one multipolygon of all port boxes (for osmium extract -p)
  water.py dump water.pbf harbour_ports.json outdir    -> outdir/<LOCODE>.json per port, outdir/index.json
Per port: {c, b:[w,s,e,n], w:[{k, r:[[lon,lat,lon,lat,...], ...]}], l:[[lon,lat], ...]}
  k = kind (dock, harbour, basin, river, canal, lock, lake, water), r = outer ring first, then holes (even-odd);
  l = lock gates and lock chambers. Rings clipped to the port's box, simplified to ~5 m.
(c) OpenStreetMap contributors, ODbL 1.0."""
import sys, json, os, math
import osmium
from shapely.geometry import Polygon, MultiPolygon, box
from shapely import make_valid
from shapely.ops import unary_union
from shapely.strtree import STRtree

SKIP = {'wastewater', 'pond', 'reflecting_pool', 'swimming_pool', 'fishpond', 'reservoir', 'basin_stormwater', 'stream_pool', 'moat', 'salt_pool', 'evaporator'}
KIND = {'dock': 'dock', 'harbour': 'harbour', 'harbor': 'harbour', 'marina': 'harbour', 'basin': 'basin', 'river': 'river', 'canal': 'canal',
        'lock': 'lock', 'lake': 'lake', 'lagoon': 'lake', 'oxbow': 'river', 'ditch': None, 'drain': None}

def boxes(ports_path, out):
    P = json.load(open(ports_path))['ports']
    feats = [[[[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]]] for b in (p['b'] for p in P)]
    json.dump({'type': 'Feature', 'properties': {}, 'geometry': {'type': 'MultiPolygon', 'coordinates': feats}}, open(out, 'w'))
    print('boxes', len(feats))

def kind_of(t):
    if t.get('waterway') in ('riverbank',): return 'river'
    if t.get('waterway') == 'dock': return 'dock'
    if t.get('waterway') == 'canal': return 'canal'
    if t.get('natural') != 'water' and t.get('landuse') != 'basin': return None
    w = t.get('water')
    if w in SKIP: return None
    if w is None: return 'basin' if t.get('landuse') == 'basin' else 'water'
    return KIND.get(w, 'water')

class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.polys = []; self.locks = []
    def node(self, n):
        if n.tags.get('waterway') == 'lock_gate' or n.tags.get('lock') == 'yes':
            self.locks.append((n.location.lon, n.location.lat))
    def area(self, a):
        k = kind_of(a.tags)
        if not k: return
        try:
            for outer in a.outer_rings():
                o = [(n.lon, n.lat) for n in outer]
                holes = [[(n.lon, n.lat) for n in inner] for inner in a.inner_rings(outer)]
                if len(o) < 4: continue
                p = Polygon(o, [h for h in holes if len(h) >= 4])
                if not p.is_valid: p = make_valid(p)
                if p.is_empty: continue
                self.polys.append((k, p))
        except Exception:
            return
        if k == 'lock' and self.polys and self.polys[-1][0] == 'lock':
            c = self.polys[-1][1].representative_point(); self.locks.append((c.x, c.y))   # the chamber as a lock mark
    def way(self, w):
        if w.tags.get('lock') == 'yes' and w.tags.get('waterway') in ('canal', 'river'):
            try:
                n = w.nodes[len(w.nodes) // 2]; self.locks.append((n.lon, n.lat))
            except Exception: pass

def rings_of(g):
    if g.geom_type == 'Polygon': gs = [g]
    elif g.geom_type in ('MultiPolygon', 'GeometryCollection'): gs = [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']
    else: return []
    out = []
    for p in gs:
        p = p.simplify(0.00005, preserve_topology=True)
        if p.is_empty or p.area < 1e-8: continue
        rr = [p.exterior] + list(p.interiors)
        out.append([[v for xy in r.coords for v in (round(xy[0], 5), round(xy[1], 5))] for r in rr if len(r.coords) >= 4])
    return out

def dump(pbf, ports_path, outdir):
    P = json.load(open(ports_path))['ports']
    h = H(); h.apply_file(pbf, locations=True, idx='flex_mem')
    print('areas', len(h.polys), 'locks', len(h.locks))
    tree = STRtree([p for _, p in h.polys])
    os.makedirs(outdir, exist_ok=True); index = {}; total = 0
    for p in P:
        bx = box(*p['b']); W = []; byk = {}
        for i in tree.query(bx):
            k, g = h.polys[int(i)]
            try: c = g.intersection(bx)
            except Exception: continue
            if c.is_empty: continue
            byk.setdefault('lake' if k == 'lake' else 'dock' if k in ('dock', 'harbour', 'basin', 'lock') else 'river', []).append(c)   # river: open waterway (river, canal, unspecified water)
        # one dissolved geometry: OSM draws rivers and docks in pieces, and pieces simplified one by one leave slivers between them
        for k, gs in byk.items():
            try: u = unary_union(gs)
            except Exception: u = None
            for rings in (rings_of(u) if u is not None else [r for g in gs for r in rings_of(g)]): W.append({'k': k, 'r': rings})
        L = [[round(x, 5), round(y, 5)] for x, y in h.locks if p['b'][0] <= x <= p['b'][2] and p['b'][1] <= y <= p['b'][3]]
        if not W and not L: continue
        rec = {'c': p['c'], 'b': p['b'], 'w': W, 'l': L}
        s = json.dumps(rec, separators=(',', ':')); open(os.path.join(outdir, p['c'] + '.json'), 'w').write(s)
        index[p['c']] = {'b': p['b'], 'n': len(W), 'l': len(L), 's': len(s)}; total += len(s)
    json.dump({'ports': index, 'license': 'ODbL 1.0, (c) OpenStreetMap contributors'}, open(os.path.join(outdir, 'index.json'), 'w'), separators=(',', ':'))
    print('ports with water', len(index), 'of', len(P), 'bytes', total)

if __name__ == '__main__':
    if sys.argv[1] == 'boxes': boxes(sys.argv[2], sys.argv[3])
    else: dump(sys.argv[2], sys.argv[3], sys.argv[4])
