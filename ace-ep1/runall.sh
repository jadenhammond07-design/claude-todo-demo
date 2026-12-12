#!/bin/bash
cd "$(dirname "$0")"; N=14570; OUT=fr
chunk(){ while true; do miss=$(python3 -c "
import os;print(sum(1 for f in range($1,$2) if not os.path.exists('$OUT/%05d.jpg'%f)))"); [ "$miss" = 0 ] && break; timeout 1200 node rn.js $OUT $1 $2 1 0.75 >> log_$1.txt 2>&1; done; }
q=$((N/4)); chunk 0 $q & chunk $q $((2*q)) & chunk $((2*q)) $((3*q)) & chunk $((3*q)) $N & wait
echo ALLDONE
