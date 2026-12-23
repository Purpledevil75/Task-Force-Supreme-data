#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "== FI"; curl -sL -A "$UA" -o cap.xml -w "%{http_code} %{size_download}\n" "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&request=getCapabilities"
grep -o '<Name>[^<]*</Name>' cap.xml | grep -i 'vayla\|navi\|linja\|alue' | head -30
echo "== SE"; curl -sL -A "$UA" -o se.xml -w "%{http_code} %{size_download}\n" "https://geokatalog.sjofartsverket.se/MapService/wfs.axd/InspireAu?service=WFS&request=GetCapabilities"
grep -o '<Name>[^<]*</Name>' se.xml | head -30; head -c 400 se.xml; echo
