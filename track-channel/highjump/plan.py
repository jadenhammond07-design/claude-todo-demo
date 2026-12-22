# plan.py : tl.json -> shots.json (all shots + overlays) + frames.json (3D frames, sorted for pose cache)
import json, math
FPS=30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(math.ceil(DUR*FPS))
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)]
# camera presets (cam, look, fov); athlete runs +z (screen right in side views)
P={'S':([-3.6,.95,.9],[0,.9,.1],34),'SW':([-5.4,1.0,.9],[0,.95,.6],34),'SR':([-4.4,.95,1.6],[0,.92,1.25],34),
   'L':([-2.7,.45,1.0],[0,.45,.15],40),'F3':([-2.3,.85,2.5],[0,.92,0],34),'HO':([-.35,1.0,4.3],[0,.95,0],30),
   'R3':([-2.2,1.25,-2.4],[0,.95,.4],36),'TOP':([-1.3,4.3,.7],[0,.35,.45],40),'HEAD':([-1.5,1.55,1.2],[0,1.5,.2],30),
   'FT':([-1.6,.25,.7],[0,.18,.25],38),'SL':([-3.0,.75,.6],[0,.62,0],40),'SLW':([-4.6,.9,.9],[0,.62,.9],36),
   'SF3':([-2.0,.7,1.6],[0,.55,-.1],40),'SHO':([-.3,.75,3.3],[0,.55,-.2],32),'SR3':([-1.8,1.0,-1.9],[0,.55,-.2],38)}
def mv(p,m):
    c,l,f=P[p]; c=list(c); l=list(l)
    if m is None: return (c,l,f)
    if m=='push': return (L(l,c,.82),l,f)
    if m=='pull': return (L(l,c,1.18),l,f)
    if m=='up': return ([c[0],c[1]+.35,c[2]],l,f)
    if m=='panF': return ([c[0],c[1],c[2]+.6],[l[0],l[1],l[2]+.6],f)
    if m=='panB': return ([c[0],c[1],c[2]-.6],[l[0],l[1],l[2]-.6],f)
    if m in P: return P[m]
    raise Exception(m)
LOOK={'P2':('pu','r'),'P4':('bl','r'),'P6':('gr','r')}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
R=-9
import sys; sys.path.insert(0,'.'); import jumpkit
JC={'J1':([-3.0,1.9,-4.2],[0,1.1,.4],42),'J2':([3.4,1.6,3.6],[0,1.1,.2],42),'J3':([-3.8,1.3,2.8],[0,1.2,-.2],42),
    'JP':([-3.5,.75,-3.3],[0,.6,-.9],40),'JK':([-2.6,1.25,-2.3],[0,1.15,-.7],38),'JT':([-.4,6.8,-.6],[0,0,.2],46),'JW':([-4.6,2.4,-5.6],[0,1.0,.4],40),
    'JB':([-1.2,1.0,-1.6],[0,1.7,.0],44)}
def jmv(p,m):
    c,l,f=JC[p]; c=list(c); l=list(l)
    if m is None: return (c,l,f)
    if m=='push': return (L(l,c,.8),l,f)
    if m=='pull': return (L(l,c,1.2),l,f)
    if m=='up': return ([c[0],c[1]+.6,c[2]],l,f)
    if m=='orb': return ([c[0]+1.6,c[1],c[2]+.8],l,f)
    if m in JC: return JC[m]
    raise Exception(m)
