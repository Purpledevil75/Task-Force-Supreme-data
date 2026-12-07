#!/bin/bash
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "== Finland feature types"
curl -sSL --compressed -A "$UA" -o fi.xml "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&version=2.0.0&request=GetCapabilities"
grep -o 'Name>[^<]*' fi.xml | sort -u | head -80
echo "== Finland INSPIRE tn-w"
curl -sSL --compressed -A "$UA" -o fw.xml "https://avoinapi.vaylapilvi.fi/inspirepalvelu/tn-w/wfs?request=getcapabilities"
ls -la fw.xml; grep -o 'Name>[^<]*' fw.xml | sort -u | head -20
echo "== NWN class stats"
S="https://services5.arcgis.com/HDRa0B57OVrv2E1q/ArcGIS/rest/services/Navigable_Waterway_Network_Lines/FeatureServer/0"
curl -sSL -A "$UA" "$S/query?where=1%3D1&groupByFieldsForStatistics=geo_class,wtwy_type,func_class&outStatistics=%5B%7B%22statisticType%22%3A%22count%22%2C%22onStatisticField%22%3A%22objectid%22%2C%22outStatisticFieldName%22%3A%22n%22%7D%2C%7B%22statisticType%22%3A%22sum%22%2C%22onStatisticField%22%3A%22length%22%2C%22outStatisticFieldName%22%3A%22mi%22%7D%5D&f=json" | python3 -c "
import json,sys;d=json.load(sys.stdin)
for f in sorted(d.get('features',[]),key=lambda f:-f['attributes']['n']): a=f['attributes'];print(a)
print(d.get('error'))"
for W in 1 2 3 4 5 6 7 8 9 10 11 12 13; do curl -sSL -A "$UA" "$S/query?where=wtwy_type%3D$W&outFields=linkname,geo_class,ctrl_depth&resultRecordCount=4&returnGeometry=false&f=json" | python3 -c "import json,sys;d=json.load(sys.stdin);print($W,[tuple(f['attributes'].values()) for f in d.get('features',[])])"; done
echo "== newer NWN (NGDA hub)"
curl -sSL -A "$UA" -o nwn.gpkg -w "%{http_code} %{size_download}\n" "https://ngda-transportation-geoplatform.hub.arcgis.com/api/download/v1/items/06037f2b23ff401aa1d379c2632a58f6/geoPackage?layers=1"
file nwn.gpkg; python3 -c "
import sqlite3;c=sqlite3.connect('nwn.gpkg');print(c.execute('select table_name,last_change from gpkg_contents').fetchall())
t=c.execute('select table_name from gpkg_contents').fetchone()[0];print(c.execute(f'select count(*) from \"{t}\"').fetchone(), [r[1] for r in c.execute(f'pragma table_info(\"{t}\")')])" 2>&1 | tail -3
