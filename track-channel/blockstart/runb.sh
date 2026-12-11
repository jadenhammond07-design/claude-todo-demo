#!/bin/bash
# rerun each chunk with a fresh browser every 60 frames until all frames exist
cd "$(dirname "$0")"; ./srv.sh
chunk(){ while true; do miss=$(python3 -c "
import os;print(sum(1 for n in range($1,$2) if not (os.path.exists('frb/%04d.json'%n) and os.path.exists('frb/%04d.jpg'%n))))"); [ "$miss" = 0 ] && break; timeout 1500 node rbs.js bs/frames.json frb $1 $2 q >> logb_$1.txt 2>&1; done; }
chunk 0 455 & chunk 455 910 & chunk 910 1365 & chunk 1365 1820 & wait
ls frb/*.jpg | wc -l
