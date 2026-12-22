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
JC={'LW':([-7.2,1.4,2.8],[0,.75,2.8],42),'LS':([-6.0,1.15,0],[0,.9,0],42),'LB':([-3.7,.95,-1.7],[0,.8,.2],44),'LF':([-1.8,1.5,11.0],[0,.9,2.0],38),
    'LR':([-1.6,2.2,-8.5],[0,1.0,2.0],40),'LL':([-3.4,.8,4.6],[0,.4,6.2],40),'LT':([-3.0,2.6,-3.0],[0,.8,1.5],40)}
TRK={'LS':.9}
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
def J(cam,mvv=None,frac=1,rate=.5,ts=0,te=2.0,**ex): return ('jump',cam,mvv,frac,dict(ex,rate=rate,ts=ts,te=te))
B={
'hook':([J('LW','push',.5,rate=.6,ts=0,te=1.6),J('LS',None,.5,rate=.4,ts=.3,te=1.6)],[('big',0,'21 FEET','LONGER THAN A PICKUP TRUCK'),('stamp',3,'STEP BY STEP',(255,106,0))]),
'stakes':([J('LR','push',1,rate=.5,ts=0,te=2.0)],[('card',0,'21 FT SCORES AT A LOT OF HS MEETS',None),('stamp',2,'STUCK AT 18 FT?',(255,60,50)),('stamp',3,'FIX YOUR RUNWAY',(40,170,80))]),
'tease':([J('LS',None,1,rate=.3,ts=.4,te=1.3)],[('big',0,'#1','THING THAT ADDS DISTANCE',{'end':2}),('pill',2)]),
'title':G('title'),
'run1':G('runway'),
'run2':([('run','F3','push',1,{'rate':.5})],[('card',0,'SAME START EVERY TIME',None),('stamp',1,'WALK IN OR JOG IN',(255,106,0))]),
'run3':([('drv','SL',None,.5,{'rate':.5}),('run','SW','panF',.5,{})],[('list',0,'BUILD LIKE A SPRINT',[(1,'PUSH THE FIRST STEPS'),(1,'COME UP TALL'),(2,'TALL + FAST AT THE END')])]),
'drill1':([('run','SR','push',1,{'sty':'e'})],[('list',0,'DRILL 1: RUN THROUGHS',[(0,'FULL APPROACH'),(0,'NO JUMP'),(1,'TEAMMATE WATCHES'),(2,'SAME SPOT 3x IN A ROW')])]),
'mark':G('runway',m='mark'),
'rem1':([J('LW','push',1,rate=.5,ts=0,te=2.0)],[('card',0,'HOW FAR DO YOU JUMP NOW?',None,820),('pill',1)]),
'board':([J('LB','push',1,rate=.25,ts=.1,te=.45)],[('stamp',0,'THE BOARD',(255,106,0)),('stamp',1,'PAST THE LINE = FOUL',(255,60,50))]),
'board2':G('runway',m='behind'),
'board3':([('run','HEAD','push',1,{'rate':.5})],[('stamp',0,'NEVER LOOK DOWN',(255,60,50)),('stamp',2,'EYES UP. TRUST YOUR MARKS',(40,170,80))]),
'boardchk':([('run','FT','push',1,{'rate':.4})],[('card',0,'HOW TO TELL',None),('stamp',1,'CHOPPY LAST STEPS?',(255,60,50)),('stamp',2,'MOVE YOUR START MARK',(40,170,80))]),
'poll':G('poll2',m='foul'),
'take1':([J('LB',None,1,rate=.2,ts=.0,te=.3)],[('tag',0,'hip1','HIPS DROP A LITTLE',300,-80),('card',0,'2nd TO LAST: A BIT LONGER',None,820)]),
'take2':([J('LB','push',1,rate=.2,ts=.12,te=.4)],[('list',0,'LAST STEP',[(0,'QUICK + SHORT'),(1,'WHOLE FOOT, FLAT'),(1,'RIGHT UNDER YOU'),(2,"DON'T REACH")])]),
'take3':([J('LS',None,1,rate=.3,ts=.2,te=.9)],[('tag',0,'kn1','KNEE UP + FORWARD',300,-160),('stamp',2,'UP AND OUT',(40,170,80)),('card',3,'LIKE A PLANE TAKING OFF',None,820)]),
'drill2':([J('LT','push',1,rate=.35,ts=.15,te=1.0)],[('list',0,'DRILL 2: POP UPS',[(0,'6 STEP APPROACH'),(0,'DRIVE THE KNEE'),(0,'HOLD IT'),(1,'LEARN TO FLY')])]),
'drill3':([('run','SW','panF',1,{'sty':'e','rate':.7})],[('list',0,'DRILL 3: BOUNDING',[(0,'BIG SPRINGY STEPS'),(0,'30 METERS'),(1,'ONE LEG POWER')])]),
'rem2':([J('LF','push',1,rate=.35,ts=.3,te=1.6)],[('pill',0),('card',1,'STAY WITH ME',None,820)]),
'air1':([J('LS',None,1,rate=.3,ts=.4,te=1.2)],[('stamp',0,"CAN'T GO FASTER IN THE AIR",(255,106,0)),('stamp',1,'CAN LOSE DISTANCE',(255,60,50))]),
'air2':([J('LW','push',1,rate=.25,ts=.5,te=1.0)],[('card',0,'THE HANG',None),('list',1,'HANG',[(1,'ARMS UP'),(1,'CHEST UP'),(1,'LEGS BACK')])]),
'air3':([J('LF',None,1,rate=.3,ts=.4,te=1.3)],[('card',0,'THE HITCH KICK = RUN IN THE AIR',None),('stamp',2,'START WITH THE HANG',(40,170,80))]),
'airchk':([J('LS',None,1,rate=.3,ts=.8,te=1.4)],[('card',0,'HOW TO TELL',None),('stamp',1,'FACE FIRST? CHEST UP',(255,60,50))]),
'funny':G('record'),
'land1':([J('LL','push',1,rate=.25,ts=1.0,te=1.6)],[('stamp',0,'FREE DISTANCE',(40,170,80))]),
'land2':G('measure'),
'land3':([J('LL',None,1,rate=.22,ts=1.0,te=1.7)],[('list',0,'THE LANDING',[(0,'LEGS OUT FRONT'),(0,'HEELS FIRST'),(1,'HIPS THROUGH'),(2,'NEVER SIT BACK')])]),
'drill4':([J('LW',None,1,rate=.5,ts=.9,te=2.0)],[('list',0,'DRILL 4: STANDING LJ',[(0,'SWING ARMS'),(0,'KICK LEGS OUT'),(1,'10 JUMPS, FALL FORWARD')])]),
'landchk':([J('LL','orb',1,rate=.3,ts=1.1,te=2.0)],[('card',0,'HOW TO TELL',None),('stamp',1,'HAND PRINT BEHIND YOU?',(255,60,50))]),
'week':G('week'),'week2':G('week'),'week3':G('week'),'week4':G('week'),'week5':G('week'),'week6':G('week'),
'gym':([('run','S','push',1,{'sty':'m','rate':.5})],[('list',0,'WEIGHT ROOM',[(0,'SQUATS'),(0,'BOX JUMPS'),(0,'BOUNDING'),(0,'SINGLE LEG'),(2,'+ SPRINT')])]),
'mist':([J('LR',None,1,rate=.5)],[('big',0,'5','MISTAKES THAT KEEP YOU STUCK')]),
'mist1':([('run','SW','panF',1,{'rate':.6})],[('num',0,1,'SLOWING DOWN')]),
'mist2':([('run','HEAD','push',1,{'rate':.5})],[('num',0,2,'LOOKING AT THE BOARD')]),
'mist3':([J('LB',None,1,rate=.25,ts=.05,te=.4)],[('num',0,3,'REACHING')]),
'mist4':([J('LS',None,1,rate=.3,ts=.3,te=1.0)],[('num',0,4,'TOO HIGH, NOT OUT')]),
'mist5':([J('LL',None,1,rate=.3,ts=1.0,te=1.8)],[('num',0,5,'SITTING BACK')]),
'rem3':([J('LF','push',1,rate=.4,ts=.2,te=1.6)],[('card',0,'HOW MANY WERE YOU?',None,820),('pill',1)]),
'one':G('onelj'),
'one2':G('steps2'),
'one3':G('steps2',m='bad'),
'one4':([J('LB','pull',1,rate=.25,ts=0,te=.45)],[('stamp',0,'LONG, THEN QUICK',(255,106,0)),('stamp',2,'LONG. QUICK. UP.',(40,170,80))]),
'meet':([J('LR','push',1,rate=.5)],[('card',0,'3 JUMPS AT MOST MEETS',None),('stamp',1,'FIRST ONE SAFE',(40,170,80)),('stamp',2,'THEN GO FOR IT',(255,106,0))]),
'meet2':([J('LF','orb',1,rate=.35,ts=0,te=1.2)],[('card',0,'STAY WARM BETWEEN JUMPS',None),('stamp',2,'SEE IT BEFORE YOU RUN IT',(255,106,0))]),
'recap':([J('LW',None,.5,rate=.5),J('LS',None,.5,rate=.4)],[('recap',0)]),
'cta':G('ctalj'),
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
                p,by=jumpkit.lj(tj); zz=p['raw']['z']*TRK.get(cam,0); c=[c[0],c[1],c[2]+zz]; l=[l[0],l[1],l[2]+zz]
                st.update({'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':0,'pose':p,'byaw':by,'blocks':0,'tlook':'r',
                    'props':{'lj':{'z':0}}})
                st['_k']=f"l{tj:.4f}{cam}"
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
