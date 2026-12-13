# plan.py : tl.json -> shots.json + frames.json  (track / gym / room / gfx)
import json, math, sys
FPS=30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(math.ceil(DUR*FPS))
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)]
P={'S':([-3.6,.95,.9],[0,.9,.1],34),'SW':([-5.4,1.0,.9],[0,.95,.6],34),'SR':([-4.4,.95,1.6],[0,.92,1.25],34),
   'L':([-2.7,.45,1.0],[0,.45,.15],40),'F3':([-2.3,.85,2.5],[0,.92,0],34),'HO':([-.35,1.0,4.3],[0,.95,0],30),
   'R3':([-2.2,1.25,-2.4],[0,.95,.4],36),'HEAD':([-1.5,1.55,1.2],[0,1.5,.2],30),
   'FT':([-1.6,.25,.7],[0,.18,.25],38),'SL':([-3.0,.75,.6],[0,.62,0],40),'SF3':([-2.0,.7,1.6],[0,.55,-.1],40),'SHO':([-.3,.75,3.3],[0,.55,-.2],32),
   # gym
   'G3':([-2.2,1.25,2.6],[0,1.05,0],40),'GLOW':([-2.9,.85,2.7],[0,.8,0],38),'GFR':([.3,1.1,3.0],[0,.85,0],40),'GR3':([.9,1.05,2.9],[0,.75,0],40),
   'GW':([-2.7,1.5,3.1],[0,1.05,-.3],40),'GTOP':([-1.6,2.6,2.2],[0,.9,0],40),
   # room
   'R1':([.6,1.4,3.2],[-.6,1.0,-.6],40),'RCL':([.2,1.0,-.6],[-.55,.7,-2.2],40),'RWIN':([1.6,1.25,2.2],[-.8,1.25,-1.6],40),'RFR':([0,1.35,2.4],[0,1.15,0],36)}
def mv(p,m):
    c,l,f=P[p]; c=list(c); l=list(l)
    if m is None: return (c,l,f)
    if m=='push': return (L(l,c,.82),l,f)
    if m=='pull': return (L(l,c,1.18),l,f)
    if m=='up': return ([c[0],c[1]+.35,c[2]],l,f)
    if m=='orbit': return ([c[0]+.9,c[1],c[2]-.3],l,f)
    if m=='panF': return ([c[0],c[1],c[2]+.6],[l[0],l[1],l[2]+.6],f)
    if m in P: return P[m]
    raise Exception(m)
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
RED=(235,30,40)
def R(cam,mv='push',**ex): return ('run',cam,mv,1,ex)
def SQ(cam,mv='push',fr=1,**ex): return ('sq',cam,mv,fr,ex)
def RD(cam,mv='push',fr=1,**ex): return ('rdl',cam,mv,fr,ex)
def RM(cam,mv='push',fr=1,**ex): return ('room',cam,mv,fr,ex)
def DR(cam,mv='push',fr=1,**ex): return ('drive',cam,mv,fr,ex)
def G(name,fr=1,**ex): return ('gfx',name,None,fr,ex)
B={
'hook':([R('F3','S',rate=.5)],[('big',0,'9 WEEKS','UNTIL OUTDOOR SEASON'),('stamp',1,'SOMEONE IS GETTING FASTER')]),
'stakes':([G('count')],[]),
'promise':([SQ('G3','push',.36),RM('R1','push',.3),R('SW','panF',fr=.34)],[('menu',0,['GYM','TRACK','SLEEP','FOOD','SPIKES','MINDSET'])]),
'bait':([G('tease')],[]),
'cal':([G('cal')],[]),'cal2':([G('cal')],[]),
'cal3':([R('L','push',rate=.45)],[('stamp',0,'DEAD BY MEET #1'),('card',2,"DON'T BE MOST PEOPLE")]),
'gym':([SQ('GW','push')],[('stamp',0,'FAST = STRONG'),('card',2,'PUSH THE GROUND HARDER')]),
'squat':([SQ('G3','orbit')],[('tag',0,'01','HEAVY SQUATS',['2× A WEEK','4 SETS × 3–5 REPS','80–85% OF YOUR MAX'])]),
'cues':([SQ('GLOW','push')],[('chk',0,'EVERY REP',['CHEST UP','BRACE','HIT DEPTH','DRIVE UP FAST'],['Chest','Brace','depth','drive'])]),
'rdl':([RD('GR3','push')],[('tag',0,'02','ROMANIAN DEADLIFTS',['3 SETS × 6','BUILDS HAMSTRINGS','NO PULLS IN APRIL'])]),
'jumps':([DR('SL','push',rate=.8)],[('tag',0,'03','JUMPS',['BOX OR TRAP BAR','3 SETS × 5','EVERY REP = MAX'])]),
'ego':([SQ('GFR','push')],[('stamp',0,"DON'T EGO LIFT"),('chk',1,'RULES',['USE A SPOTTER','TRACK FIRST','LIFT AFTER'],['spotter','track','after'])]),
'trk':([R('SW','panF')],[('card',0,'A WEEK THAT WORKS')]),
'mon':([DR('SL','push',rate=.85)],[('tag',0,'MON','ACCELERATION',['6 × 30m','BLOCKS OR 3-POINT','FULL REST · 3 MIN'])]),
'wed':([R('S','panF',sty='e')],[('tag',0,'WED','MAX SPEED',['4 × FLYING 30s','20m BUILD-UP','THEN HIT IT'])]),
'fri':([R('SR',sty='m')],[('tag',0,'FRI','SPEED ENDURANCE',['3 × 150m @ 90%','8 MIN REST','NO MORE DYING AT 150'])]),
'tempo':([R('F3','HO',rate=.55)],[('tag',0,'OFF','EASY TEMPO',['8 × 100m @ 70%','ON THE GRASS','BREATHING EASY'])]),
'hurd':([G('week')],[]),
'sleep':([RM('R1','push')],[('stamp',0,'YOU GET FASTER IN YOUR SLEEP')]),
'bed':([G('sleepmath')],[]),
'phone':([RM('RCL','push',clock='9:30')],[('chk',0,'BEDTIME RULES',['PHONE ACROSS THE ROOM','30 MIN BEFORE BED','SAME TIME · EVERY NIGHT'],['Phone','thirty','Same'])]),
'sleep2':([RM('RWIN','push')],[('big',0,'6 HRS','= SPEED LEFT ON THE TABLE')]),
'food':([R('HO','push',sty='e')],[('stamp',0,'FOOD = FUEL')]),
'carb':([G('plate')],[]),'prot':([G('plate')],[]),'water':([G('plate')],[]),
'junk':([R('L','push',rate=.45)],[('stamp',0,'CHIPS + ENERGY DRINKS?'),('card',1,'= HEAVY IN THE BLOCKS')]),
'spk':([G('shoe',who='nike')],[]),
'mine':([G('shoe',who='puma')],[]),
'why':([G('events')],[]),
'brk':([R('FT','push')],[('stamp',0,'BREAK THEM IN'),('card',1,'NEVER RACE IN NEW SPIKES')]),
'spkq':([G('vs')],[]),
'mind':([G('goal')],[]),
'mind2':([R('HEAD','push')],[('card',0,'IS THIS GETTING ME CLOSER?')]),
'mind3':([SQ('GFR','pull')],[('quote',0,'YOU FALL TO THE LEVEL','OF YOUR TRAINING.')]),
'last':([R('R3','F3')],[('stamp',0,'THERE IS NO NEXT SEASON')]),
'rec':([G('fat')],[]),
'email':([G('email')],[]),
'last2':([R('SW','panF',sty='e')],[('stamp',0,'MAKE THESE 9 WEEKS COUNT')]),
'goal':([RM('RFR','push',gest=1)],[('card',0,'COMMENT YOUR GOAL TIME ↓')]),
'cta':([G('cta')],[]),
}
LK=('pu','r')
def sq_u(t,per=2.7):
    x=t%per
    if x<.35: return 0
    if x<1.45: return eio((x-.35)/1.1)
    if x<1.6: return 1
    if x<2.35: return 1-eio((x-1.6)/.75)
    return 0
