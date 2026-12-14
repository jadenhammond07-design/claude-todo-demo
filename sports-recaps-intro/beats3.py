# 15-19: Atlanta / Baton Rouge street-trap style (original melodies)
src=open('beats.py').read(); exec(src[:src.index('# 1 STADIUM')])
def piano(f,L=1.2,v=1.0):
    t=T(L); s=sum((0.6**i)*np.sin(2*np.pi*f*(i+1)*t*(1+0.0004*i*i)) for i in range(6))
    return s*np.exp(-t*(2.5))*np.minimum(1,t*500)*0.22*v
def pluck(f,L=1.0,damp=0.996):
    n=int(L*SR); P=max(2,int(SR/f)); y=np.zeros(n); y[:P]=rng.uniform(-1,1,P)
    for s in range(P,n,P):
        e=min(n,s+P); prev=y[s-P:e-P]; prev2=np.concatenate([[y[s-P-1] if s-P-1>=0 else 0],prev[:-1]])
        y[s:e]=0.5*(prev+prev2)*damp
    return lp(y,0.5)*0.5
def pad(fs,L):
    t=T(L); s=sum(lp(saw(f,L,(0.993,1.0,1.007)),0.04) for f in fs); return s*np.minimum(1,t/0.4)*np.minimum(1,(L-t)/0.3+0.01)*0.12
def trap_drums(x,st,b,bars,slam_gap=1.6,roll_every=4,hatpan=0.2):
    for k in range(bars*4):
        at=st+k*b
        if SLAM-slam_gap<=at<SLAM: continue
        if k%4==2: put(x,snare(0.25,210,13),at,0.9); put(x,clap(),at,0.7)
        if k%roll_every==roll_every-1:
            for j in range(6): put(x,hat(0.03),at+j*b/6,0.55,hatpan)
        elif k%8==5:
            for j in range(4): put(x,hat(0.03),at+j*b/4,0.5,-hatpan)
        else: put(x,hat(),at,0.5,hatpan); put(x,hat(),at+b/2,0.35,-hatpan)
def slam_hit(x):
    put(x,kick(1.2,130,32,3,4),SLAM,1.1); put(x,riser(1.6),SLAM-1.6,0.45)

# 15 ATL PIANO TRAP (Lil Baby type): minor piano loop, gliding 808s, hat rolls
x=np.zeros((N,2)); bpm=150; b=60/bpm; st=0.05
mel=[(0,311.1),(1,293.7),(1.5,261.6),(2,233.1),(3,261.6),(4,311.1),(5,349.2),(5.5,311.1),(6,293.7),(7,261.6)]
for bar2 in range(3):
    for p,f in mel:
        at=st+(bar2*8+p)*b; put(x,piano(f,1.0),at,0.9,0.15); put(x,piano(f/2,1.0,0.5),at,0.6,-0.15)
trap_drums(x,st,b,int(D/(4*b))+1)
for at,f,g in [(0,51.9,None),(3,51.9,46.2),(4,46.2,None),(6.5,58.3,51.9)]:
    for rep in range(4):
        tt=st+(rep*8+at)*b
        if tt>=SLAM-1.6 and tt<SLAM: continue
        put(x,k808(f,b*1.8,glide_to=g,drive=2.5),tt,1.0 if tt>SLAM else 0.75)
slam_hit(x); finish(x,'15-atl-piano-trap')

# 16 SAD GUITAR TRAP (YB type): plucked minor guitar, emotional, hard 808
x=np.zeros((N,2)); bpm=140; b=60/bpm; st=0.05
gm=[220.0,261.6,329.6,261.6,196.0,246.9,293.7,246.9,174.6,220.0,261.6,220.0,164.8,207.7,246.9,329.6]
for i in range(int(D/(b/2))):
    at=st+i*b/2; put(x,pluck(gm[i%16],1.2),at,0.9,0.25*(i%2*2-1))
put(x,pad([110,130.8,164.8],D),0,0.6)
trap_drums(x,st,b,int(D/(4*b))+1,roll_every=8)
for rep in range(int(D/(8*b))+1):
    for at,f,g in [(0,55,None),(2.5,55,None),(4,43.6,None),(6,49,41.2)]:
        tt=st+(rep*8+at)*b
        if SLAM-1.6<=tt<SLAM: continue
        put(x,k808(f,b*1.6,glide_to=g,drive=3),tt,1.0 if tt>SLAM else 0.7)
