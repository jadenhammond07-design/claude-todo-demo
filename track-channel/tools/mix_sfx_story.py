# mix_sfx_story.py base.wav events.json out.wav [libdir] : synthesized SFX (whoosh, bigwhoosh, pop, impact, boom) placed at event times
import sys, json, numpy as np, soundfile as sf
SR=48000; rng=np.random.default_rng(7)
base,_=sf.read(sys.argv[1]); dur=len(base)/_ if _ else 0
E=json.load(open(sys.argv[2])); N=int(SR*(dur+3)); out=np.zeros(N)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def env(n,a,peak=.5):
    t=np.linspace(0,1,n); return np.where(t<peak,(t/peak)**a,((1-t)/(1-peak))**a)
def whoosh(L=.38,lo=500,hi=4500):
    n=int(SR*L); x=rng.standard_normal(n); f=np.linspace(0,1,n)
    y=bp(x,lo,hi)*env(n,2,.6); return y/np.abs(y).max()
def pop():
    n=int(SR*.07); t=np.arange(n)/SR; y=np.sin(2*np.pi*(1300-6000*t)*t)*np.exp(-t*60); return y/np.abs(y).max()
def impact(f0=70,L=.45):
    n=int(SR*L); t=np.arange(n)/SR; y=np.sin(2*np.pi*f0*t*(1-.3*t/L))*np.exp(-t*9)+.35*bp(rng.standard_normal(n),200,3000)*np.exp(-t*40); return y/np.abs(y).max()
LIB={'whoosh':lambda:whoosh(),'bigwhoosh':lambda:whoosh(.8,250,3000),'pop':pop,'impact':lambda:impact(),'boom':lambda:impact(45,1.3)}
cache={}
for e in E:
    k=e['sfx'] if e['sfx'] in LIB else 'pop'
    if k not in cache: cache[k]=LIB[k]()
    s=cache[k]*10**(e['db']/20)*1.6; i=int(e['t']*SR)
    if i>=N: continue
    out[i:i+len(s)]+=s[:N-i]
out=out[:int(SR*dur)] if dur else out
sf.write(sys.argv[3],np.clip(out,-1,1).astype(np.float32),SR)
