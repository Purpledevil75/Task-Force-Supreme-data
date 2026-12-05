#!/usr/bin/env python3
"""Fairway centre lines for the route network.
Norway: Kystverket "Hovedled og biled" (main and secondary fairways, NLOD 2.0), the GML in EPSG:4258.
Writes fairways/fairways.json: {source, license, lines:[{t:'H'|'B', c:[[lon,lat],...]}]} simplified to ~100 m."""
import io, json, os, re, sys, zipfile, urllib.request, math, datetime
import xml.etree.ElementTree as ET
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
NO_URL = 'https://nedlasting.geonorge.no/geonorge/Samferdsel/HovedledBiled/GML/Samferdsel_0000_Norge_4258_HovedledBiled_GML.zip'

def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=300) as r: return r.read()

def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); (ax, ay), (bx, by) = pts[a], pts[b]; c = math.cos(math.radians((ay + by) / 2))
        dx, dy = (bx - ax) * c, by - ay; L = math.hypot(dx, dy); best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = (pts[i][0] - ax) * c, pts[i][1] - ay
            d = abs(px * dy - py * dx) / L if L > 0 else math.hypot(px, py)
            if d > best: best, bi = d, i
        if best > tol: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def norway():
    z = zipfile.ZipFile(io.BytesIO(get(NO_URL))); names = z.namelist(); print('zip', names)
    lines, kinds = [], {}
    for n in names:
        if not n.lower().endswith('.gml'): continue
        cur_t = None
        for ev, el in ET.iterparse(io.BytesIO(z.read(n)), events=('end',)):
            tag = el.tag.split('}')[-1]
            if tag.lower() in ('farledtype', 'ledtype', 'type') and el.text: cur_t = el.text.strip()
            if tag == 'posList' and el.text:
                v = [float(x) for x in el.text.split()]
                pts = list(zip(v[0::2], v[1::2]))
                if pts and pts[0][0] > 50 and pts[0][1] < 40: pts = [(b, a) for a, b in pts]   # EPSG:4258 in GML: lat, lon
                el.attrib['_pts'] = '1'; lines.append([pts, None])
            if tag in ('featureMember', 'member') or tag.endswith('Farled') or tag in ('Hovedled', 'Biled'):
                for L in lines:
                    if L[1] is None: L[1] = cur_t
                cur_t = None; el.clear()
    out = []
    for pts, t in lines:
        s = dp(pts, 0.0009)   # ~100 m
        if len(s) < 2: continue
        k = 'H' if t and t.lower().startswith('hoved') else 'B'
        kinds[k] = kinds.get(k, 0) + 1
        out.append({'t': k, 'c': [[round(x, 5), round(y, 5)] for x, y in s]})
    print('norway lines', len(out), kinds, 'points', sum(len(l['c']) for l in out))
    return out

if __name__ == '__main__':
    L = norway()
    os.makedirs('fairways', exist_ok=True)
    json.dump({'source': 'Kystverket, Hovedled og biled (Norway)', 'license': 'NLOD 2.0 (Norsk lisens for offentlige data)', 'built': datetime.date.today().isoformat(), 'lines': L},
              open('fairways/fairways.json', 'w'), separators=(',', ':'))
    print('size', os.path.getsize('fairways/fairways.json'))
