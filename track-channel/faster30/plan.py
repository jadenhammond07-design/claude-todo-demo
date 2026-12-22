# plan.py (races): tl.json -> shots.json + frames.json. Two-runner shots render pass A (far lane, full scene) as f+200000
# and pass B (near lane, magenta key) as f+100000; ov.py composites them.
import json, math, sys
sys.path.insert(0,'.'); import racekit as R, jumpkit
FPS=30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(math.ceil(DUR*FPS))
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
BX=.62
shots=[]; frames=[]
BE={b['id']:b for b in TL['beats']}
def base(f,cam,look,fov=36):
    return {'f':f,'cam':[round(x,4) for x in cam],'look':[round(x,4) for x in look],'fov':fov,'follow':0,'size':[1280,720],'pr':1,'nobk':1,'blocks':0,'look2':'or','tlook':'r'}
def runpose(tau):
    if tau>3.0: tau=3.0+((tau-3.0)%(5/2.2))
    ph=tau*2.2+.05; return {'run':round(tau,5),'style':'n','d0':1.3,'q':54}, f"rn{int(round(ph*54))%54:03d}"
def sprint_pose(t):  # t = seconds since gun
    if t<0: return {'hold':SETP},'set'
    if t<1.0: g=round(round(t*90)/90,4); return {'drive':g},f"d{g:.4f}"
    return runpose(1.3+(t-1.0))
def add_two(f,cam,look,fov,h,pa,ka,pb,kb,props=None):
    ev,D,A,B=R.H[h]
    for off,p,k,who,bx in ((200000,pa,ka,A,BX),(100000,pb,kb,B,-BX)):
        st=base(f+off,cam,look,fov); st['pose']=p; st['_k']=k; st['bx']=bx; st['kit']=R.K[who[0]]; st['bulk']=R.K[who[0]].get('bulk',1)
        if off==100000: st['keybg']='#ff00ff'
        if props: st['props']=props(bx)
        frames.append(st)
def shot(beat,a,z,mode,ex,gfx=None,ov=None):
    b=BE[beat]; f0=int(round(a*FPS)); f1=int(round(z*FPS))
    s={'beat':beat,'part':b['part'],'t0':round(a,3),'t1':round(z,3),'f0':f0,'f1':f1,'mode':mode,'bt0':b['t0'],'sent':b['sent'],'ov':ov or [],'ex':ex}
    if gfx: s['gfx']=gfx
    shots.append(s); return f0,f1
def gfx(beat,name,a=None,z=None,**ex):
    b=BE[beat]; shot(beat,b['t0'] if a is None else a,b['t1'] if z is None else z,'gfx',dict(ex,heat=ex.get('heat')),gfx=name)
def jog(beat,h,a=None,z=None,ov=None):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ev=R.H[h][0]; f0,f1=shot(beat,a,z,'two',{'two':1,'heat':h,'hud':'names'},ov=ov)
    for k in range(f1-f0):
        tl=k/FPS*.35; zz=30+9.5*tl; p,key=runpose(1.3+tl)
        pa=dict(p,zo=round(zz,4)); pb=dict(p,zo=round(zz-.45,4))
        if ev=='110H': pa['hb']=pb['hb']=0
        cam=[-4.4,1.15,zz+1.9]; look=[0,1.0,zz+.1]
        add_two(f0+k,cam,look,34,h,pa,key,pb,key)
