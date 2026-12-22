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
def sm(beat,view='side',tags=(),slow=.25,tl='r',l2='or',a=None,z=None,L='1'):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ov=[('tag',t[0],t[1].replace('L',L),t[2],t[3],t[4])+tuple(t[5:]) for t in tags]
    f0,f1=shot(beat,a,z,'one',{'hud':None},ov=ov)
    c0,l0,fv=VIEWS[view]
    for i in range(f1-f0):
        tt=i/FPS*slow; zz=20+9.5*tt; p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4))
        st=base(f0+i,[c0[0],c0[1],zz+c0[2]],[l0[0],l0[1],zz+l0[2]],fv); st.update(pose=p,_k=key,tlook=tl,look2=l2); frames.append(st)
C=lambda beat,**ex: gfx(beat,'card',**ex)
ACH='heelL+anL'; HAM='hipL+knL'; SOL='knL+anL'; GL='hipL'; HF='hipL'
sm('hook','side',slow=.2)
C('stakes',t='THE HIDDEN SPEED PARTS',items=[(1,'MUSCLES','w'),(1,'TENDONS','o'),(1,'MOST PEOPLE NEVER TRAIN','g')])
C('tease',t='#1 FOR SPEED',items=[(0,"ISN'T A MUSCLE",'r')])
gfx('title','title')
sm('gf1','side',slow=.15,tags=[(2,'anL','HIT THE GROUND HARDER',260,140)])
C('gf2',t='AT TOP SPEED',big='4-5x',items=[(0,'BODY WEIGHT INTO THE GROUND','o'),(1,'IN UNDER 0.1 SEC','g')])
C('gf3',t='THE WHOLE GAME',items=[(0,'BIG FORCE','o'),(0,'TINY TIME','g')])
sm('gf4','low',slow=.12)
sm('ach1','low',slow=.12,tags=[(0,ACH,'ACHILLES',300,-160)])
sm('ach2','low',slow=.1,tags=[(1,ACH,'STRETCH = STORE ENERGY',280,-170,(57,255,20))])
C('ach3',t='THE SPRING',items=[(0,'SNAPS BACK','o'),(0,'= FREE SPEED','g')])
C('ach4',t='ACHILLES',items=[(0,'MANY TIMES BODY WEIGHT','o'),(1,'STIFF = NEW SPRING','g'),(2,'WEAK = OLD RUBBER BAND','r')])
C('ach5',t='TRAIN IT: POGO HOPS',items=[(1,'ON YOUR TOES','w'),(1,'KNEES ALMOST STRAIGHT','w'),(3,'3 x 20','g')])
sm('ank1','low',slow=.1,tags=[(1,'anL','ANKLE LOCKED',300,-150)])
C('ank2',t='SOFT ANKLE',items=[(0,'HEEL SINKS','r'),(1,'= FLAT TIRE','r')])
sm('ank3','low',slow=.1,tags=[(0,'toeL','BALL OF THE FOOT',280,-120)])
C('ank4',t='TRAIN IT',items=[(0,'ANKLING','w'),(0,'LINE HOPS','w'),(0,'JUMP ROPE','w'),(1,'TOES UP BEFORE YOU LAND','g')])
sm('calf1','low',slow=.12,tags=[(1,SOL,'SOLEUS (HIDDEN)',320,-120)])
C('calf2',t='THE SOLEUS',items=[(0,'HARDEST WORKING IN THE LEG','o'),(1,'HOLDS THE ANKLE STEADY','g')])
C('calf3',t='THE TRICK',items=[(0,'WORKS HARDEST: KNEE BENT','o'),(1,'STRAIGHT-LEG RAISES MISS IT','r')])
C('calf4',t='TRAIN IT',items=[(0,'BENT-KNEE CALF RAISES','g'),(2,'SLOW + HEAVY','w'),(3,'3 x 15','g')])
sm('hf1','side',slow=.15,tags=[(0,HF,'HIP FLEXORS',-320,-160),(1,HF,'PSOAS',-300,40)])
sm('hf2','side',slow=.15,tags=[(0,'knL','KNEE FORWARD + UP',300,-140,(57,255,20))])
C('hf3',t='WEAK HIP FLEXORS',items=[(0,'LEG SWINGS BEHIND YOU','r'),(1,'"BACK SIDE MECHANICS"','r')])
C('hf4',t='TRAIN IT',items=[(0,'A-SKIPS','w'),(0,'BAND MARCHES','w'),(0,'HANGING KNEE RAISES','w'),(1,'HOLD 1 SEC AT THE TOP','g')])
sm('ham1','side',slow=.15,tags=[(0,HAM,'HAMSTRINGS',-330,-80),(1,HAM,'#1 INJURY',-330,60,(255,60,60))])
sm('ham2','side',slow=.1,tags=[(1,HAM,'CATCH THE LEG',-330,-80)])
C('ham3',t='HAMSTRINGS',items=[(0,'STRONG = SWING HARDER','g'),(1,'WEAK = POP','r')])
C('ham4',t='TRAIN IT: NORDIC CURLS',items=[(1,'LOWER AS SLOW AS YOU CAN','w'),(2,'~HALF THE INJURIES','g')])
sm('gl1','side',slow=.15,tags=[(0,GL,'GLUTES',-320,-120),(1,GL,'THE MAIN ENGINE',-320,40)])
C('gl2',t='GLUTES ASLEEP?',items=[(0,'LESS GROUND FORCE','o'),(1,'HAMSTRINGS + BACK OVERWORK','r')])
C('gl3',t='TRAIN IT',items=[(0,'HIP THRUSTS','w'),(0,'SINGLE-LEG BRIDGES','w'),(0,'BOUNDING','w'),(1,'SQUEEZE AT THE TOP','g')])
sm('ft1','low',slow=.1,tags=[(0,'heelL+toeL','20+ MUSCLES',280,-150),(1,'heelL+toeL','THE ARCH = A SPRING',280,40,(57,255,20))])
sm('ft2','low',slow=.08,tags=[(0,'toeL','BIG TOE PUSH-OFF',300,-140)])
C('ft3',t='TRAIN IT',items=[(0,'BAREFOOT GRASS STRIDES','w'),(0,'TOE CURLS','w'),(0,'BIG-TOE CALF RAISES','w')])
C('one1',t='#1 FOR SPEED',big='THE CHAIN',items=[])
sm('one2','side',slow=.12,tags=[(0.3,GL,'GLUTES PUSH',-330,-200),(1.4,HAM,'HAMSTRINGS CATCH',-330,-40),(2.5,'knL','HIP FLEXORS PULL',300,-200),(3.6,SOL,'CALVES HOLD',300,-40),(4.7,ACH,'ACHILLES SPRINGS',300,110),(5.8,'toeL','FOOT FINISHES',-330,140)])
sm('one3','q',slow=.3)
C('one4',t='YOUR WEEKLY PLAN',items=[(1,'2 DAYS SPRINGS: POGOS, ANKLING, ROPE','o'),(2,'2 DAYS STRENGTH: NORDICS, HIP THRUSTS, CALVES','g'),(3,'SPRINT FAST, FULL REST','w')])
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
