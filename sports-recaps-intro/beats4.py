# 20-24: high-energy, up-tempo street trap (drums from second 0, double-time)
src=open('beats.py').read(); exec(src[:src.index('# 1 STADIUM')])
s3=open('beats3.py').read(); exec(s3[s3.index('def piano'):s3.index('# 15 ATL')])
def flute(f,L):
    t=T(L); vib=1+0.006*np.sin(2*np.pi*5.5*t); s=np.sin(2*np.pi*np.cumsum(f*vib)/SR)+0.15*np.sin(4*np.pi*np.cumsum(f*vib)/SR)
    br=lp(rng.standard_normal(len(t)),0.3)*0.08; return (s+br)*np.minimum(1,t/0.04)*np.exp(-t*1.2)*0.22
def hype_drums(x,b,st=0.0,gap=0.8):
    for k in range(int(D/(b/2))+2):
        at=st+k*b/2
        if SLAM-gap<=at<SLAM: continue
        # double-time: snare/clap every other beat, hats in 16ths with rolls
        if k%4==2: put(x,snare(0.2,230,15),at,1.0); put(x,clap(),at,0.9); put(x,clap(),at+0.015,0.5,0.4)
        if k%8 in (0,3,5): put(x,kick(0.2,180,55,14,3),at,0.7)
        if k%8==7:
            for j in range(8): put(x,hat(0.025),at+j*b/16,0.5+0.03*j,0.3)
        else:
            for j in range(2): put(x,hat(),at+j*b/4,0.55 if j==0 else 0.35,0.25*(j*2-1))
        if k%16==12: put(x,ohat(),at,0.3)
def roll_in(x):
    for j in range(8): put(x,snare(0.1,240,30),SLAM-0.8+j*0.1,0.3+j*0.07)
    put(x,riser(1.2),SLAM-1.2,0.5)
    put(x,kick(1.2,140,30,3,5),SLAM,1.2); put(x,braam(1.8,41.2),SLAM,0.6)
def bass_line(x,b,notes,st=0.0,gap=0.8,drive=4):
    # notes: list of (beat_offset, freq, glide_to) over 4 beats; loop
    for rep in range(int(D/(4*b))+2):
        for p,f,g in notes:
            at=st+(rep*4+p)*b
            if at>=D or SLAM-gap<=at<SLAM: continue
            put(x,k808(f,b*0.9,glide_to=g,drive=drive),at,1.0 if at>SLAM else 0.85)

# 20 TURNT PIANO (fast ATL piano)
x=np.zeros((N,2)); b=60/170
mel=[311.1,293.7,261.6,233.1,261.6,311.1,349.2,311.1]
for i in range(int(D/(b/2))): put(x,piano(mel[i%8],0.6),i*b/2,0.8,0.15);
for i in range(int(D/(2*b))): put(x,piano(mel[(i*2)%8]/2,0.8,0.6),i*2*b,0.6,-0.15)
hype_drums(x,b); bass_line(x,b,[(0,51.9,None),(1,51.9,None),(1.75,46.2,None),(2.5,51.9,None),(3.25,58.3,46.2)])
roll_in(x); finish(x,'20-turnt-piano')

# 21 GO CRAZY BELLS (fast menacing bells)
x=np.zeros((N,2)); b=60/165
bm=[622.3,587.3,466.2,587.3,523.3,466.2,415.3,466.2]
for i in range(int(D/(b/2))): put(x,bell(bm[i%8],0.5),i*b/2,0.8,0.3*(i%2*2-1))
put(x,pad([103.8,155.6,207.7],D),0,0.6)
hype_drums(x,b); bass_line(x,b,[(0,51.9,None),(0.75,51.9,None),(1.5,61.7,51.9),(2,46.2,None),(3,51.9,None),(3.5,58.3,None)],drive=5)
roll_in(x); finish(x,'21-go-crazy-bells')

# 22 HYPE FLUTE (fast bouncy flute)
x=np.zeros((N,2)); b=60/168
fm=[587.3,659.3,698.5,659.3,587.3,523.3,587.3,698.5]
for i in range(int(D/(b/2))): put(x,flute(fm[i%8],b*0.48),i*b/2,0.9,0.1)
hype_drums(x,b); bass_line(x,b,[(0,58.3,None),(0.75,58.3,None),(1.5,51.9,None),(2.5,58.3,None),(3.25,65.4,58.3)])
roll_in(x); finish(x,'22-hype-flute')

# 23 STADIUM TRAP (trap drums + brass stabs + crowd-chant style stomps)
x=np.zeros((N,2)); b=60/160
def horn(f,L=0.35):
    t=T(L); s=sum(saw(f*m,L,(0.995,1.005)) for m in (1,1.19,1.5)); return lp(np.tanh(1.8*s),0.22)*np.minimum(1,t*40)*np.exp(-t*3)*0.35
hp_=[(0,146.8),(0.75,146.8),(1.5,174.6),(2.5,164.8),(3,146.8)]
for rep in range(int(D/(4*b))+1):
    for p,f in hp_:
        at=rep*4*b+p*b
        if not(SLAM-0.8<=at<SLAM): put(x,horn(f),at,0.9)
    for p in (0,1,2,3):
        at=rep*4*b+p*b
        if not(SLAM-0.8<=at<SLAM): put(x,stomp(),at,0.6)
hype_drums(x,b); bass_line(x,b,[(0,36.7,None),(1.5,36.7,None),(2.5,43.6,36.7),(3.5,41.2,None)],drive=5)
roll_in(x); finish(x,'23-stadium-trap')

# 24 RAGE TRAP (fast distorted synth arp + hardest 808)
x=np.zeros((N,2)); b=60/170
arp=[587.3,698.5,880,1046.5,880,698.5,587.3,523.3]
for i in range(int(D/(b/4))):
    s=np.tanh(3*saw(arp[i%8],b*0.22,(0.98,1.0,1.02)))*np.exp(-T(b*0.22)*8)*0.16
    put(x,lp(s,0.5),i*b/4,0.9 if i*b/4>SLAM else 0.7,0.35*(i%2*2-1))
hype_drums(x,b); bass_line(x,b,[(0,43.6,None),(0.5,43.6,None),(1.5,43.6,None),(2,49,None),(2.75,43.6,None),(3.5,55,43.6)],drive=6)
roll_in(x); finish(x,'24-rage-trap',pump=False)
print('done')
