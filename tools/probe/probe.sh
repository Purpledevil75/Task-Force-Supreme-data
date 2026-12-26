#!/bin/bash
# official fairway data for NL / BE / DE / FR: which layers the open WFS services offer (names, counts, one sample)
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
cap(){ echo "=== $1"; curl -sL -m 60 -A "$UA" "$2" | grep -oE "<(wfs:)?Name>[^<]+</(wfs:)?Name>|<Title>[^<]{0,80}</Title>" | head -${3:-60}; echo; }
cap NL-PDOK-navigability "https://service.pdok.nl/rws/vaarweg-netwerk-data-service-bevaarbaarheid/wfs/v2_0?request=GetCapabilities&service=WFS&VERSION=2.0.0"
cap NL-NWB-vaarwegen "https://service.pdok.nl/rws/nationaal-wegenbestand-vaarwegen/wfs/v1_0?request=GetCapabilities&service=WFS&VERSION=2.0.0"
echo "=== NL-RWS-fis_vnds"; curl -sL -m 60 -A "$UA" "https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer?f=json" | head -c 3000; echo
cap DE-BSH-TN "https://www.geoseaportal.de/inspire/services/TN_INSPIRE_DS?SERVICE=WFS&REQUEST=GetCapabilities&VERSION=2.0.0"
cap BE-MOW-amt "https://geoserver.gis.cloud.mow.vlaanderen.be/geoserver/amt/wfs?service=WFS&request=GetCapabilities&version=2.0.0" 80
cap FR-SHOM-INSPIRE "https://services.data.shom.fr/INSPIRE/wfs?service=WFS&request=GetCapabilities&version=2.0.0" 120
