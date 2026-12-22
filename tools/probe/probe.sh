#!/bin/bash
# Finnish Transport Infrastructure Agency (Väylävirasto) open WFS, CC BY 4.0, no registration: the feature types
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sL -A "$UA" "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&request=getCapabilities" -o cap.xml; ls -la cap.xml
python3 - <<'PY'
import re
t=open('cap.xml',encoding='utf-8',errors='replace').read()
for m in re.finditer(r'<(?:wfs:)?FeatureType>.*?<(?:wfs:)?Name>([^<]+)</(?:wfs:)?Name>.*?<(?:wfs:)?Title>([^<]*)</', t, re.S):
    n=m.group(1)
    if re.search(r'vayla|vesi|navi|linja|syv|alue|tss|reitti', n, re.I): print(n,'|',m.group(2))
PY
for L in vaylatiedot:navigointilinjat vaylatiedot:vaylaalueet; do
  curl -sL -A "$UA" "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&version=2.0.0&request=GetFeature&typeNames=$L&count=2&outputFormat=application/json" | head -c 1500; echo; done
