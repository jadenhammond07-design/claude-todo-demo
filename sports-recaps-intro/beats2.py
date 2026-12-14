# 7 more samples (8-14), same helpers as beats.py
src=open('beats.py').read(); exec(src[:src.index('# 1 STADIUM')])

# 8 JERSEY CLUB: bouncy kick pattern, bed squeak, vocal-chop style stabs
x=np.zeros((N,2)); bpm=145; b=60/bpm; st=0.1
pat=[0,0.5,1.5,2,2.5,3,3.5]  # in beats per bar (jersey bounce)
for bar in range(int(D/(4*b))+1):
    for p in pat:
        at=st+(bar*4+p)*b
        if SLAM-1.4<=at<SLAM: continue
        put(x,kick(0.25,170,50,12,2.5),at,0.9)
    for q in (1,3):
        at=st+(bar*4+q)*b
        if not (SLAM-1.4<=at<SLAM): put(x,clap(),at,0.8)
    for q in range(8):
        at=st+(bar*4+q*0.5)*b
        put(x,lp(sq(880+220*(q%3),0.08),0.4)*np.exp(-T(0.08)*30)*0.2,at+b*0.25,0.6,0.4)
for at in np.arange(SLAM,D,b): put(x,lp(saw(293.7,b*0.4,(0.99,1.01)),0.35)*np.exp(-T(b*0.4)*6)*0.3,at,0.8,-0.2)
for j in range(14): put(x,clap(),SLAM-1.4+j*0.1,0.3+j*0.04)
put(x,braam(2.0,43.6),SLAM,0.8)
finish(x,'8-jersey-club')

# 9 DUBSTEP: half-time drums + wobble bass after the drop
x=np.zeros((N,2)); bpm=140; b=60/bpm
for k in range(int(SLAM/b)): put(x,kick(),SLAM-(k+1)*b,0.6)
for j in range(20): put(x,snare(0.1,230,30),SLAM-2.0+j*0.1,0.2+j*0.04)
put(x,riser(2.5),SLAM-2.5,0.7)
for k in range(int((D-SLAM)/b)+1):
    at=SLAM+k*b
    if k%4==0: put(x,kick(0.5,150,40,6,3),at,1.2)
    if k%4==2: put(x,snare(0.35,190,9),at,1.2); put(x,clap(),at,0.8)
    put(x,hat(),at+b/2,0.4)
