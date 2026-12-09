#!/bin/bash
set -e
cd /tmp/claude-0/hx2
DUR=$(python3 -c "import json;print(json.load(open('v/timeline.json'))['duration'])")
ENC="-c:v libx264 -preset medium -crf 25 -maxrate 1900k -bufsize 3800k -pix_fmt yuv420p -r 30 -video_track_timescale 15360 -c:a aac -b:a 160k -ar 48000 -ac 2 -threads 4"
# clean copy (no captions) for Shorts, 1080p
ffmpeg -nostdin -y -v error -i /tmp/claude-0/hx2/raw.mp4 -i mix.wav -map 0:v -map 1:a -vf "scale=1920:1080" -af "apad,volume=1.8dB,alimiter=limit=0.95" -t $DUR $ENC clean.mp4
# captions burned in
ffmpeg -nostdin -y -v error -i clean.mp4 -vf "ass=captions.ass" -map 0:v -map 0:a $ENC -c:a copy capd.mp4
# new series sign-off tail (dark forest, creatures), already matching params
cp /tmp/claude-0/so2/tail2.mp4 tail.mp4
printf "file 'capd.mp4'\nfile 'tail.mp4'\n" > list.txt
ffmpeg -nostdin -y -v error -f concat -safe 0 -i list.txt -c copy /home/user/claude-todo-demo/howto-LONG.mp4
ls -la /home/user/claude-todo-demo/howto-LONG.mp4
