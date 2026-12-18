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
'hook':([('run','F3','S',1,{'rate':.45})],[('big',0,'52.0','YOU THINK YOU NEED TO BE TOUGHER'),('stamp',1,'WRONG',(255,60,50))]),
'leaks':([('run','SW','push',1,{})],[('card',0,'YOU LOSE IT WAY BEFORE THE LAST 100',None,820),('leaks',1)]),
'tease':([('run','HO','push',.55,{'rot':R}),('run','S','panF',.45,{'rate':.5})],[('stat',0,'WAYDE VAN NIEKERK',['WORLD RECORD · 43.03','RIO 2016','FROM LANE 8'],'R'),('stamp',1,'STAY FOR THIS',(255,106,0))]),
'hardest':G('poll',m='hardest'),
'title':G('title'),
'speed':G('speedo4'),
'double':G('double4'),
'need':([('run','SR','push',1,{'sty':'e'})],[('big',0,'23.0','200m SPEED YOU NEED'),('stamp',1,'NO PLAN WILL SAVE YOU',(255,60,50))]),
'splits':G('splits4'),
'diff':([('run','SW','panF',1,{'sty':'e'})],[('big',0,'+2 s','SECOND 200 IS SLOWER'),('card',1,'EVERYBODY SLOWS DOWN',None,820),('stamp',2,'WINNER SLOWS DOWN LEAST',(40,170,80))]),
'hand':G('watch4'),
'spencer':G('energy4'),
'sprintq':G('poll',m='sprint'),
'tank':G('tank4'),
'burn':([('run','HEAD','push',1,{'rate':.5})],[('card',0,'THE 300m BURN',None),('xlist',1,[(1,'LEGS LIKE CONCRETE'),(2,'ARMS GET SHORT'),(3,'FACE TIGHTENS')])]),
'hanon':G('hanon'),
'plan':G('planmap',m='plan'),
'p1':([('set','SF3','push',.3,{}),('drv','SL',None,.7,{'rate':.5})],[('card',0,'FIRST 100: ATTACK',None),('tag',1,'an-1','DRIVE OUT',-220,-220)]),
'p2':([('run','HO','push',1,{'rot':R,'rate':.6})],[('big',1,'95%','FLOAT'),('stat',2,'FLOAT =',['LOOSE FACE','LOOSE HANDS','SAME SPEED, LESS EFFORT'],'R')]),
'p3':G('planmap',m='seg3'),
'p4':([('run','S','push',1,{'rate':.5})],[('card',0,'LAST 100: FINISH',None),('hline',1,'hip1','RUN TALL')]),
'fastq':G('poll',m='fast'),
'even':G('pace'),
'tieup':([('run','S','push',.5,{'rate':.5}),('run','SW',None,.5,{'rate':.5})],[('card',0,'TYING UP AT 300 m',None,820),('xlist',1,[(1,'SHOULDERS RISE'),(2,'ARMS GET SHORT'),(3,'KNEES DROP'),(4,'LEANING BACK')])]),
'arms':([('run','HO','push',1,{'rate':.5})],[('card',0,'FIX THE ARMS FIRST',None),('tag',1,'wr1','LEGS FOLLOW ARMS',260,-160),('stamp',2,'ELBOWS BACK',(255,106,0))]),
'tall':([('run','SR','push',1,{'sty':'e'})],[('hline',0,'hip1','HIPS HIGH'),('card',1,'EYES ON THE FINISH',None,820),('stamp',2,'NOT THE GUY NEXT TO YOU',(255,60,50))]),
'face':([('run','HEAD','push',1,{'rate':.5})],[('tag',0,'head','LOOSE JAW',-330,-80),('card',1,'TIGHT JAW = TIGHT SHOULDERS',None,820),('stamp',2,'SMILE?',(255,106,0))]),
'johnson':G('records4',m=0),
'wayde':G('records4',m=1),
'blind':G('lane8'),
'laneq':G('poll',m='lane'),
'week':G('week4'),
'se':([('run','R3','push',1,{})],[('list',0,'RACE PACE DAY',[(0,'2–3 × 300 m'),(0,'GOAL PACE'),(0,'10 MIN REST'),(1,'HOLD SPEED WHILE IT HURTS')])]),
'tempo':([('run','SW','panF',1,{})],[('list',0,'TEMPO DAY',[(0,'10–12 × 100 m'),(0,'≈ 70% EFFORT'),(0,'WALK BACK'),(2,'BUILDS THE ENGINE')]),('stamp',1,'BORING? YES.',(90,90,100))]),
'controversy':G('hottake'),
'daybefore':([('set','SL','push',1,{})],[('list',0,'DAY BEFORE',[(0,'A FEW STRIDES'),(0,'2 × 150 m AT RACE FEEL'),(1,"THAT'S IT")]),('stamp',2,"DON'T GET TIRED",(255,60,50))]),
'sleep':G('sleep'),
'warmup':([('set','SL','push',.5,{}),('drv','SF3',None,.5,{'rate':.5})],[('list',0,'RACE DAY WARM-UP',[(0,'30–45 MIN BEFORE'),(1,'DRILLS'),(1,'STRIDES'),(1,'1–2 STARTS')])]),
'cues':G('planmap',m='cues'),
'm1':([('run','HO','push',1,{'rot':R})],[('num',0,1,'FIRST 200 ALL OUT')]),
'm2':([('run','SW','panF',1,{})],[('num',0,2,'ASLEEP ON THE BACK')]),
'm3':([('run','HEAD','push',1,{'rate':.5})],[('num',0,3,'WATCHING OTHER LANES')]),
'm4':([('run','S','push',1,{'rate':.5})],[('num',0,4,'LEANING TOO EARLY')]),
'recap':([('run','SW','panF',.5,{}),('run','F3','push',.5,{})],[('recap',1)]),
'cta':G('cta4'),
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
