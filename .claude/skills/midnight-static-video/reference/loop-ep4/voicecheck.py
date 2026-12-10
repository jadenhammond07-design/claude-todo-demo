import json, numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
d=json.load(open('v/timeline.json')); ws=d['words']; v,sr=sf.read('v/voice.wav')
if v.ndim>1: v=v.mean(1)
seg={}
for w in ws: seg.setdefault(w['spk'],[]).append(v[int(w['s']*sr):int(w['e']*sr)])
EXP={"N":("man, narrator",85,150),"ETHAN":("boy 16",100,150),"MOM":("woman",160,260),"LILY":("girl 8",235,330),"MAYA":("girl 16",170,260),"TV":("man, TV",80,150),"THING":("whisper",0,9999),"OTHER":("boy 16 other",100,150),"THINGE":("thing as Ethan",40,130),"OTHERX":("boy 16 screaming",120,260),"ETHANX":("boy 16 shouting",120,260),"LILYX":("girl 8 screaming",250,420),"TEACHER":("woman teacher",160,260)}
R={}
print("PASS 1: does each voice fit the character (pitch) and sound alive (melody, not robotic)?")
for s,parts in seg.items():
    a=np.concatenate(parts); S=parselmouth.Sound(a,sr); p=S.to_pitch(pitch_floor=60,pitch_ceiling=600)
    f0=p.selected_array['frequency']; f0=f0[f0>0]; voiced=len(f0)/max(1,p.get_number_of_frames())
    med=float(np.median(f0)) if len(f0) else 0; mel=float(np.std(12*np.log2(f0/med))) if len(f0) else 0
    h=S.to_harmonicity(); hn=float(np.mean(h.values[h.values>-200]))
    mf=S.to_mfcc(number_of_coefficients=12).to_array()[1:]; R[s]=(med,mel,hn,mf.mean(1))
    who,lo,hi=EXP[s]; ok=(lo<=med<=hi) if s!="THING" else voiced<0.35
    alive=mel>=3.0 or s in("THING","TV")
    print(f"  {s:6} {who:13} pitch {med:5.0f} Hz (want {lo}-{hi})  melody {mel:4.1f}  clean {hn:4.1f} dB  voiced {voiced:.2f}  ->", "OK" if ok and alive else "CHECK")
print("PASS 2: are all voices different from each other? (pitch gap and voice-color distance)")
ks=list(R); bad=0
for i in range(len(ks)):
    for j in range(i+1,len(ks)):
        a,b=R[ks[i]],R[ks[j]]; gap=abs(12*np.log2(max(a[0],1)/max(b[0],1))); col=float(np.linalg.norm(a[3]-b[3]))
        flag= gap<2 and col<40
        bad+=flag; print(f"  {ks[i]:6} vs {ks[j]:6}  pitch gap {gap:4.1f} semitones  color dist {col:5.0f}", "<- TOO SIMILAR" if flag else "")
print("  too-similar pairs:",bad)
print("PASS 3: every spoken line uses the right character (script tag -> voice)")
import re
src=open('/home/user/claude-todo-demo/loop-ep4-SCRIPT.txt').read()
tags=re.findall(r'<v (\w+)>"([^<]+)',src); spk=[w['spk'] for w in ws]
print("  script lines with a character tag:",len(tags),"  characters heard:",sorted(set(spk)))
for t,line in tags:
    first=re.sub(r'[^a-z]','',line.split()[0].lower()); hit=[w for w in ws if re.sub(r'[^a-z]','',w['w'].lower())==first and w['spk']==t]
    print(f"  {t:6} \"{line.strip()[:38]}\"", "OK" if hit else "MISSING")
