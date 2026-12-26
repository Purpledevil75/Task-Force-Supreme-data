#!/usr/bin/env python3
"""Swedish VTS areas: Transportstyrelsen TSFS 2026:60 (VTS and SRS regulations), bilaga 1-9. From each annex: the
boundary positions it lists (the outline here is their convex hull: the annexes partly follow the shore, so the outline
is approximate) and the reporting lines and points with their positions. Needs pdftotext. Writes vts/se_areas.json."""
import json, os, re, subprocess, time, urllib.request
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
SRC = 'https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf'
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'vts', 'se_areas.json')
for a in range(5):
    try: open('/tmp/tsfs.pdf', 'wb').write(urllib.request.urlopen(urllib.request.Request(SRC, headers={'User-Agent': UA}), timeout=180).read()); break
    except Exception as e: print('retry', e); time.sleep(20 * (a + 1))
else: raise SystemExit('TSFS not reachable')
txt = subprocess.run(['pdftotext', '-layout', '/tmp/tsfs.pdf', '-'], capture_output=True, text=True).stdout
C = re.compile(r"(\d{1,2})°\s*(\d{1,2}[,.]\d+),?\s*'\s*N\s+(\d{1,3})°\s*(\d{1,2}[,.]\d+),?\s*'\s*E")
ll = lambda m: [round(int(m[2]) + float(m[3].replace(',', '.')) / 60, 5), round(int(m[0]) + float(m[1].replace(',', '.')) / 60, 5)]
def hull(P):
    P = sorted(set(map(tuple, P)))
    if len(P) < 3: return [list(p) for p in P]
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    h = lo[:-1] + up[:-1]; return [list(p) for p in h + [h[0]]]
heads = [(m.start(), int(m.group(1)), m.group(2).strip()) for m in re.finditer(r'^Bilaga (\d+)\. VTS-område (\S+)', txt, re.M)]
areas = []
for i, (pos, n, name) in enumerate(heads):
    end = heads[i + 1][0] if i + 1 < len(heads) else txt.find('Bilaga 10. ', pos)
    body = txt[pos:end]
    call = re.search(r'Anropssignal:\s*(.+)', body); vhf = re.search(r'VHF-kanal:\s*(.+)', body)
    cut = min([k for k in (body.find('Rapporteringslinjer'), body.find('Rapporteringspunkter')) if k > 0] or [len(body)])
    pts = [ll(m) for m in C.findall(body[:cut])]
    # a circle arc in the boundary: "avstånd av 4M med medelpunkten i ... position" -> add the circle's extreme points
    for m in re.finditer(r'avstånd av (\d+(?:[,.]\d+)?)\s*M med medelpunkten.*?' + C.pattern, body[:cut], re.S):
        r = float(m.group(1).replace(',', '.')); c = ll(m.groups()[1:]); import math
        k = math.cos(math.radians(c[1]))
        pts += [[round(c[0] + r / 60 / k * math.cos(t), 5), round(c[1] + r / 60 * math.sin(t), 5)] for t in [j * math.pi / 8 for j in range(16)]]
    rep = []
    for m in re.finditer(r'(Rapporterings(?:linje|punkt)\s+\w+)[^\n]*?' + C.pattern, body[cut:]):
        rep.append({'n': m.group(1), 'at': ll(m.groups()[1:])})
    areas.append({'annex': n, 'name': name, 'call': call and call.group(1).strip(), 'vhf': vhf and vhf.group(1).strip(), 'poly': hull(pts) if len(pts) >= 3 else None, 'npts': len(pts), 'reports': rep})
areas = [a for a in areas if a['npts'] or a['reports']]
json.dump({'source': 'Transportstyrelsen TSFS 2026:60, bilaga 1-9', 'url': SRC, 'areas': areas}, open(OUT, 'w'), ensure_ascii=False, indent=0)
for a in areas: print(a['annex'], a['name'], a['call'], a['vhf'], 'boundary pts', a['npts'], 'reports', len(a['reports']))
