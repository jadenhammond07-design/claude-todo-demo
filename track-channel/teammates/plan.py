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
KIT=[None]
def sm(beat,view='side',tags=(),slow=.25,tl='r',l2='or',a=None,z=None,L='1'):
    b=BE[beat]; a=b['t0'] if a is None else a; z=b['t1'] if z is None else z
    ov=[('tag',t[0],t[1].replace('L',L),t[2],t[3],t[4])+tuple(t[5:]) for t in tags]
    f0,f1=shot(beat,a,z,'one',{'hud':None},ov=ov)
    c0,l0,fv=VIEWS[view]
    for i in range(f1-f0):
        tt=i/FPS*slow; zz=20+9.5*tt; p,key=runpose(1.3+tt); p=dict(p,zo=round(zz,4))
        st=base(f0+i,[c0[0],c0[1],zz+c0[2]],[l0[0],l0[1],zz+l0[2]],fv); st.update(pose=p,_k=key,tlook=tl,look2=l2,kit=(KIT[0] or {}),bulk=(KIT[0] or {}).get('bulk',1)); frames.append(st)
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
        st=base(f0+i,[-4.6,1.0,zz+.8],[0,.8,zz+.6],46); st.update(pose=p,_k=key+'h%.3f'%p['hb'],props={'hurd':{'x':0}}); frames.append(st)
OR=(255,106,0)
def who(beat,name,kit,view='side',slow=.2,col=OR,extra=()):
    KIT[0]=kit; sm(beat,view,slow=slow,tags=[(0,'head',name,280,-90,col)]+list(extra)); KIT[0]=None
