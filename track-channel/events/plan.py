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
TO,LAND=.37,1.22
def mj(beat,a,z,k,tl='r',l2='or',cam='side',label=None):
    f0,f1=shot(beat,a,z,'one',{'hud':None})
    for i in range(f1-f0):
        t=i/FPS-1.2
        if t<0:
            zz=-2.3+9.5*t; p,key=runpose(3.0+t); p=dict(p,zo=round(zz,4)); by=0; lift=0
        else:
            if t<=TO: tj=t
            elif t<=TO+(LAND-TO)*k: tj=TO+(t-TO)/k
            else: tj=min(2.0,LAND+(t-TO-(LAND-TO)*k))
            tj=round(round(tj*120)/120,4)
            p0,by=jumpkit.lj(TO); p,by=jumpkit.lj(tj); p=json.loads(json.dumps(p))
            z0=p0['raw']['z']; l0=p0['raw']['lift']; zr=p['raw']['z']; lr=p['raw']['lift']
            if tj>TO:
                p['raw']['z']=round(z0+(zr-z0)*k,4); p['raw']['lift']=round(l0+(lr-l0)*k,4)
            zz=p['raw']['z']; lift=p['raw']['lift']; key=f"m{tj:.4f}{k:.3f}"
        h=max(0,lift)*.85
        if cam=='side': c=[-6.0,1.15+h,zz*.9]; l=[0,.9+h,zz*.9+.2]; fv=40
        else: c=[-3.2,1.0+h*.6,zz+3.5]; l=[0,.9+h,zz]; fv=46
        st=base(f0+i,c,l,fv); st.update(pose=p,byaw=by,_k=key,tlook=tl,look2=l2,props={'lj':{'z':0}})
        frames.append(st)
def hs(beat,slow=.35):
    b=BE[beat]; f0,f1=shot(beat,b['t0'],b['t1'],'one',{'hud':None})
    for i in range(f1-f0):
        tt=i/FPS*slow; zz=11.0+8.6*tt; zz=11.0+((zz-11.0)%(9.14*4)); p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4),hb=R.hb(zz))
        st=base(f0+i,[-3.6,1.0,zz+.6],[0,.85,zz+.4],38); st.update(pose=p,_k=key+'h%.3f'%p['hb'],props={'hurd':{'x':0}}); frames.append(st)
