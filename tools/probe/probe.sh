#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sL -m 60 -A "$UA" "https://services.kystverket.no/wfs.ashx?service=WFS&version=1.1.0&request=GetFeature&typeName=layer_696&srsName=EPSG:4326&outputFormat=json" | head -c 700; echo
for L in layer_696; do echo "=== $L"
curl -sL -m 120 -A "$UA" "https://services.kystverket.no/wfs.ashx?service=WFS&version=1.1.0&request=GetFeature&typeName=$L" > /tmp/$L.out; ls -la /tmp/$L.out | awk '{print $5}'; head -c 2500 /tmp/$L.out; echo
grep -oE "<[a-zA-Z_:]+>[^<]{1,80}</" /tmp/$L.out | grep -v posList | sort | uniq -c | sort -rn | head -40
done
