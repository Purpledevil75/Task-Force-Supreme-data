#!/usr/bin/env python3
"""Finnish VTS areas and their reporting lines: Traficom open WFS (avoin:VTSArea_A, avoin:Rdocal_L), CC BY 4.0.
Writes vts/fi_areas.json for make.py."""
import json, os, re, urllib.request
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
B = ('https://julkinen.traficom.fi/inspirepalvelu/avoin/wfs?service=WFS&version=2.0.0&request=GetFeature'
     '&outputFormat=application/json&srsName=EPSG:4326&typeNames=avoin:')
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'vts', 'fi_areas.json')
import time
def get(L):
    for a in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(B + L, headers={'User-Agent': UA}), timeout=180).read())
        except Exception as e: print('retry', L, e); time.sleep(20 * (a + 1))
    raise SystemExit('Traficom WFS not reachable')
def ring(g):
    rs = g['coordinates'] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
    return [[[round(q[0], 5), round(q[1], 5)] for q in r] for r in ([rs[0]] if g['type'] == 'Polygon' else rs)]
def thin(r, tol=0.0005):   # drop points closer than tol to the last kept one (outline only, the shapes are coarse)
    out = [r[0]]
    for p in r[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > tol: out.append(p)
    if out[-1] != r[-1]: out.append(r[-1])
    return out
areas = {}
for f in get('VTSArea_A')['features']:
    p = f['properties']; name = (p.get('OBJNAM') or '').strip(); inf = p.get('INFORM') or ''
    m = re.search(r'VHF\s*(\d+)', inf); a = areas.setdefault(name, {'name': name, 'vhf': m.group(1) if m else None, 'inform': inf, 'polys': []})
    a['polys'] += [thin(r) for r in ring(f['geometry'])]
lines = []
for f in get('Rdocal_L')['features']:
    p = f['properties']; g = f['geometry']
    if g['type'] != 'LineString': continue
    lines.append({'inform': p.get('INFORM'), 'orient': p.get('ORIENT'), 'g': [[round(q[0], 5), round(q[1], 5)] for q in g['coordinates']]})
json.dump({'source': 'Traficom open WFS (VTSArea_A, Rdocal_L), CC BY 4.0', 'areas': list(areas.values()), 'lines': lines},
          open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('fi areas', len(areas), 'reporting lines', len(lines))
