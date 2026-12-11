# revoice.py DIR cfg.json : full re-voice (hype voice) + lead-ins; parts map to old frames by time-scaling
import numpy as np, soundfile as sf, json, sys, re, subprocess
from kokoro_onnx import Kokoro
SR=24000; FPS=30
d=sys.argv[1]; C=json.load(open(sys.argv[2]))
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin')
V=.6*k.get_voice_style('am_onyx')+.4*k.get_voice_style('am_fenrir'); SPD=1.32
oldlen=sf.info(d+'/old/raw.wav').duration; P=json.load(open(d+'/old/parts.json'))
def tts(txt):
    out=[]
    for j,s in enumerate([x for x in re.split(r'(?<=[.!?:])\s+',txt) if x.strip()]):
        a,_=k.create(s,voice=V,speed=SPD,lang='en-us'); a=a.astype(np.float32)
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; a=a/np.abs(a).max()*.9
        if j: out.append(np.zeros(int(SR*.08),np.float32))
        out.append(a)
    return np.concatenate(out)
Z=lambda s:np.zeros(int(SR*s),np.float32)
fr=lambda x: round(x*FPS)/FPS
segs=[]; audio=[Z(.15)]; T=.15; texts=[]; parts=[]; inserts=[]
bounds=[0]+[p['start'] for p in P[1:]]+[oldlen]
for i,p in enumerate(P):
    name=p['part']; s0=p['start']; a1=bounds[i+1]
    if i==0: segs.append({'n0':0,'n1':.15,'o0':0,'sc':s0/.15})
    if name in C.get('insert',{}):
        clip=tts(C['insert'][name]['say']); L=fr(.1+len(clip)/SR+.22)
        buf=Z(L); s=int(.1*SR); buf[s:s+len(clip)]=clip
        audio.append(buf); inserts.append({'t0':round(T,4),'t1':round(T+L,4),'label':C['insert'][name]['label'],'hold':round(s0-.15,4),'part':name}); T+=L
        texts.append(C['insert'][name]['say'])
    txt=C['outro_text'] if name==C.get('outro') else C['texts'][i]
    body=tts(txt); gap=.7 if name==C.get('outro') else .28
    body=np.concatenate([body,Z(gap)]); L=len(body)/SR
    sc=1.0 if name==C.get('outro') else (a1-s0)/L
    audio.append(body); segs.append({'n0':round(T,4),'n1':round(T+L,4),'o0':s0,'sc':round(sc,5)}); parts.append({'part':name,'start':round(T,3)}); T+=L; texts.append(txt)
raw=np.concatenate(audio); sf.write(d+'/raw.wav',raw,SR)
open(d+'/words.txt','w').write(' '.join(texts))
json.dump({'segs':segs,'inserts':inserts,'parts':parts,'dur':round(len(raw)/SR,3)},open(d+'/map.json','w'),indent=1)
ch="asplit=2[a][b];[b]rubberband=pitch=0.985,adelay=14,volume=0.35[b2];[a][b2]amix=inputs=2:normalize=0,rubberband=pitch=0.96:formant=preserved,highpass=f=70,equalizer=f=110:t=q:w=1:g=4,equalizer=f=2800:t=q:w=1.2:g=5,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=8,asoftclip=type=tanh,aecho=0.8:0.3:35|60:0.14|0.09,alimiter=limit=0.95"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',d+'/raw.wav','-af',ch,d+'/voice.wav'],check=True)
print(d,round(len(raw)/SR,2),[(s['o0'],s['sc']) for s in segs])
