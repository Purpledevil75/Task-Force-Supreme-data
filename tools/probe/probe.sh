#!/bin/bash
# Block 2 probe: official open fairway / waterway sources (public, no sign-in)
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "== Finland (Vaylavirasto open WFS, CC BY 4.0)"
curl -sSL --compressed -A "$UA" -o fi.xml "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&version=2.0.0&request=GetCapabilities"
ls -la fi.xml; grep -o '<Name>[^<]*' fi.xml | grep -i 'vesi\|vayla\|navig\|linja\|alue' | head -40
for L in vesivaylatiedot:navigointilinjat vaylatiedot:navigointilinjat; do
  curl -sSL --compressed -A "$UA" -o nl.json "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=$L&count=2&outputFormat=application/json&srsName=EPSG:4326"
  echo "-- $L"; head -c 1500 nl.json; echo
done
echo "== US National Waterway Network (USACE / BTS NTAD, public domain)"
S="https://services5.arcgis.com/HDRa0B57OVrv2E1q/ArcGIS/rest/services/Navigable_Waterway_Network_Lines/FeatureServer"
curl -sSL -A "$UA" "$S?f=json" | head -c 800; echo
curl -sSL -A "$UA" "$S/0?f=json" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('name'),d.get('maxRecordCount'),[f['name'] for f in d.get('fields',[])])"
curl -sSL -A "$UA" "$S/0/query?where=1%3D1&returnCountOnly=true&f=json"; echo
# Mississippi at Convent / St James, Welland Canal, Bay of Quinte, Baltimore
for B in "-91.0,29.9,-90.6,30.2" "-79.30,42.85,-79.15,43.25" "-77.5,44.0,-77.0,44.25" "-76.65,39.15,-76.4,39.3"; do
  curl -sSL -A "$UA" "$S/0/query?geometry=$B&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json" | python3 -c "
import json,sys;d=json.load(sys.stdin);F=d.get('features',[]);print('$B',len(F),[ {k:v for k,v in f['attributes'].items() if k.lower() in ('linkname','rivername','func_class','geo_class','wtwy_type','non_us','chart_id','status')} for f in F[:4]])"
done
