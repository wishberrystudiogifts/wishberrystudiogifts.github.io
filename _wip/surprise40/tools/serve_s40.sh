#!/bin/bash
# Surprise 40th (20 Dec 2026, from serve_series.sh): a local copy of the site with the birthday-series products AND the surprise
# 40th in mode 'direct' (no service, no signature), for frame checks and the link-preview picture. Port 8771.
# usage: [PORT=8771] [DIR=/tmp/siteseries] serve_s40.sh [SITE_ROOT]   (videos, 20 Dec: PORT=8772 DIR=/tmp/site-v)
set -e; S=${1:-/home/claude/wishberrystudiogifts.github.io}; D=${DIR:-/tmp/siteseries}; PORT=${PORT:-8771}
rm -rf $D; mkdir -p $D/product; cp -r $S/shared $S/video $D/
for f in $S/product/birthday-*-invitation-* $S/product/surprise-40-*; do cp -r $f $D/product/; done
for n in 60 50 70 80 40; do
  sed -i "s|mode: 'hash',   // SWITCH of the ${n}th birthday|mode: 'direct',   // SWITCH of the ${n}th birthday|" $D/shared/config.js
  grep -q "mode: 'direct',   // SWITCH of the ${n}th" $D/shared/config.js
done
sed -i "s|mode: 'hash',   // SWITCH of the surprise 40th|mode: 'direct',   // SWITCH of the surprise 40th|" $D/shared/config.js
grep -q "mode: 'direct',   // SWITCH of the surprise 40th" $D/shared/config.js
(lsof -i :$PORT -t | xargs -r kill) 2>/dev/null || true
cd $D && nohup python3 -m http.server $PORT >$D.log 2>&1 &
sleep 1; echo "http://127.0.0.1:$PORT/product/"