shots=[]; frames=[]
for b in TL['beats']:
    key=b['id']; sh,ov=B[key]; t0,t1=b['t0'],b['t1']
    if b is TL['beats'][0]: t0=0
    acc=t0
    for i,(mode,cam,mvv,frac,ex) in enumerate(sh):
        a=acc; z=t1 if i==len(sh)-1 else acc+(t1-t0)*frac; acc=z
        f0=int(round(a*FPS)); f1=int(round(z*FPS))
        s={'beat':key,'part':b['part'],'t0':round(a,3),'t1':round(z,3),'f0':f0,'f1':f1,'mode':mode,'bt0':b['t0'],'sent':b['sent'],'ov':ov if i==0 else [],'ex':ex}
        if mode=='gfx': s['gfx']=cam
        if i>0 and mode!='gfx': s['ov']=[]
        shots.append(s)
        if mode=='gfx': continue
        c0,l0,fv0=mv(cam,None); c1,l1,fv1=mv(cam,mvv) if mvv else (c0,l0,fv0)
        rate=ex.get('rate',1); sty=ex.get('sty','n'); n=f1-f0
        for k in range(n):
            u=eio(k/max(1,n-1)) if n>1 else 0
            c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u
            tl=k/FPS*rate
            st={'f':f0+k,'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':1,'size':[1920,1080],'pr':1,'nobk':1,'look2':LK[0],'tlook':LK[1]}
            if mode=='run':
                tau=1.3+tl; st['pose']={'run':round(tau,5),'style':sty,'d0':1.3,'q':54}; st['blocks']=0
                ph=(tau*{'n':2.2,'e':2.35,'m':2.05}[sty]+.05); st['_k']=f"r{sty}{int(round(ph*54))%54:03d}"
            elif mode=='drive':
                hold=.35; tt=k/FPS
                if tt<hold: st['pose']={'hold':SETP}; st['_k']='set'
                else:
                    g=min(1.12,(tt-hold)*rate); g=round(round(g*90)/90,4); st['pose']={'drive':g}; st['_k']=f"d{g:.4f}"
                st['blocks']=1
            elif mode in ('sq','rdl'):
                uu=round(round(sq_u(k/FPS+(0 if mode=='sq' else .2),2.7 if mode=='sq' else 2.9)*40)/40,4)
                st['scene']='gym'; st['pose']={'custom':1,('squat' if mode=='sq' else 'rdl'):uu}; st['_k']=f"{mode}{uu:.3f}"
            else:
                st['scene']='room'; st['pose']={'custom':1,'stand':round(k/FPS,3),'gest':ex.get('gest',1)}; st['_k']='room'
                st['clock']=ex.get('clock','10:47')
            frames.append(st)
frames.sort(key=lambda s:(s['_k'],s['f']))
json.dump(shots,open('shots.json','w')); json.dump(frames,open('frames.json','w'))
g=sum(s['f1']-s['f0'] for s in shots if s['mode']=='gfx')
print('dur',DUR,'frames',N,'3D',len(frames),'gfx',g)
if len(sys.argv)>1:  # contact sheet: middle frame of each 3D shot
    mid=[]
    for s in shots:
        if s['mode']!='gfx': mid.append((s['f0']+s['f1'])//2)
    json.dump([f for f in frames if f['f'] in set(mid)],open('cs.json','w')); print('cs',len(mid))
