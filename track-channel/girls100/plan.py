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
GIRL={'b':0x1b1b2e,'a':0xff4fa3,'skin':0x8d5a3b,'hair':0x15100c,'hs':[1.05,1.02,1.12],'pony':-1}
def sm(beat,view='side',tags=(),slow=.25,tl='r',l2='or',a=None,z=None,L='1'):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ov=[('tag',t[0],t[1].replace('L',L),t[2],t[3],t[4])+tuple(t[5:]) for t in tags]
    f0,f1=shot(beat,a,z,'one',{'hud':None},ov=ov)
    c0,l0,fv=VIEWS[view]
    for i in range(f1-f0):
        tt=i/FPS*slow; zz=20+9.5*tt; p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4))
        st=base(f0+i,[c0[0],c0[1],zz+c0[2]],[l0[0],l0[1],zz+l0[2]],fv); st.update(pose=p,_k=key,tlook=tl,look2=l2,kit=GIRL,bulk=.93); frames.append(st)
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
        st=base(f0+i,cam,look,fv); st.update(pose=p,_k=key,blocks=1,kit=GIRL,bulk=.93); frames.append(st)
HAM='hip1+kn1'
sm('hook','side',slow=.2)
C('stakes',t='GIRLS SUB 12 • 100m',items=[(1,'THE MATH','w'),(1,'THE START + DRIVE','o'),(1,'TOP SPEED + FINISH','g'),(1,'TRAINING + MISTAKES','w')])
C('tease',t='#1 THING',items=[(0,'SUB 12 vs STUCK AT 12.2','o')])
gfx('title','title')
C('m1',t='TO BREAK 12.00',big='8.3 m/s',items=[(1,'18+ MPH THE WHOLE RACE','o')])
C('m2',t='12.3 → 11.9',big='0.4 s',items=[(1,'≈ 3.5 METERS','g')])
C('m3',t='HAND TIMES',items=[(0,'PHONE 11.9','w'),(1,'RUN ~0.2 FAST','r'),(2,'REALLY ≈ 12.1','o')])
C('m4',t='SUB 12 SPLITS',items=[(1,'30m ≈ 4.6','o'),(2,'60m ≈ 7.6','o'),(3,'HOLD IT TO 100','g')])
C('m5',t='WIND',items=[(0,'OVER +2.0 = NOT LEGAL','r'),(1,'CHASE LEGAL TIMES','g')])
start('s1',slow=.25,gun=1.5)
start('s2',slow=.0001,gun=1.0,tags=[(0,'kn1','FRONT KNEE ~90°',300,-120),(0,'kn-1','BACK KNEE ~120-130°',-320,-140),(0,'hip1','HIPS ABOVE SHOULDERS',260,-260)])
start('s3',slow=.3,gun=.6,tags=[(0,'wr1','PUNCH THE ARMS',300,-160)])
start('s4',slow=.2,gun=.4)
start('s5',slow=.15,gun=.3,tags=[(0,'toe1','SHORT, QUICK, LOW',300,-120)])
start('d1',slow=.35,gun=.3)
start('d2',slow=.25,gun=.1,tags=[(0,'head','RISE SLOWLY',260,-100)])
start('d3',slow=.2,gun=0,a=None,tags=[(1,'an1','PUSH BEHIND YOU',-330,-120)])
C('d4',t='STEP LENGTH',items=[(0,'SHORT → LONGER → LONGER','o'),(1,"DON'T REACH EARLY",'r')])
C('d5',t='DRILLS',items=[(0,'HILL SPRINTS','w'),(0,'SLED PUSHES','w'),(0,'FALLING STARTS','w'),(1,'10-20m • FULL REST • 2x/WEEK','g')])
sm('t1','side',slow=.25)
sm('t2','side',slow=.15,tags=[(0,'hip1','HIPS HIGH',300,-140),(0,'head','CHEST UP',260,-60)])
sm('t3','side',slow=.1,tags=[(2,'an1','HIT HARD UNDER THE HIPS',300,-120)])
sm('t4','low',slow=.1,tags=[(0,'toe1','TOES UP',300,-130,(57,255,20))])
sm('t5','side',slow=.15,tags=[(0,'el1','ELBOWS ~90°',300,-140),(1,'wr1','HIP → CHIN',300,-40)])
C('t6',t='FLYING SPRINTS',items=[(1,'BUILD 20m','w'),(1,'SPRINT 20-30m','o'),(2,'4-6 REPS • FULL REST','g')])
sm('f1','q',slow=.35)
sm('f2','side',slow=.15,tags=[(1,'head','LOOSE JAW',260,-80),(1,'wr1','LOOSE HANDS',300,40)])
C('f3',t='THE FINISH',items=[(0,"DON'T TRY HARDER",'r'),(1,'SAME FORM • SAME RHYTHM','g')])
C('f4',t='THE LEAN',items=[(0,'LAST STEP ONLY','o'),(1,"DIP THE CHEST, NOT THE HEAD",'g'),(2,'TOO EARLY = STUMBLE','r')])
C('g1',t='STRENGTH FOR GIRLS',items=[(0,'BUILDS SPEED + POWER','g'),(1,'WON\'T MAKE YOU BULKY','o')])
sm('g2','side',slow=.12,tags=[(0,'kn1','PROTECT YOUR KNEES',300,-120,(255,60,60)),(1,HAM,'HAMSTRINGS + GLUTES',-330,-100,(57,255,20))])
C('g3',t='2x A WEEK',items=[(0,'SQUATS','w'),(0,'HIP THRUSTS','w'),(0,'SINGLE-LEG RDLs','w'),(0,'NORDIC CURLS','w'),(1,'3 SETS • PERFECT FORM','g')])
C('g4',t='JUMPS',items=[(0,'BOX JUMPS • BOUNDS • POGOS','w'),(1,'LAND SOFT','o'),(1,"KNEES DON'T CAVE IN",'r')])
C('g5',t='YOUR WEEK',items=[(1,'STARTS + ACCELERATION','o'),(2,'TOP SPEED','o'),(3,'STRENGTH + JUMPS','w'),(4,'SPEED ENDURANCE 3x80m','g'),(5,'REST DAYS','w')])
C('r1',t='FUEL',items=[(0,'EMPTY TANK = SLOW','r'),(0,'MANY GIRLS UNDER-EAT','o')])
C('r2',t='EAT REAL MEALS',items=[(0,'PROTEIN • CARBS • FATS','w'),(1,'CARBS = SPRINT FUEL','g')])
C('r3',t='IRON',items=[(0,'LOW IRON = TIRED + SLOW','r'),(1,'RED MEAT • BEANS • SPINACH','w'),(2,'ALWAYS TIRED? SEE A DOCTOR','o')])
C('r4',t='SLEEP',big='8-10',items=[(0,'HOURS A NIGHT','g')])
C('w1',t='SUB 12 SPEED DAY',items=[(0,'10 MIN WARM UP','w')])
start('w2',slow=.3,gun=.5)
C('w3',t='FLYING 30s',items=[(0,'3 REPS','o'),(1,'REST 3-4 MIN','w')])
C('w4',t='FINISH',items=[(0,'2 x 80m @ 90%','o'),(1,'QUALITY > QUANTITY','g'),(2,'SLOWER? STOP.','r')])
C('x1',t='MISTAKE #1',items=[(0,'TOO MANY REPS TIRED','r'),(1,'FULL REST ON SPEED DAYS','g')])
C('x2',t='MISTAKE #2',items=[(0,'LOOKING AT OTHER LANES','r'),(2,'RUN YOUR OWN RACE','g')])
sm('x3','low',slow=.1,tags=[(0,'toe1','REACHING = BRAKES',300,-130,(255,60,60))])
C('x4',t='MISTAKE #4',items=[(0,'SKIPPING THE WARM UP','r')])
C('x5',t='MISTAKE #5',items=[(0,'RACING SCARED','r'),(2,'YOU BELONG THERE','g')])
C('o1',t='THE #1 THING',items=[])
C('o2',t='CONSISTENCY',items=[(1,'NOT ONE CRAZY WORKOUT','r'),(1,'NOT NEW SPIKES','r'),(2,'WEEK AFTER WEEK','g')])
sm('o3','q',slow=.35)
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
