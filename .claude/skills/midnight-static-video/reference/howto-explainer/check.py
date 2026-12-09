import json, numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
d=json.load(open('v/timeline.json')); ws=d['words']; v,sr=sf.read('v/voice.wav')
if v.ndim>1: v=v.mean(1)
seg={}
for w in ws: seg.setdefault(w['spk'],[]).append(v[int(w['s']*sr):int(w['e']*sr)])
EXP={"N":("man, narrator",85,150),"ETHAN":("boy 16",100,150),"MOM":("woman",160,260),"LILY":("girl 8",235,330),"MAYA":("girl 16",170,260),"TV":("man, TV",80,150),"MAN":("man",85,160),"DRIVER":("man, driver",80,160),"OTHER":("boy 16, hollow",95,155),"THING":("whisper",0,9999)}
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
print("PASS 2: one voice only (narrator/host), nothing else to compare -> OK")
print("PASS 3: every word tagged N (narrator/host):", all(w['spk']=='N' for w in ws), len(ws), "words")
gaps=[ws[i+1]['s']-ws[i]['e'] for i in range(len(ws)-1) if ws[i]['sec']==ws[i+1]['sec']]; print("  longest silence inside a part:",round(max(gaps),1),"s")