G=GIRL; DARK=0x4a2c1d; MED=0x8d5a3b; LIGHT=0xc79a7a
K=lambda b,a,skin=MED,girl=False,bulk=1: dict(b=b,a=a,skin=skin,bulk=bulk,**({'hair':0x15100c,'hs':[1.05,1.02,1.12],'pony':-1} if girl else {}))
sm('hook','q',slow=.3)
C('stakes',t='EVERY TYPE OF TEAMMATE',items=[(1,'HOW TO SPOT THEM','o'),(1,'WHAT THEY TEACH YOU','g')])
C('tease',t='THE MOST IMPORTANT ONE',items=[(1,'MIGHT BE YOU','o')])
gfx('title','title')
who('a1','THE HYPE SPRINTER',K(0x101010,0xffd400,DARK),col=(255,212,0))
C('a2',t='REAL TALK',items=[(0,'ENERGY MATTERS','o'),(1,'RELAXED + CONFIDENT = FASTER','g'),(2,'TENSE = SLOWER','r')])
C('a3',t='THEY TEACH YOU',items=[(0,'HAVE FUN OUT THERE','g'),(1,'MOST RELAXED RUNS BEST','o')])
who('a4','THE EXCUSE SPRINTER',K(0x2b2b2b,0xff3b30,LIGHT),col=(255,60,60))
C('a5',t='THEY TEACH YOU',items=[(0,'THE CLOCK IS HONEST','o'),(2,'OWN YOUR BAD RACES','g')])
who('a6','THE 400 RUNNER',K(0x14213d,0x9b5cff,MED,True),col=(170,60,255))
C('a7',t='THEY TEACH YOU',items=[(0,'TOUGHNESS','o'),(2,'RELAX WHEN IT BURNS','g')])
who('b1','THE DISTANCE KID',K(0x0f3d2e,0x39ff14,LIGHT,True,.9),view='q',slow=.3,col=(57,255,20))
C('b2',t='THE DISTANCE KID',items=[(0,'NOBODY UNDERSTANDS THEM','w'),(1,'RUNNING IN THE SNOW','o')])
C('b3',t='THEY TEACH YOU',items=[(0,'CONSISTENCY','g'),(1,'SHOW UP EVERY DAY','o')])
C('b4',t='THE LONG RUN HIDER',items=[(0,'LEAVES WITH THE GROUP','w'),(1,'DISAPPEARS','o'),(2,'NOT SWEATING. HAS SNACKS.','r')])
C('b5',t='THEY TEACH YOU',big='NOTHING',items=[(1,'YOU ONLY CHEAT YOURSELF','r')])
C('c1',t='THE THROWER',items=[(0,'COOLER • LAWN CHAIR','w'),(0,'ROTISSERIE CHICKEN','o'),(1,'3 THROWS, 4 HR NAP','g')])
C('c2',t='REAL TALK',items=[(0,'MOST EXPLOSIVE ON THE TEAM','o'),(1,'OUT-JUMP THE SPRINTERS','g')])
C('c3',t='THEY TEACH YOU',items=[(0,'POWER IS A SKILL','g')])
C('c4',t='THE POLE VAULTER',items=[(0,'HIGHER THAN THE BUS','o'),(1,'COMPLETELY FEARLESS','g'),(2,'POSSIBLY NOT OKAY','r')])
C('c5',t='THEY TEACH YOU',items=[(0,'COMMIT ALL THE WAY','g'),(1,'HESITATE = GET HURT','r'),(2,'HESITATE = GET BEAT','r')])
b=BE['c6']; KIT[0]=None; mj('c6',b['t0'],b['t1'],1.0)
C('c7',t='THEY TEACH YOU',items=[(0,'SMALL DETAILS MATTER','g'),(1,'1 FOOT = A MEDAL','o')])
hs('c8',slow=.3)
C('c9',t='THEY TEACH YOU',items=[(0,'RHYTHM','g'),(1,'3 STEPS, EVERY TIME','o'),(2,'RHYTHM BEATS PANIC','g')])
who('d1','THE GEAR HEAD',K(0xffffff,0x00c2ff,MED),col=(90,220,255))
C('d2',t='REAL TALK',items=[(0,'SPIKES HELP A LITTLE','w'),(1,"SPIKES DON'T RUN. LEGS DO.",'g')])
C('d3',t='THE STRETCH GUY',items=[(0,'40 MIN ON THE GROUND','w'),(0,'ON HIS PHONE','o'),(1,'STILL STRETCHING','r')])
C('d4',t='REAL TALK',items=[(0,'LONG STATIC STRETCH = SLOWER','r'),(1,'WARM UP WITH MOVEMENT','g')])
C('d5',t='THE SNACK DEALER',items=[(0,'FRUIT SNACKS • CHIPS','w'),(0,'HONEY BUNS • 3 GATORADES','o'),(1,"EVERYBODY'S BEST FRIEND",'g')])
C('d6',t='MEET DAY FOOD',items=[(1,'BANANA • BAGEL • CRACKERS','g'),(2,'HONEY BUN = AFTER','o')])
who('d7','THE SOCIAL MEDIA STAR',K(0x1b1b2e,0xff4fa3,MED,True),col=(255,79,163))
C('d8',t='REAL TALK',items=[(0,'FILMING IS SMART','g'),(1,'SLOW-MO FIXES FORM','o'),(2,'STILL DO THE WORK','w')])
C('d9',t='THE NERVOUS ONE',items=[(0,'THROWS UP','r'),(1,'11 BATHROOM TRIPS','o'),(2,'RUNS A PR','g')])
C('d10',t='REAL TALK',items=[(0,'NERVES ARE NORMAL','g'),(2,'BREATHE: OUT > IN','o'),(2,'NERVOUS = YOU CARE','g')])
C('e1',t='THE OLD SCHOOL COACH',items=[(1,'"RUN FASTER."','o'),(1,'"GET ON THE LINE."','o'),(2,'SOMEHOW BOTH WORK','g')])
C('e2',t='THE SCIENCE COACH',items=[(0,'SLOW-MO EVERY REP','w'),(1,'SPREADSHEET FOR YOUR SPREADSHEET','o')])
C('e2b',t='THE PARENT COACH',items=[(0,'NOT ACTUALLY A COACH','r'),(1,'YELLING AT THE FENCE','o')])
C('e3',t='THEY TEACH YOU',items=[(0,'HARD WORK','o'),(0,'+ SMART WORK','g')])
C('f1',t='THE MOST IMPORTANT TEAMMATE?',items=[])
who('f2','THE ENCOURAGER',K(0x0b0b0e,0xff6a00,DARK,True),view='q',slow=.3,col=(80,230,120))
C('f3',t='REAL SCIENCE',items=[(0,'ENCOURAGEMENT HELPS YOU','g'),(0,'PUSH HARDER WHEN TIRED','o')])
C('f4',t='NO ENCOURAGER?',big='BE IT',items=[(1,'CHEER THE LOUDEST','g')])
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
