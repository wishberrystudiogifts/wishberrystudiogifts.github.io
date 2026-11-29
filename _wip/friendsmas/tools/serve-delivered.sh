#!/bin/bash
# Local test servers for the Friendsmas invitation "Delivered":
#   8771 = a copy of the site with friendsmas-1 in mode 'direct' (guest page opens without a signature; buyer page opens at once)
#   8772 = the site as it is (mode 'hash')
SITE=/home/claude/wishberrystudiogifts.github.io; D=/home/claude/work/site-direct
rm -rf $D; mkdir -p $D
for f in $SITE/*; do n=$(basename $f); [ "$n" = shared ] || ln -s $f $D/$n; done
cp -r $SITE/shared $D/shared
python3 - <<PY
p='$D/shared/config.js'; s=open(p).read()
o="      mode: 'hash',   // SWITCH of the Friendsmas invitation"; assert s.count(o)==1
open(p,'w').write(s.replace(o,"      mode: 'direct',   // SWITCH of the Friendsmas invitation"))
PY
pkill -f "pages-server.mjs --port=877" 2>/dev/null; sleep 0.3
nohup node $SITE/service/tools/pages-server.mjs --port=8771 --root=$D > /tmp/ps8771.log 2>&1 &
nohup node $SITE/service/tools/pages-server.mjs --port=8772 --root=$SITE > /tmp/ps8772.log 2>&1 &
sleep 1; curl -s -o /dev/null -w "8771 %{http_code}\n" http://127.0.0.1:8771/product/friendsmas-invitation-1-2026-11-29/index.html; curl -s -o /dev/null -w "8772 %{http_code}\n" http://127.0.0.1:8772/shared/config.js
