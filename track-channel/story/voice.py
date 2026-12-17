import numpy as np, soundfile as sf, json, re, subprocess, os
from kokoro_onnx import Kokoro
from story import B
SR=24000
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin')
NV=.6*k.get_voice_style('am_onyx')+.4*k.get_voice_style('am_fenrir')
VO={'N':(NV,1.2),'CO':('am_michael',.98),'K1':('am_echo',1.12),'K2':('am_adam',1.12),'M':('am_puck',1.0),'MI':('am_puck',.96),'MS':('am_puck',1.08),'C':('am_michael',.92),'T':('am_eric',.98),'D':('am_liam',.9),'A':('am_adam',.95)}
FX={'N':None,
 'CO':'rubberband=pitch=0.9:formant=preserved,highpass=f=70,equalizer=f=150:t=q:w=1:g=4,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'K1':'rubberband=pitch=1.1:formant=preserved,highpass=f=120,acompressor=threshold=-20dB:ratio=3:makeup=3,aecho=0.8:0.6:120:0.2',
 'K2':'rubberband=pitch=1.15:formant=preserved,highpass=f=120,acompressor=threshold=-20dB:ratio=3:makeup=3,aecho=0.8:0.6:120:0.2',
 'M':'highpass=f=80,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'MI':'highpass=f=90,equalizer=f=200:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=4:makeup=4,aecho=0.8:0.55:70|140:0.3|0.18,lowpass=f=7500',
 'MS':'asetrate=24000*1.04,aresample=24000,volume=2.2,asoftclip=type=tanh,acompressor=threshold=-24dB:ratio=6:makeup=6,aecho=0.8:0.7:90|180|300:0.45|0.3|0.2',
 'C':'rubberband=pitch=0.9:formant=preserved,highpass=f=70,equalizer=f=150:t=q:w=1:g=4,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'T':'highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'D':'rubberband=pitch=0.94:formant=preserved,highpass=f=70,equalizer=f=140:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'A':'highpass=f=320,lowpass=f=3800,equalizer=f=1500:t=q:w=1:g=4,acompressor=threshold=-22dB:ratio=4:makeup=5,aecho=0.8:0.75:260|520|800:0.45|0.3|0.18'}
def tts(v,s):
    voice,spd=VO[v]; voice=k.get_voice_style(voice) if isinstance(voice,str) else voice
    ph=k.tokenizer.phonemize(s,'en-us').replace('dˈæmən','dˈeɪmən').replace('jˈuːzeɪn','juːsˈeɪn')
    a,_=k.create(ph,voice=voice,speed=spd,lang='en-us',is_phonemes=True); a=a.astype(np.float32)
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; a=a/np.abs(a).max()*.9
    if FX[v]:
        sf.write('/tmp/_c.wav',a,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/_c.wav','-af',FX[v]+',apad=pad_dur=0.6','-ar',str(SR),'/tmp/_d.wav'],check=True)
        b_,_=sf.read('/tmp/_d.wav',dtype='float32'); b_=b_ if b_.ndim==1 else b_.mean(1)
        return a, b_/max(1e-6,np.abs(b_).max())*.9
    return a,a
T=.3; tl=[]; narr=[]; chars=[]
for i,x in enumerate(B):
    ev={'i':i,'v':x['v'],'s':x['s'],'t0':round(T,3),'card':x.get('card',False)}
    if x['v'] is None:
        T+=x['dur']
    else:
        sents=[s for s in re.split(r'(?<=[.!?])\s+',x['t']) if s.strip()] if x['v']=='N' else [x['t']]
        ev['sub']=[]
        for s in sents:
            a,wet=tts(x['v'],s); d=len(a)/SR
            (narr if x['v']=='N' else chars).append((T,wet))
            ev['sub'].append({'text':s,'t0':round(T,3),'t1':round(T+d,3)}); T+=d+.24
        T+=.3
    T+=x['post']; ev['t1']=round(T,3); tl.append(ev)
T+=1.0
def bake(L,fn):
    y=np.zeros(int(T*SR)+SR,np.float32)
    for t,a in L: i=int(t*SR); y[i:i+len(a)]+=a[:len(y)-i]
    sf.write(fn,y,SR)
bake(narr,'n_raw.wav'); bake(chars,'c_raw.wav')
json.dump({'tl':tl,'dur':round(T,3)},open('tl.json','w'),indent=1)
ch="highpass=f=70,equalizer=f=120:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.8:0.5:90|130:0.05|0.03,alimiter=limit=0.95"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','n_raw.wav','-af',ch,'-ar','48000','narr.wav'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','c_raw.wav','-af','alimiter=limit=0.95','-ar','48000','chars.wav'],check=True)
os.remove('n_raw.wav'); os.remove('c_raw.wav')
print(round(T,2))
