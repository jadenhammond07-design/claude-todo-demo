import numpy as np, soundfile as sf, subprocess
SR=48000; D=10.0; n=int(SR*D); t=np.arange(n)/SR
out=np.zeros((n,2))
def add(sig,at,g=1.0,pan=0):
    i=int(at*SR); s=sig[:n-i]
    if s.ndim==1: s=np.stack([s,s],1)
    out[i:i+len(s)]+=s*g
def load(name):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/{name}.wav','-ar',str(SR),'-ac','2',f'_{name}.wav'],check=True)
    return sf.read(f'_{name}.wav')[0]
def kick(L=0.6,f0=140,f1=42):
    tt=np.arange(int(L*SR))/SR; f=f1+(f0-f1)*np.exp(-tt*25); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt*6)
SLAM=5.6
# building pulse beat (120bpm, faster near slam)
beats=list(np.arange(0.5,1.5,0.5))+[1.55,2.3,3.05,3.8,4.55]+list(np.arange(4.8,5.5,0.125))
for b in beats: add(kick(),b,0.9 if b<4.8 else 0.6)
# long riser: noise + rising tone up to the slam
rl=SLAM-0.3; tt=np.arange(int(rl*SR))/SR; env=(tt/rl)**2.2
f=80+600*(tt/rl)**2; tone=np.sin(2*np.pi*np.cumsum(f)/SR)*0.25+np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*0.12
noise=np.random.randn(len(tt)); noise=np.convolve(noise,np.ones(30)/30,'same')*1.2
add((tone+noise*0.5)*env,0.3,0.5)
imp=load('impact'); wh=load('bigwhoosh'); rw=load('revwhoosh'); bm=load('boom'); cr=load('crowd'); r2=load('riser2')
for b in [1.55,2.3,3.05,3.8]: add(imp,b,0.8); add(wh,b-0.12,0.5)
add(rw,SLAM-1.05,0.9); add(r2,SLAM-1.3,0.5)
add(bm,SLAM,1.2); add(imp,SLAM,1.0); add(kick(1.8,90,30),SLAM,1.4)
add(cr,SLAM+0.1,0.45)
add(wh,6.7,0.35); add(imp,7.2,0.35)
fade=np.ones(n); k=int(0.5*SR); fade[-k:]=np.linspace(1,0,k); out*=fade[:,None]
sf.write('sfx.wav',out*0.5,SR)
