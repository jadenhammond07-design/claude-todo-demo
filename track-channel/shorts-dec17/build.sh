#!/bin/bash
# usage: ./build.sh <folder> <output name>
set -e; cd "$(dirname "$0")/$1"; rm -rf fr; python3 ../audio.py; python3 render.py
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -i mix.wav -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart ../../../$2
rm -rf fr; ls -la ../../../$2
