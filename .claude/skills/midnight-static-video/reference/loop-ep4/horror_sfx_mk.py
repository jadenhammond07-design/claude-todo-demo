import numpy as np, soundfile as sf, subprocess
SR=48000; rng=np.random.default_rng(3)
def ld(n):
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'raw_{n}.wav','-ac','1','-ar',str(SR),f'_{n}.wav'],check=True)
    a,_=sf.read(f'_{n}.wav',dtype='float32'); return a/ (np.abs(a).max()+1e-9)
def lay(out,a,t,g):
    i=int(t*SR); e=min(len(out),i+len(a)); out[i:e]+=a[:e-i]*g
def saw(f,n):  # f: array of freqs per sample
    ph=np.cumsum(f)/SR; return 2*(ph%1)-1
def env(n,a,r):
    e=np.ones(n); A=int(a*SR); R=int(r*SR); e[:A]=np.linspace(0,1,A); e[-R:]*=np.linspace(1,0,R)**2; return e
def screech(d=1.8, lo=900, hi=2900, n=9, gl=-0.35, seed=0):
    r=np.random.default_rng(seed); N=int(d*SR); t=np.arange(N)/SR; o=np.zeros(N)
    for k in range(n):
        f0=r.uniform(lo,hi); vib=1+0.012*np.sin(2*np.pi*r.uniform(5,9)*t+r.uniform(0,6))
        f=f0*vib*np.exp(gl*t*r.uniform(0.5,1.5)); o+=saw(f,N)*r.uniform(0.5,1)
    bow=r.normal(0,1,N); bow=np.convolve(bow,np.ones(6)/6,'same')
    o=o/n+0.25*bow; o*=(1+0.5*np.sin(2*np.pi*23*t)) # scratchy tremolo
    o=np.tanh(o*2.2); return o*env(N,0.006,d*0.6)
def sub(d=1.6,f0=70):
    N=int(d*SR); t=np.arange(N)/SR; f=f0*np.exp(-1.6*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-2.2*t)
def save(n,o):
    o=o/np.abs(o).max()*0.89; sf.write(n,o.astype(np.float32),SR)
B,I,S,G,BR=ld('boom_wide'),ld('impact_suck'),ld('scream_person'),ld('swell_gong'),ld('braam_brass')
# hp-filter helper via ffmpeg after: keep simple
def jump(seed, scream_g):
    o=np.zeros(int(3.2*SR)); lay(o,screech(2.2,seed=seed),0,0.75); lay(o,screech(1.4,1800,4200,7,-0.6,seed+5),0.0,0.45)
    lay(o,B,0,1.0); lay(o,sub(),0,0.9)
    hit=I[int(np.argmax(np.abs(I))*1)-int(0.02*SR):] ; lay(o,hit,0,0.7)
    lay(o,S[:int(1.6*SR)],0.02,scream_g); return o
save('jumpscare.wav',jump(1,0.55)); save('jumpscare2.wav',jump(7,0.8))
# short screech sting for snaps (no boom)
o=np.zeros(int(1.4*SR)); lay(o,screech(1.2,1400,3600,8,-0.2,seed=11),0,1); lay(o,sub(0.8,55),0,0.5); save('screech_sting.wav',o)
# tension riser: reversed gong swell + rising cluster + accelerating pulse, ends abruptly (silence before scare)
d=7.0; N=int(d*SR); t=np.arange(N)/SR; o=np.zeros(N)
g=G[::-1]; g=g[-N:] if len(g)>=N else np.pad(g,(N-len(g),0)); o+=g*0.7
for k,f0 in enumerate([110,116.5,155,164.8,220,233]):
    f=f0*2**(t/d*1.0); o+=saw(f,N)*0.08*(t/d)**1.5
p=np.zeros(N); tt=0.0
while tt<d-0.1:
    i=int(tt*SR); k=np.arange(int(0.12*SR)); p[i:i+len(k)]+=np.sin(2*np.pi*55*k/SR)*np.exp(-k/SR*30)
    tt+=0.75*(1-tt/d)**1.3+0.09
o+=p*0.6; o*=np.clip(t/1.0,0,1); o[-int(0.03*SR):]*=np.linspace(1,0,int(0.03*SR)); save('tension_rise.wav',o)
# dark drone bed (looping-ish), 20 s
d=20; N=int(d*SR); t=np.arange(N)/SR; o=np.zeros(N)
for f0,a in [(41.2,1),(43.6,0.7),(82.4,0.4),(123.5,0.25),(130.8,0.18)]: o+=np.sin(2*np.pi*f0*t+np.sin(2*np.pi*0.07*t)*3)*a
nz=rng.normal(0,1,N); nz=np.convolve(nz,np.ones(400)/400,'same'); o+=nz*3*(0.6+0.4*np.sin(2*np.pi*0.05*t))
o*=env(N,2,3); save('drone_dark.wav',o)
# braam (from recording) + screech for big reveals
o=np.zeros(int(3.5*SR)); lay(o,BR,0,1); lay(o,screech(2.5,700,1600,8,-0.15,seed=21),0.05,0.35); lay(o,sub(2.0,50),0,0.8); save('braam_screech.wav',o)
print('ok')
