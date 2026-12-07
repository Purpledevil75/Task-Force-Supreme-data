#!/bin/bash
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sSL -A "$UA" -o h.bin "https://maps.helcom.fi/website/MADS/download/?id=c10d49f9-142d-46af-bb65-0a5291d7939f"
grep -io '[^ ]*\(\.zip\|ajax\|url\|fetch\|download\)[^ ]*' h.bin | sort -u | head -40
sed -n '/<script/,/<\/script>/p' h.bin | head -80
