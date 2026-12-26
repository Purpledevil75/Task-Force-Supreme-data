#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
R="https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer/54/query"
echo "=== NL depth values"; curl -sL -m 90 -A "$UA" "$R?where=1%3D1&outFields=name,minimaldepthlowerlimit,minimaldepthupperlimit,referencelevel&returnGeometry=false&f=json&resultRecordCount=2000" | python3 -c "
import json,sys,collections;d=json.load(sys.stdin);F=[f['attributes'] for f in d.get('features',[])];print(len(F));v=[f['minimaldepthlowerlimit'] for f in F];print(collections.Counter(type(x).__name__ for x in v));print(sorted([x for x in v if isinstance(x,(int,float))])[-15:]);print([f for f in F if f['minimaldepthlowerlimit'] and f['minimaldepthlowerlimit']>500][:5]);print([f['name'] for f in F if 'Waterweg' in (f['name'] or '') or 'Schelde' in (f['name'] or '')][:10])"
S="https://services.data.shom.fr/INSPIRE/wfs?service=WFS&version=2.0.0&request=GetFeature&srsName=EPSG:4326&outputFormat=application/json&typeNames=REGLEMENTATION_NAVIGATION_BDD_WFS:rectrc_line"
for q in "&count=1000&startIndex=0" "&count=1000" "&count=500&startIndex=500&sortBy=pgid"; do echo "--- $q"; curl -sL -m 90 -A "$UA" -w " HTTP%{http_code}" "$S$q" | head -c 300; echo; done
