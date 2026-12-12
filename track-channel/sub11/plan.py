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
LOOK={'P4':('bl','b'),'P5':('pu','r'),'P7':('gr','g'),'BONUS':('pu','r')}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
# ---------------- beat specs: shots [(mode, cam, move, frac, extra)], overlays [(type, start, ...)] ----------------
# start: int = sentence index, float = seconds into the beat
B={
'hook':([('run','F3','S',1,{'rate':.45})],[('big',0,'11.2','YOU THINK YOU NEED MORE SPEED'),('stamp',1,'WRONG',(255,60,50))]),
'leaks':([('run','SW','push',1,{})],[('leaks',0)]),
'lyles_tease':([('run','HO','push',.55,{}),('run','S','panF',.45,{'rate':.5})],[('stat',0,'NOAH LYLES',['WORST START IN THE FINAL','STILL WON OLYMPIC GOLD'],'R'),('stamp',1,'STAY FOR THIS',(255,106,0))]),
'bonus_tease':([('run','R3','F3',1,{})],[('card',0,'BONUS ROUND','5 MISTAKES YOU\'RE MAKING')]),
'title':([('gfx','title',None,1,{})],[]),
'speed':([('gfx','speedo',None,1,{})],[]),
'closer':([('gfx','closer',None,1,{})],[]),
'hand':([('gfx','watch',None,1,{})],[]),
'hand_add':([('gfx','watch2',None,1,{})],[]),
'splits':([('gfx','splits',None,1,{})],[]),
'wind':([('gfx','wind',None,1,{})],[]),
'wind_joke':([('run','L','push',1,{'lx':.0})],[('stamp',0,'WINDY PR?',(90,220,255))]),
'mini_P1':([('set','SL','push',1,{})],[('next',0,'THE START')]),
'react':([('gfx','react',None,1,{})],[]),
'gun':([('set','SHO','push',.5,{}),('set','SF3','push',.5,{})],[('tag',2,'head','EYES DOWN',-260,-120),('tag',2,'tip1','WEIGHT ON HANDS',260,-160),('card',1,'RELAX IN SET',None)]),
'bolt_react':([('run','S','push',1,{'sty':'e','lx':.9})],[('stat',0,'USAIN BOLT · 9.58',['REACTION: 0.146 s','NOT EVEN FAST','WON ANYWAY'],'R')]),
'blocks':([('set','SL','push',.3,{}),('set','SL',None,.7,{})],[('card',1,'THE FIRST PUSH',None),('arc',3,'F','~90°'),('arc',4,'R','120–135°'),('tag',5,'hip1','HIPS ABOVE SHOULDERS',-300,-170)]),
'tall':([('run','SR','push',1,{'sty':'e'})],[('stat',1,'USAIN BOLT',['6\'5" TALL','SCOLIOSIS (CURVED SPINE)','BUILT A STRONG CORE + BACK'],'R'),('stamp',4,'NO EXCUSES',(255,106,0))]),
'drive':([('drv','SLW',None,.62,{'rate':.32}),('drv','SF3','push',.38,{'rate':.38})],[('tag',0.6,'an-1','PUSH BOTH FEET',-200,-220),('tag',1,'wr1','BIG PUNCHES',260,-150)]),
'toaster':([('drv','SL',None,1,{'rate':.4})],[('stamp',0,'THAT\'S WHY YOU GOT ROLLED',(255,60,50)),('stamp',1,'WE FIX THAT',(80,230,120))]),
'mini_P2':([('drv','SHO','push',1,{'rate':.4})],[('next',0,'ACCELERATION')]),
'plane':([('drv','SLW',None,1,{'rate':.3})],[('lean',0,'PLANE, NOT ROCKET')]),
'shins':([('drv','SL','push',1,{'rate':.3})],[('shin',0,'SHINS = BODY LEAN'),('card',1,'PUSH BACK, NOT OUT',None)]),
'coleman':([('drv','SF3',None,.45,{'rate':.4}),('run','SR','push',.55,{})],[('stat',0,'CHRISTIAN COLEMAN',['60m WORLD RECORD','6.34 (2018)','KING OF ACCELERATION'],'R')]),
'short':([('run','F3','push',1,{})],[('ruler',0,'~5\'9"')]),
'anthony':([('drv','SR3','push',.5,{'rate':.4}),('run','SR','push',.5,{})],[('stat',0,'JORDAN ANTHONY',['WORLD INDOOR 60m GOLD','6.41 (2026)','EX-FOOTBALL WIDE RECEIVER'],'R')]),
'wall':([('drv','SLW',None,1,{'rate':.25})],[('list',1,'WALL DRIVES',[(2,'HANDS ON WALL, BODY LEANING'),(2,'KNEE UP, STOMP DOWN'),(3,'3 SETS × 10')])]),
'standup':([('drv','SL',None,1,{'rate':.45})],[('stamp',0,'STOOD UP = DRIVE GONE',(255,60,50)),('card',1,'STAY PATIENT',None)]),
'filmit':([('drv','SLW',None,1,{'rate':.4})],[('phone',1),('tag',2,'head','HEAD',-200,-120),('tag',2,'hip1','HIPS',220,-120)]),
'mini_P3':([('run','SW','push',1,{})],[('next',0,'TOP SPEED')]),
'harvard':([('gfx','harvard',None,1,{})],[]),
'force':([('run','L','push',1,{'rate':.25})],[('contact',1,'< 0.10 s ON THE GROUND'),('card',3,'SEVERAL × BODYWEIGHT',None,280)]),
'stomp':([('run','S',None,.5,{'rate':.4}),('run','SW','push',.5,{'rate':.4})],[('card',1,'HIT THE GROUND HARDER',None),('vline',4,'FOOT UNDER HIPS')]),
'posture':([('run','S','push',1,{'rate':.5})],[('hline',0,'hip1','HIPS HIGH'),('card',2,'SQUEEZE YOUR GLUTES',None)]),
'pogo':([('run','FT',None,1,{'rate':.3})],[('tag',0,'toe1','TOES UP',260,-160),('tag',1,'an1','STIFF ANKLE',-260,-200)]),
'drills2':([('run','SR','push',1,{'rate':.6})],[('list',0,'TOP SPEED DRILLS',[(1,'A-SKIPS'),(2,'B-SKIPS'),(3,'STRAIGHT-LEG BOUNDS'),(4,'LAND UNDER YOUR HIPS')])]),
'bolt_steps':([('gfx','steps',None,1,{})],[]),
'flipflop':([('run','FT','push',1,{'rate':.35})],[('stamp',1,'STUCK AT 11.3',(255,60,50))]),
'mini_P4':([('run','HO','push',1,{})],[('next',0,'ARMS + RELAX')]),
'arms':([('run','S','push',.5,{'rate':.5}),('run','F3',None,.5,{'rate':.5})],[('trail',2,'wr1','CHEEK → HIP POCKET')]),
'sandwich':([('run','HO','push',1,{'rate':.45})],[('xbody',1),('stamp',1,'NO SANDWICH ARMS',(255,60,50))]),
'relax':([('run','HEAD',None,1,{'rate':.5})],[('stat',1,'COACH BUD WINTER',['LOOSE FACE','LOOSE HANDS','LOOSE JAW'],'R'),('card',5,'TENSION IS A BRAKE',None)]),
'cheeks':([('run','HEAD','push',1,{'sty':'e','rate':.25})],[('tag',1,'head','CHEEKS FLAPPING = RELAXED',-330,-60)]),
'teeth':([('run','F3','push',1,{})],[('stamp',1,'SMILE IF YOU HAVE TO',(255,106,0))]),
'mini_P5':([('run','R3',None,1,{})],[('next',0,'DON\'T DIE')]),
'decel':([('gfx','decel',None,1,{})],[]),
'lyles':([('gfx','race',None,1,{'phase':0})],[]),
'lyles2':([('run','SR','push',1,{'sty':'e'})],[('stat',0,'NOAH LYLES',['200m: 19.31','AMERICAN RECORD','TOP END = UNREAL'],'R')]),
'lyles_win':([('gfx','race',None,1,{'phase':1})],[]),
'lewis':([('run','SW','panF',1,{})],[('stat',0,'CARL LEWIS',['BEHIND AT HALFWAY','PASSED EVERYONE LATE'],'R')]),
'kerley':([('gfx','kerley',None,1,{})],[]),
'kerley2':([('run','S','push',1,{})],[('card',0,'400m ENGINE = NO DYING',None)]),
'fix':([('run','R3','F3',1,{})],[('xlist',1,[(1,'LEANING EARLY'),(2,'REACHING FOR THE LINE'),(3,'LOOKING AT THE GUY NEXT TO YOU')])]),
'dusted':([('run','HO','push',1,{'rate':.5})],[('stamp',0,'THAT\'S WHY YOU GOT DUSTED',(255,60,50)),('card',1,'RUN THROUGH THE LINE',None)]),
'mini_P6':([('run','SW','push',1,{})],[('next',0,'BUILD THE ENGINE')]),
'accels':([('drv','SLW',None,.5,{'rate':.5}),('run','SR','push',.5,{})],[('list',1,'ACCELERATIONS',[(1,'10–30 m'),(1,'3–5 MIN REST'),(2,'FULL REST'),(3,'SPEED ≠ CARDIO')])]),
'flys':([('run','SW','panF',1,{})],[('fly',1)]),
'weights':([('run','L','push',1,{'rate':.4})],[('list',0,'WEIGHT ROOM',[(0,'SQUATS'),(0,'HANG CLEANS'),(1,'FORCE = SPEED')])]),
'plyos':([('run','FT',None,1,{'rate':.4})],[('list',0,'PLYOS',[(1,'BOUNDS'),(2,'HURDLE HOPS'),(3,'SINGLE-LEG HOPS')])]),
'powell':([('gfx','powell',None,1,{})],[]),
'skill':([('run','SR','push',1,{})],[('card',2,'10 GREAT REPS > 30 TIRED ONES',None)]),
'puke':([('run','R3','push',1,{})],[('stamp',2,'THAT\'S PUNISHMENT',(255,60,50)),('card',3,'QUALITY > QUANTITY',None)]),
'mini_P7':([('run','HO','push',1,{})],[('next',0,'RACE DAY')]),
'sleep':([('gfx','sleep',None,1,{})],[]),
'lyles_asthma':([('run','SR','push',1,{'sty':'e'})],[('stat',1,'NOAH LYLES',['HAS ASTHMA','TALKS ABOUT IT OPENLY','OLYMPIC CHAMPION'],'R')]),
'nuggets':([('gfx','nuggets',None,1,{})],[]),
'warmup':([('set','SL','push',.5,{}),('drv','SF3',None,.5,{'rate':.5})],[('list',0,'RACE DAY WARM-UP',[(0,'30–45 MIN'),(1,'DRILLS'),(1,'STRIDES'),(1,'BLOCK STARTS'),(3,'NO RUSTY SPIKES')])]),
'night':([('set','SHO','push',1,{})],[('list',1,'NIGHT BEFORE',[(1,'SPIKES · BIB · WATER'),(2,'NO 3 AM GAMES'),(3,'BED')])]),
'cue':([('set','SL','push',.6,{}),('drv','SLW',None,.4,{'rate':.6})],[('card',0,'SLOW BREATH · LOOSE SHOULDERS',None),('big',2,'PUSH.',None)]),
'm1':([('set','SF3','push',1,{})],[('num',0,1,'MOVING AFTER "SET"')]),
'm2':([('run','HO','push',1,{})],[('num',0,2,'WATCHING THE CLOCK')]),
'm3':([('run','S','push',1,{})],[('num',0,3,'LONG STATIC STRETCHES')]),
'm4':([('run','FT','push',1,{'rate':.5})],[('num',0,4,'BRAND-NEW SPIKES')]),
'm5':([('run','R3','push',1,{})],[('num',0,5,'CELEBRATING EARLY')]),
'recap':([('run','SW','panF',.5,{}),('run','F3','push',.5,{})],[('recap',1)]),
'date':([('run','S','push',1,{'rate':.4})],[('big',1,'IT\'S A DATE.',None)]),
'cta':([('gfx','cta',None,1,{})],[]),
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
