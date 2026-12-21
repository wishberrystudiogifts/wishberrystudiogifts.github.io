#!/bin/bash
# Galentine's "Love Is in the Air" (21 Dec 2026, from serve_s40.sh): a local copy of the site with the Galentine's product in
# mode 'direct' (no service, no signature), for frame checks, face pictures and the link-preview picture. Port 8781.
# usage: [PORT=8781] [DIR=/tmp/site-gal] serve_gal.sh [SITE_ROOT]      stop: kill the PID it prints (or: lsof -i :PORT -t | xargs kill)
set -e; S=${1:-/home/claude/wishberrystudiogifts.github.io}; D=${DIR:-/tmp/site-gal}; PORT=${PORT:-8781}
if lsof -i :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then echo "port $PORT is in use - choose another: PORT=... $0" >&2; exit 1; fi
rm -rf $D; mkdir -p $D/product; cp -r $S/shared $S/video $D/
cp -r $S/product/galentines-invitation-1-2026-12-21 $D/product/
sed -i "s|mode: 'hash',   // SWITCH of the Galentine's|mode: 'direct',   // SWITCH of the Galentine's|" $D/shared/config.js
grep -q "mode: 'direct',   // SWITCH of the Galentine's" $D/shared/config.js
cd $D; nohup python3 -m http.server $PORT --bind 127.0.0.1 >$D.log 2>&1 &
echo "PID $!"
sleep 1; echo "http://127.0.0.1:$PORT/product/galentines-invitation-1-2026-12-21/"
