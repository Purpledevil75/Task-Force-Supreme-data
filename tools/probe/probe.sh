#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "=== FR SHOM: navigation regulation layers"
curl -sL -m 90 -A "$UA" "https://services.data.shom.fr/INSPIRE/wfs?service=WFS&request=GetCapabilities&version=2.0.0" | grep -oE "<Name>[^<]+</Name>" | grep -iE "fairwy|navlne|rectrc|dwrtcl|dwrtpt|reglem|chenal|trafic|tsslpt|tsezne|prcare" | head -40
for L in REGLEMENTATION_NAVIGATION_BDD_WFS:fairwy DST_BDD_WFS:dwrtpt; do echo "--- $L"; curl -sL -m 60 -A "$UA" "https://services.data.shom.fr/INSPIRE/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=$L&count=1&outputFormat=application/json" | head -c 1500; echo; done
echo "=== NL RWS fis_vnds layers"
curl -sL -m 60 -A "$UA" "https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer?f=json" | grep -oE '"id":[0-9]+,"name":"[^"]+"' | head -80
echo "=== DE BSH"
curl -sL -m 60 -A "$UA" -o /tmp/bsh.xml -w "%{http_code} %{size_download}\n" "https://www.geoseaportal.de/inspire/services/TN_INSPIRE_DS?SERVICE=WFS&REQUEST=GetCapabilities&VERSION=2.0.0"; head -c 300 /tmp/bsh.xml; echo; grep -oE "<[a-z:]*Name>[^<]+<" /tmp/bsh.xml | head -20
echo "=== BE MOW"
curl -sL -m 60 -A "$UA" -o /tmp/be.xml -w "%{http_code} %{size_download}\n" "https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/amt/ows?service=WFS&request=GetCapabilities&version=2.0.0"; head -c 300 /tmp/be.xml; echo; grep -oE "<[a-z:]*Name>[^<]+<" /tmp/be.xml | grep -i "vaar\|geul" | head -20
