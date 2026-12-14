import numpy as np, soundfile as sf, subprocess, sys
SR=48000; D=12.0; n=int(SR*D)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),'-ac','2','_tmp.wav'],check=True)
    return sf.read('_tmp.wav')[0]
def put(x,s,at,g=1.0):
    i=int(at*SR); s=s[:n-i]; x[i:i+len(s)]+=s*g
# music: band B 0-9.4 then 6.4-9.4 again with a 0.4 s crossfade -> 12 s
m=load('/home/user/claude-todo-demo/sports-recaps-intro/music-samples/29-hbcu-band-real-B.mp3')
a=m[:int(9.4*SR)]; b=m[int(6.4*SR):int(9.4*SR)]
xf=int(0.4*SR); r=np.linspace(0,1,xf)[:,None]
music=np.concatenate([a[:-xf],a[-xf:]*(1-r)+b[:xf]*r,b[xf:]])
music=np.concatenate([music,np.zeros((max(0,n-len(music)),2))])[:n]
f=int(0.6*SR); music[-f:]*=np.linspace(1,0,f)[:,None]
sfx=np.zeros((n,2))
put(sfx,load(S+'bigwhoosh.wav'),0.25,0.5)
put(sfx,load(S+'revwhoosh.wav'),4.55,0.55)
put(sfx,load(S+'boom.wav'),5.6,0.7); put(sfx,load(S+'impact.wav'),5.6,0.6)
put(sfx,load(S+'whoosh.wav'),6.25,0.25)
put(sfx,load(S+'popin.wav'),7.45,0.6); put(sfx,load(S+'popin2.wav'),7.6,0.5)
put(sfx,load(S+'click.wav'),8.6,1.0); put(sfx,load(S+'camclick.wav'),8.6,0.6); put(sfx,load(S+'ding2.wav'),8.65,0.45)
put(sfx,load(S+'click.wav'),9.5,1.0); put(sfx,load(S+'camclick.wav'),9.5,0.6); put(sfx,load(S+'ding.wav'),9.53,0.55); put(sfx,load(S+'notify.wav'),9.6,0.35)
if sys.argv[1]=='storm':
    th=load(S+'thunder.wav'); st=load(S+'static.wav'); rb=load(S+'rumble.wav')
    for i,t0 in enumerate([1.15,3.05,5.6,8.25,10.6]):
        put(sfx,st[int(0.5*SR):int(0.9*SR)]*np.linspace(1,0,int(0.4*SR))[:,None],t0,0.35)
        put(sfx,th,t0+0.05,0.55 if t0!=5.6 else 0.8)
    put(sfx,rb,0.0,0.25)
k=int(0.6*SR); sfx[-k:]*=np.linspace(1,0,k)[:,None]
sf.write('music5.wav',music,SR); sf.write('sfx5_'+sys.argv[1]+'.wav',sfx,SR)
