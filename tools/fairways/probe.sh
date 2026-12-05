#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sL -A "$UA" -H 'Accept: application/json' "https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments" | python3 -c "import json,sys; [print(a['filename'], a['size']) for a in json.load(sys.stdin)]"
curl -sL -A "$UA" "https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments/EMODnet_HA_Vessel_Density_09Avg.zip" -o d.zip && unzip -l d.zip | head -20
