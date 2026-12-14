# 7 pumped-up 10 s music samples, drop at SLAM (logo lands)
import numpy as np, soundfile as sf, os
SR=48000; D=10.0; N=int(SR*D); SLAM=5.57
rng=np.random.default_rng(7); os.makedirs('samples',exist_ok=True)
def T(L): return np.arange(int(L*SR))/SR
def put(x,s,at,g=1.0,pan=0.0):
    i=int(at*SR)
    if i>=N or i<0: return
    s=s[:N-i]
    if s.ndim==1: s=np.stack([s*(1-pan)*1.0,s*(1+pan)*1.0],1)*0.8
    x[i:i+len(s)]+=s*g
def lp(s,a):  # one-pole lowpass (vectorised via IIR approx using cumulative)
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],s)
def hp(s,a): return s-lp(s,a)
def saw(f,L,det=(1.0,)):
    t=T(L); return sum(2*((t*f*d)%1)-1 for d in det)/len(det)
def sq(f,L): t=T(L); return np.sign(np.sin(2*np.pi*f*t))
def kick(L=0.4,f0=160,f1=45,dec=9,drive=2.0):
    t=T(L); ph=2*np.pi*(f1*t+(f0-f1)/30*(1-np.exp(-30*t))); return np.tanh(drive*np.sin(ph))*np.exp(-t*dec)
def k808(f=49,L=0.9,glide_to=None,drive=3.0):
    t=T(L); fr=np.full_like(t,f) if glide_to is None else f+(glide_to-f)*np.clip(t/0.15,0,1)
    fr=fr*(1+1.5*np.exp(-t*40)); return np.tanh(drive*np.sin(2*np.pi*np.cumsum(fr)/SR))*np.exp(-t*2.2)*np.minimum(1,t*300)
def snare(L=0.22,tone=200,dec=16):
    t=T(L); n=hp(rng.standard_normal(len(t)),0.25); return (n*0.8+np.sin(2*np.pi*tone*t)*0.5)*np.exp(-t*dec)
def clap(L=0.2):
    t=T(L); n=hp(rng.standard_normal(len(t)),0.3); e=np.exp(-t*25)
    for o in (0.01,0.02): e+=np.exp(-np.clip(t-o,0,None)*80)*(t>o)*0.6
    return n*e*0.7
def hat(L=0.05,dec=90): t=T(L); return hp(rng.standard_normal(len(t)),0.6)*np.exp(-t*dec)*0.35
def ohat(): return hat(0.25,14)
def stomp(): t=T(0.35); return (np.tanh(2*np.sin(2*np.pi*(60*t)))*0.7+lp(rng.standard_normal(len(t)),0.1)*0.8)*np.exp(-t*12)
def tom(f=80,L=0.7): t=T(L); fr=f*(1+0.6*np.exp(-t*18)); return np.tanh(1.5*np.sin(2*np.pi*np.cumsum(fr)/SR))*np.exp(-t*5)
def cowbell(f=560,L=0.3):
    t=T(L); s=sq(f,L)*0.5+sq(f*1.48,L)*0.5; return lp(s,0.25)*np.exp(-t*9)*0.5
def braam(L=2.5,f=36.7):
    t=T(L); e=np.minimum(1,t/0.02)*np.exp(-t*0.9)
    s=sum(saw(f*m,L,(0.994,1.0,1.007)) for m in (1,2,3,4)); return np.tanh(2*lp(s,0.06))*e*0.6
def riser(L):
    t=T(L); f=200+3000*(t/L)**2; s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.3+hp(rng.standard_normal(len(t)),0.2)*0.4
    return s*(t/L)**2
def power(f,L,drive=8,mute=False):
    s=saw(f,L,(0.995,1.0,1.006))+saw(f*1.5,L,(0.997,1.004))*0.8+saw(f*2,L)*0.5
    s=np.tanh(drive*lp(s,0.35))
    t=T(L); e=np.exp(-t*(14 if mute else 1.5))*np.minimum(1,t*400)
    return lp(s,0.25 if mute else 0.4)*e*0.35
def supersaw(f,L):
    t=T(L); s=sum(saw(f*m,L,(0.99,0.995,1.0,1.005,1.01)) for m in (1,1.498,2)); return lp(s,0.3)*np.minimum(1,t*200)*0.25