G=lambda name,**ex:([('gfx',name,None,1,ex)],[])
def J(cam,mvv=None,frac=1,rate=.5,ts=0,te=1.9,h=1.83,**ex): return ('jump',cam,mvv,frac,dict(ex,rate=rate,ts=ts,te=te,h=h))
B={
'hook':([J('J1','push',.5,rate=.55,ts=0,te=1.3),J('J2',None,.5,rate=.35,ts=.6,te=1.5)],[('big',0,'6 FEET','OVER IT. BACKWARDS.'),('stamp',3,'STEP BY STEP',(255,106,0))]),
'stakes':([J('JW','push',1,rate=.5,ts=0,te=1.9)],[('card',0,'6 FT WINS A LOT OF HS MEETS',None),('stamp',2,'STUCK AT 5 FT?',(255,60,50)),('stamp',3,'FIX YOUR STEPS',(40,170,80))]),
'tease':([J('J3','push',1,rate=.3,ts=.5,te=1.3)],[('big',0,'#1','THING THAT ADDS INCHES',{'end':2}),('pill',2)]),
'title':G('title'),
'j':G('jcurve'),
'jfoot':([('run','F3','push',1,{'rate':.5})],[('card',1,'TOUCH A RIM: WHICH FOOT?',None),('stamp',3,'LEFT FOOT = START RIGHT SIDE',(255,106,0))]),
'jstraight':([('run','SW','panF',1,{})],[('list',1,'THE STRAIGHT PART',[(1,'STAY TALL'),(1,'BALLS OF YOUR FEET'),(1,'FASTER EVERY STEP'),(2,'FAST + SMOOTH')])]),
'jcurve':G('jcurve',m='lean'),
'drill1':([('run','HO','push',1,{'rot':-14,'rate':.6})],[('list',0,'DRILL 1: CIRCLE RUNS',[(1,'5 BIG STEPS ACROSS'),(1,'LEAN IN'),(2,'FEEL LIKE FALLING IN? GOOD')])]),
'mark':G('jcurve',m='mark'),
'rem1':([J('J2','orb',1,rate=.4,ts=.2,te=1.6)],[('card',0,'HOW HIGH DO YOU JUMP NOW?',None,820),('pill',1)]),
'plant':([J('JP','push',1,rate=.25,ts=.05,te=.5)],[('stamp',0,'THE PLANT',(255,106,0)),('stamp',1,'WHERE JUMPS DIE',(255,60,50))]),
'plant2':G('jcurve',m='plant'),
'plant3':([J('JP',None,1,rate=.2,ts=.1,te=.45)],[('list',0,'THE LAST STEP',[(0,'QUICK + A BIT SHORTER'),(1,'HEEL FIRST'),(1,'FOOT AT FAR BACK CORNER')])]),
'plant4':([J('JK','push',1,rate=.22,ts=0,te=.4)],[('tag',0,'hip1','HIPS DROP A LITTLE',300,-60),('card',1,'LOW STEP = POP UP',None,820)]),
'plantchk':([J('J1',None,1,rate=.5,ts=.1,te=1.0)],[('card',0,'HOW TO TELL',None),('stamp',1,'HITTING IT GOING UP?',(255,60,50)),('stamp',2,'BACK UP HALF A FOOT',(40,170,80))]),
'poll':G('poll2',m='stop'),
'takeoff':([J('JK','push',1,rate=.25,ts=.2,te=.6)],[('tag',0,'kn1','KNEE TO THE SKY',300,-140)]),
'takeoff2':([J('JB','pull',1,rate=.3,ts=.25,te=.65)],[('card',0,'ARMS UP WITH IT',None),('stamp',1,'1 ARM OR 2: PICK ONE',(255,106,0))]),
'takeoff3':([J('J3','push',1,rate=.4,ts=.2,te=1.0)],[('stamp',0,'UP, NOT AT THE BAR',(40,170,80)),('card',2,'YOUR BODY TURNS BY ITSELF',None,820)]),
'drill2':([J('J2',None,1,rate=.5,ts=.0,te=.7,h=0)],[('list',0,'DRILL 2: POP UPS',[(0,'5 STEP APPROACH'),(1,'PLANT + DRIVE KNEE'),(2,'NO BAR'),(3,'STRAIGHT UP')])]),
'drill3':([J('JW','push',1,rate=.55,ts=0,te=1.9,h=1.2)],[('list',0,'DRILL 3: SCISSOR JUMPS',[(0,'SHORT APPROACH'),(1,'LOW BAR'),(2,'NO FEAR')])]),
'rem2':([J('J1','push',1,rate=.35,ts=.6,te=1.3)],[('pill',0),('card',1,'STAY WITH ME',None,820)]),
'over':([J('J2','push',1,rate=.25,ts=.45,te=.85)],[('card',0,'BACK TO THE BAR',None),('stamp',1,'LOOK OVER YOUR SHOULDER',(255,106,0))]),
'over2':([J('J1','push',1,rate=.2,ts=.65,te=.95)],[('tag',1,'hip1','HIPS = HIGHEST POINT',320,-160),('stamp',2,'THE ARCH',(255,106,0))]),
'over3':([J('J3',None,1,rate=.25,ts=.8,te=1.2)],[('card',0,'HIPS PASS THE BAR?',None),('stamp',1,'CHIN DOWN, FEET UP',(40,170,80))]),
'overchk':([J('J2','orb',1,rate=.3,ts=.6,te=1.25)],[('card',0,'HOW TO TELL',None),('xlist',1,[(1,'HIT WITH LEGS = TUCK LATE'),(2,'HIT WITH BACK = HIPS LOW')])]),
'drill4':([J('JW',None,1,rate=.45,ts=.5,te=1.9,h=1.1)],[('list',0,'DRILL 4: BACK OVERS',[(0,'BACK TO THE MAT'),(1,'JUMP + ARCH'),(1,'LOW BAR'),(3,'BRIDGES ON THE FLOOR')])]),
'funny':G('flop'),
'week':G('week'),'week2':G('week'),'week3':G('week'),'week4':G('week'),'week5':G('week'),'week6':G('week'),
'gym':([J('J1','up',1,rate=.5,ts=0,te=1.9)],[('list',0,'WEIGHT ROOM',[(0,'BOX JUMPS'),(0,'BOUNDING'),(0,'SKIPS FOR HEIGHT'),(0,'SINGLE LEG WORK'),(1,'SPRINGY, NOT BIG')])]),
'mist':([('run','S','push',1,{'rate':.5})],[('big',0,'5','MISTAKES THAT KEEP YOU STUCK')]),
'mist1':([('run','SW','panF',1,{'rate':.6})],[('num',0,1,'SLOWING DOWN')]),
'mist2':([('run','HO','push',1,{'rot':-6})],[('num',0,2,'CUTTING THE CURVE')]),
'mist3':([('run','HEAD','push',1,{'rate':.5})],[('num',0,3,'STARING AT THE BAR')]),
'mist4':([J('JK',None,1,rate=.3,ts=.2,te=.6)],[('num',0,4,'DROPPING SHOULDER')]),
'mist5':([J('J2',None,1,rate=.3,ts=.6,te=1.2)],[('num',0,5,'KICKING EARLY')]),
'rem3':([J('J3','push',1,rate=.4,ts=.3,te=1.4)],[('card',0,'HOW MANY WERE YOU?',None,820),('pill',1)]),
'one':G('onehj'),
'one2':G('curvevs'),
'one3':([J('J1','push',1,rate=.3,ts=.15,te=1.0)],[('stamp',0,'LEAN FLIPS YOU UP',(255,106,0)),('stamp',2,'GOOD CURVE = FREE INCHES',(40,170,80))]),
'one4':([('run','HO','push',1,{'rot':-14,'rate':.6})],[('list',0,'FIX THIS WEEK',[(0,'LEAN IN'),(0,'STAY FAST'),(0,"DON'T CUT IT SHORT")])]),
'meet':([J('JW','push',1,rate=.5,ts=0,te=1.9,h=1.5)],[('card',0,'START WHERE YOU CLEAR EASY',None),('stamp',1,'3 MISSES = OUT',(255,60,50))]),
'meet2':([J('J3','orb',1,rate=.3,ts=0,te=1.0)],[('card',0,'STAY WARM BETWEEN JUMPS',None),('stamp',2,'SEE IT BEFORE YOU RUN IT',(255,106,0))]),
'recap':([J('JW',None,.5,rate=.5),J('J2','orb',.5,rate=.4)],[('recap',0)]),
'cta':G('ctahj'),
}
shots=[]; frames=[]
gi={}
for b in TL['beats']:
    key=b['id'] if b['id']!='mini' else 'mini_'+b['part']
    sh,ov=B[key]; t0,t1=b['t0'],b['t1']
    if b is TL['beats'][0]: t0=0
    # extend beat over a following part break (break card is drawn on top of a gfx/blurred bg)
    acc=t0
    for i,(mode,cam,mvv,frac,ex) in enumerate(sh):
        a=acc; z=t1 if i==len(sh)-1 else acc+(t1-t0)*frac; acc=z
        f0=int(round(a*FPS)); f1=int(round(z*FPS))
        s={'beat':key,'part':b['part'],'t0':round(a,3),'t1':round(z,3),'f0':f0,'f1':f1,'mode':mode,'bt0':b['t0'],'sent':b['sent'],'ov':ov,'ex':ex}
        if mode=='gfx': s['gfx']=cam
        shots.append(s)
        if mode=='gfx': continue
        M=jmv if mode=='jump' else mv
        c0,l0,fv0=M(cam,None); c1,l1,fv1=M(cam,mvv) if mvv else (c0,l0,fv0)
        lx=ex.get('lx',0); rate=ex.get('rate',1); sty=ex.get('sty','n'); lk=LOOK.get(b['part'],('or','r'))
        n=f1-f0
        for k in range(n):
            u=eio(k/max(1,n-1)) if n>1 else 0
            c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u; l=[l[0],l[1],l[2]+lx]; c=[c[0],c[1],c[2]+lx]
            tl=k/FPS*rate
            st={'f':f0+k,'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':1,'size':[1920,1080],'pr':1,'nobk':1,'look2':lk[0],'tlook':lk[1]}
            if mode=='jump':
                c0,l0,fv0=jmv(cam,None); c1,l1,fv1=jmv(cam,mvv) if mvv else (c0,l0,fv0)
                c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u
                ts,te=ex['ts'],ex['te']; span=te-ts; per=span+.35
                tj=ts+min(span,(k/FPS*rate)%per)
                tj=round(round(tj*120)/120,4)
                p,by=jumpkit.hj(tj)
                st.update({'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':0,'pose':p,'byaw':by,'blocks':0,'tlook':'r',
                    'props':{'hj':{'z':0,'h':ex['h'] if ex['h'] else -5}}})
                st['_k']=f"h{tj:.4f}"
            elif mode=='run':
                tau=1.3+tl; st['pose']={'run':round(tau,5),'style':sty,'d0':1.3,'q':54}; st['blocks']=0
                ph=(tau*{'n':2.2,'e':2.35,'m':2.05}[sty]+.05); st['_k']=f"r{sty}{int(round(ph*54))%54:03d}"
            elif mode=='set':
                st['pose']={'hold':SETP}; st['blocks']=1; st['breath']=round(.004*math.sin(k/FPS*2.4),4); st['_k']='set'
            else: # drive: hold .35 s (real time), then the push, looping if long
                hold=.35; tt=k/FPS
                if tt<hold: st['pose']={'hold':SETP}; st['_k']='set'
                else:
                    g=min(1.12,(tt-hold)*rate); g=round(round(g*90)/90,4); st['pose']={'drive':g}; st['_k']=f"d{g:.4f}"
                st['blocks']=1
            frames.append(st)
# sort frames by pose key so each browser session builds few poses
frames.sort(key=lambda s:(s['_k'],s['f']))
json.dump(shots,open('shots.json','w'))
json.dump(frames,open('frames.json','w'))
g=sum(s['f1']-s['f0'] for s in shots if s['mode']=='gfx')
print('dur',DUR,'frames',N,'3D',len(frames),'gfx',g,'poses',len(set(s['_k'] for s in frames)))
