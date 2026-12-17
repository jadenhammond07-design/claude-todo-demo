# score + scene-matched SFX + ducked mix for THE KID THEY CUT
import numpy as np, soundfile as sf, json, subprocess
SR=48000; TL=json.load(open('tl.json')); EV=TL['tl']; DUR=TL['dur']; N=int(DUR*SR)+SR
for i,e in enumerate(EV): e['end']=EV[i+1]['t0'] if i+1<len(EV) else DUR
rng=np.random.default_rng(5); SFX='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
def ld(n):
    a,sr=sf.read(n if n.startswith('/') else SFX+n+'.wav',dtype='float32'); a=a.mean(1) if a.ndim>1 else a
    if sr!=SR: a=np.interp(np.arange(int(len(a)*SR/sr))*sr/SR,np.arange(len(a)),a)
    return a/max(1e-6,np.abs(a).max())
def put(buf,sig,t,g=1.):
    i=int(t*SR)
    if i>=len(buf) or i+len(sig)<0: return
    j=min(len(buf),i+len(sig)); s0=max(0,-i); buf[max(0,i):j]+=sig[s0:j-i]*g
def loop(sig,d,fade=.05):
    n=int(d*SR); out=np.tile(sig,n//len(sig)+2)[:n].copy(); f=min(n//2,int(fade*SR)); out[:f]*=np.linspace(0,1,f); out[-f:]*=np.linspace(1,0,f); return out
def env(n,a=.01,r=.3):
    e=np.ones(n); ai=min(n,int(a*SR)); ri=min(n,int(r*SR)); e[:ai]=np.linspace(0,1,ai); e[n-ri:]*=np.linspace(1,0,ri); return e
def lp(x,c):  # one-pole lowpass
    y=np.empty_like(x); a=np.exp(-2*np.pi*c/SR); s=0.
    import scipy.signal as ss
    return ss.lfilter([1-a],[1,-a],x)
# ---------- instruments ----------
def tone(f,d,h=(1,.5,.25,.12),dec=3.):
    t=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*(k+1)*t) for k,a in enumerate(h))*np.exp(-t*dec)
def piano(f,d): return tone(f,d,(1,.45,.2,.1,.05),2.2)*env(int(d*SR),.005,.2)*.5
def pad(fs,d):
    t=np.arange(int(d*SR))/SR; x=np.zeros(len(t))
    for f in fs:
        for dt in (-.4,.4): x+=2*((t*(f+dt))%1)-1
    return lp(x,1200)*env(len(t),.6,.8)*.07
