#!/bin/bash
cd "$(dirname "$0")"; python3 -c "
s=open('index.html').read(); b=open('bs.js').read()+open('bs_run.js').read(); open('bs3.html','w').write(s.replace('window.ready=true;',b+'\\nwindow.ready=true;'))"
