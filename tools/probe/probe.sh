#!/bin/bash
cd /tmp; UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sSL -A "$UA" -o h.bin -w "%{http_code} %{content_type} %{url_effective}\n" "https://maps.helcom.fi/website/MADS/download/?id=c10d49f9-142d-46af-bb65-0a5291d7939f"
file h.bin; head -c 3000 h.bin | python3 -c "import sys,re;t=sys.stdin.read();print(re.findall(r'(?:href|src|action)=[\"\x27]([^\"\x27]+)',t)[:40]);print(re.sub(r'<[^>]+>',' ',t)[:800])"
curl -sSL -A "$UA" "https://metadata.helcom.fi/geonetwork/srv/api/records/c10d49f9-142d-46af-bb65-0a5291d7939f/formatters/xml" | grep -o 'https\?://[^<"]*' | sort -u | head -20
