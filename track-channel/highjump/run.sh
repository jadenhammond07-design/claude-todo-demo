#!/bin/bash
# run.sh frames.json outdir nproc : resumable parallel render
cd "$(dirname "$0")"; FJ=$1; OUT=$2; NP=${3:-3}; bash ../track/srv.sh
TOT=$(python3 -c "import json;print(len(json.load(open('$FJ'))))")
for i in $(seq 0 $((NP-1))); do
 ( a=$((TOT*i/NP)); b=$((TOT*(i+1)/NP))
   while true; do
     miss=$(python3 -c "
import json,os;F=json.load(open('$FJ'))[$a:$b];print(sum(1 for s in F if not os.path.exists('$OUT/%04d.jpg'%s['f'])))")
     [ "$miss" = "0" ] && break
     node ../track/rbs6.js $FJ $OUT $a $b q >> log_$i.txt 2>&1
   done ) &
done
wait; echo done