L=D-SLAM; t=T(L); rate=np.where((t//(4*b))%2==0,1/(b/2),1/(b/3))
lfo=0.5+0.5*np.sin(2*np.pi*np.cumsum(rate)/SR)
w=saw(41.2,L,(0.99,1.0,1.01))+sq(41.2*2,L)*0.5
from scipy.signal import lfilter
out=np.zeros_like(w); y=0.0
a=0.02+0.35*lfo
for i in range(len(w)): y+=a[i]*(w[i]-y); out[i]=y
put(x,np.tanh(3*out)*0.5,SLAM,1.0)
put(x,braam(),SLAM,0.6)
finish(x,'9-dubstep')

# 10 DRUMLINE: marching snare cadence, quads, bass drums, cymbal crash
x=np.zeros((N,2)); bpm=128; b=60/bpm; st=0.1
cad=[1,0,1,1,0,1,1,1,1,0,1,1,1,1,1,1]
for k in range(int(D/(b/4))):
    at=st+k*b/4
    if SLAM-0.47<=at<SLAM: continue
    if cad[k%16]: put(x,snare(0.12,330,28),at,0.55+0.25*(k%4==0),0.2*(k%2*2-1))
    if k%4==0: put(x,tom(55,0.6),at,0.9)
    if k%8==6: put(x,tom([150,120,100,85][(k//8)%4],0.3),at,0.6,-0.4)
def crash(L=2.0): t=T(L); return hp(rng.standard_normal(len(t)),0.3)*np.exp(-t*1.8)*0.5
for j in range(8): put(x,tom(55+j*12,0.3),SLAM-0.47+j*0.058,0.7)
put(x,crash(),SLAM,1.0); put(x,tom(45,1.2),SLAM,1.2); put(x,braam(2.2,49),SLAM,0.6)
finish(x,'10-drumline')

# 11 HARDSTYLE: distorted reverse-bass kick, 150 bpm, screech lead
x=np.zeros((N,2)); bpm=150; b=60/bpm
def hkick():
    k=kick(0.45,200,55,5,6); t=T(0.45); tail=np.tanh(5*np.sin(2*np.pi*55*t))*np.clip((t-0.08)/0.1,0,1)*np.exp(-t*7)
    return np.tanh(2*(k+tail*0.8))*0.8
for k in range(int(D/b)):
    at=0.1+k*b
    if SLAM-1.2<=at<SLAM: continue
    put(x,hkick(),at,1.0 if at>SLAM else 0.6)
    put(x,hat(),at+b/2,0.5);
    if k%2==1: put(x,clap(),at,0.6)
put(x,riser(2.0),SLAM-2.0,0.7)
lead=[293.7,349.2,329.6,293.7,440.0,392.0]
for i,at in enumerate(np.arange(SLAM,D-0.4,b)):
    s=np.tanh(4*saw(lead[i%6],b*0.95,(0.985,1.0,1.015)))*np.exp(-T(b*0.95)*2)*0.25
    put(x,lp(s,0.5),at,0.8,0.2*(i%2*2-1))
finish(x,'11-hardstyle')

# 12 BOOM BAP HYPE: hard dusty drums + brass horn stabs
x=np.zeros((N,2)); bpm=95; b=60/bpm; st=0.1
def horn(f,L=0.5):
    t=T(L); s=sum(saw(f*m,L,(0.995,1.005)) for m in (1,1.26,1.5)); e=np.minimum(1,t*25)*np.exp(-t*2.5)
    return lp(np.tanh(1.5*s),0.18)*e*0.35
for k in range(int(D/b)*2):
    at=st+k*b/2; beat=k/2
    if SLAM-0.6<=at<SLAM: continue
    if k%8 in (0,3,5): put(x,kick(0.35,130,48,8,3),at,1.0)
    if k%4==2: put(x,snare(0.3,180,10),at,1.0)
    put(x,hat(),at,0.4)
for i,at in enumerate([st,st+1.5*b,st+4*b,st+5.5*b,SLAM,SLAM+b*0.75,SLAM+2*b,SLAM+4*b,SLAM+4.75*b]):
    put(x,horn([146.8,174.6,146.8,130.8,146.8,174.6,196,146.8,174.6][i]),at,0.9)
put(x,kick(1.0,120,35,3),SLAM,1.1)
finish(x,'12-boom-bap-hype')

# 13 RAGE: distorted synth arps over hard 808s
x=np.zeros((N,2)); bpm=150; b=60/bpm; st=0.1
arp=[587.3,698.5,880,1046.5,880,698.5]
for k in range(int(D/(b/2))):
    at=st+k*b/2
    s=np.tanh(3*saw(arp[k%6],b*0.45,(0.98,1.0,1.02)))*np.exp(-T(b*0.45)*5)*0.18
    put(x,lp(s,0.45),at,0.9 if at>SLAM else 0.6,0.3*(k%2*2-1))
for k in range(int(D/b)):
    at=st+k*b
    if SLAM-1.6<=at<SLAM: continue
    if k%4 in (0,3) or (at>SLAM and k%8==6): put(x,k808(43.6,b*1.5,drive=5),at,1.0)
    if k%4==2: put(x,snare(0.2,220),at,1.0); put(x,clap(),at,0.6)
    put(x,hat(),at,0.5); put(x,hat(),at+b/2,0.4)
put(x,riser(1.6),SLAM-1.6,0.6); put(x,kick(1.2,140,30,3,4),SLAM,1.1)
finish(x,'13-rage')

# 14 DRUM & BASS: fast breakbeat + reese bass
x=np.zeros((N,2)); bpm=174; b=60/bpm; st=0.1
for k in range(int(D/(b/2))):
    at=st+k*b/2; p=k%8
    if SLAM-1.4<=at<SLAM: continue
    if p in (0,5): put(x,kick(0.25,170,50,12,2),at,1.0)
    if p in (2,6): put(x,snare(0.2,230,14),at,0.9)
    put(x,hat(0.03),at,0.35); put(x,hat(0.03),at+b/4,0.2)
L=D-SLAM; r=saw(41.2,L,(0.985,1.0,1.015))+saw(82.4,L,(0.99,1.01))*0.5
put(x,np.tanh(2.5*lp(r,0.05))*0.5,SLAM,1.0)
put(x,riser(2.0),SLAM-2.0,0.6); put(x,braam(),SLAM,0.7)
finish(x,'14-drum-and-bass')
print('done')
