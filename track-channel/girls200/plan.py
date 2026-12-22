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
O=lambda beat,**ex: gfx(beat,'oval',**ex)
sm('hook','side',slow=.2)
C('stakes',t='GIRLS SUB 25 • 200m',items=[(1,'THE MATH','w'),(1,'BLOCKS ON THE CURVE','o'),(1,'THE RACE PLAN','g'),(1,'TRAINING + MISTAKES','w')])
C('tease',t='WHERE YOU LOSE',big='0.5 s',items=[(0,"WITHOUT KNOWING IT",'r')])
gfx('title','title')
C('m1',t='TO BREAK 25.00',big='8 m/s',items=[(1,'~18 MPH FOR 200m','o')])
C('m2',t='25.5 → 24.9',big='0.6 s',items=[(1,'UNDER 5 METERS','g')])
C('m3',t='HAND TIMES',items=[(0,'PHONE 24.8','w'),(0,'≈ REALLY 25.0','r')])
C('m4',t='SUB 25 SPLITS',items=[(0,'1st 100 ≈ 12.3','o'),(0,'2nd 100 ≈ 12.6','o')])
C('m5',t='THE KEY',items=[(0,'NOT FASTEST EARLY','w'),(1,'SLOW DOWN THE LEAST','g')])
C('b1',t='CURVE START',items=[(0,'BLOCKS STRAIGHT?','w'),(1,'= RUN INTO THE OUTSIDE LINE','r')])
C('b2',t='BLOCK SETUP',items=[(0,'OUTSIDE EDGE OF LANE','o'),(0,'AIM AT THE INSIDE LINE','o'),(1,'FIRST STEPS = STRAIGHT','g')])
start('b3',slow=.0001,gun=1.0,tags=[(0,'kn1','FRONT KNEE ~90°',300,-120),(0,'kn-1','BACK KNEE ~120-130°',-320,-140),(0,'hip1','HIPS ABOVE SHOULDERS',260,-260)])
start('b4',slow=.25,gun=.5,tags=[(0,'wr1','PUNCH THE ARMS',300,-160)])
O('c1',t='THE CURVE',seg=[0,0],dot=True)
O('c2',t='RUN THE INSIDE',seg=[0,0],inside=0)
sm('c3','side',slow=.15,tags=[(0,'an1','LEAN FROM THE ANKLES',300,-140),(1,'head','NOT THE WAIST',260,-80,(255,60,60))])
sm('c4','side',slow=.15,tags=[(1,'wr1','RIGHT ARM ACROSS',300,-140),(1,'el-1','LEFT ARM IN',-320,-100)])
sm('c5','low',slow=.1,tags=[(0,'toe1','RIGHT FOOT INSIDE',300,-130),(1,'toe-1','LEFT FOOT OUTER EDGE',-320,-130)])
C('c6',t='CURVE DRILLS',items=[(0,'60-80m CURVE SPRINTS','o'),(1,'PRACTICE EVERY LANE','g')])
O('p1',t='THE RACE PLAN',seg=[0,0,0,0])
O('p2',t='0-50: DRIVE',seg=[0])
O('p3',t='50-100: FLOAT',seg=[0,0])
O('p4',t='100-150: SLINGSHOT',seg=[0,0,0])
O('p5',t='150-200: FORM',seg=[0,0,0,0],dot=True)
C('l1',t='LEGS = CEMENT?',items=[(0,"NOT JUST OUT OF SHAPE",'w')])
C('l2',t='YOUR ENERGY',items=[(0,'FASTEST FUEL: ~7-10 SEC','o'),(1,'THEN THE BURN','r')])
C('l3',t='TRAIN IT',items=[(0,"CAN'T STOP IT",'r'),(1,'CAN HANDLE IT BETTER','g')])
sm('l4','side',slow=.15,tags=[(2,'head','RELAX YOUR FACE',260,-80),(2,'sh1','DROP THE SHOULDERS',300,40),(2,'wr1','LOOSE HANDS',300,160)])
C('l5',t='THINK',items=[(0,'TALL + FAST','g'),(1,'NOT HARD','r')])
C('t1',t='200m RUNNERS NEED',items=[(0,'RAW SPEED','o'),(0,'SPEED ENDURANCE','g')])
start('t2',slow=.35,gun=.5,T=12.2)
C('t3',t='SPEED ENDURANCE',items=[(1,'3 x 150m','o'),(1,'4 x 120m','o'),(1,'~90% • 8-10 MIN REST','g')])
C('t4',t='TEMPO DAYS',items=[(0,'6-8 x 100m @ 70%','o'),(1,'BUILDS YOUR ENGINE','g')])
sm('t5','side',slow=.12,tags=[(2,'kn1','PROTECT YOUR KNEES',300,-120,(255,60,60)),(3,HAM,'HAMSTRINGS + GLUTES',-330,-100,(57,255,20))])
C('w1',t='SUB 25 WORKOUT',items=[(0,'15 MIN WARM UP','w')])
O('w2',t='2 x 150m ON THE CURVE',seg=[0,0,0],dot=True)
C('w3',t='THEN',items=[(0,'1 x 200m @ RACE PACE','o'),(2,'YOUR CHECK-IN','g')])
C('w4',t='QUALITY > QUANTITY',items=[(1,'FORM FALLS APART = DONE','r')])
C('r1',t='FUEL',items=[(1,'MANY GIRLS UNDER-EAT','r'),(2,'PROTEIN • CARBS • FATS','w'),(3,'CARBS = FUEL','g')])
C('r2',t='IRON',items=[(0,'LOW IRON = TIRED + SLOW','r'),(2,'ALWAYS TIRED? SEE A DOCTOR','o')])
C('r3',t='SLEEP',big='8-10',items=[(0,'HOURS A NIGHT','g')])
O('x1',t='MISTAKE #1: ALL OUT',seg=[2,2,2,2])
O('x2',t='MISTAKE #2: DRIFTING OUT',seg=[0],inside=1)
C('x3',t='MISTAKE #3',items=[(0,'ONLY 100m TRAINING','r'),(1,'NO SPEED ENDURANCE','r')])
C('x4',t='MISTAKE #4',items=[(0,'LEANING TOO EARLY','r'),(1,'TALL TO THE LAST STEP','g')])
C('x5',t='MISTAKE #5',items=[(0,'WATCHING THE NEXT LANE','r'),(1,'THE STAGGER FOOLS YOU','o')])
O('o1',t='WHERE YOU LOSE 0.5 s',seg=[0,0,1])
C('o2',t='OFF THE CURVE',items=[(0,'RELAX TOO MUCH','r'),(0,'OR TIGHTEN UP','r'),(1,'NO SLINGSHOT','r')])
sm('o3','side',slow=.2,tags=[(0,'kn1','LIFT THE KNEES',300,-140,(57,255,20))])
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
