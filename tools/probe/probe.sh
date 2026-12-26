#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "=== FI vaylatiedot layers"
curl -sL -m 120 -A "$UA" "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&request=getCapabilities" | grep -oE "<Name>[^<]+</Name>" | sed 's/<[^>]*>//g' | grep -iE "vts|ilmoit|rdocal|luots|pilot|liikenne|sector|alue" | head -60
echo "=== Traficom WFS?"
for u in "https://julkinen.traficom.fi/inspirepalvelu/avoin/wfs?request=GetCapabilities&service=WFS" "https://julkinen.traficom.fi/inspirepalvelu/avoin/wms?request=GetCapabilities&service=WMS"; do echo "-- $u"; curl -sL -m 60 -A "$UA" "$u" | grep -oE "<(Name|wfs:Name)>[^<]+</(Name|wfs:Name)>" | sed 's/<[^>]*>//g' | grep -iE "vts|rdocal|pilot" | head; done
echo "=== BSH Fahrtgebiete"
curl -sL -m 60 -A "$UA" "https://gdi.bsh.de/en/feed/Fahrtgebiete-und-Navigationsregeln-in-deutschen-Gewaessern.xml" | head -c 1500; echo
curl -sL -m 60 -A "$UA" "https://gdi.bsh.de/mapservice_gs/NAUTHIS_RulesInEEZ/wfs?service=WFS&request=GetCapabilities" | grep -oE "<Name>[^<]+</Name>" | head -40