C=lambda beat,**ex: gfx(beat,'card',**ex)
sm('hook','q',slow=.3)
C('stakes',t='EVERY TRACK EVENT',items=[(0,'WHAT IT\'S REALLY LIKE','w'),(1,'1 REAL FACT','o'),(1,'1 REAL TIP','g')])
C('tease',t='THE HARDEST EVENT',items=[(0,"IT'S NOT THE ONE YOU THINK",'r')])
gfx('title','title')
C('s1',t='THE 100m',items=[(0,'10 SECONDS OF RUNNING','w'),(1,'45 MIN FIXING YOUR HAIR','o')])
sm('s2','side',slow=.15,tags=[(1,'head','TOP SPEED ~60m',300,-80)])
C('s3',t='TIP',items=[(0,'STAY RELAXED','g'),(1,'LOOSE FACE, LOOSE HANDS','w'),(2,'TIGHT SHOULDERS = SLOWER','r')])
sm('s4','q',slow=.35)
C('s5',t='200m TIP',items=[(0,'LEAN INTO THE CURVE','o'),(1,'SLINGSHOT OFF IT','g')])
C('q1',t='THE 400m',items=[(0,'ONE LAP','w'),(1,'NOT EASY','r')])
sm('q2','side',slow=.25,tags=[(1,'sh1','THE BEAR',300,-120,(255,60,60))])
C('q3',t='REAL FACT',items=[(0,'QUICK ENERGY RUNS OUT','o'),(0,'EVERYONE SLOWS LAST 100','r'),(1,'EVEN THE WORLD RECORD','w')])
C('q4',t='TIP',items=[(0,"DON'T GO ALL OUT EARLY",'o'),(2,'WIN = DIE LAST','g')])
C('d1',t='THE 800m',items=[(0,'2 LAPS OF SUFFERING','w'),(1,'MOST CONFUSED PEOPLE','o')])
C('d2',t='THE DISTANCE CREW',items=[(0,'5 AM RUNS','w'),(0,'PASTA = RELIGION','o'),(0,'6 MILES = "RECOVERY"','g')])
C('d3',t='REAL FACT',items=[(0,'GREAT AT USING OXYGEN','o'),(1,'HEART GETS BIGGER + STRONGER','g')])
C('d4',t='TIP',items=[(0,'MOST RUNS = EASY','g'),(1,'COULD TALK THE WHOLE TIME','w'),(2,'EASY DAYS EASY, HARD DAYS HARD','o')])
hs('h1',slow=.35)
C('h2',t='HURDLERS',items=[(0,'CLIP. FALL. "I\'M GOOD."','w'),(2,'THEY ARE NOT GOOD','r')])
hs('h3',slow=.18)
C('h4',t='TIP',items=[(0,'LEAD WITH THE KNEE','o'),(1,'SNAP IT DOWN FAST','g')])
b=BE['j1']; mj('j1',b['t0'],b['t1'],1.0)
C('j2',t='REAL FACT',items=[(0,'RUNWAY SPEED = DISTANCE','o'),(2,'GREAT JUMPERS = GREAT SPRINTERS','g')])
C('j3',t='TRIPLE JUMP',items=[(0,'HOP • STEP • JUMP','w'),(1,'"TRIPPED 3 TIMES"','o'),(2,'HARD ON YOUR JOINTS','r')])
C('j4',t='HIGH JUMP',items=[(0,'FLIP BACKWARDS ON PURPOSE','o'),(2,'FOSBURY FLOP • 1968','g')])
C('j5',t='POLE VAULT',items=[(0,'GIANT STICK','w'),(0,'HIGHER THAN A HOUSE','o'),(1,'THE POLE = A SPRING','g'),(4,'GENIUS OR CRAZY? BOTH','r')])
C('t1',t='THE THROWERS',items=[(0,'SHOT • DISCUS • HAMMER • JAV','w'),(1,'SNACK TABLE: GONE','o')])
C('t2',t='THE TRUTH',items=[(0,'SUPER EXPLOSIVE','o'),(1,'OUT-JUMP MANY SPRINTERS','g')])
C('t3',t='REAL FACT',items=[(1,'LEGS → HIPS → CORE → ARM','o'),(2,'LIKE CRACKING A WHIP','g')])
C('t4',t='TIP',items=[(0,'THROW WITH YOUR LEGS','g'),(1,'SORE ARM = LAZY LEGS','r')])
C('r1',t='THE 4x100',items=[(0,'4 FAST PEOPLE • 1 STICK','w'),(2,'DROPPED. EARLY. SILENCE.','r')])
C('r2',t='REAL FACT',items=[(0,'HANDOFF AT FULL SPEED','o'),(1,'CAN SAVE ~1 SECOND','g')])
C('r3',t='TIP',items=[(0,"DON'T LOOK BACK",'o'),(1,'HIT YOUR MARK. GO.','w'),(2,'"STICK! STICK!"','g')])
sm('r4','q',slow=.4)
C('x1',t='THE HARDEST EVENT?',items=[(0,'THE 400?','w'),(1,'HURTS THE MOST','o')])
C('x2',t='THE DECATHLON',big='10',items=[(0,'EVENTS • 2 DAYS','o'),(1,'ENDS WITH A 1500m','r')])
C('x3',t='DECATHLON WINNER',items=[(1,'"WORLD\'S GREATEST ATHLETE"','g')])
C('x4',t='RESPECT EVERY EVENT',items=[(0,'SPRINTERS • DISTANCE','w'),(0,'JUMPERS • THROWERS','w'),(1,'EVERY EVENT IS HARD','g')])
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
