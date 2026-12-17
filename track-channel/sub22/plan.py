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
LOOK={'P2':('bl','b'),'P5':('pu','r'),'P7':('gr','g'),'P9':('pu','r')}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
R=-9  # lean into the curve, seen head-on (image roll)
B={
'hook':([('run','F3','S',1,{'rate':.45})],[('big',0,'22.5','YOU THINK YOU NEED TO RUN HARDER'),('stamp',1,'WRONG',(255,60,50))]),
'leaks':([('run','SW','push',1,{})],[('leaks',1)]),
'lyles_tease':([('run','HO','push',.55,{'rot':R}),('run','S','panF',.45,{'rate':.5})],[('stat',0,'NOAH LYLES',['4× WORLD 200m CHAMP','19.31 AMERICAN RECORD','KILLER LAST 50 m'],'R'),('stamp',1,'STAY FOR THIS',(255,106,0))]),
'title':([('gfx','title',None,1,{})],[]),
'speed':([('gfx','speedo',None,1,{})],[]),
'double':([('gfx','double',None,1,{})],[]),
'need':([('run','SR','push',1,{'sty':'e'})],[('big',0,'10.9','100m SPEED YOU NEED'),('stamp',1,'OR DON\'T SLOW DOWN',(255,106,0))]),
'splits':([('gfx','splits',None,1,{})],[]),
'hand':([('gfx','watch2',None,1,{})],[]),
'curve_why':([('run','HO','push',1,{'rot':R})],[('card',0,'WHY IS THE CURVE SLOWER?',None)]),
'chang':([('gfx','chang',None,1,{})],[]),
'churchill':([('gfx','churchill',None,1,{})],[]),
'lanes':([('gfx','lanes',None,1,{})],[]),
'force':([('gfx','curvemap',None,1,{'m':'force'})],[]),
'lean':([('run','HO','push',.5,{'rot':R}),('run','R3',None,.5,{'rot':-R})],[('card',0,'LEAN FROM THE ANKLES',None),('stamp',1,'NOT THE WAIST',(255,60,50))]),
'line':([('gfx','curvemap',None,1,{'m':'line'})],[]),
'arms':([('run','HO','push',1,{'rot':R,'rate':.5})],[('list',0,'CURVE ARMS',[(1,'RIGHT ARM: A LITTLE ACROSS'),(2,'LEFT ARM: TIGHT TO YOUR SIDE'),(3,'= HELPS YOU TURN')])]),
'feet':([('run','FT','push',1,{'rate':.35})],[('card',0,'PUSH THE TRACK AWAY TO THE RIGHT',None),('list',1,'TWO JOBS',[(1,'LEFT LEG: HOLDS THE CURVE'),(1,'RIGHT LEG: DRIVES FORWARD')])]),
'eyes':([('run','HEAD','push',1,{'rate':.5})],[('tag',0,'head','EYES 10–15 m AHEAD',-330,-80),('card',2,'BODY GOES WHERE EYES GO',None)]),
'curve_drill':([('run','R3','push',1,{'rot':-R})],[('list',1,'CURVE RUNS',[(1,'60–80 m ON THE BEND'),(1,'95% EFFORT'),(1,'FULL REST'),(2,'LANE 1 AND LANE 8')])]),
'blocks':([('gfx','stagger',None,1,{'m':'blocks'})],[]),
'drive':([('drv','SLW',None,.6,{'rate':.32}),('drv','SF3','push',.4,{'rate':.38})],[('card',0,'DRIVE 20–30 m',None),('tag',1,'an-1','PUSH BACK',-200,-220)]),
'stagger':([('gfx','stagger',None,1,{'m':'stagger'})],[]),
'react':([('set','SF3','push',.4,{}),('drv','SL',None,.6,{'rate':.45})],[('card',1,'SLOW START: −0.1 s',None),('stamp',2,'DYING: −1.0 s',(255,60,50))]),
'spencer':([('gfx','energy',None,1,{})],[]),
'tank':([('gfx','tank',None,1,{})],[]),
'fastrelax':([('run','HO','push',1,{'rot':R,'rate':.6})],[('big',1,'95%','FAST BUT RELAXED'),('card',2,'HIT YOUR SPEED, THEN FLOAT',None,820)]),
'float':([('run','HEAD',None,1,{'rate':.5})],[('stat',1,'FLOAT =',['SAME SPEED','LESS EFFORT','LOOSE FACE + HANDS'],'R')]),
'slingshot':([('gfx','curvemap',None,1,{'m':'sling'})],[]),
'last50':([('run','S','push',.5,{'rate':.5}),('run','SW',None,.5,{'rate':.5})],[('xlist',1,[(1,'KNEES DROP'),(2,'ARMS GO WILD'),(3,'LEANING BACK')]),('hline',4,'hip1','STAY TALL')]),
'bolt':([('gfx','records',None,1,{'m':0})],[]),
'johnson':([('gfx','records',None,1,{'m':1})],[]),
'lyles':([('run','SR','push',1,{'sty':'e'})],[('stat',0,'NOAH LYLES',['200m BEST: 19.31','AMERICAN RECORD','TOKYO 2025: 19.52','4 WORLD TITLES IN A ROW'],'R')]),
'lyles_how':([('gfx','lyles22',None,1,{})],[]),
'felix':([('run','SW','panF',1,{'sty':'e'})],[('stat',0,'ALLYSON FELIX',['3× WORLD 200m CHAMP','OLYMPIC 200m GOLD · 2012','SMOOTH + RELAXED'],'R')]),
'speeddays':([('gfx','week',None,1,{})],[]),
'se':([('run','R3','push',1,{})],[('list',0,'SPEED ENDURANCE',[(1,'150s OR 200s'),(1,'95% EFFORT'),(1,'8–10 MIN REST'),(2,'STOPS THE DYING')])]),
'special':([('run','SW','panF',1,{})],[('big',0,'300m','AT RACE PACE'),('stamp',1,'200 FEELS SHORT',(80,230,120))]),
'weights':([('run','L','push',1,{'rate':.4})],[('list',0,'WEIGHT ROOM',[(0,'SQUATS'),(0,'CLEANS'),(0,'SINGLE-LEG WORK'),(1,'STRONG LEFT LEG')])]),
'daybefore':([('set','SL','push',1,{})],[('list',0,'DAY BEFORE',[(0,'SHORT WARM-UP'),(0,'A FEW STRIDES'),(0,'2–3 CURVE STARTS'),(2,'THAT\'S IT')]),('stamp',3,'DON\'T GET TIRED',(255,60,50))]),
'food':([('gfx','food',None,1,{})],[]),
'pack':([('set','SHO','push',1,{})],[('list',0,'PACK THE NIGHT BEFORE',[(0,'SPIKES + RIGHT PINS'),(0,'BIB · WATER · SNACK'),(1,'CHECK HEAT + LANE')])]),
'sleep':([('gfx','sleep',None,1,{})],[]),
'visualize':([('gfx','cuesmap',None,1,{'m':'vis'})],[]),
'warmup':([('set','SL','push',.5,{}),('drv','SF3',None,.5,{'rate':.5})],[('list',0,'RACE DAY WARM-UP',[(0,'30–45 MIN BEFORE'),(1,'DRILLS'),(1,'STRIDES'),(1,'CURVE STARTS')])]),
'cues':([('gfx','cuesmap',None,1,{'m':'cues'})],[]),
'finish':([('run','HO','push',1,{'rate':.5})],[('xlist',0,[(0,'LEANING EARLY'),(0,'LOOKING AT THE GUY NEXT TO YOU')]),('card',1,'RUN 5 m PAST THE LINE',None,820)]),
'recap':([('run','SW','panF',.5,{}),('run','F3','push',.5,{})],[('recap',1)]),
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
