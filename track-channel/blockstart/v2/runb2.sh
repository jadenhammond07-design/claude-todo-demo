#!/bin/bash
# rerun each chunk with a fresh browser every 60 frames until all frames exist
cd "$(dirname "$0")"; ./srv.sh
chunk(){ while true; do miss=$(python3 -c "
import os;print(sum(1 for n in range($1,$2) if not (os.path.exists('frb2/%04d.json'%n) and os.path.exists('frb2/%04d.jpg'%n))))"); [ "$miss" = 0 ] && break; timeout 1500 node rbs.js bs2/frames2.json frb2 $1 $2 q >> logc2_$1.txt 2>&1; done; }
chunk 0 267 & chunk 267 534 & chunk 534 800 & chunk 800 1066 & wait
ls frb2/*.jpg | wc -l
