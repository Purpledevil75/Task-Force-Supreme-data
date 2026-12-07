#!/bin/bash
# Kiel Canal centre line from OpenStreetMap (ODbL) through the public Overpass API
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
Q='[out:json][timeout:120];way["waterway"="canal"]["name"~"Nord-Ostsee-Kanal|Kiel Canal"](53.8,9.0,54.45,10.25);out geom;'
curl -sS -A "$UA" --data-urlencode "data=$Q" https://overpass-api.de/api/interpreter -o kc.json; ls -la kc.json; head -c 700 kc.json; echo
python3 - <<'PY'
import json, math
d=json.load(open('kc.json')); W=[e for e in d['elements'] if e['type']=='way']
print('ways', len(W), [ (w['id'], w.get('tags',{}).get('name'), len(w['geometry'])) for w in W][:20])
segs=[[ (round(p['lon'],5), round(p['lat'],5)) for p in w['geometry']] for w in W]
# chain
path=segs.pop(0)
while segs:
    e=path[-1]; s0=path[0]; best=None
    for i,s in enumerate(segs):
        for cand,rev,front in ((s,False,False),(s[::-1],True,False)):
            pass
        if s[0]==e: best=(i,s,False); break
        if s[-1]==e: best=(i,s[::-1],False); break
        if s[-1]==s0: best=(i,s,True); break
        if s[0]==s0: best=(i,s[::-1],True); break
    if not best: break
    i,s,front=best; segs.pop(i)
    path = s[:-1]+path if front else path+s[1:]
print('chained', len(path), 'left', len(segs), path[0], path[-1])
def dp(pts, tol):
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); (ax,ay),(bx,by)=pts[a],pts[b]; c=math.cos(math.radians((ay+by)/2)); dx,dy=(bx-ax)*c,by-ay; L=math.hypot(dx,dy); bd,bi=-1,-1
        for i in range(a+1,b):
            px,py=(pts[i][0]-ax)*c,pts[i][1]-ay; d=abs(px*dy-py*dx)/L if L else math.hypot(px,py)
            if d>bd: bd,bi=d,i
        if bd>tol: keep[bi]=True; st+=[(a,bi),(bi,b)]
    return [p for p,k in zip(pts,keep) if k]
s=dp(path, 0.0004)
print('KIELCANAL', json.dumps(s))
PY
