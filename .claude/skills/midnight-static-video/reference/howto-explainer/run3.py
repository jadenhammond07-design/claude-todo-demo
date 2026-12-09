import json, numpy as np, soundfile as sf, glob, os
L='/tmp/claude-0/hx/v'; os.chdir(L)
secs=sorted(os.path.basename(p)[:-4] for p in glob.glob("sec/*.txt"))
sr=24000; t=0.3; out=[np.zeros(int(sr*0.3),dtype=np.float32)]; tl=[]; words=[]
for i,b in enumerate(secs):
    g=(1.6 if i in (1,3) else 1.2) if i else 0
    out.append(np.zeros(int(sr*g),dtype=np.float32)); t+=g
    a,_=sf.read(f"sec/{b}.wav",dtype="float32")
    tl.append({"sec":i,"name":b,"start":round(t,3),"end":round(t+len(a)/sr,3)})
    src=open(f"sec/{b}.txt").read().split(); ws=json.load(open(f"sec/al_{b}/words.json"))
    assert len(src)==len(ws),b
    for w,tok in zip(ws,src): words.append({"w":tok,"s":round(t+w["start"],3),"e":round(t+w["end"],3),"sec":i,"spk":"N"})
    out.append(a); t+=len(a)/sr; out.append(np.zeros(int(sr*0.4),dtype=np.float32)); t+=0.4
o=np.concatenate(out); sf.write("voice.wav",o,sr); dur=round(t+1.0,3)
FPS=30; hop=sr//FPS; env={}
for w in words:
    for fr in range(int((w['s']-0.03)*FPS), int((w['e']+0.03)*FPS)+1):
        seg=o[fr*hop:(fr+1)*hop]
        if len(seg): env[fr]=float(np.sqrt(np.mean(seg**2)))
ref=np.percentile(list(env.values()),90) or 1
mouth={"N":{str(fr):round(min(1.0,v_/ref)**0.7,2) for fr,v_ in env.items() if v_/ref>0.08}}
json.dump({"timeline":tl,"words":words,"duration":dur,"mouth":mouth},open("/tmp/claude-0/gw/engine/src/long/hx_tl.json","w"))
json.dump({"timeline":tl,"words":words,"duration":dur},open("timeline.json","w"))
print("duration",dur,"frames",int(dur*30)+1); print([(x['name'],x['start']) for x in tl])
