#!/bin/bash
set -e
cd "$(dirname "$0")"
ls seg/*.mp4 | grep -v tmp | sort | sed "s/^/file '/; s/$/'/" > segs.txt
ffmpeg -y -v error -f concat -safe 0 -i segs.txt -c copy clean_v.mp4
ffmpeg -y -v error -i clean_v.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest clean.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 clean_v.mp4)
VF="scale=1920:1080:flags=lanczos,ass=captions.ass"
ffmpeg -y -v error -i clean_v.mp4 -vf "$VF" -c:v libx264 -preset medium -b:v 1350k -pass 1 -passlogfile p2 -an -f null /dev/null
ffmpeg -y -v error -i clean_v.mp4 -i mix.wav -vf "$VF" -c:v libx264 -preset medium -b:v 1350k -maxrate 2500k -bufsize 5000k -pass 2 -passlogfile p2 -pix_fmt yuv420p -c:a aac -b:a 128k -ar 48000 -ac 2 -t $D main.mp4
ffmpeg -y -v error -i /home/user/claude-todo-demo/assets/signoff-tail-midnight.mp4 -c:v libx264 -preset medium -b:v 1350k -pix_fmt yuv420p -r 30 -c:a aac -b:a 128k -ar 48000 -ac 2 tail.mp4
printf "file 'main.mp4'\nfile 'tail.mp4'\n" > fin.txt
ffmpeg -y -v error -f concat -safe 0 -i fin.txt -c copy -movflags +faststart /home/user/claude-todo-demo/ace-ep1-LONG.mp4
ls -la /home/user/claude-todo-demo/ace-ep1-LONG.mp4
