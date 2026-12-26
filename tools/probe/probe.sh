#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
R="https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer"
for L in 61 67 209 28; do echo "=== NL layer $L"; curl -sL -m 60 -A "$UA" "$R/$L?f=json" | grep -oE '"(name|geometryType)":"[^"]+' | head -25 | tr '\n' ' '; echo
  curl -sL -m 60 -A "$UA" "$R/$L/query?where=1%3D1&returnCountOnly=true&f=json"; echo
  curl -sL -m 60 -A "$UA" "$R/$L/query?where=1%3D1&outFields=*&returnGeometry=false&resultRecordCount=60&f=json" | python3 -c "import json,sys;d=json.load(sys.stdin);[print(json.dumps(f['attributes'],ensure_ascii=False)[:300]) for f in d.get('features',[])[:60]]"; done
