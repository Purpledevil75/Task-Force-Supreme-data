#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "== EE"
for u in "https://inspire.geoportaal.ee/geoserver/TN_navigatsioonimargid/wfs?service=WFS&version=2.0.0&request=GetCapabilities" "https://inspire.geoportaal.ee/geoserver/TN_veetransport/wfs?service=WFS&version=2.0.0&request=GetCapabilities" "https://inspire.geoportaal.ee/geoserver/wfs?service=WFS&version=2.0.0&request=GetCapabilities"; do
  curl -sL -A "$UA" -o c.xml -w "%{http_code} %{size_download} $u\n" "$u"; grep -o '<Name>[^<]*</Name>' c.xml | grep -i 'tn\|vee\|faar\|water' | head -20; done
echo "== NL"
curl -sL -A "$UA" -o n.xml -w "%{http_code} %{size_download}\n" "https://service.pdok.nl/rws/vaarweg-netwerk-data-service-bevaarbaarheid/wfs/v2_0?request=GetCapabilities&service=WFS&VERSION=2.0.0"
grep -o '<Name>[^<]*</Name>' n.xml | head; 
curl -sL -A "$UA" "https://service.pdok.nl/rws/vaarweg-netwerk-data-service-bevaarbaarheid/wfs/v2_0?service=WFS&version=2.0.0&request=GetFeature&typeNames=vaarweg-netwerk-data-service-bevaarbaarheid:l_navigability&count=2&outputFormat=application/json" | head -c 1500; echo