def kick(): t=np.arange(int(.35*SR))/SR; return np.tanh(2*np.sin(2*np.pi*(45*t+(120/18)*(1-np.exp(-18*t)))))*np.exp(-t*9)
def snare(): n=int(.22*SR); t=np.arange(n)/SR; return (rng.standard_normal(n)*.7+np.sin(2*np.pi*190*t))*np.exp(-t*20)*.6
def hat(): n=int(.05*SR); return np.diff(np.r_[0,rng.standard_normal(n)])*np.exp(-np.arange(n)/SR*90)*.25
def taiko(): t=np.arange(int(.9*SR))/SR; return (np.sin(2*np.pi*(62*t+20*(1-np.exp(-10*t))))*np.exp(-t*5)+rng.standard_normal(len(t))*np.exp(-t*40)*.3)
def bass(f,d): t=np.arange(int(d*SR))/SR; return np.tanh(3*np.sin(2*np.pi*f*t))*env(len(t),.005,.1)*np.exp(-t*2)*.4
def note(n): return 440*2**((n-69)/12)
CH={'Am':[57,60,64],'F':[53,57,60],'C':[48,52,55],'G':[55,59,62],'Em':[52,55,59],'Dm':[50,53,57]}
PROG={'sad':['Am','F','C','G'],'hope':['F','G','Am','C'],'emo':['C','G','Am','F'],'epic':['Am','F','C','G'],'tri':['C','G','Am','F']}
def cue(style,d):
    n=int(d*SR); x=np.zeros(n+SR*2)
    if style in('sad','emo','hope','think'):
        bpm={'sad':70,'emo':66,'hope':84,'think':90}[style]; b=60/bpm; prog=PROG['sad' if style=='think' else style]; k=0; t=0.
        while t<d:
            ch=CH[prog[(k//8)%4]];
            if k%8==0: put(x,pad([note(m) for m in ch],8*b+1),t,1.2 if style!='think' else .7)
            m=ch[[0,1,2,1][k%4]]+(12 if style!='think' else 0); put(x,piano(note(m),b*2),t,.55 if style!='think' else .35)
            if style=='hope' and k%2==0: put(x,kick()*.35,t)
            if style=='think': put(x,np.sin(2*np.pi*note(ch[0]-12)*np.arange(int(b*.5*SR))/SR)*np.exp(-np.arange(int(b*.5*SR))/SR*6)*.4,t)
            if k%8==0: put(x,piano(note(ch[0]-12),b*4),t,.5)
            t+=b; k+=1
    elif style in('action','grind','epic','tri'):
        bpm={'action':150,'grind':140,'epic':140,'tri':120}[style]; b=60/bpm; k=0; t=0.; prog=PROG['epic' if style!='tri' else 'tri']
        while t<d:
            ch=CH[prog[(k//16)%4]]
            if style=='epic':
                if k%4==0: put(x,taiko(),t,.9)
                if k%8==6: put(x,taiko()*.6,t+b/2)
                if k%16==0: put(x,pad([note(m) for m in ch]+[note(ch[0]-12)],16*b),t,1.4)
            else:
                put(x,kick(),t,.9 if (style!='grind' or k%2==0) else 0)
                if k%2==1: put(x,snare(),t,.8)
                put(x,hat(),t+b/2);
                if style=='action': put(x,hat()*.6,t+b/4); put(x,hat()*.6,t+3*b/4)
                put(x,bass(note(ch[0]-24),b*.9),t,.9);
                if style=='action' and k%2==1: put(x,bass(note(ch[0]-12),b*.4),t+b/2,.6)
                if k%16==0: put(x,pad([note(m) for m in ch],16*b),t,1.0 if style=='tri' else .7)
            t+=b; k+=1
    elif style=='tension':
        t=np.arange(n)/SR; x[:n]+=lp(rng.standard_normal(n),180)*.6+np.sin(2*np.pi*55*t)*.12*(1+np.sin(2*np.pi*.25*t))
        for tt in np.arange(0,d,.5): put(x,np.sin(2*np.pi*1800*np.arange(800)/SR)*np.exp(-np.arange(800)/SR*80)*.12,tt)
    elif style=='pov':
        t=np.arange(n)/SR; x[:n]+=lp(rng.standard_normal(n),120)*.9+np.sin(2*np.pi*41*t)*.25
    x=x[:n]; return x/max(1e-6,np.abs(x).max())*.8 if style not in('silent',) else x

# ---------- v2 energetic instruments ----------
import scipy.signal as ss
def saw(f,n,ph=0.): t=np.arange(n)/SR; return 2*((t*f+ph)%1)-1
def supersaw(fs,d,cut=2400,a=.02,r=.3):
    n=int(d*SR); x=np.zeros(n)
    for f in fs:
        for k,dt in enumerate((-.12,-.07,-.03,0,.03,.07,.12)): x+=saw(f*(1+dt*.01*3),n,hsh_(k+f))
    return lp(x,cut)*env(n,a,r)*.05
def hsh_(k): return (np.sin(k*12.9898)*43758.5)%1
def e808(f0,d,glide=None):
    n=int(d*SR); t=np.arange(n)/SR; f=np.full(n,f0) if glide is None else f0*(glide/f0)**np.clip((t-.08)/.12,0,1)
    ph=np.cumsum(2*np.pi*(f+f0*1.5*np.exp(-t*40))/SR); return np.tanh(2.2*np.sin(ph))*np.exp(-t*1.3)*env(n,.003,.06)*.8
def clap(): n=int(.25*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)*(np.exp(-t*25)+.6*np.exp(-((t-.012)*400)**2)); return ss.lfilter(*ss.butter(2,[900/(SR/2),5000/(SR/2)],'band'),x)*.9
def bell(f,d): t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*6)))*np.exp(-t*3.5)*.35
def keys(f,d): return tone(f,d,(1,.3,.15,.05),1.6)*env(int(d*SR),.01,.2)*.45
IR=None
def verb(x,mix=.25,dec=1.8):
    global IR
    if IR is None: n=int(dec*SR); IR=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*4/dec); IR=lp(IR,5000); IR/=np.abs(IR).sum()**.5*40
    return x*(1-mix)+ss.fftconvolve(x,IR)[:len(x)]*mix*8
MINOR={'Am':[57,60,64],'F':[53,57,60],'Dm':[50,53,57],'E':[52,56,59],'G':[55,59,62],'C':[48,52,55],'Em':[52,55,59],'Bb':[46,50,53],'Gm':[55,58,62],'Cm':[48,51,55],'Ab':[44,48,51],'Eb':[51,55,58],'D':[50,54,57]}
def cue2(style,d):
    n=int(d*SR); x=np.zeros(n+SR*3)
    if style in('trap','drill','hype'):
        bpm={'trap':140,'drill':142,'hype':145}[style]; b=60/bpm; prog={'trap':['Am','F','Dm','E'],'drill':['Cm','Ab','Fm' if False else 'Cm','G'],'hype':['Am','F','C','G']}[style]
        t=0.; k=0  # k counts 8th notes
        while t<d:
            bar=k//8; ch=MINOR[prog[(bar//1)%4]]; pos=k%8
            if style=='drill':
                if pos in(0,) or (pos==3 and bar%2==0) or (pos==6 and bar%2==1): put(x,e808(note(ch[0]-24),b*1.4,glide=note(ch[0]-24)*(1.12 if pos==3 else 1)),t,1.)
                if pos in(2,6): put(x,clap(),t,.8)
                for h in range(3): put(x,hat(),t+h*b/3,.7 if h==0 else .4)
                if pos%2==0: put(x,bell(note(ch[(k//2)%3]+12),b*1.5),t,.4)
            else:
                if pos in(0,3) or (pos==7 and bar%2==1): put(x,e808(note(ch[0]-24),b*2,glide=note(ch[0]-24)*(1.5 if pos==7 else 1)),t,1.)
                if pos==4: put(x,clap(),t,.9); put(x,snare(),t,.4)
                put(x,hat(),t,.6)
                if bar%4==3 and pos>=4:
                    for h in range(4): put(x,hat(),t+h*b/4,.4)
                else: put(x,hat(),t+b/2,.35)
                mel=[2,1,0,1,2,2,1,0]
                if pos%2==0: put(x,bell(note(ch[mel[(k//2)%8]]+12+(12 if style=='hype' else 0)),b*1.6),t,.45)
                if style=='hype' and pos==0: put(x,supersaw([note(m) for m in ch],8*b*.95,1800),t,.8)
            t+=b/2; k+=1
        x=verb(x,.15)
    elif style=='lofi':
        bpm=86; b=60/bpm; prog=['Dm','G','C','Am']; t=0.; k=0
        while t<d:
            ch=MINOR[prog[(k//8)%4]]; sw=b/2*(1.16 if k%2 else .84) if False else 0
            pos=k%8
            if pos in(0,5): put(x,kick()*.7,t)
            if pos in(2,6): put(x,snare()*.5,t)
            put(x,hat(),t+(b*.08 if k%2 else 0),.25)
            if pos==0:
                for j,m in enumerate(ch+[ch[0]+12]): put(x,keys(note(m+12),b*4),t+j*.03,.5)
                put(x,bass(note(ch[0]-12),b*3),t,.7)
            if pos==4: put(x,keys(note(ch[2]+24),b*1.5),t,.35)
            t+=b/2; k+=1
        nn=len(x); x+=lp(rng.standard_normal(nn),3000)*.015; x=lp(x,5200)
    elif style=='edm':
        bpm=128; b=60/bpm; prog=['Am','F','C','G']; t=0.; k=0
        while t<d:
            ch=MINOR[prog[(k//4)%4]]; pos=k%4
            put(x,kick(),t,1.)
            if pos in(1,3): put(x,clap(),t,.7)
            put(x,hat(),t+b/2,.5)
            put(x,bass(note(ch[0]-24),b*.45),t+b/2,.9)
            if pos==0: put(x,supersaw([note(m+12) for m in ch],4*b,3200,.005,.1),t,1.)
            for h in (0,.5): put(x,bell(note(ch[(k+int(h*2))%3]+24),b*.6),t+h*b,.25)
            t+=b; k+=1
        # sidechain pump
        tt=np.arange(len(x))/SR; pump=1-.55*np.exp(-((tt%b))*12); x*=pump
        x=verb(x,.12)
    elif style=='dnb':
        bpm=174; b=60/bpm; prog=['Am','F','C','G']; t=0.; k=0
        while t<d:
            ch=MINOR[prog[(k//8)%4]]; pos=k%8
            if pos in(0,5): put(x,kick(),t,1.)
            if pos in(2,6): put(x,snare(),t,1.); put(x,clap(),t,.5)
            put(x,hat(),t,.5); put(x,hat(),t+b/4,.3)
            if pos==0: put(x,e808(note(ch[0]-24),b*3.5),t,.9); put(x,supersaw([note(m) for m in ch],8*b/2*1.9,2000,.01,.2),t,.6)
            t+=b/2; k+=1
        x=verb(x,.1)
    elif style=='epic':
        bpm=90; b=60/bpm; prog=['Am','F','C','E']; t=0.; k=0
        while t<d:
            ch=MINOR[prog[(k//4)%4]]; pos=k%4
            put(x,taiko(),t,.9 if pos in(0,2) else .5)
            if pos==3: put(x,taiko()*.6,t+b/2); put(x,taiko()*.5,t+3*b/4)
            if pos==0: put(x,supersaw([note(m) for m in ch]+[note(ch[0]-12)],4*b,1600,.1,.3),t,1.2); put(x,e808(note(ch[0]-24),b*3),t,.7)
            for h in range(4): put(x,hat(),t+h*b/4,.2)
            t+=b; k+=1
        x=verb(x,.3,2.5)
    elif style=='tri':
        bpm=120; b=60/bpm; prog=['C','G','Am','F']; t=0.; k=0
        while t<d:
            ch=MINOR[prog[(k//4)%4]]; pos=k%4
            put(x,kick(),t,.9)
            if pos in(1,3): put(x,snare(),t,.8); put(x,clap(),t,.5)
            put(x,hat(),t+b/2,.4)
            if pos==0: put(x,supersaw([note(m+12) for m in ch]+[note(ch[0])],4*b,4000,.01,.4),t,1.1); put(x,bass(note(ch[0]-24),4*b),t,.8)
            put(x,bell(note(ch[pos%3]+24),b),t,.3)
            t+=b; k+=1
        x=verb(x,.25,2.2)
    elif style=='emo':
        x=cue('emo',d)
    else: x=cue(style,d)
    x=x[:n]; return x/max(1e-6,np.abs(x).max())*.8
ST=[]; part=0
def kof(i): return EV[i]['s']['k']
for i,e in enumerate(EV):
    if e.get('card'): part=e['s']['n']
    ST.append(part)
PST=list(ST); ST=[None]*len(EV)
def idx(k,after=0,before=10**9):
    return next((i for i in range(after,min(before,len(EV))) if kof(i)==k),None)
cards={EV[i]['s']['n']:i for i in range(len(EV)) if EV[i].get('card')}
for i in range(len(EV)):
    p=PST[i]; k=kof(i)
    if EV[i].get('card') or k in('title','black'): ST[i]='silent'; continue
    if p==0: ST[i]='pov' if k in('pov','face','impact') else 'trap'
    elif p==1:
        g=idx('gun',cards[1]); bd=idx('board',cards[1])
        ST[i]='tension' if k=='blocks' else 'trap' if i<g else 'dnb' if i<bd else 'drill'
    elif p==2: ST[i]='lofi'
    elif p==3: ST[i]='drill' if k not in('lights',) else 'tension'
    elif p==4:
        cr=idx('cramp',cards[4]); nt=idx('note',cr)
        ST[i]='edm' if (i<cr or i>=nt) and k!='watcher' else ('tension' if k in('cramp','sitalone','watcher') else 'lofi')
    elif p==5: ST[i]='hype'
    elif p==6:
        c=cards[6]; g=idx('gun',c); p1=idx('pov',c); fi=idx('finish',c); bF=idx('board',c); kn=idx('kneel',c); sh=idx('shadow',c); bl=idx('black',c)
        ST[i]=('tension' if k=='blocks' else 'epic') if i<g else 'dnb' if i<p1 else 'pov' if i<fi else 'tension' if i<bF else 'tri' if i<kn else 'emo' if i<sh else 'tension' if i<bl else 'trap'
    if k=='gun': ST[i]='silent'
ST[-1]='trap'
print(sorted(set(ST)))
music=np.zeros(N); i=0
while i<len(EV):
    j=i
    while j+1<len(EV) and ST[j+1]==ST[i]: j+=1
    t0,t1=EV[i]['t0'],EV[j]['end']
    if ST[i]!='silent':
        c=cue2(ST[i],t1-t0+.4); c[:int(.15*SR)]*=np.linspace(0,1,int(.15*SR)); c[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))
        put(music,c,t0,{'trap':.95,'drill':.95,'hype':1.,'edm':1.,'dnb':1.,'epic':1.,'tri':1.,'pov':.8,'tension':.7,'lofi':.8,'emo':.7}.get(ST[i],.8))
    i=j+1
# ---------- SFX ----------
fx=np.zeros(N); amb=np.zeros(N)
S={n:ld(n) for n in ['crowd','run','heartbeat','breath','rainamb','wind','whoosh','bigwhoosh','impact','boom','stamp','revswell','riser','camclick','tick','clang','notify','popin','ding','revwhoosh','subdrop']}
S['braam']=ld('/tmp/claude-0/lp4/hx/_braam_brass.wav')
def gun():
    n=int(1.2*SR); t=np.arange(n)/SR; return np.tanh(4*(rng.standard_normal(n)*np.exp(-t*30)+np.sin(2*np.pi*70*t)*np.exp(-t*8)))*.9
def whistle(d=.7):
    t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(2900+60*np.sin(2*np.pi*28*t))*t)*env(len(t),.02,.1)*.4
def roar(d,lvl=1.):
    n=int(d*SR); x=lp(rng.standard_normal(n),900)-lp(rng.standard_normal(n),200)*.5
    m=1+.3*np.sin(2*np.pi*.7*np.arange(n)/SR); return x/np.abs(x).max()*m*lvl*env(n,.4,.6)
for i,e in enumerate(EV):
    s=e['s']; k=s['k']; t0=e['t0']; d=e['end']-t0
    if e.get('card'): put(fx,S['bigwhoosh'],t0,.8); put(fx,S['impact'],t0+.3,.7)
    elif k=='title': put(fx,S['boom'],t0,1.); put(fx,S['impact'],t0,.8); put(fx,S['revswell'],t0+d-1,.4)
    elif k=='impact': put(fx,S['impact'],t0,1.); put(fx,S['subdrop'],t0,.8)
    elif k=='roster' and s.get('stamp'): put(fx,S['stamp'],t0+(.1 if s.get('fast') else .6),1.); put(fx,S['boom'],t0+(.1 if s.get('fast') else .6),.5)
    elif k=='football':
        put(amb,roar(d,.25),t0)
        if s['m']=='practice': put(fx,whistle(),t0+.3,.8)
        if s['m'] in('forty','run'): put(fx,S['whoosh'],t0+.2,.6); put(amb,loop(S['run'],d),t0,.35)
        if s['m']=='hit': put(fx,S['impact'],t0+.45*d,1.); put(fx,S['boom'],t0+.45*d,.8); put(fx,S['whoosh'],t0+.35*d,.6)
    elif k=='coach' and s['m']=='call': put(fx,whistle(1.),t0+.2,.6)
    elif k=='walk': put(amb,loop(S['wind'],d),t0,.25)
    elif k=='lone': put(amb,loop(S['run'],d),t0,.3); put(amb,loop(S['wind'],d),t0,.15)
    elif k in('stadium','lineup','warm','strides','crowd','hale','intro'): put(amb,roar(d,.5 if k!='crowd' else 1.),t0); put(amb,loop(S['crowd'],d,.3),t0,.4 if k!='crowd' else .9)
    elif k=='blocks': put(amb,roar(d,.2),t0); put(amb,loop(S['heartbeat'],d),t0,.5)
    elif k=='gun': put(fx,gun(),t0+(.25*d),1.); put(fx,S['impact'],t0+.25*d,.7); put(amb,roar(d+2,1.),t0+.3*d)
    elif k.startswith('race_'):
        put(amb,roar(d,.85),t0); put(amb,loop(S['crowd'],d,.3),t0,.6); put(amb,loop(S['run'],d),t0,.55); put(amb,loop(S['wind'],d),t0,.35)
        if s.get('fast'): put(fx,S['bigwhoosh'],t0,.8); put(fx,S['whoosh'],t0+d*.5,.6)
        else: put(fx,S['whoosh'],t0,.5)
    elif k=='pov':
        put(amb,loop(S['heartbeat'],d),t0,.9); put(amb,loop(S['breath'],d),t0,.7); put(amb,lp(roar(d,.6),300),t0)
        if s.get('enter'): put(fx,S['revwhoosh'],t0,.9); put(fx,S['subdrop'],t0+.4,.7)
        if s.get('max'): put(fx,S['revswell'],t0,.8); put(fx,S['braam'],t0+.2,.7)
    elif k=='face' and s.get('fx')=='red': put(amb,loop(S['heartbeat'],d),t0,.8); put(fx,S['revwhoosh'],t0,.5)
    elif k=='face' and s['ex'] in('shock',): put(fx,S['stamp'],t0,.6); put(fx,S['whoosh'],t0,.5)
    elif k=='finish':
        put(amb,loop(S['heartbeat'],d*.55),t0,.8); put(fx,S['bigwhoosh'],t0+.5*d,1.); put(fx,S['camclick'],t0+.56*d,1.); put(fx,S['boom'],t0+.56*d,.6)
    elif k=='photo': put(amb,loop(S['tick'],d),t0,.5); put(amb,roar(d,.2),t0)
    elif k=='board':
        put(fx,S['ding'],t0,.7)
        if s['race']=='F': put(fx,S['boom'],t0,.9); put(amb,roar(d+3,1.2),t0); put(amb,loop(S['crowd'],d+3,.3),t0,1.)
    elif k=='kneel': put(amb,roar(d,.4),t0); put(amb,loop(S['crowd'],d,.3),t0,.3)
    elif k=='shadow': put(amb,roar(d,.15),t0)
    elif k in('wo','montage','weeks'):
        put(fx,S['whoosh'],t0,.7)
        if k=='montage':
            for tt in np.arange(0,d,.55): put(fx,S['impact'],t0+tt,.5); put(fx,S['whoosh'],t0+tt,.4)
        if k=='wo' and s['m']=='lift':
            for tt in np.arange(1,d,2.): put(fx,S['clang'][:SR],t0+tt,.4)
        if k=='wo' and s['m'] in('blocks','fly','se','sled'): put(amb,loop(S['run'],d),t0,.35)
    elif k=='night':
        if s.get('rain'): put(amb,loop(S['rainamb'],d),t0,.6)
        put(amb,loop(S['run'],d),t0,.3)
    elif k=='meet': put(amb,roar(d,.4),t0); put(fx,S['camclick'],t0+.4*d,1.); put(fx,S['stamp'],t0+.45*d,.8)
    elif k=='gossip':
        for q in range(3): put(fx,S['notify'],t0+.4+q*1.1,.6)
    elif k in('phases','times','plan','react','hundred','intro'):
        put(fx,S['popin'],t0+.2,.6)
        if k=='intro':
            for q in range(4): put(fx,S['popin'],t0+.6+q*1.1,.6)
    elif k=='versus': put(fx,S['braam'],t0,.8); put(fx,S['impact'],t0+.3,.8)
    elif k=='room': put(amb,loop(S['wind'],d),t0,.08)
    elif k=='callroom': put(amb,loop(S['heartbeat'],d),t0,.5)
    elif k=='walkout': put(amb,roar(d,.6),t0)
    elif k=='void': put(fx,S['bigwhoosh'],t0,.9); put(fx,S['impact'],t0+.05,.6); put(amb,loop(S['run'],d),t0,.5)
    elif k=='mock': put(amb,roar(d,.3),t0); put(fx,S['popin'],t0+.1,.6)
    elif k=='phone': put(fx,S['notify'],t0+.2,.6); put(fx,S['notify'],t0+1.4,.4)
    elif k=='dq': put(fx,gun(),t0+.25*d,.9); put(fx,gun(),t0+.3*d,.7); put(fx,whistle(1.),t0+.4*d,.7); put(fx,S['stamp'],t0+.3*d,.8)
    elif k=='note': put(fx,S['stamp'] if s['m']=='cross' else S['popin'],t0+(.8 if s['m']=='cross' else .2),.6)
    elif k=='walkup': put(amb,loop(S['wind'],d),t0,.25); put(amb,loop(S['run'],d)*0,t0)
    elif k=='flash': put(fx,whistle(),t0+.2,.6); put(fx,S['stamp'],t0+1.2,1.); put(fx,S['boom'],t0+1.2,.5)
    elif k=='versus1': put(fx,S['braam'],t0,.7); put(fx,S['impact'],t0+.3,.8)
    elif k=='cramp': put(amb,loop(S['run'],d*.45),t0,.4); put(fx,S['impact'],t0+.45*d,1.); put(fx,S['subdrop'],t0+.45*d,.7); put(amb,loop(S['heartbeat'],d*.55),t0+.45*d,.7)
    elif k in('sitalone','watcher'): put(amb,loop(S['wind'],d),t0,.3)
    elif k=='countdown':
        for q in range(7): put(fx,S['tick'][:int(.3*SR)],t0+q*d/7.5,.8)
    elif k=='ignore': put(amb,roar(d,.25),t0)
    elif k=='dlg' and s.get('punch'): put(fx,S['impact'],t0,.5); put(fx,S['whoosh'],t0,.4)
nar,_=sf.read('narr.wav',dtype='float32'); chs,_=sf.read('chars.wav',dtype='float32')
nar=nar.mean(1) if nar.ndim>1 else nar; chs=chs.mean(1) if chs.ndim>1 else chs
v=np.zeros(N); v[:len(nar)]+=nar[:N]; v[:len(chs)]+=chs[:N]
# ducking envelope from voice
e=np.abs(v); e=lp(e,6); e=e/max(1e-6,e.max()); duck=1-.6*np.clip(e*5,0,1)
mix=v*1.0+music*.33*duck+amb*.22*(1-.45*np.clip(e*5,0,1))+fx*.45
mix=mix/np.abs(mix).max()*.9
sf.write('mix_raw.wav',np.stack([mix,mix],1).astype(np.float32),SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11,alimiter=limit=0.95','-ar','48000','mix.wav'],check=True)
import os; os.remove('mix_raw.wav'); print('ok',DUR)
