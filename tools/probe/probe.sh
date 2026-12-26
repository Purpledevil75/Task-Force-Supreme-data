#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
for s in NAUTHIS_AidsAndServices NAUTHIS_SkinOfTheEarth NAUTHIS_Hydrography NAUTHIS_RoutingMeasures NAUTHIS_RulesInEEZ Fahrtgebiete Befahrensregeln; do for t in wfs wms; do
 u="https://gdi.bsh.de/mapservice_gs/$s/$t?service=${t^^}&request=GetCapabilities"; c=$(curl -sL -m 60 -A "$UA" "$u"); echo "=== $s $t $(echo -n "$c" | wc -c)"
 echo "$c" | grep -oE "<(wfs:)?Name>[^<]+</(wfs:)?Name>" | sed 's/<[^>]*>//g' | grep -iE "vts|rdocal|radio|traffic|call|report|sector|melde" | head -10
done; done
