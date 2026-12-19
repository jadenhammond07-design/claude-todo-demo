# Slider Academy Short voice (run inside a short folder): script.json [part, card, text] -> raw/voice.wav + tl.json
import numpy as np, soundfile as sf, json, re, subprocess
from kokoro_onnx import Kokoro
SR=24000
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin')
V=.6*k.get_voice_style('am_onyx')+.4*k.get_voice_style('am_fenrir'); SPD=1.32
S=json.load(open('script.json')); Z=lambda s:np.zeros(int(SR*s),np.float32)
audio=[Z(.05)]; T=.05; tl=[]
for name,card,txt in S:
    if card: audio.append(Z(.75)); tl.append({'card':card,'t':round(T+.02,3)}); T+=.75
    for s in [x for x in re.split(r'(?<=[.!?])\s+',txt) if x.strip()]:
        say=s
        for a_,b_ in {**{'Weyand':'Why-and',"Sha'Carri":'Shuh-Carey','Usain':'Yoo-sane'},**(json.load(open('say.json')) if __import__('os').path.exists('say.json') else {})}.items(): say=say.replace(a_,b_)
        ph=k.tokenizer.phonemize(say,'en-us')
        a,_=k.create(ph,voice=V,speed=SPD,lang='en-us',is_phonemes=True); a=a.astype(np.float32)
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-120):nz[-1]+240]; a=a/np.abs(a).max()*.9
        tl.append({'part':name,'text':s,'t0':round(T,3),'t1':round(T+len(a)/SR,3)})
        audio.append(a); audio.append(Z(.1)); T+=len(a)/SR+.1
    audio.append(Z(.12)); T+=.12
audio.append(Z(.8)); T+=.8
sf.write('raw.wav',np.concatenate(audio),SR)
json.dump({'tl':tl,'dur':round(T,3)},open('tl.json','w'),indent=1)
ch="highpass=f=70,equalizer=f=120:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1.5:g=2.5,acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.8:0.5:90|130:0.05|0.03,alimiter=limit=0.95"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-af',ch,'-ar','48000','voice.wav'],check=True)
import os; os.remove('raw.wav'); print(round(T,2))
