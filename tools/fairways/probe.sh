#!/bin/bash
# What the fairway / traffic-density sources offer (run once from the probe workflow)
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
echo "== Kystverket ATOM feeds"
for f in HovedledBiled_AtomFeedGML HovedledBiled_AtomFeedFGDB HovedledBiled_AtomFeedSOSI HovedledBiled_AtomFeedSHAPE HovedledBiled_AtomFeedGeoJSON; do
  echo "-- $f"; curl -sL -A "$UA" "https://nedlasting.geonorge.no/geonorge/ATOM-feeds/$f.xml" | grep -o '<link[^>]*href="[^"]*"[^>]*>' | grep -i -E 'zip|gml|landsdekkende|0000|hele' | head -5
  curl -sL -A "$UA" "http://nedlasting2.geonorge.no/geonorge/ATOM-feeds/$f.xml" | grep -o 'href="[^"]*"' | head -6
done
echo "== Kystverket WFS"
curl -sL -A "$UA" "https://services.kystverket.no/wfs.ashx?service=WFS&request=GetCapabilities" | grep -o '<Name>[^<]*</Name>' | head -30
curl -sL -A "$UA" "https://wfs.geonorge.no/skwms1/wfs.hovedled_biled?service=WFS&request=GetCapabilities" | grep -o -E '<(wfs:)?Name>[^<]*</(wfs:)?Name>' | head -20
echo "== Vaylavirasto WFS"
curl -sL -A "$UA" "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&request=getCapabilities" | grep -o -E '<(wfs:)?Name>[^<]*</(wfs:)?Name>' | grep -i -E 'vayla|navig|syvyys|vesi' | head -40
echo "== EMODnet"
for u in "https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments/EMODnet_HA_Vessel_Density_all_2017-2023.zip" ; do curl -sIL -A "$UA" "$u" | grep -i -E 'HTTP/|content-length|content-type' ; done
curl -sL -A "$UA" "https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments" | grep -o -E '"(url|filename|size)"[^,]*' | head -40
curl -sL -A "$UA" "https://emodnet.ec.europa.eu/geonetwork/srv/api/records/74eef9c6-13fe-4630-b935-f26871c8b661/attachments" | grep -o -E '"(url|filename|size)"[^,]*' | head -20
