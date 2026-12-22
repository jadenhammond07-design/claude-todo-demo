import numpy as np, soundfile as sf, json, re, subprocess
from kokoro_onnx import Kokoro
SR=24000
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin')
V=.6*k.get_voice_style('am_onyx')+.4*k.get_voice_style('am_fenrir'); SPD=1.32
SAY={'a m':'A M','Fosbury':'Fozz-bury',"Sha'Carri":'Shuh-Carey','Alfred':'Al-fred','LSU':'L S U','NCAA':'N C double A','Su Bingtian':'Soo Bing-tyen','Bingtian':'Bing-tyen','Su ':'Soo ','Su,':'Soo,','Su.':'Soo.','Su\'s':'Soo\'s','Usain':'Yoo-sane','Gastin':'Gas-tin','Niekerk':'Nee-kirk','Wayde':'Wade','Gajer':'Ga-zhay','Hanon':'Ah-non'}
def tts(s):
    for a_,b_ in SAY.items(): s=s.replace(a_,b_)
    a,_=k.create(s,voice=V,speed=SPD,lang='en-us'); a=a.astype(np.float32)
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; return a/np.abs(a).max()*.9
Z=lambda s:np.zeros(int(SR*s),np.float32)
out=[Z(.2)]; T=.2; beats=[]; breaks=[]; part=None
def add(a):
    global T; out.append(a); T+=len(a)/SR
for line in open('script.txt').read().split('\n'):
    line=line.strip()
    if not line: continue
    if line.startswith('['):
        f=line[1:-1].split('|'); part=f[0]
        if len(f)>1:
            add(Z(.25)); c=tts(f[2]); t0=T; add(c); add(Z(.3)); tb=T; add(Z(1.6))
            breaks.append({'part':part,'label':f[1],'say':f[2],'lead0':round(t0,3),'t0':round(tb,3),'t1':round(T,3)})
        continue
    if line.startswith('@'):
        beats.append({'id':line[1:],'part':part,'t0':round(T,3),'sent':[]}); continue
    for s in [x for x in re.split(r'(?<=[.!?])\s+',line) if x.strip()]:
        a=tts(s); t0=T; add(a); beats[-1]['sent'].append({'text':s,'t0':round(t0,3),'t1':round(T,3)}); add(Z(.12 if s[-1]==',' else .16))
    beats[-1]['t1']=round(T,3)
add(Z(2.5))
for i,b in enumerate(beats): b['t1']=beats[i+1]['t0'] if i+1<len(beats) else round(T,3)
raw=np.concatenate(out); sf.write('raw.wav',raw,SR)
ch="highpass=f=70,equalizer=f=120:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.8:0.5:90|130:0.05|0.03,alimiter=limit=0.95"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-af',ch,'voice.wav'],check=True)
json.dump({'dur':round(T,3),'beats':beats,'breaks':breaks},open('tl.json','w'),indent=1)
print('dur',round(T,2),'beats',len(beats))
