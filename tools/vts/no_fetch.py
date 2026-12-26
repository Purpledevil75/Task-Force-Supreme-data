#!/usr/bin/env python3
"""Norwegian VTS service areas: Kystverket WFS layer 'VTS tjenesteomraade 2021 versjon 2' (layer_696; Sjoetrafikkforskriften
par. 6), NLOD 2.0. GML in UTM zone 33 (EPSG:32633) -> lon/lat. Writes vts/no_areas.json for make.py."""
import json, math, os, re, time, urllib.request
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
U = 'https://services.kystverket.no/wfs.ashx?service=WFS&version=1.1.0&request=GetFeature&typeName=layer_696'
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'vts', 'no_areas.json')
def utm_to_ll(E, N, zone=33):   # WGS84 / ETRS89, northern hemisphere (Krueger series)
    a, f = 6378137.0, 1 / 298.257222101; k0 = 0.9996; e2 = f * (2 - f); n = f / (2 - f)
    A = a / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64)
    b1, b2, b3 = n / 2 - 2 * n ** 2 / 3 + 37 * n ** 3 / 96, n ** 2 / 48 + n ** 3 / 15, 17 * n ** 3 / 480
    x, y = (E - 500000) / (k0 * A), N / (k0 * A)
    xp = x - sum(b * math.cos(2 * j * y) * math.sinh(2 * j * x) for j, b in ((1, b1), (2, b2), (3, b3)))
    yp = y - sum(b * math.sin(2 * j * y) * math.cosh(2 * j * x) for j, b in ((1, b1), (2, b2), (3, b3)))
    chi = math.asin(math.sin(yp) / math.cosh(xp))
    d1, d2, d3 = 2 * n - 2 * n ** 2 / 3 - 2 * n ** 3, 7 * n ** 2 / 3 - 8 * n ** 3 / 5, 56 * n ** 3 / 15
    lat = chi + d1 * math.sin(2 * chi) + d2 * math.sin(4 * chi) + d3 * math.sin(6 * chi)
    lon = math.radians(zone * 6 - 183) + math.atan2(math.sinh(xp), math.cos(yp))
    return [round(math.degrees(lon), 5), round(math.degrees(lat), 5)]
for a in range(5):
    try: s = urllib.request.urlopen(urllib.request.Request(U, headers={'User-Agent': UA}), timeout=180).read().decode('utf8'); break
    except Exception as e: print('retry', e); time.sleep(20 * (a + 1))
else: raise SystemExit('Kystverket WFS not reachable')
areas = []
for m in re.finditer(r'<gml:featureMember>(.*?)</gml:featureMember>', s, re.S):
    f = m.group(1); nm = re.search(r'<ms:omraadenavn>([^<]+)', f); ref = re.search(r'<ms:forskriftsreferanse>([^<]+)', f); fra = re.search(r'<ms:gyldig_fra>([^<]+)', f)
    for ext in re.findall(r'<gml:exterior>.*?<gml:posList[^>]*>([^<]+)</gml:posList>', f, re.S):
        v = [float(t) for t in ext.split()]; ring = [utm_to_ll(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]
        out = [ring[0]]
        for p in ring[1:]:
            if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 0.0005: out.append(p)
        areas.append({'name': nm.group(1).strip() if nm else '', 'ref': ref and ref.group(1), 'from': fra and fra.group(1), 'poly': out})
json.dump({'source': 'Kystverket WFS layer_696 (VTS tjenesteomraade), NLOD 2.0', 'areas': areas}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('no areas', len(areas), [(a['name'], len(a['poly'])) for a in areas])
