import numpy as np, soundfile as sf, json
x,sr=sf.read('src.wav'); D=10.0; n=int(D*sr); out=np.zeros(n)
segs=[(1.45,2.15,3.7),(2.6,4.2,4.45),(7.3,8.5,6.1),(8.85,10.2,7.3)]
for a,b,at in segs:
    s=x[int(a*sr):int(b*sr)].copy(); f=int(0.03*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    i=int(at*sr); out[i:i+len(s)]+=s
sf.write('vraw.wav',out,sr)
# mouth envelope per 60fps frame
fr=int(sr/60); env=[]
for k in range(int(D*60)):
    seg=out[k*fr:(k+1)*fr]; env.append(float(np.sqrt(np.mean(seg**2))) if len(seg) else 0)
env=np.array(env); env=np.clip(env/(np.percentile(env[env>0.001],90)+1e-9),0,1.2)
json.dump([round(v,3) for v in env],open('env.json','w'))
print(len(env), env.max())
