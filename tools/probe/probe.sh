#!/bin/bash
UA="TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)"
sudo apt-get install -y -q poppler-utils >/dev/null 2>&1
curl -sL -m 120 -A "$UA" -o /tmp/e.pdf "https://www.riigiteataja.ee/akt/121102025010.pdf"; ls -la /tmp/e.pdf; pdftotext -layout /tmp/e.pdf /tmp/e.txt; wc -l /tmp/e.txt
grep -n "Traffic\|kanal\|piirkond\b\|§ " /tmp/e.txt | head -60
sed -n '1,400p' /tmp/e.txt | grep -v "^\s*$" | head -260
