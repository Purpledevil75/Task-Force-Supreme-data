#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for u in "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&request=GetCapabilities&version=2.0.0" "https://avoinapi.vaylapilvi.fi/vaylatiedot/wfs?service=WFS&request=GetCapabilities"; do
  echo "== $u"; curl -sL -A "$UA" "$u" -o /tmp/cap.xml; ls -la /tmp/cap.xml; head -c 300 /tmp/cap.xml; echo; grep -o -E '<(wfs:)?Name>[^<]*</(wfs:)?Name>' /tmp/cap.xml | head -80; done
echo "== EMODnet attachments"
curl -sL -A "$UA" -H 'Accept: application/json' "https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments" | head -c 3000; echo
curl -sL -A "$UA" -H 'Accept: application/json' "https://emodnet.ec.europa.eu/geonetwork/srv/api/records/74eef9c6-13fe-4630-b935-f26871c8b661/attachments" | head -c 2000; echo
