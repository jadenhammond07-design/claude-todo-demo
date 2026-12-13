cd "$(dirname "$0")"
while pgrep -f "run.sh frames.json" >/dev/null; do sleep 15; done
D=$(python3 -c "import json;print(json.load(open('tl.json'))['dur'])"); N=$(python3 -c "import math;print(math.ceil($D*30))")
for i in 0 1 2 3; do a=$((N*i/4)); b=$((N*(i+1)/4)); ( python3 ov_v.py $a $b | ffmpeg -y -v error -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -threads 1 seg_$i.mp4 ) & done; wait
printf "file 'seg_0.mp4'\nfile 'seg_1.mp4'\nfile 'seg_2.mp4'\nfile 'seg_3.mp4'\n" > segs.txt
ffmpeg -y -v error -f concat -safe 0 -i segs.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -t $D -movflags +faststart short-nextbolt.mp4
echo FIN
