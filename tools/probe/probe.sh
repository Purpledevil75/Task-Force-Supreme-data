#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
B="https://julkinen.traficom.fi/inspirepalvelu/avoin/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=application/json&srsName=EPSG:4326&typeNames="
curl -sL -m 60 -A "$UA" "https://julkinen.traficom.fi/inspirepalvelu/avoin/wfs?request=GetCapabilities&service=WFS" | grep -oiE "<(ows:)?(Fees|AccessConstraints|Abstract)>[^<]{0,400}" | head -5
for L in VTSArea_A Rdocal_L Rdocal_P PilotBoardingPlace_P; do echo "=== $L"; curl -sL -m 120 -A "$UA" "${B}avoin:$L" > /tmp/$L.json; ls -la /tmp/$L.json | awk '{print $5}'
python3 -c "
import json,sys;d=json.load(open('/tmp/$L.json'));f=d.get('features',[]);print(len(f))
for x in f[:40]:
  g=x.get('geometry') or {}; print(json.dumps(x['properties'],ensure_ascii=False)[:330], g.get('type'))
" 2>&1 | head -45; done
