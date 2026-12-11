#!/bin/bash
cd "$1"; D=$2
ffmpeg -y -v error -i voice.wav -i sfx.wav -i music.wav -filter_complex "[0]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:$D,asplit=2[v][vs];[2]volume=0.2,atrim=0:$D[m];[m][vs]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[md];[1]aresample=48000,apad,atrim=0:$D,volume=0.9[s];[v][s][md]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.2:LRA=11" -ar 48000 mix.wav
ffmpeg -i mix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
