#!/bin/bash
# local copy of the site with the 60th in mode 'direct' (no service, no signature) for frame checks; port 8795
# usage: serve_toast.sh SITE_ROOT
set -e; S=${1:-/home/claude/wishberrystudiogifts.github.io}; D=/tmp/site60
rm -rf $D; mkdir -p $D/product; cp -r $S/shared $S/video $D/; cp -r $S/product/birthday-60-invitation-1-2026-12-02 $D/product/
sed -i "s|mode: 'hash',   // SWITCH of the 60th birthday|mode: 'direct',   // SWITCH of the 60th birthday|" $D/shared/config.js
grep -q "mode: 'direct',   // SWITCH of the 60th" $D/shared/config.js
(lsof -i :8795 -t | xargs -r kill) 2>/dev/null || true
cd $D && nohup python3 -m http.server 8795 >/tmp/site60.log 2>&1 &
sleep 1; echo "http://127.0.0.1:8795/product/birthday-60-invitation-1-2026-12-02/"
