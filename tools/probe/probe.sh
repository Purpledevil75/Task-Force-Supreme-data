#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
sudo apt-get install -y -q poppler-utils >/dev/null 2>&1
curl -sL -m 120 -A "$UA" -o /tmp/t.pdf "https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf"; ls -la /tmp/t.pdf; file /tmp/t.pdf
pdftotext -layout /tmp/t.pdf /tmp/t.txt; wc -l /tmp/t.txt
sed -n '1,60p' /tmp/t.txt
grep -n "Bilaga\|VHF\|kanal" /tmp/t.txt | head -60
awk '/Bilaga 3/{f++} f>=2' /tmp/t.txt | head -120
