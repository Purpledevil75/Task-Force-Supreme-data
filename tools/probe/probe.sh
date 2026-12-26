#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for L in layer_696 layer_702; do echo "=== $L"
curl -sL -m 120 -A "$UA" "https://services.kystverket.no/wfs.ashx?service=WFS&version=1.1.0&request=GetFeature&typeName=$L&srsName=EPSG:4326&outputFormat=json" > /tmp/$L.out; ls -la /tmp/$L.out | awk '{print $5}'; head -c 300 /tmp/$L.out; echo
python3 - "$L" <<'P'
import json,sys
try:
  d=json.load(open('/tmp/%s.out'%sys.argv[1])); f=d.get('features',[]); print('features',len(f))
  for x in f[:25]: print(json.dumps(x.get('properties'),ensure_ascii=False)[:300], (x.get('geometry') or {}).get('type'), str((x.get('geometry') or {}).get('coordinates'))[:80])
except Exception as e: print('not json', e)
P
done
