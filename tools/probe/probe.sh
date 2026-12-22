#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
curl -sL -A "$UA" -D - "https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=wfs&request=getCapabilities" -o cap.xml | head -20
head -c 600 cap.xml; echo; python3 -c "
import re;t=open('cap.xml',errors='replace').read();print(re.sub(r'<[^>]+>',' ',t)[:1500])"
curl -sL -A "$UA" -D - "https://avoinapi.vaylapilvi.fi/inspirepalvelu/tn-w/wfs?request=getcapabilities" -o cap2.xml | head -5; head -c 300 cap2.xml; echo
grep -o '<Name>[^<]*</Name>' cap2.xml | head -20
