#!/bin/bash
cd "$(dirname "$0")"
while pgrep -f "run.sh frames.json" >/dev/null; do sleep 20; done
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('tl.json'))['dur']*30))"); D=$(python3 -c "import json;print(json.load(open('tl.json'))['dur'])")
for i in 0 1 2 3; do a=$((N*i/4)); b=$((N*(i+1)/4))
 ( python3 ov.py $a $b | ffmpeg -y -v error -f rawvideo -s 1920x1080 -pix_fmt rgb24 -r 30 -i - -c:v libx264 -preset medium -crf 21 -maxrate 2600k -bufsize 5200k -pix_fmt yuv420p -threads 1 seg_$i.mp4 ) &
done; wait
printf "file 'seg_0.mp4'\nfile 'seg_1.mp4'\nfile 'seg_2.mp4'\nfile 'seg_3.mp4'\n" > segs.txt
ffmpeg -y -v error -f concat -safe 0 -i segs.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -t $D -movflags +faststart prep-LONG.mp4
ls -la prep-LONG.mp4; echo FINDONE
