#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for N in Shipping-areas-and-navigational-rules-in-german-waters-WFS Transport-Networks-Water-Transport-Network-WFS Water-Transport-Network-WFS Navigation-marks-according-to-S-57-WFS Maritime-Spatial-Plan-in-the-German-Maritime-Area-WFS; do
  echo "=== $N"; curl -sL -m 60 -A "$UA" -w " HTTP%{http_code}\n" "https://gdi.bsh.de/en/mapservice/$N?SERVICE=WFS&REQUEST=GetCapabilities&VERSION=2.0.0" -o /tmp/c.xml | tail -1; grep -oE "<(wfs:)?Name>[^<]+<" /tmp/c.xml | head -30; done
