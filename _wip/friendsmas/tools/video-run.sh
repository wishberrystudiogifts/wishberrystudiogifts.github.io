#!/bin/bash
# Friendsmas "Delivered" - the five videos, frame by frame (run once the page's look is final).  bash build/video/run.sh
cd /home/claude/work
U=http://127.0.0.1:8771/product/friendsmas-invitation-1-2026-11-29/index.html
for v in a b c; do
  M=$(python3 tools/delivered-sample-data.py short $v)
  FILL=1.8 X264_EXTRA=bframes=0 MEASURE=build/video/measure-$v.json node tools/render-delivered.js "$U#autoplay=1&m=$M" build/video/friendsmas-1-$v-v2-base.mp4 1080 1920 12.4 '.itxt{visibility:hidden!important}#controls{display:none!important}'
done
M=$(python3 tools/delivered-sample-data.py sample a)
FILL=1.8 node tools/render-delivered.js "$U#autoplay=1&m=$M" build/video/05_Animated-Preview.mp4 1080 1920 12.4 '#controls{display:none!important}'
node tools/render-delivered.js "$U#autoplay=1&m=$M" build/video/listing-video.mp4 1920 1080 12.4 '#controls{display:none!important}'
echo ALL DONE
