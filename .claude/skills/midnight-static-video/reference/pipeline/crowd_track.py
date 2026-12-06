import numpy as np, soundfile as sf, json
B='/tmp/claude-0/pack/Stick3D-Pack/02-videos/shutdown-ep3/'; C='/tmp/claude-0/crowd/'
d=json.load(open(B+'timeline.json')); ws=d['words']; SR=48000; N=int(d['duration']*SR)+SR
out=np.zeros((N,2),np.float32)
def ld(n):
    a,sr=sf.read(C+n,dtype='float32'); assert sr==SR,(n,sr)
    if a.ndim==1: a=np.stack([a,a],1)
    return a/np.abs(a).max()
def put(t,a,g,fi=0.05,fo=0.3):
    a=a.copy(); n1=int(fi*SR); n2=int(fo*SR); a[:n1]*=np.linspace(0,1,n1)[:,None]; a[-n2:]*=np.linspace(1,0,n2)[:,None]
    i=int(t*SR); out[i:i+len(a)]+=a[:N-i]*g
W=lambda ph:[w for w in ws if w['sec']==3 and w['w'].strip('".,?').lower()==ph][0]['s']
yes=W('half'); trap=[w for w in ws if w['sec']==3 and w['w']=='The'][0]['s']; march=W('people'); q=W('would')
keep,shut,yeah=ld('keep.wav'),ld('shut.wav'),ld('yeah.wav')
put(yes+0.4,ld('cheer1.wav'),0.10,0.3,1.2)            # the yes side cheers
put(trap+0.3,ld('boo1.wav'),0.08,0.3,1.2)             # the other half boos
# chanting crowd: call and response every 1.25 s, through the protest shot
t=march-0.2; i=0
while t<q+2.6:
    put(t,keep if i%2==0 else shut,0.58); t+=1.25; i+=1
put(march-0.3,ld('cheer2.wav'),0.09,0.4,1.0); put(march+3.6,ld('cheer3.wav'),0.08,0.4,1.0); put(march+0.5,ld('boo2.wav'),0.06,0.4,1.0)
put(march+1.9,yeah,0.32)
# envelope: duck under narration, fade out after the question starts
env=np.ones(N,np.float32)
for w in ws:
    if w['sec']==3: env[int((w['s']-0.1)*SR):int((w['e']+0.1)*SR)]=0.45
k=int(0.08*SR); env=np.convolve(env,np.ones(k)/k,'same')
i0=int(q*SR); i1=int((q+2.8)*SR); env[i0:i1]*=np.linspace(1,0,i1-i0); env[i1:]=0
out*=env[:,None]
sf.write(B+'crowd.wav',out,SR); print('peak',float(np.abs(out).max()))
