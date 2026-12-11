#!/bin/bash
# mix.sh DIR DUR : voice.wav + sfx.wav + music.wav -> mix.wav (-14 LUFS)
cd "$1"; D=$2
ffmpeg -y -loglevel error -i voice.wav -i sfx.wav -i music.wav -filter_complex "[0:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad,atrim=0:$D,asplit=2[v][sc];[2:a]volume=0.55,atrim=0:$D[m];[m][sc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[md];[1:a]aresample=44100,apad,atrim=0:$D[s];[v][s][md]amix=inputs=3:normalize=0:weights=1 0.9 1,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.2:LRA=9" -ar 44100 mix.wav
ffmpeg -i mix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
