import numpy as np, soundfile as sf, subprocess
SR=48000; D=10.0; n=int(SR*D); out=np.zeros((n,2)); rng=np.random.default_rng(1)
BT=0.4  # 150 bpm, slam at beat 14
SLAM=5.6
def add(sig,at,g=1.0,pan=0.0):
    i=int(at*SR); s=sig[:max(0,n-i)]
    if s.ndim==1: s=np.stack([s*(1-pan*0.5),s*(1+pan*0.5)],1)
    out[i:i+len(s)]+=s*g
def lp(x,a):
    y=np.zeros_like(x); p=0.0
    for i in range(len(x)): p+=a*(x[i]-p); y[i]=p
    return y
def env(L,dec): tt=np.arange(int(L*SR))/SR; return tt,np.exp(-tt*dec)
def kick(L=0.5,f0=150,f1=45,dec=7):
    tt,e=env(L,dec); f=f1+(f0-f1)*np.exp(-tt*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*e
def snare(L=0.25):
    tt,e=env(L,18); return (rng.standard_normal(len(tt))*0.7+np.sin(2*np.pi*190*tt)*0.5)*e
def hat(L=0.06):
    tt,e=env(L,70); x=rng.standard_normal(len(tt)); x=x-lp(x,0.3); return x*e
def tom(f=90,L=0.6):
    tt,e=env(L,6); fr=f*(1+0.5*np.exp(-tt*20)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*e
def saw(f,L):
    tt=np.arange(int(L*SR))/SR; return 2*((tt*f)%1)-1
def stab(L=0.9,root=73.4):
    tt,e=env(L,3.5); x=sum(saw(root*m*d,L) for m in (1,1.189,1.498,2) for d in (0.996,1.004))
    return lp(x,0.12)*e*0.3
def braam(L=2.6,root=36.7):
    tt=np.arange(int(L*SR))/SR; e=np.minimum(1,tt/0.03)*np.exp(-tt*1.1)
    x=sum(saw(root*m*d,L) for m in (1,2,3) for d in (0.995,1.0,1.006)); return lp(x,0.05)*e*0.35
# drone under everything
tt=np.arange(n)/SR; dr=lp(saw(36.7,D)+saw(36.9,D),0.02)*0.35*np.minimum(1,tt/1.5); add(dr,0,0.6)
# bass ostinato 16ths from beat 2 to the end
for i in range(int((D-0.8)/(BT/4))):
    at=0.8+i*BT/4
    if SLAM-0.4<=at<SLAM: continue
    tt2,e=env(BT/4,22); note=73.4 if (i%8)<6 else 82.4
    add(lp(saw(note,BT/4),0.08)*e,at,0.35 if at<SLAM else 0.4)
# drums
for b in range(2,25):
    at=b*BT
    if at>=D-0.4: break
    if SLAM-0.4<=at<SLAM: continue
    add(kick(),at,0.9)
    if b>=4 and b%2==1: add(snare(),at,0.45)
    if b>=8:
        add(hat(),at,0.18,0.4); add(hat(),at+BT/2,0.12,-0.4)
    if b%4==0: add(tom(70),at+BT*0.75,0.5,-0.3)
# snare roll into slam
for i in range(16): add(snare(0.12),SLAM-1.6+i*0.1,0.12+0.025*i)
# hits
for h in (1.6,3.2): add(stab(),h,0.9); add(kick(0.9,110,35,4),h,0.8)
add(braam(),SLAM,1.0); add(kick(1.6,100,28,2.5),SLAM,1.3)
add(stab(1.4),9.2,0.7); add(kick(1.2,100,30,3),9.2,0.9)
def load(name):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/{name}.wav','-ar',str(SR),'-ac','2',f'_{name}.wav'],check=True)
    return sf.read(f'_{name}.wav')[0]
add(load('revwhoosh'),SLAM-1.05,0.6); add(load('boom'),SLAM,0.8); add(load('impact'),SLAM,0.7)
for h in (1.6,3.2): add(load('impact'),h,0.5); add(load('bigwhoosh'),h-0.15,0.3)
add(load('bigwhoosh'),6.8,0.25)
k=int(0.6*SR); out[-k:]*=np.linspace(1,0,k)[:,None]
sf.write('music2.wav',out/np.abs(out).max()*0.8,SR)
