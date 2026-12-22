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
C=lambda beat,**ex: gfx(beat,'card',**ex)
jog('hook','h1',a=0,ov=[('stamp',0,'9.79 WORLD RECORD',(255,106,0)),('stamp',3,'STRIPPED: STEROIDS',(255,60,50))])
C('stakes',t='WHAT IF THEY WERE JUICING?',items=[(1,'BOLT 9.58 • CLEAN','w'),(2,'HOW FAST?','o'),(2,'HOW HIGH?','o'),(2,'HOW FAR?','o')])
C('tease',t='REAL SCIENCE',items=[(1,'THE SCARIEST NUMBER IS LAST','r')])
gfx('title','title')
C('sci1',t='THE 1996 STUDY',items=[(0,'YOUNG MEN','w'),(0,'BIG TESTOSTERONE DOSES','o'),(0,'10 WEEKS','w')])
C('sci2',t='TESTOSTERONE + LIFTING',items=[(1,'BENCH +22 kg','g'),(1,'SQUAT +38 kg','g'),(2,'IN 10 WEEKS','o')])
C('sci3',t='THE CRAZY PART',items=[(0,'JUICED, NO LIFTING','o'),(0,'> MORE MUSCLE THAN','w'),(0,'FAKE PILL + LIFTING','w')])
C('sci4',t='MORE MUSCLE',items=[(0,'= MORE FORCE INTO THE GROUND','o'),(1,'FORCE = SPEED','g')])
C('sci5',t='THE OTHER JUICE',items=[(1,'EPO: MORE OXYGEN','o'),(2,'GROWTH HORMONE: RECOVERY','o'),(3,'CHEATERS STACK THEM','r')])
jog('rem1','h1')
C('h1a',t='THE 2010 STUDY',items=[(0,'GROWTH HORMONE + TESTOSTERONE','w'),(0,'SPRINT POWER +8%','g')])
C('h1b',t='THE MATH',items=[(0,'8% = ABOUT 0.4 SECONDS','o'),(0,'IN A 10-SECOND 100 m','w')])
jog('h1c','h1',ov=[('stamp',1,'9.58 - 0.4 = 9.18',(255,106,0))])
end=race('h1','h1race','h1res'); gfx('h1res','gap',a=min(end,BE['h1res']['t1']-2.5),heat='h1')
C('t1',t='THE 200 METERS',items=[(0,'BOLT 19.19','w'),(1,'+8% POWER = ~18.4','g')])
C('t2',t='HISTORY',items=[(1,'19.8 to 19.19 TOOK ~40 YEARS','o')])
C('t3',t='THE LAST 50 METERS',items=[(1,'JUICED = HOLD TOP SPEED LONGER','g')])
C('lj1',t='LONG JUMP PHYSICS',items=[(1,'DISTANCE ~ SPEED SQUARED','o'),(2,'+A LITTLE SPEED = +A LOT OF DISTANCE','g')])
C('lj2',t='MIKE POWELL',items=[(0,"8.95 m • 29' 4\"",'w'),(1,'+4% SPEED','o'),(1,'= +8% DISTANCE','g')])
lj_both('lj','lj3',BE['lj3']['t0'],BE['lj3']['t1'])
gfx('ljres','gap',heat='lj')
C('hj1',t='HIGH JUMP WORLD RECORD',items=[(0,"SOTOMAYOR 2.45 m • 8' 0.25\"",'w'),(2,'CLEARS A RIM BY 2 FEET','o')])
C('hj2',t='SAME PHYSICS',items=[(1,'RISE ~ TAKEOFF SPEED SQUARED','o'),(2,'+4% POP = +8% RISE','g')])
C('hj3',t='JUICED SOTOMAYOR',items=[(0,"2.55 m • 8' 4\"",'g')])
C('hj4',t='YOU vs THE RECORD',items=[(0,"YOU: 6' 0\"",'w'),(0,"RECORD: 8' 0\"",'o'),(1,"JUICED: 8' 4\"",'g')])
C('q1',t='THE 400 IS DIFFERENT',items=[(1,'POWER + HOLDING SPEED','o')])
C('q2',t='WAYDE VAN NIEKERK',items=[(0,'43.03 • WORLD RECORD','w'),(1,'+4% = 41.3','g')])
C('q3',t='THE HIDDEN BOOST',items=[(0,'FASTER RECOVERY','o'),(1,'MORE HARD PRACTICES','o'),(2,'EVERY SINGLE DAY','r')])
C('dark1',t='THE DARK SIDE',items=[(0,'HEART DAMAGE','r'),(1,'LIVER DAMAGE','r'),(2,'SHUTS DOWN YOUR HORMONES','r')])
C('dark2',t='GET CAUGHT',items=[(0,'BANNED FOR YEARS','r'),(1,'BEN JOHNSON: LOST GOLD + RECORD','w'),(2,'MARION JONES: GAVE BACK 5 MEDALS','w')])
C('dark3',t='THE 1980s',items=[(0,'SOME RECORDS STILL STAND','o'),(1,'EAST GERMANY: STATE DOPING PROGRAM','r'),(3,'NOBODY CAN PROVE WHICH','w')])
C('dark4',t='WHICH NUMBER SHOCKED YOU?',items=[(0,'COMMENT IT','o')])
C('one1',t='THE SCARIEST NUMBER',big='0',items=[(1,'TENTHS YOU NEED TO GIVE UP','w'),(2,'9.58 WAS CLEAN','g')])
C('one2',t='THE REAL CHEAT CODES',items=[(1,'SLEEP 8 HOURS','g'),(2,'EAT REAL FOOD','g'),(3,'LIFT','g'),(4,'SPRINT FAST, FULL REST','g'),(5,'FOR YEARS','o')])
C('one2b',t='BOLT IN BEIJING',items=[(1,'CHICKEN NUGGETS','o'),(2,'YEARS OF TRAINING','g'),(3,"YOU CAN'T FAKE YEARS",'g')])
C('one3',t='BOLT • POWELL • YOU',items=[(2,'NATURAL','g')])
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
