#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for u in "https://services.kystverket.no/wfs.ashx?service=WFS&request=GetCapabilities" "https://a3cloudmap.kystverket.no/wfs.ashx?service=WFS&request=GetCapabilities"; do
 echo "=== $u"; curl -sL -m 90 -A "$UA" "$u" > /tmp/cap.xml; ls -la /tmp/cap.xml | awk '{print $5}'
 python3 - <<'P'
import re
s=open('/tmp/cap.xml',encoding='utf8',errors='ignore').read()
for m in re.finditer(r'<(?:wfs:)?FeatureType>.*?<(?:wfs:)?Name>([^<]+)</(?:wfs:)?Name>.*?<(?:wfs:)?Title>([^<]*)</(?:wfs:)?Title>', s, re.S):
    n,t=m.groups()
    if re.search(r'(?i)vts|traf|sjøtraf|rute|route|led|meld|rapport|los', n+t): print(n,'|',t)
print(re.findall(r'(?i)<(?:ows:)?AccessConstraints>([^<]{0,200})', s)[:2])
P
done
