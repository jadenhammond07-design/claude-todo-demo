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
'hook':([('drv','SL',None,.45,{'rate':.6}),('run','F3','S',.55,{'rate':.45})],[('big',0,"5'8\"",'FIVE FOOT EIGHT',{'end':1}),('big',1,'31','YEARS OLD',{'end':2}),('stamp',2,"FASTER THAN BOLT'S WR",(255,106,0))]),
'who':([('run','SW','push',1,{})],[('stat',0,'SU BINGTIAN',['9.83 · ASIAN RECORD','TOKYO 2021 SEMIFINAL','1st ASIAN-BORN FINALIST IN 89 YRS'],'R')]),
'how':([('run','HO','push',1,{'rot':R})],[('xlist',0,[(0,'NOT THE TALLEST'),(1,'NOT THE YOUNGEST')],{'end':2}),('stamp',2,'ELITE STARTER',(255,106,0)),('card',3,'HOW HE DID IT + HOW YOU CAN',None,820)]),
'tease':([('set','SF3','push',1,{})],[('xlist',1,[(1,'NOT A DRILL'),(2,'NOT A LIFT')],{'end':3}),('big',3,'???','THE BIGGEST SECRET'),('pill',4)]),
'goatq':G('poll',m='goat'),
'title':G('title'),
'split':G('split60'),
'lead':([('run','SW','panF',1,{})],[('card',0,'WIN THE FIRST 60',None),('stamp',1,'EVERYONE ELSE CHASES',(255,60,50))]),
'low':([('set','SF3','push',.25,{}),('drv','SL',None,.75,{'rate':.35})],[('tag',1,'head','HEAD DOWN',-300,-170),('tag',3,'wr1','HANDS LOW',260,-90),('card',4,'LIKE PUSHING A CAR',None,820)]),
'rise':([('drv','SLW',None,1,{'rate':.3})],[('stamp',0,"DON'T POP UP",(255,60,50),{'end':1}),('lean',1,'RISE SLOWLY · ~30 m')]),
'steps':([('drv','SF3',None,.5,{'rate':.6}),('run','SR','push',.5,{'sty':'e'})],[('card',0,'SHORT, VIOLENT STEPS',None),('stamp',3,'LIKE RUNNING UPSTAIRS',(255,106,0))]),
'drill1':([('drv','S',None,1,{'rate':.4})],[('list',1,'DRILL 1: WALL DRIVES',[(2,'45° LEAN INTO A WALL'),(2,'HEAD-TO-HEEL STRAIGHT'),(3,'SWITCH KNEES FAST'),(4,'3 × 10')])]),
'drill1b':([('drv','SL',None,1,{'rate':.5})],[('lean',1,'ONE STRAIGHT LINE'),('stamp',2,'THE SU SHAPE',(255,106,0))]),
'rem1':([('run','HO','push',1,{'rot':R})],[('pill',0)]),
'push':G('physics'),
'shin':([('drv','SL',None,1,{'rate':.4})],[('shin',1,'SHIN ANGLE = BODY ANGLE'),('stamp',2,'LIKE AN ARROW',(255,106,0))]),
'hands':([('drv','SF3',None,1,{'rate':.45})],[('tag',0,'wr1','LOW HANDS, DRIVE BACK',260,-120),('stamp',1,'HANDS UP = BODY UP',(255,60,50))]),
'eyes':([('drv','SHO',None,1,{'rate':.4})],[('tag',0,'head','EYES A FEW METERS AHEAD',-340,-150),('stamp',1,'LOOK UP = HIPS STOP',(255,60,50))]),
'drill2':([('drv','SR3',None,1,{'rate':.4})],[('list',0,'DRILL 2: SLED PUSH / PULL',[(2,'10–20 m'),(2,'HEAVY ENOUGH TO STAY LOW'),(3,'4–6 REPS · FULL REST')])]),
'drill2b':([('run','SW','panF',1,{'rate':.6})],[('card',0,'NO SLED? USE A BAND',None),('stamp',3,'FEEL IT IN 2 STEPS',(255,106,0))]),
'popq':G('poll',m='pop'),
'legend':([('run','F3','push',1,{'rate':.5})],[('card',0,'HOW CRAZY HIS CAREER IS',None)]),
'sub10':G('career',m=0),
'indoor':G('career',m=1),
'tokyo':G('career',m=2),
'final':([('run','SW','panF',1,{})],[('big',0,'6th','OLYMPIC FINAL'),('card',1,'EVERYONE SAW THAT START',None,820)]),
'age':G('age'),
'legendq':G('poll',m='legend'),
'coach':([('run','R3','push',1,{})],[('stat',0,'COACH RANDY HUNTINGTON',['FROM ~2017','AMERICAN COACH','SU GOT FASTER IN HIS LATE 20s'],'R')]),
'cycle':G('cycle'),
'ankle':([('run','S','push',1,{'rate':.4})],[('contact',0,'STRONG, STIFF ANKLES'),('stamp',2,'POGO STICK',(255,106,0))]),
'lift':([('run','HO','push',1,{'rot':R,'rate':.6})],[('list',0,'WEIGHT ROOM',[(0,'POWER, NOT SIZE'),(1,'SQUATS + CLEANS'),(1,'LOW REPS'),(1,'MOVE THE BAR FAST')])]),
'drill3':([('run','FT','push',1,{'rate':.35})],[('list',1,'DRILL 3: POGO HOPS',[(2,'BALLS OF YOUR FEET'),(2,'KNEES ALMOST STRAIGHT'),(3,'3 × 20'),(4,'THEN SINGLE LEG')])]),
'smart':G('quote'),
'recover':([('run','SW','panF',1,{'rate':.6})],[('list',0,'RECOVERY IS THE PLAN',[(1,'SLEEP'),(1,'FOOD'),(1,'EASY DAYS')])]),
'prof':G('paper'),
'rem2':([('run','HO','push',1,{'rot':R})],[('pill',0)]),
'week':G('week'),
'starts':([('set','SF3','push',.3,{}),('drv','SL',None,.7,{'rate':.55})],[('list',0,'START DAY',[(1,'6–8 STARTS'),(1,'10–30 m'),(1,'FULL REST'),(2,'QUALITY > QUANTITY')])]),
'fall':([('run','SW','push',1,{'rate':.6})],[('list',1,'NO BLOCKS? FALLING STARTS',[(2,'STAND TALL'),(2,'LEAN TILL YOU FALL'),(2,'EXPLODE 20 m'),(3,'SAME LOW SHAPE')])]),
'cues':G('cues'),
'film':([('drv','SF3',None,1,{'rate':.5})],[('phone',0),('card',1,'CHECK YOUR FIRST 3 STEPS',None,820)]),
'hotq':G('hottake'),
'secret':G('feet'),
'worse':G('curve',m=0),
'walk':([('set','SL','push',1,{})],[('card',1,'PRACTICED HIS START WHILE WALKING',None),('stamp',1,'...AND THOUGHT ABOUT IT AT NIGHT',(255,106,0))]),
'walk2':([('drv','SL',None,1,{'rate':.5})],[('big',1,'1000s','OF REPS')]),
'payoff':G('curve',m=1),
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
