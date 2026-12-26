#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
R="https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer"
for L in 55 58 48 54; do echo "=== NL layer $L"; curl -sL -m 60 -A "$UA" "$R/$L?f=json" | grep -oE '"(name|type|geometryType|maxRecordCount)":"?[^,"]+' | head -30 | tr '\n' ' '; echo
  curl -sL -m 60 -A "$UA" "$R/$L/query?where=1%3D1&returnCountOnly=true&f=json"; echo
  curl -sL -m 60 -A "$UA" "$R/$L/query?where=1%3D1&outFields=*&resultRecordCount=1&outSR=4326&f=geojson" | head -c 1200; echo; done
S="https://services.data.shom.fr/INSPIRE/wfs?service=WFS&version=2.0.0&request=GetFeature&srsName=EPSG:4326&outputFormat=application/json"
for L in rectrc_line navlne_line fairwy_polygon; do echo "=== FR $L"; curl -sL -m 60 -A "$UA" "$S&typeNames=REGLEMENTATION_NAVIGATION_BDD_WFS:$L&resultType=hits" | head -c 400; echo
  curl -sL -m 60 -A "$UA" "$S&typeNames=REGLEMENTATION_NAVIGATION_BDD_WFS:$L&count=1" | head -c 1500; echo; done