def race(h,beat,nxt):
    ev,D,A,B=R.H[h]; b=BE[beat]; t0=b['t0']; gun=.9
    Tslow=max(A[2],B[2]); Tw=min(A[2],B[2])
    live=max(Tslow+1.9,(b['t1']-t0)-4.3)
    rep_a,rep_b=Tw-.8,Tw+.5; rep_len=(rep_b-rep_a)/.3
    end=t0+gun+live+rep_len
    hurd=(lambda bx:{'hurd':{'x':bx}}) if ev=='110H' else None
    # live part
    f0,f1=shot(beat,t0,t0+gun+live,'two',{'two':1,'heat':h,'hud':'race','gun':t0+gun})
    for k in range(f1-f0):
        t=k/FPS-gun
        za=R.z(A[2],D,ev,t); zb=R.z(B[2],D,ev,t)
        pa,ka=sprint_pose(t); pb,kb=sprint_pose(t)
        pa=dict(pa,zo=round(za,4)); pb=dict(pb,zo=round(zb,4))
        if ev=='110H': pa['hb']=R.hb(za); pb['hb']=R.hb(zb)
        if t<1.6:
            cam=[-3.0,1.05,5.2]; look=[0,.75,.6]; fov=38
        else:
            zl,zt=max(za,zb),min(za,zb); g=min(zl-zt,12); zc=(zl+zt)/2; d=4.8
            cam=[-d,1.25,zc-.5]; look=[0,.95,zc+.2]; fov=round(min(72,36+3.0*g),2)
        if ev=='200' and t>=1.6 and (za+zb)/2>100: pa['zo']=round(pa['zo']-100,4); pb['zo']=round(pb['zo']-100,4); cam[2]-=100; look[2]-=100
        add_two(f0+k,cam,look,fov,h,pa,ka,pb,kb,hurd)
    # slow-motion replay at the finish
    f0,f1=shot(nxt,t0+gun+live,end,'two',{'two':1,'heat':h,'hud':'replay'})
    for k in range(f1-f0):
        t=rep_a+k/FPS*.3
        za=R.z(A[2],D,ev,t); zb=R.z(B[2],D,ev,t)
        pa,ka=sprint_pose(t); pb,kb=sprint_pose(t)
        pa=dict(pa,zo=round(za,4)); pb=dict(pb,zo=round(zb,4))
        if ev=='110H': pa['hb']=R.hb(za); pb['hb']=R.hb(zb)
        W_=100 if ev=='200' else 0; pa['zo']=round(pa['zo']-W_,4); pb['zo']=round(pb['zo']-W_,4)
        add_two(f0+k,[-4.2,1.0,D-W_+.4],[0,1.0,D-W_],34,h,pa,ka,pb,kb,hurd)
    return end
def ljpose(t,dist):
    p,by=jumpkit.lj(t); p=json.loads(json.dumps(p)); zr=p['raw']['z']
    if zr>0: p['raw']['z']=round(zr*dist/6.4,4)
    return p,by,f"l{t:.4f}{dist}"
def lj_single(h,beat,who,a,z):
    ev,D,A,B=R.H[h]; W=A if who=='A' else B
    f0,f1=shot(beat,a,z,'one',{'heat':h,'hud':'lj1','who':who,'ljt':a})
    for k in range(f1-f0):
        t=k/FPS-1.6
        if t<0:
            zz=-2.3+9.5*t; p,key=runpose(3.0+t); p=dict(p,zo=round(zz,4)); by=0
        else:
            tj=round(round(min(2.0,t*.7)*120)/120,4); p,by,key=ljpose(tj,W[2]); zz=p['raw']['z']
        st=base(f0+k,[-6.0,1.15,zz*.9],[0,.9,zz*.9+.2],38); st.update(pose=p,byaw=by,_k=key,kit=R.K[W[0]],props={'lj':{'z':0}})
        frames.append(st)
def lj_both(h,beat,a,z):
    ev,D,A,B=R.H[h]
    f0,f1=shot(beat,a,z,'two',{'two':1,'heat':h,'hud':'lj2'})
    for k in range(f1-f0):
        tj=round(round(min(2.0,.15+k/FPS*.5)*120)/120,4)
        pa,bya,ka=ljpose(tj,A[2]); pb,byb,kb=ljpose(tj,B[2])
        cam=[-5.2,2.6,4.2]; look=[0,.5,4.4]
        for off,p,by,key,who,bx in ((200000,pa,bya,ka,A,1.6),(100000,pb,byb,kb,B,-1.6)):
            st=base(f0+k+off,cam,look,40); st.update(pose=p,byaw=by,_k=key,bx=bx,kit=R.K[who[0]],bulk=R.K[who[0]].get('bulk',1),props={'lj':{'z':0,'x':bx}})
            if off==100000: st['keybg']='#ff00ff'
            frames.append(st)
# ---------- timeline ----------
VIEWS={'side':([-3.8,1.0,0],[0,.9,0],36),'low':([-2.3,.38,.15],[0,.3,0],34),'hip':([-3.0,.85,.1],[0,.78,0],34),'q':([-4.4,1.15,1.9],[0,1.0,.1],34)}
GIRL={}
def sm(beat,view='side',tags=(),slow=.25,tl='r',l2='or',a=None,z=None,L='1'):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ov=[('tag',t[0],t[1].replace('L',L),t[2],t[3],t[4])+tuple(t[5:]) for t in tags]
    f0,f1=shot(beat,a,z,'one',{'hud':None},ov=ov)
    c0,l0,fv=VIEWS[view]
    for i in range(f1-f0):
        tt=i/FPS*slow; zz=20+9.5*tt; p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4))
        st=base(f0+i,[c0[0],c0[1],zz+c0[2]],[l0[0],l0[1],zz+l0[2]],fv); st.update(pose=p,_k=key,tlook=tl,look2=l2,kit=GIRL,bulk=1); frames.append(st)
