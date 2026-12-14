# 25-27: college football marching band / drumline + hard 808
src=open('beats.py').read(); exec(src[:src.index('# 1 STADIUM')])
def msnare(v=1.0):  # tight high marching snare (crack + ring)
    t=T(0.14); n=hp(rng.standard_normal(len(t)),0.45)
    return (n*0.9+np.sin(2*np.pi*420*t)*0.4+np.sin(2*np.pi*660*t)*0.2)*np.exp(-t*30)*v
def quad(f): t=T(0.3); fr=f*(1+0.3*np.exp(-t*30)); return np.tanh(1.3*np.sin(2*np.pi*np.cumsum(fr)/SR))*np.exp(-t*10)*0.6
def bassdrum(f): t=T(0.5); return np.tanh(1.5*np.sin(2*np.pi*f*t*(1+0.4*np.exp(-t*25))))*np.exp(-t*7)*0.7
def crash(L=1.8): t=T(L); x=hp(rng.standard_normal(len(t)),0.25); return x*np.exp(-t*2)*0.45
def brass(fs,L,bright=0.3,v=1.0):
    t=T(L); s=sum(saw(f,L,(0.994,1.0,1.006)) for f in fs)/len(fs)
    env=np.minimum(1,t/0.03)*(0.7+0.3*np.exp(-t*8))*np.minimum(1,(L-t)/0.05+0.001)
    cut=bright*np.clip(0.5+0.5*np.exp(-t*6),0,1)
    from scipy.signal import lfilter
    y=lfilter([cut.mean()],[1,cut.mean()-1],np.tanh(1.6*s))
    return y*env*0.5*v
def tuba(f,L): t=T(L); s=saw(f,L,(0.997,1.003)); return lp(np.tanh(2*s),0.06)*np.minimum(1,t/0.02)*np.exp(-t*2)*0.7
# drumline cadence (16ths): 1=snare hit, 2=accent
CAD=[2,0,1,1,2,1,0,1,2,0,1,1,2,1,1,1]
def drumline(x,b,st=0.0,gap=0.6,heavy=1.0):
    for k in range(int(D/(b/4))+1):
        at=st+k*b/4
        if SLAM-gap<=at<SLAM or at>=D: continue
        c=CAD[k%16]
        if c: put(x,msnare(0.55 if c==1 else 0.95),at,heavy,0.25*(k%2*2-1))
        if k%16 in (6,7,14): put(x,quad([330,262,220,175][k%4]),at,0.7,-0.4)
        if k%16 in (10,11): put(x,quad([392,330][k%2]),at,0.6,0.4)
        if k%4==0: put(x,bassdrum([82,98,110,123][(k//4)%4]),at,0.8)
        if k%16==12: put(x,bassdrum(73),at,0.6)
def roll(x,start,dur):
    n=int(dur/0.04)
    for j in range(n): put(x,msnare(0.3+0.6*j/n),start+j*0.04,1.0,0.2*(j%2*2-1))
def hit808(x,b,pat,st=0.0,gap=0.6,drive=5):
    for rep in range(int(D/(4*b))+2):
        for p,f,g in pat:
            at=st+(rep*4+p)*b
            if at>=D or SLAM-gap<=at<SLAM: continue
            put(x,k808(f,b*1.1,glide_to=g,drive=drive),at,1.0 if at>SLAM else 0.8)

# 25 GAME DAY BAND: drumline cadence + brass fanfare + hard 808
x=np.zeros((N,2)); b=60/150; st=0.05
drumline(x,b,st)
fan=[(0,(293.7,370,440),0.3),(0.75,(293.7,370,440),0.3),(1.5,(329.6,415.3,493.9),0.5),(2.5,(293.7,370,440),0.3),(3,(261.6,329.6,392),0.9)]
for rep in range(4):
    for p,ch,l in fan:
        at=st+(rep*4+p)*b
        if SLAM-0.6<=at<SLAM or at>=D: continue
        put(x,brass(ch,l*b*1.6+0.1,0.3,0.9 if at>SLAM else 0.6),at,1.0)
        put(x,tuba(ch[0]/4,l*b*1.6+0.1),at,0.6)
hit808(x,b,[(0,36.7,None),(1.5,36.7,None),(2.5,41.2,36.7),(3.5,43.6,None)],st)
roll(x,SLAM-0.6,0.6); put(x,crash(),SLAM,1.0); put(x,brass((146.8,185,220,293.7),1.6,0.4),SLAM,1.2); put(x,k808(36.7,1.5,drive=6),SLAM,1.2)
finish(x,'25-game-day-band')

# 26 HBCU STAND TUNE: tuba riff + trumpet hits, bouncier, more 808
x=np.zeros((N,2)); b=60/140; st=0.05
drumline(x,b,st)
riff=[(0,98.0),(0.5,98.0),(1,116.5),(1.5,98.0),(2,130.8),(2.75,116.5),(3.5,87.3)]
for rep in range(5):
    for p,f in riff:
        at=st+(rep*4+p)*b
        if SLAM-0.6<=at<SLAM or at>=D: continue
        put(x,tuba(f,b*0.45),at,0.9)
    for p,ch in [(1,(392,493.9,587.3)),(3,(349.2,440,523.3))]:
        at=st+(rep*4+p)*b
        if SLAM-0.6<=at<SLAM or at>=D: continue
        put(x,brass(ch,b*0.4,0.35),at,0.9 if at>SLAM else 0.6,0.2)
hit808(x,b,[(0,49,None),(0.5,49,None),(1.5,49,None),(2,58.3,49),(3,43.6,None),(3.5,49,None)],st,drive=6)
roll(x,SLAM-0.6,0.6); put(x,crash(),SLAM,1.0); put(x,brass((196,246.9,293.7,392),1.4,0.45),SLAM,1.2); put(x,k808(49,1.4,drive=6),SLAM,1.2)
finish(x,'26-hbcu-stand-tune')

# 27 DRUMLINE BATTLE: drums only build (snares/quads/basses) then full band + 808 slam
x=np.zeros((N,2)); b=60/160; st=0.05
drumline(x,b,st,heavy=1.1)
for k in range(int(SLAM/(b/2))):
    at=st+k*b/2
    if at<SLAM-0.6 and k%8 in (0,3,6): put(x,bassdrum(65),at,0.9)
roll(x,SLAM-0.6,0.6)
put(x,crash(),SLAM,1.0)
for rep in range(4):
    for p,ch,l in [(0,(220,277.2,329.6),0.5),(0.75,(220,277.2,329.6),0.25),(1.5,(246.9,311.1,370),0.5),(2.5,(293.7,370,440),1.2)]:
        at=SLAM+(rep*4+p)*b
        if at>=D: continue
        put(x,brass(ch,l*b*2,0.4),at,1.0); put(x,tuba(ch[0]/4,l*b*2),at,0.7)
hit808(x,b,[(0,41.2,None),(1,41.2,None),(1.75,49,41.2),(2.5,41.2,None),(3.5,36.7,None)],SLAM,gap=0,drive=6)
put(x,k808(41.2,1.4,drive=6),SLAM,1.3)
finish(x,'27-drumline-battle')
print('done')
