import numpy as np, soundfile as sf, re, json, subprocess, sys
from kokoro_onnx import Kokoro
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin'); SR=24000
VOICE=sys.argv[1] if len(sys.argv)>1 else 'am_fenrir'; SPD=float(sys.argv[2]) if len(sys.argv)>2 else 1.15
P=[("HOOK","The first second wins the race! Here's the perfect block start."),
("BLOCKS","Blocks. Strong leg in front. Front pedal: one and a half foot-lengths back. Back pedal: one more. Front flat. Back steep."),
("MARKS","On your marks! Feet flat. Back knee down. Hands behind the line, shoulder-width, high bridge. Eyes down."),
("SET","Set! Hips up, just above the shoulders. Front knee, ninety. Back knee, one-thirty. Freeze."),
("GO","Bang! Drive both legs into the pedals. Hit triple extension! Ankle, knee, hip. Fully extended. One straight line. Punch the arms. Stay low. Rise slow."),
("MIND","Mindset. Stay loose. React, don't guess. One false start, and you're done."),
("OUTRO","What's your hundred time? Drop it below. Follow Slider A!")]
GAP=[.28,.32,.32,.25,.32,.3]
out=[];T=0.15;parts=[];out.append(np.zeros(int(SR*.15),np.float32))
for i,(n,txt) in enumerate(P):
    st=T
    for j,s in enumerate([x for x in re.split(r'(?<=[.!?])\s+',txt) if x.strip()]):
        a,_=k.create(s,voice=VOICE,speed=SPD,lang='en-us'); a=a.astype(np.float32)
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; a=a/np.abs(a).max()*.9
        if j: g=np.zeros(int(SR*.1),np.float32); out.append(g); T+=len(g)/SR
        out.append(a); T+=len(a)/SR
    parts.append({'part':n,'start':round(st,3),'end':round(T,3)})
    if i<len(GAP): g=np.zeros(int(SR*GAP[i]),np.float32); out.append(g); T+=len(g)/SR
out.append(np.zeros(int(SR*.6),np.float32))
sf.write('raw.wav',np.concatenate(out),SR); json.dump(parts,open('parts.json','w'),indent=1)
open('words.txt','w').write(' '.join(t for _,t in P))
print(parts[-1]['end'])