slam_hit(x); finish(x,'16-sad-guitar-trap')

# 17 DARK STREET BELLS: bells + choir pad, menacing
x=np.zeros((N,2)); bpm=145; b=60/bpm; st=0.05
bm=[622.3,587.3,466.2,587.3,523.3,466.2,415.3,466.2]
for i in range(int(D/b)):
    at=st+i*b; put(x,bell(bm[i%8],1.0),at,0.8,0.3);
    if i%2==0: put(x,bell(bm[i%8]/2,1.2),at,0.5,-0.3)
put(x,pad([103.8,155.6,207.7,246.9],D),0,0.8)
trap_drums(x,st,b,int(D/(4*b))+1)
for rep in range(int(D/(8*b))+1):
    for at,f,g in [(0,51.9,None),(1.5,51.9,None),(3,46.2,None),(4,51.9,None),(6,61.7,51.9)]:
        tt=st+(rep*8+at)*b
        if SLAM-1.6<=tt<SLAM: continue
        put(x,k808(f,b*1.3,glide_to=g,drive=3.5),tt,1.0 if tt>SLAM else 0.7)
slam_hit(x); finish(x,'17-dark-street-bells')

# 18 BOUNCY ATL FLUTE: airy flute lead, bouncy 808 + snappy clap
x=np.zeros((N,2)); bpm=155; b=60/bpm; st=0.05
def flute(f,L):
    t=T(L); vib=1+0.006*np.sin(2*np.pi*5.5*t); s=np.sin(2*np.pi*np.cumsum(f*vib)/SR)+0.15*np.sin(4*np.pi*np.cumsum(f*vib)/SR)
    br=lp(rng.standard_normal(len(t)),0.3)*0.08; return (s+br)*np.minimum(1,t/0.04)*np.exp(-t*1.2)*0.22
fm=[(0,587.3,0.75),(0.75,659.3,0.75),(1.5,698.5,1.5),(3,659.3,0.5),(3.5,587.3,0.5),(4,523.3,1.5),(6,587.3,2)]
for rep in range(int(D/(8*b))+1):
    for p,f,l in fm: put(x,flute(f,l*b),st+(rep*8+p)*b,0.9,0.1)
trap_drums(x,st,b,int(D/(4*b))+1,roll_every=4)
for rep in range(int(D/(4*b))+1):
    for at in (0,0.75,2.5):
        tt=st+(rep*4+at)*b
        if SLAM-1.6<=tt<SLAM: continue
        put(x,k808(58.3 if rep%2==0 else 51.9,b*1.0,drive=3),tt,1.0 if tt>SLAM else 0.7)
slam_hit(x); finish(x,'18-bouncy-atl-flute')

# 19 PAIN PIANO (YB type): slow emotional piano chords, strings, huge 808 drop
x=np.zeros((N,2)); bpm=130; b=60/bpm; st=0.05
chords=[(220.0,261.6,329.6),(174.6,220.0,261.6),(130.8,164.8,196.0),(164.8,207.7,246.9)]
for i in range(int(D/(2*b))+1):
    at=st+i*2*b; c=chords[i%4]
    for j,f in enumerate(c): put(x,piano(f,2*b+0.4,0.8),at+j*0.02,0.8,0.1*(j-1))
    put(x,piano(c[0]/2,2*b,0.6),at,0.6)
    put(x,piano(c[-1]*2,0.6,0.5),at+b,0.5,0.3)
put(x,pad([110,164.8,220],D),0,0.7)
# sparse before drop, full after
for k in range(int(D/b)):
    at=st+k*b
    if at<SLAM:
        if k%4==2: put(x,snare(0.3,200,10),at,0.5)
        put(x,hat(),at,0.25)
trap_drums(x,SLAM,b,int((D-SLAM)/(4*b))+1,slam_gap=0)
for rep in range(int((D-SLAM)/(4*b))+1):
    for at,f,g in [(0,55,None),(1.5,55,None),(2.5,43.6,None),(3.5,49,41.2)]:
        put(x,k808(f,b*1.2,glide_to=g,drive=3),SLAM+(rep*4+at)*b,1.0)
slam_hit(x); finish(x,'19-pain-piano')
print('done')
