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
LOOK={'P2':('pu','r'),'P4':('bl','b'),'P6':('gr','g'),'BONUS':('pu','r')}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
R=-9
G=lambda name,**ex:([('gfx',name,None,1,ex)],[])
B={
'hook':([('run','S','push',.5,{'rate':.45}),('run','F3','S',.5,{'rate':.5})],[('stamp',1,'SLOWEST REACTION',(255,60,50),{'end':2}),('big',2,'#1','FASTEST WOMAN ALIVE')]),
'who':([('run','SW','push',1,{})],[('stat',0,"SHA'CARRI RICHARDSON",['WORLD CHAMPION · 10.65','OLYMPIC SILVER · PARIS','RELAY GOLD MEDALS'],'R')]),
'how':([('run','HO','push',1,{'rot':R})],[('card',0,'HOW SHE DID IT + HOW YOU CAN',None,820)]),
'tease':([('run','SR','push',1,{'sty':'e'})],[('big',0,'10:00','THE MINUTES THAT CHANGED IT ALL'),('pill',1)]),
'goatq':G('poll',m='excite'),
'title':G('title'),
'top':([('run','SW','panF',1,{'sty':'e'})],[('card',1,'MOST SPRINTERS WIN WITH THE START',None),('stamp',2,'SHE WINS AT THE END',(255,106,0)),('card',3,'TOP SPEED · HELD LONGER',None,820)]),
'pass':G('pass'),
'paris':([('run','R3','push',1,{})],[('stat',0,'PARIS 2024',['100m SILVER · 10.87','IN THE RAIN','ANCHORED RELAY TO GOLD'],'R')]),
'fast':([('run','FT','push',1,{'rate':.35})],[('contact',1,'QUICK GROUND CONTACTS'),('stamp',3,'HOT LAVA',(255,60,50))]),
'drill1':([('run','S','push',1,{'rate':.5})],[('list',1,'DRILL 1: FAST LEGS',[(2,'JOG, THEN CYCLE ONE LEG'),(2,'AS FAST AS YOU CAN, 3 STEPS'),(4,'4 REPS EACH LEG')])]),
'drill1b':([('run','SW','panF',1,{'sty':'e'})],[('fly',0)]),
'drill1c':([('run','HO','push',1,{'rot':R})],[('list',0,'FLYING 30s',[(0,'3–4 REPS'),(0,'FULL REST'),(1,'WALK BACK'),(2,'FRESH LEGS ONLY')])]),
'rem1':([('run','HO','push',1,{'rot':R,'rate':.6})],[('pill',0)]),
'ncaa':G('career',m=0),
'trials':G('career',m=1),
'low':([('run','SW','panF',1,{'rate':.5})],[('card',0,'2022: ROUGH YEAR',None),('stamp',2,'"SHE\'S DONE"',(255,60,50))]),
'low2':([('run','HEAD','push',1,{'rate':.5})],[('xlist',0,[(0,'ROASTED ONLINE'),(1,'EVERYONE WAITING FOR HER TO LOSE')])]),
'better':G('quote2'),
'style':([('run','F3','push',1,{'rate':.5})],[('xlist',1,[(1,'THE HAIR'),(1,'THE NAILS'),(1,'THE ENERGY')],{'end':2}),('stamp',2,'BE YOURSELF + BE FAST',(255,106,0))]),
'commentq':G('poll',m='comeback'),
'science':G('formula'),
'arms':([('run','HO','push',1,{'rate':.5})],[('tag',1,'wr1','HIP TO CHIN',260,-160),('stamp',3,'LEGS FOLLOW ARMS',(255,106,0))]),
'tall':([('run','SR','push',1,{'sty':'e'})],[('hline',1,'hip1','HIPS HIGH'),('stamp',2,'HIPS DROP = SPEED DROPS',(255,60,50))]),
'relax':([('run','HEAD','push',1,{'rate':.5})],[('tag',0,'head','LOOSE FACE',-330,-80),('card',1,'TIGHT FACE = SLOW LEGS',None,820),('stamp',2,'RELAX TO GO FAST',(40,170,80))]),
'start':([('set','SF3','push',.4,{}),('drv','SL',None,.6,{'rate':.5})],[('card',1,'HER ONE WEAKNESS: THE START',None),('stat',3,'TRAINING PARTNER',['CHRISTIAN COLEMAN','ONE OF THE BEST STARTERS ALIVE'],'R')]),
'drill_start':([('set','SL','push',.4,{}),('drv','SF3',None,.6,{'rate':.6})],[('list',0,'REACTION STARTS',[(1,'PARTNER CLAPS, YOU GO'),(2,'10 m'),(3,'8 REPS')])]),
'drill2':([('run','S','push',1,{'rate':.5})],[('list',1,'DRILL 2: WICKET RUNS',[(2,'MINI HURDLES / CONES'),(2,'~6 FEET APART'),(3,'RUN TALL + FAST'),(4,'4–6 REPS')])]),
'drill2b':([('run','SW','panF',1,{})],[('stamp',1,"YOU CAN'T CHEAT THEM",(255,106,0))]),
'drill2c':([('run','SR','push',1,{'sty':'e'})],[('card',0,'START 5–6 FT APART',None),('card',1,'FASTER = MOVE THEM OUT',None,820)]),
'coach':([('run','R3','push',1,{})],[('stat',0,'COACH DENNIS MITCHELL',['FORMER OLYMPIC SPRINTER','FAST GROUP, SMART TRAINING'],'R')]),
'group':([('run','HO','push',1,{'rot':R})],[('list',0,'THE GROUP RULES',[(1,'RUN FAST'),(2,'REST A LOT'),(3,'DO IT AGAIN')]),('stamp',4,'NO JUNK MILES',(255,60,50))]),
'week':G('week'),
'lift':([('run','HO','push',1,{'rot':R,'rate':.6})],[('list',0,'WEIGHT ROOM',[(0,'POWER, NOT SIZE'),(1,'SQUATS · CLEANS · JUMPS'),(2,'MOVE FAST'),(3,'NOT BODYBUILDING')])]),
'se':([('run','SW','panF',1,{})],[('card',0,'SPEED ENDURANCE = HOLD IT',None),('list',1,'SPEED ENDURANCE',[(1,'120s + 150s'),(1,'95%'),(1,'LONG REST')])]),
'mind':([('run','HEAD','push',1,{'rate':.5})],[('card',1,'BLOCK OUT THE NOISE',None),('stamp',2,'EYES IN YOUR LANE',(255,106,0))]),
'drill3':([('run','R3','push',1,{})],[('list',0,'DRILL 3: 150s',[(1,'3 × 150 m @ ~90%'),(2,'8–10 MIN REST'),(3,'RELAXED AT THE END')])]),
'se2':([('run','SW','panF',1,{'rate':.6})],[('card',0,'LAST 30 m FALLS APART?',None),('stamp',1,'SLOW DOWN A LITTLE',(255,106,0))]),
'hotq':G('hottake'),
'rem2':([('run','HO','push',1,{'rot':R})],[('pill',0)]),
'plan':([('run','SW','panF',1,{})],[('list',0,"YOUR SHA'CARRI PLAN",[(1,'FAST LEGS + FLYING 30s'),(2,'WICKET RUNS'),(3,'150s')])]),
'sample':([('run','S','push',1,{'rate':.5})],[('list',0,'TOP SPEED DAY',[(1,'WARM UP'),(2,'FAST LEG DRILLS'),(3,'3 FLYING 30s'),(4,'2 WICKET RUNS'),(5,'UNDER 1 HOUR')])]),
'cues':G('cues'),
'film':([('run','S','push',1,{'rate':.5})],[('phone',0),('card',1,'CHECK THE LAST 40 m',None,820)]),
'check':([('run','HO','push',1,{'rot':R})],[('big',0,'1','THING PER WEEK'),('stamp',2,'YOU WILL SEE WHY',(255,106,0))]),
'secret':G('clock'),
'ten':G('onething',m=0),
'ten2':([('set','SF3','push',1,{})],[('big',0,'10 MIN','SHORTER THAN YOUR WARM-UP')]),
'final':G('onething',m=1),
'lane9':([('run','SW','panF',1,{'sty':'e'})],[('card',0,'LANE 9: WAY OUT ON THE EDGE',None),('stamp',2,'RAN HER OWN RACE',(255,106,0))]),
'payoff':([('run','F3','push',1,{'rate':.5})],[('xlist',1,[(1,"DON'T FIX EVERYTHING")],{'end':2}),('big',2,'1','WEAK SPOT AT A TIME'),('card',3,'ONE THING, EVERY WEEK',None,820)]),
'recap':([('run','SW','panF',.5,{}),('run','F3','push',.5,{})],[('recap',1)]),
'cta':G('cta'),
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
        c0,l0,fv0=mv(cam,None); c1,l1,fv1=mv(cam,mvv) if mvv else (c0,l0,fv0)
        lx=ex.get('lx',0); rate=ex.get('rate',1); sty=ex.get('sty','n'); lk=LOOK.get(b['part'],('or','r'))
        n=f1-f0
        for k in range(n):
            u=eio(k/max(1,n-1)) if n>1 else 0
            c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u; l=[l[0],l[1],l[2]+lx]; c=[c[0],c[1],c[2]+lx]
            tl=k/FPS*rate
            st={'f':f0+k,'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':1,'size':[1920,1080],'pr':1,'nobk':1,'look2':lk[0],'tlook':lk[1]}
            if mode=='run':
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
