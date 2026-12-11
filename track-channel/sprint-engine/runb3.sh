#!/bin/bash
# usage: runb3.sh frames.json outdir ; 4 resumable chunks, fresh browser every 60 frames
cd "$(dirname "$0")"; ./srv.sh; FJ=$1; OUT=$2
N=$(python3 -c "import json;print(len(json.load(open('$FJ'))))")
chunk(){ while true; do miss=$(python3 -c "
import os,json;F=json.load(open('$FJ'));print(sum(1 for s in F[$1:$2] if not (os.path.exists('$OUT/%04d.json'%s['f']) and os.path.exists('$OUT/%04d.jpg'%s['f']))))"); [ "$miss" = 0 ] && break; timeout 1500 node rbs3.js $FJ $OUT $1 $2 q >> log_$(basename $OUT)_$1.txt 2>&1; done; }
q=$((N/4)); chunk 0 $q & chunk $q $((2*q)) & chunk $((2*q)) $((3*q)) & chunk $((3*q)) $N & wait
ls $OUT/*.jpg | wc -l
