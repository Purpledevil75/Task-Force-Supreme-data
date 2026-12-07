#!/bin/bash
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for U in "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&version=2.0.0&request=GetCapabilities" \
         "https://avoinapi.vaylapilvi.fi/vaylatiedot/wfs?service=WFS&request=GetCapabilities" \
         "https://avoinapi.vaylapilvi.fi/vaylatiedot/ogc/features/v1/collections?f=json" ; do
  echo "== $U"; curl -sSL --compressed -A "$UA" -o r.txt -w "%{http_code} %{content_type}\n" "$U"
  python3 -c "
import re;t=open('r.txt',errors='replace').read();print(len(t));print(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<style.*?</style>','',t))[:700].split())" | head -c 900; echo
  grep -o 'Name>[^<]*' r.txt | sort -u | grep -i 'vesi\|navig\|vayla' | head -30
  grep -o '"id" *: *"[^"]*' r.txt | head -60
done
echo "== NWN 2018 ctrl_depth on I lines"
S="https://services5.arcgis.com/HDRa0B57OVrv2E1q/ArcGIS/rest/services/Navigable_Waterway_Network_Lines/FeatureServer/0"
curl -sSL -A "$UA" "$S/query?where=geo_class%3D%27I%27&groupByFieldsForStatistics=ctrl_depth&outStatistics=%5B%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22length%22%2C%22outStatisticFieldName%22%3A%22mi%22%7D%5D&f=json" | python3 -c "
import json,sys;d=json.load(sys.stdin);print(sorted((f['attributes']['ctrl_depth'],round(f['attributes']['mi'])) for f in d['features']))"
