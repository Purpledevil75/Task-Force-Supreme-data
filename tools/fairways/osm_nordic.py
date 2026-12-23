#!/usr/bin/env python3
"""OSM fairway lines in Finland and Sweden (waterway=fairway, seamark:type=fairway / recommended_track /
navigation_line) with the tags that tell a merchant fairway from a small-craft one: depths (seamark:fairway:minimum_depth,
depth, maxdraught, seamark:recommended_track:depth...), name, ref, category. In Finland the OSM fairways are largely an
import of the Finnish Transport Infrastructure Agency's fairway register (CC BY 4.0).
Usage: osm_nordic.py in.pbf... out.json     (c) OpenStreetMap contributors, ODbL 1.0"""
import sys, json, osmium
KEEP = ('name', 'ref', 'seamark:type', 'waterway', 'seamark:fairway:category', 'seamark:fairway:minimum_depth',
        'seamark:fairway:depth', 'depth', 'maxdraught', 'draft', 'seamark:recommended_track:depth',
        'seamark:navigation_line:depth', 'seamark:fairway:restriction', 'motorboat', 'boat', 'ship', 'CEMT')
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.out = []
    def way(s, w):
        t = w.tags
        if not (t.get('waterway') == 'fairway' or t.get('seamark:type') in ('fairway', 'recommended_track', 'navigation_line')): return
        try: c = [[round(n.lon, 5), round(n.lat, 5)] for n in w.nodes]
        except osmium.InvalidLocationError: return
        if len(c) < 2: return
        s.out.append({'id': w.id, 't': {k: t[k] for k in KEEP if k in t}, 'c': c})
h = H(); seen = set(); out = []
for f in sys.argv[1:-1]:
    h.out = []; h.apply_file(f, locations=True)
    for x in h.out:
        if x['id'] in seen: continue
        seen.add(x['id']); out.append(x)
json.dump({'source': 'OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0; Geofabrik extracts', 'lines': out}, open(sys.argv[-1], 'w'), separators=(',', ':'))
print('fairway ways', len(out))
