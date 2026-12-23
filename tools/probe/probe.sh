#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
B="https://inspire.geoportaal.ee/geoserver/TN_veetransport/wfs?service=WFS&version=2.0.0&request=GetFeature&srsName=EPSG:4326&outputFormat=application/json"
for L in WaterwayLink FairwayArea; do echo "== $L"; curl -sL -A "$UA" "$B&typeNames=TN_veetransport:TN.WaterTransportNetwork.$L&count=2" | head -c 2500; echo; 
curl -sL -A "$UA" "$B&typeNames=TN_veetransport:TN.WaterTransportNetwork.$L&resultType=hits" | head -c 400; echo; done
