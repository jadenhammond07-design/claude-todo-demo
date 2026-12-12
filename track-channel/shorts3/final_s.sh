#!/bin/bash
cd "$(dirname "$0")"
for n in core lactic plyo; do
 ( D=$(python3 -c "import json;print(json.load(open('$n/tl.json'))['dur'])"); N=$(python3 -c "import math;print(math.ceil($D*30))")
   python3 ov_s.py $n 0 $N | ffmpeg -y -v error -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r 30 -i - -i $n/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -threads 1 -c:a aac -b:a 160k -t $D -movflags +faststart short-$n.mp4 ) &
done; wait; ls -la short-*.mp4
