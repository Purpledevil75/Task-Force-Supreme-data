#!/usr/bin/env python3
"""Areas to be avoided (IMO ships' routeing, S-57 CATREA 14) and other restricted areas that matter for routeing, from
OpenStreetMap seamark tagging via the Overpass API -> atba/atba.json.
Each feature: id (OSM), k ('a' area to be avoided, 'r' other restricted area with an entry/anchoring restriction),
cat (seamark:restricted_area:category), res (restriction), n (name), inf (seamark:information), g (ring) or m (rings).
Which ships an IMO area applies to (tankers, GT limits) is not tagged in OSM: the app's own rules table names them.
(c) OpenStreetMap contributors, ODbL 1.0. Not for navigation."""
import json, os, sys, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'atba'); os.makedirs(OUT, exist_ok=True)
EP = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
UA = 'TaskForceSupreme-data/0.2 (+https://github.com/Purpledevil75/Task-Force-Supreme)'
Q = ('[out:json][timeout:600];('
     'nwr["seamark:type"="restricted_area"]["seamark:restricted_area:category"~"area_to_be_avoided"];'
     'nwr["seamark:type"="restricted_area"]["seamark:restricted_area:restriction"~"entry_prohibited|entry_restricted"];'
     ');out meta geom;')

def fetch(tries=10):
    data = urllib.parse.urlencode({'data': Q}).encode(); last = None
    for i in range(tries):
        url = EP[i % len(EP)]
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=660) as r: return json.loads(r.read().decode('utf-8'))
        except Exception as ex:
            last = ex; print('retry', url, str(ex)[:100], flush=True); time.sleep(min(30 * (i + 1), 180))
    sys.exit('Overpass failed: %s' % last)

def rnd(c): return [round(c['lon'], 5), round(c['lat'], 5)]
d = fetch(); feats = []
for el in d.get('elements', []):
    tg = el.get('tags', {}); cat = tg.get('seamark:restricted_area:category', ''); res = tg.get('seamark:restricted_area:restriction', '')
    f = {'id': el['type'][0] + str(el['id']), 'v': el.get('version', 0), 'k': 'a' if 'area_to_be_avoided' in cat else 'r'}
    for k, t in (('cat', cat), ('res', res), ('n', tg.get('seamark:name') or tg.get('name')), ('inf', tg.get('seamark:information'))):
        if t: f[k] = t
    if el['type'] == 'way' and el.get('geometry'): f['g'] = [rnd(c) for c in el['geometry'] if c]
    elif el['type'] == 'relation':
        rings = [[rnd(c) for c in m['geometry'] if c] for m in el.get('members', []) if m.get('type') == 'way' and m.get('geometry') and m.get('role', 'outer') != 'inner']
        if not rings: continue
        f['m'] = rings
    else: continue    # nodes: no area
    feats.append(f)
out = {'version': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'license': '(c) OpenStreetMap contributors, ODbL 1.0',
       'counts': {'a': sum(f['k'] == 'a' for f in feats), 'r': sum(f['k'] == 'r' for f in feats)}, 'f': feats}
json.dump(out, open(os.path.join(OUT, 'atba.json'), 'w'), separators=(',', ':'))
print('areas', out['counts'])
