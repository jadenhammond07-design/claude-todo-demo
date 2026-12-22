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
def jogm(beat,tl='r',l2='or',bounce=0):
    b=BE[beat]; f0,f1=shot(beat,b['t0'],b['t1'],'one',{'hud':None})
    for i in range(f1-f0):
        tt=i/FPS*.5; zz=20+9.5*tt; p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4))
        st=base(f0+i,[-4.4,1.15,zz+1.9],[0,1.0,zz+.1],34); st.update(pose=p,_k=key,tlook=tl,look2=l2); frames.append(st)
C=lambda beat,**ex: gfx(beat,'card',**ex)
MOON=('g','bl'); MARS=('r','or'); JUP=('r','pu')
b=BE['hook']; mj('hook',0,b['t1'],6.06,*MOON)
C('stakes',t='WORLD RECORDS IN SPACE',items=[(1,'THE MOON','w'),(1,'MARS','o'),(1,'JUPITER','r')])
C('tease',t='ONE PLANET...',items=[(0,"RECORD HIGH JUMPER FAILS 6 FEET",'r')])
gfx('title','title')
C('g1',t='EARTH GRAVITY',big='9.8',items=[(0,'m/s EVERY SECOND','w')])
C('g2',t='GRAVITY vs EARTH',items=[(0,'MOON: 1/6','w'),(1,'MARS: ~1/3','o'),(2,'JUPITER: 2.5x','r')])
C('g3',t='THE RULE',items=[(1,'LESS GRAVITY = FLOAT LONGER','g'),(3,'1/6 GRAVITY = ~6x DISTANCE','o')])
C('g3b',t='ON THE MOON',items=[(1,'150 LB ATHLETE','w'),(1,'FEELS LIKE 25 LB','g')])
C('g4',t='WHERE WOULD YOU BE FASTEST?',items=[(1,'COMMENT YOUR GUESS','o')])
b=BE['lj1']; mj('lj1',b['t0'],b['t1'],1.0)
b=BE['lj2']; mj('lj2',b['t0'],b['t1'],2.65,*MARS)
b=BE['lj3']; mj('lj3',b['t0'],b['t1'],6.06,*MOON)
b=BE['lj4']; mj('lj4',b['t0'],b['t1'],6.06,*MOON,cam='front')
b=BE['lj5']; mj('lj5',b['t0'],b['t1'],.395,*JUP)
C('hj1',t='SOTOMAYOR 2.45 m',items=[(1,'HIPS START ~1 m UP','w'),(2,'RISE ~1.5 m','o'),(3,'GRAVITY CONTROLS THE RISE','g')])
C('hj2',t='MARS',big="16'",items=[(1,'POLE VAULT HEIGHT, NO POLE','o')])
C('hj3',t='THE MOON',big="33'",items=[(1,'HIGHER THAN A 3-STORY BUILDING','g')])
C('hj4',t='JUPITER',big="5'3\"",items=[(1,'FAILS TO CLEAR 6 FEET','r')])
C('hj5',t='ON JUPITER',items=[(0,'A HIGH SCHOOLER ON EARTH','w'),(0,'BEATS THE WORLD RECORD','o')])
C('hj6',t='POLE VAULT ON THE MOON',items=[(1,'BAR ~30 m UP','g'),(2,'YOU NEED A CRANE','o')])
jogm('r1',*MOON)
C('r2',t='WHY SLOWER?',items=[(0,'LESS WEIGHT ON YOUR FEET','w'),(0,'= LESS PUSH','r')])
C('r3',t='NASA TESTS',items=[(0,'FAKE MOON GRAVITY FLIGHTS','w'),(1,'BOUNCY SKIPS','o'),(2,'ASTRONAUTS HOPPED','g')])
jogm('r4',*MOON)
C('r5',t='JUPITER',items=[(1,'YOU FEEL 2.5x HEAVIER','r'),(2,'EVERY STEP = A HEAVY SQUAT','r')])
C('th1',t='SHOT PUT WORLD RECORD',items=[(0,'23.56 m • RYAN CROUSER','w')])
C('th2',t='ON THE MOON',big='~140 m',items=[(1,'LONGER THAN A FOOTBALL FIELD','g')])
C('th3',t='NO AIR ON THE MOON',items=[(1,'NO GLIDE','o'),(1,'PERFECT ARC','w')])
jogm('best1',*MARS)
C('best2',t='THE OTHERS',items=[(0,'MOON: TOO FLOATY','w'),(1,'JUPITER: CRUSHES YOU','r')])
C('best2b',t='MARS BONUS',items=[(0,'AIR ~1% OF EARTH','o'),(1,'ALMOST NO DRAG','g'),(2,'BRING A SPACE SUIT','r')])
C('best3',t='WHICH PLANET?',items=[(0,'COMMENT IT','o')])
C('one1',t='ON EARTH',big='9.8',items=[(1,'SAME FOR EVERYBODY','g')])
C('one2',t='THE DIFFERENCE',items=[(0,'FORCE INTO THE GROUND','o'),(0,'HOW FAST','o'),(1,'= POWER (TRAINABLE)','g')])
C('one3',t='FIGHT GRAVITY',items=[(0,'SPRINTS, FULL REST','g'),(0,'JUMPS','g'),(0,'HEAVY LIFTS, DONE FAST','g')])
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
