#!/bin/bash
# Kiel Canal centre line from OpenStreetMap (ODbL): Geofabrik extract of Schleswig-Holstein, osmium
set -e
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
sudo apt-get install -y -q osmium-tool > /dev/null
curl -sSL -A "$UA" -o sh.pbf https://download.geofabrik.de/europe/germany/schleswig-holstein-latest.osm.pbf; ls -la sh.pbf
osmium tags-filter -o kc.pbf sh.pbf w/waterway=canal --overwrite
osmium export -f geojson -o kc.geojson kc.pbf --overwrite
python3 - <<'PY'
import json, math
d=json.load(open('kc.geojson'))
F=[f for f in d['features'] if f['geometry']['type']=='LineString' and any(k in (f['properties'].get('name') or '') for k in ('Nord-Ostsee','Kiel Canal'))]
print('ways', len(F), sorted(set(f['properties'].get('name') for f in F)))
segs=[[(round(x,5),round(y,5)) for x,y in f['geometry']['coordinates']] for f in F]
path=segs.pop(0)
while segs:
    e=path[-1]; s0=path[0]; best=None
    for i,s in enumerate(segs):
        if s[0]==e: best=(i,s,False); break
        if s[-1]==e: best=(i,s[::-1],False); break
        if s[-1]==s0: best=(i,s,True); break
        if s[0]==s0: best=(i,s[::-1],True); break
    if not best: break
    i,s,front=best; segs.pop(i); path = s[:-1]+path if front else path+s[1:]
print('chained', len(path), 'left', len(segs), [ (s[0],s[-1],len(s)) for s in segs][:10], path[0], path[-1])
def dp(pts, tol):
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); (ax,ay),(bx,by)=pts[a],pts[b]; c=math.cos(math.radians((ay+by)/2)); dx,dy=(bx-ax)*c,by-ay; L=math.hypot(dx,dy); bd,bi=-1,-1
        for i in range(a+1,b):
            px,py=(pts[i][0]-ax)*c,pts[i][1]-ay; dd=abs(px*dy-py*dx)/L if L else math.hypot(px,py)
            if dd>bd: bd,bi=dd,i
        if bd>tol: keep[bi]=True; st+=[(a,bi),(bi,b)]
    return [p for p,k in zip(pts,keep) if k]
print('KIELCANAL', json.dumps(dp(path, 0.0004)))
PY
