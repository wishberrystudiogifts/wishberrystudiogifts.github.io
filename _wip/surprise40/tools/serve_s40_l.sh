#!/bin/bash
# serve_s40_l.sh (20 Dec): copy of serve_s40.sh for the listing pictures - own port 8773 and folder /tmp/site-l (8771 is used by others).
# Surprise 40th (20 Dec 2026, from serve_series.sh): a local copy of the site with the birthday-series products AND the surprise
# 40th in mode 'direct' (no service, no signature), for frame checks and the link-preview picture. Port 8773 (listing helper copy, /tmp/site-l).
# usage: serve_s40.sh [SITE_ROOT]
set -e; S=${1:-/home/claude/wishberrystudiogifts.github.io}; D=/tmp/site-l
rm -rf $D; mkdir -p $D/product; cp -r $S/shared $S/video $D/
for f in $S/product/birthday-*-invitation-* $S/product/surprise-40-*; do cp -r $f $D/product/; done
for n in 60 50 70 80 40; do
  sed -i "s|mode: 'hash',   // SWITCH of the ${n}th birthday|mode: 'direct',   // SWITCH of the ${n}th birthday|" $D/shared/config.js
  grep -q "mode: 'direct',   // SWITCH of the ${n}th" $D/shared/config.js
done
sed -i "s|mode: 'hash',   // SWITCH of the surprise 40th|mode: 'direct',   // SWITCH of the surprise 40th|" $D/shared/config.js
grep -q "mode: 'direct',   // SWITCH of the surprise 40th" $D/shared/config.js
(lsof -i :8773 -t | xargs -r kill) 2>/dev/null || true
cd $D && nohup python3 -m http.server 8773 >/tmp/site-l.log 2>&1 &
sleep 1; echo "http://127.0.0.1:8773/product/"
