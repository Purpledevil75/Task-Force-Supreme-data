#!/usr/bin/env python3
"""Dutch VTS sectors: the sector areas of the Rijkswaterstaat Fairway Information Services (FIS-VNDS, layer
'vts-deelsector_v', CC-0): name, VHF channel, polygon. Writes vts/nl_sectors.json for make.py."""
import json, os, urllib.request
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
U = ('https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer/67/query?where=1%3D1'
     '&outFields=id,name,vhfchannel,note&outSR=4326&maxAllowableOffset=0.0003&f=geojson')
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'vts', 'nl_sectors.json')
d = json.loads(urllib.request.urlopen(urllib.request.Request(U, headers={'User-Agent': UA}), timeout=120).read())
out = []
for f in d.get('features', []):
    p, g = f.get('properties') or {}, f.get('geometry') or {}
    rings = g['coordinates'] if g.get('type') == 'Polygon' else [r for poly in g['coordinates'] for r in poly[:1]] if g.get('type') == 'MultiPolygon' else []
    if not rings: continue
    ring = max(rings, key=len)
    out.append({'id': p.get('id'), 'name': (p.get('name') or '').strip(), 'vhf': p.get('vhfchannel'), 'note': (p.get('note') or '').strip()[:300],
                'poly': [[round(x, 5), round(y, 5)] for x, y in ring]})
json.dump({'source': 'Rijkswaterstaat, Fairway Information Services (FIS-VNDS), vts-deelsector_v, CC-0', 'sectors': out}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('nl sectors', len(out))
