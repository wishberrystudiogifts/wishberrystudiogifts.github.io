#!/bin/bash
# Local copy of the site with the birthday-series products (60th, 50th, 70th, 80th) in mode 'direct' (no service, no signature), for frame checks
# and link-preview pictures. Port 8771. usage: serve_series.sh [SITE_ROOT]
set -e; S=${1:-/home/claude/wishberrystudiogifts.github.io}; D=/tmp/siteseries
rm -rf $D; mkdir -p $D/product; cp -r $S/shared $S/video $D/
for f in $S/product/birthday-*-invitation-*; do cp -r $f $D/product/; done
for n in 60 50 70 80 40; do
  sed -i "s|mode: 'hash',   // SWITCH of the ${n}th birthday|mode: 'direct',   // SWITCH of the ${n}th birthday|" $D/shared/config.js
  grep -q "mode: 'direct',   // SWITCH of the ${n}th" $D/shared/config.js
done
(lsof -i :8771 -t | xargs -r kill) 2>/dev/null || true
cd $D && nohup python3 -m http.server 8771 >/tmp/siteseries.log 2>&1 &
sleep 1; echo "http://127.0.0.1:8771/product/"