C=lambda beat,**ex: gfx(beat,'card',**ex)
def start(beat,slow=.35,gun=.8,T=11.9,a=None,z=None,tags=()):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ov=[('tag',)+tuple(t) for t in tags]
    f0,f1=shot(beat,a,z,'one',{'hud':None},ov=ov)
    for i in range(f1-f0):
        t=i/FPS*slow-gun; zz=R.z(T,100,'100',t) if t>0 else 0
        p,key=sprint_pose(t); p=dict(p,zo=round(zz,4))
        k=min(1,max(0,(zz-.5)/3)); cz=max(1.6,zz+.3); lz=max(.9,zz+.2)
        cam=[-3.0-.6*k,.95+.05*k,cz]; look=[0,.55+.25*k,lz]; fv=40-2*k
        st=base(f0+i,cam,look,fv); st.update(pose=p,_k=key,blocks=1,kit=GIRL,bulk=1); frames.append(st)
HAM='hip1+kn1'
sm('hook','q',slow=.3)
C('stakes',t='GET FASTER IN 30 DAYS',items=[(1,'WEEK BY WEEK','o'),(1,'WHAT TO DO','g'),(1,'WHAT TO SKIP','r')])
C('tease',t='WEEK 4',items=[(0,'THE THING MOST PEOPLE SKIP','r')])
gfx('title','title')
C('ru1',t='RULE #1',items=[(0,'SPEED GROWS WHEN FRESH','g'),(1,'TIRED SPRINTS = SLOW BODY','r'),(2,'2-4 MIN REST','o')])
C('ru2',t='RULE #2',items=[(0,'QUALITY > QUANTITY','g'),(0,'5 GREAT > 20 SLOPPY','o')])
C('ru3',t='RULE #3: SLEEP',big='8-10',items=[(1,'YOU GET FASTER WHILE YOU SLEEP','g')])
C('ru4',t='RULE #4: TEST DAY 1',items=[(1,'30m FROM STANDING','o'),(1,'FLYING 30m','o'),(2,'WRITE IT DOWN','g')])
C('w1a',t='WEEK 1',big='FORM',items=[(1,'FIXING IT = FREE TIME','g')])
C('w1b',t='WARM UP',items=[(0,'LEG SWINGS • SKIPS','w'),(0,'HIGH KNEES • BUTT KICKS','w'),(1,'10 MIN • NEVER SPRINT COLD','o')])
sm('w1c','side',slow=.15,tags=[(1,'hip1','TALL HIPS',300,-140),(1,'toe1','TOES UP',300,-20),(1,'an1','LAND UNDER YOU',-330,-80)])
sm('w1d','side',slow=.15,tags=[(0,'el1','ELBOWS ~90°',300,-140),(0,'wr1','HIP → CHIN',300,-40),(2,'wr-1','FAST ARMS = FAST LEGS',-330,-140,(57,255,20))])
C('w1e',t='WEEK 1 SPRINTS',items=[(0,'6 x 40m @ 80%','o'),(1,'SMOOTH + RELAXED','g'),(2,'TIGHT FACE = WRONG','r')])
C('w2a',t='WEEK 2',big='STARTS',items=[(1,'FIRST 10m DECIDE RACES','o')])
start('w2b',slow=.3,gun=.4)
C('w2c',t='HILLS + SLEDS',items=[(0,'10-20m • STEEP','o'),(1,'PUSH THE GROUND BACK','g')])
start('w2d',slow=.2,gun=0,tags=[(0,'an1','PUSH, DON\'T REACH',-330,-120),(1,'head','RISE OVER ~20m',260,-100)])
C('w2e',t='STRENGTH 2x',items=[(1,'SQUATS','w'),(1,'HIP THRUSTS','w'),(1,'NORDIC CURLS','w'),(2,'PERFECT FORM','g')])
sm('w3a','q',slow=.35)
C('w3b',t='FLYING SPRINTS',items=[(1,'BUILD 20m','w'),(1,'ALL OUT 20-30m','o'),(2,'WALK BACK • FULL REST','g')])
sm('w3c','side',slow=.1,tags=[(0,'head','TALL + BOUNCY',260,-80),(1,'an1','HIT UNDER THE HIPS',300,-120)])
C('w3d',t='PLYOS 2x',items=[(0,'POGO HOPS • BOUNDS • BOX JUMPS','w'),(1,'LOW REPS, HIGH QUALITY','g')])
C('w3e',t='EASY DAYS',items=[(0,'LIGHT JOG • STRETCH • MOBILITY','w'),(1,'RECOVERY = SPEED','g')])
C('w4a',t='WEEK 4',big='THE SECRET',items=[(0,'MOST PEOPLE SKIP IT','r')])
C('w4b',t='THE TAPER',items=[(0,'VOLUME ÷ 2','o'),(1,'SAME SPEED','g')])
C('w4c',t='WHY IT WORKS',items=[(0,'TIRED HIDES SPEED','r'),(1,'FATIGUE GOES • FITNESS STAYS','g'),(2,'FASTEST YOU\'VE EVER BEEN','o')])
C('w4d',t='GRIND BEFORE A BIG MEET?',items=[(0,'= HEAVY LEGS','r'),(2,'COME IN FRESH','g')])
C('w4e',t='DAY 30',items=[(0,'RETEST','o'),(1,'SAME 30m • SAME FLYING 30','w'),(2,'COMPARE','g')])
C('fr1',t='FOOD',items=[(1,'PROTEIN EVERY MEAL','g'),(2,'CARBS ON HARD DAYS','o')])
C('fr2',t='WATER',items=[(0,'ALL DAY, NOT JUST PRACTICE','o'),(1,'DEHYDRATED = SLOWER','r')])
C('fr3',t='PHONE DOWN',items=[(0,'SCREENS LATE = WORSE SLEEP','r'),(1,'SLEEP = #1 LEGAL BOOST','g')])
C('fr4',t='RACE DAY FOOD',items=[(0,'MEAL 3-4 HRS BEFORE','o'),(2,'BANANA 1 HR BEFORE','g'),(3,'NOTHING NEW','r')])
C('fr5',t='AFTER HARD WORKOUTS',items=[(0,'EAT WITHIN ~1 HOUR','o'),(1,'CHOCOLATE MILK','g')])
C('sw1',t='ONE FULL WEEK',items=[])
C('sw2',t='MONDAY',items=[(0,'ACCELERATION','o'),(0,'6 x 20m • 2 MIN REST','w'),(1,'+ STRENGTH','g')])
C('sw3',t='TUESDAY',items=[(0,'EASY','g'),(1,'NO HARD RUNNING','r')])
C('sw4',t='WEDNESDAY',items=[(0,'TOP SPEED','o'),(0,'4 FLYING 30s','w'),(1,'+ PLYOS','g')])
C('sw5',t='THU • FRI • WEEKEND',items=[(0,'EASY','g'),(1,'STRENGTH + BUILD UPS','o'),(2,'REST','g')])
C('mi1',t='#1 MISTAKE',big='MEDIUM',items=[(1,'EVERY RUN "KIND OF HARD"','r')])
C('mi2',t='DO THIS',items=[(1,'FAST = TRULY FAST','o'),(2,'EASY = TRULY EASY','g')])
sm('mi3','q',slow=.35)
gfx('cta','ctar')
shots.sort(key=lambda s:s['f0'])
# trim overlaps: a later-starting shot wins
for i in range(len(shots)-1):
    if shots[i]['f1']>shots[i+1]['f0']: shots[i]['f1']=shots[i+1]['f0']; shots[i]['t1']=round(shots[i]['f1']/FPS,3)
keep=set()
for s in shots:
    if s['mode']!='gfx':
        for f in range(s['f0'],s['f1']): keep.add(f)
frames=[st for st in frames if (st['f']%100000) in keep]
frames.sort(key=lambda s:(s['_k'],s['f']))
json.dump(shots,open('shots.json','w')); json.dump(frames,open('frames.json','w'))
g=sum(s['f1']-s['f0'] for s in shots if s['mode']=='gfx')
print('dur',DUR,'frames',N,'3D renders',len(frames),'gfx',g,'poses',len(set(s['_k'] for s in frames)))
