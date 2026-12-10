import json, subprocess, numpy as np, soundfile as sf, glob, os
L='/tmp/claude-0/lp4/v'; os.chdir(L)
secs=sorted(os.path.basename(p)[:-4] for p in glob.glob("sec/*.txt")); spk=json.load(open('speakers.json'))
sr=24000; t=0.3; out=[np.zeros(int(sr*0.3),dtype=np.float32)]; tl=[]; words=[]
GAP={1:4.4,10:1.4,11:3.0}
DEFGAP=1.9
for i,b in enumerate(secs):
    g=GAP.get(i,DEFGAP) if i else 0
    if i==1: tl.append({"card":"title","start":round(t,3)})
    out.append(np.zeros(int(sr*g),dtype=np.float32)); t+=g
    a,_=sf.read(f"sec/{b}.wav",dtype="float32")
    tl.append({"sec":i,"name":b,"start":round(t,3),"end":round(t+len(a)/sr,3)})
    src=open(f"sec/{b}.txt").read().split(); ws=json.load(open(f"sec/al_{b}/words.json"))
    for q in range(len(ws)-1):
        if q<len(ws)-1 and ws[q].get('word','').lower() in ('d','dj') and ws[q+1].get('word')=='j': ws[q]['end']=ws[q+1]['end']; del ws[q+1]
    assert len(src)==len(ws)==len(spk[b]),b
    for w,tok,sp in zip(ws,src,spk[b]): words.append({"w":tok,"s":round(t+w["start"],3),"e":round(t+w["end"],3),"sec":i,"spk":sp})
    out.append(a); t+=len(a)/sr; out.append(np.zeros(int(sr*0.5),dtype=np.float32)); t+=0.5
v=np.concatenate(out); sf.write("voice_orig.wav",v,sr); dur=round(t+1.5,3)
F={'ETHAN':"[0:a]highpass=f=80[o]",
   'LILY':"[0:a]highpass=f=120[o]",
   'TV':"[0:a]highpass=f=320,lowpass=f=3400,acompressor=threshold=0.1:ratio=4,aecho=0.6:0.3:14:0.2[o]",
   'OTHER':"[0:a]highpass=f=90,lowpass=f=5200,aecho=0.75:0.4:45|85:0.22|0.12[o]",
   'OTHERX':"[0:a]highpass=f=90,aecho=0.8:0.35:45|85:0.18|0.1[o]",
   'THING':"WHISPER",'THINGE':"[0:a]asplit=2[a][b];[a]rubberband=pitch=0.72:formant=shifted[a1];[b]rubberband=pitch=0.5:formant=shifted,volume=0.45[b1];[a1][b1]amix=inputs=2:normalize=0,acrusher=bits=10:mix=0.2,aecho=0.8:0.6:50|110:0.3|0.18,tremolo=f=6:d=0.25,lowpass=f=4500[o]"}
def whisper(x):
    n=1024;h=256;win=np.hanning(n); rng=np.random.default_rng(7)
    pad=np.pad(x,(n,n)); fr=[np.fft.rfft(pad[i:i+n]*win) for i in range(0,len(pad)-n,h)]
    y=np.zeros(len(pad)); wsum=np.zeros(len(pad))
    for j,F_ in enumerate(fr):
        m=np.abs(F_); f=np.fft.irfft(m*np.exp(1j*rng.uniform(0,2*np.pi,len(m))))*win; y[j*h:j*h+n]+=f; wsum[j*h:j*h+n]+=win**2
    y=(y/np.maximum(wsum,1e-3))[n:n+len(x)]; return y.astype(np.float32)
segs=[]
for w in words:
    if w['spk'] not in F: continue
    if segs and segs[-1]['spk']==w['spk'] and w['s']-segs[-1]['e']<2.5: segs[-1]['e']=w['e']
    else: segs.append(dict(spk=w['spk'],s=w['s'],e=w['e']))
o=v.copy(); tmp='/tmp/claude-0/lp4/_'
for s in segs:
    a=int((s['s']-0.08)*sr); b=int((s['e']+(1.6 if s['spk']=='THING' else 0.5))*sr); seg=v[a:b]; sf.write(tmp+'in.wav',seg,sr)
    if F[s['spk']]=='WHISPER':
        wh=whisper(seg)
        subprocess.run(['ffmpeg','-y','-v','error','-i',tmp+'in.wav','-af','rubberband=pitch=0.55:formant=shifted,lowpass=f=1800,volume=0.5',tmp+'low.wav'],check=True)
        lo,_=sf.read(tmp+'low.wav',dtype='float32'); lo=lo[:len(seg)] if len(lo)>=len(seg) else np.pad(lo,(0,len(seg)-len(lo)))
        mix=wh/np.abs(wh).max()*0.8+lo/max(1e-6,np.abs(lo).max())*0.45; sf.write(tmp+'wm.wav',mix.astype(np.float32),sr)
        subprocess.run(['ffmpeg','-y','-v','error','-i',tmp+'wm.wav','-af','highpass=f=90,aecho=0.8:0.7:60|130|210:0.35|0.25|0.15,tremolo=f=7:d=0.35',tmp+'out.wav'],check=True)
    else:
        subprocess.run(['ffmpeg','-y','-v','error','-i',tmp+'in.wav','-filter_complex',F[s['spk']],'-map','[o]','-ar',str(sr),'-ac','1',tmp+'out.wav'],check=True)
    p,_=sf.read(tmp+'out.wav',dtype='float32'); p=p[:len(seg)] if len(p)>=len(seg) else np.pad(p,(0,len(seg)-len(p)))
    p=p/max(1e-6,np.max(np.abs(p)))*np.max(np.abs(seg))*(1.15 if s['spk']=='THING' else 1.0)
    k=int(0.03*sr); wv=np.ones(len(seg)); wv[:k]=np.linspace(0,1,k); wv[-k:]=np.linspace(1,0,k); o[a:b]=seg*(1-wv)+p*wv
    print('processed',s['spk'],round(s['s'],1))
sf.write("voice.wav",o,sr)
json.dump({"timeline":tl,"words":words,"duration":dur},open("timeline.json","w"))
# lip sync: per-frame mouth opening (0..1) for each on-screen speaker, from the voice loudness
FPS=30; hop=sr//FPS; env={}
for w in words:
    if w['spk'] in ('N','THING','THINGE'): continue
    base={'ETHANX':'ETHAN','OTHERX':'OTHER','LILYX':'LILY'}.get(w['spk'],w['spk'])
    for fr in range(int((w['s']-0.03)*FPS), int((w['e']+0.03)*FPS)+1):
        seg=o[fr*hop:(fr+1)*hop]
        if len(seg): env.setdefault(base,{})[fr]=float(np.sqrt(np.mean(seg**2)))
mouth={}
for k_,d_ in env.items():
    ref=np.percentile(list(d_.values()),90) or 1
    mouth[k_]={str(fr):round(min(1.0,v_/ref)**0.7,2) for fr,v_ in d_.items() if v_/ref>0.08}
json.dump({"timeline":tl,"words":[{"w":w["w"],"s":w["s"],"e":w["e"],"sec":w["sec"],"spk":w["spk"]} for w in words],"duration":dur,"mouth":mouth},open("/tmp/claude-0/gw/engine/src/long/lp4_tl.json","w"))
print("mouth frames",{k_:len(v_) for k_,v_ in mouth.items()})
print("duration",dur,"frames",int(dur*30)+1); print([(x['name'],x['start']) for x in tl if 'sec' in x])
