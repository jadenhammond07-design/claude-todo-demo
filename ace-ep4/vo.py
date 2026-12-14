# parse script -> per-line TTS -> voice.wav + timeline.json (lines, beats, sections)
import re, json, subprocess, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro('/root/.tts-models/kokoro-v1.0.onnx','/root/.tts-models/voices-v1.0.bin'); SR=24000
V={'ACE':('am_michael',.95,'en-us'),'ACEX':('am_michael',1.12,'en-us'),'JORDAN':('am_adam',1.0,'en-us'),'HALE':('bm_george',.9,'en-gb'),'NEWS':('af_sarah',.98,'en-us'),'IT':('am_onyx',.82,'en-us'),'DELL':('af_bella',.98,'en-us'),'ROSIE':('af_sarah',1.0,'en-us'),'MOM':('af_nicole',0.95,'en-us')}
FX={'DELL':'asetrate=24000*0.92,aresample=24000,highpass=f=90,equalizer=f=2500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:makeup=3','ACE':'highpass=f=70,equalizer=f=150:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3',
 'ACEX':'rubberband=pitch=1.1:formant=preserved,equalizer=f=3000:t=q:w=1.2:g=4,acompressor=threshold=-22dB:ratio=5:attack=4:release=90:makeup=5,asoftclip',
 'JORDAN':'highpass=f=70,acompressor=threshold=-20dB:ratio=3:makeup=3','MOM':'highpass=f=200,lowpass=f=3200,aecho=0.7:0.4:25:0.25,volume=0.9','ROSIE':'highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=3','HALE':'highpass=f=70,acompressor=threshold=-20dB:ratio=3:makeup=3',
 'NEWS':'highpass=f=280,lowpass=f=3800,acrusher=bits=12:mix=0.15,aecho=0.6:0.3:12:0.2,volume=0.9',
 'IT':'asplit=2[a][b];[b]rubberband=pitch=0.62:formant=shifted,volume=0.55[b2];[a]rubberband=pitch=0.86:formant=shifted[a2];[a2][b2]amix=inputs=2:normalize=0,tremolo=f=5:d=0.15,lowpass=f=5500,aecho=0.8:0.55:70|120:0.28|0.16,volume=1.3'}
lines=[]; sec=None
for raw in open('/home/user/claude-todo-demo/ace-ep4-SCRIPT.txt'):
    s=raw.strip()
    m=re.match(r'^== (.+?) ==$',s)
    if m: sec=m.group(1); lines.append({'k':'sec','name':sec}); continue
    m=re.match(r'^<(\w+)> "(.*)"$',s)
    if m: lines.append({'k':'line','spk':m.group(1),'text':m.group(2),'sec':sec}); continue
    m=re.match(r'^\[BEAT ([\d.]+)\](.*)$',s)
    if m: lines.append({'k':'beat','dur':float(m.group(1)),'note':m.group(2).strip(),'sec':sec}); continue
    if s.startswith(('FACT CARD','QUESTION','TITLE','TEXT FROM')) or (s.startswith('[') and s.endswith(']')):
        lines.append({'k':'note','text':s,'sec':sec})
os.makedirs('lines',exist_ok=True)
out=[]; T=0.0; tl=[]
def Z(s): return np.zeros(int(SR*s),np.float32)
prev='sec'
for i,L in enumerate(lines):
    if L['k']=='sec':
        g=1.9 if T>0 else 0; out.append(Z(g)); T+=g; tl.append(dict(L,t=round(T,3))); prev='sec'; continue
    if L['k']=='beat':
        out.append(Z(L['dur'])); tl.append(dict(L,t=round(T,3))); T+=L['dur']; prev='beat'; continue
    if L['k']=='note': tl.append(dict(L,t=round(T,3))); continue
    v,sp,lang=V[L['spk']]; a,_=k.create(L['text'],voice=v,speed=sp,lang=lang); a=a.astype(np.float32)
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-100):nz[-1]+300]; a=a/np.abs(a).max()*.9
    fn=f'lines/{i:03d}.wav'; sf.write(fn+'.raw.wav',a,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',fn+'.raw.wav','-af',FX[L['spk']],'-ar','24000','-ac','1',fn],check=True)
    b,_=sf.read(fn,dtype='float32')
    if prev=='line': out.append(Z(.68)); T+=.68
    tl.append(dict(L,t=round(T,3),dur=round(len(b)/SR,3),file=fn)); out.append(b); T+=len(b)/SR; prev='line'
out.append(Z(1.0)); T+=1
sf.write('voice.wav',np.concatenate(out),SR); json.dump({'dur':round(T,3),'items':tl},open('timeline.json','w'),indent=1)
print('DUR',round(T,1),'lines',sum(1 for x in tl if x['k']=='line'))
