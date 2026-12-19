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
'hook':([('run','S','push',.5,{'rate':.45}),('run','F3','S',.5,{'rate':.5})],[('big',0,'10','SPRINT MISTAKES'),('stamp',1,'YOU MAKE 3+',(255,60,50))]),
'stakes':([('run','SW','panF',1,{})],[('card',1,'DROP TENTHS. SAME STRENGTH.',None),('xlist',2,[(2,'NO NEW SPIKES'),(3,'NO NEW GYM')],{'end':4}),('stamp',4,'JUST FIX IT',(40,170,80))]),
'tease':([('run','HO','push',1,{'rot':R})],[('big',0,'#1','THE MISTAKE EVERYONE MAKES',{'end':4}),('pill',4)]),
'countq':G('count'),
'title':G('title'),
'm10':([('run','R3','push',1,{})],[('num',1,10,'BAD WARM UP'),('card',2,'30 MIN STRETCH OR 1 LAP?',None,820)]),
'm10fix':([('run','SW','panF',1,{'sty':'e'})],[('list',1,'THE FIX: WARM UP',[(1,'30 MIN, ALL MOVING'),(2,'JOG, SWINGS, SKIPS'),(2,'BUILD-UPS + 2 STARTS'),(3,'DONE 10-15 MIN BEFORE')])]),
'm10fix_chk':([('run','HO','push',1,{'rot':R})],[('card',0,'HOW TO TELL',None),('stamp',1,'1st RACE = WORST?',(255,60,50))]),
'm9':([('run','F3','push',1,{'rate':.5})],[('num',1,9,'EATING WRONG')]),
'm9fix':([('run','SR','push',1,{'sty':'e'})],[('list',1,'THE FIX: FOOD',[(1,'REAL MEAL 3-4 HRS BEFORE'),(2,'BANANA ~1 HR BEFORE'),(3,'NOTHING HEAVY AFTER')])]),
'm9fix_chk':([('run','HEAD','push',1,{'rate':.5})],[('card',0,'HOW TO TELL',None),('xlist',1,[(1,'HEAVY IN THE BLOCKS'),(1,'EMPTY BY RACE 3')])]),
'm8':([('set','SR3','push',.5,{}),('drv','SL',None,.5,{'rate':.5})],[('num',1,8,'COPIED BLOCKS')]),
'm8fix':([('set','SL','push',1,{})],[('list',1,'THE FIX: BLOCKS',[(1,'FRONT: 1.5-2 FEET BACK'),(2,'BACK: +1 FOOT'),(3,'TEST + ADJUST')])]),
'm8fix_chk':([('set','SF3','push',.4,{}),('drv','SL',None,.6,{'rate':.5})],[('card',0,'HOW TO TELL',None),('xlist',1,[(1,'STUMBLE ON STEP 1'),(1,'BACK LEG BARELY PUSHES')])]),
'm8fix_drill':([('set','SHO','push',.4,{}),('drv','SF3',None,.6,{'rate':.6})],[('list',0,'DRILL: BLOCK STARTS',[(1,'10 STARTS'),(1,'FIRST 3 STEPS ONLY'),(2,'COUNT YOUR FEET'),(3,'SAME BLOCKS')])]),
'rem1':([('run','HO','push',1,{'rot':R,'rate':.6})],[('card',1,'HOW MANY SO FAR?',None),('pill',2)]),
'm7':([('set','SF3','push',1,{})],[('num',1,7,'ROCKING')]),
'm7fix':([('set','SL','push',1,{})],[('list',1,'THE FIX: STILL SET',[(1,'GET SET, GET STILL'),(2,'WEIGHT OVER HANDS'),(3,'HOLD 2 SECONDS')])]),
'm7fix_chk':([('set','SHO','push',.5,{}),('drv','SF3',None,.5,{'rate':.5})],[('card',0,'HOW TO TELL',None),('xlist',1,[(1,'FALSE STARTS'),(1,'LEFT IN THE BLOCKS')])]),
'm6':([('drv','SL',None,.5,{'rate':.5}),('run','S','push',.5,{'rate':.5})],[('num',1,6,'POPPING UP')]),
'm6fix':([('drv','SLW','push',1,{'rate':.5})],[('card',1,'PUSH BACK, NOT DOWN',None),('stamp',2,'RISE SLOWLY: 20-30 m',(255,106,0)),('card',3,'SLEDS + WALL DRIVES',None,820)]),
'm6fix_chk':([('drv','SL',None,1,{'rate':.4})],[('phone',1),('stamp',2,'TALL BY STEP 3?',(255,60,50))]),
'm6fix_drill':([('set','SR3','push',.4,{}),('drv','SF3',None,.6,{'rate':.5})],[('card',1,'WALL DRIVES',None),('stamp',2,'THAT ANGLE',(40,170,80))]),
'm5':([('run','SR','push',1,{'sty':'e'})],[('num',1,5,'LOOKING UP EARLY')]),
'm5fix':([('drv','SL',None,1,{'rate':.5})],[('card',1,'EYES A FEW METERS AHEAD',None),('stamp',2,'HEAD RISES WITH BODY',(40,170,80))]),
'm5fix_chk':([('run','HEAD','push',1,{'rate':.5})],[('card',0,'HOW TO TELL',None),('stamp',1,'CHIN BEFORE HIPS?',(255,60,50))]),
'm4':([('run','HEAD','push',1,{'rate':.5})],[('num',1,4,'TIGHT FACE'),('card',2,'TRY HARDER = SLOWER',None,820)]),
'm4fix':([('run','F3','push',1,{'rate':.5})],[('tag',1,'head','LOOSE JAW',-330,-80),('card',2,'SOME SPRINTERS SMILE',None),('card',3,'95% + RELAXED',None,820)]),
'm4fix_chk':([('run','S','push',1,{'rate':.5})],[('phone',1),('card',2,'SHOULDERS AT YOUR EARS?',None,820)]),
'm4fix_drill':([('run','SW','panF',1,{})],[('list',0,'DRILL: SMILE 100s',[(1,'100 m @ 80%'),(1,'SMILE THE WHOLE WAY'),(4,'SHOULDERS DROP')])]),
'funq':G('poll',m='face'),
'm3':([('run','HO','push',1,{'rot':R})],[('num',1,3,'ARMS CROSSING')]),
'm3fix':([('run','HO','push',1,{'rate':.5})],[('tag',1,'wr1','HIP TO CHIN',260,-160),('card',2,'SEATED ARM SWINGS: 3 x 30 SEC',None,820)]),
'm3fix_chk':([('run','HO','push',1,{'rot':R})],[('phone',1),('stamp',2,'CROSSING = LEAKING SPEED',(255,60,50))]),
'm3fix_drill':([('run','S','push',1,{'rate':.5})],[('list',0,'DRILL: MIRROR ARMS',[(1,'20 SECONDS'),(2,'HIP TO CHIN'),(3,'ELBOWS AT 90'),(4,'NO CROSSING')])]),
'm2':([('run','FT','push',1,{'rate':.35})],[('num',1,2,'REACHING')]),
'm2fix':([('run','S','push',1,{'rate':.5})],[('contact',1,'LAND UNDER YOUR HIPS'),('card',2,'WICKET RUNS: ~6 FT APART',None,820)]),
'm2fix_chk':([('run','FT','push',1,{'rate':.4})],[('stamp',1,'LOUD SLAP = BRAKES',(255,60,50))]),
'm2fix_drill':([('run','SW','panF',1,{})],[('list',0,'DRILL',[(1,'A-SKIPS'),(1,'WICKET RUNS'),(2,'LAND UNDER YOU')])]),
'hotq':G('hottake'),
'rem2':([('run','HO','push',1,{'rot':R})],[('pill',0),('card',1,'#1 IS NEXT',None,820)]),
'lean':([('run','F3','push',1,{})],[('card',0,'BONUS MISTAKE',None),('stamp',1,'LEANING EARLY',(255,60,50))]),
'leanfix':([('run','SR','push',1,{'sty':'e'})],[('list',1,'THE FIX: FINISH',[(1,'RUN TALL'),(2,'LEAN ON THE LAST STEP'),(3,'EVERY REP')])]),
'leanfix_chk':([('run','SW','panF',1,{'rate':.6})],[('stamp',1,'PASSED IN THE LAST 5 m?',(255,60,50))]),
'ease':([('run','SW','panF',1,{})],[('card',0,"DON'T SLOW BEFORE THE LINE",None),('stamp',1,'RUN THROUGH IT',(40,170,80))]),
'one':G('one'),
'one2':([('run','S','push',1,{'rate':.5})],[('xlist',1,[(1,'SHORT REST'),(2,'LOTS OF REPS'),(3,'EVERYONE GASPING')],{'end':4}),('stamp',4,'= LEARN TO SPRINT SLOW',(255,60,50))]),
'one3':([('run','SW','panF',1,{'sty':'e'})],[('big',0,'FRESH','LEGS = SPEED')]),
'one4':G('rest'),
'one5':([('run','R3','push',1,{})],[('big',0,'5-15 MIN','REST BETWEEN REPS: WORLD CLASS')]),
'one5_chk':([('run','HEAD','push',1,{'rate':.5})],[('card',1,'THROWING UP = NOT SPEED',None),('stamp',4,'NOT HOW YOU GET FASTER',(255,60,50))]),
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
