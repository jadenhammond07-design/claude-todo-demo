# usage: music.py out.wav dur "a-b,c-d"(drop windows: drums out)
import numpy as np, sys, wave
SR=44100; out,dur=sys.argv[1],float(sys.argv[2]); drops=[tuple(map(float,x.split('-'))) for x in (sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else [])]
BPM=140; b=60/BPM; n=int(SR*dur); t=np.arange(n)/SR; y=np.zeros((n,2))
rng=np.random.default_rng(3)
def add(sig,at,g=1,pan=0):
    i=int(at*SR); j=min(n,i+len(sig)); 
    if i>=n: return
    s=sig[:j-i]*g; y[i:j,0]+=s*(1-max(0,pan)); y[i:j,1]+=s*(1+min(0,pan))
def env(L,a=.002,d=.2):
    tt=np.arange(int(L*SR))/SR; return np.minimum(1,tt/a)*np.exp(-tt/d)
kick=(lambda tt:np.sin(2*np.pi*(45*tt+90*(1-np.exp(-tt*28))/28*1))*np.exp(-tt*7))(np.arange(int(.45*SR))/SR)
hat=rng.standard_normal(int(.05*SR))*env(.05,.0005,.012); hat=np.diff(hat,prepend=0)
clap=rng.standard_normal(int(.25*SR))*env(.25,.001,.06); clap=np.convolve(clap,np.ones(6)/6,'same')
roots=[55.0,55.0,43.65,49.0]  # A A F G
def dropped(x): return any(a<=x<c for a,c in drops)
k=0
while k*b<dur:
    tb=k*b; bar=k//4; r=roots[bar%4]
    if not dropped(tb):
        add(kick,tb,.9); 
        if k%2==1: add(clap,tb,.35)
        add(hat,tb+b/2,.18,.3); add(hat,tb,.08,-.3)
        L=b*.9; tt=np.arange(int(L*SR))/SR; bass=np.tanh(2.5*np.sin(2*np.pi*r*tt))*np.minimum(1,tt/.01)*np.exp(-tt/.35)
        add(bass,tb+b*.5,.22)
    # pad (always): saw-ish chord, soft
    if k%4==0:
        L=b*4; tt=np.arange(int(L*SR))/SR; ch=sum(np.sin(2*np.pi*f*tt+np.sin(2*np.pi*f*1.002*tt)) for f in (r*4,r*4*1.26,r*4*1.5))
        add(ch*np.minimum(1,tt/.4)*np.minimum(1,(L-tt)/.4)*.05,tb,.9 if not dropped(tb) else .7)
    k+=1
# riser into each drop end
for a,c in drops:
    L=min(1.2,c-a); tt=np.arange(int(L*SR))/SR; nz=rng.standard_normal(len(tt)); add(np.convolve(nz,np.ones(20)/20,'same')*(tt/L)**2*.35,c-L)
y/=max(1e-6,np.abs(y).max()); y*=.8
w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
