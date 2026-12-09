three.js 3D test (Dec 2026)
npm i three@0.169.0 in a folder, copy index.html + cap.js there, run: python3 -m http.server 8765 --bind 127.0.0.1 & ; node cap.js 0 240 fr 1
Chromium flags: --use-angle=swiftshader --enable-unsafe-swiftshader. 240 frames 1080x1920 = ~2 min.
Then mix sfx.json with tools/mix_sfx_story.py on an 8 s silent wav, encode crf 20 maxrate 14M (film grain makes files huge otherwise).
