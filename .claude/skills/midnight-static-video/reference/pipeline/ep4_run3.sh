P=/tmp/claude-0/pack/Stick3D-Pack; L=$P/02-videos/shutdown-ep4; cd $L && /root/.tts-venv/bin/python - <<'E'
import json, subprocess, numpy as np, soundfile as sf, glob, os, re
secs=sorted(os.path.basename(p)[:-4] for p in glob.glob("sec/*.txt")); spk=json.load(open('speakers.json'))
sr=24000; t=0.3; out=[np.zeros(int(sr*0.3),dtype=np.float32)]; tl=[]; words=[]; prev=None
for i,b in enumerate(secs):
    m=re.match(r"\d+_day(\d+)",b); d=int(m.group(1)) if m else None
    if d is not None and d!=prev: tl.append({"card":d,"start":round(t,3)}); g=1.6
    elif i>0: g=1.0
    else: g=0
    prev=d if d is not None else prev
    out.append(np.zeros(int(sr*g),dtype=np.float32)); t+=g
    a,_=sf.read(f"sec/{b}.wav",dtype="float32")
    tl.append({"sec":i,"name":b,"start":round(t,3),"end":round(t+len(a)/sr,3)})
    src=open(f"sec/{b}.txt").read().split(); ws=json.load(open(f"sec/al_{b}/words.json")); assert len(src)==len(ws)==len(spk[b]),b
    for w,tok,sp in zip(ws,src,spk[b]): words.append({"w":tok,"s":round(t+w["start"],3),"e":round(t+w["end"],3),"sec":i,"spk":sp})
    out.append(a); t+=len(a)/sr; out.append(np.zeros(int(sr*0.5),dtype=np.float32)); t+=0.5
v=np.concatenate(out); sf.write("voice_orig.wav",v,sr)
dur=round(t+1.5,3)
# NOVA stage processing
F={'NOVA2':"[0:a]rubberband=pitch=0.84:formant=shifted,aecho=0.6:0.35:6|10:0.2|0.14,lowpass=f=6500[o]",
   'LEO':"[0:a]asetrate=24000*1.2,aresample=24000,atempo=1/1.2,rubberband=pitch=1.3:formant=preserved,highpass=f=150,equalizer=f=3000:t=q:w=1:g=2[o]",
   'NOVA3':"[0:a]asplit=2[a][b];[a]rubberband=pitch=0.6:formant=shifted[a1];[b]rubberband=pitch=0.42:formant=shifted,volume=0.65[b1];[a1][b1]amix=inputs=2:normalize=0,aecho=0.8:0.6:4|9|14:0.35|0.25|0.18,tremolo=f=30:d=0.14,aecho=0.8:0.4:80|130:0.25|0.15,lowpass=f=5000[o]"}
segs=[]
for w in words:
    if w['spk'] not in F: continue
    if segs and segs[-1]['spk']==w['spk'] and w['s']-segs[-1]['e']<1.6: segs[-1]['e']=w['e']
    else: segs.append(dict(spk=w['spk'],s=w['s'],e=w['e']))
o=v.copy()
for i,s in enumerate(segs):
    a=int((s['s']-0.08)*sr); b=int((s['e']+0.5)*sr); seg=v[a:b]; sf.write('/tmp/claude-0/_n_in.wav',seg,sr)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/claude-0/_n_in.wav','-filter_complex',F[s['spk']],'-map','[o]','-ar',str(sr),'-ac','1','/tmp/claude-0/_n_out.wav'],check=True)
    p,_=sf.read('/tmp/claude-0/_n_out.wav',dtype='float32'); p=p[:len(seg)] if len(p)>=len(seg) else np.pad(p,(0,len(seg)-len(p)))
    p=p/max(1e-6,np.max(np.abs(p)))*np.max(np.abs(seg))*(1.1 if s['spk']=='NOVA3' else 1.0)
    n=int(0.03*sr); wv=np.ones(len(seg)); wv[:n]=np.linspace(0,1,n); wv[-n:]=np.linspace(1,0,n); o[a:b]=seg*(1-wv)+p*wv
    print('processed',s['spk'],round(s['s'],1))
sf.write("voice.wav",o,sr)
json.dump({"timeline":tl,"words":words,"duration":dur},open("timeline.json","w"))
json.dump({"timeline":tl,"words":[{"w":w["w"],"s":w["s"],"sec":w["sec"]} for w in words],"duration":dur},open("/tmp/claude-0/gw/engine/src/long/ai4_tl.json","w"))
print("duration",dur,"frames",int(dur*30)+1)
print([ (x.get('card'),round(x['start'],1)) for x in tl if 'card' in x])
E