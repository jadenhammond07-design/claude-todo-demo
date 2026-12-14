#!/bin/bash
cd "$(dirname "$0")"
until grep -q PACKDONE packer.log; do sleep 30; done
./final.sh > final.log 2>&1
/root/.tts-venv/bin/python shorts.py > shorts.log 2>&1 || python3 shorts.py >> shorts.log 2>&1
echo CHAINDONE >> final.log
