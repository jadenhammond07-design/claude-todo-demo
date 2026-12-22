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
LOOK={'P2':('pu','r'),'P4':('bl','b'),'P5':('gr','g')}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
R=-9
G=lambda name,**ex:([('gfx',name,None,1,ex)],[])
B={
'hook':([('run','S','push',.5,{'rate':.45}),('run','F3','S',.5,{'rate':.5})],[('stamp',0,'YOU ARE HIDING',(255,60,50)),('card',2,'EXPOSURE • SCHOLARSHIPS • TIMES',None,820)]),
'stakes':G('local'),
'tease':([('run','HO','push',1,{'rot':R})],[('big',0,'5','REASONS',{'end':2}),('pill',2)]),
'title':G('title'),
'exp1':([('run','SW','panF',1,{})],[('card',0,'COACHES GO WHERE FAST KIDS ARE',None),('stamp',1,'= INVITATIONALS',(255,106,0))]),
'exp2':([('run','R3','push',1,{})],[('list',0,'YOUR RESULTS GO ONLINE',[(1,'MILESPLIT'),(1,'ATHLETIC.NET'),(2,'COACHES CHECK THE LISTS')])]),
'exp3':([('run','F3','push',1,{'rate':.5})],[('stamp',0,'BIG MEET TIME = REAL TIME',(40,170,80)),('card',1,'TOUGH COMP + GOOD TIMING',None,820)]),
'exp4':([('run','SR','push',1,{'sty':'e'})],[('card',0,'JUNIORS + SENIORS',None),('stamp',1,'RECRUITING LISTS',(255,106,0)),('card',2,'BEST TIMES WHERE THEY WATCH',None,820)]),
'tip1':([('run','HEAD','push',1,{'rate':.5})],[('list',0,'QUICK TIP: FIX YOUR PROFILE',[(1,'NAME + SCHOOL'),(1,'GRAD YEAR'),(1,'EVENTS'),(2,'EASY TO FIND')])]),
'rem1':([('run','HO','push',1,{'rot':R,'rate':.6})],[('card',0,'EVER BEEN SEEN BY A COACH?',None,820),('pill',1)]),
'comp1':([('run','SW','panF',1,{})],[('stamp',0,'WIN BY 10 METERS?',(255,60,50)),('stamp',1,"YOU'RE RUNNING ALONE",(255,106,0))]),
'comp2':G('chase'),
'comp3':([('run','S','push',1,{'rate':.5})],[('stamp',0,'FAST HEATS = FAST TIMES',(40,170,80))]),
'comp5':G('chase'),
'comp4':([('run','HEAD','push',1,{'rate':.5})],[('list',0,'YOU LEARN TO RACE',[(1,'STAY CALM AT 60 m'),(2,"DON'T TIGHTEN UP"),(3,"CAN'T PRACTICE ALONE")])]),
'poll':G('poll2',m='faster'),
'tech1':([('run','R3','push',1,{})],[('card',0,'WATCH THE BEST',None)]),
'tech2':([('run','SW','panF',1,{'sty':'e'})],[('list',0,'WATCH THEIR WARM UP',[(1,'HOW LONG'),(1,'WHAT DRILLS'),(1,'HOW MANY STRIDES'),(2,'YOURS TOO SHORT?')])]),
'tech3':([('set','SR3','push',.5,{}),('drv','SL',None,.5,{'rate':.5})],[('list',0,'WATCH',[(0,'BLOCK SETUP'),(0,'FIRST STEPS'),(1,'JUMP APPROACHES'),(2,'HURDLE RHYTHM')])]),
'tech4':([('run','F3','push',1,{'rate':.5})],[('phone',2),('stamp',2,'TAKE NOTES. TRY IT.',(255,106,0))]),
'rem2':([('run','HO','push',1,{'rot':R})],[('pill',0),('card',1,'STAY WITH ME',None,820)]),
'coach1':([('run','SW','panF',1,{})],[('list',0,'COACHES EVERYWHERE',[(1,'HIGH SCHOOL'),(1,'CLUB'),(1,'COLLEGE')])]),
'coach2':([('run','S','push',1,{'rate':.5})],[('card',0,'A NEW WAY TO SAY IT',None),('stamp',1,'1 NEW CUE CAN FIX A YEAR',(40,170,80))]),
'coach3':([('run','HEAD','push',1,{'rate':.5})],[('list',0,'SAY HI',[(1,'BE POLITE'),(2,'NAME + EVENT'),(2,'SAY THANK YOU')])]),
'coach4':([('run','R3','push',1,{})],[('stamp',0,'CAMPS • CLUBS • SUMMER TEAMS',(255,106,0)),('card',1,'IT STARTS WITH SHOWING UP',None,820)]),
'out1':([('run','HO','push',1,{'rot':R})],[('list',0,'BIG MEETS FEEL DIFFERENT',[(1,'BIG CROWDS'),(1,'LOUD ANNOUNCERS'),(1,'CHECK IN + HEATS'),(1,'RUNS LATE')])]),
'out2':([('set','SF3','push',.5,{}),('drv','SL',None,.5,{'rate':.5})],[('xlist',0,[(0,'1st TIME: SCARY'),(1,'2nd TIME: NORMAL'),(2,'END OF SEASON: CALM')]),('stamp',3,'READY FOR STATES',(40,170,80))]),
'out3':G('bag'),
'funny':([('run','SW','panF',1,{'rate':.6})],[('stamp',0,'MISSED HIS HEAT',(255,60,50)),('card',1,'CONCESSION LINE 🍔',None,820)]),
'get':([('run','F3','push',1,{'rate':.5})],[('list',0,'HOW TO GET IN',[(0,'ASK YOUR COACH'),(1,'SOME NEED A TIME'),(1,'SOME ARE OPEN'),(2,'SUMMER + CLUB MEETS')])]),
'plan1':G('plan'),'plan2':G('plan'),'plan3':G('plan'),'plan4':G('plan'),'plan5':G('plan'),
'myth':([('run','S','push',1,{'rate':.5})],[('big',0,'5','EXCUSES THAT KEEP YOU HOME')]),
'myth1':([('run','SW','panF',1,{'rate':.6})],[('num',0,1,"NOT FAST ENOUGH")]),
'myth2':([('run','HO','push',1,{'rot':-6})],[('num',0,2,'EMBARRASSED')]),
'myth3':([('run','HEAD','push',1,{'rate':.5})],[('num',0,3,'COSTS TOO MUCH')]),
'myth4':([('set','SF3','push',1,{})],[('num',0,4,"I'LL BE NERVOUS")]),
'myth5':([('drv','SL',None,1,{'rate':.5})],[('num',0,5,"WAIT TILL I'M FASTER")]),
'rem3':([('run','HO','push',1,{'rot':R})],[('card',0,'HOW MANY HAVE YOU USED?',None,820),('pill',1)]),
'one':G('onei'),
'one2':([('run','S','push',1,{'rate':.5})],[('stamp',0,'LOSING = FASTEST WAY TO GET BETTER',(40,170,80)),('card',1,'SHOWS WHERE YOU STAND',None,820)]),
'one3':([('run','SW','panF',1,{'sty':'e'})],[('xlist',0,[(0,'RACE KIDS YOU CAN BEAT = STAY THE SAME')]),('stamp',1,'RACE KIDS WHO BEAT YOU = FASTER',(40,170,80))]),
'one4':([('run','R3','push',1,{})],[('stamp',0,'LAST IN A FAST HEAT',(255,106,0)),('stamp',1,'CAN STILL BE A PR',(40,170,80))]),
'recap':([('run','SW','panF',.5,{}),('run','F3','push',.5,{})],[('recap',0)]),
'cta':G('ctai'),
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