def bell(f,L=0.8): t=T(L); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.76*t)+0.2*np.sin(2*np.pi*f*5.4*t))*np.exp(-t*4)*0.3
def finish(x,name,pump=False):
    if pump:  # sidechain pump after the drop
        env=np.ones(N); b=60/150
        for k in range(40):
            at=SLAM+k*b
            if at>=D: break
            i=int(at*SR); L=int(b*SR); env[i:i+L]=np.minimum(env[i:i+L],0.35+0.65*np.clip(np.arange(L)/(0.6*L),0,1)[:N-i])
        x[:,:]*=env[:,None]
    f=int(0.5*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; x[:int(0.05*SR)]*=np.linspace(0,1,int(0.05*SR))[:,None]
    x=np.tanh(1.3*x/np.max(np.abs(x)))
    x=x/np.max(np.abs(x))*0.89; sf.write(f'samples/{name}.wav',x,SR)

# 1 STADIUM STOMP: stomp stomp clap + taiko + brass stabs
x=np.zeros((N,2)); b=60/100
for k in range(int(D/b)):
    at=k*b+0.15
    put(x,stomp(),at,1.0); put(x,stomp(),at+b/2,0.9)
    if k%2==1: put(x,clap(),at,0.9); put(x,clap(),at+0.012,0.5,0.4)
    if at>SLAM: put(x,tom(70),at+b*0.75,0.6,-0.3)
put(x,riser(1.5),SLAM-1.5,0.5)
for at in np.arange(SLAM,D-0.5,b*2): put(x,power(73.4,0.5,mute=True),at,0.9); put(x,power(73.4,0.5,mute=True),at+b*0.5,0.7)
put(x,braam(),SLAM,1.0); put(x,kick(1.0,120,35,4),SLAM,1.2)
finish(x,'1-stadium-stomp')

# 2 TRAP HYPE: 808 slides, rolling hats, saw riff
x=np.zeros((N,2)); bpm=140; b=60/bpm; st=0.2
riff=[146.8,146.8,174.6,164.8,146.8,130.8,146.8,196.0]
for k in range(int(D/b)):
    at=st+k*b
    if k%8 in (0,3,6): put(x,k808(49 if k%16<8 else 43.6,b*2.5,glide_to=(41.2 if k%8==6 else None)),at,1.0 if at>SLAM else 0.7)
    if k%4==2: put(x,snare(0.25,220),at,0.9); put(x,clap(),at,0.6)
    roll=(k%8==7)
    if roll:
        for j in range(6): put(x,hat(0.03),at+j*b/6,0.7)
    else: put(x,hat(),at,0.6,0.3); put(x,hat(),at+b/2,0.45,-0.3)
    if at>SLAM-0.01 or at<SLAM-2.3: put(x,lp(saw(riff[k%8]*2,b*0.9,(0.99,1.0,1.01)),0.3)*np.exp(-T(b*0.9)*3)*0.25,at,0.8)
put(x,riser(2.0),SLAM-2.0,0.6); put(x,braam(),SLAM,0.9)
finish(x,'2-trap-hype')

# 3 PHONK: cowbell melody, distorted 808, fast hats
x=np.zeros((N,2)); bpm=130; b=60/bpm; st=0.1
mel=[740,740,880,659,740,587,659,554]
for k in range(int(D/b)*2):
    at=st+k*b/2
    put(x,cowbell(mel[k%8]),at,0.8 if at>SLAM or k%2==0 else 0.5,0.2)
for k in range(int(D/b)):
    at=st+k*b
    put(x,hat(),at,0.5); put(x,hat(),at+b/2,0.4); put(x,hat(),at+b/4,0.25); put(x,hat(),at+3*b/4,0.25)
    if at>SLAM-0.02 or at<SLAM-1.9:
        if k%4 in (0,2): put(x,k808(41.2,b*1.8,drive=6),at,1.0)
        if k%4 in (1,3): put(x,snare(0.2,180),at,0.9); put(x,clap(),at,0.7)
put(x,riser(1.8),SLAM-1.8,0.5); put(x,kick(1.2,140,30,3,4),SLAM,1.2)
finish(x,'3-phonk')

# 4 HARD ROCK: double kick, distorted power chords
x=np.zeros((N,2)); bpm=150; b=60/bpm; st=0.15
ch=[82.4,82.4,98.0,110.0]
for k in range(int(D/b)):
    at=st+k*b; bar=k//4
    if at<SLAM-1.6 or at>=SLAM-0.02:
        for j in range(4): put(x,kick(0.15,140,55,25,2.5),at+j*b/4,0.6 if at>SLAM else 0.4)
        if k%2==1: put(x,snare(0.3,190,12),at,1.0)
        put(x,power(ch[bar%4],b*0.5,mute=True),at,0.8,-0.3); put(x,power(ch[bar%4],b*0.5,mute=True),at+b/2,0.7,0.3)
        put(x,ohat(),at,0.3)
for j in range(16): put(x,snare(0.12,200,25),SLAM-1.6+j*0.1,0.3+j*0.04)
put(x,power(82.4,3.5),SLAM,1.0,-0.2); put(x,power(82.4*1.003,3.5),SLAM,0.8,0.2); put(x,kick(1.2,120,35,3),SLAM,1.2)
finish(x,'4-hard-rock')

# 5 EDM DROP: build with snare roll + riser, supersaw drop with pumping
x=np.zeros((N,2)); bpm=150; b=60/bpm
for k in range(int(SLAM/b)):
    at=SLAM-(k+1)*b
    if at<0: break
    put(x,kick(),at,0.8)
for j in range(24): put(x,snare(0.1,240,30),SLAM-2.4+j*0.1,0.15+j*0.03)
put(x,riser(3.0),SLAM-3.0,0.7)
prog=[73.4,73.4,58.3,65.4]
for k in range(int((D-SLAM)/b)+1):
    at=SLAM+k*b
    put(x,kick(0.35,170,48,8,2.5),at,1.2); put(x,hat(),at+b/2,0.6)
    if k%2==1: put(x,clap(),at,0.8)
    if k%2==0: put(x,supersaw(prog[(k//4)%4]*2,b*2),at,0.9)
    put(x,lp(saw(prog[(k//4)%4],b*0.5),0.15)*np.exp(-T(b*0.5)*6),at+b/2,0.8)
put(x,braam(),SLAM,0.7)
finish(x,'5-edm-drop',pump=True)

# 6 DRILL: sliding 808s, triplet hats, dark bells
x=np.zeros((N,2)); bpm=142; b=60/bpm; st=0.1
bl=[311.1,293.7,261.6,233.1]
for k in range(int(D/b)):
    at=st+k*b
    if k%2==0: put(x,bell(bl[(k//2)%4]),at,0.6,0.3)
    if at>SLAM-0.02 or at<SLAM-1.7:
        if k%8 in (0,5): put(x,k808(55,b*2,glide_to=41.2 if k%8==5 else None,drive=2.5),at,1.0)
        if k%8 in (2,6): put(x,snare(0.2,210),at,0.9)
        if k%4==3:
            for j in range(3): put(x,hat(),at+j*b/3,0.6)
        else: put(x,hat(),at,0.5); put(x,hat(),at+b/2,0.35)
put(x,riser(1.7),SLAM-1.7,0.5); put(x,braam(2.5,41.2),SLAM,0.9)
finish(x,'6-drill')

# 7 EPIC TRAILER: pulsing strings ostinato, taikos, braams
x=np.zeros((N,2)); bpm=150; b=60/bpm
for k in range(int(D/(b/4))):
    at=0.1+k*b/4
    if SLAM-0.5<=at<SLAM: continue
    nt=[146.8,146.8,174.6,146.8][(k//2)%4]
    put(x,lp(saw(nt,b/4,(0.995,1.005)),0.2)*np.exp(-T(b/4)*10)*0.4,at,0.5+0.5*min(1,at/SLAM))
for k in range(int(D/b)):
    at=0.1+k*b
    if SLAM-0.5<=at<SLAM: continue
    put(x,tom(65,0.8),at,0.9 if k%2==0 else 0.6)
    if at>SLAM: put(x,tom(110,0.4),at+b/2,0.5,0.3); put(x,snare(0.3,180,10),at,0.5 if k%2 else 0)
put(x,braam(3.0),SLAM,1.1); put(x,braam(2.0,43.6),SLAM+2.4,0.8); put(x,riser(2.0),SLAM-2.0,0.6)
finish(x,'7-epic-trailer')
print('done')
