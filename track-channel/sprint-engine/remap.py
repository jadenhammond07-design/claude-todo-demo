# remap.py DIR cfg.json : splice old voice parts + spoken lead-ins + new outro -> raw.wav/voice.wav/words.txt/map.json
import numpy as np, soundfile as sf, json, sys, re, subprocess
from kokoro_onnx import Kokoro
SR=24000; FPS=30
d=sys.argv[1]; C=json.load(open(sys.argv[2]))
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin')
old,_=sf.read(d+'/old/raw.wav',dtype='float32'); P=json.load(open(d+'/old/parts.json')); W=json.load(open(d+'/old/words.json'))
def tts(txt):
    out=[]
    for j,s in enumerate([x for x in re.split(r'(?<=[.!?:])\s+',txt) if x.strip()]):
        a,_=k.create(s,voice='am_fenrir',speed=1.15,lang='en-us'); a=a.astype(np.float32)
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; a=a/np.abs(a).max()*.9
        if j: out.append(np.zeros(int(SR*.1),np.float32))
        out.append(a)
    return np.concatenate(out)
fr=lambda x: round(x*FPS)/FPS          # snap to frames
segs=[]; audio=[]; T=0.0; texts=[]; parts=[]; inserts=[]
bounds=[0]+[p['start'] for p in P[1:]]+[len(old)/SR]
for i,p in enumerate(P):
    a0=bounds[i]; a1=bounds[i+1]; name=p['part']; txt=C['texts'][i]
    if name in C.get('insert',{}):
        clip=tts(C['insert'][name]['say']); L=fr(.1+len(clip)/SR+.22)
        buf=np.zeros(int(round(L*SR)),np.float32); s=int(.1*SR); buf[s:s+len(clip)]=clip
        audio.append(buf); inserts.append({'t0':round(T,4),'t1':round(T+L,4),'label':C['insert'][name]['label'],'hold':round(p['start']-.1,4),'part':name})
        texts.append(C['insert'][name]['say']); T+=L
    trim=0
    if name in C.get('trim',{}):
        ws=[w for w in W if w['start']>=p['start']-.05]; trim=fr(ws[C['trim'][name]]['start']-.06-p['start'])
    if name==C.get('outro'):
        clip=tts(C['outro_text']); s0=p['start']
        pre=old[int(a0*SR):int(s0*SR)]; audio.append(pre); audio.append(clip); audio.append(np.zeros(int(.7*SR),np.float32))
        L=len(pre)/SR+len(clip)/SR+.7; segs.append({'n0':round(T,4),'n1':round(T+L,4),'o0':a0}); parts.append({'part':name,'start':round(T+len(pre)/SR,3)}); T+=L; texts.append(C['outro_text']); continue
    s0=p['start']; pre=old[int(a0*SR):int(s0*SR)]; body=old[int((s0+trim)*SR):int(a1*SR)]
    audio.append(pre); segs.append({'n0':round(T,4),'n1':round(T+len(pre)/SR,4),'o0':a0}); T+=len(pre)/SR
    # note: insert was placed before 'pre' gap; fine either way
    audio.append(body); segs.append({'n0':round(T,4),'n1':round(T+len(body)/SR,4),'o0':s0+trim}); parts.append({'part':name,'start':round(T,3)}); T+=len(body)/SR
    texts.append(txt)
raw=np.concatenate(audio); sf.write(d+'/raw.wav',raw,SR)
open(d+'/words.txt','w').write(' '.join(texts))
json.dump({'segs':segs,'inserts':inserts,'parts':parts,'dur':round(len(raw)/SR,3)},open(d+'/map.json','w'),indent=1)
ch="rubberband=pitch=0.96:formant=preserved,highpass=f=75,equalizer=f=130:t=q:w=1:g=3,equalizer=f=3500:t=q:w=1.2:g=4,acompressor=threshold=-22dB:ratio=5:attack=4:release=90:makeup=6,aecho=0.8:0.25:28|45:0.12|0.08,alimiter=limit=0.95"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',d+'/raw.wav','-af',ch,d+'/voice.wav'],check=True)
print(json.dumps(inserts),len(raw)/SR)
