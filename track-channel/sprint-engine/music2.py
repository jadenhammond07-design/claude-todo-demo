# v2 soundtrack (the one the user liked): music2.py out dur "a-b,..."(half-time windows; breaks)
import numpy as np, wave, sys
sr=48000; T=float(sys.argv[2]); n=int(sr*T); x=np.zeros(n); bpm=140; b=60/bpm
W=[tuple(map(float,s.split('-'))) for s in (sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else [])]
rng=np.random.default_rng(3)
def put(sig,t):
    i=int(t*sr); j=min(n,i+len(sig)); 
    if i<n: x[i:j]+=sig[:j-i]
tt=np.arange(int(.32*sr))/sr
kick=np.tanh(1.8*np.sin(2*np.pi*(48*tt+(130/20)*(1-np.exp(-20*tt))))*np.exp(-tt*10))
hat=rng.standard_normal(int(.04*sr)); hat=np.diff(np.concatenate([[0],hat]))*np.exp(-np.arange(len(hat))/sr*90)*.22
clap=rng.standard_normal(int(.16*sr))*np.exp(-np.arange(int(.16*sr))/sr*28)*.35
notes=[41.2,41.2,49.0,36.7]
def bass(f,d):
    t=np.arange(int(d*sr))/sr; return np.tanh(3*np.sin(2*np.pi*f*t))*np.minimum(1,t*90)*np.exp(-t*3)*.38
k=0;t=0.0
while t<T-.3:
    bar=int(t/(4*b)); half=any(a<=t<c for a,c in W)
    if not half or k%4==0: put(kick,t)
    if not half: put(hat,t+b/2); put(hat*.6,t+b/4*3)
    if k%4 in (1,3) and not half: put(clap,t)
    if k%2==0: put(bass(notes[bar%4],b*1.6)*(.6 if half else 1),t)
    t+=b;k+=1
x=x/np.max(np.abs(x))*.9; st=np.stack([x,x],1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
