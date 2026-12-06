#!/usr/bin/env bash
P=/tmp/claude-0/pack/Stick3D-Pack
cd /tmp/claude-0/gw/engine
for r in "0-2275" "2276-4551" "4552-6827" "6828-9102"; do
  [ -s $P/02-videos/shutdown-ep3/chunks/c_$r.mp4 ] && continue
  npx remotion render /tmp/claude-0/ai3bundle Shutdown3 $P/02-videos/shutdown-ep3/chunks/c_$r.mp4 --frames=$r --scale=1 --concurrency=4 --muted --timeout=180000 --log=error && echo "DONE $r"
done
echo ALLDONE
